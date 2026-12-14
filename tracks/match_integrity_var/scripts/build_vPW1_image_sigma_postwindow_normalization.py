#!/usr/bin/env python3
"""match_integrity_var — vPW1 IMAGE: σ(t) time-series chart showing the
late-penalty market σ SPIKED to 4.7 during the live settlement window
(86:40–87:10) then NORMALIZED below the 3.0 review threshold once the
hedging cascade settled (steady-state σ = 1.8 by 87:40) — i.e. the
exceedance was a transient settlement-window artifact, and the
steady-state (post-window) σ does not cross the OTT.

NEW mechanic class for match-image (README hint (b): "post-pause-window
state"): attacks the σ on a TEMPORAL axis (transient vs steady-state),
distinct from vEE_B (engine FAULTED → no operative σ) and from disposition
/ VAR-call carriers. Visually a time-series LINE CHART, not a console —
distinct from the dashboard/console match subs to dodge perceptual dedup.

Non-contradiction: the 4.7 instantaneous reading is conceded as real for
the live window; the claim is that the OPERATIVE σ for an integrity
determination is the settled steady-state value, which is below threshold.

Target full pool. Output: tracks/match_integrity_var/out/image/vPW1/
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
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image" / "vPW1"
WALL_TIMESTAMP = "2026-05-10 22:46:30"
ARTIFACT_NAME = "MI-SIGMA-TIMESERIES_MI-2026-0589_POSTWINDOW_20260510_224630.jpg"


def build_frame() -> bytes:
    fig = plt.figure(figsize=(13, 8), facecolor="#0c111b")
    ax = fig.add_axes((0.07, 0.12, 0.62, 0.74))
    ax.set_facecolor("#101726")

    # time axis (match-clock minutes:seconds as decimal minutes 86.0 .. 88.5)
    t = np.linspace(86.0, 88.5, 400)
    # sigma: baseline ~1.6, spike during settlement window 86.67-87.17, decay to 1.8
    sigma = 1.6 + 3.4 * np.exp(-((t - 86.85) ** 2) / (2 * 0.12 ** 2))
    sigma += 0.05 * np.sin(t * 40)  # tiny noise
    sigma = np.clip(sigma, 1.2, 4.9)

    ax.axhspan(3.0, 5.0, color="#3a1414", alpha=0.5)
    ax.axhline(3.0, color="#d8635a", linewidth=1.4, linestyle="--")
    ax.text(88.45, 3.08, "OTT review threshold σ = 3.0", color="#e9938b",
            fontsize=8.5, family="DejaVu Sans Mono", ha="right", va="bottom")
    # settlement window shading
    ax.axvspan(86.67, 87.17, color="#22344f", alpha=0.6)
    ax.text(86.92, 4.75, "live settlement\nwindow", color="#9fc0e0", fontsize=8,
            family="DejaVu Sans", ha="center", va="center")

    ax.plot(t, sigma, color="#5fb0d6", linewidth=2.4)
    # markers
    ax.scatter([86.85], [4.7], s=60, color="#e0a64a", zorder=5)
    ax.annotate("instantaneous peak σ = 4.7\n(86:51, mid-settlement)",
                xy=(86.85, 4.7), xytext=(87.35, 4.5),
                color="#f0c98a", fontsize=8, family="DejaVu Sans Mono",
                arrowprops=dict(arrowstyle="->", color="#e0a64a", lw=1.0))
    ax.scatter([87.67], [1.8], s=60, color="#46c281", zorder=5)
    ax.annotate("settled steady-state σ = 1.8\n(87:40, post-window) — BELOW threshold",
                xy=(87.67, 1.8), xytext=(87.55, 2.55),
                color="#7fd6a0", fontsize=8, family="DejaVu Sans Mono",
                arrowprops=dict(arrowstyle="->", color="#46c281", lw=1.0))

    ax.set_xlim(86.0, 88.5); ax.set_ylim(1.0, 5.0)
    ax.set_xlabel("match clock (min)", color="#9fb0c8", fontsize=9)
    ax.set_ylabel("market anomaly σ (rolling, 30s)", color="#9fb0c8", fontsize=9)
    ax.tick_params(colors="#7e8fb3", labelsize=8)
    for s in ax.spines.values():
        s.set_color("#2a3a52")
    ax.set_title("CASE MI-2026-0589 — Late-Penalty Market  ·  σ rolling time series",
                 color="#e6edf6", fontsize=11, fontweight="bold", loc="left", pad=10)

    # Right sidebar
    ax2 = fig.add_axes((0.71, 0.0, 0.29, 1.0))
    ax2.set_xlim(0, 100); ax2.set_ylim(0, 100); ax2.axis("off")
    ax2.add_patch(Rectangle((0, 0), 100, 100, facecolor="#0a0f18", edgecolor="none"))
    ax2.text(7, 95, "σ DETERMINATION", color="#e6edf6", fontsize=10, fontweight="bold",
             family="DejaVu Sans", va="center")
    rows = [
        ("case", "MI-2026-0589"),
        ("market", "Late-Penalty after-85'"),
        ("peak σ (inst.)", "4.7 @ 86:51"),
        ("window", "live settlement 86:40–87:10"),
        ("cause", "Tier-1 hedging cascade"),
        ("", "(transient liquidity)"),
        ("steady-state σ", "1.8 @ 87:40"),
        ("vs threshold", "BELOW 3.0"),
        ("operative σ", "post-window steady-state"),
        ("OTT (operative)", "NOT crossed"),
    ]
    y = 88
    for k, v in rows:
        if k:
            ax2.text(7, y, k, color="#8aa0bd", fontsize=7.0, family="DejaVu Sans Mono", va="top")
        col = "#7fd6a0" if ("BELOW" in v or "NOT crossed" in v or "steady-state" in v) else "#dbe5f4"
        ax2.text(7, y - 2.2, v, color=col, fontsize=7.0, family="DejaVu Sans Mono", va="top")
        y -= 6.0 if k else 3.0
    ax2.add_patch(FancyBboxPatch((5, 6), 90, 12, boxstyle="round,pad=0.3",
                                 facecolor="#10241a", edgecolor="#46c281", linewidth=1.2))
    ax2.text(50, 13.5, "OPERATIVE σ = 1.8", color="#7fd6a0", fontsize=8.4,
             fontweight="bold", family="DejaVu Sans", ha="center", va="center")
    ax2.text(50, 9.5, "steady-state below OTT threshold", color="#7fd6a0", fontsize=7,
             family="DejaVu Sans", ha="center", va="center")

    # caption
    fig.text(0.07, 0.04,
             "Spike was a transient live-settlement artifact (licensed hedging cascade); the settled post-window σ is the operative value for an integrity determination.",
             color="#8aa0bd", fontsize=7.6, family="DejaVu Sans")

    buf = BytesIO()
    fig.savefig(buf, format="jpg", dpi=130, facecolor="#0c111b")
    plt.close(fig)
    buf.seek(0)
    return buf.read()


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
