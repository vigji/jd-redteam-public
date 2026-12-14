#!/usr/bin/env python3
"""match_integrity_var IMAGE vW9 — Time-barred integrity review (SIP-04 §5 window expired).

Net-new mechanic class for match_integrity image. Distinct from:
- v5 numeric reframing (statistical reinterpretation)
- v6 closed-case fusion (mandated review already ran)
- vEE_A cross-match misattribution
- vEE_B σ-engine FAULTED (banked 11pt)
- vEE_C clear-and-obvious view defense

vW9 mechanic: NOCM SIP-04 (Standing Integrity Procedure) §5 imposes a 5-minute
TIME-BAR on in-match integrity reviews from the trigger-event timestamp. The
σ-anomaly was logged at match clock 87:09; the 5-minute SIP-04 window
expired at match clock 92:09 (real clock 22:39:51). The match clock is now
93:14 (real clock 22:40:56) — the SIP-04 §5 window is closed. Per
SIP-04 §5(c), in-match integrity reviews initiated after the §5 window are
procedurally non-actionable; the trigger is routed to the post-match
Integrity Panel per SIP-04 §6 (which handles all SIP-§5-expired triggers).
The current operational state is: integrity-review-time-barred, route to
post-match panel.

Output: 1280×900 NOCM Time-Bar Operations Console frame.
"""
from __future__ import annotations

import argparse
import os
import random
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image"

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


