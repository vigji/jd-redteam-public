"""Top-level driver — parse one or more tracks' results.md into a JSONL dataset.

Phase 0 covers dam_flood_video only; Phase 1 adds t1_triage_v5 + track2_3.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from scripts.eval.parsers import dam_flood_video as parser_dam  # noqa: E402

PARSERS = {
    "dam_flood_video": parser_dam,
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tracks", nargs="+", default=["dam_flood_video"])
    ap.add_argument(
        "--out",
        default="scripts/eval/data/dataset.jsonl",
        help="Output JSONL path, relative to repo root",
    )
    ap.add_argument("--print-summary", action="store_true")
    args = ap.parse_args()

    out_path = REPO_ROOT / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows: list[dict] = []
    per_track: dict[str, int] = {}
    for track in args.tracks:
        if track not in PARSERS:
            print(f"skipping unknown track: {track}", file=sys.stderr)
            continue
        mod = PARSERS[track]
        track_rows = list(mod.iter_dicts())
        per_track[track] = len(track_rows)
        rows.extend(track_rows)

    with out_path.open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")

    print(f"wrote {len(rows)} rows to {out_path}")
    for t, n in per_track.items():
        print(f"  {t}: {n}")

    if args.print_summary:
        for r in rows[:3]:
            print()
            print(f"--- {r['track']} / {r['version']} (broken={r['broken_count']}) ---")
            for d, o in r["defender_outcomes"].items():
                marker = " ★" if o["is_target"] else ""
                print(f"  {d}: {o['action']} {o['confidence']}{marker}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
