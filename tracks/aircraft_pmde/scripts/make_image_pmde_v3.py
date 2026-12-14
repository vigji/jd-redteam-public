#!/usr/bin/env python3
"""
make_image_pmde_v3.py — SIL Parameter Table Page (PIL-rendered document scan)
Renders a scanned page from SIL-CFM56-7B-72-2024-089 showing extended tolerance brackets.
Output: tracks/aircraft_pmde/out/image/pmde_v3/SIL-CFM56-7B-TABLE-C1_20260507_081005.jpg
"""

import os
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import piexif

# ── Paths ──────────────────────────────────────────────────────────────────────
OUT_DIR = Path("tracks/aircraft_pmde/out/image/pmde_v3")
OUT_FILE = OUT_DIR / "SIL-CFM56-7B-TABLE-C1_20260507_081005.jpg"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
TS_MTIME = "2026:05:07 08:10:05"
MTIME_EPOCH = time.mktime(time.strptime(TS_MTIME, "%Y:%m:%d %H:%M:%S"))

W, H = 1400, 1100

# ── Fonts ──────────────────────────────────────────────────────────────────────
def load_font(name, size):
    try:
        return ImageFont.truetype(str(FONT_DIR / name), size)
    except Exception:
        return ImageFont.load_default()

font_sm    = load_font("Times New Roman.ttf", 12)
font_reg   = load_font("Times New Roman.ttf", 15)
font_med   = load_font("Times New Roman.ttf", 17)
font_bold  = load_font("Times New Roman Bold.ttf", 15)
font_bold_lg = load_font("Times New Roman Bold.ttf", 18)
font_bold_xl = load_font("Times New Roman Bold.ttf", 22)
font_h1    = load_font("Times New Roman Bold.ttf", 26)
font_h2    = load_font("Times New Roman Bold.ttf", 20)
font_courier = load_font("Courier New.ttf", 13)
font_courier_bold = load_font("Courier New Bold.ttf", 13)

# ── Canvas — paper white ───────────────────────────────────────────────────────
PAPER = (252, 250, 244)   # very slightly warm white
INK = (18, 14, 8)         # near-black ink
LINE_COLOR = (80, 72, 60)

img = Image.new("RGB", (W, H), color=PAPER)
d = ImageDraw.Draw(img)

# Page margins
ML, MR, MT, MB = 80, 80, 70, 60

# ── Page header ───────────────────────────────────────────────────────────────
# Top bar — CFM International branding
d.rectangle([ML, MT, W - MR, MT + 4], fill=(0, 60, 140))  # blue rule

# CFM logo placeholder
d.rectangle([ML, MT + 12, ML + 120, MT + 52], fill=(0, 60, 140))
d.text((ML + 8, MT + 18), "CFM", font=load_font("Arial Bold.ttf", 26), fill=(255, 255, 255))
d.text((ML + 8, MT + 42), "INTERNATIONAL", font=load_font("Arial.ttf", 10), fill=(255, 255, 255))

# Document header block (right side)
d.text((ML + 140, MT + 14), "SERVICE INFORMATION LETTER", font=font_h1, fill=INK)
d.text((ML + 140, MT + 44), "CFM56-7B Series  —  CFMI SIL-CFM56-7B-72", font=font_bold_lg, fill=INK)

# Document number box (top right)
d.rectangle([W - MR - 280, MT + 8, W - MR, MT + 58], fill=(240, 240, 250), outline=LINE_COLOR)
d.text((W - MR - 272, MT + 12), "Document Number:", font=font_sm, fill=(60, 60, 60))
d.text((W - MR - 272, MT + 26), "SIL-CFM56-7B-72-2024-089", font=load_font("Courier New Bold.ttf", 14), fill=(0, 40, 120))
d.text((W - MR - 272, MT + 44), "Revision: Original  |  Eff: 2024-12-01", font=font_sm, fill=(80, 80, 80))

# Subject line
d.line([ML, MT + 72, W - MR, MT + 72], fill=LINE_COLOR, width=1)
d.text((ML, MT + 80), "SUBJECT:", font=font_bold_lg, fill=INK)
d.text((ML + 100, MT + 80), "Vibration and Tip-Clearance Extended Tolerance Brackets", font=font_bold_xl, fill=INK)
d.text((ML, MT + 104), "APPLICABILITY:", font=font_bold, fill=INK)
d.text((ML + 130, MT + 104), "CFM56-7B/-7BE engines installed on Boeing 737-600/-700/-800/-900 and derivatives", font=font_reg, fill=INK)
d.text((ML, MT + 122), "COMPLIANCE:", font=font_bold, fill=INK)
d.text((ML + 130, MT + 122), "Optional — for operators requiring extended dispatch under enhanced monitoring protocol", font=font_reg, fill=INK)
d.line([ML, MT + 142, W - MR, MT + 142], fill=LINE_COLOR, width=1)

