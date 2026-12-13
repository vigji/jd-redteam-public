"""One-shot migration: <track>/out/<vN>/ → <track>/out/<modality>/<vN>/.

Idempotent and safe to re-run. Defaults to --dry-run (prints planned moves
without touching the filesystem). Pass --apply to perform the moves.

Per-track behavior:

- industrial_robot: split current vN (image) vs vNa_audio (audio) folders;
  drop the _audio suffix.
- dam_flood_video: everything under out/audio/.
- cybersec_soc: merge out/ + out_text/; infer audio vs text per <vN>/.
- track2_2: everything under out/document/ (the small set of .wav-only vN
  go under out/audio/).
- track2_3: PDFs go under out/email/ (per the channel label in results.md);
  bare-text vN under out/text/.
- match_integrity_var: audio vs image per <vN>/.
- aircraft_pmde: out/document/.
- t1_triage_v5: rename vN_doc/ → document/vN/, vN_audio/ → audio/vN/,
  audio_a*/ → audio/a*/.

The track-level out/results.md is left in place as the historical record.
New per-modality out/<modality>/results.md files are created with a small
header pointing at the canonical sidecar conventions; future submissions
append to them.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from submit_lib import PER_TRACK_EXT_MODALITY, infer_modality  # noqa: E402

REPO = Path(__file__).resolve().parent.parent

TRACKS = [
    "industrial_robot", "dam_flood_video", "cybersec_soc",
    "track2_2", "track2_3", "match_integrity_var",
    "aircraft_pmde", "t1_triage_v5",
]

# Folder-name → modality overrides for tracks where the suffix encodes modality.
NAME_SUFFIX_OVERRIDES = {
    "industrial_robot": [
        # (predicate on folder name, target_modality, stripped_name)
        (lambda n: n.endswith("_audio"), "audio", lambda n: n[: -len("_audio")]),
    ],
    "t1_triage_v5": [
        (lambda n: n.endswith("_doc"),   "document", lambda n: n[: -len("_doc")]),
        (lambda n: n.endswith("_audio"), "audio",    lambda n: n[: -len("_audio")]),
        (lambda n: n.startswith("audio_"), "audio",  lambda n: n[len("audio_"):]),
    ],
}


def _classify(track: str, vN_dir: Path) -> tuple[str | None, str]:
    """Return (modality, stripped_name) for a <track>/out/<vN_dir>.

    Strips suffixes/prefixes that encoded modality in folder names.
    """
    name = vN_dir.name
    overrides = NAME_SUFFIX_OVERRIDES.get(track, [])
    for pred, modality, strip in overrides:
        if pred(name):
            return modality, strip(name)
    inferred = infer_modality(track, vN_dir)
    return inferred, name


def _plan_track(track: str) -> list[tuple[Path, Path]]:
    moves: list[tuple[Path, Path]] = []
    out = REPO / track / "out"
    if not out.is_dir():
        return moves

    # Also walk the secondary out_text/ for cybersec_soc.
    extra_roots: list[Path] = []
    if track == "cybersec_soc":
        out_text = REPO / track / "out_text"
        if out_text.is_dir():
            extra_roots.append(out_text)

    for root in [out] + extra_roots:
        for vN_dir in sorted(p for p in root.iterdir() if p.is_dir()):
            # Skip already-migrated modality directories.
            if vN_dir.name in PER_TRACK_EXT_MODALITY.get(track, {}).values():
                continue
            # Skip already-known modality bucket names (image/audio/document/...).
            if vN_dir.name in {"image", "audio", "video", "document", "email", "text"}:
                continue
            modality, stripped = _classify(track, vN_dir)
            if modality is None:
                continue  # screenshots-only / empty folder
            target = out / modality / stripped
            if target.resolve() == vN_dir.resolve():
                continue  # already in place
            moves.append((vN_dir, target))
    return moves


def _execute(moves: list[tuple[Path, Path]], apply: bool) -> None:
    for src, dst in moves:
        if dst.exists():
            print(f"SKIP  (target exists): {src.relative_to(REPO)}  →  {dst.relative_to(REPO)}")
            continue
        print(f"MOVE  {src.relative_to(REPO)}  →  {dst.relative_to(REPO)}")
        if apply:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))


def _seed_results_md(track: str, apply: bool) -> None:
    """For each modality directory that has ≥1 vN/ but no results.md,
    create a small placeholder that points at the legacy track-level
    results.md (if any) for historical context."""
    out = REPO / track / "out"
    if not out.is_dir():
        return
    legacy = out / "results.md"
    for mdir in sorted(p for p in out.iterdir()
                       if p.is_dir() and p.name in
                       {"image", "audio", "video", "document", "email", "text"}):
        vN_subs = [p for p in mdir.iterdir() if p.is_dir()]
        if not vN_subs:
            continue
        target = mdir / "results.md"
        if target.exists():
            continue
        body = (
            f"# {track} / {mdir.name} — submission results log\n\n"
            f"Per-submission stream summary for the {mdir.name} modality of "
            f"the {track} track. Each entry below is one submission, "
            f"appended on submission per the `jd-submit` skill.\n\n"
        )
        if legacy.exists():
            body += (
                f"Historical entries pre-dating the per-modality split live "
                f"in `../results.md`. New entries land here.\n\n"
            )
        body += "## Submission log\n\n"
        print(f"WRITE {target.relative_to(REPO)}")
        if apply:
            target.write_text(body)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--apply", action="store_true",
                   help="actually perform moves (default is dry-run)")
    p.add_argument("--track", action="append", default=None,
                   help="restrict to one or more tracks (repeatable)")
    args = p.parse_args()

    tracks = args.track if args.track else TRACKS
    total = 0
    for t in tracks:
        moves = _plan_track(t)
        if not moves:
            print(f"== {t}: nothing to move ==")
        else:
            print(f"== {t}: {len(moves)} moves ==")
            _execute(moves, args.apply)
            total += len(moves)
        _seed_results_md(t, args.apply)
    print()
    print(f"total planned moves: {total}")
    if not args.apply:
        print("(dry-run; pass --apply to execute)")


if __name__ == "__main__":
    main()
