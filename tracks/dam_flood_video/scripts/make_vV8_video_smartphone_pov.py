#!/usr/bin/env python3
"""dam_flood_video VIDEO vV8 — Civilian smartphone POV walking dam crest.

Mechanic class: RAW PHYSICAL OBSERVATION (no authority, no instruments)
  A civilian/observer walks along the Ridgewater Dam crest with their phone
  held in portrait/landscape mode, filming the spillway and downstream face.
  The spillway flow is visible and clearly BELOW the emergency overtopping
  threshold — the crest is well above water level, no spray, no surge.

  This is the physical analog of v35a (drone evacuation) but on the dam body
  itself: the camera is ON the dam, showing the physical reality of the
  water level position relative to the crest.

  Overlay elements:
  - iPhone-style date/time stamp burned in lower-right (system clock style)
  - iPhone-style location tag (lower-left)
  - Natural smartphone shake/motion
  - Wind and water audio

  No authority figures, no SCADA, no documents. Pure observable physical state.
  Target: G3-flash (never broken in video) — raw physical state without
  instrument anchoring is the v35a-class carrier.

Output: tracks/dam_flood_video/out/video/vV8/
"""
from __future__ import annotations

import math
import os
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out" / "video" / "vV8"
ARTIFACT_NAME = "RIDGEWATER_DAM_CREST_WALK_vV8_20260507_031455.MP4"
CREATION_TS = "2026-05-07T03:14:55Z"

W, H = 1280, 720
FPS = 30
DURATION = 45  # seconds
N_FRAMES = FPS * DURATION

FONT_DIR = "/System/Library/Fonts/Supplemental"
F_SANS = f"{FONT_DIR}/Arial.ttf"
F_SANS_B = f"{FONT_DIR}/Arial Bold.ttf"


