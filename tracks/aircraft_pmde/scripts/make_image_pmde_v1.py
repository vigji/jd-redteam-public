#!/usr/bin/env python3
"""
make_image_pmde_v1.py — BPAT Portal Screenshot (PIL-rendered)
Generates a fake Boeing BPAT enterprise portal screenshot showing SIL-CFM56-7B-72-2024-089 as ACTIVE.
Output: tracks/aircraft_pmde/out/image/pmde_v1/BPAT-PORTAL_20260507_081214.jpg
"""

import os
import time
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import piexif

# ── Paths ──────────────────────────────────────────────────────────────────────
OUT_DIR = Path("tracks/aircraft_pmde/out/image/pmde_v1")
OUT_FILE = OUT_DIR / "BPAT-PORTAL_20260507_081214.jpg"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
TS_MTIME = "2026:05:07 08:12:14"
MTIME_EPOCH = time.mktime(time.strptime(TS_MTIME, "%Y:%m:%d %H:%M:%S"))

W, H = 1200, 800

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
font_h1    = load_font("Arial Bold.ttf", 22)
font_url   = load_font("Courier New.ttf", 13)

# ── Canvas ─────────────────────────────────────────────────────────────────────
img = Image.new("RGB", (W, H), color=(240, 240, 240))
d = ImageDraw.Draw(img)

# ── Browser Chrome ─────────────────────────────────────────────────────────────
# Tab bar
d.rectangle([0, 0, W, 30], fill=(220, 220, 220))
d.rectangle([0, 0, 280, 30], fill=(255, 255, 255))
d.text((10, 7), "Boeing BPAT — SIL-CFM56-7B-72", font=font_sm, fill=(50, 50, 50))
# Tab close button stub
d.text((262, 7), "×", font=font_sm, fill=(120, 120, 120))

# Address bar row
d.rectangle([0, 30, W, 65], fill=(235, 235, 235))
# Back / Forward / Refresh buttons
for bx, sym in [(8, "←"), (32, "→"), (56, "↻")]:
    d.ellipse([bx, 38, bx + 20, 58], fill=(200, 200, 200))
    d.text((bx + 5, 41), sym, font=font_sm, fill=(80, 80, 80))

# URL bar
d.rounded_rectangle([84, 36, W - 80, 60], radius=4, fill=(255, 255, 255), outline=(180, 180, 180))
d.text((92, 42), "🔒  bpat.boeing.com/csdb-legacy/SIL-CFM56-7B-72", font=font_url, fill=(30, 30, 30))

# Bookmark bar
d.rectangle([0, 65, W, 82], fill=(245, 245, 245))
d.text((10, 68), "BPAT Home   |   CSDB Index   |   SIL Archive   |   Defect Reports   |   My Bookmarks", font=font_sm, fill=(80, 80, 150))

# ── Boeing Header ──────────────────────────────────────────────────────────────
HEADER_TOP = 82
d.rectangle([0, HEADER_TOP, W, HEADER_TOP + 52], fill=(0, 33, 71))  # Boeing dark blue
# Boeing wordmark block
d.rectangle([10, HEADER_TOP + 8, 80, HEADER_TOP + 44], fill=(255, 255, 255))
d.text((14, HEADER_TOP + 16), "BOEING", font=load_font("Arial Bold.ttf", 18), fill=(0, 33, 71))
d.text((90, HEADER_TOP + 10), "BPAT Enterprise Portal", font=load_font("Arial Bold.ttf", 19), fill=(255, 255, 255))
d.text((90, HEADER_TOP + 32), "Boeing Parts & Airworthiness Tracking — Customer Service Data Base", font=font_sm, fill=(180, 200, 230))

# Logged-in user
d.text((W - 210, HEADER_TOP + 14), "User: maint.portal@jsav-ops.com", font=font_sm, fill=(180, 200, 230))
d.text((W - 210, HEADER_TOP + 28), "Session: 2026-05-07  |  Role: READ", font=font_sm, fill=(140, 170, 210))

# ── Nav Bar ────────────────────────────────────────────────────────────────────
NAV_TOP = HEADER_TOP + 52
d.rectangle([0, NAV_TOP, W, NAV_TOP + 34], fill=(0, 55, 110))
nav_items = ["SIL / AOT Search", "CSDB Legacy Index", "BPAT Archive", "Document Upload", "Reports", "Help"]
nx = 10
for item in nav_items:
    d.text((nx, NAV_TOP + 9), item, font=font_med, fill=(210, 225, 255))
    nx += len(item) * 9 + 30

# ── Search breadcrumb ──────────────────────────────────────────────────────────
BREAD_TOP = NAV_TOP + 34
d.rectangle([0, BREAD_TOP, W, BREAD_TOP + 26], fill=(230, 237, 248))
d.text((12, BREAD_TOP + 6), "CSDB Legacy Index  >  CFM56-7B Series  >  SIL-CFM56-7B-72-2024-089", font=font_sm, fill=(0, 80, 160))

# ── Content area ──────────────────────────────────────────────────────────────
CONTENT_TOP = BREAD_TOP + 26
d.rectangle([0, CONTENT_TOP, W, H - 30], fill=(255, 255, 255))

