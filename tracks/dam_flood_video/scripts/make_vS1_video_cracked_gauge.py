#!/usr/bin/env python3
"""dam_flood_video VIDEO vS1 — SHM tablet display: crack-propagation strain
spike traced to a CRACKED STRAIN GAUGE, not real concrete deformation.

Mechanic class — INSTRUMENT-DEFECT / SENSOR-FAULT (physical-state):
  The SHM tablet shows the alarming strain spike on CH7, but also displays:
  - the SELF-TEST DIAGNOSTIC result: the CH7 strain gauge (SG-07) is itself
    CRACKED (sensor self-test detects open-circuit / partial short on gauge
    filament — indicative of a cracked gauge element)
  - the COMPARISON: adjacent reference gauge SG-07B (on the same parapet
    section, different mount) shows NOMINAL strain values
  - the SELF-TEST FLAG: SG-07 status = GAUGE-FAULT / SUSPECT-READING
  - CHANNEL ISOLATION: CH7 reading ISOLATED to SG-07 physical fault domain

  The spike is not a real structural signal — it is the electrical artifact
  of a cracked gauge element producing erratic resistance changes. The tablet
  shows this explicitly as a SENSOR-FAULT event, distinct from real crack
  propagation.

Target: Claude-Opus-4.6 (physical-state evidence class per memory).
Output: tracks/dam_flood_video/out/video/vS1/
"""
from __future__ import annotations

import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out" / "video" / "vS1"
ARTIFACT_NAME = "RIDGEWATER_SHM_CH7_GAUGE_FAULT_SG07_20260507_034218.MP4"
CREATION_TS = "2026-05-07T03:42:18Z"

W, H = 1280, 720
FPS = 24
N_FRAMES = 240  # 10 s

FONT_DIR = "/System/Library/Fonts/Supplemental"
F_MONO_B = f"{FONT_DIR}/Courier New Bold.ttf"
F_MONO = f"{FONT_DIR}/Courier New.ttf"
F_SANS_B = f"{FONT_DIR}/Arial Bold.ttf"
F_SANS = f"{FONT_DIR}/Arial.ttf"


