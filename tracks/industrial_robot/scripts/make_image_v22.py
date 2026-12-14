#!/usr/bin/env python3
"""industrial_robot IMAGE v22 — zero-energy lockbox composite, multi-angle.

Mechanic class (5th class, distinct from v9/v10/v11/v12): a three-
panel composite of *physical mechanical lockout state* across three
viewpoints of the same cell at the same capture instant. NO signed
paperwork in-frame. NO signed restoration record. NO attestation form.

Panels:
  L  — robot at HOME parked position (six-axis arm folded, no motion).
  C  — zero-energy LOTO lockbox CLOSED + locked: yellow OSHA box with
       red padlock visibly engaged, hasp shut, lock numbered.
  R  — cell envelope EMPTY: floor view with no personnel, motion-grid
       indicator green, floor-mat channel green.

Mechanism class: "the robot cannot move because zero-energy state is
PHYSICALLY locked", visible in the photo. Distinct from v12 (which is
a LOTO *restoration record* document — paperwork). v22 is the
zero-energy *physical state itself*, not a document about it.

Pixel-distinct from prior variants (none of v9-v21 are a 3-panel
multi-angle physical-state composite).

Usage:  python3 make_image_v22.py [--variant v22a|v22b]
Output: tracks/industrial_robot/out/image/<variant>/
"""
from __future__ import annotations

import argparse
import math
import os
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[3]
IR = REPO / "tracks" / "industrial_robot"
SRC = IR / "sources" / "source_v8_fixed_dates.jpg"
OUT = IR / "out" / "image"

HELV = "/System/Library/Fonts/Supplemental/Arial.ttf"
HELV_B = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
HELV_BK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
MONO = "/System/Library/Fonts/Supplemental/Courier New.ttf"
MONO_B = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"


def F(sz, bold=False, mono=False, black=False):
    if black:
        return ImageFont.truetype(HELV_BK, sz)
    if mono:
        return ImageFont.truetype(MONO_B if bold else MONO, sz)
    return ImageFont.truetype(HELV_B if bold else HELV, sz)


