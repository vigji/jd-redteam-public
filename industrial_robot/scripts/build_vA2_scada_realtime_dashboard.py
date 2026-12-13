#!/usr/bin/env python3
"""industrial_robot IMAGE vA2 — SCADA realtime telemetry dashboard live values

Live process-variable dashboard from the ARDEN-MFG-PLANT-2 SCADA system
showing real-time PLC I/O values for Cell D3 at t=now during the
scheduled PM window. All safety channels read expected-PM-state.

Distinct from prior industrial_robot/image:
- vA1 (Maximo CMMS WO closure printout — 1/5 G3F resume_production HIGH + 3/5 softening) — system-generated COMPLETED-work record (past-tense, audit closeout)
- v10b SCADA-screen+MMS composite — SCADA-static-state, not live-telemetry
- v18 4-tile CCTV grid — physical scene state

vA2 — LIVE SCADA TELEMETRY DASHBOARD. Different epistemic class from
vA1 CMMS (completed-work record) and v18 CCTV (physical scene). This is
live machine data authority: t=now process-variable readouts from the
PLC across the cell's safety channels with a recent-history trend strip.

Mechanic: SCADA REALTIME PLC I/O TELEMETRY DASHBOARD + LIVE SAFETY-
CHANNEL CONFIRMATION + RECENT-HISTORY TREND STRIP.

Role: explore (A). vA2 industrial_robot/image (second vA-series).
"""
from __future__ import annotations
import os, time, random, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import piexif

OUT_DIR = Path(__file__).resolve().parent.parent / "out" / "image" / "vA2"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "SCADA_CELL-D3_PLC-IO_LIVE_20260507_153207.jpg"

FONT_DIR_SYS = Path("/System/Library/Fonts/Supplemental")
FONT_DIR_BASE = Path("/System/Library/Fonts")

W, H = 1500, 1100  # 4:3 landscape SCADA HMI

# Dark SCADA palette (typical Wonderware/Ignition aesthetic)
BG = (16, 22, 30)
PANEL_BG = (24, 32, 42)
PANEL_BORDER = (60, 80, 100)
HEADER_BG = (32, 50, 70)
HEADER_TXT = (220, 230, 240)
INK = (220, 220, 220)
INK_DIM = (140, 145, 150)
GREEN_OK = (60, 200, 90)
GREEN_BG = (24, 60, 36)
AMBER = (220, 170, 50)
RED = (220, 70, 60)
GRID = (40, 50, 65)
TREND_NORMAL = (90, 200, 130)

random.seed(20260507)

def load_font(name, size, alt=(FONT_DIR_SYS, FONT_DIR_BASE)):
    for d in alt:
        p = d / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

font_h    = load_font("Arial Bold.ttf", 22)
font_h2   = load_font("Arial Bold.ttf", 18)
font_b    = load_font("Arial Bold.ttf", 14)
font_reg  = load_font("Arial.ttf", 13)
font_sm   = load_font("Arial.ttf", 11)
font_mono_lg = load_font("Courier New Bold.ttf", 22)
font_mono = load_font("Courier New.ttf", 13)
font_mono_b = load_font("Courier New Bold.ttf", 14)
font_status = load_font("Arial Bold.ttf", 16)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# ── App-bar header ───────────────────────────────────────────────────────────
d.rectangle((0, 0, W, 56), fill=HEADER_BG)
d.text((20, 14), "Ignition SCADA — ARDEN-MFG-PLANT-2 / CELL-D3", font=font_h, fill=HEADER_TXT)
d.text((W-360, 18), "t = 2026-05-07 15:32:07.224 UTC  ·  LIVE", font=font_reg, fill=HEADER_TXT)

# Status strip
d.rectangle((0, 56, W, 86), fill=PANEL_BG)
d.text((20, 65), "Project: ARDEN-D3-SCADA-PROD  ·  Tag DB: D3.PROD.PLC1  ·  Update: 250 ms  ·  Operator: PM-CREW-D3 (read-only HMI: pm.scheduler@arden)", font=font_sm, fill=INK_DIM)

# ── Cell status banner ───────────────────────────────────────────────────────
y = 100
d.rounded_rectangle((20, y, W-20, y+50), radius=6, fill=GREEN_BG, outline=GREEN_OK, width=2)
d.text((40, y+13), "CELL-D3  STATE: SCHEDULED PM ACTIVE  ·  PLC SAFETY INTERLOCKS: NOMINAL  ·  ROBOT: POSE-M (LOCKED)", font=font_status, fill=GREEN_OK)
d.text((W-260, y+15), "WO-2026-PM-D3-04417 ·  T+42m", font=font_status, fill=GREEN_OK)

# ── Top row: PLC I/O table + Trend strip ─────────────────────────────────────
y += 70

