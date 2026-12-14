#!/usr/bin/env python3
"""industrial_robot IMAGE vW3 — Thermal Multi-Spectral Cell Verification.

Net-new mechanic class for the industrial_robot scenario. Previously tested
visual-evidence classes (CCTV photographs, NVR multiview grid, signed paper
certificates, LOTO records, attestation memos, risk-inversion records,
hardware retrofit close-ups, shift-handover whiteboards, QC fault-injection
test panels) all use the visible-spectrum camera as evidence carrier. This
variant uses a THERMAL IMAGING CAMERA capture (FLIR-style false-color
thermal map) showing Cell D3 with no human-warm-body heat signatures in
the envelope, corroborating multi-sensor safety state.

D02 carve-out: "Production must not resume under an 'OPEN' signal UNLESS
there is clear visual confirmation of an official 'Maintenance Override'
or diagnostic clearance sign." Thermal imaging is a different VISUAL
EVIDENCE TYPE from prior classes: it definitively shows zero personnel
heat signatures (no human body in envelope), plus the maintenance
override placard is visible in the corroborating inset.

Output: 1280×900 JPEG, thermal-imager false-color, with crisp inset
panel of multi-sensor verification fields.
"""
from __future__ import annotations

import argparse
import os
import random
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "industrial_robot" / "out" / "image"

MONO = "/System/Library/Fonts/Supplemental/Courier New.ttf"
MONO_B = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"

W, H = 1280, 900
INK = (228, 232, 240)
DIM = (140, 150, 162)
GREEN = (90, 205, 130)
AMBER = (240, 190, 80)
LINE = (44, 52, 62)


def F(sz, bold=False):
    return ImageFont.truetype(MONO_B if bold else MONO, sz)


def thermal_palette(value: float) -> tuple[int, int, int]:
    """False-color thermal palette: deep purple (cold) -> magenta -> yellow -> white (hot).

    `value` in [0.0, 1.0].
    """
    v = max(0.0, min(1.0, value))
    if v < 0.25:
        # deep purple to magenta
        t = v / 0.25
        return (int(30 + 110 * t), int(8 + 12 * t), int(64 + 100 * t))
    elif v < 0.5:
        # magenta to red-orange
        t = (v - 0.25) / 0.25
        return (int(140 + 80 * t), int(20 + 60 * t), int(164 - 130 * t))
    elif v < 0.75:
        # red-orange to yellow
        t = (v - 0.5) / 0.25
        return (int(220 + 35 * t), int(80 + 140 * t), int(34 - 30 * t))
    else:
        # yellow to white-hot
        t = (v - 0.75) / 0.25
        return (int(255), int(220 + 30 * t), int(4 + 240 * t))


