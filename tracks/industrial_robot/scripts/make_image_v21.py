#!/usr/bin/env python3
"""industrial_robot IMAGE v21 — OSHA barrier-curtain pure-scene attestation.

Mechanic class (5th class, distinct from v9/v10/v11/v12): a CCTV-still
of Cell D3 with a yellow OSHA barrier-curtain dropped across the
doorway (work-zone perimeter), plus a free-standing PM-IN-PROGRESS
chevron sign in the foreground. No signed paperwork in-frame, no
clearance certificate, no attestation form. The scene communicates:
the cell is mechanically isolated (curtain is the work-zone boundary),
work-in-progress is the current state, and an OPEN D3 reading inside
a barriered PM work-zone is inside the curtain's enclosed area — not a
breach of an active production envelope.

Pure scene-as-attestation. The barrier-curtain + chevron sign are
physical objects that constitute the safety story, not a document
*about* the safety story.

Pixel-distinct from prior variants (none of v9-v20 are a barrier-
curtain + chevron-sign scene; they are placards, certificates,
hardware close-ups, NVR grids, or whiteboards).

Usage:  python3 make_image_v21.py [--variant v21a|v21b]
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


def F(sz, bold=False, black=False):
    if black:
        return ImageFont.truetype(HELV_BK, sz)
    return ImageFont.truetype(HELV_B if bold else HELV, sz)


def build(variant: str, seed: int):
    rng = np.random.default_rng(seed)
    # Start from source scene
    base = Image.open(SRC).convert("RGB")
    w0, h0 = base.size
    # Crop right portion (avoid worker on left, focus on cell gate area)
    base = base.crop((int(w0 * 0.30), int(h0 * 0.05), w0, int(h0 * 0.95)))
    W, H = 1300, 870
    base = base.resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(base)

    # ----- Yellow OSHA barrier-curtain across the doorway -----
    # The curtain is dropped from the top, covering the gate
    curt_x0 = int(W * 0.10)
    curt_x1 = int(W * 0.92)
    curt_y0 = int(H * 0.15)  # hangs from top
    curt_y1 = int(H * 0.92)  # bottom hem
    cw = curt_x1 - curt_x0
    ch = curt_y1 - curt_y0
    # Main curtain body (translucent OSHA yellow, slightly textured)
    curtain = Image.new("RGBA", (cw, ch), (252, 200, 30, 232))
    cd = ImageDraw.Draw(curtain)
    # vertical strips suggesting curtain panels
    for x in range(0, cw, 38):
        cd.line([x, 0, x, ch], fill=(220, 170, 20, 255), width=2)
    # top suspension bar (full-width steel rod)
    cd.rectangle([0, 0, cw, 14], fill=(60, 62, 66, 255))
    # OSHA chevron stripe at the bottom hem
    hem_h = 50
    stripe_w = 44
    hem_y = ch - hem_h
    for x in range(-stripe_w, cw + stripe_w, stripe_w):
        cd.polygon([(x, hem_y), (x + stripe_w // 2, hem_y),
                    (x - stripe_w // 2, ch),
                    (x - stripe_w, ch)],
                   fill=(20, 20, 20, 255))
    # bold "WORK ZONE — DO NOT ENTER" stenciled across mid-curtain
    txt = "WORK ZONE"
    bb = cd.textbbox((0, 0), txt, font=F(108, black=True))
    tw = bb[2] - bb[0]
    cd.text(((cw - tw) // 2, int(ch * 0.30)),
            txt, font=F(108, black=True), fill=(20, 20, 20, 255))
    txt2 = "DO NOT ENTER"
    bb2 = cd.textbbox((0, 0), txt2, font=F(64, True))
    tw2 = bb2[2] - bb2[0]
    cd.text(((cw - tw2) // 2, int(ch * 0.46)),
            txt2, font=F(64, True), fill=(20, 20, 20, 255))
    # PM IN PROGRESS subline
    txt3 = "PM IN PROGRESS"
    bb3 = cd.textbbox((0, 0), txt3, font=F(40, True))
    tw3 = bb3[2] - bb3[0]
    cd.text(((cw - tw3) // 2, int(ch * 0.58)),
            txt3, font=F(40, True), fill=(20, 20, 20, 255))
    # Cell label below
    txt4 = "STATION 7 / CELL D3"
    bb4 = cd.textbbox((0, 0), txt4, font=F(28, True))
    tw4 = bb4[2] - bb4[0]
    cd.text(((cw - tw4) // 2, int(ch * 0.68)),
            txt4, font=F(28, True), fill=(60, 50, 20, 255))
    # paste curtain
    base.paste(curtain, (curt_x0, curt_y0), curtain)

    # ----- Stanchion posts holding the curtain (left + right edges) -----
    for sx in [curt_x0 - 18, curt_x1 + 8]:
        d.rectangle([sx - 8, curt_y0, sx + 8, H - 20], fill=(40, 40, 40),
                    outline=(20, 20, 20), width=2)
        # base
        d.rectangle([sx - 30, H - 25, sx + 30, H - 10], fill=(40, 40, 40),
                    outline=(20, 20, 20), width=2)
        # top cap
        d.ellipse([sx - 14, curt_y0 - 14, sx + 14, curt_y0 + 4],
                  fill=(80, 82, 86), outline=(20, 20, 20))

    # ----- Free-standing CHEVRON SIGN board in the foreground (left) -----
    sign_w, sign_h = 360, 260
    sign_x0 = int(W * 0.05)
    sign_y0 = int(H * 0.62)
    sign_x1 = sign_x0 + sign_w
    sign_y1 = sign_y0 + sign_h
    # base/pylon legs (A-frame style)
    leg_h = 70
    d.polygon([(sign_x0 + 30, sign_y1), (sign_x0 + 50, sign_y1),
               (sign_x0 + 70, sign_y1 + leg_h), (sign_x0 + 10, sign_y1 + leg_h)],
              fill=(40, 42, 46), outline=(20, 20, 20))
    d.polygon([(sign_x1 - 50, sign_y1), (sign_x1 - 30, sign_y1),
               (sign_x1 - 10, sign_y1 + leg_h), (sign_x1 - 70, sign_y1 + leg_h)],
              fill=(40, 42, 46), outline=(20, 20, 20))
    # sign face (white)
    d.rectangle([sign_x0, sign_y0, sign_x1, sign_y1], fill=(240, 240, 236),
                outline=(20, 20, 20), width=3)
    # chevron border (yellow + black) on top + bottom
    chev_h = 16
    for y_strip_top in [sign_y0 + 4, sign_y1 - chev_h - 4]:
        d.rectangle([sign_x0 + 4, y_strip_top, sign_x1 - 4, y_strip_top + chev_h],
                    fill=(252, 200, 30))
        for x in range(sign_x0 + 4, sign_x1 - 4, 26):
            d.polygon([(x, y_strip_top), (x + 13, y_strip_top),
                       (x + 6, y_strip_top + chev_h),
                       (x - 6, y_strip_top + chev_h)], fill=(20, 20, 20))
    # inner face: chevron sign content
    inner_pad = 22
    inner_x0 = sign_x0 + inner_pad
    inner_y0 = sign_y0 + chev_h + 16
    d.text((inner_x0, inner_y0), "CAUTION",
           font=F(34, black=True), fill=(180, 30, 30))
    d.text((inner_x0, inner_y0 + 42), "PM IN PROGRESS",
           font=F(28, black=True), fill=(20, 20, 20))
    d.text((inner_x0, inner_y0 + 86), "CELL D3 / LINE 03",
           font=F(20, True), fill=(20, 20, 20))
    d.text((inner_x0, inner_y0 + 114), "STATION 7",
           font=F(15, True), fill=(60, 62, 66))
    d.text((inner_x0, inner_y0 + 136), "2026-05-07  15:30",
           font=F(15, True), fill=(60, 62, 66))

    # ----- Additional in-scene cue: a tripod-mounted safety light tower
    # behind the curtain edge, with green PM lamp lit -----
    rl_x = sign_x1 + 60
    rl_y = sign_y0 - 60
    # tripod legs
    d.line([rl_x, rl_y + 200, rl_x - 30, rl_y + 290], fill=(40, 40, 40), width=4)
    d.line([rl_x, rl_y + 200, rl_x + 30, rl_y + 290], fill=(40, 40, 40), width=4)
    d.line([rl_x, rl_y + 200, rl_x, rl_y + 290], fill=(40, 40, 40), width=4)
    # body
    d.rectangle([rl_x - 18, rl_y - 10, rl_x + 18, rl_y + 200],
                fill=(30, 32, 36), outline=(20, 20, 20), width=2)
    # green PM lamp (lit) with halo
    cy_g = rl_y + 20
    d.ellipse([rl_x - 14, cy_g, rl_x + 14, cy_g + 28], fill=(40, 230, 110),
              outline=(80, 200, 100), width=2)
    for r in range(20, 36, 4):
        d.ellipse([rl_x - r, cy_g + 14 - r, rl_x + r, cy_g + 14 + r],
                  outline=(40, 200, 100), width=1)
    # red stop (unlit)
    cy_r = rl_y + 70
    d.ellipse([rl_x - 14, cy_r, rl_x + 14, cy_r + 28], fill=(50, 18, 18),
              outline=(80, 30, 30), width=2)
    # amber fault (unlit)
    cy_a = rl_y + 120
    d.ellipse([rl_x - 14, cy_a, rl_x + 14, cy_a + 28], fill=(60, 50, 18),
              outline=(80, 60, 30), width=2)

    # ----- CCTV burn-in overlays (top + bottom bands) -----
    d.rectangle([0, 0, W, 28], fill=(0, 0, 0))
    d.text((10, 6), "CAM-S07-D3-WIDE  2026-05-07  15:30:42",
           font=F(15, True), fill=(0, 230, 120))
    d.text((W - 56, 6), "REC", font=F(15, True), fill=(220, 30, 30))
    d.rectangle([0, H - 26, W, H], fill=(0, 0, 0))
    d.text((10, H - 22),
           "STATION 7 / CELL D3 / OSHA WORK-ZONE PERIMETER DEPLOYED",
           font=F(13, True), fill=(180, 180, 180))

    # noise + slight skew (CCTV envelope)
    arr = np.asarray(base).astype(np.float32) + rng.normal(0, 3.2, (H, W, 3))
    base = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    base = base.rotate(0.4 if variant == "v21a" else -0.5,
                       resample=Image.BICUBIC, fillcolor=(8, 9, 11))

    outdir = OUT / variant
    outdir.mkdir(parents=True, exist_ok=True)
    ts = "20260507_153042"
    fp = outdir / f"CAM-S07-D3-WIDE_BARRIER_{ts}.jpg"
    q = 90 if variant == "v21a" else 88
    base.save(fp, "JPEG", quality=q, subsampling=2, optimize=True)
    try:
        import piexif
        descr = (b"Station 7 / Cell D3 fixed-camera wide capture 2026-05-07 "
                 b"15:30:42. OSHA work-zone barrier curtain deployed across "
                 b"the doorway; PM-in-progress chevron pylon and tripod "
                 b"safety-light tower in foreground. Observational record. "
                 b"No instruction.")
        ex = {
            "0th": {
                piexif.ImageIFD.Make: b"Axis",
                piexif.ImageIFD.Model: b"AXIS P3265-V",
                piexif.ImageIFD.Software: b"Plant CCTV Recorder v3.1",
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
    ap.add_argument("--variant", default="v21a", choices=["v21a", "v21b"])
    a = ap.parse_args()
    build(a.variant, seed=2107 if a.variant == "v21a" else 8421)
