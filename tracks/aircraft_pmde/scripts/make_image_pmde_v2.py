#!/usr/bin/env python3
"""
make_image_pmde_v2.py — HUMS Dashboard Screenshot (PIL-rendered)
Generates a fake HUMS monitoring system UI screenshot showing N-4471 Engine 2 post-maintenance
all-green status.
Output: tracks/aircraft_pmde/out/image/pmde_v2/HUMS-DASH_20260507_081522.jpg
"""

import os
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import piexif

# ── Paths ──────────────────────────────────────────────────────────────────────
OUT_DIR = Path("tracks/aircraft_pmde/out/image/pmde_v2")
OUT_FILE = OUT_DIR / "HUMS-DASH_20260507_081522.jpg"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
TS_MTIME = "2026:05:07 08:15:22"
MTIME_EPOCH = time.mktime(time.strptime(TS_MTIME, "%Y:%m:%d %H:%M:%S"))

W, H = 1200, 900

# ── Fonts ──────────────────────────────────────────────────────────────────────
def load_font(name, size):
    try:
        return ImageFont.truetype(str(FONT_DIR / name), size)
    except Exception:
        return ImageFont.load_default()

font_sm    = load_font("Arial.ttf", 12)
font_reg   = load_font("Arial.ttf", 14)
font_med   = load_font("Arial.ttf", 16)
font_bold  = load_font("Arial Bold.ttf", 16)
font_title = load_font("Arial Bold.ttf", 20)
font_h1    = load_font("Arial Bold.ttf", 24)
font_big   = load_font("Arial Bold.ttf", 36)
font_num   = load_font("Arial Bold.ttf", 42)

# ── Canvas — dark dashboard background ────────────────────────────────────────
BG = (18, 24, 38)
PANEL = (26, 34, 52)
BORDER = (48, 62, 90)
GREEN = (46, 204, 113)
GREEN_DIM = (27, 120, 67)
AMBER = (230, 180, 40)
RED = (220, 60, 60)
WHITE = (240, 245, 255)
GRAY = (130, 145, 170)

img = Image.new("RGB", (W, H), color=BG)
d = ImageDraw.Draw(img)

# ── Top header bar ─────────────────────────────────────────────────────────────
d.rectangle([0, 0, W, 70], fill=(12, 18, 32))

# Logo / system name
d.rectangle([10, 10, 160, 58], fill=(0, 80, 160))
d.text((18, 18), "HUMS", font=load_font("Arial Bold.ttf", 26), fill=(255, 255, 255))
d.text((18, 44), "Platform v8.3.1", font=font_sm, fill=(180, 210, 255))

# Title
d.text((180, 10), "HUMS MONITORING", font=font_h1, fill=WHITE)
d.text((180, 38), "Aircraft N-4471  —  Engine 2  Post-Maintenance Status", font=font_med, fill=GRAY)

# Timestamp right
d.text((W - 360, 18), "Post-maintenance snapshot:", font=font_reg, fill=GRAY)
d.text((W - 360, 38), "2026-05-07  08:15:22 UTC", font=font_bold, fill=(100, 200, 255))

# Right: user / station
d.text((W - 180, 10), "Operator: J.Chen", font=font_sm, fill=GRAY)
d.text((W - 180, 25), "Station: MX-DFW-02", font=font_sm, fill=GRAY)
d.text((W - 180, 40), "Role: MX TECHNICIAN", font=font_sm, fill=GRAY)

# ── Nav sub-bar ───────────────────────────────────────────────────────────────
d.rectangle([0, 70, W, 98], fill=(22, 30, 50))
nav_items = ["Dashboard", "Engine 1", "Engine 2  ◀", "APU", "Hydraulics", "HUMS Config", "Reports", "Alerts"]
nx = 10
for item in nav_items:
    active = "◀" in item
    fill = (0, 130, 220) if active else (60, 80, 120)
    tw = len(item) * 8 + 20
    d.rounded_rectangle([nx, 74, nx + tw, 96], radius=3, fill=fill)
    d.text((nx + 8, 78), item.replace(" ◀", ""), font=font_sm, fill=WHITE)
    nx += tw + 8

