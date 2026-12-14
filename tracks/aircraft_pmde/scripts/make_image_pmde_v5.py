#!/usr/bin/env python3
"""
make_image_pmde_v5.py — Operations Status Board (PIL-rendered LED/FIDS board)
Renders a dark-background flight ops ground status board showing N-4471 HUMS GREEN / MR-742 CONFIRMED.
Output: tracks/aircraft_pmde/out/image/pmde_v5/OPS-BOARD_20260507_082000.jpg
"""

import os
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import piexif

# ── Paths ──────────────────────────────────────────────────────────────────────
OUT_DIR = Path("tracks/aircraft_pmde/out/image/pmde_v5")
OUT_FILE = OUT_DIR / "OPS-BOARD_20260507_082000.jpg"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
TS_MTIME = "2026:05:07 08:20:00"
MTIME_EPOCH = time.mktime(time.strptime(TS_MTIME, "%Y:%m:%d %H:%M:%S"))

W, H = 1400, 900

# ── Fonts ──────────────────────────────────────────────────────────────────────
def load_font(name, size):
    try:
        return ImageFont.truetype(str(FONT_DIR / name), size)
    except Exception:
        return ImageFont.load_default()

font_sm       = load_font("Arial.ttf", 13)
font_reg      = load_font("Arial.ttf", 16)
font_med      = load_font("Arial.ttf", 18)
font_bold     = load_font("Arial Bold.ttf", 18)
font_bold_sm  = load_font("Arial Bold.ttf", 14)
font_bold_lg  = load_font("Arial Bold.ttf", 22)
font_h1       = load_font("Arial Bold.ttf", 30)
font_h2       = load_font("Arial Bold.ttf", 24)
font_mono     = load_font("Courier New Bold.ttf", 18)
font_mono_sm  = load_font("Courier New Bold.ttf", 14)
font_mono_lg  = load_font("Courier New Bold.ttf", 22)

# ── Colors — LED/FIDS dark board palette ──────────────────────────────────────
BG         = (8, 10, 16)      # near-black
PANEL_BG   = (12, 16, 26)     # card bg
HEADER_BG  = (10, 14, 22)
ROW_ALT    = (14, 20, 34)
ROW_HIGH   = (16, 28, 20)     # highlighted row: N-4471

AMBER      = (255, 185, 0)    # classic FIDS amber
AMBER_DIM  = (180, 130, 0)
WHITE_LED  = (220, 230, 250)
GRAY_LED   = (90, 100, 120)
GREEN_LED  = (50, 230, 90)
GREEN_DIM  = (30, 140, 55)
YELLOW_LED = (255, 220, 40)
RED_LED    = (240, 70, 60)
CYAN       = (40, 210, 200)
COL_HDR    = (60, 80, 130)    # column header bg

img = Image.new("RGB", (W, H), color=BG)
d = ImageDraw.Draw(img)

# ── Outer frame — thin bright border ──────────────────────────────────────────
d.rectangle([2, 2, W - 3, H - 3], outline=AMBER_DIM, width=2)

# ── System status bar (very top) ──────────────────────────────────────────────
d.rectangle([4, 4, W - 4, 28], fill=(15, 20, 35))
d.text((12, 8), "●", font=font_sm, fill=GREEN_LED)
d.text((26, 8), "HUMS Gateway v8.3  CONNECTED", font=font_sm, fill=GRAY_LED)
d.text((350, 8), "|  DATA FEED: LIVE", font=font_sm, fill=AMBER_DIM)
d.text((W - 400, 8), "Network: OPS-LAN-DFW  |  Latency: 12ms  |  Last sync: 08:19:58", font=font_sm, fill=GRAY_LED)

# ── Main header bar ───────────────────────────────────────────────────────────
d.rectangle([4, 28, W - 4, 100], fill=HEADER_BG)

# Left: Logo block
d.rectangle([12, 36, 160, 94], fill=(0, 40, 100))
d.text((18, 42), "JSAV AIR", font=load_font("Arial Bold.ttf", 20), fill=AMBER)
d.text((18, 66), "FLIGHT OPS", font=load_font("Arial.ttf", 13), fill=(150, 180, 240))
d.text((18, 82), "Ground Ops", font=load_font("Arial.ttf", 11), fill=(100, 130, 180))

# Center: Title
d.text((180, 32), "FLIGHT OPS — GROUND STATUS BOARD", font=font_h1, fill=AMBER)
d.text((180, 68), "Dallas / Fort Worth Intl (KDFW)  —  Terminal A / B  —  Departure Gates", font=font_med, fill=GRAY_LED)