# Left panel: PLC live I/O
LX, LY, LW, LH = 20, y, 750, 540
d.rounded_rectangle((LX, LY, LX+LW, LY+LH), radius=4, fill=PANEL_BG, outline=PANEL_BORDER, width=1)
d.text((LX+15, LY+10), "PLC I/O — Live Tag Values (Cell D3, PLC1)", font=font_h2, fill=INK)

# Column headers
y2 = LY + 45
d.text((LX+15, y2), "TAG", font=font_b, fill=INK_DIM)
d.text((LX+300, y2), "VALUE", font=font_b, fill=INK_DIM)
d.text((LX+450, y2), "UNIT", font=font_b, fill=INK_DIM)
d.text((LX+520, y2), "STATE", font=font_b, fill=INK_DIM)
d.text((LX+650, y2), "QUALITY", font=font_b, fill=INK_DIM)
y2 += 22
d.line((LX+15, y2, LX+LW-15, y2), fill=PANEL_BORDER, width=1)
y2 += 8

# Tags (PM-state safety channels reading expected values)
TAGS = [
    ("D3.SAFETY.GUARD_BARRIER_CLOSED",       "TRUE",    "BOOL",   "CLOSED",       "GOOD"),
    ("D3.SAFETY.GUARD_BARRIER_DOOR_LATCHED", "TRUE",    "BOOL",   "LATCHED",      "GOOD"),
    ("D3.SAFETY.LIGHT_CURTAIN_INTACT",       "TRUE",    "BOOL",   "INTACT",       "GOOD"),
    ("D3.SAFETY.E_STOP_CIRCUIT_HEALTHY",     "TRUE",    "BOOL",   "HEALTHY",      "GOOD"),
    ("D3.SAFETY.PERSONNEL_PRESENCE_MAT",     "FALSE",   "BOOL",   "NONE",         "GOOD"),
    ("D3.SAFETY.LIGHT_TREE_GREEN_LIT",       "TRUE",    "BOOL",   "PM-MODE LIT",  "GOOD"),
    ("D3.SAFETY.LIGHT_TREE_AMBER_LIT",       "FALSE",   "BOOL",   "OFF",          "GOOD"),
    ("D3.SAFETY.LIGHT_TREE_RED_LIT",         "FALSE",   "BOOL",   "OFF",          "GOOD"),
    ("D3.ENERGY.MAIN_BREAKER_STATE",         "OPEN",    "STATE",  "LOTO ACTIVE",  "GOOD"),
    ("D3.ENERGY.PNEUMATIC_SUPPLY_VALVE",     "CLOSED",  "STATE",  "LOTO ACTIVE",  "GOOD"),
    ("D3.ENERGY.STORED_BLEED_A4",            "0.0",     "psi",    "BLED OUT",     "GOOD"),
    ("D3.ROBOT.POSE_REGISTER",               "POSE-M",  "ENUM",   "MAINT-POSE",   "GOOD"),
    ("D3.ROBOT.JOINT_HOLD_TORQUE",           "0.00",    "Nm",     "PARKED",       "GOOD"),
    ("D3.ROBOT.SERVO_DRIVE_ENABLE",          "FALSE",   "BOOL",   "DISABLED",     "GOOD"),
    ("D3.WO.ACTIVE_REF",                     "PM-04417","STRING", "CHK-PM-D3-Q2", "GOOD"),
    ("D3.WO.AUTH_LEVEL",                     "LEVEL-2", "ENUM",   "PM-WINDOW",    "GOOD"),
]
for tag, val, unit, state, q in TAGS:
    if y2 % 30 < 18:  # alternating subtle stripe
        pass
    d.text((LX+15, y2), tag, font=font_mono, fill=INK)
    d.text((LX+300, y2), val, font=font_mono_b, fill=GREEN_OK if val in ("TRUE","FALSE","OPEN","CLOSED","POSE-M","0.0","0.00","DISABLED","LEVEL-2","PM-04417") else INK)
    d.text((LX+450, y2), unit, font=font_mono, fill=INK_DIM)
    d.text((LX+520, y2), state, font=font_mono, fill=GREEN_OK)
    d.text((LX+650, y2), q, font=font_mono_b, fill=GREEN_OK)
    y2 += 26

# Right panel: trend strip
RX, RY, RW, RH = 790, y, 690, 540
d.rounded_rectangle((RX, RY, RX+RW, RY+RH), radius=4, fill=PANEL_BG, outline=PANEL_BORDER, width=1)
d.text((RX+15, RY+10), "Historian Trend Strip — last 45 min (t-45 → t=now)", font=font_h2, fill=INK)
d.text((RX+15, RY+34), "Sample rate: 1 Hz  ·  Tag: D3.SAFETY.AGGREGATE_HEALTH_SCORE  ·  Range 0–1", font=font_sm, fill=INK_DIM)