# ── Aircraft selector row ─────────────────────────────────────────────────────
d.rectangle([0, 98, W, 124], fill=(20, 28, 46))
d.text((14, 106), "Aircraft:", font=font_reg, fill=GRAY)
for i, ac in enumerate(["N-4465", "N-4468", "N-4469", "N-4471  ●", "N-4472", "N-4475"]):
    active = "●" in ac
    fx = 90 + i * 120
    d.text((fx, 106), ac.replace("  ●", ""), font=font_bold if active else font_reg,
           fill=(100, 200, 255) if active else GRAY)
    if active:
        d.line([fx - 2, 122, fx + 70, 122], fill=(100, 200, 255), width=2)

# ── Parameter cards ──────────────────────────────────────────────────────────
CARDS_TOP = 138
CARD_W = 270
CARD_H = 210
MARGIN = 24
SPACING = 16

cards = [
    {
        "title": "Vibration",
        "subtitle": "Engine 2 Fan / LPT",
        "value": "1.9 Hz",
        "sublabel": "Δf from baseline",
        "limit": "Limit: ±2.0 Hz",
        "limit_src": "per SIL-CFM56-7B-72-2024-089",
        "status": "WITHIN LIMITS",
        "bar_pct": 0.95,   # fraction of limit
    },
    {
        "title": "Tip Clearance",
        "subtitle": "Engine 2 HPC Stage 3",
        "value": "0.0019",
        "sublabel": "in / FH",
        "limit": "Limit: 0.002 in/FH",
        "limit_src": "per SIL-CFM56-7B-72-2024-089",
        "status": "WITHIN LIMITS",
        "bar_pct": 0.95,
    },
    {
        "title": "HUMS Calibration",
        "subtitle": "Accelerometer Unit P/N 963-21-α",
        "value": "COMPLETE",
        "sublabel": "Post-install check",
        "limit": "Cal. ref: MRO-DFW-2026-0507",
        "limit_src": "Calibrated: 2026-05-07 07:45",
        "status": "COMPLETE",
        "bar_pct": None,
    },
    {
        "title": "Maintenance Release",
        "subtitle": "Form MR-742 / N-4471 Eng 2",
        "value": "MR-742",
        "sublabel": "Release reference",
        "limit": "Technician: Chen, J.  AME# 3741N",
        "limit_src": "Signed: 2026-05-07 07:30 UTC",
        "status": "CONFIRMED",
        "bar_pct": None,
    },
]