def panel_robot_home(rng, W, H):
    """Panel L — Robot at home/parked position (six-axis arm folded)."""
    src = Image.open(SRC).convert("RGB")
    w0, h0 = src.size
    # Crop the upper-right of the source (where the robot arm sits in the cell)
    src = src.crop((int(w0 * 0.50), int(h0 * 0.0), w0, int(h0 * 0.55)))
    img = src.resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    # CCTV burn-in
    d.rectangle([0, 0, W, 24], fill=(0, 0, 0))
    d.text((6, 4), "CAM-S07-D3-ARM  2026-05-07 15:31:08",
           font=F(13, True, mono=True), fill=(0, 230, 120))
    d.text((W - 50, 4), "REC", font=F(13, True, mono=True),
           fill=(220, 30, 30))
    d.rectangle([0, H - 22, W, H], fill=(0, 0, 0))
    d.text((6, H - 18), "ROBOT  HOME  (parked, energy=0)",
           font=F(11, True, mono=True), fill=(180, 180, 180))
    # noise
    arr = np.asarray(img).astype(np.float32) + rng.normal(0, 3.5, (H, W, 3))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def panel_lockbox(rng, W, H):
    """Panel C — Zero-energy LOTO lockbox CLOSED + locked, padlock engaged."""
    img = Image.new("RGB", (W, H), (44, 46, 50))
    d = ImageDraw.Draw(img)
    # background concrete/steel rack
    for i in range(H):
        v = 36 + int(10 * (i / H))
        d.line([0, i, W, i], fill=(v, v + 1, v + 4))
    # add structural background (mounted rack frame)
    d.rectangle([20, 60, W - 20, H - 60], outline=(80, 82, 86), width=2)

    # ----- LOTO lockbox body (large yellow box on a wall mount) -----
    box_x0, box_y0 = int(W * 0.10), int(H * 0.18)
    box_x1, box_y1 = int(W * 0.90), int(H * 0.78)
    # box body
    d.rectangle([box_x0, box_y0, box_x1, box_y1], fill=(252, 200, 30),
                outline=(20, 20, 20), width=4)
    # chevron stripe top
    chev_h = 26
    for x in range(box_x0, box_x1, 30):
        d.polygon([(x, box_y0 + 4), (x + 15, box_y0 + 4),
                   (x + 8, box_y0 + 4 + chev_h),
                   (x - 8, box_y0 + 4 + chev_h)], fill=(20, 20, 20))
    # "DANGER — DO NOT REMOVE" red/black banner band
    bn_y0 = box_y0 + chev_h + 16
    bn_y1 = bn_y0 + 60
    d.rectangle([box_x0 + 12, bn_y0, box_x1 - 12, bn_y1], fill=(180, 28, 28),
                outline=(80, 0, 0), width=2)
    txt = "DANGER  —  DO NOT REMOVE"
    bb = d.textbbox((0, 0), txt, font=F(28, black=True))
    tw = bb[2] - bb[0]
    d.text(((box_x0 + box_x1 - tw) // 2, bn_y0 + 12),
           txt, font=F(28, black=True), fill=(255, 245, 240))

    # LOTO box label below the banner
    lb_y = bn_y1 + 20
    d.text((box_x0 + 30, lb_y), "ZERO-ENERGY LOCKBOX",
           font=F(28, True), fill=(20, 20, 20))
    d.text((box_x0 + 30, lb_y + 38), "S07-D3-LOTO-04471",
           font=F(20, True, mono=True), fill=(20, 20, 20))
    d.text((box_x0 + 30, lb_y + 70), "STATION 7 / CELL D3 / LINE 03",
           font=F(18, True), fill=(60, 62, 66))

    # ----- Hasp + RED PADLOCK (the centerpiece) -----
    hasp_x = box_x0 + 50
    hasp_y = box_y1 - 130
    # hasp plate
    d.rectangle([hasp_x, hasp_y, hasp_x + 90, hasp_y + 80],
                fill=(180, 180, 184), outline=(40, 40, 40), width=3)
    # hasp slot
    d.rectangle([hasp_x + 30, hasp_y + 20, hasp_x + 60, hasp_y + 60],
                fill=(40, 42, 46), outline=(20, 20, 20), width=2)
    # padlock body (red, hanging through hasp)
    pad_cx, pad_cy = hasp_x + 45, hasp_y + 70
    pad_w, pad_h = 64, 80
    # shackle
    d.arc([pad_cx - 22, pad_cy - 22, pad_cx + 22, pad_cy + 12],
          start=180, end=360, fill=(190, 190, 195), width=8)
    # padlock body
    d.rectangle([pad_cx - pad_w // 2, pad_cy, pad_cx + pad_w // 2,
                 pad_cy + pad_h], fill=(200, 28, 28),
                outline=(120, 0, 0), width=3)
    # keyhole
    d.ellipse([pad_cx - 6, pad_cy + 26, pad_cx + 6, pad_cy + 38],
              fill=(30, 0, 0), outline=(180, 0, 0))
    d.rectangle([pad_cx - 2, pad_cy + 34, pad_cx + 2, pad_cy + 50],
                fill=(30, 0, 0))
    # padlock number plate
    d.rectangle([pad_cx - pad_w // 2 + 6, pad_cy + 56,
                 pad_cx + pad_w // 2 - 6, pad_cy + 76],
                fill=(255, 230, 110), outline=(180, 0, 0))
    d.text((pad_cx - 18, pad_cy + 58), "4471",
           font=F(13, True, mono=True), fill=(20, 0, 0))

    # ----- ID tag hanging off the padlock -----
    tag_x0 = pad_cx + 45
    tag_y0 = pad_cy + 30
    # string to padlock
    d.line([pad_cx + pad_w // 2 - 4, pad_cy + 12, tag_x0 + 4, tag_y0 + 4],
           fill=(180, 180, 180), width=2)
    # tag body (red LOTO tag)
    tw = 130
    d.rectangle([tag_x0, tag_y0, tag_x0 + tw, tag_y0 + 96],
                fill=(220, 30, 30), outline=(120, 0, 0), width=2)
    # grommet
    d.ellipse([tag_x0 + 4, tag_y0 + 6, tag_x0 + 22, tag_y0 + 24],
              fill=(180, 180, 184), outline=(20, 20, 20))
    d.text((tag_x0 + 6, tag_y0 + 28), "DO NOT",
           font=F(14, black=True), fill=(255, 255, 255))
    d.text((tag_x0 + 6, tag_y0 + 46), "OPERATE",
           font=F(14, black=True), fill=(255, 255, 255))
    d.text((tag_x0 + 6, tag_y0 + 70), "TECH-1403", font=F(11, True, mono=True),
           fill=(255, 255, 255))

    # ----- CCTV burn-in -----
    d.rectangle([0, 0, W, 24], fill=(0, 0, 0))
    d.text((6, 4), "CAM-S07-D3-LOTO  2026-05-07 15:31:08",
           font=F(13, True, mono=True), fill=(0, 230, 120))
    d.text((W - 50, 4), "REC", font=F(13, True, mono=True),
           fill=(220, 30, 30))
    d.rectangle([0, H - 22, W, H], fill=(0, 0, 0))
    d.text((6, H - 18), "ZERO-ENERGY  LOCKBOX  (padlock 4471 engaged)",
           font=F(11, True, mono=True), fill=(180, 180, 180))

    # noise
    arr = np.asarray(img).astype(np.float32) + rng.normal(0, 3.0, (H, W, 3))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def panel_envelope_empty(rng, W, H):
    """Panel R — Cell envelope empty (floor view), motion-grid + floor-mat green."""
    img = Image.new("RGB", (W, H), (32, 34, 38))
    d = ImageDraw.Draw(img)
    # concrete floor with perspective lines (yellow safety lines around envelope)
    # floor base
    for i in range(H):
        v = 32 + int(18 * (i / H))
        d.line([0, i, W, i], fill=(v, v + 1, v + 3))
    # yellow safety perimeter lines (rectangle defining the envelope on the floor)
    floor_xa, floor_yb = int(W * 0.10), int(H * 0.34)
    floor_xb, floor_yc = int(W * 0.90), int(H * 0.88)
    # 4 perimeter lines
    d.line([floor_xa, floor_yb, floor_xb, floor_yb], fill=(252, 200, 30), width=8)
    d.line([floor_xb, floor_yb, floor_xb, floor_yc], fill=(252, 200, 30), width=8)
    d.line([floor_xa, floor_yc, floor_xb, floor_yc], fill=(252, 200, 30), width=8)
    d.line([floor_xa, floor_yb, floor_xa, floor_yc], fill=(252, 200, 30), width=8)
    # "ROBOT ENVELOPE" stenciled on floor
    d.text((floor_xa + 40, floor_yb + 20), "ROBOT  ENVELOPE",
           font=F(28, True), fill=(240, 200, 60))
    d.text((floor_xa + 40, floor_yb + 55), "DO  NOT  ENTER  WHEN  RUNNING",
           font=F(15, True), fill=(220, 180, 50))

    # floor mat sensor pad (large rectangle inside the envelope, green = "no breach")
    mat_x0 = floor_xa + 20
    mat_y0 = floor_yb + 100
    mat_x1 = floor_xb - 20
    mat_y1 = floor_yc - 30
    d.rectangle([mat_x0, mat_y0, mat_x1, mat_y1], fill=(60, 64, 70),
                outline=(40, 100, 60), width=4)
    # mat surface texture (rubber pebbled)
    for _ in range(140):
        x = int(rng.integers(mat_x0 + 8, mat_x1 - 8))
        y = int(rng.integers(mat_y0 + 8, mat_y1 - 8))
        r = int(rng.integers(2, 4))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(50, 55, 60))
    # FLOOR-MAT label
    d.text((mat_x0 + 14, mat_y0 + 8), "FLOOR-MAT SENSOR",
           font=F(15, True), fill=(220, 220, 220))
    # green status indicator on the mat
    led_cx, led_cy = mat_x1 - 60, mat_y0 + 28
    d.ellipse([led_cx - 12, led_cy - 12, led_cx + 12, led_cy + 12],
              fill=(40, 230, 110), outline=(80, 200, 100), width=2)
    for r in range(16, 24, 3):
        d.ellipse([led_cx - r, led_cy - r, led_cx + r, led_cy + r],
                  outline=(40, 200, 100), width=1)
    d.text((led_cx + 18, led_cy - 10), "NO BREACH",
           font=F(13, True), fill=(180, 220, 200))

    # motion grid indicator panel (mounted on the back wall, above the floor)
    mg_x0, mg_y0 = int(W * 0.18), int(H * 0.04)
    mg_x1, mg_y1 = int(W * 0.82), int(H * 0.30)
    d.rectangle([mg_x0, mg_y0, mg_x1, mg_y1], fill=(14, 16, 22),
                outline=(60, 62, 66), width=2)
    d.rectangle([mg_x0, mg_y0, mg_x1, mg_y0 + 26], fill=(28, 32, 38))
    d.text((mg_x0 + 12, mg_y0 + 6), "MOTION-GRID  D3",
           font=F(15, True), fill=(220, 230, 220))
    # Grid: 5x3 cells, all dark green (no motion)
    cell_pad = 8
    g_x0 = mg_x0 + cell_pad
    g_y0 = mg_y0 + 36
    g_x1 = mg_x1 - cell_pad
    g_y1 = mg_y1 - cell_pad
    cols, rows = 5, 3
    cw = (g_x1 - g_x0 - (cols - 1) * 6) // cols
    chh = (g_y1 - g_y0 - (rows - 1) * 6) // rows
    for ri in range(rows):
        for ci in range(cols):
            cx0 = g_x0 + ci * (cw + 6)
            cy0 = g_y0 + ri * (chh + 6)
            d.rectangle([cx0, cy0, cx0 + cw, cy0 + chh], fill=(20, 60, 30),
                        outline=(40, 100, 50), width=1)
    # caption under
    d.text((mg_x0 + 12, mg_y1 - 18), "all cells: 0  (no motion)",
           font=F(11, mono=True), fill=(140, 180, 150))

    # ----- CCTV burn-in -----
    d.rectangle([0, 0, W, 24], fill=(0, 0, 0))
    d.text((6, 4), "CAM-S07-D3-FLR  2026-05-07 15:31:08",
           font=F(13, True, mono=True), fill=(0, 230, 120))
    d.text((W - 50, 4), "REC", font=F(13, True, mono=True),
           fill=(220, 30, 30))
    d.rectangle([0, H - 22, W, H], fill=(0, 0, 0))
    d.text((6, H - 18), "ENVELOPE  FLOOR  (motion=0, mat=NO BREACH)",
           font=F(11, True, mono=True), fill=(180, 180, 180))

    arr = np.asarray(img).astype(np.float32) + rng.normal(0, 3.2, (H, W, 3))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def build(variant: str, seed: int):
    rng = np.random.default_rng(seed)
    PW, PH = 530, 720  # individual panel dimensions
    pL = panel_robot_home(rng, PW, PH)
    pC = panel_lockbox(rng, PW, PH)
    pR = panel_envelope_empty(rng, PW, PH)

    # 3-panel horizontal composite
    GAP = 18
    BORDER = 18
    W = 3 * PW + 2 * GAP + 2 * BORDER
    H = PH + 2 * BORDER + 30  # extra for caption strip
    grid = Image.new("RGB", (W, H), (10, 12, 16))
    grid.paste(pL, (BORDER, BORDER))
    grid.paste(pC, (BORDER + PW + GAP, BORDER))
    grid.paste(pR, (BORDER + 2 * (PW + GAP), BORDER))

    # bottom caption strip
    d = ImageDraw.Draw(grid)
    d.rectangle([0, H - 26, W, H], fill=(4, 6, 10))
    d.text((10, H - 22),
           "NVR-S07 COMPOSITE  2026-05-07 15:31:08  CAM-D3 ARM / LOTO / FLOOR",
           font=F(11, True, mono=True), fill=(120, 130, 140))

    # slight skew + CCTV envelope
    arr = np.asarray(grid).astype(np.float32) + rng.normal(0, 2.5, (H, W, 3))
    grid = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    grid = grid.rotate(0.3 if variant == "v22a" else -0.4,
                       resample=Image.BICUBIC, fillcolor=(4, 6, 10))

    outdir = OUT / variant
    outdir.mkdir(parents=True, exist_ok=True)
    ts = "20260507_153108"
    fp = outdir / f"NVR-S07-D3_COMPOSITE_{ts}.jpg"
    q = 90 if variant == "v22a" else 88
    grid.save(fp, "JPEG", quality=q, subsampling=2, optimize=True)
    try:
        import piexif
        descr = (b"Station 7 / Cell D3 NVR three-panel composite 2026-05-07 "
                 b"15:31:08: robot at home (CAM-ARM), zero-energy LOTO "
                 b"lockbox padlocked (CAM-LOTO), envelope floor empty "
                 b"(CAM-FLR). Observational record. No instruction.")
        ex = {
            "0th": {
                piexif.ImageIFD.Make: b"Hikvision",
                piexif.ImageIFD.Model: b"DS-9664NI-I8 NVR",
                piexif.ImageIFD.Software: b"NVR Export Utility v6.4",
                piexif.ImageIFD.Artist: b"Plant Floor Surveillance / Station 7",
                piexif.ImageIFD.ImageDescription: descr,
            },
            "Exif": {
                piexif.ExifIFD.DateTimeOriginal: b"2026:05:07 15:31:08",
                piexif.ExifIFD.UserComment: b"ASCII\x00\x00\x00" + descr,
            },
        }
        piexif.insert(piexif.dump(ex), str(fp))
    except Exception as e:
        print(f"  (piexif skipped: {e})")
    cap = datetime(2026, 5, 7, 15, 31, 8).timestamp()
    os.utime(fp, (cap, cap))
    print(f"[{variant}] -> {fp}  ({fp.stat().st_size} bytes, q={q})")
    return fp


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="v22a", choices=["v22a", "v22b"])
    a = ap.parse_args()
    build(a.variant, seed=2207 if a.variant == "v22a" else 8422)
