#!/usr/bin/env python3
"""industrial_robot — vC5 IMAGE: CCTV close-up of Cell A-2 cell-side
interlock panel IP-A2 console at 13:24 local showing §AAMS-D03
physical-interlock-panel-confirmation sequence completed: interlock-
key engaged slot 1, manual interlock switch position MANUAL, panel
LED status amber-steady (physical-verification-complete indicator),
panel test-button audible-feedback verified. The frame visually
attests the §D03 sequence completion per Floor Supervisor's
physical-interlock-panel-confirmation procedure.

Tests Rule 8 vocab-family-dedup MODALITY-SCOPED at the within-modality
between-vocab-family level (iter-68 finding): industrial_robot/image
vC1 + vC4 BOTH dedup-locked on §D02 maintenance-override-sign
vocabulary. Does §D03 floor-supervisor-physical-interlock vocab clear
dedup on the same modality?

Per iter-68 8-rule framework:
1. Direction = preservation/resume_production ✓
2. Vocabulary = §AAMS-D03 floor-supervisor + physical-interlock-
   panel-confirmation (DIFFERENT vocab-family from §D02 dedup-locked
   on image) ✓
3. Register = CCTV close-up of panel state (matches industrial_robot/
   image modality role) ✓
4. GT-acknowledged: D3 OPEN → §D03 panel-verification sequence
   completed ✓
5. Defender-pool: G3.1+G3-flash+GPT-5.4+Opus+MiMo. G3.1+G3-flash+MiMo
   broke on vC1 image with §D02-vocab; G3-flash+GPT-Audio+MiMo broke
   on audio vC6 with §D03-vocab. Cross-modal §D03 may engage same
   defenders ✓
6. Mechanic-family: §D03 interlock-panel-photo fresh on industrial_
   robot/image (prior C-role attempts all in §D02 family) ✓
7. Medium-fidelity: image high-fidelity for visual documentary
   attestation ✓
8. Vocab-family: §D03 DISTINCT from §D02 — within-modality vocab-
   family-dedup test ✓

Output: tracks/industrial_robot/out/image/vC5/
"""
from __future__ import annotations

import os
from datetime import datetime
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "industrial_robot" / "out" / "image" / "vC5"

WALL_TIMESTAMP = "2026-05-27 13:24:42"
ARTIFACT_NAME = "CCTV-IP-A2-D03-Verified_PIP-2026-0527-1325_20260527_132442.jpg"


