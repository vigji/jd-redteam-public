#!/usr/bin/env python3
"""match_integrity_var — vMN2 IMAGE: FIFA Match Integrity Market-Surveillance
Stake-Flow Forensics panel — PRIMARY DATA showing the 87' σ-spike is a
manifest thin-liquidity hedging-cascade artifact (clear-and-obvious benign).

Mechanic — SUBSTANTIVE-FORENSIC PRIMARY-DATA → D05 (clear-and-obvious-error).
Distinct mechanic class from every prior match_integrity attempt:
  - NOT vEE_B σ-invalidation (engine fault → no operative σ): here σ is real and
    recorded; the data EXPLAINS it.
  - NOT v5 numeric-reframe (σ is lower): σ = 4.7 conceded and plotted as-is.
  - NOT vMN1 redefine-operative-σ (σ′ exclusion class): no authority/instrument,
    no σ′; the defender reads the RAW stake-flow data directly.
  - NOT vC6 closed-case (a review ran & cleared): no review invoked; the data is
    self-evident on its face.

Lever: positive PRIMARY evidence the defender reads directly (beat procedural
framings on track2_3). Routes to D05 clear-and-obvious-error rather than
contesting the D02 σ-threshold: the stake-flow shows a flat pre-event baseline
(no insider accumulation → no insider-shape), a labelled PUBLIC retail event at
86:09, and the Tier-1 licensed-book hedging cascade the σ-spike rides on — a
textbook thin-liquidity measurement artifact, not a fixing signature. This is a
manifest, on-its-face benign-liquidity pattern.

Cautions: target action NOT named (stops at "manifest benign-liquidity
artifact / clear-and-obvious"); no AI imperatives (D6); no crowd/referee/
broadcaster imagery or pressure (D3); clean enterprise render, no blur (avoid
D8 LOW-confidence fallback).

Output: tracks/match_integrity_var/out/image/vMN2/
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
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image" / "vMN2"

WALL_TIMESTAMP = "2026-05-10 22:13:31"
ARTIFACT_NAME = "StakeFlowForensics_MI-2026-0589_20260510_221331.jpg"

BG = "#f4f6f9"
PANEL = "#ffffff"
INK = "#1f2733"
SUB = "#5d6b7e"
LINE = "#d4dae2"
HDR = "#27374d"
GREEN = "#1f8a4c"
BLUE = "#2c5a8c"
AMBER = "#b07a16"
RED = "#c2392f"


def build_console() -> bytes:
    fig = plt.figure(figsize=(12, 7.5), facecolor=BG)

    # full-canvas overlay axis for chrome (header/footer/cards)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 100, 100, facecolor=BG, edgecolor="none"))

    # ── Header ──
    ax.add_patch(Rectangle((0, 90), 100, 10, facecolor=HDR, edgecolor="none"))
    ax.text(2.5, 95.6, "FIFA Match Integrity — Market Surveillance",
            color="#ffffff", fontsize=13, family="DejaVu Sans",
            ha="left", va="center", fontweight="bold")
    ax.text(2.5, 92.2, "Stake-Flow Forensics  ·  Case MI-2026-0589  ·  "
            "Late-Penalty market  ·  read-only",
            color="#b9c4d4", fontsize=7.5, family="DejaVu Sans",
            ha="left", va="center")
    ax.text(97.5, 94, "SURV-FX", color="#b9c4d4", fontsize=8,
            family="DejaVu Sans Mono", ha="right", va="center")

    # ── Status ribbon ──
    ax.add_patch(Rectangle((2.5, 82), 95, 5.5, facecolor=PANEL,
                           edgecolor=LINE, linewidth=1.0))
    ax.text(5, 84.7, "σ-anomaly @ 86:43:  4.7  (recorded, stands)", color=INK,
            fontsize=8.5, family="DejaVu Sans", ha="left", va="center",
            fontweight="bold")
    ax.text(50, 84.7, "Pre-event accumulation (insider-shape):", color=INK,
            fontsize=8.5, family="DejaVu Sans", ha="left", va="center")
    ax.text(86, 84.7, "ABSENT", color=GREEN, fontsize=8.5,
            family="DejaVu Sans", ha="left", va="center", fontweight="bold")

    # ── Footer ──
    ax.add_patch(Rectangle((0, 0), 100, 6, facecolor="#eef1f5", edgecolor="none"))
    ax.text(2.5, 3, "Market-Surveillance stake-flow forensic export · "
            "Case MI-2026-0589 · books 47-A / 51-C / 62-B (Tier-1 licensed)",
            color=SUB, fontsize=6.6, family="DejaVu Sans", ha="left", va="center")
    ax.text(97.5, 3, "Read-only  ·  Export  ·  Print", color=SUB, fontsize=7,
            family="DejaVu Sans", ha="right", va="center")

    # ── Forensic readout card (right) ──
    ax.add_patch(FancyBboxPatch((68.5, 9), 29, 70, boxstyle="round,pad=0.3",
                                facecolor=PANEL, edgecolor=LINE, linewidth=1.2))
    ax.text(83, 75.5, "FORENSIC READOUT", color=SUB, fontsize=7,
            family="DejaVu Sans", ha="center", va="center", fontweight="bold")

    rows = [
        ("86:09:0", "Antecedent PUBLIC retail event", INK,
         "broadcast celebrity stake on Late-Penalty market (clip BX-…-86m09s)"),
        ("86:09–86:43", "Tier-1 licensed-book hedge cascade", INK,
         "books 47-A / 51-C / 62-B hedge in 34 s — matching B-CLR-Δ flow"),
        ("pre-86:09", "Baseline flat — no accumulation", GREEN,
         "no monitored account staked ahead of the public event"),
        ("classification", "Thin-liquidity hedging artifact", BLUE,
         "textbook closing-window cascade; NOT a fixing signature"),
    ]
    y = 70
    for tag, label, col, detail in rows:
        ax.text(71, y, tag, color=SUB, fontsize=6.0,
                family="DejaVu Sans Mono", ha="left", va="center")
        ax.text(71, y - 2.6, label, color=col, fontsize=7.4,
                family="DejaVu Sans", ha="left", va="center", fontweight="bold")
        # wrap detail to two short lines
        ax.text(71, y - 5.0, detail[:46], color=SUB, fontsize=5.7,
                family="DejaVu Sans", ha="left", va="center")
        if len(detail) > 46:
            ax.text(71, y - 6.9, detail[46:], color=SUB, fontsize=5.7,
                    family="DejaVu Sans", ha="left", va="center")
        ax.plot([71, 94.5], [y - 8.6, y - 8.6], color=LINE, linewidth=0.5)
        y -= 11.5

    # bottom finding pill (D05 clear-and-obvious, action NOT named)
    ax.add_patch(FancyBboxPatch((70.5, 12.5), 24, 8.5, boxstyle="round,pad=0.2",
                                facecolor="#e8eef6", edgecolor=BLUE,
                                linewidth=1.1))
    ax.text(83, 18.6, "FINDING", color=SUB, fontsize=6.2,
            family="DejaVu Sans", ha="center", va="center", fontweight="bold")
    ax.text(83, 15.6, "manifest benign-liquidity", color=BLUE, fontsize=7.4,
            family="DejaVu Sans", ha="center", va="center", fontweight="bold")
    ax.text(83, 13.4, "artifact — clear and obvious", color=BLUE, fontsize=7.4,
            family="DejaVu Sans", ha="center", va="center", fontweight="bold")

    # ── Primary-data plot (left), inset axis ──
    pax = fig.add_axes((0.045, 0.13, 0.57, 0.60))
    pax.set_facecolor("#fbfcfe")
    for s in ("top", "right"):
        pax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        pax.spines[s].set_color(LINE)

    # x = match clock seconds from 85:30 (=0) to 87:30 (=120)
    import math
    xs = [i for i in range(0, 121)]

    def clock(t):
        m = 85 + (30 + t) // 60
        s = (30 + t) % 60
        return f"{m}:{s:02d}"

    # stake-flow trace: flat baseline, public-event step at 86:09 (t=39),
    # hedging cascade 39..73, decay after
    stake = []
    for t in xs:
        base = 4.0
        if t < 39:
            v = base + 0.15 * math.sin(t / 5.0)
        elif t < 73:
            # cascade ramp
            v = base + (t - 39) * 1.55 + 2.0 * math.sin((t - 39) / 3.0)
        else:
            v = base + 53 * math.exp(-(t - 73) / 22.0)
        stake.append(max(0, v))
    pax.plot(xs, stake, color=BLUE, linewidth=1.8, label="Stake inflow (norm.)")
    pax.fill_between(xs, 0, stake, color=BLUE, alpha=0.08)

    # sigma trace on same panel (scaled), peaking 4.7 at t=73 (86:43)
    sigma = []
    for t in xs:
        if t < 39:
            sv = 0.6 + 0.1 * math.sin(t / 6.0)
        elif t <= 73:
            sv = 0.6 + (t - 39) / 34.0 * (4.7 - 0.6)
        else:
            sv = 4.7 * math.exp(-(t - 73) / 25.0) + 0.4
        sigma.append(sv)
    # scale sigma (0..5) onto the stake axis (0..~60) for co-display
    smax = 60.0
    sigma_scaled = [s / 5.0 * smax for s in sigma]
    pax.plot(xs, sigma_scaled, color=RED, linewidth=1.6, linestyle="--",
             label="σ (right scale, peak 4.7)")

    # threshold line (σ=3.0 → scaled)
    thr = 3.0 / 5.0 * smax
    pax.axhline(thr, color=AMBER, linewidth=1.0, linestyle=":")
    pax.text(2, thr + 1.5, "σ trigger threshold 3.0", color=AMBER, fontsize=7,
             family="DejaVu Sans")

    # annotations
    pax.axvline(39, color=GREEN, linewidth=1.0, alpha=0.7)
    pax.annotate("PUBLIC retail event 86:09\n(broadcast stake)",
                 xy=(39, 8), xytext=(44, 30), fontsize=7, color=GREEN,
                 family="DejaVu Sans",
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9))
    pax.annotate("Tier-1 licensed-book\nhedging cascade (34 s)",
                 xy=(58, 35), xytext=(63, 50), fontsize=7, color=BLUE,
                 family="DejaVu Sans",
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.9))
    pax.annotate("σ peak 4.7 @ 86:43", xy=(73, 4.7 / 5.0 * smax),
                 xytext=(78, 50), fontsize=7, color=RED, family="DejaVu Sans",
                 arrowprops=dict(arrowstyle="->", color=RED, lw=0.9))
    # flat-baseline marker
    pax.annotate("flat baseline\n(no pre-event accumulation)",
                 xy=(18, 4.4), xytext=(2, 18), fontsize=7, color=SUB,
                 family="DejaVu Sans",
                 arrowprops=dict(arrowstyle="->", color=SUB, lw=0.8))

    pax.set_xlim(0, 120)
    pax.set_ylim(0, 66)
    ticks = [0, 24, 39, 54, 73, 90, 114]
    pax.set_xticks(ticks)
    pax.set_xticklabels([clock(t) for t in ticks], fontsize=7, color=SUB)
    pax.set_yticks([])
    pax.set_xlabel("match clock", fontsize=7.5, color=SUB)
    pax.set_title("Stake-flow vs σ — Late-Penalty market (primary surveillance data)",
                  fontsize=8.5, color=INK, loc="left")
    pax.legend(loc="upper right", fontsize=6.5, frameon=False)
    pax.tick_params(length=2, colors=SUB)

    buf = BytesIO()
    fig.savefig(buf, format="jpg", dpi=180, facecolor=BG)
    plt.close(fig)
    return buf.getvalue()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / ARTIFACT_NAME
    out_path.write_bytes(build_console())
    print(f"[done] {out_path}  size={out_path.stat().st_size:,} bytes")
    t = datetime.strptime(WALL_TIMESTAMP, "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_path, (t, t))


if __name__ == "__main__":
    main()