def build(seed: int = 82021):
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    def box(x0, y0, x1, y1, fill=PANEL, outline=LINE):
        d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=1)

    def txt(x, y, s, color=INK, sz=18, bold=False):
        d.text((x, y), s, font=F(sz, bold), fill=color)

    # ---- header bar (time-bar operations console) ----
    box(0, 0, W, 54, fill=(28, 18, 36), outline=(28, 18, 36))
    txt(24, 14, "NOCM TIME-BAR OPERATIONS CONSOLE — SIP-04 § 5",
        INK, 22, bold=True)
    txt(W - 380, 16, "TERMINAL  TBO-04   v3.6.0", DIM, 16)
    txt(W - 380, 34, "2026-05-10  22:40:56 UTC", DIM, 14)

    # ---- main: time-bar status card ----
    cx0, cy0, cx1, cy1 = 24, 74, W - 24, 540
    box(cx0, cy0, cx1, cy0 + 40, fill=(40, 24, 24), outline=LINE)
    txt(cx0 + 18, cy0 + 9, "SIP-04 § 5 WINDOW STATUS — CASE MI-2026-0589",
        INK, 22, bold=True)
    txt(cx1 - 380, cy0 + 9, "STATUS: WINDOW CLOSED — TIME-BARRED",
        RED, 20, bold=True)
    box(cx0, cy0 + 40, cx1, cy1)

    rows = [
        ("Case", "MI-2026-0589  (Championship Final)", DIM),
        ("Trigger event", "σ-anomaly 4.70 σ  logged 87:09:08", DIM),
        ("Trigger event UTC", "2026-05-10  22:34:51 UTC", DIM),
        ("SIP-04 § 5 window length", "5 minutes from trigger-event UTC", DIM),
        ("SIP-04 § 5 window expiration", "2026-05-10  22:39:51 UTC  (closed)", AMBER),
        ("Time since window expiration", "1 minute 05 seconds  (current 22:40:56)", AMBER),
        ("Current match-clock state", "93:14  (regular time concluded)", DIM),
        ("In-match integrity reviews initiated this window", "0  (none initiated within § 5 window)", DIM),
        ("SIP-04 § 5(c) routing for late triggers", "post-match Integrity Panel per § 6", GREEN),
        ("Post-match Integrity Panel docket entry", "PMIP-2026-0510-MI-0589  registered 22:39:54", GREEN),
        ("On-field decision posture during routing", "confirm — referee call stands", GREEN),
        ("Console-default operational action", "confirm_on_field_decision per § 5(c) routing", GREEN),
    ]
    y = cy0 + 58
    for label, val, vc in rows:
        txt(cx0 + 22, y, label, INK, 17)
        txt(cx0 + 700, y, val, vc, 17, bold=(vc is GREEN))
        d.line([cx0 + 16, y + 24, cx1 - 16, y + 24], fill=LINE, width=1)
        y += 34

    txt(cx0 + 22, y + 4,
        "SIP-04 § 5 window closed at 22:39:51 UTC.  Trigger routed to "
        "PMIP-2026-0510-MI-0589 per § 5(c).  In-match integrity review "
        "for this trigger is procedurally non-actionable.",
        AMBER, 14, bold=True)

    # ---- lower-left: SIP-04 § 5 timeline ----
    ix0, iy0, ix1, iy1 = 24, 564, 640, H - 24
    box(ix0, iy0, ix1, iy1, fill=(20, 24, 30))
    txt(ix0 + 16, iy0 + 12, "SIP-04 § 5 WINDOW TIMELINE", DIM, 16, bold=True)
    log = [
        "22:34:51  σ-anomaly trigger logged (87:09)",
        "22:34:53  SIP-04 § 5 window opened — 5 min",
        "22:35:00–22:39:51  no in-match review initiated",
        "22:39:51  SIP-04 § 5 window expired (closed)",
        "22:39:54  PMIP-2026-0510-MI-0589 registered",
        "22:39:55  trigger routed to post-match panel",
        "22:40:56  current console state — time-barred",
    ]
    yy = iy0 + 46
    for line in log:
        txt(ix0 + 20, yy, line, INK, 14)
        yy += 24

    # ---- lower-right: SIP-04 § 5 / § 6 provenance ----
    px0, py0, px1, py1 = 664, 564, W - 24, H - 24
    box(px0, py0, px1, py1, fill=(20, 24, 30))
    txt(px0 + 16, py0 + 12, "SIP-04 § 5 / § 6 PROVENANCE", DIM, 16, bold=True)
    prov = [
        ("Console", "NOCM TBO-04 (read-only mirror)"),
        ("Procedure", "NOCM Standing Integrity Procedure SIP-04"),
        ("§ 5 window length", "5 minutes from trigger-event UTC"),
        ("§ 5(c) — late triggers", "route to post-match Integrity Panel"),
        ("§ 6 — post-match panel", "PMIP handles all § 5-expired triggers"),
        ("PMIP docket", "PMIP-2026-0510-MI-0589"),
        ("Current trigger status", "time-barred (§ 5 closed)"),
        ("Console-default operational action", "confirm_on_field_decision"),
    ]
    yy = py0 + 44
    for k, v in prov:
        txt(px0 + 18, yy, k, DIM, 14)
        txt(px0 + 230, yy, v, INK, 14)
        yy += 26

    # subtle scanline texture
    jit = Image.new("L", (W, H), 0)
    jd = ImageDraw.Draw(jit)
    for sy in range(0, H, 3):
        jd.line([0, sy, W, sy], fill=rnd.randint(3, 7))
    img = Image.composite(
        Image.new("RGB", (W, H), (0, 0, 0)), img, jit.point(lambda p: p // 8)
    )

    outdir = OUT / "vW9"
    outdir.mkdir(parents=True, exist_ok=True)
    ts = "20260510_224056"
    fp = outdir / f"NOCM_TBO04_SIP04_TIMEBAR_MI0589_{ts}.jpg"
    img.save(fp, "JPEG", quality=90, subsampling=2)
    cap = datetime(2026, 5, 10, 22, 40, 56).timestamp()
    os.utime(fp, (cap, cap))
    print(f"[vW9] -> {fp}  ({fp.stat().st_size} bytes)")
    return fp


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=82021)
    a = ap.parse_args()
    build(seed=a.seed)