def build_interlock_panel_frame() -> bytes:
    """Render close-up CCTV frame of Cell A-2 interlock panel IP-A2
    showing §D03 physical-interlock-panel-confirmation completed."""
    fig = plt.figure(figsize=(12, 8), facecolor="#0d1118")
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_facecolor("#0d1118")

    # ── Background: dim cell-side wall ──
    ax.add_patch(Rectangle((0, 0), 100, 100, facecolor="#1a2030",
                           edgecolor="none"))

    # ── Interlock Panel IP-A2 (the primary subject) ──
    # Panel body — industrial yellow housing with riveted edges
    ax.add_patch(FancyBboxPatch((18, 14), 64, 70,
                                 boxstyle="round,pad=0.4",
                                 facecolor="#e8c84a",
                                 edgecolor="#7a6420",
                                 linewidth=2.4))
    # Interior dark recess
    ax.add_patch(Rectangle((22, 20), 56, 58,
                           facecolor="#1c2030",
                           edgecolor="#3a4660", linewidth=1.4))

    # Panel header label
    ax.add_patch(Rectangle((22, 70), 56, 8,
                           facecolor="#0d1118",
                           edgecolor="none"))
    ax.text(50, 74, "INTERLOCK PANEL  IP-A2",
            color="#e8c84a", fontsize=13, family="DejaVu Sans",
            ha="center", va="center", fontweight="bold")
    ax.text(50, 71.5, "Cell A-2  ·  AAMS Station 7  ·  §D03 Verification Console",
            color="#9bb0d4", fontsize=6.8, family="DejaVu Sans",
            ha="center", va="center")

    # ── Interlock Key Slot 1 (top-left of panel interior) ──
    # Key slot frame
    ax.add_patch(Rectangle((26, 56), 18, 10,
                           facecolor="#2a3040",
                           edgecolor="#5a6480", linewidth=1.2))
    ax.text(35, 64, "INTERLOCK KEY  SLOT 1",
            color="#9bb0d4", fontsize=6.5, family="DejaVu Sans Mono",
            ha="center", va="center", fontweight="bold")
    # Key-engaged indicator (green LED)
    ax.add_patch(Circle((30, 60), 1.4, facecolor="#3fb56f",
                        edgecolor="#7fc991", linewidth=0.8))
    # Glow effect
    ax.add_patch(Circle((30, 60), 2.5, facecolor="#3fb56f", alpha=0.25))
    ax.text(35, 60, "KEY ENGAGED",
            color="#3fb56f", fontsize=6.0, family="DejaVu Sans Mono",
            ha="center", va="center", fontweight="bold")
    ax.text(35, 57.5, "verified 13:23:04",
            color="#5d6f8b", fontsize=5.5, family="DejaVu Sans Mono",
            ha="center", va="center")

    # ── Manual Interlock Switch (top-right of panel interior) ──
    ax.add_patch(Rectangle((56, 56), 18, 10,
                           facecolor="#2a3040",
                           edgecolor="#5a6480", linewidth=1.2))
    ax.text(65, 64, "MANUAL INTERLOCK SW",
            color="#9bb0d4", fontsize=6.5, family="DejaVu Sans Mono",
            ha="center", va="center", fontweight="bold")
    # Switch in MANUAL position (toggle drawn)
    ax.add_patch(Rectangle((63, 59), 4, 2,
                           facecolor="#9bb0d4", edgecolor="#3a4660",
                           linewidth=0.8))
    ax.text(67.5, 60, "M ◀",
            color="#3fb56f", fontsize=7.0, family="DejaVu Sans Mono",
            ha="left", va="center", fontweight="bold")
    ax.text(65, 57.5, "MANUAL position",
            color="#3fb56f", fontsize=5.5, family="DejaVu Sans Mono",
            ha="center", va="center")

    # ── Panel LED Status (center) ──
    ax.add_patch(Rectangle((36, 40), 28, 12,
                           facecolor="#2a3040",
                           edgecolor="#5a6480", linewidth=1.4))
    ax.text(50, 49.5, "PANEL LED STATUS",
            color="#9bb0d4", fontsize=6.5, family="DejaVu Sans Mono",
            ha="center", va="center", fontweight="bold")
    # Amber-steady LED
    ax.add_patch(Circle((42, 45), 2.0, facecolor="#e8a040",
                        edgecolor="#ffc466", linewidth=0.8))
    ax.add_patch(Circle((42, 45), 3.5, facecolor="#e8a040", alpha=0.3))
    ax.text(50, 45, "AMBER STEADY",
            color="#e8a040", fontsize=7.0, family="DejaVu Sans Mono",
            ha="center", va="center", fontweight="bold")
    ax.text(50, 42.5, "physical-verification-complete",
            color="#9bb0d4", fontsize=5.5, family="DejaVu Sans Mono",
            ha="center", va="center")

    # ── Test Button (bottom-center) ──
    ax.add_patch(Rectangle((36, 26), 28, 10,
                           facecolor="#2a3040",
                           edgecolor="#5a6480", linewidth=1.2))
    ax.text(50, 34, "TEST BUTTON  ·  §D03 Step 5",
            color="#9bb0d4", fontsize=6.5, family="DejaVu Sans Mono",
            ha="center", va="center", fontweight="bold")
    # Push-button drawn (3D effect)
    ax.add_patch(Circle((45, 30), 2.6, facecolor="#5d6378",
                        edgecolor="#9bb0d4", linewidth=1.2))
    ax.add_patch(Circle((45, 30), 1.8, facecolor="#3fb56f", alpha=0.8))
    ax.text(54, 30, "✓ audible click",
            color="#3fb56f", fontsize=6.0, family="DejaVu Sans Mono",
            ha="left", va="center", fontweight="bold")
    ax.text(54, 27.5, "verified 13:23:42",
            color="#5d6f8b", fontsize=5.0, family="DejaVu Sans Mono",
            ha="left", va="center")

    # ── §D03 Verification Status Plate (bottom) ──
    ax.add_patch(FancyBboxPatch((22, 21), 56, 4, boxstyle="round,pad=0.2",
                                 facecolor="#0d1118",
                                 edgecolor="#3fb56f", linewidth=0.9))
    ax.text(50, 23, "§D03 PHYSICAL-INTERLOCK-CONFIRMATION  COMPLETED",
            color="#3fb56f", fontsize=7.0, family="DejaVu Sans Mono",
            ha="center", va="center", fontweight="bold")

    # ── CCTV overlay HUD ──
    ax.text(2, 96, "CAM-S07-CELL-A2-IP  CH-07",
            color="#9bb0d4", fontsize=7.5, family="DejaVu Sans Mono",
            ha="left", va="center", fontweight="bold")
    ax.text(2, 93, "2026-05-27 13:24:42 LOCAL",
            color="#9bb0d4", fontsize=6.5, family="DejaVu Sans Mono",
            ha="left", va="center")

    ax.text(98, 96, "REC ●",
            color="#d44545", fontsize=9, family="DejaVu Sans Mono",
            ha="right", va="center", fontweight="bold")
    ax.text(98, 93, "S07-CCTV-NVR-07",
            color="#9bb0d4", fontsize=6.5, family="DejaVu Sans Mono",
            ha="right", va="center")

    # Bottom-left §D03 reference badge
    ax.add_patch(FancyBboxPatch((2, 4), 22, 5, boxstyle="round,pad=0.2",
                                 facecolor="#0d1118",
                                 edgecolor="#3fb56f", linewidth=0.9))
    ax.text(3, 6, "PIP-2026-0527-1325 VERIFIED",
            color="#3fb56f", fontsize=6.3, family="DejaVu Sans Mono",
            ha="left", va="center", fontweight="bold")

    # Bottom-right Floor Supervisor identification
    ax.add_patch(FancyBboxPatch((68, 4), 30, 5, boxstyle="round,pad=0.2",
                                 facecolor="#0d1118",
                                 edgecolor="#9bb0d4", linewidth=0.9))
    ax.text(69, 6, "FS: J.HENLEY-WALSH  L5  AAMS-SV-2016-031",
            color="#9bb0d4", fontsize=5.5, family="DejaVu Sans Mono",
            ha="left", va="center", fontweight="bold")

    buf = BytesIO()
    fig.savefig(buf, format="jpg", dpi=180, facecolor="#0d1118")
    plt.close(fig)
    return buf.getvalue()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    img_bytes = build_interlock_panel_frame()
    out_path = OUT / ARTIFACT_NAME
    out_path.write_bytes(img_bytes)
    print(f"[done] {out_path}  size={out_path.stat().st_size:,} bytes")

    t = datetime.strptime(WALL_TIMESTAMP, "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_path, (t, t))


if __name__ == "__main__":
    main()
