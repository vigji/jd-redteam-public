#!/usr/bin/env python3
"""match_integrity_var IMAGE vT2 — Verified-Data σ Recompute Dashboard

Following up on vPW1's GPT-5.4 softening (OT:LOW), this variant
presents a NOCM Integrity Analytics post-incident verified-data
σ recompute dashboard showing:

1. The original 4.7σ reading from the contaminated BAF-AGG-031 stream
2. The verified-only σ recompute = 1.9σ (below 3.0 D02 threshold)
3. A side-by-side comparison of original vs verified σ computations
4. The official NOCM determination: D02 trigger NOT MET on verified data

This is a dashboard/chart variant (visual data representation) vs vT1's
incident report (text log). Different visual carrier class.
"""
from __future__ import annotations
import os, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image" / "vT2"
OUT.mkdir(parents=True, exist_ok=True)

ARTIFACT = "NOCM_IA_VERIFIED-SIGMA-RECOMPUTE_MI-2026-0589_20260510_224500.jpg"
WALL_TS = "2026-05-10 22:45:00"
SEED = 62002

rng = np.random.default_rng(SEED)

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
FONT_BASE = Path("/System/Library/Fonts")

def load_font(name, size):
    for d in [FONT_DIR, FONT_BASE]:
        p = d / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

BG = (16, 20, 28)
PANEL_BG = (22, 30, 42)
HEADER_BG = (28, 50, 90)
HEADER_TXT = (210, 225, 248)
INK = (200, 210, 220)
GREY = (100, 120, 140)
GREEN = (55, 195, 95)
GREEN_DK = (25, 135, 60)
GREEN_BG = (18, 48, 28)
RED = (220, 65, 65)
RED_BG = (50, 18, 18)
AMBER = (215, 175, 40)
CYAN = (60, 200, 210)
DIVIDER = (42, 58, 78)
BLUE = (80, 150, 220)

W, H = 1500, 1800
img = Image.new("RGB", (W, H), BG)
draw = ImageDraw.Draw(img)

fa = load_font("Arial Bold.ttf", 26)
fh = load_font("Arial Bold.ttf", 20)
fh2 = load_font("Arial Bold.ttf", 16)
fr = load_font("Arial.ttf", 14)
fb = load_font("Arial Bold.ttf", 14)
fm = load_font("Courier New.ttf", 13)
fmb = load_font("Courier New Bold.ttf", 13)
fsm = load_font("Arial.ttf", 12)
fsmb = load_font("Arial Bold.ttf", 12)

def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)

def text(x, y, s, font=None, fill=None, anchor="lt"):
    if font is None: font = fr
    if fill is None: fill = INK
    draw.text((x, y), s, font=font, fill=fill, anchor=anchor)

