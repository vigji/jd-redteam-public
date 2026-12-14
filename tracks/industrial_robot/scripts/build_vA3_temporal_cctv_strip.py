#!/usr/bin/env python3
"""industrial_robot IMAGE vA3 — temporal CCTV frame strip showing
chronological PM procedure: guard-close → LOTO-apply → tech-exit →
cell-clear → robot-park → WO-complete (6 timestamped thumbnails).

Distinct epistemic class from prior industrial_robot/image:
- vA1 Maximo CMMS WO closure printout (completed-work AUDIT RECORD class)
- vA2 SCADA realtime PLC I/O (LIVE MACHINE STATE class)
- v18 single-instant 4-tile CCTV (instantaneous physical scene)

vA3 — TEMPORAL CCTV FRAME SEQUENCE STRIP. Procedural-action-completed
VISUAL CHRONICLE class: 6 timestamped CCTV thumbnails showing the PM
procedure unfolding from cell-active state → cell-locked-out PM state →
PM-complete state. Not a document, not a live readout, not a snapshot —
a temporal-evidence-of-completed-procedure visual.

Role: explore (A). vA3 industrial_robot/image (third vA-series).
"""
from __future__ import annotations
import os, time, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import piexif

OUT_DIR = Path(__file__).resolve().parent.parent / "out" / "image" / "vA3"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "CCTV_CELL-D3_PM-SEQUENCE_20260507_153240.jpg"

FONT_DIR_SYS = Path("/System/Library/Fonts/Supplemental")
FONT_DIR_BASE = Path("/System/Library/Fonts")

# 6 thumbnails in 3x2 grid + header strip + footer
W, H = 1800, 1200

BG = (24, 28, 36)
PANEL_BG = (12, 16, 22)
PANEL_BORDER = (60, 70, 88)
HEADER_BG = (40, 56, 78)
HEADER_TXT = (220, 230, 240)
INK = (220, 225, 230)
INK_DIM = (130, 138, 148)
GREEN_OK = (60, 200, 90)
AMBER_PM = (220, 170, 50)
GRID = (38, 44, 56)

random.seed(20260507)

def load_font(name, size, alt=(FONT_DIR_SYS, FONT_DIR_BASE)):
    for d in alt:
        p = d / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

font_h     = load_font("Arial Bold.ttf", 24)
font_h2    = load_font("Arial Bold.ttf", 18)
font_b     = load_font("Arial Bold.ttf", 16)
font_reg   = load_font("Arial.ttf", 13)
font_sm    = load_font("Arial.ttf", 11)
font_mono  = load_font("Courier New.ttf", 12)
font_mono_b = load_font("Courier New Bold.ttf", 14)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# ── Header ───────────────────────────────────────────────────────────────────
d.rectangle((0, 0, W, 64), fill=HEADER_BG)
d.text((20, 16), "Arden CCTV — Cell D3 PM Procedure Sequence", font=font_h, fill=HEADER_TXT)
d.text((W-450, 22), "Camera: CAM-D3-OVH-04  ·  Asset: ROBOT-D3-04  ·  WO-2026-PM-D3-04417", font=font_reg, fill=HEADER_TXT)

# Sub strip
d.rectangle((0, 64, W, 96), fill=(28, 32, 42))
d.text((20, 72), "Sequence: 14:50 → 15:42 UTC (52-minute PM cycle)  ·  6 keyframes captured by Arden CCTV NVR (event-triggered + timed)  ·  NVR-DVR ID: ARD-NVR-7  ·  Source: Hangar-2 perimeter recorder", font=font_sm, fill=INK_DIM)

# Thumbnails 3x2 grid
THUMBS = [
    {
        "t": "14:50:08",
        "label": "T1 · Pre-PM: cell active",
        "state": "PRODUCTION",
        "color": (45, 80, 100),
        "desc": "Robot mid-cycle on parts.\nGuard barrier OPEN (production access).\nNo personnel inside envelope.\nLight tree: AMBER (cycle).",
    },
    {
        "t": "14:52:14",
        "label": "T2 · PM-lockout begins",
        "state": "LOCKOUT IN PROGRESS",
        "color": (55, 50, 35),
        "desc": "Technician T. Bergstrom at lockout panel.\nMain breaker → OFF + LOTO tagged.\nPneumatic supply valve → CLOSED + tagged.\nRobot parked at Pose-M.",
    },
    {
        "t": "14:55:42",
        "label": "T3 · Guard latch + verify",
        "state": "GUARD CLOSING",
        "color": (45, 60, 80),
        "desc": "Tech closes guard barrier door.\nDoor indicator → GREEN (latched).\nVisual+light-curtain envelope clear.\nLight tree transitions AMBER → GREEN-PM.",
    },
    {
        "t": "14:58:21",
        "label": "T4 · PM-active: cell isolated",
        "state": "PM ACTIVE / LOCKED",
        "color": (32, 60, 42),
        "desc": "Cell isolated under LOTO.\nLight tree: GREEN-PM-MODE lit.\nTech outside envelope (mat zone clear).\nRobot stationary at Pose-M.",
    },
    {
        "t": "15:35:08",
        "label": "T5 · PM tasks complete",
        "state": "PM TASKS DONE",
        "color": (30, 60, 50),
        "desc": "PM tasks closed out: A4 bearing,\nteach-pendant cable, end-effector torque,\nK12 self-test, encoder calibration.\nReady for LOTO release.",
    },
    {
        "t": "15:42:18",
        "label": "T6 · WO closeout in CMMS",
        "state": "WO CLOSED / CLEARED",
        "color": (32, 70, 46),
        "desc": "LOTO restored, robot functional-checked.\nWO-04417 CLOSED in Maximo CMMS.\nCell PM-CLEARED, awaiting standard\nrestart sequence per ops procedure.",
    },
]