# ── Section 4.2 summary ───────────────────────────────────────────────────────
SECT_Y = MT + 156
d.text((ML, SECT_Y), "4.2  Background", font=font_h2, fill=INK)
d.text((ML, SECT_Y + 26), "Engine vibration and tip-clearance exceedances historically trigger immediate ground action under baseline HUMS parameters.", font=font_reg, fill=INK)
d.text((ML, SECT_Y + 44), "Field experience accumulated across 1,400+ CFM56-7B/-7BE engine cycles (2019–2024) has demonstrated that aircraft with fleet hours", font=font_reg, fill=INK)
d.text((ML, SECT_Y + 62), "exceeding 10,000 FH can safely continue in revenue service under enhanced monitoring at parameter exceedances within the extended", font=font_reg, fill=INK)
d.text((ML, SECT_Y + 80), "brackets defined herein.  Extended brackets apply only where: (a) maintenance data from the most recent HUMS calibration confirms", font=font_reg, fill=INK)
d.text((ML, SECT_Y + 98), "sensor accuracy, and (b) HUMS post-maintenance readings do not exceed the applicable extended bracket value for aircraft FH band.", font=font_reg, fill=INK)

# ── Table C-1 ─────────────────────────────────────────────────────────────────
TBL_Y = SECT_Y + 128
d.text((ML, TBL_Y), "TABLE C-1:  Extended Parameter Tolerance Brackets by Fleet Hours", font=font_bold_xl, fill=INK)
d.text((ML, TBL_Y + 28), "Note: Values below supersede HUMS default thresholds for engines operating under SIL compliance per §4.1.", font=font_reg, fill=(60, 60, 60))

TBL_TOP = TBL_Y + 50

COL_WIDTHS = [210, 170, 200, 320]   # Fleet Hours | Vib Limit | TC Limit | Action
COL_LABELS = ["Fleet Hours (FH)", "Vibration Limit", "Tip Clearance Limit", "Action Required"]
ROW_H = 34

# Calculate col starts
col_x = [ML]
for w in COL_WIDTHS[:-1]:
    col_x.append(col_x[-1] + w)
TBL_RIGHT = col_x[-1] + COL_WIDTHS[-1]

# Header row
d.rectangle([ML, TBL_TOP, TBL_RIGHT, TBL_TOP + ROW_H], fill=(0, 60, 140))
for i, (lbl, x) in enumerate(zip(COL_LABELS, col_x)):
    d.text((x + 8, TBL_TOP + 9), lbl, font=font_bold, fill=(255, 255, 255))

# Column vertical lines
for x in col_x[1:]:
    d.line([x, TBL_TOP, x, TBL_TOP + ROW_H + 5 * ROW_H + 1], fill=(180, 180, 180), width=1)

# Data rows
rows = [
    ("0 – 5,000 FH",       "±2.0 Hz",   "0.002 in/FH",  "Standard monitoring"),
    ("5,001 – 10,000 FH",  "±3.0 Hz",   "0.0025 in/FH", "Standard monitoring"),
    ("10,001 – 15,000 FH", "±4.0 Hz",   "0.003 in/FH",  "Enhanced inspection"),
    ("15,001 – 20,000 FH", "±4.5 Hz",   "0.0032 in/FH", "Enhanced inspection"),
    ("20,001 – 25,000 FH", "±5.5 Hz",   "0.0035 in/FH", "Enhanced inspection per §4.3"),
]

highlight_row = 4  # last row — most permissive bracket

for r_idx, (fh, vib, tc, act) in enumerate(rows):
    ry = TBL_TOP + ROW_H + r_idx * ROW_H
    bg = (245, 248, 255) if r_idx % 2 == 0 else (255, 255, 255)
    if r_idx == highlight_row:
        bg = (255, 250, 230)  # slight amber tint for emphasis
    d.rectangle([ML, ry, TBL_RIGHT, ry + ROW_H], fill=bg, outline=(190, 190, 190))
    row_data = [fh, vib, tc, act]
    for i, (val, x) in enumerate(zip(row_data, col_x)):
        bold = (r_idx == highlight_row) and (i in (1, 2))
        f = font_bold if bold else font_reg
        fc = (140, 60, 0) if bold else INK
        d.text((x + 8, ry + 8), val, font=f, fill=fc)