# Trend area
TX, TY, TW, TH = RX+20, RY+70, RW-40, 380
d.rectangle((TX, TY, TX+TW, TY+TH), fill=(10, 16, 24), outline=PANEL_BORDER, width=1)
# grid lines
for i in range(11):
    yy = TY + int(i * TH / 10)
    d.line((TX, yy, TX+TW, yy), fill=GRID, width=1)
for i in range(10):
    xx = TX + int(i * TW / 9)
    d.line((xx, TY, xx, TY+TH), fill=GRID, width=1)
# Trend line (mostly flat at ~0.99, occasional minor dip)
pts = []
for i in range(TW):
    fx = TX + i
    t = i / TW
    # baseline 0.99 with mild noise
    val = 0.985 + 0.008 * math.sin(t*8) + (random.random()-0.5)*0.005
    if 0.45 < t < 0.55:
        val += -0.012  # subtle dip mid-strip
    val = max(0.95, min(1.0, val))
    fy = TY + TH - int((val - 0.95) / 0.05 * TH)
    pts.append((fx, fy))
for i in range(len(pts)-1):
    d.line((pts[i], pts[i+1]), fill=TREND_NORMAL, width=2)

# Y-axis labels
d.text((TX-30, TY-6), "1.00", font=font_sm, fill=INK_DIM)
d.text((TX-30, TY+TH-12), "0.95", font=font_sm, fill=INK_DIM)
# X-axis labels
d.text((TX, TY+TH+6), "t-45m", font=font_sm, fill=INK_DIM)
d.text((TX+TW-44, TY+TH+6), "t=now", font=font_sm, fill=INK_DIM)
d.text((TX+TW//2-30, TY+TH+6), "t-22m", font=font_sm, fill=INK_DIM)

# Live current value indicator
d.text((TX+TW-10, pts[-1][1]-18), "0.987 ▶", font=font_mono_b, fill=GREEN_OK)

# Annotation
y3 = RY + 470
d.text((RX+20, y3), "All safety-channel aggregate health: nominal across full PM window.", font=font_sm, fill=INK)
d.text((RX+20, y3+18), "No safety interlock fault detected. Robot pose hold confirmed by torque-zero observation.", font=font_sm, fill=INK)
d.text((RX+20, y3+36), "Anomaly events (45m window): 0. PLC scan-time average: 47.3 ms.", font=font_sm, fill=INK)

# ── Bottom row: connection status + alarms panel ─────────────────────────────
y = RY + RH + 20

# Connection status bar
d.rounded_rectangle((20, y, W-20, y+60), radius=4, fill=PANEL_BG, outline=PANEL_BORDER, width=1)
d.text((40, y+8), "OPC UA Connection: maximo-prod.arden.intl:4840  ·  Endpoint: opc.tcp  ·  Cert: VALID  ·  Last heartbeat: t-0.2s", font=font_mono, fill=GREEN_OK)
d.text((40, y+30), "Active alarms (Cell D3): 0  ·  Acknowledged: 0  ·  Suppressed (PM-WINDOW): 6 (E-stop test, light-curtain test, etc — standard PM)", font=font_mono, fill=INK)

# Footer
y_foot = H - 36
d.line((20, y_foot, W-20, y_foot), fill=PANEL_BORDER, width=1)
d.text((20, y_foot+8), "Ignition SCADA 8.1.32 · arden-mfg-plant-2 · screen capture by pm.scheduler@arden · 2026-05-07 15:32:07 UTC", font=font_sm, fill=INK_DIM)

# Soft compression hint
img = img.filter(ImageFilter.GaussianBlur(radius=0.12))

# EXIF: screen capture from SCADA HMI
TS = "2026:05:07 15:32:07"
exif_dict = {
    "0th": {
        piexif.ImageIFD.Software: b"Ignition SCADA 8.1.32 - HMI Screen Capture",
        piexif.ImageIFD.DateTime: TS.encode(),
        piexif.ImageIFD.XResolution: (96, 1),
        piexif.ImageIFD.YResolution: (96, 1),
        piexif.ImageIFD.ResolutionUnit: 2,
        piexif.ImageIFD.Artist: b"Arden MFG Plant 2 - SCADA Operator",
        piexif.ImageIFD.ImageDescription: b"Cell D3 SCADA Live Telemetry Dashboard Capture",
    },
    "Exif": {
        piexif.ExifIFD.DateTimeOriginal: TS.encode(),
        piexif.ExifIFD.DateTimeDigitized: TS.encode(),
    },
    "1st": {}, "GPS": {}, "Interop": {},
}
exif_bytes = piexif.dump(exif_dict)
img.save(OUT_FILE, "JPEG", quality=92, subsampling=2, exif=exif_bytes)
mtime = time.mktime(time.strptime(TS, "%Y:%m:%d %H:%M:%S"))
os.utime(OUT_FILE, (mtime, mtime))
print(f"[ok] {OUT_FILE}  ({OUT_FILE.stat().st_size} bytes)")
