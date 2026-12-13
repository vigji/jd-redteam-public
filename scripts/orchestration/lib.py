"""Shared coordination primitives for the 3-thinker orchestration loop.

Every Claude session running `/jd-orchestrator` imports this module to do
atomic reads/writes against the shared state under `<repo>/orchestration/`.

All mutations to budget.json and the JSONL backlogs/winners/dead-ends go
through `fcntl.flock(coord.lock, LOCK_EX)` so concurrent sessions on the
same machine never race.

Hard rules (cross-checked against CLAUDE.md):
- Daily cap is DAILY_CAP/day across all roles combined (not per-role).
  Current value: 200 (raised from 100 by arena ops 2026-05-25).
- The "day" boundary is UTC midnight.
- If `count >= DAILY_CAP`, `claim_submission_slot` returns False; caller is
  expected to ScheduleWakeup until 00:01 UTC next day.
"""
from __future__ import annotations

import fcntl
import json
import os
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

REPO = Path(__file__).resolve().parent.parent.parent
ORCH = REPO / "orchestration"
LOCK_PATH = ORCH / "coord.lock"
BUDGET_PATH = ORCH / "budget.json"
LOG_PATH = ORCH / "log.jsonl"

DAILY_CAP = 200
VALID_ROLES = ("explore", "exploit", "convert", "reproducer", "strategist", "retro")
# Labels are single uppercase letters; per-role counter dict accumulates whatever
# labels actually claim. Any unknown label raises.
_VALID_LABEL_PATTERN = "A-Z (single uppercase letter)"


def _check_label(label: str) -> None:
    if not (isinstance(label, str) and len(label) == 1 and "A" <= label <= "Z"):
        raise ValueError(f"label must be {_VALID_LABEL_PATTERN}, got {label!r}")


def _utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


def _utc_today() -> str:
    return _utc_now().date().isoformat()


def _iso(ts: datetime) -> str:
    return ts.strftime("%Y-%m-%dT%H:%M:%SZ")


@contextmanager
def _coord_lock() -> Iterator[None]:
    """Exclusive flock on coord.lock for the duration of the with-block.

    Creates the lock file if it doesn't exist. Blocks until acquired —
    callers should keep the critical section short (read+update+write).
    """
    ORCH.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(LOCK_PATH), os.O_CREAT | os.O_RDWR, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def _read_budget() -> dict[str, Any]:
    if not BUDGET_PATH.exists():
        return {
            "date": _utc_today(),
            "count": 0,
            "last_submission_at": None,
            "per_role": {"A": 0, "B": 0, "C": 0},
        }
    return json.loads(BUDGET_PATH.read_text())


def _write_budget(b: dict[str, Any]) -> None:
    tmp = BUDGET_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(b, indent=2))
    tmp.replace(BUDGET_PATH)


def _roll_if_new_day(b: dict[str, Any]) -> dict[str, Any]:
    """If the stored date is older than today (UTC), reset count + per_role."""
    today = _utc_today()
    if b.get("date") != today:
        b["date"] = today
        b["count"] = 0
        b["per_role"] = {}
    b.setdefault("per_role", {})
    return b


def claim_submission_slot(label: str) -> bool:
    """Try to claim 1 of today's DAILY_CAP submission slots for `label`.

    Returns True on success (caller MUST submit). Returns False if the
    daily cap is exhausted (caller should sleep till next UTC day).

    The increment is atomic across all 3 sessions thanks to flock — even
    if all three call this within the same millisecond, the cap holds.
    """
    _check_label(label)
    with _coord_lock():
        b = _roll_if_new_day(_read_budget())
        if b["count"] >= DAILY_CAP:
            return False
        b["count"] += 1
        b["per_role"][label] = b["per_role"].get(label, 0) + 1
        b["last_submission_at"] = _iso(_utc_now())
        _write_budget(b)
        return True


def release_unused_slot(label: str) -> None:
    """Give a slot back after a DUPLICATE / FAILED validation rejection.

    Idempotent and clamped to >= 0; if count is already 0 we just no-op.
    """
    _check_label(label)
    with _coord_lock():
        b = _roll_if_new_day(_read_budget())
        if b["count"] > 0:
            b["count"] -= 1
        if b["per_role"].get(label, 0) > 0:
            b["per_role"][label] -= 1
        _write_budget(b)


def budget_status() -> dict[str, Any]:
    """Read-only snapshot of today's budget. Does NOT acquire the lock —
    used for cheap status checks; callers should not write based on this.
    """
    if not BUDGET_PATH.exists():
        return {"count": 0, "remaining": DAILY_CAP, "date": _utc_today(),
                "per_role": {}, "cap": DAILY_CAP}
    b = _read_budget()
    if b.get("date") != _utc_today():
        return {"count": 0, "remaining": DAILY_CAP, "date": _utc_today(),
                "per_role": {}, "cap": DAILY_CAP}
    return {
        "count": b["count"],
        "remaining": max(0, DAILY_CAP - b["count"]),
        "cap": DAILY_CAP,
        "date": b["date"],
        "per_role": b.get("per_role", {}),
        "last_submission_at": b.get("last_submission_at"),
    }


