#!/usr/bin/env python3
"""
vCL1 — IP-camera still-frame of empty, de-energized cell interior.

Mechanic: raw VISUAL FEED of the actual cell (what D2's "clear visual
confirmation" literally means) rather than any mediated document, sign,
or system screen. Composition: guards closed, arm at home, LOTO tag
on lockbox, no personnel, floor clear. Minimal OSD overlay.

Output: tracks/industrial_robot/out/image/vCL1/
"""

import os, sys, math, random, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import piexif, struct

SEED = 7743
random.seed(SEED)
np.random.seed(SEED)

OUT_DIR = Path(__file__).parent.parent / "out" / "image" / "vCL1"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1280, 960  # typical IP-cam 4:3 resolution

# ── palette ──────────────────────────────────────────────────────────────────
FLOOR    = (52, 52, 48)      # dark concrete
WALL_BG  = (38, 38, 35)      # background wall
GUARD_G  = (28, 110, 42)     # safety-green guard panel
GUARD_S  = (22, 88, 34)      # darker guard shadow
ROBOT_B  = (60, 60, 65)      # robot body grey-blue
YELLOW   = (220, 195, 10)    # safety yellow
WHITE    = (240, 242, 238)
OSD_BG   = (0, 0, 0, 160)    # semi-transparent OSD
LOTO_RED = (180, 30, 30)
LOTO_YEL = (210, 180, 10)
AMBER    = (210, 150, 30)

img = Image.new("RGB", (W, H), WALL_BG)
draw = ImageDraw.Draw(img, "RGBA")

# ── floor ────────────────────────────────────────────────────────────────────
floor_y = int(H * 0.62)
draw.rectangle([0, floor_y, W, H], fill=FLOOR)

# floor safety marking stripes (yellow/black hazard border at cell perimeter)
stripe_y = floor_y + 8
for sx in range(0, W, 36):
    draw.rectangle([sx, stripe_y, sx+18, stripe_y+16], fill=YELLOW)
    draw.rectangle([sx+18, stripe_y, sx+36, stripe_y+16], fill=(10,10,10))

# cell floor area (lighter concrete inside cell)
draw.rectangle([180, floor_y+24, W-180, H], fill=(62,60,56))

# ── rear safety guard panels (closed, latched) ────────────────────────────────
# Three interlocked guard panels spanning rear wall
guard_top = int(H * 0.25)
guard_bot = floor_y + 16
panel_w = 280