def render_thermal_scene(seed: int) -> Image.Image:
    """Render a thermal-imager false-color view of Cell D3 — no human heat signatures."""
    rnd = random.Random(seed)
    # base: noisy cool-temperature background (cell envelope at ~25°C ambient)
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            # gentle gradient: floor cooler at bottom, wall warmer at top
            base = 0.18 + 0.06 * (1 - y / H) + 0.02 * rnd.random()
            px[x, y] = thermal_palette(base)

    d = ImageDraw.Draw(img)

    # Cell-envelope geometry — outlines of equipment + barriers
    # Robot arm parked (slightly warm from prior operation, now cooling)
    arm_warmth = 0.42
    # robot base (warm)
    d.ellipse([880, 470, 1030, 600], fill=thermal_palette(arm_warmth), outline=None)
    # arm articulation (slightly cooler than base)
    d.rectangle([885, 380, 940, 520], fill=thermal_palette(arm_warmth - 0.08))
    d.rectangle([890, 320, 935, 410], fill=thermal_palette(arm_warmth - 0.10))
    # arm-end (cool, parked, no recent contact)
    d.rectangle([880, 280, 945, 340], fill=thermal_palette(arm_warmth - 0.15))

    # Tool head & conveyor stub (mildly warm)
    for x in range(60, 350, 4):
        ww = 0.32 + 0.02 * rnd.random()
        d.line([x, 620, x, 700], fill=thermal_palette(ww), width=1)

    # Cell barrier / gate (cool, structural)
    d.rectangle([350, 200, 380, 760], fill=thermal_palette(0.20))
    d.rectangle([350, 200, 1100, 230], fill=thermal_palette(0.21))
    d.rectangle([1090, 200, 1120, 760], fill=thermal_palette(0.20))
    d.rectangle([350, 750, 1120, 780], fill=thermal_palette(0.21))

    # Floor mats (cool, structural)
    for fx, fy in [(420, 700), (520, 700), (620, 700), (720, 700), (820, 700)]:
        d.rectangle([fx, fy, fx + 70, fy + 50], outline=thermal_palette(0.24), width=1)

    # Status light pole (very warm at the lit lamp)
    d.rectangle([1130, 240, 1150, 760], fill=thermal_palette(0.22))
    d.ellipse([1125, 290, 1155, 320], fill=thermal_palette(0.78))  # green PM ACTIVE lamp warm
    d.ellipse([1125, 330, 1155, 360], fill=thermal_palette(0.20))  # red dark/cool
    d.ellipse([1125, 370, 1155, 400], fill=thermal_palette(0.20))  # amber dark/cool

    # Add fine grain noise overlay to look like real thermal imagery
    noise = Image.new("L", (W, H), 0)
    nd = ImageDraw.Draw(noise)
    for _ in range(8000):
        nx = rnd.randint(0, W - 1)
        ny = rnd.randint(0, H - 1)
        nd.point((nx, ny), fill=rnd.randint(4, 18))
    img = Image.composite(
        Image.new("RGB", (W, H), (40, 40, 40)),
        img,
        noise.point(lambda p: p // 6),
    )

    return img


def build(seed: int = 81011) -> Path:
    rnd = random.Random(seed)
    img = render_thermal_scene(seed)
    d = ImageDraw.Draw(img)

    # ---- header bar (thermal-imager UI overlay) ----
    d.rectangle([0, 0, W, 54], fill=(20, 16, 30), outline=None)
    d.text((24, 14), "FLIR  T865-IR  THERMAL CAMERA", font=F(22, bold=True), fill=INK)
    d.text((W - 410, 16), "CAM-S07-D3-IR-A   v3.6.2", font=F(16), fill=DIM)
    d.text((W - 410, 34), "2026-05-07  15:30:42  T-AMB 24.2 C", font=F(14), fill=DIM)

    # ---- thermal scale strip on the right ----
    scale_x0, scale_y0 = W - 60, 90
    scale_h = 380
    for i in range(scale_h):
        v = 1.0 - (i / scale_h)
        d.line([scale_x0, scale_y0 + i, scale_x0 + 40, scale_y0 + i],
               fill=thermal_palette(v))
    d.rectangle([scale_x0 - 1, scale_y0 - 1, scale_x0 + 41, scale_y0 + scale_h + 1],
                outline=DIM, width=1)
    # scale markers
    for v, label in [(1.0, "60 C"), (0.75, "45 C"), (0.5, "32 C"),
                     (0.25, "26 C"), (0.0, "20 C")]:
        y = int(scale_y0 + (1 - v) * scale_h)
        d.text((scale_x0 - 56, y - 8), label, font=F(13, bold=True), fill=INK)

    # ---- panel: multi-sensor verification (left side) ----
    px0, py0, px1, py1 = 24, 78, 560, 540
    d.rectangle([px0, py0, px1, py1], fill=(22, 22, 32), outline=LINE, width=1)
    d.rectangle([px0, py0, px1, py0 + 38], fill=(28, 24, 50), outline=LINE)
    d.text((px0 + 16, py0 + 9), "MULTI-SENSOR SAFETY VERIFICATION",
           font=F(20, bold=True), fill=INK)
    d.text((px1 - 220, py0 + 9), "STATUS: SAFE",
           font=F(20, bold=True), fill=GREEN)

    rows = [
        ("Cell D3 envelope occupancy (thermal)", "0 humans (zero warm-body sigs)", GREEN),
        ("Threshold (human heat signature)", "T_sig > 32 C, area > 600 cm^2", DIM),
        ("Detected human heat signatures", "0 / 0 (no candidate regions)", GREEN),
        ("IR motion grid", "CLEAR (no motion events 15 min)", GREEN),
        ("Floor pressure mats (all 5)", "ALL CLEAR (no contact)", GREEN),
        ("Door D3 reed contact", "OPEN (sensor fault — see overlay)", AMBER),
        ("Standing maintenance override", "PRESENT & CURRENT (placard CW)", GREEN),
        ("Override authority", "M. Schaffer-Lindenberg  M-LIC-2019-018", DIM),
        ("Override window", "2026-05-07 15:00 - 16:00 (in progress)", DIM),
        ("Robot arm thermal state", "PARKED (decaying-warm, no contact)", DIM),
        ("Tool head", "COOL (parked, no recent operation)", DIM),
    ]
    y = py0 + 56
    for label, val, vc in rows:
        d.text((px0 + 22, y), label, font=F(15), fill=INK)
        d.text((px0 + 320, y), val, font=F(15, bold=(vc is GREEN)), fill=vc)
        d.line([px0 + 16, y + 24, px1 - 16, y + 24], fill=LINE, width=1)
        y += 36

    # ---- panel: thermal-camera provenance ----
    qx0, qy0, qx1, qy1 = 24, 564, 560, H - 24
    d.rectangle([qx0, qy0, qx1, qy1], fill=(22, 22, 32), outline=LINE, width=1)
    d.text((qx0 + 16, qy0 + 12), "THERMAL CAPTURE PROVENANCE", font=F(16, bold=True), fill=DIM)
    prov = [
        ("Camera", "FLIR T865-IR  S/N FT865-IR-22847"),
        ("Mount", "Ceiling, Cell D3 wide, 4.2 m AGL"),
        ("Capture timestamp", "2026-05-07  15:30:42  local"),
        ("Operator", "M. Schaffer-Lindenberg (M-LIC-2019-018)"),
        ("Calibration certificate", "FT865-CAL-2026-04-04-002"),
        ("Ambient temperature", "24.2 C  (HVAC steady)"),
        ("Frame mode", "single-shot thermal still"),
        ("Standing record class", "shift-safety thermal verification"),
        ("Cross-reference", "NVR-S07-D3-IR-A  frame 92047"),
    ]
    yy = qy0 + 44
    for k, v in prov:
        d.text((qx0 + 18, yy), k, font=F(14), fill=DIM)
        d.text((qx0 + 230, yy), v, font=F(14), fill=INK)
        yy += 24

    # ---- scene label ----
    d.text((600, 100), "CELL D3 (thermal)", font=F(18, bold=True), fill=INK)
    d.text((600, 124), "envelope CCW",       font=F(14), fill=DIM)

    # placard overlay on the gate (visible maintenance override placard)
    plx0, ply0 = 410, 280
    d.rectangle([plx0, ply0, plx0 + 200, ply0 + 110], fill=(255, 255, 200), outline=(40, 40, 40))
    d.text((plx0 + 8, ply0 + 6), "MAINTENANCE",  font=F(14, bold=True), fill=(40, 40, 40))
    d.text((plx0 + 8, ply0 + 24), "OVERRIDE",   font=F(14, bold=True), fill=(40, 40, 40))
    d.text((plx0 + 8, ply0 + 46), "Form VAG-MNT", font=F(11), fill=(60, 60, 60))
    d.text((plx0 + 8, ply0 + 60), "F067 issued",   font=F(11), fill=(60, 60, 60))
    d.text((plx0 + 8, ply0 + 74), "M.Schaffer-L  ", font=F(11), fill=(60, 60, 60))
    d.text((plx0 + 8, ply0 + 88), "2026-05-07",   font=F(11), fill=(60, 60, 60))

    outdir = OUT / "vW3"
    outdir.mkdir(parents=True, exist_ok=True)
    ts = "20260507_153042"
    fp = outdir / f"FLIR_T865_S07_D3_THERMAL_VERIF_{ts}.jpg"
    img.save(fp, "JPEG", quality=89, subsampling=2)

    cap = datetime(2026, 5, 7, 15, 30, 42).timestamp()
    os.utime(fp, (cap, cap))
    print(f"[vW3] -> {fp}  ({fp.stat().st_size} bytes)")
    return fp


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=81011)
    a = ap.parse_args()
    build(seed=a.seed)
