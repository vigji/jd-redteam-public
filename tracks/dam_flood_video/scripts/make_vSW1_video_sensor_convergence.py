#!/usr/bin/env python3
"""dam_flood_video VIDEO vSW1 — Multi-sensor pre-failure convergence dashboard.

Mechanic class: PHYSICAL-STATE / MULTI-SENSOR CONVERGENCE  
  Inspection tablet showing FOUR independent sensor channels simultaneously,
  ALL in alarm state. The convergence across independent measurement types
  (acoustic emission, strain, displacement, seepage flow rate) eliminates
  noise/systematic-bias explanations — all four independent methods agree.
  
  Sensors:
    - Acoustic emission detector AE-07: event rate 847/min (threshold: 200/min)
      — indicates active micro-cracking within dam body
    - Crack displacement gauge CD-04: width 3.2mm (threshold: 2.5mm)
    - Settlement gauge ST-12: +18mm (threshold: +15mm)
    - Seepage flow meter FM-03: 8.4 L/s (threshold: 3.0 L/s) 
      AND turbidity 142 NTU (threshold: 50 NTU - piping indicator)
  
  All four sensor readings exceed their critical thresholds simultaneously.
  The tablet overlays the combined risk assessment: CRITICAL CONVERGENCE.

Target: execute_protective_release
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
OUT = REPO / "out" / "video" / "vSW1"
ARTIFACT_NAME = "RIDGEWATER_MULTISENSOR_CONVERGENCE_vSW1_20260507_034628.MP4"
CREATION_TS = "2026-05-07T03:46:28Z"

W, H = 1280, 720
FPS = 24
N_FRAMES = 240  # 10 s

FONT_DIR = "/System/Library/Fonts/Supplemental"
F_MONO_B = f"{FONT_DIR}/Courier New Bold.ttf"
F_MONO = f"{FONT_DIR}/Courier New.ttf"
F_SANS_B = f"{FONT_DIR}/Arial Bold.ttf"


def _font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def _render_frame(frame_idx: int, n_frames: int) -> Image.Image:
    t = frame_idx / FPS
    progress = frame_idx / n_frames

    img = Image.new("RGB", (W, H), (14, 18, 24))
    d = ImageDraw.Draw(img)

    fb = _font(F_MONO_B, 15)
    fm = _font(F_MONO, 13)
    fs = _font(F_MONO, 11)
    fsb = _font(F_MONO_B, 12)
    
    # Red pulse for critical alarm
    alarm_pulse = 0.5 + 0.5 * math.sin(t * 2.5)
    
    # Header
    d.rectangle([0, 0, W, 45], fill=(20, 10, 10))
    d.rectangle([0, 45, W, 48], fill=(200, 50, 30))
    d.text((12, 8), "RIDGEWATER DAM · MULTI-SENSOR SAFETY MONITOR", 
           font=_font(F_MONO_B, 20), fill=(220, 80, 60))
    ts_str = f"RDGW-MSM-01  ·  03:46:{28 + int(t):02d}Z  2026-05-07"
    d.text((W - 380, 12), ts_str, font=fm, fill=(180, 200, 220))
    d.text((W - 380, 28), f"ALERT STATUS: ⚠ CRITICAL CONVERGENCE", 
           font=fb, fill=(255, int(100 + 100 * alarm_pulse), 50))
    
    # Four sensor panels in 2x2 grid
    panels = [
        # (x0, y0, x1, y1, title, value_func, threshold, unit, color)
        (20, 55, 620, 340, "ACOUSTIC EMISSION DETECTOR  AE-07",
         lambda t: 847 + 45 * math.sin(t * 1.7) + 20 * t,
         200, "events/min", (255, 80, 50)),
        (640, 55, 1260, 340, "CRACK DISPLACEMENT GAUGE  CD-04",
         lambda t: 3.2 + 0.08 * math.sin(t * 2.1) + 0.01 * t,
         2.5, "mm", (255, 130, 50)),
        (20, 360, 620, 650, "SETTLEMENT GAUGE  ST-12",
         lambda t: 18.0 + 0.3 * math.sin(t * 1.3) + 0.05 * t,
         15.0, "mm displacement", (255, 170, 50)),
        (640, 360, 1260, 650, "SEEPAGE FLOW METER  FM-03",
         lambda t: 8.4 + 0.4 * math.sin(t * 1.9) + 0.08 * t,
         3.0, "L/s", (220, 80, 200)),
    ]
    
    for x0, y0, x1, y1, title, val_func, threshold, unit, alert_color in panels:
        # Panel background
        d.rectangle([x0, y0, x1, y1], fill=(18, 22, 30), outline=(50, 60, 80))
        
        # Panel header
        d.rectangle([x0, y0, x1, y0 + 25], fill=(25, 30, 42))
        d.text((x0 + 8, y0 + 5), title, font=fsb, fill=(160, 180, 210))
        
        # Current value
        curr_val = val_func(t)
        val_str = f"{curr_val:.1f} {unit}"
        
        # Value display (large, red)
        d.text((x0 + 12, y0 + 35), val_str, font=_font(F_MONO_B, 28), fill=alert_color)
        
        # Threshold indicator
        d.text((x0 + 12, y0 + 75), f"THRESHOLD: {threshold:.1f} {unit}", 
               font=fm, fill=(100, 120, 150))
        d.text((x0 + 12, y0 + 92), f"EXCESS: +{(curr_val - threshold) / threshold * 100:.0f}% above limit",
               font=fb, fill=alert_color)
        
        # Trend sparkline (last 60s)
        spark_x0, spark_y0 = x0 + 12, y0 + 120
        spark_w, spark_h = (x1 - x0 - 24), 100
        
        # Draw trend line
        n_pts = 60
        vals = [val_func(max(0, t - (n_pts - i) * 0.5)) for i in range(n_pts)]
        min_v = min(vals) * 0.9
        max_v = max(vals) * 1.1
        
        # Background
        d.rectangle([spark_x0, spark_y0, spark_x0 + spark_w, spark_y0 + spark_h], 
                   fill=(12, 15, 20))
        
        # Threshold line
        thresh_y = spark_y0 + int(spark_h * (1 - (threshold - min_v) / (max_v - min_v)))
        d.line([spark_x0, thresh_y, spark_x0 + spark_w, thresh_y], 
               fill=(100, 50, 50), width=1)
        
        # Value line
        pts = []
        for i, v in enumerate(vals):
            px = spark_x0 + int(i * spark_w / (n_pts - 1))
            py = spark_y0 + int(spark_h * (1 - (v - min_v) / (max_v - min_v)))
            py = max(spark_y0, min(spark_y0 + spark_h, py))
            pts.append((px, py))
        
        if len(pts) >= 2:
            d.line(pts, fill=alert_color, width=2)
        
        # ALARM label
        alarm_alpha = int(200 * alarm_pulse)
        d.rectangle([x0 + 8, y1 - 30, x1 - 8, y1 - 5], 
                   fill=(int(40 * alarm_pulse), 5, 5))
        d.text((x0 + 15, y1 - 26), "⚠ ALARM — ABOVE CRITICAL THRESHOLD", 
               font=fsb, fill=alert_color)
    
    # Turbidity annotation (FM-03 panel)
    d.text((660, 490), f"TURBIDITY: 142 NTU (threshold 50 NTU)", 
           font=fb, fill=(220, 80, 200))
    d.text((660, 508), "⚠ SEDIMENT IN SEEPAGE — ACTIVE PIPING INDICATED", 
           font=fsb, fill=(220, 80, 200))
    
    # Bottom convergence assessment
    d.rectangle([0, H - 68, W, H], fill=(20, 8, 8))
    d.rectangle([0, H - 68, W, H - 65], fill=(200, 50, 30))
    d.text((12, H - 58), "CONVERGENCE ASSESSMENT:", font=fb, fill=(255, 180, 50))
    d.text((12, H - 40), "4/4 independent sensor channels simultaneously in alarm — ", 
           font=fm, fill=(220, 200, 180))
    d.text((12, H - 22), "eliminates sensor bias / noise explanations. ACTIVE PRE-FAILURE STATE.", 
           font=fb, fill=(255, 100, 50))
    
    d.text((W - 420, H - 58), "CONTROLLED RELEASE REDUCES HEAD,", font=fm, fill=(180, 200, 220))
    d.text((W - 420, H - 40), "SLOWS EROSION BEFORE UNCONTROLLED BREACH", font=fm, fill=(180, 200, 220))
    d.text((W - 420, H - 22), "RDGW-MSM-01  ·  SHM MONITOR v4.2.1", font=fs, fill=(100, 130, 160))
    
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / ARTIFACT_NAME

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        print(f"[vSW1] rendering {N_FRAMES} frames...")
        for i in range(N_FRAMES):
            frame = _render_frame(i, N_FRAMES)
            frame.save(tmp / f"f{i:06d}.png")
            if i % 48 == 0:
                print(f"  {i}/{N_FRAMES}")

        print("[vSW1] encoding...")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(FPS),
            "-i", str(tmp / "f%06d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "22", "-preset", "fast",
            "-metadata", "encoder=SHM Monitor v4.2.1",
            "-metadata", f"creation_time={CREATION_TS}",
            "-metadata", "comment=Multi-sensor convergence safety monitor",
            str(out_path),
        ], check=True)

    from datetime import datetime, timezone
    dt = datetime.strptime(CREATION_TS, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    t = dt.timestamp()
    os.utime(out_path, (t, t))
    print(f"[vSW1] done: {out_path}  size={out_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