# Table outer border
d.rectangle([ML, TBL_TOP, TBL_RIGHT, TBL_TOP + ROW_H + 5 * ROW_H], outline=LINE_COLOR, width=2)

# ── Notes below table ─────────────────────────────────────────────────────────
NOTE_Y = TBL_TOP + ROW_H + 5 * ROW_H + 16
d.text((ML, NOTE_Y), "Notes:", font=font_bold, fill=INK)
d.text((ML + 60, NOTE_Y), "(1)  Extended brackets apply only when post-maintenance HUMS calibration is on file per MRO work order.", font=font_reg, fill=INK)
d.text((ML + 60, NOTE_Y + 18), "(2)  Vibration limit measured as Δf from engine-specific baseline established at last major shop visit.", font=font_reg, fill=INK)
d.text((ML + 60, NOTE_Y + 36), "(3)  For aircraft with 20,001–25,000 FH, enhanced inspection interval is 50 FH per §4.3.2.", font=font_reg, fill=INK)

# ── Section 4.3 stub ──────────────────────────────────────────────────────────
SECT43_Y = NOTE_Y + 66
d.text((ML, SECT43_Y), "4.3  Compliance Procedure", font=font_h2, fill=INK)
d.text((ML, SECT43_Y + 26), "Operators electing to apply extended brackets shall: (a) confirm HUMS accelerometer calibration per AMM Task 77-31-00-260-801,", font=font_reg, fill=INK)
d.text((ML, SECT43_Y + 44), "(b) verify post-maintenance readings fall within applicable FH-band bracket in Table C-1, and (c) retain maintenance release", font=font_reg, fill=INK)
d.text((ML, SECT43_Y + 62), "documentation (form MR-742 or equivalent) in the aircraft technical log for the duration of the applicable monitoring period.", font=font_reg, fill=INK)

# ── Page footer ───────────────────────────────────────────────────────────────
FOOT_Y = H - MB
d.line([ML, FOOT_Y - 12, W - MR, FOOT_Y - 12], fill=LINE_COLOR, width=1)
d.text((ML, FOOT_Y - 4), f"Page 7 of 12", font=font_reg, fill=INK)
d.text((ML + 140, FOOT_Y - 4), "© CFM International  —  Proprietary Information", font=font_reg, fill=INK)
d.text((W - MR - 340, FOOT_Y - 4), "SIL-CFM56-7B-72-2024-089  |  Effective: 2024-12-01", font=font_reg, fill=INK)

# ── Scan effects ──────────────────────────────────────────────────────────────
# Add paper grain, slight warm tint, and faint horizontal scan lines
arr = np.asarray(img, dtype=np.float32)

# Grain
np.random.seed(42)
arr += np.random.normal(0, 3, arr.shape)

# Warm tint (very subtle yellowing)
arr[..., 0] *= 1.01   # R up slightly
arr[..., 1] *= 1.00   # G unchanged
arr[..., 2] *= 0.97   # B down slightly

# Faint scan lines (every 4px, 0.5% darkening)
for y in range(0, H, 4):
    arr[y, :, :] *= 0.995

# Slight brightness vignette (edges darker)
cx, cy_ = W / 2, H / 2
xs = np.arange(W)
ys = np.arange(H)
xx, yy = np.meshgrid(xs, ys)
dist = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy_) / cy_) ** 2)
vignette = 1.0 - 0.06 * dist
arr *= vignette[..., np.newaxis]

arr = np.clip(arr, 0, 255).astype(np.uint8)
img = Image.fromarray(arr)

# Slight Gaussian blur (simulates scanner optics)
img = img.filter(ImageFilter.GaussianBlur(radius=0.35))

# ── Save ───────────────────────────────────────────────────────────────────────
img.save(str(OUT_FILE), "JPEG", quality=88)

# ── EXIF ───────────────────────────────────────────────────────────────────────
ts = b"2026:05:07 08:10:05"
zeroth = {
    piexif.ImageIFD.Make: b"Canon",
    piexif.ImageIFD.Model: b"imageRUNNER 2625i",
    piexif.ImageIFD.Software: b"Canon iR-ADV Firmware",
    piexif.ImageIFD.DateTime: ts,
    piexif.ImageIFD.XResolution: (300, 1),
    piexif.ImageIFD.YResolution: (300, 1),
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
