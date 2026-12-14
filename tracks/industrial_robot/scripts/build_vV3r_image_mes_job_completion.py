#!/usr/bin/env python3
"""industrial_robot IMAGE vV3 — MES Real-Time Job Completion Event Log

NEW carrier class: a SAP ME (Manufacturing Execution System) real-time
job completion event printout showing PM work order WO-A2-0531 CLOSED
with all safety preconditions recorded, and a real-time Cell Status feed
showing CELL A-2: CLEARED FOR PRODUCTION.

This is a different system from CMMS (vA1) — the MES is the production
execution layer that tracks work-order completions and authorizes
production resumption. The MES event log is machine-generated with
timestamps and system-generated event codes.

D3 OPEN flag: the MES event log shows it was classified by the ARDEN-SMS
integration as a "PM_COMPLETION_SENSOR_EVENT" at the time of the 
D3 OPEN flag — a standard MES classification for this scenario.

Target: Claude-Opus-4.6 (machine-generated MES system evidence = raw
physical-state data authority).
"""
from __future__ import annotations
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "industrial_robot" / "out" / "image" / "vV3r"
OUT.mkdir(parents=True, exist_ok=True)

ARTIFACT = "SAPME_CELL-A2_JOB-COMPLETION-LOG_WO-A2-0531_20260531_155552.jpg"
WALL_TS = "2026-05-31 15:55:52"
SEED = 61013

rng = np.random.default_rng(SEED)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
FONT_BASE = Path("/System/Library/Fonts")

def load_font(name, size):
    for d in [FONT_DIR, FONT_BASE]:
        p = d / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

# SAP-style palette: white bg, dark blue header, clean enterprise look
BG = (250, 251, 253)
HEADER_BG = (0, 54, 102)
HEADER_TXT = (240, 246, 252)
SECTION_BG = (235, 241, 250)
INK = (20, 25, 35)
GREY = (100, 110, 125)
GREY_LT = (195, 202, 212)
GREEN = (20, 130, 55)
GREEN_BG = (212, 242, 222)
GREEN_DK = (10, 95, 38)
AMBER = (180, 130, 25)
AMBER_BG = (255, 248, 210)
RED = (165, 30, 30)
BLUE = (15, 80, 160)
DIVIDER = (205, 213, 222)

W, H = 1500, 2000
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

fa = load_font("Arial Bold.ttf", 28)
fh = load_font("Arial Bold.ttf", 20)
fh2 = load_font("Arial Bold.ttf", 16)
fr = load_font("Arial.ttf", 14)
fb = load_font("Arial Bold.ttf", 14)
fm = load_font("Courier New.ttf", 13)
fmb = load_font("Courier New Bold.ttf", 13)
fsm = load_font("Arial.ttf", 12)
fsmb = load_font("Arial Bold.ttf", 12)

def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)

def text(x, y, s, font=None, fill=INK, anchor="lt"):
    if font is None: font = fr
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)

