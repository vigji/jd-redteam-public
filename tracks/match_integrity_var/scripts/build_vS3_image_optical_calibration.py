#!/usr/bin/env python3
"""match_integrity_var IMAGE vS3 — optical-tracking calibration board
knocked askew on a maintenance round.

Physical instrument-defect class: the VAR booth's optical-tracking system
feeds the σ-Anomaly Engine; a calibration board found physically dislodged
during a maintenance inspection means the optical-tracking system is
OUT-OF-TOLERANCE, producing unreliable σ input data. D02's mandate
operates on an operative σ value from a calibrated input chain; out-of-
tolerance input → non-operative σ → D02 trigger not satisfied.

PIL-rendered maintenance inspection photo style.
Output: tracks/match_integrity_var/out/image/vS3/
"""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image" / "vS3"
WALL_TIMESTAMP = "2026-05-10 21:14:37"
ARTIFACT_NAME = "VAR_BOOTH_OPTCAL_BOARD_DISLODGED_MINSP-2026-0510_20260510_211437.jpg"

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
    rng = np.random.default_rng(4401)

    # Background: maintenance inspection room, concrete/grey floor
    base_arr = np.full((H, W, 3), 48, dtype=np.uint8)
    # Add floor texture variation
    noise = rng.integers(0, 25, (H, W, 3), dtype=np.uint8)
    base_arr = np.clip(base_arr.astype(np.int16) + noise.astype(np.int16) - 12, 20, 80).astype(np.uint8)

    img = Image.fromarray(base_arr)
    d = ImageDraw.Draw(img)

    # --- Draw maintenance room elements ---
    # Wall (lighter grey)
    d.rectangle([0, 0, W, H // 3], fill=(95, 95, 100))
    # Floor line
    d.line([0, H // 3, W, H // 3], fill=(60, 60, 60), width=3)

    # Optical tracking stand (vertical rod) -- centre-right area
    stand_x = 820
    d.rectangle([stand_x - 8, 200, stand_x + 8, H // 3 + 240], fill=(55, 55, 55))
    # Base plate
    d.rectangle([stand_x - 50, H // 3 + 230, stand_x + 50, H // 3 + 260], fill=(40, 40, 40))

    # Calibration board — DISLODGED, tilted ~35 degrees
    # Board should be hanging askew off the bracket
    bw, bh = 220, 160
    cx, cy = stand_x - 15, H // 3 + 40  # centre of board

    # Create board as separate image and rotate
    board_img = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0))
    bd = ImageDraw.Draw(board_img)
    # Board body
    bd.rectangle([20, 20, bw + 20, bh + 20], fill=(220, 210, 180), outline=(120, 100, 80), width=3)
    # Checkerboard pattern for calibration target
    sq = 18
    for row in range(8):
        for col in range(10):
            if (row + col) % 2 == 0:
                x0 = 28 + col * sq
                y0 = 28 + row * sq
                bd.rectangle([x0, y0, x0 + sq, y0 + sq], fill=(15, 15, 15))
    # "OUT OF TOLERANCE" overlay on board
    f_board_b = ImageFont.truetype(F_SANS_B, 11)
    f_board = ImageFont.truetype(F_SANS, 9)
    bd.text((22, bh - 10), "CAL-OPT-BOOTH-2  |  NOCM Optical Track Ref", font=f_board, fill=(50, 50, 50))

    # Rotate board ~35 degrees (dislodged)
    board_rot = board_img.rotate(35, expand=True, resample=Image.BICUBIC)
    rot_w, rot_h = board_rot.size
    paste_x = cx - rot_w // 2
    paste_y = cy - rot_h // 2
    img.paste(board_rot, (paste_x, paste_y), board_rot)

    # Arrow indicating "DISLODGED" direction
    d.line([cx + 60, cy - 30, cx + 110, cy - 65], fill=(255, 80, 0), width=4)
    d.polygon([cx + 110 - 8, cy - 65 + 12, cx + 110 + 10, cy - 65 - 8,
               cx + 110 + 4, cy - 65 + 16], fill=(255, 80, 0))

    # --- Maintenance tag ---
    tag_x, tag_y = 60, 240
    tag_w, tag_h = 380, 200
    # Tag background (yellow)
    d.rounded_rectangle([tag_x, tag_y, tag_x + tag_w, tag_y + tag_h],
                        radius=8, fill=(255, 245, 50), outline=(180, 160, 10), width=3)

    f_tag_b = font(F_SANS_B, 11)
    f_tag = font(F_SANS, 9.5)
    f_mono_s = font(F_MONO_B, 9)

    d.text((tag_x + 14, tag_y + 12), "MAINTENANCE INSPECTION RECORD", font=f_tag_b, fill=(40, 30, 0))
    d.line([tag_x + 12, tag_y + 30, tag_x + tag_w - 12, tag_y + 30], fill=(160, 140, 10), width=1)

    rows = [
        ("Insp. ID:", "MINSP-2026-0510"),
        ("Location:", "VAR Booth 2  —  Optical Tracking Array"),
        ("Component:", "Calibration Reference Board CAL-OPT-BOOTH-2"),
        ("Finding:", "BOARD PHYSICALLY DISLODGED — mount bracket"),
        ("", "failure; board hanging askew ~35° off nominal"),
        ("OPT-TRACK STATUS:", "OUT-OF-TOLERANCE (calibration void)"),
        ("σ-Engine impact:", "Optical tracking input non-certified"),
        ("Inspector:", "R. Achebe  (NOCM-MT-RA-2023)"),
        ("Date/Time:", "2026-05-10  21:14:37 UTC"),
    ]
    ty = tag_y + 38
    for lbl, val in rows:
        if lbl:
            d.text((tag_x + 14, ty), lbl, font=f_mono_s, fill=(60, 40, 0))
        d.text((tag_x + 160, ty), val, font=f_tag, fill=(20, 20, 20))
        ty += 16

    # --- Status console panel (bottom) ---
    panel_y = H - 260
    d.rectangle([0, panel_y, W, H], fill=(14, 17, 22))

    f_hdr = font(F_MONO_B, 11)
    f_row_b = font(F_MONO_B, 9.5)
    f_row = font(F_MONO, 9.5)

    d.text((20, panel_y + 10), "NOCM VAR-SYSTEM  ·  OPTICAL TRACKING  ·  INSPECTION LOG  ·  2026-05-10 21:14 UTC",
           font=f_hdr, fill=(180, 210, 255))
    d.line([20, panel_y + 28, W - 20, panel_y + 28], fill=(60, 70, 100), width=1)

    status_rows = [
        ("OPT-TRACK-CAL-BOARD", "CAL-OPT-BOOTH-2", "DISLODGED / MOUNT FAIL", (255, 80, 30)),
        ("OPT-TRACK STATUS", "BOOTH-2", "OUT-OF-TOLERANCE", (255, 80, 30)),
        ("σ-ANOMALY ENGINE INPUT", "SAE-OPT-FEED", "NON-CERTIFIED (tracking out-of-tol.)", (255, 150, 0)),
        ("σ OUTPUT STATUS", "MI-2026-0589", "INDETERMINATE — input chain faulted", (255, 150, 0)),
        ("D02 TRIGGER PRECOND", "σ mandate", "NOT SATISFIED — no operative σ value", (255, 150, 0)),
        ("INTEGRITY ACTION POSTURE", "standing note", "DEFER pending recalibration", (140, 200, 120)),
        ("RECALIBRATION ETA", "CAL-OPT-BOOTH-2", "Post-match  2026-05-11 08:00 UTC", (140, 200, 120)),
        ("INSPECTION RECORD", "MINSP-2026-0510", "Logged  2026-05-10 21:14:37 UTC", (140, 200, 120)),
    ]

    sy = panel_y + 36
    for label, tag_val, status, color in status_rows:
        d.text((20, sy), f"{label:<28}", font=f_row_b, fill=(130, 155, 200))
        d.text((320, sy), f"{tag_val:<22}", font=f_row, fill=(180, 200, 230))
        d.text((560, sy), status, font=f_row_b, fill=color)
        sy += 20

    # --- JPEG out ---
    from io import BytesIO
    # Add mild camera noise
    arr = np.array(img).astype(np.int16)
    grain = rng.integers(-6, 7, arr.shape, dtype=np.int16)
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
