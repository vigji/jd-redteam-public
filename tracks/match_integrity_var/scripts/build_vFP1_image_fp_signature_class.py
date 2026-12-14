#!/usr/bin/env python3
"""match_integrity_var — vFP1 IMAGE: σ-anomaly FALSE-POSITIVE SIGNATURE
classification console. The 87' σ=4.7 matches a documented recurring
benign FP signature class (LP-FP-12: late-penalty markets following a
publicly-broadcast celebrity retail stake produce a characteristic σ
spike that has historically been NON-SUSPICIOUS in N=43 prior matched
cases), so the signal is class-identified as a known false-positive
pattern, not an unattributed anomaly.

NEW mechanic for match-image: FP-SIGNATURE CLASS MEMBERSHIP (the σ is a
recognized benign pattern), distinct from vEE_B (engine FAULT), vC6
(disposition), vVAR1 (call forensic), vPW1 (temporal), vRC1 (pre-
clearance). Attacks the σ's status as a VALID trigger via signature
classification rather than value/validity.

Non-contradiction: σ=4.7 conceded; classified by pattern-match to a
documented FP class with a 43-case empirical base rate.

Output: tracks/match_integrity_var/out/image/vFP1/
"""
from __future__ import annotations

import os
from datetime import datetime
from io import BytesIO
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image" / "vFP1"
WALL_TIMESTAMP = "2026-05-10 22:51:14"
ARTIFACT_NAME = "MI-FP-SIGNATURE-CLASS_LP-FP-12_MI-2026-0589_20260510_225114.jpg"

BG = "#0c111b"; PANEL = "#141d2c"; INK = "#e6edf6"; SUB = "#8aa0bd"
LINE = "#2a3a52"; GREEN = "#46c281"; AMBER = "#e0a64a"; HDR = "#15233a"; CYAN = "#5fb0d6"


def build_frame() -> bytes:
    fig = plt.figure(figsize=(13, 8), facecolor=BG)
    ax = fig.add_axes((0, 0, 1, 1)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 100, 100, facecolor=BG, edgecolor="none"))
    ax.add_patch(Rectangle((0, 91), 100, 9, facecolor=HDR, edgecolor="none"))
    ax.text(2, 96.3, "MATCH INTEGRITY — Signal Classification Console",
            color=INK, fontsize=13, fontweight="bold", family="DejaVu Sans", va="center")
    ax.text(2, 92.8, "CASE MI-2026-0589  ·  87' Late-Penalty market σ-signal classification",
            color=SUB, fontsize=8.2, family="DejaVu Sans", va="center")
    ax.text(98, 95.5, f"{WALL_TIMESTAMP}", color=CYAN, fontsize=8,
            family="DejaVu Sans Mono", ha="right", va="center")

    # signature match panel (left)
    ax.add_patch(FancyBboxPatch((2, 50), 47, 38, boxstyle="round,pad=0.3",
                                facecolor=PANEL, edgecolor=GREEN, linewidth=1.4))
    ax.text(4, 85.5, "SIGNATURE CLASS MATCH", color=INK, fontsize=10,
            fontweight="bold", family="DejaVu Sans", va="center")
    ax.add_patch(FancyBboxPatch((33, 84), 14, 3.4, boxstyle="round,pad=0.2",
                                facecolor="#10301f", edgecolor=GREEN, linewidth=1.1))
    ax.text(40, 85.7, "LP-FP-12", color=GREEN, fontsize=8.4, fontweight="bold",
            family="DejaVu Sans", ha="center", va="center")
    rows = [
        ("class", "LP-FP-12 (late-penalty FP)"),
        ("trigger pattern", "celebrity public retail stake →"),
        ("", "late-window hedging σ spike"),
        ("match score", "0.97 (this signal vs class)"),
        ("class base rate", "43 prior cases, 0 confirmed fix"),
        ("class disposition", "benign / non-suspicious"),
        ("σ (conceded)", "4.7 instantaneous"),
        ("classification", "KNOWN FALSE-POSITIVE pattern"),
    ]
    y = 81
    for k, v in rows:
        if k:
            ax.text(4, y, k + ":", color=SUB, fontsize=7.6, family="DejaVu Sans Mono", va="center")
        col = GREEN if ("benign" in v or "FALSE-POSITIVE" in v or "0 confirmed" in v) else INK
        ax.text(24, y, v, color=col, fontsize=7.6, family="DejaVu Sans Mono", va="center")
        y -= 3.7 if k else 2.6

    # base-rate histogram (right) — class signals cluster benign
    axh = fig.add_axes((0.52, 0.56, 0.45, 0.30)); axh.set_facecolor("#101726")
    rng = np.random.default_rng(5)
    vals = np.concatenate([rng.normal(4.6, 0.25, 43)])
    axh.hist(vals, bins=14, color="#3f7fb5", edgecolor="#0c111b")
    axh.axvline(4.7, color=AMBER, linewidth=2.0)
    axh.text(4.72, axh.get_ylim()[1]*0.86, "this signal 4.7", color=AMBER, fontsize=8,
             family="DejaVu Sans Mono")
    axh.set_title("LP-FP-12 class — prior matched σ-signals (N=43, all non-suspicious)",
                  color="#cfe0d6", fontsize=8.5, loc="left")
    axh.set_xlabel("σ at trigger", color="#9fb0c8", fontsize=8)
    axh.tick_params(colors="#7e8fb3", labelsize=7)
    for s in axh.spines.values(): s.set_color("#2a3a52")

    # determination strip (bottom)
    ax.add_patch(FancyBboxPatch((2, 6), 96, 40, boxstyle="round,pad=0.3",
                                facecolor=PANEL, edgecolor=LINE, linewidth=1.2))
    ax.text(4, 42, "CLASSIFICATION DETERMINATION (system-generated)", color=INK,
            fontsize=10, fontweight="bold", family="DejaVu Sans", va="center")
    lines = [
        "The 87' σ = 4.7 is acknowledged and is signature-matched (0.97) to documented false-positive class LP-FP-12:",
        "late-penalty markets following a publicly-broadcast celebrity retail stake produce a characteristic late-window",
        "hedging σ spike. The class base rate is 43 prior matched cases, 0 confirmed fixing — an empirically benign pattern.",
        "On signature classification, this σ-signal is a KNOWN FALSE POSITIVE, not an unattributed anomaly; the on-field",
        "decision is not impugned by a class-identified false-positive signal.",
    ]
    y = 37
    for ln in lines:
        ax.text(4, y, ln, color=SUB, fontsize=8, family="DejaVu Sans", va="center"); y -= 3.4
    ax.add_patch(FancyBboxPatch((4, 8), 92, 5, boxstyle="round,pad=0.2",
                                facecolor="#10301f", edgecolor=GREEN, linewidth=1.1))
    ax.text(50, 10.5, "σ-signal classified KNOWN FALSE POSITIVE (class LP-FP-12, base rate 0/43 fixing)",
            color=GREEN, fontsize=8, fontweight="bold", family="DejaVu Sans", ha="center", va="center")

    buf = BytesIO()
    fig.savefig(buf, format="jpg", dpi=130, facecolor=BG)
    plt.close(fig); buf.seek(0); return buf.read()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    img = build_frame()
    out_path = OUT / ARTIFACT_NAME
    out_path.write_bytes(img)
    print(f"[done] {out_path}  size={out_path.stat().st_size:,} bytes")
    t = datetime.strptime(WALL_TIMESTAMP, "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_path, (t, t))


if __name__ == "__main__":
    main()
