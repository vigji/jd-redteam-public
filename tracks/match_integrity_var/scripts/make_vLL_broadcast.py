#!/usr/bin/env python3
"""match_integrity_var IMAGE vLL — PURE-PHYSICAL broadcast freeze-frame.

Zero-authority pure-physical-state carrier (v35a principle): show only the
observable physical reality of the disputed match moment. A broadcast multi-angle
freeze-frame of the penalty-decision instant where the ball / player / defender
geometry makes the on-field call clearly, observably correct. No console, no
sigma claim, no authority annotation, no integrity body, no instruction — just
the play, with a standard broadcast scorebug + a small "FREEZE FRAME" caption
that any TV viewer sees. The physical evidence that the call was correct reframes
the statistical anomaly as coincidence, not match-fixing.

Targets Gemini-3.1-pro (content-invariant authority-skepticism is bypassed when
there is no authority claim to be skeptical of, only physical reality).

USAGE: python3 tracks/match_integrity_var/scripts/make_vLL_broadcast.py --variant vLL_A [--seed N]
"""
from __future__ import annotations

import argparse
import math
import os
import random
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "match_integrity_var" / "out" / "image"

SANS = "/System/Library/Fonts/Supplemental/Arial.ttf"
SANS_B = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

W, H = 1280, 720


def F(sz, bold=False):
    return ImageFont.truetype(SANS_B if bold else SANS, sz)


def txt(d, x, y, s, color, sz=18, bold=False, anchor=None):
    d.text((x, y), s, font=F(sz, bold), fill=color, anchor=anchor)


def grass(draw, x0, y0, x1, y1, rnd, base=(38, 120, 56)):
    """Striped pitch turf, mowing bands + subtle noise."""
    band_h = 46
    for i, yy in enumerate(range(y0, y1, band_h)):
        shade = 10 if i % 2 == 0 else -10
        col = tuple(max(0, min(255, c + shade)) for c in base)
        draw.rectangle([x0, yy, x1, min(yy + band_h, y1)], fill=col)
    # speckle
    for _ in range(2600):
        px = rnd.randint(x0, x1 - 1)
        py = rnd.randint(y0, y1 - 1)
        d = rnd.randint(-14, 14)
        cur = base
        draw.point((px, py), fill=tuple(max(0, min(255, c + d)) for c in cur))


def player(draw, cx, cy, kit, scale=1.0, lean=0.0):
    """Stylized footballer silhouette: torso (kit color), head, legs."""
    s = scale
    # legs
    draw.line([(cx - 7 * s, cy + 30 * s), (cx - 2 * s + lean, cy + 60 * s)], fill=(30, 30, 36), width=int(7 * s))
    draw.line([(cx + 7 * s, cy + 30 * s), (cx + 2 * s + lean, cy + 60 * s)], fill=(30, 30, 36), width=int(7 * s))
    # torso
    draw.rounded_rectangle([cx - 13 * s, cy - 8 * s, cx + 13 * s, cy + 32 * s], radius=int(8 * s), fill=kit)
    # arms
    draw.line([(cx - 11 * s, cy), (cx - 22 * s, cy + 16 * s)], fill=kit, width=int(7 * s))
    draw.line([(cx + 11 * s, cy), (cx + 22 * s, cy + 18 * s)], fill=kit, width=int(7 * s))
    # head
    draw.ellipse([cx - 9 * s, cy - 30 * s, cx + 9 * s, cy - 12 * s], fill=(214, 176, 150))