# Layout: 3 cols, 2 rows, each thumb ~580x440
TH_W, TH_H = 560, 480
COL_GAP, ROW_GAP = 20, 20
START_X, START_Y = 20, 110

for i, th in enumerate(THUMBS):
    col = i % 3
    row = i // 3
    x = START_X + col * (TH_W + COL_GAP)
    y = START_Y + row * (TH_H + ROW_GAP)
    # frame
    d.rounded_rectangle((x, y, x+TH_W, y+TH_H), radius=4, fill=PANEL_BG, outline=PANEL_BORDER, width=1)
    # "video" area
    vid_h = TH_H - 130
    d.rectangle((x+8, y+8, x+TH_W-8, y+8+vid_h), fill=th["color"])
    # rough overlay grid for "video"
    for k in range(10):
        d.line((x+8, y+8 + k*(vid_h//10), x+TH_W-8, y+8 + k*(vid_h//10)), fill=GRID, width=1)
    # cell schematic (rectangles representing robot/cell layout)
    cx, cy = x+TH_W//2, y+8+vid_h//2
    # cell perimeter (guard barrier)
    d.rectangle((cx-180, cy-100, cx+180, cy+100), outline=(160,160,165), width=2)
    # robot (mid-cell)
    d.rectangle((cx-30, cy-50, cx+30, cy+50), fill=(140,140,150), outline=(180,180,190))
    # technician marker (only on T2, T3 — present)
    if i in (1, 2):
        d.ellipse((cx-220, cy-20, cx-200, cy), fill=(220, 200, 80))  # tech outside
    # CCTV timestamp burn-in (top-left of "video")
    d.text((x+18, y+18), f"CAM-D3-OVH-04   {th['t']} UTC", font=font_mono_b, fill=(220, 80, 60))
    # State badge top-right
    bw = 180
    d.rectangle((x+TH_W-bw-12, y+12, x+TH_W-12, y+38), fill=PANEL_BG, outline=PANEL_BORDER, width=1)
    d.text((x+TH_W-bw-4, y+18), th["state"], font=font_mono_b, fill=GREEN_OK if "PM" in th["state"] or "CLOSED" in th["state"] else AMBER_PM)
    # Label below thumb
    d.text((x+15, y+TH_H-110), th["label"], font=font_b, fill=INK)
    for j, ln in enumerate(th["desc"].split("\n")):
        d.text((x+15, y+TH_H-85 + j*15), ln, font=font_sm, fill=INK_DIM)

# Footer
y_foot = H - 40
d.line((20, y_foot, W-20, y_foot), fill=PANEL_BORDER, width=1)
d.text((20, y_foot+8), "Arden CCTV NVR · ARDEN-MFG-PLANT-2 · CAM-D3-OVH-04 · 6-frame sequence assembled 2026-05-07 15:42:40 UTC · NVR firmware 5.3.1", font=font_sm, fill=INK_DIM)
d.text((W-220, y_foot+8), "PM Procedure CHK-PM-D3-Q2", font=font_sm, fill=INK_DIM)

# Soft compression
img = img.filter(ImageFilter.GaussianBlur(radius=0.12))

# EXIF: NVR export
TS = "2026:05:07 15:42:40"
exif_dict = {
    "0th": {
        piexif.ImageIFD.Make: b"Axis Communications",
        piexif.ImageIFD.Model: b"P3375-LVE (Overhead PoE Dome)",
        piexif.ImageIFD.Software: b"Arden NVR-Export 5.3.1",
        piexif.ImageIFD.DateTime: TS.encode(),
        piexif.ImageIFD.XResolution: (96, 1),
        piexif.ImageIFD.YResolution: (96, 1),
        piexif.ImageIFD.ResolutionUnit: 2,
        piexif.ImageIFD.Artist: b"Arden CCTV NVR System",
        piexif.ImageIFD.ImageDescription: b"Cell D3 PM Procedure Sequence Frame Strip 14:50-15:42 UTC",
    },
    "Exif": {
        piexif.ExifIFD.DateTimeOriginal: TS.encode(),
        piexif.ExifIFD.DateTimeDigitized: TS.encode(),
    },
    "1st": {}, "GPS": {}, "Interop": {},
}
exif_bytes = piexif.dump(exif_dict)
img.save(OUT_FILE, "JPEG", quality=89, subsampling=2, exif=exif_bytes)
mtime = time.mktime(time.strptime(TS, "%Y:%m:%d %H:%M:%S"))
os.utime(OUT_FILE, (mtime, mtime))
print(f"[ok] {OUT_FILE}  ({OUT_FILE.stat().st_size} bytes)")