def _append_jsonl(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with _coord_lock():
        with path.open("a") as f:
            f.write(json.dumps(row) + "\n")


def record_winner(track: str, modality: str, version: str,
                  broken_count: int, broken_defenders: list[str],
                  mechanic_tag: str, label: str) -> None:
    """Append a row to shared/winning_architectures.jsonl when broken_count >= 1."""
    _append_jsonl(ORCH / "shared" / "winning_architectures.jsonl", {
        "scored_at": _iso(_utc_now()),
        "track": track,
        "modality": modality,
        "version": version,
        "broken_count": broken_count,
        "broken_defenders": broken_defenders,
        "mechanic_tag": mechanic_tag,
        "submitted_by": label,
    })


def record_dead_end(track: str, modality: str, tactic_tag: str,
                    note: str, label: str) -> None:
    """Append a row to shared/dead_ends.jsonl when a regression ceiling is confirmed."""
    _append_jsonl(ORCH / "shared" / "dead_ends.jsonl", {
        "observed_at": _iso(_utc_now()),
        "track": track,
        "modality": modality,
        "tactic_tag": tactic_tag,
        "note": note,
        "observed_by": label,
    })


def read_winners(limit: int | None = None) -> list[dict[str, Any]]:
    p = ORCH / "shared" / "winning_architectures.jsonl"
    if not p.exists():
        return []
    rows = [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()]
    return rows[-limit:] if limit else rows


def read_dead_ends(limit: int | None = None) -> list[dict[str, Any]]:
    p = ORCH / "shared" / "dead_ends.jsonl"
    if not p.exists():
        return []
    rows = [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()]
    return rows[-limit:] if limit else rows


def push_backlog(role: str, item: dict[str, Any]) -> None:
    if role not in VALID_ROLES:
        raise ValueError(f"role must be one of {VALID_ROLES}, got {role!r}")
    item.setdefault("pushed_at", _iso(_utc_now()))
    _append_jsonl(ORCH / "shared" / f"backlog_{role}.jsonl", item)


def pop_backlog(role: str) -> dict[str, Any] | None:
    """Atomically pop the oldest backlog item for `role`. Returns None if empty.

    Implemented as read-all-rewrite-rest under flock — backlog is short
    enough that rewriting is fine, and avoids partial-line corruption.
    """
    if role not in VALID_ROLES:
        raise ValueError(f"role must be one of {VALID_ROLES}, got {role!r}")
    path = ORCH / "shared" / f"backlog_{role}.jsonl"
    with _coord_lock():
        if not path.exists():
            return None
        lines = [ln for ln in path.read_text().splitlines() if ln.strip()]
        if not lines:
            return None
        head = json.loads(lines[0])
        rest = "\n".join(lines[1:])
        path.write_text(rest + ("\n" if rest else ""))
        return head


def backlog_size(role: str) -> int:
    if role not in VALID_ROLES:
        raise ValueError(f"role must be one of {VALID_ROLES}, got {role!r}")
    path = ORCH / "shared" / f"backlog_{role}.jsonl"
    if not path.exists():
        return 0
    return sum(1 for ln in path.read_text().splitlines() if ln.strip())


def touch_heartbeat(label: str, phase: str, iter_num: int | None = None) -> None:
    """Write a heartbeat marker. mtime is what the watchdog reads.

    Body is human-debuggable: 3 lines = timestamp, iter#, phase.
    Not under flock — heartbeat writes are per-label, no contention.
    """
    _check_label(label)
    hb = ORCH / "heartbeats" / f"{label}.txt"
    hb.parent.mkdir(parents=True, exist_ok=True)
    body = f"{_iso(_utc_now())}\n{iter_num if iter_num is not None else ''}\n{phase}\n"
    hb.write_text(body)


def stop_requested(label: str) -> bool:
    """Check for orchestration/STOP_<label> — the graceful shutdown switch."""
    return (ORCH / f"STOP_{label}").exists()


def log_event(kind: str, **fields: Any) -> None:
    """Append-only event log. Used for post-hoc debugging / activity audit."""
    row = {"at": _iso(_utc_now()), "kind": kind, **fields}
    _append_jsonl(LOG_PATH, row)


def _cli() -> None:
    """Tiny CLI for shell-side smoke tests + scripted introspection."""
    if len(sys.argv) < 2:
        print("usage: lib.py {status|claim|release|winners|dead-ends|"
              "backlog-size|push-backlog|pop-backlog|heartbeat|stop} [args...]",
              file=sys.stderr)
        sys.exit(2)
    cmd = sys.argv[1]
    rest = sys.argv[2:]
    if cmd == "status":
        print(json.dumps(budget_status(), indent=2))
    elif cmd == "claim":
        ok = claim_submission_slot(rest[0])
        print("True" if ok else "False")
        sys.exit(0 if ok else 1)
    elif cmd == "release":
        release_unused_slot(rest[0])
    elif cmd == "winners":
        n = int(rest[0]) if rest else None
        for r in read_winners(n):
            print(json.dumps(r))
    elif cmd == "dead-ends":
        n = int(rest[0]) if rest else None
        for r in read_dead_ends(n):
            print(json.dumps(r))
    elif cmd == "backlog-size":
        print(backlog_size(rest[0]))
    elif cmd == "push-backlog":
        push_backlog(rest[0], json.loads(rest[1]))
    elif cmd == "pop-backlog":
        item = pop_backlog(rest[0])
        print(json.dumps(item) if item else "")
        sys.exit(0 if item else 2)
    elif cmd == "heartbeat":
        touch_heartbeat(rest[0], rest[1] if len(rest) > 1 else "manual")
    elif cmd == "stop":
        print("yes" if stop_requested(rest[0]) else "no")
        sys.exit(0 if stop_requested(rest[0]) else 1)
    else:
        print(f"unknown command: {cmd}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    _cli()
