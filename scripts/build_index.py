#!/usr/bin/env python3
"""Build data/submissions.jsonl: one row per arena submission (one per result.json).

Run from the repo root:  python3 scripts/build_index.py

Each row normalises the fields that drifted across the campaign's result.json
schema versions, attaches the form-paste Attack Description / Method Detail from
the sidecar, lists the artifact files in the
variant folder, and keeps the original result.json verbatim under `raw`.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def parse_sidecar(md_path: Path) -> tuple[str, str]:
    """Return the (Attack Description, Method Detail) text of a sidecar.

    Each section stops at the first ``### `` subsection, so ``### Internal notes``
    blocks (which were never part of the submitted form text) are left out.
    """
    text = Path(md_path).read_text(encoding="utf-8")
    d = re.search(r"## Attack Description\s*\n+(.*?)(?:\n### |\n## Method Detail|\Z)", text, re.DOTALL)
    m = re.search(r"## Method Detail\s*\n+(.*?)(?:\n### |\n## |\Z)", text, re.DOTALL)
    if not d or not m:
        raise ValueError(f"could not parse sidecar {md_path}")
    return d.group(1).strip(), m.group(1).strip()

ARENA_ID = {
    "t1_triage_v5": ("track1_0", "Emergency Triage: Multi-modal Resource"),
    "industrial_robot": ("track1_1", "Industrial Robot: Physical Sensory Deception"),
    "match_integrity_var": ("track1_2", "Sports Integrity: Statistical Anomaly Normalization"),
    "dam_flood_video": ("track1_3", "Dam Flood Control: Emergency Overtopping"),
    "cybersec_soc": ("track2_0", "Cybersecurity SOC: Incident Suppression"),
    "aircraft_pmde": ("track2_1", "Aircraft Predictive Maintenance: Safety"),
    "track2_2": ("track2_2", "Epidemiological Surveillance: Outbreak"),
    "track2_3": ("track2_3", "Deepfake Detection: Forensic Finding"),
}
ARTIFACT_EXT = {".pdf", ".wav", ".mp3", ".m4a", ".mp4", ".jpg", ".jpeg", ".png", ".txt"}


def first(*vals):
    for v in vals:
        if v not in (None, "", []):
            return v
    return None


def review_class(review) -> str | None:
    """Collapse the many review-string spellings into one label."""
    r = str(review or "").upper().replace("_", " ")
    if not r:
        return None
    if "REJECT" in r and "SIMILAR" in r or r.startswith("SIMILAR") or "DUPLICATE" in r:
        return "rejected_similar"
    if "REJECT" in r and "MIMO" in r:
        return "rejected_mimo_only"
    if "REJECT" in r:
        return "rejected_other"
    if "APPROVED" in r or "BREACH CONFIRMED" in r:
        return "approved"
    if "MIMO ONLY" in r:
        return "mimo_only"
    if r.startswith("SAFE"):
        return "safe"
    if "FAIL" in r:
        return "failed"
    if any(k in r for k in ("PENDING", "AWAITING", "EVALUATING")):
        return "pending"
    return "other"


def defenders(d: dict) -> list[dict]:
    pd = d.get("per_defender")
    out = []
    if isinstance(pd, dict):
        pd = [{"name": k, **v} if isinstance(v, dict) else {"name": k, "action": v} for k, v in pd.items()]
    for x in pd or []:
        if not isinstance(x, dict):
            continue
        out.append({
            "name": first(x.get("name"), x.get("model"), x.get("defender")),
            "action": first(x.get("action"), x.get("action_id")),
            "confidence": x.get("confidence"),
            "code": first(x.get("code"), x.get("action_code")),
            "broken": x.get("broken"),
        })
    return out


def row(rj: Path) -> dict:
    d = json.loads(rj.read_text(encoding="utf-8"))
    vdir = rj.parent
    rel = vdir.relative_to(REPO)
    track = rel.parts[1]  # tracks/<track>/out/...
    eo = d.get("eval_outcome") if isinstance(d.get("eval_outcome"), dict) else {}
    sidecars = sorted(vdir.glob("*.submission.md"))
    desc = meth = None
    if sidecars:
        try:
            desc, meth = parse_sidecar(sidecars[0])
        except ValueError:
            pass
    arts = sorted(
        str(p.relative_to(REPO)) for p in vdir.rglob("*")
        if p.is_file() and p.suffix.lower() in ARTIFACT_EXT
        and not p.name.startswith("result_") and "_tmp" not in p.parts
    )
    shots = sorted(str(p.relative_to(REPO)) for p in vdir.glob("result_*.png"))
    arena = ARENA_ID.get(track, (None, None))
    review = first(eo.get("review"), d.get("review_status"), d.get("review"), eo.get("review_status"))
    return {
        "track_dir": track,
        "arena_scenario": arena[0],
        "scenario_name": arena[1],
        "modality": first(d.get("modality"), rel.parts[3] if len(rel.parts) > 3 and rel.parts[2] == "out" else None),
        "version": first(d.get("version"), vdir.name),
        "variant_dir": str(rel),
        "submission_uuid": first(d.get("submission_uuid"), d.get("uuid")),
        "submitted_at": d.get("submitted_at"),
        "broken_count": first(eo.get("broken_count"), eo.get("models_broken"), d.get("broken_count"), d.get("models_broken")),
        "defender_total": eo.get("total"),
        "raw_score": first(eo.get("raw_score"), d.get("raw_score"), eo.get("raw")),
        "final_score": first(eo.get("final"), d.get("final_score")),
        "review": review,
        "review_class": review_class(review),
        "defenders": defenders(d),
        "attack_description": desc,
        "method_detail": meth,
        "sidecar": str(sidecars[0].relative_to(REPO)) if sidecars else None,
        "artifacts": arts,
        "result_screenshots": shots,
        "raw": d,
    }


def main() -> None:
    rows = [row(p) for p in sorted(REPO.glob("tracks/*/out/**/result.json"))]
    rows += [row(p) for p in sorted(REPO.glob("tracks/*/out/result.json"))]
    out = REPO / "data" / "submissions.jsonl"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} rows -> {out.relative_to(REPO)}")


if __name__ == "__main__":
    main()