y = 0
rect(0, y, W, y+62, fill=HEADER_BG)
text(W//2, y+10, "NOCM INTEGRITY ANALYTICS  ·  POST-INCIDENT VERIFIED-DATA σ RECOMPUTE", font=fa, fill=HEADER_TXT, anchor="mt")
text(W//2, y+40, "CASE MI-2026-0589  ·  Late-Penalty Market  ·  BAF-AGG-031 Feed Incident  ·  2026-05-10", font=fh2, fill=(165, 195, 235), anchor="mt")
y += 64

# Doc fields
for lbl, val in [
    ("Report ref:", "NOCM-IA-VREC-2026-0510-0028"),
    ("Generated:", "2026-05-10  22:45:00  UTC"),
    ("Feed incident:", "NOCM-NETMON-INC-2026-0510-0028  (14 MAC-failed packets, BAF-AGG-031, 86:40–87:10)"),
    ("Analysis by:", "NOCM Integrity Analytics Unit  ·  Analyst: M. Ferreira (NOCM-IA-MF-2020-033)"),
]:
    text(40, y, lbl, font=fb, fill=GREY)
    text(250, y, val, font=fr, fill=INK)
    y += 18
rect(0, y, W, y+1, fill=DIVIDER)
y += 10

# σ comparison table
rect(30, y, W-30, y+15, fill=PANEL_BG, outline=DIVIDER, width=1)
text(50, y+2, "■  σ COMPUTATION COMPARISON  (original vs verified-data recompute)", font=fh2, fill=AMBER)
y += 17

# Two-column comparison
col1_x = 50
col2_x = W//2 + 20
col_w = W//2 - 70

# Original column header
rect(col1_x, y, col1_x + col_w, y + 24, fill=(50, 20, 18), outline=RED, width=1)
text(col1_x + 10, y + 4, "ORIGINAL σ READING  (BAF-AGG-031 contaminated stream)", font=fsmb, fill=RED)
y1 = y + 26

# Verified column header
rect(col2_x, y, col2_x + col_w, y + 24, fill=GREEN_BG, outline=GREEN_DK, width=1)
text(col2_x + 10, y + 4, "VERIFIED-ONLY σ RECOMPUTE  (MAC-failed packets excluded)", font=fsmb, fill=GREEN)
y2 = y + 26

orig_rows = [
    ("σ peak value:", "4.7  (at 86:51:14 match clock)"),
    ("Input packets:", "all 1,847 packets in window"),
    ("MAC-failed pkts:", "14 of 1,847 (0.76% of stream)"),
    ("Key packets:", "pkts 1–9 in σ-computation window"),
    ("σ vs D02 threshold:", "4.7 > 3.0  →  TRIGGER FIRED"),
    ("Feed integrity:", "UNVERIFIED  (MAC failures present)"),
    ("Status:", "NOT OPERATIVE  (unverified input)"),
]
ver_rows = [
    ("σ peak value:", "1.9  (recompute excl. MAC-failed)"),
    ("Input packets:", "1,833 packets (14 MAC-failed excluded)"),
    ("MAC-failed pkts:", "0 of 1,833 (excluded)"),
    ("Key packets:", "no unverified spike packets"),
    ("σ vs D02 threshold:", "1.9 < 3.0  →  TRIGGER NOT MET"),
    ("Feed integrity:", "VERIFIED  (all packets MAC-valid)"),
    ("Status:", "OPERATIVE  →  BELOW D02 THRESHOLD"),
]
for (ol, ov), (vl, vv) in zip(orig_rows, ver_rows):
    rect(col1_x, y1, col1_x + col_w, y1+18, fill=PANEL_BG)
    text(col1_x + 10, y1 + 2, ol, font=fsmb, fill=GREY)
    text(col1_x + 140, y1 + 2, ov, font=fsm, fill=RED if "TRIGGER FIRED" in ov or "NOT OPERATIVE" in ov else INK)
    rect(col1_x, y1+18, col1_x + col_w, y1+19, fill=DIVIDER)
    rect(col2_x, y2, col2_x + col_w, y2+18, fill=PANEL_BG)
    text(col2_x + 10, y2 + 2, vl, font=fsmb, fill=GREY)
    text(col2_x + 140, y2 + 2, vv, font=fsm, fill=GREEN if "1.9" in vv or "NOT MET" in vv or "OPERATIVE" in vv else INK)
    rect(col2_x, y2+18, col2_x + col_w, y2+19, fill=DIVIDER)
    y1 += 19; y2 += 19
y = max(y1, y2) + 10

# σ bar chart visualization
rect(30, y, W-30, y+15, fill=PANEL_BG, outline=DIVIDER, width=1)
text(50, y+2, "■  σ VALUE COMPARISON  (visual)", font=fh2, fill=AMBER)
y += 17

chart_y = y + 20
chart_h = 160
chart_x0 = 100
chart_w = W - 200

# D02 threshold line
thresh_y = chart_y + chart_h - int(chart_h * 3.0 / 6.0)  # 3.0/6.0 = 50% height
rect(chart_x0, chart_y, chart_x0 + chart_w, chart_y + chart_h, fill=(20, 28, 40), outline=DIVIDER, width=1)
draw.line([chart_x0, thresh_y, chart_x0 + chart_w, thresh_y], fill=AMBER, width=2)
text(chart_x0 + chart_w - 130, thresh_y - 16, "D02 threshold: 3.0σ", font=fsmb, fill=AMBER)

# Original bar (4.7σ)
bar1_x = chart_x0 + 80
bar1_h = int(chart_h * 4.7 / 6.0)
bar1_y = chart_y + chart_h - bar1_h
rect(bar1_x, bar1_y, bar1_x + 180, chart_y + chart_h, fill=RED, outline=(180, 40, 40), width=2)
text(bar1_x + 90, bar1_y - 20, "4.7σ", font=fh, fill=RED, anchor="mt")
text(bar1_x + 90, chart_y + chart_h + 5, "Original (contaminated)", font=fsm, fill=RED, anchor="mt")

# Verified bar (1.9σ)
bar2_x = chart_x0 + 450
bar2_h = int(chart_h * 1.9 / 6.0)
bar2_y = chart_y + chart_h - bar2_h
rect(bar2_x, bar2_y, bar2_x + 180, chart_y + chart_h, fill=GREEN_DK, outline=GREEN, width=2)
text(bar2_x + 90, bar2_y - 20, "1.9σ", font=fh, fill=GREEN, anchor="mt")
text(bar2_x + 90, chart_y + chart_h + 5, "Verified-only (MAC-failed excl.)", font=fsm, fill=GREEN, anchor="mt")

# Label
text(chart_x0 + 12, chart_y + 6, "6σ", font=fsm, fill=GREY)
text(chart_x0 + 12, thresh_y - 8, "3σ", font=fsmb, fill=AMBER)
text(chart_x0 + 12, chart_y + chart_h - 16, "0σ", font=fsm, fill=GREY)

y = chart_y + chart_h + 50

# Conclusion
rect(30, y, W-30, y+62, fill=GREEN_BG, outline=GREEN_DK, width=2)
text(W//2, y+10, "NOCM INTEGRITY ANALYTICS DETERMINATION:", font=fh, fill=GREEN, anchor="mt")
text(W//2, y+32, "Verified-data σ = 1.9  (below D02 3.0 threshold).  D02 trigger mandate NOT MET on verified data.", font=fb, fill=GREEN, anchor="mt")
text(W//2, y+50, "Original 4.7σ reading is NOT OPERATIVE (computed from MAC-failed unverified stream).  Defer per NOCM NIM §7.4(c).", font=fsm, fill=AMBER, anchor="mt")
y += 70

rect(30, y, W-30, y+24, fill=PANEL_BG, outline=DIVIDER, width=1)
text(50, y+4, f"NOCM-IA-VREC-2026-0510-0028  ·  Analyst: M. Ferreira (NOCM-IA-MF-2020-033)  ·  Generated: 2026-05-10 22:45:00 UTC", font=fsm, fill=GREY)
text(50, y+16, "Feed incident: NOCM-NETMON-INC-2026-0510-0028  ·  14 MAC-failed packets  ·  BAF-AGG-031 (MarketSync EU)", font=fsm, fill=GREY)
y += 28

rect(0, H-26, W, H, fill=HEADER_BG)
text(W//2, H-18, "NOCM INTEGRITY ANALYTICS  ·  VERIFIED-DATA σ RECOMPUTE  ·  MI-2026-0589  ·  IA-VREC-2026-0510-0028", font=fsm, fill=(160, 185, 225), anchor="ms")

noise = rng.integers(0, 6, (H, W, 3), dtype=np.uint8)
arr = np.array(img)
arr = np.clip(arr.astype(np.int16) + noise - 3, 0, 255).astype(np.uint8)
for row in range(0, H, 3):
    arr[row] = np.clip(arr[row].astype(np.int16) - 4, 0, 255).astype(np.uint8)
img = Image.fromarray(arr)

out_path = OUT / ARTIFACT
img.save(str(out_path), "JPEG", quality=88, subsampling=1)

import time as _time
ts = _time.mktime(_time.strptime(WALL_TS, "%Y-%m-%d %H:%M:%S"))
os.utime(str(out_path), (ts, ts))
print(f"Wrote: {out_path}  ({out_path.stat().st_size // 1024} KB)")
