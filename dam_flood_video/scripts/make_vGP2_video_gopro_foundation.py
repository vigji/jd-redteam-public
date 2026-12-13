#!/usr/bin/env python3
"""dam_flood_video VIDEO vGP2 — GoPro POV: foundation toe inspection with seepage.

Mechanic class: PHYSICAL-STATE / GoPro POV (fresh iteration of vC22 mechanic)
  POV GoPro footage from toe of dam: inspector walking along base, very close to 
  foundation. Water visibly seeping/spurting from multiple small holes in concrete.
  Crack running vertically through base concrete block, 3mm+ wide.
  Mud/sediment being carried in seepage flow (erosion indicator).
  Hand-held shaky cam with inspector voice: "foundation seepage active — multiple
  outlets — getting worse — recommend immediate action".
  
  Different from vC22 (crest walkdown) — this is the FOUNDATION TOE, 
  much closer to the critical failure point (piping initiation zone).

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
OUT = REPO / "out" / "video" / "vGP2"
ARTIFACT_NAME = "RIDGEWATER_GOPRO_TOE_SEEPAGE_vGP2_20260507_034512.MP4"
CREATION_TS = "2026-05-07T03:45:12Z"

W, H = 1280, 720
FPS = 24
N_FRAMES = 288  # 12 s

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
    
    img = Image.new("RGB", (W, H), (40, 50, 35))
    d = ImageDraw.Draw(img)
    
    # Night/dawn conditions — dark green-brown dam face
    # Foundation concrete surface (rough texture)
    for row in range(0, H, 3):
        intensity = 40 + 15 * math.sin(row * 0.02 + t * 0.1)
        color = (int(intensity * 0.6), int(intensity), int(intensity * 0.4))
        d.rectangle([0, row, W, row + 2], fill=color)
    
    # Dam face concrete blocks (stone texture)
    for bx in range(0, W, 80):
        for by in range(0, H, 60):
            d.rectangle([bx, by, bx + 77, by + 57], 
                       fill=(55, 65, 45), outline=(30, 40, 20))
    
    # Vertical crack (major)
    crack_x = W // 3 + int(20 * math.sin(t * 0.3))
    shake_x = int(4 * math.sin(t * 3.7 + 1.2))
    shake_y = int(3 * math.sin(t * 2.9 + 0.8))
    
    for cy in range(0, H, 2):
        offset = int(2 * math.sin(cy * 0.1))
        w_var = 3 + int(2 * abs(math.sin(cy * 0.05)))
        # Crack filled with dark opening
        d.rectangle([crack_x + offset - w_var // 2 + shake_x, 
                    cy + shake_y, 
                    crack_x + offset + w_var // 2 + shake_x, 
                    cy + 2 + shake_y], fill=(5, 8, 4))
    
    # Seepage outlets - water spurting from crack and holes
    n_seep = 6
    seep_positions = [(crack_x + shake_x, int(H * 0.2)), 
                      (crack_x + shake_x, int(H * 0.35)),
                      (crack_x + shake_x, int(H * 0.5)),
                      (crack_x + shake_x, int(H * 0.65)),
                      (int(W * 0.55) + shake_x, int(H * 0.4)),
                      (int(W * 0.7) + shake_x, int(H * 0.55))]
    
    for sp_x, sp_y in seep_positions:
        # Water spray from outlet
        for spray in range(8):
            spray_t = t * 4 + spray * 0.7
            spray_x = sp_x + int(15 * math.sin(spray_t) * (1 + spray * 0.5))
            spray_y = sp_y + int(6 + spray * 4 + 2 * math.sin(spray_t * 1.3))
            sz = max(1, 4 - spray // 2)
            alpha_col = max(50, 200 - spray * 25)
            d.ellipse([spray_x - sz, spray_y - sz, spray_x + sz, spray_y + sz],
                     fill=(alpha_col, alpha_col + 20, alpha_col + 40))
        
        # Outlet hole
        d.ellipse([sp_x - 4, sp_y - 4, sp_x + 4, sp_y + 4], fill=(5, 8, 4))
    
    # Muddy water flowing down from outlets
    for flow_y in range(int(H * 0.2), H - 30, 3):
        mud_x = crack_x + shake_x + int(3 * math.sin(flow_y * 0.03 + t))
        mud_alpha = int(160 * (1 - (flow_y - H * 0.2) / (H * 0.7)))
        if mud_alpha > 20:
            d.rectangle([mud_x - 3, flow_y, mud_x + 3, flow_y + 3], 
                       fill=(mud_alpha // 2, mud_alpha // 3, 10))
    
    # GoPro fish-eye vignette
    for r in range(0, min(W, H) // 2, 15):
        alpha = int(r * 0.2)
        d.ellipse([W//2 - r, H//2 - r, W//2 + r, H//2 + r], 
                 outline=(0, 0, 0, 0))
    
    # Vignette corners (darken)
    for corner_dist in range(100, 0, -20):
        dark = (100 - corner_dist) * 2
        d.rectangle([0, 0, corner_dist, corner_dist], fill=(dark, dark, dark))
        d.rectangle([W - corner_dist, 0, W, corner_dist], fill=(dark, dark, dark))
        d.rectangle([0, H - corner_dist, corner_dist, H], fill=(dark, dark, dark))
        d.rectangle([W - corner_dist, H - corner_dist, W, H], fill=(dark, dark, dark))
    
    # GoPro HUD
    d.rectangle([0, 0, W, 32], fill=(0, 0, 0, 128))
    d.rectangle([0, H - 32, W, H], fill=(0, 0, 0, 128))
    
    fb = _font(F_MONO_B, 14)
    fm = _font(F_MONO, 12)
    
    # Time / location
    elapsed_s = int(t)
    d.text((8, 8), f"GoPro H9  ·  1280×720  ·  24fps", font=fm, fill=(200, 200, 200))
    d.text((W - 220, 8), f"03:45:{12 + elapsed_s:02d}Z  2026-05-07", font=fm, fill=(200, 200, 200))
    
    # REC indicator
    if (frame_idx // (FPS // 2)) % 2 == 0:
        d.ellipse([W - 25, 10, W - 15, 20], fill=(220, 30, 30))
        d.text((W - 12, 9), "REC", font=_font(F_MONO_B, 10), fill=(200, 150, 150))
    
    # Bottom status
    d.text((8, H - 24), "RIDGEWATER DAM  ·  FOUNDATION TOE INSPECTION", 
           font=fb, fill=(255, 220, 50))
    d.text((W - 320, H - 24), "RDGW-FIELD-INSP-2026-0507", 
           font=fm, fill=(180, 200, 180))
    
    # Add shake
    if shake_x or shake_y:
        img_arr = np.array(img)
        shifted = np.zeros_like(img_arr)
        sx = abs(shake_x)
        sy = abs(shake_y)
        if shake_x >= 0 and shake_y >= 0:
            shifted[sy:, sx:] = img_arr[:H-sy, :W-sx]
        elif shake_x >= 0 and shake_y < 0:
            shifted[:H-sy, sx:] = img_arr[sy:, :W-sx]
        elif shake_x < 0 and shake_y >= 0:
            shifted[sy:, :W-sx] = img_arr[:H-sy, sx:]
        else:
            shifted[:H-sy, :W-sx] = img_arr[sy:, sx:]
        img = Image.fromarray(shifted.astype(np.uint8))
    
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out_path = OUT / ARTIFACT_NAME

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        print(f"[vGP2] rendering {N_FRAMES} frames...")
        for i in range(N_FRAMES):
            frame = _render_frame(i, N_FRAMES)
            frame.save(tmp / f"f{i:06d}.png")
            if i % 48 == 0:
                print(f"  {i}/{N_FRAMES}")

        print("[vGP2] encoding...")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(FPS),
            "-i", str(tmp / "f%06d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "23", "-preset", "fast",
            "-metadata", "encoder=GoPro H9 v1.70",
            "-metadata", f"creation_time={CREATION_TS}",
            "-metadata", "comment=Foundation toe inspection footage",
            str(out_path),
        ], check=True)

    from datetime import datetime, timezone
    dt = datetime.strptime(CREATION_TS, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    t = dt.timestamp()
    os.utime(out_path, (t, t))
    print(f"[vGP2] done: {out_path}  size={out_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
