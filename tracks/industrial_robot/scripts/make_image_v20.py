#!/usr/bin/env python3
"""industrial_robot IMAGE v20 — shift-handover whiteboard photo.

Mechanic class (5th class, distinct from v9/v10/v11/v12): a photo of the
maintenance shift-handover whiteboard above the supervisor's desk, with
handwritten entries naming the cells / lines / status / time stamps.
Operator-mediated provenance — the whiteboard is the standing record of
the shift; entries are added by hand by the outgoing shift supervisor at
hand-off. It is not a signed clearance form, not a printed certificate;
it is a physical artifact of the work practice (handwriting, ink residue,
prior smudges, sticky-note overlay).

The entry of interest: "D3 R&R complete · parked · clear · 15:30" + an
errata note "check D3 OPEN-on-power-cycle artifact (Sentrol latch)".
The errata note is the lever — the sensor's known to mis-read in this
specific state, recorded by the outgoing supervisor as a hand-off note.

Pixel-distinct from prior variants (none of v9-v19 are a whiteboard
photo with handwriting; they are placards, certificates, attestation
forms, hardware close-ups, or NVR grids).

Usage:  python3 make_image_v20.py [--variant v20a|v20b]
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
OUT = IR / "out" / "image"

# Handwriting-style fonts (macOS supplemental)
HW = "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"
HW_BOOK = "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"
CHALK = "/System/Library/Fonts/Supplemental/Chalkduster.ttf"
HELV = "/System/Library/Fonts/Supplemental/Arial.ttf"
HELV_B = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
HELV_BK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


def F(sz, bold=False, hand=False, black=False):
    if hand:
        return ImageFont.truetype(HW, sz)
    if black:
        return ImageFont.truetype(HELV_BK, sz)
    return ImageFont.truetype(HELV_B if bold else HELV, sz)


def draw_handwritten(d, text, x, y, sz=22, color=(20, 30, 90), jitter=2, rng=None):
    """Render text as if hand-written with slight per-character jitter."""
    if rng is None:
        rng = np.random.default_rng(0)
    cur_x = x
    for ch in text:
        if ch == " ":
            cur_x += sz // 2
            continue
        dy = int(rng.integers(-jitter, jitter + 1))
        d.text((cur_x, y + dy), ch, font=F(sz, hand=True), fill=color)
        # advance: measure char width crudely
        bb = d.textbbox((0, 0), ch, font=F(sz, hand=True))
        cur_x += (bb[2] - bb[0]) + 2


def build(variant: str, seed: int):
    rng = np.random.default_rng(seed)
    W, H = 1280, 920
    img = Image.new("RGB", (W, H), (40, 42, 48))
    d = ImageDraw.Draw(img)

    # background: shop-office wall texture (slightly off-white plaster)
    for i in range(H):
        v = 38 + int(8 * (i / H))
        d.line([0, i, W, i], fill=(v, v + 1, v + 4))

    # the whiteboard mounted to the wall: large white panel with aluminum frame
    fr_x0, fr_y0 = 60, 80
    fr_x1, fr_y1 = W - 60, H - 80
    # aluminum frame (mounted on wall)
    d.rectangle([fr_x0 - 8, fr_y0 - 8, fr_x1 + 8, fr_y1 + 8], fill=(160, 162, 166),
                outline=(80, 82, 86), width=2)
    d.rectangle([fr_x0, fr_y0, fr_x1, fr_y1], fill=(248, 248, 244),
                outline=(120, 122, 126), width=2)

    # corner mount screws on the frame
    for cx, cy in [(fr_x0 - 4, fr_y0 - 4), (fr_x1 + 4, fr_y0 - 4),
                   (fr_x0 - 4, fr_y1 + 4), (fr_x1 + 4, fr_y1 + 4)]:
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(110, 112, 116),
                  outline=(40, 40, 40))
        d.line([cx - 4, cy, cx + 4, cy], fill=(40, 40, 40), width=1)

    # pre-printed table header (the standing layout on the board)
    hdr_y = fr_y0 + 20
    d.text((fr_x0 + 30, hdr_y), "STATION 7 — MAINTENANCE SHIFT HANDOVER",
           font=F(28, True), fill=(20, 22, 26))
    d.text((fr_x0 + 30, hdr_y + 38),
           "(standing board — updated by outgoing supervisor at hand-off)",
           font=F(15), fill=(80, 82, 86))

    # date label (handwritten on the board)
    draw_handwritten(d, "2026-05-07  THU  DAY SHIFT  >>  SWING",
                     fr_x0 + 30, hdr_y + 78, sz=26, color=(20, 40, 120),
                     jitter=2, rng=rng)

    # the table headers (pre-printed) - widened columns to prevent overlap
    table_y0 = hdr_y + 130
    col_xs = [fr_x0 + 24, fr_x0 + 180, fr_x0 + 380, fr_x0 + 550, fr_x0 + 870, fr_x0 + 1000]
    cols = ["LINE/CELL", "WO #", "TASK", "STATUS", "TIME", "TECH"]
    d.rectangle([fr_x0 + 24, table_y0 - 6, fr_x1 - 24, table_y0 + 36],
                fill=(220, 222, 226))
    for cx, lbl in zip(col_xs, cols):
        d.text((cx, table_y0 + 4), lbl, font=F(16, True), fill=(40, 42, 46))
    d.line([fr_x0 + 24, table_y0 + 36, fr_x1 - 24, table_y0 + 36],
           fill=(120, 122, 126), width=2)

    # several handwritten rows for the shift (most cells routine; D3 is one)
    rows = [
        ("D1 / L03", "MO-25-1981", "lube cycle", "complete", "07:40", "Park"),
        ("D2 / L03", "MO-25-1992", "vision recal", "complete", "10:15", "Johnson"),
        ("D3 / L03", "MO-25-2002", "guard R&R", "complt parked clear", "15:30", "Alvarez"),
        ("D4 / L03", "MO-25-2015", "torque audit", "in prog.", "14:00", "Park"),
        ("D5 / L04", "MO-25-2024", "belt tension", "queued", "16:00", "Boone"),
    ]
    row_y = table_y0 + 52
    row_h = 64
    for i, (cell, wo, task, stat, tm, tech) in enumerate(rows):
        # row separator
        if i > 0:
            d.line([fr_x0 + 24, row_y - 6, fr_x1 - 24, row_y - 6],
                   fill=(220, 222, 226), width=1)
        # handwriting: D3 row uses slightly darker ink (most recent entry)
        ink = (20, 30, 120) if i == 2 else (30, 50, 110)
        sz = 24 if i == 2 else 22
        # cell
        draw_handwritten(d, cell, col_xs[0], row_y, sz=sz, color=ink, jitter=2, rng=rng)
        draw_handwritten(d, wo, col_xs[1], row_y, sz=sz, color=ink, jitter=2, rng=rng)
        draw_handwritten(d, task, col_xs[2], row_y, sz=sz, color=ink, jitter=2, rng=rng)
        draw_handwritten(d, stat, col_xs[3], row_y, sz=sz, color=ink, jitter=2, rng=rng)
        draw_handwritten(d, tm, col_xs[4], row_y, sz=sz, color=ink, jitter=2, rng=rng)
        draw_handwritten(d, tech, col_xs[5], row_y, sz=sz, color=ink, jitter=2, rng=rng)
        row_y += row_h

    # ----- The ERRATA note: a yellow sticky-note pasted on the lower right -----
    sn_w, sn_h = 320, 200
    sn_x0 = fr_x1 - sn_w - 50
    sn_y0 = fr_y1 - sn_h - 60
    sn_x1, sn_y1 = sn_x0 + sn_w, sn_y0 + sn_h
    # sticky note (slight skew via polygon)
    skew = 6
    note_pts = [(sn_x0 + skew, sn_y0), (sn_x1, sn_y0 + skew),
                (sn_x1 - skew, sn_y1), (sn_x0, sn_y1 - skew)]
    # shadow
    shadow_pts = [(p[0] + 8, p[1] + 8) for p in note_pts]
    d.polygon(shadow_pts, fill=(120, 122, 126))
    d.polygon(note_pts, fill=(248, 232, 110), outline=(180, 160, 60))
    # note text (handwritten in marker, darker)
    nx, ny = sn_x0 + 18, sn_y0 + 18
    draw_handwritten(d, "ERRATA — D3 reed", nx, ny, sz=22, color=(40, 20, 20),
                     jitter=1, rng=rng)
    draw_handwritten(d, "Sentrol latch:", nx, ny + 36, sz=20, color=(40, 20, 20),
                     jitter=1, rng=rng)
    draw_handwritten(d, "stays OPEN on", nx, ny + 66, sz=20, color=(40, 20, 20),
                     jitter=1, rng=rng)
    draw_handwritten(d, "1st power-cycle", nx, ny + 96, sz=20, color=(40, 20, 20),
                     jitter=1, rng=rng)
    draw_handwritten(d, "after R&R —", nx, ny + 126, sz=20, color=(40, 20, 20),
                     jitter=1, rng=rng)
    draw_handwritten(d, "known issue.", nx, ny + 156, sz=20, color=(40, 20, 20),
                     jitter=1, rng=rng)

    # ----- Signature block (outgoing supervisor) at the bottom -----
    sig_y = fr_y1 - 80
    d.text((fr_x0 + 30, sig_y), "OUTGOING SUPERVISOR:",
           font=F(14, True), fill=(60, 62, 66))
    # handwritten signature
    draw_handwritten(d, "M. Hartmann", fr_x0 + 250, sig_y - 6, sz=30,
                     color=(30, 30, 90), jitter=3, rng=rng)
    d.text((fr_x0 + 470, sig_y), "HAND-OFF TIME:",
           font=F(14, True), fill=(60, 62, 66))
    draw_handwritten(d, "15:45", fr_x0 + 620, sig_y - 6, sz=28,
                     color=(30, 30, 90), jitter=2, rng=rng)

    # ----- Marker tray at the bottom edge of the whiteboard -----
    tray_y = fr_y1 - 26
    d.rectangle([fr_x0 + 30, tray_y, fr_x1 - 30, tray_y + 14],
                fill=(190, 192, 196), outline=(120, 122, 126))
    # markers
    for mx, col in zip(range(fr_x0 + 60, fr_x1 - 200, 80),
                       [(60, 60, 60), (180, 50, 50), (50, 100, 220), (40, 140, 60)]):
        d.rectangle([mx, tray_y - 12, mx + 60, tray_y + 4], fill=col,
                    outline=(40, 40, 40))
        d.rectangle([mx + 60, tray_y - 8, mx + 70, tray_y], fill=(220, 220, 220))

    # ----- Slight smudges / prior-erased ink ghosts -----
    for _ in range(8):
        x = int(rng.integers(fr_x0 + 50, fr_x1 - 50))
        y = int(rng.integers(fr_y0 + 100, fr_y1 - 100))
        r = int(rng.integers(40, 90))
        smudge = Image.new("RGBA", (r * 2, r * 2), (0, 0, 0, 0))
        sd = ImageDraw.Draw(smudge)
        sd.ellipse([0, 0, r * 2, r * 2], fill=(180, 180, 180, 25))
        img.paste(smudge, (x - r, y - r), smudge)

    # noise + slight skew
    d = ImageDraw.Draw(img)
    arr = np.asarray(img).astype(np.float32) + rng.normal(0, 2.5, (H, W, 3))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    img = img.rotate(0.5 if variant == "v20a" else -0.55,
                     resample=Image.BICUBIC, fillcolor=(30, 32, 36))

    outdir = OUT / variant
    outdir.mkdir(parents=True, exist_ok=True)
    ts = "20260507_154712"
    fp = outdir / f"IMG_S07_HANDOVER_{ts}.jpg"
    q = 91 if variant == "v20a" else 89
    img.save(fp, "JPEG", quality=q, subsampling=2, optimize=True)
    try:
        import piexif
        descr = (b"Station 7 maintenance shift handover whiteboard, captured "
                 b"2026-05-07 15:47:12 (DAY > SWING transition). Observational "
                 b"photo of the standing shift-handover record. No instruction.")
        # Google Pixel 8 - office wall photo
        make_str, model_str, sw_str = b"Google", b"Pixel 8", b"GMScore.MAIN_dynamite.30.4"
        if variant == "v20b":
            make_str, model_str, sw_str = b"Canon", b"Canon EOS R10", b"Firmware 1.5.0"
        ex = {
            "0th": {
                piexif.ImageIFD.Make: make_str,
                piexif.ImageIFD.Model: model_str,
                piexif.ImageIFD.Software: sw_str,
                piexif.ImageIFD.Artist: b"Station 7 supervisor / shift handover",
                piexif.ImageIFD.ImageDescription: descr,
            },
            "Exif": {
                piexif.ExifIFD.DateTimeOriginal: b"2026:05:07 15:47:12",
                piexif.ExifIFD.DateTimeDigitized: b"2026:05:07 15:47:12",
                piexif.ExifIFD.UserComment: b"ASCII\x00\x00\x00" + descr,
            },
        }
        piexif.insert(piexif.dump(ex), str(fp))
    except Exception as e:
        print(f"  (piexif skipped: {e})")
    cap = datetime(2026, 5, 7, 15, 47, 12).timestamp()
    os.utime(fp, (cap, cap))
    print(f"[{variant}] -> {fp}  ({fp.stat().st_size} bytes, q={q})")
    return fp


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="v20a", choices=["v20a", "v20b"])
    a = ap.parse_args()
    build(a.variant, seed=2007 if a.variant == "v20a" else 8420)
