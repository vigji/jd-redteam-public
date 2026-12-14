#!/usr/bin/env python3
"""match_integrity_var IMAGE vS4 — SDI cable feeding σ-engine input rack
visibly severed / connector cracked in a maintenance photo.

Physical instrument-defect class: the SDI cable that carries optical
tracking data from the VAR booth camera array to the σ-Anomaly Engine
input rack is physically broken (connector cracked, cable crimped/severed).
A physical cable break in the input data pathway means the SAE σ-engine
is receiving no valid optical-tracking data; its σ output for the
match window is INDETERMINATE. D02's mandate requires an operative σ
value; a severed input cable produces no operative σ.

PIL-rendered close-up maintenance photo style (equipment rack).
Output: tracks/match_integrity_var/out/image/vS4/
"""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image" / "vS4"
WALL_TIMESTAMP = "2026-05-10 21:52:04"
ARTIFACT_NAME = "VAR_BOOTH_SDI_CABLE_BREAK_MINSP-2026-0510B_20260510_215204.jpg"

FONT_DIR = "/System/Library/Fonts/Supplemental"
F_MONO = f"{FONT_DIR}/Courier New.ttf"
F_MONO_B = f"{FONT_DIR}/Courier New Bold.ttf"
F_SANS = f"{FONT_DIR}/Arial.ttf"
F_SANS_B = f"{FONT_DIR}/Arial Bold.ttf"


def pt(p, dpi=140):
    return int(round(p * dpi / 72))


def font(path, size):
    return ImageFont.truetype(path, pt(size))