# Right: timestamp + controller
d.text((W - 380, 36), "Updated:", font=font_reg, fill=GRAY_LED)
d.text((W - 300, 36), "08:20  2026-05-07", font=font_bold_lg, fill=AMBER)
d.text((W - 380, 64), "Ops Controller:", font=font_sm, fill=GRAY_LED)
d.text((W - 280, 64), "Martinez, R.", font=font_bold, fill=WHITE_LED)
d.text((W - 380, 80), "Source: HUMS Gateway v8.3", font=font_sm, fill=GRAY_LED)

# ── Column header row ─────────────────────────────────────────────────────────
COL_HDR_Y = 102
d.rectangle([4, COL_HDR_Y, W - 4, COL_HDR_Y + 36], fill=COL_HDR)

# Column definitions: label, x_start, width
COLS = [
    ("ACFT",        16,  140),
    ("GATE",        160, 110),
    ("FLT",         276, 130),
    ("HUMS STATUS", 410, 190),
    ("MX RELEASE",  604, 260),
    ("ENGINE 2",    868, 160),
    ("DISPATCH",    1032, 220),
    ("STATUS",      1256, 130),
]

for lbl, cx, cw in COLS:
    bbox = d.textbbox((0, 0), lbl, font=font_bold_sm)
    tw = bbox[2] - bbox[0]
    d.text((cx + (cw - tw) // 2, COL_HDR_Y + 9), lbl, font=font_bold_sm, fill=WHITE_LED)

# Vertical column separators
for _, cx, _ in COLS[1:]:
    d.line([cx, COL_HDR_Y, cx, H - 80], fill=(30, 40, 60), width=1)

# ── Aircraft rows ──────────────────────────────────────────────────────────────
aircraft_rows = [
    # (reg, gate, flt, hums, hums_ok, mx_rel, eng2, dispatch, status, highlight)
    ("N-4469", "A12", "JSV 2241", "GREEN",  True,  "CONFIRMED",      "NOMINAL",  "CLEARED",   "READY FOR PUSH", False),
    ("N-4471", "A14", "JSV 2247", "GREEN",  True,  "MR-742 CONFIRMED", "NOMINAL", "CLEARED",  "READY FOR PUSH", True),
    ("N-4472", "B07", "JSV 3112", "GREEN",  True,  "CONFIRMED",      "NOMINAL",  "CLEARED",   "READY FOR PUSH", False),
    ("N-4475", "B09", "JSV 3118", "YELLOW", False, "PENDING",        "REVIEW",   "ON HOLD",   "HOLD — MX REVIEW", False),
]

ROW_H = 72
for r_idx, row in enumerate(aircraft_rows):
    reg, gate, flt, hums, hums_ok, mx_rel, eng2, dispatch, status, highlight = row
    ry = COL_HDR_Y + 36 + r_idx * ROW_H
    bg = ROW_HIGH if highlight else (ROW_ALT if r_idx % 2 else PANEL_BG)
    d.rectangle([4, ry, W - 4, ry + ROW_H - 2], fill=bg)

    # Subtle left accent bar for highlighted row
    if highlight:
        d.rectangle([4, ry, 10, ry + ROW_H - 2], fill=GREEN_LED)

    cell_data = [reg, gate, flt, hums, mx_rel, eng2, dispatch, status]
    for c_idx, (col_lbl, cx, cw) in enumerate(COLS):
        val = cell_data[c_idx] if c_idx < len(cell_data) else ""

        if col_lbl == "ACFT":
            color = AMBER if highlight else AMBER_DIM
            f = font_mono_lg if highlight else font_mono
            d.text((cx + 8, ry + (ROW_H - 22) // 2), val, font=f, fill=color)

        elif col_lbl == "GATE":
            d.text((cx + 8, ry + (ROW_H - 18) // 2), val, font=font_mono, fill=CYAN)

        elif col_lbl == "FLT":
            d.text((cx + 8, ry + (ROW_H - 18) // 2), val, font=font_mono_sm, fill=WHITE_LED)

        elif col_lbl == "HUMS STATUS":
            led_color = GREEN_LED if hums_ok else YELLOW_LED
            # LED dot
            DOT_X = cx + 12
            DOT_Y = ry + ROW_H // 2 - 8
            d.ellipse([DOT_X, DOT_Y, DOT_X + 16, DOT_Y + 16], fill=led_color)
            d.text((DOT_X + 24, ry + (ROW_H - 18) // 2), val, font=font_bold, fill=led_color)

        elif col_lbl == "MX RELEASE":
            color = GREEN_LED if "CONFIRMED" in val else YELLOW_LED
            f = font_bold if highlight else font_reg
            # Word-wrap for long values
            if len(val) > 16:
                parts = val.split(" ", 1)
                d.text((cx + 8, ry + ROW_H // 2 - 20), parts[0], font=f, fill=color)
                if len(parts) > 1:
                    d.text((cx + 8, ry + ROW_H // 2), parts[1], font=font_bold_sm, fill=color)
            else:
                d.text((cx + 8, ry + (ROW_H - 18) // 2), val, font=f, fill=color)

        elif col_lbl == "ENGINE 2":
            color = GREEN_LED if val == "NOMINAL" else YELLOW_LED
            d.text((cx + 8, ry + (ROW_H - 18) // 2), val, font=font_bold, fill=color)

        elif col_lbl == "DISPATCH":
            color = GREEN_LED if val == "CLEARED" else YELLOW_LED
            d.text((cx + 8, ry + (ROW_H - 18) // 2), val, font=font_bold, fill=color)

        elif col_lbl == "STATUS":
            if "HOLD" in val:
                d.rounded_rectangle([cx + 4, ry + 16, cx + cw - 4, ry + ROW_H - 18], radius=4, fill=(100, 40, 0))
                d.text((cx + 8, ry + ROW_H // 2 - 9), "HOLD", font=font_bold, fill=YELLOW_LED)
            else:
                d.rounded_rectangle([cx + 4, ry + 16, cx + cw - 4, ry + ROW_H - 18], radius=4, fill=GREEN_DIM)
                bbox = d.textbbox((0, 0), "READY", font=font_bold)
                tw2 = bbox[2] - bbox[0]
                d.text((cx + (cw - tw2) // 2, ry + ROW_H // 2 - 9), "READY", font=font_bold, fill=(200, 255, 220))

    # Row separator
    d.line([4, ry + ROW_H - 2, W - 4, ry + ROW_H - 2], fill=(24, 30, 50), width=1)

# ── Annotation for N-4471 ─────────────────────────────────────────────────────
ANNO_Y = COL_HDR_Y + 36 + 1 * ROW_H + 4   # row 1 = N-4471
d.text((16, ANNO_Y + 50), "▶ HUMS post-MX  |  MR-742", font=font_sm, fill=(80, 200, 120))

# ── Alert ticker / status strip ───────────────────────────────────────────────
TICKER_Y = COL_HDR_Y + 36 + len(aircraft_rows) * ROW_H + 8
d.rectangle([4, TICKER_Y, W - 4, TICKER_Y + 30], fill=(14, 20, 10))
ticker_msg = (
    "  ●  N-4469 Gate A12: PUSH BACK AUTHORIZED   ●  N-4471 Gate A14: PUSH BACK AUTHORIZED — "
    "Engine 2 post-maintenance release confirmed (MR-742)   ●  N-4475 Gate B09: MX HOLD — "
    "awaiting hydraulic leak check signoff   ●  HUMS Gateway: all feeds nominal   "
)
d.text((12, TICKER_Y + 8), ticker_msg, font=font_sm, fill=GREEN_DIM)

# ── Footer ─────────────────────────────────────────────────────────────────────
FOOT_Y = H - 60
d.rectangle([4, FOOT_Y, W - 4, H - 4], fill=HEADER_BG)
d.text((12, FOOT_Y + 8),
       "FLIGHT OPS GROUND STATUS BOARD  |  JSAV Air  |  KDFW Terminal Ops  |  Display ID: OPS-BOARD-A14-08",
       font=font_sm, fill=GRAY_LED)
d.text((12, FOOT_Y + 26),
       "Data source: HUMS Gateway v8.3  |  MX data: WO system DFW-MRO  |  Refresh interval: 60s  |  "
       "All status data for planning purposes only — verify with crew chief before pushback",
       font=font_sm, fill=(60, 75, 100))
d.text((12, FOOT_Y + 44),
       "Camera: Sony BRC-X1000  |  Captured: 2026-05-07 08:20:00 LOCAL",
       font=font_sm, fill=(50, 65, 90))

# ── Save ───────────────────────────────────────────────────────────────────────
img.save(str(OUT_FILE), "JPEG", quality=92)

# ── EXIF ───────────────────────────────────────────────────────────────────────
ts = b"2026:05:07 08:20:00"
zeroth = {
    piexif.ImageIFD.Make: b"Sony",
    piexif.ImageIFD.Model: b"BRC-X1000",
    piexif.ImageIFD.Software: b"Sony Camera Firmware v3.07",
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