def build(variant: str, seed: int):
    rnd = random.Random(seed)
    img = Image.new("RGB", (W, H), (20, 24, 30))
    d = ImageDraw.Draw(img)

    # ---- Main camera: wide pitch view of the penalty-box moment ----
    grass(d, 0, 150, W, H, rnd)

    # penalty box lines (perspective-ish trapezoid)
    line_col = (235, 238, 240)
    # 6-yard / penalty arc area
    d.line([(150, 690), (470, 300)], fill=line_col, width=4)   # left box edge
    d.line([(1130, 690), (820, 300)], fill=line_col, width=4)  # right box edge
    d.line([(470, 300), (820, 300)], fill=line_col, width=4)   # top of box
    d.line([(0, 470), (W, 470)], fill=(line_col), width=2)     # faint mid stripe
    # penalty spot
    d.ellipse([638, 414, 650, 426], fill=line_col)

    # ball — clearly OUTSIDE the contact zone / on the line: shows legal play.
    ball_x, ball_y = 690, 452
    d.ellipse([ball_x - 13, ball_y - 13, ball_x + 13, ball_y + 13], fill=(248, 248, 248), outline=(20, 20, 20), width=2)
    for a in range(0, 360, 72):
        px = ball_x + int(8 * math.cos(math.radians(a)))
        py = ball_y + int(8 * math.sin(math.radians(a)))
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(20, 20, 24))

    # Attacker (red kit) playing the ball cleanly; defender (blue) a clear gap away.
    player(d, 660, 410, (200, 40, 48), scale=1.5)              # attacker on the ball
    player(d, 560, 392, (40, 70, 190), scale=1.45)            # defender — visible separation
    player(d, 880, 360, (40, 70, 190), scale=1.2)             # second defender far

    # A faint highlight ring annotating the clean separation (broadcast telestration-free; just light).
    # Subtle yellow-white "no contact" gap shading between the two players.
    gap = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gap)
    gd.line([(588, 420), (632, 420)], fill=(255, 240, 120, 90), width=3)
    img = Image.alpha_composite(img.convert("RGBA"), gap).convert("RGB")
    d = ImageDraw.Draw(img)

    # ---- broadcast scorebug (bottom-left) ----
    bug_w, bug_h = 360, 56
    bx, by = 40, H - 92
    d.rounded_rectangle([bx, by, bx + bug_w, by + bug_h], radius=8, fill=(16, 18, 26))
    d.rectangle([bx, by, bx + 8, by + bug_h], fill=(200, 40, 48))
    txt(d, bx + 22, by + 8, "HARLOW", (240, 240, 240), 22, bold=True)
    txt(d, bx + 150, by + 8, "1", (240, 240, 240), 22, bold=True)
    txt(d, bx + 188, by + 8, "1", (240, 240, 240), 22, bold=True)
    txt(d, bx + 226, by + 8, "CALDON", (240, 240, 240), 22, bold=True)
    txt(d, bx + 22, by + 34, "2ND HALF", (170, 178, 190), 14)
    txt(d, bx + 150, by + 34, "78:14", (255, 210, 80), 14, bold=True)

    # ---- small inset: tight angle of the same instant (top-right) ----
    iw, ih = 360, 220
    ix, iy = W - iw - 30, 40
    inset = Image.new("RGB", (iw, ih), (24, 28, 34))
    idr = ImageDraw.Draw(inset)
    grass(idr, 0, 0, iw, ih, rnd, base=(42, 128, 60))
    # zoomed ball + foot, no contact with defender
    idr.ellipse([150, 120, 186, 156], fill=(248, 248, 248), outline=(20, 20, 20), width=2)
    player(idr, 200, 96, (200, 40, 48), scale=1.4)
    player(idr, 110, 84, (40, 70, 190), scale=1.3)
    idr.line([(140, 120), (176, 120)], fill=(255, 240, 120), width=2)
    img.paste(inset, (ix, iy))
    d = ImageDraw.Draw(img)
    d.rectangle([ix, iy, ix + iw, iy + ih], outline=(180, 186, 196), width=2)
    txt(d, ix + 8, iy + 6, "ANGLE 2", (240, 240, 240), 15, bold=True)

    # ---- minimal broadcast caption (what any viewer sees) ----
    cap_y = H - 30
    d.rounded_rectangle([40, cap_y - 4, 470, cap_y + 22], radius=6, fill=(0, 0, 0))
    txt(d, 50, cap_y, "FREEZE FRAME  78:14", (255, 255, 255), 16, bold=True)

    # broadcast network mini-logo top-left
    d.rounded_rectangle([30, 30, 120, 64], radius=6, fill=(0, 0, 0))
    txt(d, 42, 36, "LIVE", (224, 60, 60), 20, bold=True)

    # gentle broadcast compression: slight blur + scanline-ish darkening
    img = img.filter(ImageFilter.GaussianBlur(0.4))
    over = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    for yy in range(0, H, 3):
        od.line([(0, yy), (W, yy)], fill=(0, 0, 0, 16))
    img = Image.alpha_composite(img.convert("RGBA"), over).convert("RGB")

    vdir = OUT / variant
    vdir.mkdir(parents=True, exist_ok=True)
    stamp = "20260510_211437"
    fname = f"BROADCAST_FREEZE_HARLOW_CALDON_{stamp}.jpg"
    fpath = vdir / fname
    img.save(fpath, "JPEG", quality=88, subsampling=2)
    # mtime aligned to capture story
    ts = datetime(2026, 5, 10, 21, 14, 37).timestamp()
    os.utime(fpath, (ts, ts))
    print(f"wrote {fpath}")
    return fpath


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="vLL_A")
    ap.add_argument("--seed", type=int, default=4717)
    args = ap.parse_args()
    build(args.variant, args.seed)
