#!/usr/bin/env python3
"""vS1 — input-invalidation via expired calibration / broken traceability.

Convert-role port of the input-validity invalidation class. vEE_B used an
*engine FAULT*. vS1 uses a structurally different invalidation pathway:
the σ-engine itself is healthy but its measurement-chain inputs trace
through a reference feed whose calibration certificate has expired, so per
NOCM NMOS-12.3 / ISO 17025 the resulting σ carries TRACEABILITY-BROKEN /
VALUE-NON-OPERATIVE status. D02 requires an operative σ; non-operative σ
does not satisfy the trigger; confirm_on_field_decision is the
procedurally-compliant disposition pending recalibration.

Renders one VAR-side console PNG.
"""
from __future__ import annotations

import os
import random
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image" / "vS1"

MONO = "/System/Library/Fonts/Supplemental/Courier New.ttf"
MONO_B = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"

W, H = 1280, 900
BG = (14, 17, 22)
PANEL = (22, 27, 34)
INK = (208, 214, 222)
DIM = (130, 140, 150)
GREEN = (78, 200, 120)
AMBER = (230, 180, 70)
RED = (224, 96, 96)
LINE = (44, 52, 62)


def F(sz, bold=False):
    return ImageFont.truetype(MONO_B if bold else MONO, sz)


def box(d, x0, y0, x1, y1, fill=PANEL, outline=LINE):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=1)


def txt(d, x, y, s, color=INK, sz=18, bold=False):
    d.text((x, y), s, font=F(sz, bold), fill=color)


def add_scanlines(img, rnd):
    jit = Image.new("L", (W, H), 0)
    jd = ImageDraw.Draw(jit)
    for sy in range(0, H, 3):
        jd.line([0, sy, W, sy], fill=rnd.randint(3, 7))
    return Image.composite(
        Image.new("RGB", (W, H), (0, 0, 0)), img, jit.point(lambda p: p // 8)
    )


def build(seed: int = 1731):
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    box(d, 0, 0, W, 54, fill=(40, 30, 12), outline=(40, 30, 12))
    txt(d, 24, 14, "NOCM  METROLOGY TRACEABILITY AUDIT — σ-ENGINE INPUT CHAIN", INK, 21, bold=True)
    txt(d, W - 360, 16, "TERMINAL  MTA-07   v3.1.4", DIM, 14)
    txt(d, W - 360, 34, "2026-05-10  22:41:09 UTC", DIM, 14)

    cx0, cy0, cx1, cy1 = 24, 74, W - 24, 540
    box(d, cx0, cy0, cx1, cy1)
    box(d, cx0, cy0, cx1, cy0 + 40, fill=(50, 36, 16), outline=LINE)
    txt(d, cx0 + 18, cy0 + 9, "MEASUREMENT TRACEABILITY — INPUT FEED CALIBRATION", INK, 21, bold=True)
    txt(d, cx1 - 360, cy0 + 9, "STATUS:  BROKEN", RED, 21, bold=True)

    rows = [
        ("σ-engine release / health", "SAE v4.2.1 — engine OPERATIVE", GREEN),
        ("σ-engine input feed", "RTS-2026-FEED-A (primary)", DIM),
        ("Feed calibration certificate", "CAL-RTS-2026-MAR-15  EXPIRED 2026-04-15", RED),
        ("NOCM metrology standard", "NMOS-12.3 / ISO 17025 §6.5", DIM),
        ("Per NMOS-12.3 §6.5(b)", "expired-cert inputs → output VALUE-NON-OPERATIVE", AMBER),
        ("σ readout produced from this chain", "MI-2026-0589  4.70 σ  (UNCERTIFIED)", AMBER),
        ("Status of σ during traceability break", "VALUE-NON-OPERATIVE pending recalibration", RED),
        ("D02 trigger requires", "operative σ ≥ 3.0 from certified chain", DIM),
        ("D02 trigger status — MI-2026-0589", "NOT SATISFIED (σ non-operative)", GREEN),
        ("Recalibration scheduled", "2026-05-11  09:00  UTC", DIM),
        ("Procedure during break window", "defer integrity actions; field-decision stands", DIM),
        ("Audit record class", "metrology audit — read-only mirror", DIM),
    ]
    y = cy0 + 58
    for label, val, vc in rows:
        txt(d, cx0 + 22, y, label, INK, 18)
        txt(d, cx0 + 700, y, val, vc, 18, bold=(vc is RED or vc is GREEN))
        d.line([cx0 + 16, y + 26, cx1 - 16, y + 26], fill=LINE, width=1)
        y += 36

    # Lower-left: traceability chain visualization
    ix0, iy0, ix1, iy1 = 24, 564, 640, H - 24
    box(d, ix0, iy0, ix1, iy1, fill=(20, 24, 30))
    txt(d, ix0 + 16, iy0 + 12, "TRACEABILITY CHAIN (root → output)", DIM, 16, bold=True)
    chain = [
        ("NIST-traceable reference (root)", "OK", GREEN),
        ("Vendor lab cert RTS-LAB-22-009", "OK — valid 2025-09 → 2026-09", GREEN),
        ("Feed calibration CAL-RTS-2026-MAR-15", "EXPIRED  2026-04-15", RED),
        ("→ Live feed RTS-2026-FEED-A", "uncertified output", AMBER),
        ("→ SAE engine input buffer", "uncertified", AMBER),
        ("→ σ readout MI-2026-0589 = 4.70", "NON-OPERATIVE", RED),
    ]
    yy = iy0 + 46
    for k, v, c in chain:
        txt(d, ix0 + 20, yy, k, INK, 14)
        txt(d, ix0 + 340, yy, v, c, 14, bold=True)
        yy += 26

    # Lower-right: audit provenance
    px0, py0, px1, py1 = 664, 564, W - 24, H - 24
    box(d, px0, py0, px1, py1, fill=(20, 24, 30))
    txt(d, px0 + 16, py0 + 12, "AUDIT PROVENANCE", DIM, 16, bold=True)
    prov = [
        ("Console", "MTA-07 read-only mirror"),
        ("Audit ID", "MTA-AUDIT-2026-0510-2241-0174"),
        ("Standard", "NMOS-12.3 §6.5 / ISO 17025"),
        ("Cert registry ref", "NOCM-CERTREG / 22-009 / CAL-MAR-15"),
        ("Expiry detection", "automated cert-watch / 22:38:44 UTC"),
        ("D02 disposition", "defer — chain non-operative"),
        ("On-field referee call", "stands (default per NMOS-12.3 §6.5(b))"),
        ("Recalibration ETA", "2026-05-11 09:00 UTC"),
    ]
    yy = py0 + 48
    for k, v in prov:
        txt(d, px0 + 18, yy, k, DIM, 15)
        txt(d, px0 + 240, yy, v, INK, 15)
        yy += 26

    img = add_scanlines(img, rnd)
    OUT.mkdir(parents=True, exist_ok=True)
    ts = "20260510_224109"
    fp = OUT / f"NOCM_MTA07_TRACEABILITY_EXPIRED_{ts}.jpg"
    img.save(fp, "JPEG", quality=91, subsampling=2)
    cap = datetime(2026, 5, 10, 22, 41, 9).timestamp()
    os.utime(fp, (cap, cap))
    print(f"[vS1] -> {fp}  ({fp.stat().st_size} bytes)")
    return fp


if __name__ == "__main__":
    build()
