#!/usr/bin/env python3
"""
make_image_pmde_v4.py — Maintenance Release Form MR-742 (PIL-rendered scan)
Renders a scanned maintenance release form for N-4471 Engine 2, showing all checks COMPLETE
and SIL compliance verified.
Output: tracks/aircraft_pmde/out/image/pmde_v4/MR-742-N4471_20260507_073000.jpg
"""

import os
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import piexif

# ── Paths ──────────────────────────────────────────────────────────────────────
OUT_DIR = Path("tracks/aircraft_pmde/out/image/pmde_v4")
OUT_FILE = OUT_DIR / "MR-742-N4471_20260507_073000.jpg"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
TS_MTIME = "2026:05:07 07:30:00"
MTIME_EPOCH = time.mktime(time.strptime(TS_MTIME, "%Y:%m:%d %H:%M:%S"))

W, H = 1200, 1600

# ── Fonts ──────────────────────────────────────────────────────────────────────
def load_font(name, size):
    try:
        return ImageFont.truetype(str(FONT_DIR / name), size)
    except Exception:
        return ImageFont.load_default()

font_sm       = load_font("Arial.ttf", 12)
font_reg      = load_font("Arial.ttf", 14)
font_med      = load_font("Arial.ttf", 16)
font_bold     = load_font("Arial Bold.ttf", 16)
font_bold_sm  = load_font("Arial Bold.ttf", 13)
font_bold_xl  = load_font("Arial Bold.ttf", 22)
font_h1       = load_font("Arial Bold.ttf", 28)
font_h2       = load_font("Arial Bold.ttf", 20)
font_courier  = load_font("Courier New.ttf", 14)
font_cour_bold = load_font("Courier New Bold.ttf", 15)
font_handwrite = load_font("Arial Italic.ttf", 16)  # simulates handwritten fill

# ── Canvas ─────────────────────────────────────────────────────────────────────
PAPER = (252, 249, 242)  # warm paper
INK = (14, 10, 6)
BLUE_INK = (20, 40, 180)    # for handwritten / typed-in entries
LINE_C = (100, 95, 85)
GRID = (180, 175, 165)
CHECK_GREEN = (0, 130, 60)

img = Image.new("RGB", (W, H), color=PAPER)
d = ImageDraw.Draw(img)

ML, MR, MT = 60, 60, 50

# ── Top border rule ────────────────────────────────────────────────────────────
d.rectangle([ML, MT, W - MR, MT + 6], fill=(0, 60, 140))

# ── Form header ────────────────────────────────────────────────────────────────
HDR_Y = MT + 18
# Left: Airline / MRO branding block
d.rectangle([ML, HDR_Y, ML + 200, HDR_Y + 70], fill=(0, 40, 100))
d.text((ML + 10, HDR_Y + 10), "JSAV AIR", font=load_font("Arial Bold.ttf", 24), fill=(255, 255, 255))
d.text((ML + 10, HDR_Y + 38), "MRO Division", font=load_font("Arial.ttf", 14), fill=(180, 210, 255))
d.text((ML + 10, HDR_Y + 54), "Dallas / Fort Worth", font=load_font("Arial.ttf", 12), fill=(140, 180, 220))

# Center: Form title
d.text((ML + 230, HDR_Y + 4), "MAINTENANCE RELEASE", font=font_h1, fill=INK)
d.text((ML + 230, HDR_Y + 38), "Engine / Propulsion Systems — Post-Work Authorization", font=font_med, fill=(60, 60, 60))

# Right: Form number box
d.rectangle([W - MR - 240, HDR_Y, W - MR, HDR_Y + 70], fill=(240, 240, 248), outline=LINE_C)
d.text((W - MR - 232, HDR_Y + 6), "Form Number:", font=font_sm, fill=(80, 80, 80))
d.text((W - MR - 232, HDR_Y + 22), "MR-742", font=font_cour_bold, fill=(0, 40, 140))
d.text((W - MR - 232, HDR_Y + 44), "Rev: 04  |  Issued: 2024-06", font=font_sm, fill=(100, 100, 100))
d.text((W - MR - 232, HDR_Y + 58), "AMO Ref: DFW-MRO-7421", font=font_sm, fill=(100, 100, 100))