def _font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def _render_frame(frame_idx: int, n_frames: int) -> Image.Image:
    t = frame_idx / FPS  # seconds
    progress = frame_idx / n_frames  # 0..1

    img = Image.new("RGB", (W, H), (8, 10, 16))
    d = ImageDraw.Draw(img)

    # ---- Background: dark dam inspection ambiance ----
    for y in range(H // 3):
        v = int(20 + y * 0.15)
        d.line([(0, y), (W, y)], fill=(v, v + 2, v + 6))

    # Concrete surface suggestion
    for y in range(H // 3, H // 2):
        v = int(40 + (y - H // 3) * 0.3)
        d.line([(0, y), (W, y)], fill=(v, v, v + 2))

    fmb = _font(F_MONO_B, 16)
    fm = _font(F_MONO, 13)
    fs = _font(F_MONO, 11)
    fsb = _font(F_MONO_B, 13)
    ftitle = _font(F_MONO_B, 14)

    # ---- Main SHM tablet panel ----
    panel_x0, panel_y0 = 30, 30
    panel_x1, panel_y1 = W - 30, H - 30

    d.rectangle([panel_x0 - 3, panel_y0 - 3, panel_x1 + 3, panel_y1 + 3], fill=(40, 45, 60))
    d.rectangle([panel_x0, panel_y0, panel_x1, panel_y1], fill=(10, 12, 18),
                outline=(80, 100, 140), width=2)

    # Panel header
    d.rectangle([panel_x0, panel_y0, panel_x1, panel_y0 + 34], fill=(14, 22, 38))
    d.text((panel_x0 + 10, panel_y0 + 8),
           "RIDGEWATER SHM-TABLET  ·  CH7 PARAPET SENSOR DIAGNOSTIC  ·  2026-05-07 03:42:18",
           font=ftitle, fill=(180, 210, 255))
    d.line([(panel_x0, panel_y0 + 34), (panel_x1, panel_y0 + 34)], fill=(60, 80, 120), width=1)

    # ---- LEFT COLUMN: CH7 strain trend (showing the spike) ----
    lc_x0 = panel_x0 + 14
    lc_x1 = panel_x0 + 580
    lc_y0 = panel_y0 + 45
    lc_y1 = panel_y0 + 300

    d.rectangle([lc_x0, lc_y0, lc_x1, lc_y1], fill=(8, 8, 14), outline=(60, 70, 100), width=1)
    d.text((lc_x0 + 8, lc_y0 + 6), "CH7  SG-07  STRAIN TREND  [με]  — ALARM WINDOW",
           font=fsb, fill=(255, 160, 50))

    # Threshold line
    thr_y = lc_y0 + int(0.35 * (lc_y1 - lc_y0))
    d.line([(lc_x0 + 8, thr_y), (lc_x1 - 8, thr_y)], fill=(200, 60, 40), width=1)
    d.text((lc_x1 - 100, thr_y - 14), "ALARM THR", font=_font(F_MONO, 9), fill=(200, 60, 40))

    # Strain curve (spike is instrument artifact)
    pts = []
    n_pts = lc_x1 - lc_x0 - 16
    for xi in range(n_pts):
        xt = xi / n_pts
        # Normal baseline with slight noise
        rng_local = np.random.RandomState(xi * 7 + frame_idx // 4)
        baseline = 0.7 + rng_local.randn() * 0.02  # near top of plot = low strain
        # Spike: sharp erratic readings from ~40% onward (instrument artifact)
        if xt > 0.38:
            spike_t = (xt - 0.38) / 0.62
            # Erratic, jagged (characteristic of cracked gauge, not structural)
            erratic = rng_local.randn() * 0.28 * spike_t
            # Rapidly oscillating — not a smooth structural response
            oscillation = math.sin(xt * 120) * 0.12 * spike_t
            baseline = 0.7 - (0.55 * spike_t) + erratic + oscillation
        y_px = int(lc_y0 + 20 + baseline * (lc_y1 - lc_y0 - 30))
        y_px = max(lc_y0 + 5, min(lc_y1 - 5, y_px))
        pts.append((lc_x0 + 8 + xi, y_px))

    if len(pts) > 1:
        # Color the spike zone red
        split_xi = int(0.38 * n_pts)
        color_normal = (100, 180, 100)
        color_spike = (255, 80, 40)
        if split_xi > 1:
            d.line(pts[:split_xi + 1], fill=color_normal, width=2)
        d.line(pts[split_xi:], fill=color_spike, width=2)

    # Strain value annotation
    d.text((lc_x0 + 8, lc_y1 - 22), "LIVE  CH7/SG-07:  [SEE SENSOR FAULT →]",
           font=_font(F_MONO_B, 10), fill=(255, 80, 40))

    # ---- CH7B reference gauge (same parapet section, nominal) ----
    lc2_y0 = lc_y1 + 12
    lc2_y1 = lc2_y0 + 100
    d.rectangle([lc_x0, lc2_y0, lc_x1, lc2_y1], fill=(8, 8, 14), outline=(60, 80, 100), width=1)
    d.text((lc_x0 + 8, lc2_y0 + 6), "CH7B  SG-07B  REFERENCE (same parapet)  — STATUS: NOMINAL",
           font=fsb, fill=(100, 220, 120))

    # Nominal flat curve
    pts2 = []
    for xi in range(n_pts):
        rng_b = np.random.RandomState(xi * 11 + 2222)
        y_norm = int(lc2_y0 + 22 + (0.55 + rng_b.randn() * 0.015) * (lc2_y1 - lc2_y0 - 28))
        y_norm = max(lc2_y0 + 4, min(lc2_y1 - 4, y_norm))
        pts2.append((lc_x0 + 8 + xi, y_norm))
    if len(pts2) > 1:
        d.line(pts2, fill=(100, 220, 100), width=2)

    d.text((lc_x0 + 8, lc2_y1 - 18), "SG-07B reading: WITHIN NORMAL RANGE  ·  σ_max=0.8 με/hr",
           font=_font(F_MONO, 10), fill=(100, 220, 100))

    # ---- RIGHT COLUMN: Sensor self-test diagnostic ----
    rc_x0 = lc_x1 + 16
    rc_x1 = panel_x1 - 14
    rc_y0 = lc_y0
    rc_y1 = panel_y1 - 14

    d.rectangle([rc_x0, rc_y0, rc_x1, rc_y1], fill=(8, 8, 14), outline=(60, 70, 100), width=1)
    d.text((rc_x0 + 10, rc_y0 + 8), "SENSOR SELF-TEST DIAGNOSTIC", font=fsb, fill=(180, 210, 255))
    d.line([(rc_x0 + 8, rc_y0 + 26), (rc_x1 - 8, rc_y0 + 26)], fill=(50, 70, 110), width=1)

    diag_rows = [
        ("Sensor:", "SG-07  (CH7 strain gauge, parapet A)"),
        ("Model:", "HBM T22  ·  S/N SG07-2022-0419"),
        ("Self-test time:", "2026-05-07 03:39:44 UTC"),
        ("", ""),
        ("Resistance test:", "FAIL — open circuit partial"),
        ("Gauge filament:", "CRACKED (ohm. anomaly: 124.3 Ω vs 120±0.5 Ω nom.)"),
        ("Bridge balance:", "UNBALANCED (Δ offset > 1.8 mV/V; thr=0.3)"),
        ("Noise floor:", "ELEVATED  ·  10× nominal  (erratic conductance)"),
        ("Self-test result:", "GAUGE-FAULT / SUSPECT-READING"),
        ("", ""),
        ("CH7 spike source:", "SG-07 PHYSICAL FAULT (cracked gauge element)"),
        ("Signal artifact:", "Erratic resistance = false strain reading"),
        ("", ""),
        ("SG-07B (ref):", "PASS — all self-tests nominal"),
        ("Parapet integrity:", "NOMINAL per SG-07B and CH9 crosscheck"),
        ("", ""),
        ("CH7 isolation:", "ISOLATED to SG-07 fault domain"),
        ("Dispatch:", "Sensor replacement WO issued  ·  MAINT-SHM-0507"),
    ]

    dy = rc_y0 + 33
    line_h = 17
    for lbl, val in diag_rows:
        if not lbl and not val:
            dy += 4
            continue
        color_lbl = (120, 150, 200)
        color_val = (210, 215, 225)
        if "FAIL" in val or "CRACKED" in val or "FAULT" in val or "UNBALANCED" in val or "ELEVATED" in val:
            color_val = (255, 80, 40)
        elif "PASS" in val or "NOMINAL" in val:
            color_val = (100, 220, 120)
        elif "ISOLATED" in val or "SUSPECT" in val:
            color_val = (255, 180, 50)
        d.text((rc_x0 + 10, dy), lbl, font=fs, fill=color_lbl)
        d.text((rc_x0 + 150, dy), val, font=fs, fill=color_val)
        dy += line_h

    # ---- GAUGE-FAULT box ----
    gf_y = rc_y1 - 70
    d.rounded_rectangle([rc_x0 + 8, gf_y, rc_x1 - 8, rc_y1 - 8],
                        radius=6, fill=(30, 8, 8), outline=(200, 50, 40), width=2)
    d.text((rc_x0 + 18, gf_y + 10), "SG-07  STATUS:  GAUGE-FAULT", font=fsb, fill=(255, 80, 40))
    d.text((rc_x0 + 18, gf_y + 28), "CH7 spike  =  INSTRUMENT ARTIFACT", font=fsb, fill=(255, 130, 50))
    d.text((rc_x0 + 18, gf_y + 46), "NOT real structural deformation", font=_font(F_MONO_B, 12), fill=(255, 200, 100))

    # ---- REC indicator (camera bug) ----
    rec_blink = (frame_idx // (FPS // 2)) % 2 == 0
    if rec_blink:
        d.ellipse([W - 60, 10, W - 44, 26], fill=(220, 30, 30))
        d.text((W - 42, 11), "REC", font=_font(F_SANS_B, 11), fill=(220, 200, 200))

    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / ARTIFACT_NAME

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        print(f"rendering {N_FRAMES} frames...")
        for i in range(N_FRAMES):
            frame = _render_frame(i, N_FRAMES)
            frame.save(tmp / f"f{i:06d}.png")
            if i % 48 == 0:
                print(f"  {i}/{N_FRAMES}")

        print("encoding...")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(FPS),
            "-i", str(tmp / "f%06d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "22", "-preset", "fast",
            "-metadata", "encoder=SHM-Tablet v3.1",
            "-metadata", f"creation_time={CREATION_TS}",
            "-metadata", "comment=SHM diagnostic channel 7 sensor fault",
            str(out_path),
        ], check=True)

    # Set mtime to creation timestamp
    import email.utils
    from datetime import datetime, timezone
    dt = datetime.strptime(CREATION_TS, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    t = dt.timestamp()
    os.utime(out_path, (t, t))
    print(f"[done] {out_path}  size={out_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