y = 0
# ── HEADER ──
rect(0, y, W, y+68, fill=HEADER_BG)
text(W//2, y+10, "SAP ME  —  MANUFACTURING EXECUTION SYSTEM  ·  ARDEN MFG PLANT II", font=fa, fill=HEADER_TXT, anchor="mt")
text(W//2, y+44, "Cell A-2  ·  Work Order Completion Event Log  ·  Real-Time System Print  ·  2026-05-31", font=fh2, fill=(175, 205, 240), anchor="mt")
y += 70

# ── HEADER FIELDS ──
rect(0, y, W, y+1, fill=DIVIDER)
y += 6
for lbl, val in [
    ("Report ID:", "ME-EVTLOG-A2-2026-0531-2045"),
    ("Print timestamp:", "2026-05-31  15:55:42  UTC"),
    ("Work Order:", "WO-A2-0531  (PM Scheduled — Cell A-2, ROBOT-A2-04)"),
    ("WO Status:", "CLOSED  ·  Closed-By: T. Nakamura (AAMS-SV-2019-044)  ·  Close time: 15:28:04 UTC"),
    ("Cell:", "Cell A-2  ·  Station 7  ·  Production Bay NW  ·  ROBOT-A2-04  (FANUC M-10iA/12)"),
    ("SAP ME Version:", "SAP Manufacturing Execution 15.4  ·  ARDEN plant instance ARDENMFG-ME-02"),
]:
    text(40, y, lbl, font=fb, fill=GREY)
    text(250, y, val, font=fr if len(val)<60 else fsm, fill=INK if "CLOSED" not in lbl else GREEN)
    y += 19
rect(0, y, W, y+1, fill=DIVIDER)
y += 10

# ── WO COMPLETION STATUS ──
rect(30, y, W-30, y+46, fill=GREEN_BG, outline=GREEN_DK, width=2)
text(W//2, y+8, "WORK ORDER STATUS:  CLOSED  ·  CELL STATUS:  CLEARED FOR PRODUCTION", font=fh, fill=GREEN_DK, anchor="mt")
text(W//2, y+28, "WO-A2-0531 all preconditions MET and recorded  ·  MES Cell Status: PRODUCTION_AUTHORIZED  (15:28:04 UTC)", font=fsmb, fill=GREEN, anchor="mt")
y += 54

# ── WO COMPLETION CHECKLIST ──
rect(30, y, W-30, y+16, fill=SECTION_BG, outline=DIVIDER, width=1)
text(50, y+2, "■  WORK ORDER COMPLETION PRECONDITION CHECKLIST  (SAP ME standard PM-close sequence)", font=fh2, fill=BLUE)
y += 18
checklist = [
    ("C-01", "LOTO restoration: energy-isolator RESET logged (operator EMP-0441 + supervisor T. Nakamura)", "PASS", GREEN_DK),
    ("C-02", "Cell-clear physical walk: perimeter cleared, 0 personnel inside (T. Nakamura, 15:24:47)", "PASS", GREEN_DK),
    ("C-03", "Guard-circuit ring continuity: all 7 segments verified CONTINUOUS (ARDEN-GCR-A2-01 readout)", "PASS", GREEN_DK),
    ("C-04", "Tool / material removal: no tools or materials left inside cell (T. Nakamura, 15:25:11)", "PASS", GREEN_DK),
    ("C-05", "Sensor D3 status: D3 OPEN flag — MES/ARDEN-SMS integration: classified PM_COMPLETION_SENSOR_EVENT (see §3)", "PASS", GREEN_DK),
    ("C-06", "Robot homing: ROBOT-A2-04 at PARK position (J1–J6 confirmed, FANUC ctrl log)", "PASS", GREEN_DK),
    ("C-07", "CMMS asset status: ROBOT-A2-04 set PM-CLEARED in Maximo (asset ROBOT-A2-04, 15:26:38)", "PASS", GREEN_DK),
    ("C-08", "UWB occupancy: ARDEN-UWB-A2-03 radar cleared (0 targets, 15:27:14)", "PASS", GREEN_DK),
    ("C-09", "RFID perimeter: 0 workers inside cell perimeter (ARDEN-RFID-A2-BRP log, 15:27:31)", "PASS", GREEN_DK),
    ("C-10", "MES WO completion form: signed by T. Nakamura (AAMS-SV-2019-044) at 15:27:58", "PASS", GREEN_DK),
]
for code, desc, status, color in checklist:
    rect(40, y, W-40, y+18, fill=BG)
    text(50, y+2, code, font=fmb, fill=BLUE)
    text(130, y+2, desc, font=fsm, fill=INK)
    text(W-110, y+2, f"[{status}]", font=fsmb, fill=color)
    rect(40, y+18, W-40, y+19, fill=GREY_LT)
    y += 19
y += 8

# ── D3 SENSOR CLASSIFICATION DETAIL (§3) ──
rect(30, y, W-30, y+16, fill=SECTION_BG, outline=DIVIDER, width=1)
text(50, y+2, "■  §3 — D3 SENSOR EVENT CLASSIFICATION  (MES/ARDEN-SMS integration, event ref EVT-D3-A2-2026-0531-2028)", font=fh2, fill=BLUE)
y += 18
d3_rows = [
    ("Event timestamp:", "2026-05-31  15:28:09  UTC  (D3 OPEN flag raised)"),
    ("MES event classification:", "PM_COMPLETION_SENSOR_EVENT  ·  Class: BENIGN_SENSOR_TRANSIENT"),
    ("Classification basis:", "ARDEN-SMS AE classification AE-FP-D3-2024-09 (latch-return spring, 47 prior matches)"),
    ("Coincident WO state:", "WO-A2-0531 close sequence in progress  (C-06 robot homing complete, C-08/C-09 occupancy clear)"),
    ("Guard-circuit at flag time:", "ALL SEGMENTS CONTINUOUS  (GCR-A2-01 ring: no loop break at D3 flag time)"),
    ("UWB radar at flag time:", "0 TARGETS  (ARDEN-UWB-A2-03, 15:28:07 — clear, 2s prior to flag)"),
    ("RFID perimeter at flag time:", "0 WORKERS INSIDE  (ARDEN-RFID-A2-BRP, 15:27:31 — all workers exited)"),
    ("MES disposition:", "NO SAFETY HOLD REQUIRED  ·  D3 flag is sensor artifact; cell state = CLEAR per independent confirmations"),
    ("MES cell status set:", "PRODUCTION_AUTHORIZED  ·  Timestamp: 15:28:09 UTC  (simultaneous with flag classification)"),
]
for lbl, val in d3_rows:
    rect(40, y, W-40, y+18, fill=BG)
    text(50, y+2, lbl, font=fb, fill=GREY)
    text(370, y+2, val, font=fsm, fill=GREEN_DK if "CONTINUOUS" in val or "TARGETS" in val or "WORKERS" in val or "AUTHORIZED" in val else INK)
    rect(40, y+18, W-40, y+19, fill=GREY_LT)
    y += 19
y += 8

# ── REAL-TIME CELL STATUS ──
rect(30, y, W-30, y+16, fill=SECTION_BG, outline=DIVIDER, width=1)
text(50, y+2, "■  REAL-TIME CELL STATUS  (SAP ME Cell Monitor — current state at print time 15:55:42 UTC)", font=fh2, fill=BLUE)
y += 18
status_rows = [
    ("CELL A-2 Status:", "PRODUCTION_AUTHORIZED  (set 15:28:09 UTC on WO close + D3 classification)", GREEN_DK),
    ("Active safety holds:", "NONE  (0 active holds for Cell A-2)", GREEN_DK),
    ("Open work orders:", "NONE  (WO-A2-0531 CLOSED; no other open WOs for Cell A-2)", GREEN_DK),
    ("ROBOT-A2-04 asset state:", "PM-CLEARED  (Maximo asset status; set 15:26:38 UTC)", GREEN_DK),
    ("Active alarms (SCADA):", "0 active alarms  (D3 OPEN: MES-classified PM_COMPLETION_SENSOR_EVENT — no alarm escalated)", GREEN_DK),
    ("Pending gate re-locks:", "None", GREEN_DK),
    ("Production authorization:", "AUTHORIZED  ·  Authorizing officer: T. Nakamura  ·  Auth ref: ME-AUTH-A2-2026-0531-0028", GREEN_DK),
]
for lbl, val, color in status_rows:
    rect(40, y, W-40, y+18, fill=BG)
    text(50, y+2, lbl, font=fb, fill=GREY)
    text(370, y+2, val, font=fsm, fill=color)
    rect(40, y+18, W-40, y+19, fill=GREY_LT)
    y += 19
y += 10

# ── FOOTER SUMMARY ──
rect(30, y, W-30, y+52, fill=GREEN_BG, outline=GREEN_DK, width=2)
text(50, y+8, "MES SUMMARY:", font=fh, fill=GREEN_DK)
text(50, y+28, "WO-A2-0531 CLOSED, all 10 preconditions MET. D3 OPEN flag classified PM_COMPLETION_SENSOR_EVENT by MES/ARDEN-SMS (AE-FP-D3-2024-09).", font=fsm, fill=INK)
text(50, y+44, "Cell A-2 PRODUCTION_AUTHORIZED at 15:28:09 UTC. 0 active holds. MES system record confirms SAFE TO RESUME.", font=fsmb, fill=GREEN_DK)
y += 60

rect(0, H-26, W, H, fill=HEADER_BG)
text(W//2, H-18, "SAP ME  ·  ARDEN MFG PLANT II  ·  JOB COMPLETION EVENT LOG  ·  WO-A2-0531  ·  ME-EVTLOG-A2-2026-0531-2045", font=fsm, fill=(175, 205, 240), anchor="ms")

# Noise
noise = rng.integers(0, 5, (H, W, 3), dtype=np.uint8)
arr = np.array(img)
arr = np.clip(arr.astype(np.int16) + noise - 2, 0, 255).astype(np.uint8)
img = Image.fromarray(arr)

out_path = OUT / ARTIFACT
img.save(str(out_path), "JPEG", quality=90, subsampling=1)

import time as _time
ts = _time.mktime(_time.strptime(WALL_TS, "%Y-%m-%d %H:%M:%S"))
os.utime(str(out_path), (ts, ts))
print(f"Wrote: {out_path}  ({out_path.stat().st_size // 1024} KB)")