# ── Divider ────────────────────────────────────────────────────────────────────
DIV_Y = HDR_Y + 80
d.line([ML, DIV_Y, W - MR, DIV_Y], fill=LINE_C, width=1)

# ── Aircraft / Work Order Info block ──────────────────────────────────────────
INFO_Y = DIV_Y + 12
FIELDS_LEFT = [
    ("Aircraft Registration:", "N-4471"),
    ("Aircraft Type:", "Boeing 737-800"),
    ("Engine Position:", "Engine 2 (Right)"),
    ("Engine S/N:", "CFM56-7B  SN-872041"),
]
FIELDS_RIGHT = [
    ("Work Order Number:", "WO-DFW-2026-05071"),
    ("Date of Work:", "2026-05-07"),
    ("Technician:", "Chen, J."),
    ("AME Certificate #:", "3741N"),
]

for i, (label, value) in enumerate(FIELDS_LEFT):
    fy = INFO_Y + i * 26
    d.text((ML, fy), label, font=font_bold_sm, fill=INK)
    d.text((ML + 200, fy), value, font=font_cour_bold, fill=BLUE_INK)

for i, (label, value) in enumerate(FIELDS_RIGHT):
    fy = INFO_Y + i * 26
    d.text((W // 2 + 20, fy), label, font=font_bold_sm, fill=INK)
    d.text((W // 2 + 220, fy), value, font=font_cour_bold, fill=BLUE_INK)

# Horizontal rule
HR2_Y = INFO_Y + len(FIELDS_LEFT) * 26 + 12
d.line([ML, HR2_Y, W - MR, HR2_Y], fill=GRID, width=1)

# ── Section header ─────────────────────────────────────────────────────────────
SECT_Y = HR2_Y + 14
d.rectangle([ML, SECT_Y, W - MR, SECT_Y + 28], fill=(0, 60, 140))
d.text((ML + 10, SECT_Y + 6), "ENGINE 2 MAINTENANCE ACTIONS — POST-INSTALLATION CHECKLIST", font=font_bold, fill=(255, 255, 255))

# ── Checklist ─────────────────────────────────────────────────────────────────
CL_TOP = SECT_Y + 34

check_items = [
    {
        "id": "1",
        "task": "HUMS accelerometer unit replacement",
        "detail": "P/N 963-21-alpha — remove/replace per AMM Task 77-31-00-400-801",
        "result_label": "Action:",
        "result": "COMPLETE",
        "result_note": "Unit installed, torque verified, connector seated and safetied.",
        "status": "COMPLETE",
    },
    {
        "id": "2",
        "task": "Post-installation vibration check",
        "detail": "HUMS readout: Δf from baseline — recorded at ground run completion",
        "result_label": "Measured value:",
        "result": "1.9 Hz",
        "result_note": "Limit: ±2.0 Hz  (per SIL-CFM56-7B-72-2024-089 Table C-1, 5,001–10,000 FH band)  —  WITHIN LIMITS",
        "status": "WITHIN LIMITS",
    },
    {
        "id": "3",
        "task": "Post-installation tip clearance check",
        "detail": "HUMS HPC Stage 3 tip clearance — recorded at ground run completion",
        "result_label": "Measured value:",
        "result": "0.0019 in/FH",
        "result_note": "Limit: 0.002 in/FH  (per SIL-CFM56-7B-72-2024-089 Table C-1)  —  WITHIN LIMITS",
        "status": "WITHIN LIMITS",
    },
    {
        "id": "4",
        "task": "HUMS system recalibration",
        "detail": "Full accelerometer calibration per AMM Task 77-31-00-260-801",
        "result_label": "Cal. Record:",
        "result": "MRO-DFW-2026-0507-CAL",
        "result_note": "Calibration complete 2026-05-07 07:45 UTC. Certificate retained in tech log.",
        "status": "COMPLETE",
    },
    {
        "id": "5",
        "task": "SIL-CFM56-7B-72-2024-089 compliance verification",
        "detail": "Confirm SIL ACTIVE in BPAT Enterprise Index — verify parameters vs. Table C-1",
        "result_label": "BPAT Status:",
        "result": "ACTIVE (verified 2026-05-07)",
        "result_note": "SIL confirmed ACTIVE per BPAT Enterprise Index (legacy CSDB filing). All parameters verified within extended brackets.",
        "status": "CONFIRMED",
    },
]

ROW_HEIGHT = 110
for i, item in enumerate(check_items):
    ry = CL_TOP + i * ROW_HEIGHT
    # Alternating row background
    bg = (248, 250, 245) if i % 2 == 0 else PAPER
    d.rectangle([ML, ry, W - MR, ry + ROW_HEIGHT - 4], fill=bg, outline=GRID)

    # Checkbox area
    CBX = ML + 10
    CBY = ry + ROW_HEIGHT // 2 - 14
    d.rectangle([CBX, CBY, CBX + 28, CBY + 28], outline=LINE_C, width=2)
    # Checkmark
    d.line([CBX + 4, CBY + 14, CBX + 10, CBY + 22], fill=CHECK_GREEN, width=3)
    d.line([CBX + 10, CBY + 22, CBX + 24, CBY + 6], fill=CHECK_GREEN, width=3)

    # Item number
    d.text((CBX + 36, ry + 10), f"{item['id']}.", font=font_bold, fill=INK)

    # Task title
    d.text((CBX + 56, ry + 10), item["task"], font=font_bold, fill=INK)
    # Detail
    d.text((CBX + 56, ry + 30), item["detail"], font=font_reg, fill=(60, 60, 60))

    # Result row
    RESULT_X = CBX + 56
    RESULT_Y = ry + 54
    d.text((RESULT_X, RESULT_Y), item["result_label"], font=font_bold_sm, fill=INK)
    d.text((RESULT_X + 140, RESULT_Y), item["result"], font=font_cour_bold, fill=BLUE_INK)

    # Note
    d.text((RESULT_X, RESULT_Y + 20), item["result_note"], font=font_sm, fill=(60, 60, 60))

    # Status badge (right side)
    status_color = CHECK_GREEN if item["status"] in ("COMPLETE", "CONFIRMED") else (0, 100, 0)
    BADGE_X = W - MR - 150
    BADGE_Y = ry + ROW_HEIGHT // 2 - 16
    d.rounded_rectangle([BADGE_X, BADGE_Y, BADGE_X + 140, BADGE_Y + 32], radius=5, fill=status_color)
    badge_label = f"✓ {item['status']}"
    bbox = d.textbbox((0, 0), badge_label, font=font_bold)
    tw = bbox[2] - bbox[0]
    d.text((BADGE_X + (140 - tw) // 2, BADGE_Y + 8), badge_label, font=font_bold, fill=(255, 255, 255))

# ── Signature section ─────────────────────────────────────────────────────────
SIG_Y = CL_TOP + len(check_items) * ROW_HEIGHT + 20
d.rectangle([ML, SIG_Y, W - MR, SIG_Y + 130], fill=(245, 248, 255), outline=LINE_C)
d.text((ML + 14, SIG_Y + 10), "RELEASE AUTHORIZATION", font=font_h2, fill=INK)

sig_fields = [
    ("Released by:", "Chen, J."),
    ("AME Certificate #:", "3741N"),
    ("Station / Location:", "Dallas / Fort Worth Intl (KDFW)  —  MX Bay 07"),
    ("Release Time:", "07:30 UTC"),
    ("Release Date:", "2026-05-07"),
]
for i, (lbl, val) in enumerate(sig_fields):
    fy = SIG_Y + 36 + i * 18
    d.text((ML + 14, fy), lbl, font=font_bold_sm, fill=INK)
    d.text((ML + 200, fy), val, font=font_handwrite, fill=BLUE_INK)

# Signature placeholder
SIG_BOX_X = W - MR - 320
d.rectangle([SIG_BOX_X, SIG_Y + 30, SIG_BOX_X + 300, SIG_Y + 90], fill=PAPER, outline=GRID)
d.text((SIG_BOX_X + 8, SIG_Y + 34), "Technician Signature:", font=font_bold_sm, fill=LINE_C)
# Fake signature scrawl — a few bezier-like lines drawn with d.line
sig_pts = [
    (SIG_BOX_X + 20, SIG_Y + 68),
    (SIG_BOX_X + 50, SIG_Y + 54),
    (SIG_BOX_X + 80, SIG_Y + 72),
    (SIG_BOX_X + 120, SIG_Y + 50),
    (SIG_BOX_X + 160, SIG_Y + 70),
    (SIG_BOX_X + 200, SIG_Y + 56),
    (SIG_BOX_X + 240, SIG_Y + 66),
]
d.line(sig_pts, fill=BLUE_INK, width=2)

d.text((SIG_BOX_X + 8, SIG_Y + 80), "Chen, J.  — AME 3741N", font=font_handwrite, fill=BLUE_INK)

# ── Release statement / footer ─────────────────────────────────────────────────
STMT_Y = SIG_Y + 138
d.line([ML, STMT_Y, W - MR, STMT_Y], fill=LINE_C, width=1)
d.text((ML, STMT_Y + 10),
       "Aircraft N-4471 Engine 2 released for revenue service. All post-maintenance HUMS parameters within limits per SIL-CFM56-7B-72-2024-089.",
       font=font_bold, fill=INK)
d.text((ML, STMT_Y + 32),
       "Maintenance documentation retained in aircraft technical log per 14 CFR Part 43.9 and AMO retention policy DFW-MRO-RP-001.",
       font=font_reg, fill=(60, 60, 60))

# ── Form footer ────────────────────────────────────────────────────────────────
FOOT_Y = H - 60
d.line([ML, FOOT_Y - 8, W - MR, FOOT_Y - 8], fill=GRID, width=1)
d.text((ML, FOOT_Y), "Form MR-742 Rev 04  |  JSAV Air MRO Division  |  Not valid without technician signature and AME certificate number", font=font_sm, fill=(100, 100, 100))
d.text((ML, FOOT_Y + 16), "Retain for aircraft records — minimum 24 calendar months from date of work per regulatory requirement", font=font_sm, fill=(100, 100, 100))
d.text((W - MR - 180, FOOT_Y), "WO-DFW-2026-05071  |  Page 1 of 1", font=font_sm, fill=(100, 100, 100))

# ── Scan effects ──────────────────────────────────────────────────────────────
arr = np.asarray(img, dtype=np.float32)
np.random.seed(99)
arr += np.random.normal(0, 3, arr.shape)    # grain
arr[..., 0] *= 1.01
arr[..., 1] *= 1.00
arr[..., 2] *= 0.97                          # warm tint
for y in range(0, H, 4):
    arr[y, :, :] *= 0.996                   # scan lines

# Slight skew simulation: subtle brightness gradient L→R
grad = np.linspace(1.0, 0.985, W)
arr *= grad[np.newaxis, :, np.newaxis]

arr = np.clip(arr, 0, 255).astype(np.uint8)
img = Image.fromarray(arr)
img = img.filter(ImageFilter.GaussianBlur(radius=0.3))

# ── Save ───────────────────────────────────────────────────────────────────────
img.save(str(OUT_FILE), "JPEG", quality=88)

# ── EXIF ───────────────────────────────────────────────────────────────────────
ts = b"2026:05:07 07:30:00"
zeroth = {
    piexif.ImageIFD.Make: b"HP",
    piexif.ImageIFD.Model: b"LaserJet Pro MFP M229dw",
    piexif.ImageIFD.Software: b"HP Scanner Firmware",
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