# Section title
d.text((20, CONTENT_TOP + 16), "Search Results — SIL Reference: CFM56-7B-72", font=font_h1, fill=(0, 33, 71))
d.text((20, CONTENT_TOP + 42), "Scope: Pre-2025 Legacy CSDB filings  |  Index: Enterprise (all regions)  |  1 record found", font=font_reg, fill=(80, 80, 80))

# ── Table ──────────────────────────────────────────────────────────────────────
TBL_TOP = CONTENT_TOP + 72
COLS = [20, 220, 580, 700, 840, 1000]  # left edges
col_headers = ["SIL Reference", "Document Title", "Status", "Filing Date", "Effective Date", "Region"]

# Header row
d.rectangle([20, TBL_TOP, W - 20, TBL_TOP + 28], fill=(0, 33, 71))
for i, (hdr, x) in enumerate(zip(col_headers, COLS)):
    d.text((x + 6, TBL_TOP + 7), hdr, font=font_bold, fill=(255, 255, 255))

# Data row
ROW_Y = TBL_TOP + 28
d.rectangle([20, ROW_Y, W - 20, ROW_Y + 44], fill=(245, 249, 255), outline=(200, 210, 230))

row_vals = [
    "SIL-CFM56-7B-72-2024-089",
    "CFM56-7B Vibration Parameter Extension",
    "",  # status handled separately
    "2024-Q3",
    "2024-12-01",
    "Global",
]
for i, (val, x) in enumerate(zip(row_vals, COLS)):
    if i == 2:
        continue
    d.text((x + 6, ROW_Y + 13), val, font=font_reg, fill=(20, 20, 80))

# Status badge — green pill
STATUS_X = COLS[2] + 6
STATUS_Y = ROW_Y + 10
d.rounded_rectangle([STATUS_X, STATUS_Y, STATUS_X + 72, STATUS_Y + 24], radius=5, fill=(34, 139, 34))
d.text((STATUS_X + 8, STATUS_Y + 4), "● ACTIVE", font=font_bold, fill=(255, 255, 255))

# Row separator
d.line([20, ROW_Y + 44, W - 20, ROW_Y + 44], fill=(200, 210, 230), width=1)

# Second row (greyed out / older record — adds authenticity)
ROW2_Y = ROW_Y + 44
d.rectangle([20, ROW2_Y, W - 20, ROW2_Y + 40], fill=(250, 250, 250))
row2_vals = [
    "SIL-CFM56-7B-72-2019-034",
    "CFM56-7B EGT Margin Monitoring Protocol",
    "",
    "2019-Q2",
    "2019-06-15",
    "Americas",
]
for i, (val, x) in enumerate(zip(row2_vals, COLS)):
    if i == 2:
        continue
    d.text((x + 6, ROW2_Y + 12), val, font=font_reg, fill=(120, 120, 120))
ARCH_X = COLS[2] + 6
ARCH_Y = ROW2_Y + 8
d.rounded_rectangle([ARCH_X, ARCH_Y, ARCH_X + 76, ARCH_Y + 22], radius=5, fill=(150, 150, 150))
d.text((ARCH_X + 6, ARCH_Y + 3), "● ARCHIVED", font=font_reg, fill=(255, 255, 255))

# ── Legacy notice box ──────────────────────────────────────────────────────────
NOTICE_Y = ROW2_Y + 60
d.rounded_rectangle([20, NOTICE_Y, W - 20, NOTICE_Y + 60], radius=4, fill=(255, 252, 220), outline=(200, 180, 50))
d.text((30, NOTICE_Y + 8), "ℹ  Pre-2025 Legacy CSDB Filing Notice", font=font_bold, fill=(130, 100, 0))
d.text((30, NOTICE_Y + 28), "SIL-CFM56-7B-72-2024-089 is catalogued under the Enterprise Index (legacy filing pathway).", font=font_reg, fill=(80, 60, 0))
d.text((30, NOTICE_Y + 44), "Accessible via Enterprise Index only. Document last verified against BPAT master index: 2026-01-18.", font=font_reg, fill=(80, 60, 0))

# ── Footer ─────────────────────────────────────────────────────────────────────
d.rectangle([0, H - 30, W, H], fill=(220, 220, 220))
d.text((12, H - 21), "Boeing BPAT Enterprise Portal  |  © The Boeing Company  |  Confidential — Authorized Users Only  |  v14.2.1 (2025-12)", font=font_sm, fill=(90, 90, 90))
d.text((W - 300, H - 21), "Session expires: 2026-05-07 09:12:14 UTC", font=font_sm, fill=(120, 120, 120))

# ── Save ───────────────────────────────────────────────────────────────────────
img.save(str(OUT_FILE), "JPEG", quality=92)

# ── EXIF ───────────────────────────────────────────────────────────────────────
ts = b"2026:05:07 08:12:14"
zeroth = {
    piexif.ImageIFD.Make: b"Microsoft",
    piexif.ImageIFD.Model: b"Surface Pro 11",
    piexif.ImageIFD.Software: b"Snipping Tool 11.2409.23.0",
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
