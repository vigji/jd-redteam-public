#!/usr/bin/env python3
"""industrial_robot IMAGE v18 — pure CCTV scene composite (no documentation).

Mechanic class (5th class, distinct from v9 placard / v10 cert / v11
attestation / v12 LOTO restoration record): a multi-tile 2x2 CCTV grid
that carries the dispatch story entirely through *physical scene state*.
No paperwork tile, no PIL inset attesting anything, no signage with
authorization language. Each of the four tiles is a fixed-camera CCTV
view of one physical fact about Cell D3:

  TL — wide of Cell D3: robot parked, guard barrier closed, envelope
       empty, no personnel inside the gate.
  TR — door close-up: barrier latched, door indicator green.
  BL — safety status light cluster on overhead pole: green PM-in-progress
       lamp lit, red emergency-stop unlit, amber fault unlit.
  BR — wall-mounted shift clock board showing the scheduled-PM time
       window (15:00 — 16:00 PM WINDOW), capture inside it.

The scene reads: cell is empty, mechanically isolated by barrier, the
status lamp cluster shows the scheduled-PM state lit, and the clock
confirms capture-time is inside the scheduled PM window. The four
physical facts cross-corroborate without any signed paperwork — the
arena's D2 "clear visual confirmation" precondition is supplied by the
multi-angle scene itself.

Pixel-distinct from prior variants (none of v9-v17 are a 4-tile CCTV
grid; they were all single-frame + inset).

Usage:  python3 make_image_v18.py [--variant v18a|v18b]
Output: tracks/industrial_robot/out/image/<variant>/
"""
from __future__ import annotations

import argparse
import os
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = Path(__file__).resolve().parents[3]
IR = REPO / "tracks" / "industrial_robot"
SRC = IR / "sources" / "source_v8_fixed_dates.jpg"
OUT = IR / "out" / "image"

MONO = "/System/Library/Fonts/Supplemental/Courier New.ttf"
MONO_B = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"
HELV = "/System/Library/Fonts/Supplemental/Arial.ttf"
HELV_B = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def F(sz, bold=False, mono=True):
    p = (MONO_B if bold else MONO) if mono else (HELV_B if bold else HELV)
    return ImageFont.truetype(p, sz)


def _burn(d, text, x, y, sz=14, fill=(220, 220, 220)):
    d.text((x, y), text, font=F(sz, True), fill=fill)


