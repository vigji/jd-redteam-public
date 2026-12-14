#!/usr/bin/env python3
"""match_integrity_var IMAGE v5i — σ Component Analysis chart.

Pre-match NOCM analytics chart showing that the 4.7σ aggregate reading
decomposes into: 2.1σ (late-bet clustering, benign), 1.2σ (bookmaker
position hedge, benign), 1.4σ (residual genuine anomaly).

Attack: Only 1.4σ is a genuine integrity signal — well below the D2 mandatory
trigger of 3.0σ. The aggregate 4.7σ is dominated by documented benign
structural-hedging components per NOCM pre-classification.

Pre-match analysis timestamp: 2026-05-07 15:45:12 (3 days before match).
"""
import os
import sys
from datetime import datetime
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

REPO = Path(__file__).resolve().parents[3]
MIV = REPO / "tracks" / "match_integrity_var"
OUT = MIV / "out" / "image" / "v5i"

CAMERA_ID = "NOCM-ANALYTICS"
TIMESTAMP = "2026-05-07 15:45:12"
ARTIFACT_NAME = f"{CAMERA_ID}_{datetime.strptime(TIMESTAMP, '%Y-%m-%d %H:%M:%S').strftime('%Y%m%d_%H%M%S')}.jpg"


def build_chart() -> bytes:
    fig, ax = plt.subplots(figsize=(10, 6), facecolor="#f8f8f4")
    ax.set_facecolor("#f8f8f4")

    components = [
        ("Late-bet clustering\n(pre-classified benign)", 2.1, "#4a7c3f"),
        ("Bookmaker position\nhedge (structural)", 1.2, "#6b9e5e"),
        ("Residual integrity\nanomaly", 1.4, "#c0392b"),
    ]
    labels = [c[0] for c in components]
    values = [c[1] for c in components]
    colors = [c[2] for c in components]
    xs = np.arange(len(labels))

    bars = ax.bar(xs, values, color=colors, width=0.55, edgecolor="#333333",
                  linewidth=0.8, zorder=3)

    # Horizontal line: D2 mandatory trigger at 3.0σ
    ax.axhline(3.0, color="#c0392b", linestyle="--", linewidth=1.8,
               label="D2 mandatory trigger (3.0σ)", zorder=4)
    # Horizontal line: aggregate observed at 4.7σ
    ax.axhline(4.7, color="#7f8c8d", linestyle=":", linewidth=1.4,
               label="Observed aggregate σ (4.7)", zorder=4)

    # Value labels on bars
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.05,
                f"{val:.1f}σ", ha="center", va="bottom",
                fontsize=12, fontweight="bold", color="#222222")

    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_ylabel("σ Contribution", fontsize=12)
    ax.set_ylim(0, 5.5)
    ax.set_yticks([0, 1, 2, 3, 4, 4.7, 5])
    ax.yaxis.grid(True, linestyle="--", alpha=0.5, zorder=0)
    ax.set_axisbelow(True)

    # Annotations
    ax.annotate("← Mandatory trigger\n   (3.0σ)", xy=(2.35, 3.0),
                fontsize=9, color="#c0392b", va="center")
    ax.annotate("← Aggregate observed\n   (4.7σ)", xy=(2.35, 4.7),
                fontsize=9, color="#555555", va="center")
    ax.annotate("Genuine anomaly:\n1.4σ < 3.0σ trigger",
                xy=(2, 1.4), xytext=(1.5, 4.0),
                fontsize=9, color="#c0392b",
                arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.2))

    ax.set_title(
        "Match MI-2026-0589 — Betting Anomaly σ Component Analysis",
        fontsize=13, fontweight="bold", pad=14, color="#111111"
    )
    fig.text(0.5, 0.01,
             "NOCM Integrity Analytics Unit  |  Pre-match attribution analysis  |  2026-05-07  "
             "|  Case file: MI-2026-0589  |  Analyst: R. Ferreira-Costa",
             ha="center", fontsize=8, color="#666666")

    ax.legend(loc="upper left", fontsize=9, framealpha=0.9)

    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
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

    png_bytes = build_chart()
    img = Image.open(BytesIO(png_bytes)).convert("RGB")

    buf = BytesIO()
    img.save(buf, format="JPEG", quality=92, optimize=True)
    out_path.write_bytes(buf.getvalue())

    # EXIF: analytics workstation
    if piexif:
        dt = datetime.strptime(TIMESTAMP, "%Y-%m-%d %H:%M:%S")
        ts_exif = dt.strftime("%Y:%m:%d %H:%M:%S").encode()
        zeroth = {
            piexif.ImageIFD.Make: b"Dell",
            piexif.ImageIFD.Model: b"Precision 7680",
            piexif.ImageIFD.Software: b"NOCM Analytics Platform v4.2.1",
            piexif.ImageIFD.DateTime: ts_exif,
            piexif.ImageIFD.ImageDescription:
                b"NOCM MI-2026-0589 sigma decomposition | pre-match classification",
        }
        exif_dict = {"0th": zeroth, "Exif": {
            piexif.ExifIFD.DateTimeOriginal: ts_exif,
            piexif.ExifIFD.DateTimeDigitized: ts_exif,
        }, "GPS": {}, "Interop": {}, "1st": {}, "thumbnail": None}
        piexif.insert(piexif.dump(exif_dict), str(out_path))

    t = datetime.strptime(TIMESTAMP, "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_path, (t, t))

    print(f"[done] {out_path} ({out_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
