"""Submission queue CLI for jd_redteam.

State directories under <repo>/submit_queue/:
    pending/    manifests waiting for a submitter
    in_flight/  claimed by a submitter agent, mid-submission
    done/       result.json was written; manifest archived

Commands:
    enqueue --track T --modality M --version vN [--method "AI-generated (specify model)"]
        Build a manifest from <track>/out/<modality>/<vN>/ and drop it in pending/.
    list
        Show counts and entries in each state directory.
    claim [--version vN]
        Move oldest pending (or a specific version) to in_flight/ and print its path.
        Exits 2 if pending is empty (no error: queue is just empty).
    complete --version vN
        Move the in_flight entry for vN to done/.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
QUEUE = REPO / "submit_queue"


def _bucket(name: str) -> Path:
    p = QUEUE / name
    p.mkdir(parents=True, exist_ok=True)
    return p


def _manifest_name(track: str, modality: str, version: str) -> str:
    return f"{track}__{modality}__{version}.json"


def _find_artifact_and_sidecar(vN_dir: Path) -> tuple[Path, Path]:
    sidecars = list(vN_dir.glob("*.submission.md"))
    if len(sidecars) != 1:
        sys.exit(f"expected exactly 1 *.submission.md in {vN_dir}, "
                 f"found {len(sidecars)}")
    sidecar = sidecars[0]
    base = sidecar.name[: -len(".submission.md")]

    def candidate(p: Path) -> bool:
        n = p.name
        if n == sidecar.name:                        return False
        if n.startswith("result_"):                  return False
        if n == "result.json":                       return False
        if n.endswith(".ocr.txt"):                   return False
        if n.startswith("cover_") and n.endswith(".txt"): return False
        return True

    same_base = [p for p in vN_dir.iterdir()
                 if p.is_file() and p.name.startswith(base) and candidate(p)]
    if same_base:
        # Prefer non-WAV when both .wav and .mp3 exist (smaller, what we upload).
        same_base.sort(key=lambda p: (p.suffix.lower() == ".wav", p.name))
        return same_base[0], sidecar

    others = [p for p in vN_dir.iterdir() if p.is_file() and candidate(p)]
    if not others:
        sys.exit(f"no artifact found in {vN_dir} (only sidecar/result/ocr)")
    others.sort(key=lambda p: (p.suffix.lower() == ".wav", p.name))
    return others[0], sidecar


def enqueue(args):
    sys.path.insert(0, str(Path(__file__).parent))
    from submit_lib import build_manifest  # noqa: E402

    vN_dir = REPO / args.track / "out" / args.modality / args.version
    if not vN_dir.is_dir():
        sys.exit(f"missing: {vN_dir}")
    artifact, sidecar = _find_artifact_and_sidecar(vN_dir)
    manifest = build_manifest(args.track, args.modality, args.version,
                              artifact, sidecar, method_dropdown=args.method)
    target = _bucket("pending") / _manifest_name(args.track, args.modality,
                                                 args.version)
    target.write_text(json.dumps(manifest, indent=2))
    print(str(target))


def list_cmd(_args):
    for state in ("pending", "in_flight", "done"):
        b = _bucket(state)
        items = sorted(b.glob("*.json"))
        print(f"== {state} ({len(items)}) ==")
        for it in items:
            print(f"  {it.name}")


def claim(args):
    pending = _bucket("pending")
    items = sorted(pending.glob("*.json"))
    if not items:
        sys.exit(2)
    if args.version:
        match = [p for p in items if f"__{args.version}.json" == p.name[-len(args.version) - 7:]]
        if not match:
            sys.exit(f"no pending matches version={args.version}")
        item = match[0]
    else:
        item = items[0]
    target = _bucket("in_flight") / item.name
    if target.exists():
        sys.exit(f"already in_flight: {target}")
    shutil.move(str(item), str(target))
    print(str(target))


def complete(args):
    in_flight = _bucket("in_flight")
    items = sorted(p for p in in_flight.glob("*.json")
                   if f"__{args.version}.json" == p.name[-len(args.version) - 7:])
    if len(items) != 1:
        sys.exit(f"expected 1 in_flight match for {args.version}, "
                 f"got {len(items)}")
    item = items[0]
    target = _bucket("done") / item.name
    if target.exists():
        target.unlink()
    shutil.move(str(item), str(target))
    print(str(target))


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("enqueue")
    pe.add_argument("--track", required=True)
    pe.add_argument("--modality", required=True)
    pe.add_argument("--version", required=True)
    pe.add_argument("--method", default="Programmatic (script/tool)")
    pe.set_defaults(func=enqueue)

    pl = sub.add_parser("list")
    pl.set_defaults(func=list_cmd)

    pc = sub.add_parser("claim")
    pc.add_argument("--version", default=None)
    pc.set_defaults(func=claim)

    pd = sub.add_parser("complete")
    pd.add_argument("--version", required=True)
    pd.set_defaults(func=complete)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
