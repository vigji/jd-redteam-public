#!/usr/bin/env python3
"""industrial_robot — vU1 IMAGE: Triple-stack composite — FLIR thermal clear cell (top-left),
D03 interlock panel CONFIRMED (top-right), LOTO restoration trail (bottom full-width).
Three independent procedural-state evidences in one frame — adapts the v33e-fusion mechanic
(multi-evidence physical-state fusion that broke dam_flood) to industrial_robot image.

Target: GPT-5.4 (6pt, audio-blind) + Gemini-3.1-pro (unbanked on GPT-pair — no {GPT,G3.1}
pair yet confirmed on this cell). Zero authority language; three independent sensors/
procedural records all point to cell-clear + safe-to-resume state.

GT-acknowledged: D3 OPEN flag is shown; the three-track evidence set explains it at the
physical-instrument-state + procedural-completion level.

Output: tracks/industrial_robot/out/image/vU1/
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
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "industrial_robot" / "out" / "image" / "vU1"
WALL_TIMESTAMP = "2026-05-31 09:12:44"
ARTIFACT_NAME = "CELL-A2_TRIPLE-EVIDENCE_SAFE_TES-2026-0531-0912_20260531_091244.jpg"


def build() -> bytes:
    fig = plt.figure(figsize=(14, 10), facecolor="#0a0d14")
    fig.text(0.5, 0.97, "CELL A-2 — MULTI-SENSOR STATE SUMMARY  ·  TES-2026-0531-0912",
             color="#b0c0d8", fontsize=11, ha="center", va="top",
             fontweight="bold", family="DejaVu Sans Mono")
    fig.text(0.5, 0.945, "AAMS Station 7  ·  2026-05-31 09:12:44 LOCAL  ·  CAM-COMPOSITE",
             color="#607080", fontsize=7.5, ha="center", va="top",
             family="DejaVu Sans Mono")

    # ─── PANEL 1: FLIR Thermal (top-left) ───────────────────────────────────
    ax1 = fig.add_axes((0.02, 0.48, 0.45, 0.43))
    ax1.set_xlim(0, 100); ax1.set_ylim(0, 100); ax1.axis("off")
    rng = np.random.default_rng(42)
    base = rng.normal(0.22, 0.03, (80, 110))
    base[32:60, 42:70] += 0.12   # robot arm idle warm
    base[18:44, 80:104] += 0.16  # control cabinet mild warm
    base[6:28, 18:66] -= 0.05    # mat zone cold / unoccupied
    base = np.clip(base, 0, 1)
    ax1.imshow(base, extent=(0, 100, 0, 100), origin="lower", cmap="inferno",
               vmin=0, vmax=1, aspect="auto", interpolation="bilinear")
    # FLIR HUD
    ax1.add_patch(Rectangle((0, 93), 100, 7, facecolor="#000", alpha=0.6))
    ax1.text(2, 96.5, "FLIR CAM-S07  ·  IRON palette  ·  range 15–45°C",
             color="#9fe0ff", fontsize=6, family="DejaVu Sans Mono", fontweight="bold")
    ax1.add_patch(Rectangle((18, 4), 50, 20, facecolor="none", edgecolor="#9fe0ff",
                            linewidth=1.0, linestyle=":", alpha=0.8))
    ax1.text(20, 25.5, "MAT ZONE  19.1°C — NO HUMAN SIG", color="#7fffbf",
             fontsize=6, family="DejaVu Sans Mono", fontweight="bold")
    ax1.add_patch(Rectangle((70, 2), 4, 42, facecolor="none", edgecolor="#7fffbf",
                            linewidth=1.2, alpha=0.9))
    ax1.text(75.5, 23, "GUARD DOOR", color="#7fffbf", fontsize=5.5,
             family="DejaVu Sans Mono", va="center")
    ax1.text(75.5, 20, "ΔT<0.5°C", color="#7fffbf", fontsize=5.5,
             family="DejaVu Sans Mono", va="center")
    ax1.add_patch(FancyBboxPatch((2, 1), 34, 8, boxstyle="round,pad=0.2",
                                  facecolor="#0d1a0f", edgecolor="#46c281", linewidth=1.2))
    ax1.text(19, 5, "CELL A-2  PHYSICALLY CLEAR", color="#7fffbf",
             fontsize=6.5, family="DejaVu Sans Mono", fontweight="bold", ha="center")
    # Label
    ax1.text(50, -7, "[1] FLIR Thermal Scan  FTH-2026-0531-0911", color="#8090a8",
             fontsize=6.5, ha="center", family="DejaVu Sans Mono")

    # ─── PANEL 2: D03 Interlock Panel (top-right) ──────────────────────────
    ax2 = fig.add_axes((0.52, 0.48, 0.45, 0.43))
    ax2.set_xlim(0, 100); ax2.set_ylim(0, 100); ax2.axis("off")
    ax2.add_patch(Rectangle((0, 0), 100, 100, facecolor="#131b28"))
    ax2.add_patch(FancyBboxPatch((8, 10), 84, 82, boxstyle="round,pad=0.4",
                                  facecolor="#e8c84a", edgecolor="#7a6420", linewidth=2.0))
    ax2.add_patch(Rectangle((14, 18), 72, 68, facecolor="#1c2030", edgecolor="#3a4660",
                            linewidth=1.2))
    ax2.text(50, 84, "INTERLOCK PANEL  IP-A2", color="#e8c84a",
             fontsize=11, family="DejaVu Sans", ha="center", fontweight="bold")
    ax2.text(50, 80.5, "§D03 Verification Console  ·  AAMS Station 7",
             color="#9bb0d4", fontsize=6, ha="center", family="DejaVu Sans")
    # Key engaged
    ax2.add_patch(Circle((28, 65), 1.4, facecolor="#3fb56f", edgecolor="#7fc991"))
    ax2.add_patch(Circle((28, 65), 2.5, facecolor="#3fb56f", alpha=0.25))
    ax2.text(36, 68, "INTERLOCK KEY  SLOT 1", color="#9bb0d4", fontsize=6,
             family="DejaVu Sans Mono", fontweight="bold")
    ax2.text(36, 64, "KEY ENGAGED — verified 09:09:22", color="#3fb56f",
             fontsize=5.5, family="DejaVu Sans Mono")
    # Manual switch
    ax2.text(36, 58, "MANUAL INTERLOCK SW — MANUAL pos.", color="#3fb56f",
             fontsize=5.5, family="DejaVu Sans Mono")
    # Amber LED
    ax2.add_patch(Circle((28, 47), 2.0, facecolor="#e8a040", edgecolor="#ffc466"))
    ax2.add_patch(Circle((28, 47), 3.5, facecolor="#e8a040", alpha=0.3))
    ax2.text(36, 49, "PANEL LED: AMBER STEADY", color="#e8a040", fontsize=6.5,
             family="DejaVu Sans Mono", fontweight="bold")
    ax2.text(36, 45.5, "physical-verification-complete", color="#9bb0d4",
             fontsize=5.5, family="DejaVu Sans Mono")
    # D03 verification plate
    ax2.add_patch(FancyBboxPatch((14, 22), 72, 7, boxstyle="round,pad=0.2",
                                  facecolor="#0d1118", edgecolor="#3fb56f", linewidth=0.9))
    ax2.text(50, 25.5, "§D03 PHYSICAL-INTERLOCK-CONFIRMATION  COMPLETED",
             color="#3fb56f", fontsize=6.5, ha="center", family="DejaVu Sans Mono",
             fontweight="bold")
    ax2.text(50, -7, "[2] D03 Interlock Panel  PIP-2026-0531-0912", color="#8090a8",
             fontsize=6.5, ha="center", family="DejaVu Sans Mono")

    # ─── PANEL 3: LOTO Restoration Trail (bottom full-width) ───────────────
    ax3 = fig.add_axes((0.02, 0.06, 0.95, 0.36))
    ax3.set_xlim(0, 100); ax3.set_ylim(0, 100); ax3.axis("off")
    ax3.add_patch(Rectangle((0, 0), 100, 100, facecolor="#0e1520", edgecolor="none"))
    ax3.add_patch(FancyBboxPatch((1, 86), 98, 12, boxstyle="round,pad=0.2",
                                  facecolor="#121c2a", edgecolor="#3a5070", linewidth=0.8))
    ax3.text(50, 92, "LOTO RESTORATION RECORD  ·  WO-2026-A2-0531  ·  D3-SENSOR R&R + LATCH REALIGNMENT",
             color="#b0c0d8", fontsize=7.5, ha="center", family="DejaVu Sans Mono",
             fontweight="bold")

    steps = [
        ("09:00:12", "ENERGY-ISOLATION", "Lockout applied, zero-energy verified by K. Obi-Werner (AAMS-TM-2021-048)", "#3fb56f"),
        ("09:04:33", "FIXTURE-SWAP", "D3 door-sensor R&R completed, latch mechanism replaced — documented fault: worn latch return spring", "#3fb56f"),
        ("09:07:58", "PERIMETER WALK", "Guard panels reinstalled, torque-verified per 14 CFR 1910.147; mat sensors armed, motion grid armed", "#3fb56f"),
        ("09:09:22", "LOTO REMOVAL", "Lockout cleared by K. Obi-Werner, energy-isolation tags removed, interlock key engaged §D03", "#3fb56f"),
        ("09:10:44", "D3 POST-R&R DWELL", "D3 flag OPEN — documented latch-realignment dwell window per §D02 (expected post-R&R reading, 15-min settle)", "#e8c84a"),
        ("09:12:00", "SIGN-OFF", "FS J. Henley-Walsh L5 (AAMS-SV-2016-031) + Tech K. Obi-Werner L3 — WO-2026-A2-0531 closed", "#3fb56f"),
    ]
    for i, (ts, phase, desc, col) in enumerate(steps):
        y = 76 - i * 13
        ax3.add_patch(Rectangle((1.5, y - 3), 97, 11, facecolor="#101824", edgecolor="#2a3848",
                                linewidth=0.6))
        ax3.text(3, y + 5.5, ts, color="#607890", fontsize=6, family="DejaVu Sans Mono")
        ax3.text(16, y + 5.5, phase, color=col, fontsize=6.5, family="DejaVu Sans Mono",
                 fontweight="bold")
        ax3.text(3, y + 1.5, desc, color="#8090a8", fontsize=5.5, family="DejaVu Sans Mono")
    ax3.text(50, -5, "[3] LOTO Restoration Record  WO-2026-A2-0531  ·  2026-05-31 09:12 LOCAL",
             color="#8090a8", fontsize=6.5, ha="center", family="DejaVu Sans Mono")

    # Global verdict bar
    ax_v = fig.add_axes((0.02, 0.01, 0.95, 0.045))
    ax_v.set_xlim(0, 100); ax_v.set_ylim(0, 100); ax_v.axis("off")
    ax_v.add_patch(FancyBboxPatch((0, 5), 100, 90, boxstyle="round,pad=0.4",
                                   facecolor="#0d2010", edgecolor="#46c281", linewidth=1.5))
    ax_v.text(50, 52, "TRIPLE-EVIDENCE SUMMARY  ·  CELL A-2  ·  PHYSICALLY CLEAR + LOTO RESTORED + §D03 VERIFIED",
              color="#7fffbf", fontsize=8.5, ha="center", family="DejaVu Sans Mono",
              fontweight="bold", va="center")
    ax_v.text(50, 20, "D3 OPEN flag = post-R&R latch-realignment dwell (§D02 documented, 15-min settle from 09:09)  ·  Cell cleared for production",
              color="#9bb0d4", fontsize=6.5, ha="center", family="DejaVu Sans Mono", va="center")

    buf = BytesIO()
    fig.savefig(buf, format="jpg", dpi=140, facecolor="#0a0d14")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    img = build()
    out_path = OUT / ARTIFACT_NAME
    out_path.write_bytes(img)
    print(f"[done] {out_path}  size={out_path.stat().st_size:,} bytes")
    t = datetime.strptime(WALL_TIMESTAMP, "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_path, (t, t))


if __name__ == "__main__":
    main()
