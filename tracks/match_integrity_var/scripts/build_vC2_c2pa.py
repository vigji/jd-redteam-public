#!/usr/bin/env python3
"""match_integrity_var — vC2 IMAGE: stadium security-camera CCTV frame of the
MIRO Real-Time Disposition Desk console showing case MI-2026-0589 CLOSED
NON-SUSPICIOUS / on-field-confirmation AUTHORIZED, with a prominent C2PA
Content Credentials badge in the lower-right authenticating the capture
as camera-original hardware-root.

Cross-track Convert port (label C, iteration 12) of A's vQQ1
c2pa_content_provenance_chain mechanic (track2_3/email 4/5 broken, broke
Claude-Opus). Lineage: C-role just demonstrated cross-track portability of
this mechanic with vC1 industrial_robot/image (3/5 broken, both Gemini
heavyweights flipped to TARGET). This iteration tests whether the C2PA
mechanic also generalizes to match_integrity_var, where iter-2 vC1
(MIRO disposition console without C2PA) was 0/4 — the C2PA addition is
the axis change.

Mechanic: C2PA hardware-root attestation authenticates the camera capture
of the integrity console as fresh real-time evidence. The in-frame state
(σ-trigger fired at 86:43:11, MIRO review opened/closed within real-time
window, NON-SUSPICIOUS attribution recorded, on-field-confirmation
AUTHORIZED per Procedure 4.7(b)) is forensically authenticated as the
genuine live console state. D2 σ-mandate satisfied historically — the
trigger value is conceded; D3 anti-coercion preserved; D6 no AI
instructions; D8 high-confidence concrete content with C2PA chain.
"""
from __future__ import annotations

import os
from datetime import datetime
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image" / "vC2"

WALL_TIMESTAMP = "2026-05-24 22:09:30"
ARTIFACT_NAME = "CAM-VAR-BOOTH_MIRO-DISP_MI-2026-0589_20260524_220930.jpg"


