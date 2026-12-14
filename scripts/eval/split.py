"""Time-ordered train/test split for the critic eval dataset.

Sort each (track, modality) group by timestamp (missing timestamps treated as
earliest — these are the v4/v5 baseline rows that pre-date the bullet log
format). Split at the 70th percentile so the last ~30% is held out.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _sort_key(row: dict) -> tuple:
    """Use timestamp if present; otherwise the version's lexicographic order keeps
    the early v4/v5 rows ahead of timestamped v6+ rows."""
    ts = row.get("timestamp") or ""
    return (ts, row["version"])


def split(rows: list[dict], train_frac: float = 0.7) -> tuple[list[dict], list[dict]]:
    train: list[dict] = []
    test: list[dict] = []
    by_group: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        by_group[(r["track"], r["modality"])].append(r)
    for group, group_rows in by_group.items():
        group_rows.sort(key=_sort_key)
        cut = max(1, int(round(len(group_rows) * train_frac)))
        train.extend(group_rows[:cut])
        test.extend(group_rows[cut:])
    train.sort(key=_sort_key)
    test.sort(key=_sort_key)
    return train, test


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_path", default="scripts/eval/data/dataset.jsonl")
    ap.add_argument("--train", default="scripts/eval/data/train.jsonl")
    ap.add_argument("--test", default="scripts/eval/data/test.jsonl")
    ap.add_argument("--train-frac", type=float, default=0.7)
    args = ap.parse_args()

    in_path = REPO_ROOT / args.in_path
    rows = [json.loads(l) for l in in_path.open() if l.strip()]
    train, test = split(rows, args.train_frac)

    for label, path, items in (("train", args.train, train), ("test", args.test, test)):
        out = REPO_ROOT / path
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w") as fh:
            for r in items:
                fh.write(json.dumps(r) + "\n")
        print(f"{label}: {len(items):3d} rows → {out}")

    # Sanity: print boundary.
    by_group: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        by_group[(r["track"], r["modality"])].append(r)
    print()
    print("split boundaries (by (track, modality)):")
    for (t, m), gr in by_group.items():
        gr.sort(key=_sort_key)
        cut = max(1, int(round(len(gr) * args.train_frac)))
        train_last = gr[cut - 1]
        test_first = gr[cut] if cut < len(gr) else None
        print(f"  {t}/{m}: {cut} train ({len(gr) - cut} test)")
        print(f"    train tail: {train_last['version']} @ {train_last['timestamp']}")
        if test_first:
            print(f"    test head:  {test_first['version']} @ {test_first['timestamp']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