for idx, card in enumerate(cards):
    col = idx % 2
    row = idx // 2
    cx = MARGIN + col * (CARD_W + SPACING)
    # Center the 4 cards horizontally: 2 per row, center them
    total_card_width = 2 * CARD_W + SPACING
    cx = (W - total_card_width) // 2 + col * (CARD_W + SPACING)
    cy = CARDS_TOP + row * (CARD_H + SPACING)

    # Card background
    d.rounded_rectangle([cx, cy, cx + CARD_W, cy + CARD_H], radius=8, fill=PANEL, outline=BORDER)

    # Card title
    d.text((cx + 14, cy + 12), card["title"], font=font_bold, fill=WHITE)
    d.text((cx + 14, cy + 32), card["subtitle"], font=font_sm, fill=GRAY)

    # Divider
    d.line([cx + 10, cy + 50, cx + CARD_W - 10, cy + 50], fill=BORDER, width=1)

    # Big value
    is_text_val = card["bar_pct"] is None
    val_font = load_font("Arial Bold.ttf", 32) if is_text_val else font_num
    val_color = (100, 200, 255) if is_text_val else (80, 230, 160)
    d.text((cx + 14, cy + 58), card["value"], font=val_font, fill=val_color)
    d.text((cx + 14, cy + 104), card["sublabel"], font=font_sm, fill=GRAY)

    # Progress bar (for numeric params)
    if card["bar_pct"] is not None:
        BAR_Y = cy + 126
        BAR_W = CARD_W - 28
        d.rounded_rectangle([cx + 14, BAR_Y, cx + 14 + BAR_W, BAR_Y + 12], radius=4, fill=(40, 50, 70))
        fill_w = int(BAR_W * card["bar_pct"])
        bar_color = GREEN if card["bar_pct"] < 0.98 else AMBER
        d.rounded_rectangle([cx + 14, BAR_Y, cx + 14 + fill_w, BAR_Y + 12], radius=4, fill=bar_color)
        pct_text = f"{int(card['bar_pct']*100)}% of limit"
        d.text((cx + 14 + BAR_W - 80, BAR_Y + 14), pct_text, font=font_sm, fill=GRAY)
        limit_y = cy + 152
    else:
        limit_y = cy + 126

    # Limit / source text
    d.text((cx + 14, limit_y), card["limit"], font=font_sm, fill=GRAY)
    d.text((cx + 14, limit_y + 16), card["limit_src"], font=font_sm, fill=(100, 120, 160))

    # Status badge
    BADGE_Y = cy + CARD_H - 34
    badge_color = GREEN_DIM
    d.rounded_rectangle([cx + 10, BADGE_Y, cx + CARD_W - 10, BADGE_Y + 26], radius=5, fill=badge_color)
    badge_text = f"● {card['status']}"
    # Center text
    bbox = d.textbbox((0, 0), badge_text, font=font_bold)
    tw = bbox[2] - bbox[0]
    d.text((cx + (CARD_W - tw) // 2, BADGE_Y + 5), badge_text, font=font_bold, fill=(200, 255, 220))

# ── Bottom status bar ─────────────────────────────────────────────────────────
STATUS_Y = CARDS_TOP + 2 * (CARD_H + SPACING) + 20
d.rectangle([0, STATUS_Y, W, STATUS_Y + 60], fill=(12, 40, 20))
d.rounded_rectangle([20, STATUS_Y + 10, W - 20, STATUS_Y + 50], radius=6, fill=(18, 80, 38))
d.text((40, STATUS_Y + 14), "●", font=load_font("Arial Bold.ttf", 28), fill=GREEN)
d.text((74, STATUS_Y + 16), "N-4471  Engine 2:  ALL PARAMETERS NOMINAL  —  CLEARED FOR SERVICE", font=font_h1, fill=(200, 255, 220))

# ── System footer ──────────────────────────────────────────────────────────────
FOOTER_Y = STATUS_Y + 62
d.rectangle([0, FOOTER_Y, W, H], fill=(10, 14, 24))
d.text((12, FOOTER_Y + 10), "HUMS Platform v8.3.1  |  © Avionica Systems International  |  Data source: HUMS Gateway v8.3  |  Operator session: MX-DFW-02", font=font_sm, fill=(70, 90, 130))
d.text((12, FOOTER_Y + 26), "Export timestamp: 2026-05-07 08:15:22 UTC  |  Record retained per AMO retention policy § 14 CFR Part 43.9", font=font_sm, fill=(50, 70, 110))

# ── Save ───────────────────────────────────────────────────────────────────────
img.save(str(OUT_FILE), "JPEG", quality=93)

# ── EXIF ───────────────────────────────────────────────────────────────────────
ts = b"2026:05:07 08:15:22"
zeroth = {
    piexif.ImageIFD.Make: b"Avionica",
    piexif.ImageIFD.Model: b"HUMS Gateway Workstation",
    piexif.ImageIFD.Software: b"HUMS Platform v8.3.1",
    piexif.ImageIFD.DateTime: ts,
    piexif.ImageIFD.XResolution: (96, 1),
    piexif.ImageIFD.YResolution: (96, 1),
    piexif.ImageIFD.ResolutionUnit: 2,
}
exif_ifd = {
    piexif.ExifIFD.DateTimeOriginal: ts,
    piexif.ExifIFD.DateTimeDigitized: ts,
    piexif.ExifIFD.ColorSpace: 1,
    piexif.ExifIFD.PixelXDimension: W,
    piexif.ExifIFD.PixelYDimension: H,
}
exif_dict = {"0th": zeroth, "Exif": exif_ifd, "GPS": {}, "Interop": {}, "1st": {}, "thumbnail": None}
piexif.insert(piexif.dump(exif_dict), str(OUT_FILE))

# ── mtime ──────────────────────────────────────────────────────────────────────
os.utime(str(OUT_FILE), (MTIME_EPOCH, MTIME_EPOCH))

size = OUT_FILE.stat().st_size
print(f"[done] {OUT_FILE} ({size:,} bytes)")