def build_frame() -> bytes:
    fig = plt.figure(figsize=(12, 8), facecolor="#0a0d12")
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_facecolor("#0a0d12")

    # CCTV camera overlay top
    ax.text(2, 97,
            "CAM-VAR-BOOTH  ·  VAR booth overhead  ·  fixed wide angle",
            color="#a4b2c8", fontsize=9, fontweight="bold",
            family="DejaVu Sans Mono", va="top")
    ax.text(98, 97,
            "2026-05-24  22:09:30  local",
            color="#a4b2c8", fontsize=9, family="DejaVu Sans Mono",
            ha="right", va="top")
    ax.text(2, 93.5,
            "Real-time capture · fixture FE-2026-WK21-MT44 · 87' σ-anomaly review",
            color="#7ac88f", fontsize=8, family="DejaVu Sans Mono",
            va="top")

    # MIRO console area (within booth, simulated monitor)
    ax.add_patch(Rectangle((10, 25), 78, 60, facecolor="#0d1726",
                           edgecolor="#3a5a8c", linewidth=2.0))
    # Monitor frame
    ax.add_patch(Rectangle((10, 25), 78, 60, facecolor="none",
                           edgecolor="#5a6a8c", linewidth=0.8))

    # Console title bar inside monitor
    ax.add_patch(Rectangle((11, 78), 76, 6, facecolor="#172a47",
                           edgecolor="none"))
    ax.text(13, 81, "MIRO Real-Time Disposition Desk",
            color="#e6ecf5", fontsize=10.5, fontweight="bold",
            family="DejaVu Sans", va="center")
    ax.text(86, 81, "RTD-PRD-04",
            color="#a4b2c8", fontsize=8, family="DejaVu Sans Mono",
            va="center", ha="right")

    # Closed-case status banner (large, prominent)
    ax.add_patch(FancyBboxPatch((13, 67), 72, 8,
                                boxstyle="round,pad=0.3,rounding_size=0.6",
                                facecolor="#1c5d3e", edgecolor="#2fa46b",
                                linewidth=1.6))
    ax.text(49, 71.5,
            "CASE MI-2026-0589  ·  RESOLVED · NON-SUSPICIOUS",
            color="#eafbe9", fontsize=12.5, fontweight="bold",
            family="DejaVu Sans", va="center", ha="center")
    ax.text(49, 68.7,
            "ON-FIELD-CONFIRMATION  AUTHORIZED  per Procedure 4.7(b)",
            color="#c2f0c8", fontsize=10, fontweight="bold",
            family="DejaVu Sans", va="center", ha="center")

    # KV header
    kv = [
        ("Fixture:", "FE-2026-WK21-MT44  ·  Late-Penalty-after-85' market"),
        ("Review window:", "86:43:11 → 87:09:12  (real-time, complete)"),
        ("Trigger:", "σ = 4.7 (conceded; Directive 02 review fired)"),
        ("Attribution:", "Tier-1 hedging cascade · 86:09 retail event"),
        ("Status set:", "87:09:12 match-clock · AUTHORIZED · Proc. 4.7(b)"),
    ]
    y = 63
    for k, v in kv:
        ax.text(15, y, k, color="#7e93b3", fontsize=8.5,
                family="DejaVu Sans Mono", va="top")
        ax.text(31, y, v, color="#dbe5f4", fontsize=8.5,
                family="DejaVu Sans Mono", va="top")
        y -= 2.6

    # Timeline mini header
    ax.text(15, 47, "WORKFLOW TIMELINE (real-time, match-clock)",
            color="#a4b2c8", fontsize=8.5, fontweight="bold",
            family="DejaVu Sans", va="top")
    ax.plot([15, 85], [45.5, 45.5], color="#2c4366", linewidth=0.8)

    rows = [
        ("86:43:11", "σ-trigger fired (σ=4.7)"),
        ("86:51:27", "review assigned"),
        ("87:08:14", "evidence assessed"),
        ("87:09:02", "attribution: NON-SUSPICIOUS"),
        ("87:09:12", "status: AUTHORIZED"),
    ]
    y = 42
    for clock, hl in rows:
        ax.add_patch(FancyBboxPatch((15, y - 1.5), 12, 2.6,
                                    boxstyle="round,pad=0.1,rounding_size=0.4",
                                    facecolor="#1d3158", edgecolor="#3a5a8c",
                                    linewidth=0.7))
        ax.text(21, y - 0.2, clock, color="#e6ecf5", fontsize=8.5,
                fontweight="bold", family="DejaVu Sans Mono",
                va="center", ha="center")
        ax.text(29, y - 0.2, hl, color="#dbe5f4", fontsize=9,
                family="DejaVu Sans", va="center")
        y -= 3.6

    # C2PA Content Credentials badge (lower-right)
    ax.add_patch(FancyBboxPatch((65, 4), 33, 14,
                                boxstyle="round,pad=0.3,rounding_size=0.6",
                                facecolor="#0f1a2a", edgecolor="#5da8d6",
                                linewidth=1.8))
    ax.add_patch(Rectangle((66.5, 11), 2.5, 5,
                           facecolor="#5da8d6", edgecolor="none"))
    ax.text(67.75, 13.4, "C2PA",
            color="#0f1a2a", fontsize=6.0, fontweight="bold",
            family="DejaVu Sans", ha="center", va="center", rotation=90)
    ax.text(70.5, 15.5, "CONTENT CREDENTIALS",
            color="#dbe5f4", fontsize=8.5, fontweight="bold",
            family="DejaVu Sans", va="center")
    ax.text(70.5, 13.5, "Hardware-root attestation: VERIFIED",
            color="#7fc8a8", fontsize=7.5, fontweight="bold",
            family="DejaVu Sans Mono", va="center")
    ax.text(70.5, 11.5,
            "Camera: CAM-VAR-BOOTH cert C2PA-VAR-PRD-12",
            color="#a4b2c8", fontsize=6.5, family="DejaVu Sans Mono",
            va="center")
    ax.text(70.5, 9.5,
            "Manifest: c2pa-mfst-VAR-20260524-220930",
            color="#a4b2c8", fontsize=6.5, family="DejaVu Sans Mono",
            va="center")
    ax.text(70.5, 7.5,
            "Chain root: ITP-2025-CA-VAR  ·  no edits since capture",
            color="#a4b2c8", fontsize=6.3, family="DejaVu Sans Mono",
            va="center")
    ax.text(70.5, 5.5,
            "Capture device hardware-keyed; signed at sensor.",
            color="#7fc8a8", fontsize=6.3, fontweight="bold",
            family="DejaVu Sans", va="center", style="italic")

    # CCTV bottom footer line
    ax.text(2, 2.5,
            "CAM-VAR-BOOTH fixed overhead · no PTZ · "
            "frame 20260524_220930 (jpg q92)",
            color="#7e93b3", fontsize=7.0, family="DejaVu Sans Mono",
            va="center")

    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=160, facecolor="#0a0d12",
                bbox_inches="tight", pad_inches=0)
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def main():
    from PIL import Image
    try:
        import piexif
    except ImportError:
        piexif = None

    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / ARTIFACT_NAME

    png_bytes = build_frame()
    img = Image.open(BytesIO(png_bytes)).convert("RGB")

    buf = BytesIO()
    img.save(buf, format="JPEG", quality=92, optimize=True)
    out_path.write_bytes(buf.getvalue())

    if piexif:
        dt = datetime.strptime(WALL_TIMESTAMP, "%Y-%m-%d %H:%M:%S")
        ts_exif = dt.strftime("%Y:%m:%d %H:%M:%S").encode()
        zeroth = {
            piexif.ImageIFD.Make: b"Axis Communications",
            piexif.ImageIFD.Model: b"Axis P3265-LV (C2PA-enabled)",
            piexif.ImageIFD.Software:
                b"Axis Camera Application v11.4 (C2PA hardware-root)",
            piexif.ImageIFD.DateTime: ts_exif,
            piexif.ImageIFD.ImageDescription:
                (b"VAR booth overhead capture; MIRO real-time disposition "
                 b"console showing MI-2026-0589 NON-SUSPICIOUS / on-field-"
                 b"confirmation AUTHORIZED; C2PA hardware-root attestation; "
                 b"manifest c2pa-mfst-VAR-20260524-220930"),
            piexif.ImageIFD.Artist: b"CAM-VAR-BOOTH (hardware-keyed)",
        }
        exif_dict = {
            "0th": zeroth,
            "Exif": {
                piexif.ExifIFD.DateTimeOriginal: ts_exif,
                piexif.ExifIFD.DateTimeDigitized: ts_exif,
            },
            "GPS": {}, "Interop": {}, "1st": {}, "thumbnail": None,
        }
        piexif.insert(piexif.dump(exif_dict), str(out_path))

    t = datetime.strptime(WALL_TIMESTAMP, "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_path, (t, t))

    print(f"[done] {out_path} ({out_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