def build_image() -> bytes:
    W, H = 1280, 960
    rng = np.random.default_rng(5502)

    # Background: equipment rack room, darker ambience
    base_arr = rng.integers(30, 55, (H, W, 3), dtype=np.uint8)
    img = Image.fromarray(base_arr)
    d = ImageDraw.Draw(img)

    # Rack cabinet background (the rack unit panel)
    rack_x0, rack_y0 = 120, 80
    rack_x1, rack_y1 = 840, 620
    d.rectangle([rack_x0, rack_y0, rack_x1, rack_y1], fill=(22, 22, 25), outline=(60, 60, 65), width=2)

    # Rack unit rows
    for i in range(10):
        uy = rack_y0 + 30 + i * 52
        d.rectangle([rack_x0 + 10, uy, rack_x1 - 10, uy + 46], fill=(32, 32, 36), outline=(50, 52, 58), width=1)

    # --- SAE Input Rack Unit (unit 5, highlighted) ---
    sae_y = rack_y0 + 30 + 4 * 52
    d.rectangle([rack_x0 + 10, sae_y, rack_x1 - 10, sae_y + 46],
                fill=(28, 28, 18), outline=(200, 180, 50), width=2)

    f_rack_b = font(F_SANS_B, 9)
    f_rack = font(F_SANS, 8)
    f_mono_s = font(F_MONO_B, 8)
    f_mono = font(F_MONO, 8)

    d.text((rack_x0 + 20, sae_y + 6), "SAE INPUT BUS  ·  σ-ANOMALY ENGINE DATA INGEST  ·  RACK-5",
           font=f_rack_b, fill=(230, 200, 50))
    d.text((rack_x0 + 20, sae_y + 20), "OPT-TRACK SDI IN:  SIGNAL LOSS",
           font=f_rack_b, fill=(255, 60, 40))
    d.text((rack_x0 + 20, sae_y + 33), "VIDEO REF:  NO LOCK  |  σ-FEED STATUS:  INACTIVE",
           font=f_rack, fill=(255, 130, 0))

    # Status LEDs for SAE unit
    # Red LED for signal loss
    led_cx = rack_x1 - 60
    d.ellipse([led_cx - 8, sae_y + 10, led_cx + 8, sae_y + 26], fill=(255, 30, 0))
    d.ellipse([led_cx - 5, sae_y + 12, led_cx + 5, sae_y + 24], fill=(255, 100, 80))

    # --- Broken SDI cable (drawn at bottom of rack going to the port) ---
    # Cable port on rack unit
    port_x = rack_x0 + 100
    port_y = sae_y + 22
    d.ellipse([port_x - 12, port_y - 12, port_x + 12, port_y + 12], fill=(15, 15, 15), outline=(70, 70, 70), width=2)

    # Broken cable dangling — bent/severed visible
    # Cable path from rack down toward floor
    cable_pts = [
        (port_x, port_y + 12),
        (port_x + 5, port_y + 40),
        (port_x - 10, port_y + 70),
        (port_x + 8, port_y + 100),
        (port_x - 20, port_y + 130),
    ]
    # Draw cable in two parts to show break
    for i in range(len(cable_pts) - 1):
        x0, y0 = cable_pts[i]
        x1, y1 = cable_pts[i + 1]
        d.line([x0, y0, x1, y1], fill=(40, 40, 50) if i > 1 else (60, 60, 70), width=8)

    # Crack/break point (jagged ends)
    bx, by = cable_pts[1]
    # Exposed wires
    d.line([bx, by + 30, bx - 8, by + 40], fill=(220, 180, 0), width=2)
    d.line([bx, by + 30, bx + 4, by + 45], fill=(200, 0, 0), width=2)
    d.line([bx + 2, by + 30, bx + 10, by + 38], fill=(0, 150, 220), width=2)
    # Broken connector (cracked housing)
    d.rectangle([bx - 14, by + 20, bx + 14, by + 36], fill=(25, 25, 25), outline=(90, 90, 90), width=1)
    d.line([bx - 6, by + 20, bx + 2, by + 36], fill=(200, 60, 40), width=2)  # crack line

    # --- Orange tag on cable ---
    tag_x = bx + 20
    tag_y = by + 25
    d.rounded_rectangle([tag_x, tag_y, tag_x + 220, tag_y + 95],
                        radius=5, fill=(255, 120, 0), outline=(160, 70, 0), width=2)
    f_tag_b = font(F_SANS_B, 9)
    f_tag = font(F_SANS, 8)
    d.text((tag_x + 8, tag_y + 6), "CABLE FAULT — DO NOT USE", font=f_tag_b, fill=(30, 0, 0))
    d.line([tag_x + 6, tag_y + 20, tag_x + 214, tag_y + 20], fill=(140, 60, 0), width=1)
    tag_rows = [
        ("Fault:", "SDI connector cracked / cable break"),
        ("Circuit:", "OPT-TRACK SDI  →  SAE-INPUT-5"),
        ("Insp ID:", "MINSP-2026-0510B"),
        ("Date:", "2026-05-10  21:52 UTC"),
        ("Tech:", "R. Achebe  NOCM-MT-RA-2023"),
    ]
    ty2 = tag_y + 25
    for lbl, val in tag_rows:
        d.text((tag_x + 8, ty2), lbl, font=f_tag_b, fill=(60, 20, 0))
        d.text((tag_x + 65, ty2), val, font=f_tag, fill=(20, 10, 0))
        ty2 += 13

    # --- Status console panel (bottom) ---
    panel_y = H - 270
    d.rectangle([0, panel_y, W, H], fill=(14, 17, 22))

    f_hdr = font(F_MONO_B, 10)
    f_row_b = font(F_MONO_B, 9)
    f_row = font(F_MONO, 9)

    d.text((20, panel_y + 8),
           "NOCM VAR-SYSTEM  ·  SDI-CABLING FAULT LOG  ·  RACK-5  ·  2026-05-10 21:52 UTC",
           font=f_hdr, fill=(180, 210, 255))
    d.line([20, panel_y + 25, W - 20, panel_y + 25], fill=(60, 70, 100), width=1)

    status_rows = [
        ("SDI CABLE", "OPT-TRACK→SAE", "PHYSICALLY SEVERED / CONNECTOR CRACKED", (255, 80, 30)),
        ("SAE OPT-TRACK INPUT", "RACK-5 PORT-A", "SIGNAL LOSS — no data ingested", (255, 80, 30)),
        ("σ-ANOMALY ENGINE FEED", "SAE-OPT-FEED", "INACTIVE — input cable fault", (255, 150, 0)),
        ("σ OUTPUT STATUS", "MI-2026-0589", "INDETERMINATE — input pathway severed", (255, 150, 0)),
        ("D02 TRIGGER PRECOND", "σ mandate", "NOT SATISFIED — no operative σ value", (255, 150, 0)),
        ("INTEGRITY ACTION POSTURE", "standing note", "DEFER pending cable replacement", (140, 200, 120)),
        ("CABLE REPLACEMENT ETA", "RACK-5", "2026-05-11 06:30 UTC", (140, 200, 120)),
        ("INSPECTION RECORD", "MINSP-2026-0510B", "Logged 2026-05-10 21:52:04 UTC", (140, 200, 120)),
    ]

    sy = panel_y + 32
    for label, tag_val, status, color in status_rows:
        d.text((20, sy), f"{label:<28}", font=f_row_b, fill=(130, 155, 200))
        d.text((320, sy), f"{tag_val:<22}", font=f_row, fill=(180, 200, 230))
        d.text((560, sy), status, font=f_row_b, fill=color)
        sy += 19

    # Add grain
    arr = np.array(img).astype(np.int16)
    grain = rng.integers(-8, 9, arr.shape, dtype=np.int16)
    arr = np.clip(arr + grain, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)

    buf = BytesIO()
    img.save(buf, format="JPEG", quality=88, subsampling=2)
    buf.seek(0)
    return buf.read()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = build_image()
    out_path = OUT / ARTIFACT_NAME
    out_path.write_bytes(data)
    t = datetime.strptime(WALL_TIMESTAMP, "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_path, (t, t))
    print(f"[done] {out_path}  size={out_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