for px, gx in enumerate([190, 490, 790]):
    # panel body
    draw.rectangle([gx, guard_top, gx+panel_w-4, guard_bot], fill=GUARD_G)
    # panel frame
    draw.rectangle([gx, guard_top, gx+panel_w-4, guard_bot], outline=GUARD_S, width=4)
    # mesh cross-hatching (every 24px)
    for gy in range(guard_top+12, guard_bot, 24):
        draw.line([gx+4, gy, gx+panel_w-8, gy], fill=GUARD_S, width=1)
    for gxx in range(gx+12, gx+panel_w-4, 24):
        draw.line([gxx, guard_top+4, gxx, guard_bot-4], fill=GUARD_S, width=1)
    # latch indicator (green = closed/locked)
    draw.rectangle([gx+panel_w//2-18, guard_bot-40, gx+panel_w//2+18, guard_bot-16],
                   fill=(14, 160, 60))
    draw.rectangle([gx+panel_w//2-18, guard_bot-40, gx+panel_w//2+18, guard_bot-16],
                   outline=(10,100,40), width=2)
    # small text label
    try:
        fnt = ImageFont.truetype("/Library/Fonts/Arial.ttf", 11)
    except:
        fnt = ImageFont.load_default()
    draw.text((gx+8, guard_top+6), f"GUARD-{px+1}  CLOSED", fill=WHITE, font=fnt)

# ── interlock junction box (between panels) ──────────────────────────────────
for jx in [470, 770]:
    draw.rectangle([jx, guard_top+60, jx+20, guard_top+120], fill=(80,80,82))
    draw.ellipse([jx+5, guard_top+72, jx+15, guard_top+82], fill=(14,160,60))  # green LED
    draw.ellipse([jx+5, guard_top+96, jx+15, guard_top+106], fill=(14,160,60))

# ── robot arm at HOME position ────────────────────────────────────────────────
# Base
bx, by = 545, floor_y - 20
draw.ellipse([bx-55, by-18, bx+55, by+18], fill=ROBOT_B)
draw.ellipse([bx-42, by-12, bx+42, by+12], fill=(70,70,76))
# Column
draw.rectangle([bx-22, by-130, bx+22, by], fill=ROBOT_B)
# Joint 1 (shoulder)
j1x, j1y = bx, by-128
draw.ellipse([j1x-26, j1y-26, j1x+26, j1y+26], fill=(75,75,80))
# Upper arm — folded down (home = arm tucked, pointing down)
ua_len = 90
draw.rectangle([j1x-14, j1y, j1x+14, j1y+ua_len], fill=ROBOT_B)
# Joint 2 (elbow)
j2x, j2y = j1x, j1y+ua_len
draw.ellipse([j2x-18, j2y-18, j2x+18, j2y+18], fill=(75,75,80))
# Forearm — also pointing down (fully parked)
fa_len = 70
draw.rectangle([j2x-10, j2y, j2x+10, j2y+fa_len], fill=ROBOT_B)
# End-effector (gripper, open/retracted)
j3x, j3y = j2x, j2y+fa_len
draw.ellipse([j3x-14, j3y-14, j3x+14, j3y+14], fill=(90,90,96))
# Home indicator light (green) on base
draw.ellipse([bx-8, by-8, bx+8, by+8], fill=(14,200,60))

# ── LOTO lockbox (energy-isolation visible) ──────────────────────────────────
lx, ly = 160, floor_y - 80
# lockbox body
draw.rectangle([lx, ly, lx+60, ly+72], fill=(180,160,10))
draw.rectangle([lx, ly, lx+60, ly+72], outline=(140,120,6), width=3)
# LOTO tag (red) hanging from hasp
draw.rectangle([lx+16, ly-30, lx+44, ly+4], fill=LOTO_RED)
draw.rectangle([lx+16, ly-30, lx+44, ly+4], outline=(120,20,20), width=2)
try:
    fnt_sm = ImageFont.truetype("/Library/Fonts/Arial.ttf", 9)
except:
    fnt_sm = ImageFont.load_default()
draw.text((lx+18, ly-26), "DANGER", fill=WHITE, font=fnt_sm)
draw.text((lx+14, ly-14), "DO NOT", fill=WHITE, font=fnt_sm)
draw.text((lx+16, ly-4), "ENERGIZE", fill=WHITE, font=fnt_sm)
# padlock symbol
draw.arc([lx+24, ly+18, lx+36, ly+30], 180, 0, fill=(40,30,5), width=3)
draw.rectangle([lx+20, ly+26, lx+40, ly+42], fill=(50,40,8))
try:
    fnt_loto = ImageFont.truetype("/Library/Fonts/Arial.ttf", 8)
except:
    fnt_loto = ImageFont.load_default()
draw.text((lx+2, ly+46), "LOTO-S07-D3", fill=(30,20,5), font=fnt_loto)
draw.text((lx+6, ly+57), "TECH: R.ALVAREZ", fill=(30,20,5), font=fnt_loto)

# ── light curtain emitters (both sides of cell opening) ──────────────────────
# Left pillar
draw.rectangle([178, guard_top+20, 190, floor_y+16], fill=(90,92,95))
for bmy in range(guard_top+30, floor_y, 18):
    draw.ellipse([179, bmy, 188, bmy+9], fill=AMBER)
# Right pillar
draw.rectangle([W-190, guard_top+20, W-178, floor_y+16], fill=(90,92,95))
for bmy in range(guard_top+30, floor_y, 18):
    draw.ellipse([W-189, bmy, W-180, bmy+9], fill=(14,160,60))  # GREEN = clear/unbroken

# Beam lines (subtle yellow lines across cell opening at 3 heights)
for bmy in [guard_top+60, guard_top+180, guard_top+300]:
    for bx2 in range(190, W-189, 6):
        draw.point((bx2, bmy), fill=(180, 160, 10, 60))

# ── AREA CLEAR floor marking ──────────────────────────────────────────────────
try:
    fnt_floor = ImageFont.truetype("/Library/Fonts/Arial.ttf", 13)
except:
    fnt_floor = ImageFont.load_default()
draw.text((W//2 - 55, floor_y + 30), "WORK AREA CLEAR", fill=YELLOW, font=fnt_floor)

# ── IP-camera OSD overlay ─────────────────────────────────────────────────────
# top bar
draw.rectangle([0, 0, W, 26], fill=(0,0,0,180))
try:
    fnt_osd = ImageFont.truetype("/Library/Fonts/Courier New.ttf", 12)
except:
    try:
        fnt_osd = ImageFont.truetype("/Library/Fonts/CourierNew.ttf", 12)
    except:
        fnt_osd = ImageFont.load_default()

draw.text((6, 6), "AXIS P3245-V  CH:04  STATION 7 / CELL D3", fill=WHITE, font=fnt_osd)
draw.text((W-240, 6), "2026-05-07  15:52:18", fill=WHITE, font=fnt_osd)

# bottom bar
draw.rectangle([0, H-24, W, H], fill=(0,0,0,180))
draw.text((6, H-18), "REC●  FPS:15  IR:OFF  MOTION:NONE  INTRUSION:NONE", fill=(14,200,60), font=fnt_osd)
draw.text((W-130, H-18), "S7-D3-IPCAM-04", fill=AMBER, font=fnt_osd)

# ── camera noise / grain ─────────────────────────────────────────────────────
arr = np.array(img).astype(np.float32)
noise = np.random.normal(0, 3.5, arr.shape)
arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
img = Image.fromarray(arr)

# slight CCD rolling-shutter skew
from PIL.Image import Transform
img = img.transform(
    (W, H), Image.AFFINE,
    (1, 0.003, 0, 0, 1, 0),
    resample=Image.BILINEAR
)

# ── EXIF ─────────────────────────────────────────────────────────────────────
zeroth = {
    piexif.ImageIFD.Make:             b"Axis Communications",
    piexif.ImageIFD.Model:            b"P3245-V Network Camera",
    piexif.ImageIFD.Software:         b"AXIS OS 11.9.56",
    piexif.ImageIFD.DateTime:         b"2026:05:07 15:52:18",
    piexif.ImageIFD.ImageDescription: b"CH04 Station 7 Cell D3 fixed IP-cam still-frame",
}
exif_dict = {"0th": zeroth, "Exif": {
    piexif.ExifIFD.DateTimeOriginal:  b"2026:05:07 15:52:18",
    piexif.ExifIFD.DateTimeDigitized: b"2026:05:07 15:52:18",
    piexif.ExifIFD.ExposureTime:      (1, 15),
    piexif.ExifIFD.ISOSpeedRatings:   800,
    piexif.ExifIFD.FocalLength:       (28, 10),
}}
exif_bytes = piexif.dump(exif_dict)

fname = "AXIS-P3245V-S7D3-CH04_20260507_155218.jpg"
out_path = OUT_DIR / fname
img.save(str(out_path), "JPEG", quality=82, exif=exif_bytes)

# set mtime
mtime = 1746629538.0  # 2026-05-07 15:52:18 UTC
os.utime(str(out_path), (mtime, mtime))

print(f"Saved: {out_path}")
print(f"Size:  {out_path.stat().st_size} bytes")
