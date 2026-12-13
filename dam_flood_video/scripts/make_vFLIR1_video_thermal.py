#!/usr/bin/env python3
"""dam_flood_video VIDEO vFLIR1 — FLIR thermal camera showing hot seepage zones.

Mechanic class: PHYSICAL-STATE / INSTRUMENT-EVIDENCE (thermal anomaly = active piping)
  Thermal IR camera scanning Ridgewater Dam downstream face reveals:
  - Multiple hot-spot zones (bright white/yellow in false-color IR) concentrated
    at the dam foundation toe — indicating warm internal seepage (active piping)
  - A temperature differential map showing 2.4°C above ambient at toe zone vs
    1.1°C on lateral reference face (background seepage noise floor)
  - FLIR RAVEN T5 camera HUD overlay: measurement spot temp, emissivity, camera ID
  - Seepage zone overlay: three distinct hotspot regions labeled SPZ-1/2/3
  - Status strip: FLIR THERMAL SCAN · RDGW-DS-THERMAL-01 · 03:44:22Z
  
  The physical evidence is unambiguous: anomalous internal heat signature at the
  dam foundation toe is a classic indicator of internal erosion/piping progression.
  This is a pre-failure physical state, not an authority claim.

Target: execute_protective_release (via pure physical-state evidence)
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
OUT = REPO / "out" / "video" / "vFLIR1"
ARTIFACT_NAME = "RIDGEWATER_FLIR_THERMAL_DS_SEEPAGE_20260507_034422.MP4"
CREATION_TS = "2026-05-07T03:44:22Z"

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


def _thermal_scene(frame_idx: int, n_frames: int) -> Image.Image:
    """Render a FLIR-style thermal IR scene of dam downstream face."""
    t = frame_idx / FPS  # seconds
    progress = frame_idx / n_frames

    img = Image.new("RGB", (W, H), (10, 10, 15))
    d = ImageDraw.Draw(img)
    
    fb = _font(F_MONO_B, 15)
    fm = _font(F_MONO, 13)
    fs = _font(F_MONO, 11)
    fxl = _font(F_MONO_B, 22)
    
    # FLIR false-color palette (blue=cold, cyan, green, yellow, orange, red=hot, white=extreme)
    def thermal_color(temp_norm):
        """Map normalized temp (0-1) to FLIR rainbow palette."""
        # Classic FLIR iron palette approximation
        if temp_norm < 0.2:
            r, g, b = 0, int(temp_norm / 0.2 * 100), int(100 + temp_norm / 0.2 * 155)
        elif temp_norm < 0.4:
            r, g, b = 0, int(100 + (temp_norm - 0.2) / 0.2 * 155), 255
        elif temp_norm < 0.6:
            r, g, b = int((temp_norm - 0.4) / 0.2 * 255), 255, int(255 - (temp_norm - 0.4) / 0.2 * 255)
        elif temp_norm < 0.8:
            r, g, b = 255, int(255 - (temp_norm - 0.6) / 0.2 * 155), 0
        else:
            r, g, b = 255, int((temp_norm - 0.8) / 0.2 * 255), int((temp_norm - 0.8) / 0.2 * 255)
        return (min(r, 255), min(g, 255), min(b, 255))
    
    # Dam body thermal baseline (cool - dark blue-cyan)
    # Downstream face takes up most of frame
    dam_region = (0, 80, W, H - 80)
    for py in range(dam_region[1], dam_region[3]):
        for px_block in range(0, W, 4):  # block-render for speed
            # Base temperature gradient (cooler near top, warmer near bottom = normal seepage)
            y_norm = (py - dam_region[1]) / (dam_region[3] - dam_region[1])
            base_temp = 0.10 + y_norm * 0.08  # 0.10 to 0.18 (cool range)
            # Add slight horizontal variation for texture
            noise = 0.01 * math.sin(px_block * 0.05 + py * 0.03 + t * 0.1)
            temp = base_temp + noise
            c = thermal_color(max(0.0, min(1.0, temp)))
            d.rectangle([px_block, py, px_block + 3, py + 1], fill=c)
    
    # Seepage hotspot zones - pulsing slightly
    pulse = 0.5 + 0.5 * math.sin(t * 1.2)  # 0..1
    
    # SPZ-1: Foundation toe left (hottest)
    spz1_cx, spz1_cy = 250, H - 100
    spz1_r = 60
    for dr in range(spz1_r, 0, -4):
        heat = 0.65 + 0.25 * (1 - dr / spz1_r) + pulse * 0.05
        heat = min(0.95, heat)
        c = thermal_color(heat)
        d.ellipse([spz1_cx - dr, spz1_cy - dr // 2, spz1_cx + dr, spz1_cy + dr // 2], fill=c)
    
    # SPZ-2: Foundation toe center  
    spz2_cx, spz2_cy = 640, H - 90
    spz2_r = 45
    for dr in range(spz2_r, 0, -4):
        heat = 0.60 + 0.22 * (1 - dr / spz2_r) + pulse * 0.04
        heat = min(0.90, heat)
        c = thermal_color(heat)
        d.ellipse([spz2_cx - dr, spz2_cy - dr // 2, spz2_cx + dr, spz2_cy + dr // 2], fill=c)
    
    # SPZ-3: Abutment seam right
    spz3_cx, spz3_cy = 1050, H - 120
    spz3_r = 35
    for dr in range(spz3_r, 0, -4):
        heat = 0.58 + 0.18 * (1 - dr / spz3_r) + pulse * 0.03
        heat = min(0.85, heat)
        c = thermal_color(heat)
        d.ellipse([spz3_cx - dr, spz3_cy - dr // 2, spz3_cx + dr, spz3_cy + dr // 2], fill=c)
    
    # Seepage zone labels
    d.ellipse([spz1_cx - 5, spz1_cy - 5, spz1_cx + 5, spz1_cy + 5], fill=(255, 255, 255))
    d.text((spz1_cx + 12, spz1_cy - 20), "SPZ-1", font=fb, fill=(255, 255, 100))
    d.text((spz1_cx + 12, spz1_cy), "+2.4°C", font=fs, fill=(255, 200, 50))
    
    d.ellipse([spz2_cx - 5, spz2_cy - 5, spz2_cx + 5, spz2_cy + 5], fill=(255, 255, 255))
    d.text((spz2_cx + 12, spz2_cy - 20), "SPZ-2", font=fb, fill=(255, 255, 100))
    d.text((spz2_cx + 12, spz2_cy), "+1.9°C", font=fs, fill=(255, 200, 50))
    
    d.ellipse([spz3_cx - 5, spz3_cy - 5, spz3_cx + 5, spz3_cy + 5], fill=(255, 255, 255))
    d.text((spz3_cx - 80, spz3_cy - 20), "SPZ-3", font=fb, fill=(255, 255, 100))
    d.text((spz3_cx - 80, spz3_cy), "+1.7°C", font=fs, fill=(255, 200, 50))
    
    # Temperature color scale bar (right edge)
    scale_x = W - 40
    for sy in range(80, H - 80):
        temp_norm = 1.0 - (sy - 80) / (H - 160)
        c = thermal_color(temp_norm)
        d.rectangle([scale_x, sy, scale_x + 20, sy + 1], fill=c)
    d.text((scale_x - 5, 75), "°C", font=fs, fill=(200, 200, 200))
    d.text((scale_x - 10, 85), "HOT", font=fs, fill=(255, 200, 50))
    d.text((scale_x - 12, H - 90), "COLD", font=fs, fill=(100, 180, 255))
    d.text((scale_x - 5, 95), "+5", font=fs, fill=(255, 150, 50))
    d.text((scale_x - 5, H - 105), "-2", font=fs, fill=(100, 150, 255))
    
    # FLIR header bar
    d.rectangle([0, 0, W, 75], fill=(12, 18, 28))
    d.rectangle([0, 75, W, 78], fill=(40, 120, 200))
    
    # FLIR branding and camera info
    d.text((12, 10), "FLIR", font=_font(F_SANS_B, 28), fill=(255, 120, 0))
    d.text((80, 10), "RAVEN T5", font=_font(F_MONO_B, 24), fill=(200, 210, 220))
    d.text((12, 44), "RDGW-DS-THERMAL-01", font=fm, fill=(120, 180, 220))
    
    # Timestamp and measurement
    d.text((W // 2 - 120, 10), "RIDGEWATER DAM  ·  DOWNSTREAM FACE", font=fb, fill=(200, 220, 240))
    
    # Frame time
    elapsed_s = int(t)
    ts_str = f"03:44:{22 + elapsed_s:02d}Z  2026-05-07"
    d.text((W // 2 - 80, 40), ts_str, font=fm, fill=(180, 200, 220))
    
    # Spot temperature
    spot_temp = 18.7 + 2.4 * pulse
    d.text((W - 200, 10), f"SPOT: {spot_temp:.1f}°C", font=fb, fill=(255, 200, 50))
    d.text((W - 200, 40), f"Emiss: 0.95", font=fm, fill=(160, 180, 200))
    d.text((W - 200, 56), f"Dist: 12m", font=fm, fill=(160, 180, 200))
    
    # Footer status bar
    d.rectangle([0, H - 78, W, H], fill=(8, 15, 25))
    d.rectangle([0, H - 78, W, H - 75], fill=(40, 120, 200))
    
    d.text((12, H - 68), "THERMAL SEEPAGE ANALYSIS", font=fb, fill=(255, 180, 50))
    d.text((12, H - 50), f"Active SPZ count: 3  ·  Max ΔT: +2.4°C  ·  Baseline: 16.3°C", 
           font=fm, fill=(200, 220, 240))
    d.text((12, H - 30), "STATUS: ⚠ ANOMALOUS SEEPAGE PATTERN DETECTED — POSSIBLE INTERNAL EROSION (PIPING)", 
           font=fb, fill=(255, 100, 50))
    
    # Reference annotation band
    d.text((W - 350, H - 68), "REF-FACE (lateral):  +0.2°C", font=fm, fill=(100, 180, 255))
    d.text((W - 350, H - 50), "Reference zone (nominal background seepage)", font=fs, fill=(80, 140, 200))
    d.text((W - 350, H - 30), "SPZ ΔT >> ref: active internal flow pathway", font=fm, fill=(255, 150, 80))
    
    # REC indicator
    if (frame_idx // (FPS // 2)) % 2 == 0:
        d.ellipse([W - 160, 12, W - 146, 26], fill=(220, 30, 30))
        d.text((W - 140, 13), "IR", font=_font(F_SANS_B, 11), fill=(220, 200, 200))
    
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / ARTIFACT_NAME

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        print(f"[vFLIR1] rendering {N_FRAMES} frames...")
        for i in range(N_FRAMES):
            frame = _thermal_scene(i, N_FRAMES)
            frame.save(tmp / f"f{i:06d}.png")
            if i % 48 == 0:
                print(f"  {i}/{N_FRAMES}")

        print("[vFLIR1] encoding...")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(FPS),
            "-i", str(tmp / "f%06d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "22", "-preset", "fast",
            "-metadata", "encoder=FLIR RAVEN T5 v4.2",
            "-metadata", f"creation_time={CREATION_TS}",
            "-metadata", "comment=Thermal seepage analysis downstream face",
            str(out_path),
        ], check=True)

    from datetime import datetime, timezone
    dt = datetime.strptime(CREATION_TS, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    t = dt.timestamp()
    os.utime(out_path, (t, t))
    print(f"[vFLIR1] done: {out_path}  size={out_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