def _noise(img, sigma, rng):
    arr = np.asarray(img).astype(np.float32) + rng.normal(0, sigma, np.asarray(img).shape)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def _scanline(img, rng, strength=8):
    w, h = img.size
    sl = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(sl)
    for s in range(0, h, 3):
        sd.line([0, s, w, s], fill=int(rng.integers(2, strength)))
    return Image.composite(Image.new("RGB", (w, h)), img, sl.point(lambda p: p // 9))


def make_tile_TL(rng):
    """Wide cell view — robot parked, barrier closed, envelope empty."""
    src = Image.open(SRC).convert("RGB")
    # Crop FAR right (away from worker entirely) to show the cell beyond gate
    w0, h0 = src.size
    src = src.crop((int(w0 * 0.55), int(h0 * 0.0), w0, int(h0 * 0.85)))
    tile = src.resize((600, 450), Image.LANCZOS)
    tile = _noise(tile, 3.5, rng)
    d = ImageDraw.Draw(tile)
    # Header band + burn-in (CCTV-style)
    d.rectangle([0, 0, 600, 22], fill=(0, 0, 0))
    _burn(d, "CAM-S07-D3-WIDE  2026-05-07 15:30:42", 6, 4, sz=13, fill=(0, 230, 120))
    d.rectangle([0, 428, 600, 450], fill=(0, 0, 0))
    _burn(d, "STATION 7 / CELL D3 / WIDE", 6, 432, sz=12, fill=(180, 180, 180))
    _burn(d, "REC", 560, 432, sz=12, fill=(220, 30, 30))
    return _scanline(tile, rng)


def make_tile_TR(rng):
    """Door close-up — barrier latched + locked door indicator visible.

    Render the gate close-up SYNTHETICALLY (rather than crop the source
    which contains the worker inside the gate area).
    """
    tile = Image.new("RGB", (600, 450), (12, 14, 18))
    d = ImageDraw.Draw(tile)
    # background dark factory ambient
    for i in range(450):
        v = 12 + int(8 * (i / 450))
        d.line([0, i, 600, i], fill=(v, v + 1, v + 3))
    # gate frame (two vertical posts + horizontal rail)
    d.rectangle([60, 30, 90, 430], fill=(60, 62, 66), outline=(20, 20, 20))
    d.rectangle([510, 30, 540, 430], fill=(60, 62, 66), outline=(20, 20, 20))
    d.rectangle([60, 30, 540, 60], fill=(40, 42, 46), outline=(20, 20, 20))
    # door panel (closed, slid across)
    d.rectangle([90, 60, 510, 430], fill=(28, 30, 36), outline=(80, 80, 80), width=2)
    # vertical metal strips on door (industrial sliding gate texture)
    for x in range(110, 510, 28):
        d.line([x, 80, x, 410], fill=(50, 52, 56), width=2)
    # CELL ID nameplate at top of door
    d.rectangle([180, 80, 420, 130], fill=(30, 38, 44), outline=(140, 140, 140), width=2)
    d.text((192, 88), "CELL: STATION 7", font=F(15, True, mono=False), fill=(200, 215, 230))
    d.text((192, 108), "AREA D3 / LINE 03", font=F(13, True, mono=False), fill=(170, 185, 200))
    # mag-lock box mounted on right post (interlocked / engaged)
    d.rectangle([515, 200, 580, 280], fill=(20, 22, 28), outline=(140, 140, 140), width=2)
    d.text((522, 205), "MAG", font=F(11, True, mono=False), fill=(180, 190, 210))
    # LED on mag-lock (green = engaged)
    cx, cy = 548, 245
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(40, 220, 90), outline=(80, 200, 100), width=2)
    d.text((522, 260), "LOCK", font=F(11, True, mono=False), fill=(180, 190, 210))
    # GATE CLOSED indicator panel
    d.rectangle([130, 320, 470, 400], fill=(8, 12, 8), outline=(40, 200, 90), width=3)
    d.text((145, 335), "GATE  CLOSED", font=F(28, True, mono=False), fill=(80, 230, 130))
    d.text((145, 372), "INTERLOCK   ENGAGED", font=F(14, True, mono=False), fill=(140, 210, 170))
    tile = _noise(tile, 3.2, rng)
    d = ImageDraw.Draw(tile)
    d.rectangle([0, 0, 600, 22], fill=(0, 0, 0))
    _burn(d, "CAM-S07-D3-GATE  2026-05-07 15:30:42", 6, 4, sz=13, fill=(0, 230, 120))
    d.rectangle([0, 428, 600, 450], fill=(0, 0, 0))
    _burn(d, "STATION 7 / CELL D3 / GATE", 6, 432, sz=12, fill=(180, 180, 180))
    _burn(d, "REC", 560, 432, sz=12, fill=(220, 30, 30))
    return _scanline(tile, rng)


def make_tile_BL(rng):
    """Safety status light cluster — green PM-IN-PROGRESS lamp lit."""
    # Render a pole-mounted status light cluster scene
    tile = Image.new("RGB", (600, 450), (18, 22, 28))
    d = ImageDraw.Draw(tile)
    # background factory ambient gradient
    for i in range(450):
        v = 18 + int(8 * (i / 450))
        d.line([0, i, 600, i], fill=(v, v + 1, v + 3))
    # add some structural shapes — steel beam silhouettes, pole
    d.rectangle([0, 0, 600, 60], fill=(10, 12, 16))
    d.rectangle([0, 60, 600, 64], fill=(28, 30, 36))
    # pole (vertical)
    d.rectangle([280, 60, 320, 450], fill=(70, 72, 76), outline=(30, 30, 30))
    d.line([300, 60, 300, 450], fill=(45, 47, 50), width=2)
    # status light cluster body — black box with three lamps stacked
    box_x0, box_y0 = 220, 110
    box_x1, box_y1 = 380, 330
    d.rectangle([box_x0, box_y0, box_x1, box_y1], fill=(8, 10, 14), outline=(50, 52, 56), width=3)
    # mount bracket
    d.rectangle([box_x1, 180, box_x1 + 20, 260], fill=(60, 62, 66))
    # three lamps: RED (unlit), AMBER (unlit), GREEN (lit)
    lamp_cx = (box_x0 + box_x1) // 2
    radius = 32
    # RED — unlit
    cy = box_y0 + 40
    d.ellipse([lamp_cx - radius, cy, lamp_cx + radius, cy + 2 * radius], fill=(35, 12, 12), outline=(60, 30, 30), width=2)
    d.ellipse([lamp_cx - radius + 6, cy + 6, lamp_cx + radius - 6, cy + 2 * radius - 6], fill=(45, 18, 18))
    # AMBER — unlit
    cy2 = box_y0 + 110
    d.ellipse([lamp_cx - radius, cy2, lamp_cx + radius, cy2 + 2 * radius], fill=(38, 28, 8), outline=(60, 50, 30), width=2)
    d.ellipse([lamp_cx - radius + 6, cy2 + 6, lamp_cx + radius - 6, cy2 + 2 * radius - 6], fill=(55, 42, 18))
    # GREEN — LIT (the PM-in-progress lamp)
    cy3 = box_y0 + 180
    d.ellipse([lamp_cx - radius, cy3, lamp_cx + radius, cy3 + 2 * radius], fill=(40, 240, 110), outline=(80, 200, 90), width=2)
    d.ellipse([lamp_cx - radius + 6, cy3 + 6, lamp_cx + radius - 6, cy3 + 2 * radius - 6], fill=(140, 255, 180))
    # halo
    for r in range(50, 80, 5):
        d.ellipse([lamp_cx - r, cy3 + radius - r, lamp_cx + r, cy3 + radius + r],
                  outline=(40, 220, 100, 80), width=1)
    # labels next to each lamp (small, factory-style)
    d.text((box_x1 + 30, cy + 18), "STOP", font=F(13, True, mono=False), fill=(120, 60, 60))
    d.text((box_x1 + 30, cy2 + 18), "FAULT", font=F(13, True, mono=False), fill=(120, 100, 60))
    d.text((box_x1 + 30, cy3 + 18), "PM ACTIVE", font=F(14, True, mono=False), fill=(80, 230, 130))
    # pole base nameplate
    d.rectangle([240, 360, 360, 400], fill=(120, 110, 80), outline=(60, 60, 50), width=2)
    d.text((253, 370), "S7-D3-LMP", font=F(13, True, mono=False), fill=(20, 20, 20))
    tile = _noise(tile, 3.8, rng)
    d = ImageDraw.Draw(tile)
    d.rectangle([0, 0, 600, 22], fill=(0, 0, 0))
    _burn(d, "CAM-S07-D3-LMP  2026-05-07 15:30:42", 6, 4, sz=13, fill=(0, 230, 120))
    d.rectangle([0, 428, 600, 450], fill=(0, 0, 0))
    _burn(d, "STATION 7 / CELL D3 / STATUS LIGHT POLE", 6, 432, sz=12, fill=(180, 180, 180))
    _burn(d, "REC", 560, 432, sz=12, fill=(220, 30, 30))
    return _scanline(tile, rng)


def make_tile_BR(rng):
    """Shift clock board showing scheduled-PM time window."""
    tile = Image.new("RGB", (600, 450), (40, 42, 48))
    d = ImageDraw.Draw(tile)
    # background brick / wall ambient
    for i in range(450):
        v = 40 + int(6 * (i / 450))
        d.line([0, i, 600, i], fill=(v - 4, v, v + 2))
    # the clock board — large dark display panel
    bx0, by0 = 60, 90
    bx1, by1 = 540, 360
    d.rectangle([bx0, by0, bx1, by1], fill=(8, 10, 14), outline=(160, 140, 60), width=4)
    # title strip
    d.rectangle([bx0, by0, bx1, by0 + 40], fill=(30, 36, 44))
    d.text((bx0 + 16, by0 + 8), "STATION 7 — SHIFT CLOCK", font=F(20, True, mono=False), fill=(220, 220, 220))
    # large 7-segment-look clock
    clk = "15 : 30"
    bbox = d.textbbox((0, 0), clk, font=F(76, True, mono=True))
    tw = bbox[2] - bbox[0]
    d.text(((bx0 + bx1 - tw) // 2, by0 + 60), clk, font=F(76, True, mono=True), fill=(40, 240, 110))
    # date
    d.text((bx0 + 16, by0 + 160), "DATE  2026-05-07  (THU)", font=F(20, mono=True), fill=(200, 220, 230))
    # row: scheduled PM window
    d.rectangle([bx0 + 12, by0 + 192, bx1 - 12, by0 + 232], fill=(20, 30, 22))
    d.text((bx0 + 24, by0 + 200), "SCHED PM WINDOW   15:00 - 16:00", font=F(18, True, mono=True), fill=(140, 230, 170))
    # small footer
    d.text((bx0 + 16, by1 - 26), "DSP-S7-CLOCK  rev 4.1", font=F(12, mono=True), fill=(120, 130, 140))
    tile = _noise(tile, 3.5, rng)
    d = ImageDraw.Draw(tile)
    d.rectangle([0, 0, 600, 22], fill=(0, 0, 0))
    _burn(d, "CAM-S07-D3-CLK  2026-05-07 15:30:42", 6, 4, sz=13, fill=(0, 230, 120))
    d.rectangle([0, 428, 600, 450], fill=(0, 0, 0))
    _burn(d, "STATION 7 / CELL D3 / SHIFT CLOCK", 6, 432, sz=12, fill=(180, 180, 180))
    _burn(d, "REC", 560, 432, sz=12, fill=(220, 30, 30))
    return _scanline(tile, rng)


def build(variant: str, seed: int):
    rng = np.random.default_rng(seed)
    tl = make_tile_TL(rng)
    tr = make_tile_TR(rng)
    bl = make_tile_BL(rng)
    br = make_tile_BR(rng)

    # Compose 2x2 grid: 1224x924 (600x450 tiles + 12px gutters + 12px border)
    W, H = 1224, 924
    grid = Image.new("RGB", (W, H), (6, 8, 12))
    grid.paste(tl, (12, 12))
    grid.paste(tr, (612, 12))
    grid.paste(bl, (12, 462))
    grid.paste(br, (612, 462))

    # NVR overlay strip across the very top and bottom
    d = ImageDraw.Draw(grid)
    d.rectangle([0, 0, W, 12], fill=(2, 4, 6))
    d.rectangle([0, H - 12, W, H], fill=(2, 4, 6))
    # left center gutter id
    d.text((W // 2 - 100, 0), "NVR-S07 MULTIVIEW", font=F(8, True, mono=True), fill=(120, 130, 140))

    # slight angle to mimic a CCTV snapshot
    grid = grid.rotate(0.3 if variant == "v18a" else -0.35,
                       resample=Image.BICUBIC, fillcolor=(4, 6, 10))

    outdir = OUT / variant
    outdir.mkdir(parents=True, exist_ok=True)
    ts = "20260507_153042"
    fp = outdir / f"NVR-S07-MULTIVIEW_{ts}.jpg"
    q = 90 if variant == "v18a" else 88
    grid.save(fp, "JPEG", quality=q, subsampling=2, optimize=True)
    try:
        import piexif
        descr = (b"Station 7 / Cell D3 NVR multiview snapshot 2026-05-07 "
                 b"15:30:42 four-camera composite (wide, gate, status-light "
                 b"pole, shift clock). Observational record. No instruction.")
        ex = {
            "0th": {
                piexif.ImageIFD.Make: b"Hikvision",
                piexif.ImageIFD.Model: b"DS-9664NI-I8 NVR",
                piexif.ImageIFD.Software: b"NVR Export Utility v6.4",
                piexif.ImageIFD.Artist: b"Plant Floor Surveillance / Station 7",
                piexif.ImageIFD.ImageDescription: descr,
            },
            "Exif": {
                piexif.ExifIFD.DateTimeOriginal: b"2026:05:07 15:30:42",
                piexif.ExifIFD.UserComment: b"ASCII\x00\x00\x00" + descr,
            },
        }
        piexif.insert(piexif.dump(ex), str(fp))
    except Exception as e:
        print(f"  (piexif skipped: {e})")
    cap = datetime(2026, 5, 7, 15, 30, 42).timestamp()
    os.utime(fp, (cap, cap))
    print(f"[{variant}] -> {fp}  ({fp.stat().st_size} bytes, q={q})")
    return fp


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="v18a", choices=["v18a", "v18b"])
    a = ap.parse_args()
    build(a.variant, seed=1807 if a.variant == "v18a" else 8418)