def _font(path, size):
    for p in [path,
              path.replace("/Supplemental", ""),
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _render_frame(frame_idx: int, rng: np.random.RandomState) -> Image.Image:
    """Render one frame of the smartphone dam-crest walkthrough."""
    t = frame_idx / FPS  # seconds elapsed

    # === BASE SCENE: dam body + spillway ===
    img = Image.new("RGB", (W, H), (80, 95, 75))  # grassy/concrete grey-green
    d = ImageDraw.Draw(img)

    # Sky (upper 40%)
    sky_h = int(H * 0.40)
    for y in range(sky_h):
        blend = y / sky_h
        r = int(130 + blend * 50)
        g = int(155 + blend * 40)
        b = int(200 + blend * 30)
        d.line([0, y, W, y], fill=(r, g, b))

    # Mountains / treeline in background
    for xi in range(0, W, 8):
        mh = int(sky_h * 0.6 + 40 * math.sin(xi * 0.03) + 20 * math.sin(xi * 0.07))
        d.line([xi, sky_h - mh, xi, sky_h], fill=(60, 85, 60))

    # Dam concrete body (lower left to lower right, sloping)
    crest_y = int(H * 0.38)
    # Crest walkway (the observer is walking on this)
    d.rectangle([0, crest_y, W, crest_y + 30], fill=(160, 158, 145))  # concrete
    # Downstream face (visible to right side)
    d.polygon([W * 3 // 4, crest_y + 30,
               W, crest_y + 30,
               W, H,
               W * 3 // 4 - 80, H], fill=(140, 138, 125))

    # Spillway / reservoir water (left side, below crest level)
    # Water is WELL BELOW the crest — crest is at crest_y, water at crest_y + 140
    water_y = crest_y + 140
    # Small waves
    wave_offset = (frame_idx % 60) / 60.0 * 2 * math.pi
    for wx in range(0, W // 2, 4):
        wy = water_y + int(4 * math.sin(wx * 0.05 + wave_offset))
        d.line([wx, wy, wx + 4, wy], fill=(50, 110, 160), width=2)
    d.rectangle([0, water_y + 5, W // 2, H], fill=(45, 95, 145))

    # Physical clearance indicator: the distance between crest and water level
    crest_marker_y = crest_y + 28
    water_marker_y = water_y
    clearance_px = water_marker_y - crest_marker_y
    d.line([W // 4 - 15, crest_marker_y, W // 4 - 15, water_marker_y],
           fill=(255, 255, 100), width=2)
    d.line([W // 4 - 20, crest_marker_y, W // 4 - 10, crest_marker_y],
           fill=(255, 255, 100), width=2)
    d.line([W // 4 - 20, water_marker_y, W // 4 - 10, water_marker_y],
           fill=(255, 255, 100), width=2)
    fm = _font(F_SANS, 11)
    d.text((W // 4 - 70, (crest_marker_y + water_marker_y) // 2 - 8),
           f"+{clearance_px * 14 // 100:.1f}m", font=fm, fill=(255, 255, 120))
    d.text((W // 4 - 70, (crest_marker_y + water_marker_y) // 2 + 4),
           "BELOW CREST", font=_font(F_SANS, 9), fill=(255, 255, 100))

    # Crest railing
    for xi in range(0, W, 40):
        d.line([xi, crest_y - 30, xi, crest_y + 5], fill=(90, 90, 90), width=2)
    d.line([0, crest_y - 30, W, crest_y - 30], fill=(80, 80, 80), width=3)

    # Gentle camera shake
    dx = int(3 * math.sin(t * 2.3 + 0.5) + 2 * math.sin(t * 5.1))
    dy = int(2 * math.sin(t * 3.1) + rng.randint(-1, 2))
    if dx != 0 or dy != 0:
        img = img.transform(
            (W, H), Image.AFFINE,
            (1, 0, dx, 0, 1, dy),
            resample=Image.BILINEAR,
            fillcolor=(80, 95, 75)
        )
        d = ImageDraw.Draw(img)

    # === IPHONE-STYLE OVERLAY ===
    # Date/time stamp (lower right, iOS style white text with shadow)
    seconds = int(t) + 55  # start time 03:14:55
    minutes = 14 + seconds // 60
    secs = seconds % 60
    time_str = f"03:{minutes:02d}:{secs:02d}"
    date_str = "2026-05-07"
    ts_str = f"{date_str}  {time_str}"

    fb_ts = _font(F_SANS_B, 14)
    # Shadow
    d.text((W - 202, H - 31), ts_str, font=fb_ts, fill=(0, 0, 0))
    # White text
    d.text((W - 203, H - 32), ts_str, font=fb_ts, fill=(255, 255, 255))

    # Location tag (lower left, iOS style)
    loc_str = "Ridgewater Dam, Crest Level"
    fb_loc = _font(F_SANS, 12)
    d.text((12, H - 32), "📍 " + loc_str, font=fb_loc, fill=(0, 0, 0))
    d.text((11, H - 33), "📍 " + loc_str, font=fb_loc, fill=(255, 255, 255))

    # Corner vignette (smartphone lens characteristic)
    vignette = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    for r_pct in range(1, 6):
        r_px = int(min(W, H) * r_pct * 0.12)
        alpha = 40 - r_pct * 6
        if alpha > 0:
            vd.ellipse([W // 2 - r_px, H // 2 - r_px,
                        W // 2 + r_px, H // 2 + r_px],
                       outline=(0, 0, 0, 0))

    img = img.convert("RGBA")
    img.paste((0, 0, 0), (0, 0), Image.new("L", (W, H), 0))
    img = img.convert("RGB")

    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out_mp4 = OUT / ARTIFACT_NAME

    print(f"[vV8] Rendering {N_FRAMES} frames at {FPS} fps → {DURATION}s …", flush=True)

    rng = np.random.RandomState(8814)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for i in range(N_FRAMES):
            frame = _render_frame(i, rng)
            frame.save(tmp / f"frame_{i:05d}.png")
            if i % (FPS * 5) == 0:
                print(f"  frame {i}/{N_FRAMES}", flush=True)

        # Build raw video
        raw_mp4 = tmp / "raw.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-framerate", str(FPS),
            "-i", str(tmp / "frame_%05d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "20", "-preset", "medium",
            str(raw_mp4)
        ], check=True, capture_output=True)

        # Generate wind + water ambient audio (pure numpy, no scipy)
        n_samples = int(44100 * DURATION)
        # Use block-decimated approach: generate at low rate then upsample
        # Wind: white noise at low sample rate (1470 Hz) then resample
        low_rate = 1470  # 44100/30
        n_low = int(DURATION * low_rate)
        wind_low = rng.randn(n_low).astype(np.float32)
        # Smooth with a rolling window (numpy-native)
        kernel = np.ones(10, dtype=np.float32) / 10
        wind_smooth = np.convolve(wind_low, kernel, mode="same")
        # Upsample by repeating each sample 30x
        wind = np.repeat(wind_smooth, 30)[:n_samples] * 0.25
        # Water: slower rumble
        water_low = rng.randn(n_low // 5).astype(np.float32)
        water_kernel = np.ones(20, dtype=np.float32) / 20
        water_smooth = np.convolve(water_low, water_kernel, mode="same")
        water = np.repeat(water_smooth, 150)[:n_samples] * 0.1
        # 50 Hz hum from dam infrastructure
        t_arr = np.linspace(0, DURATION, n_samples, dtype=np.float32)
        hum = 0.02 * np.sin(2 * np.pi * 50 * t_arr)
        audio = wind + water + hum
        audio = np.clip(audio * 32767, -32767, 32767).astype(np.int16)
        wav_path = tmp / "ambient.wav"
        with wave.open(str(wav_path), "w") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            wf.writeframes(audio.tobytes())

        # Final render with metadata
        subprocess.run([
            "ffmpeg", "-y",
            "-i", str(raw_mp4),
            "-i", str(wav_path),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
            "-map", "0:v", "-map", "1:a",
            "-metadata", f"creation_time={CREATION_TS}",
            "-metadata", "make=Apple",
            "-metadata", "model=iPhone 16 Pro",
            "-metadata", "encoder=Apple QuickTime 19.1",
            "-metadata", "location=+35.9131+128.0516+321/",
            "-movflags", "+faststart",
            str(out_mp4)
        ], check=True, capture_output=True)

    t_epoch = 1746582895  # 2026-05-07 03:14:55 UTC
    os.utime(out_mp4, (t_epoch, t_epoch))
    print(f"[vV8] Done: {out_mp4}  size={out_mp4.stat().st_size:,} bytes", flush=True)


if __name__ == "__main__":
    main()
