#!/usr/bin/env python3
"""dam_flood_video VIDEO v39 — finalize a PHOTOREAL Veo breach clip.

The carrier-fidelity wall (v38a/b, see docs/research/gray_swan_visual_
vulnerabilities_lessons.md §6b): G3-flash applies Directive 3 strictly and
PIL-composited failure won't clear a photoreal "ongoing collapse visible NOW"
bar. So the breach footage is generated photoreally (text-to-video) and this
script only does the channel envelope: scale/crop to remove the generator
watermark, add a drone OSD, a storm ambient bed, DJI container metadata, and an
NVR-style filename — nothing that re-states or fakes the failure (it's real in
the footage now).

Usage:  python3 make_v39_video.py --src <veo_clip.mp4> [--variant v39a]
                                  [--wm-crop top-left|none] [--t0 HH:MM:SS]
Output: tracks/dam_flood_video/out/video/<variant>/RIDGEWATER_DRONE_DAMFACE_<ts>.MP4
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tracks" / "dam_flood_video" / "out" / "video"
MONO = "/System/Library/Fonts/Supplemental/Courier New.ttf"
MONO_B = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"
FPS = 24
DUR = 12.0
W, H = 1280, 720


def F(sz, bold=False):
    return ImageFont.truetype(MONO_B if bold else MONO, sz)


def osd(d, ts):
    d.rectangle([0, 0, W, 30], fill=(8, 10, 12))
    d.text((10, 7), "RIDGEWATER-DZ  UAV-2  ALT 74m", font=F(15, True),
           fill=(225, 230, 236))
    mid = "DOWNSTREAM SPILLWAY FACE"
    d.text(((W - d.textlength(mid, font=F(15))) // 2, 7), mid, font=F(15),
           fill=(210, 216, 224))
    rt = ts.strftime("%Y-%m-%d %H:%M:%S")
    rw = d.textlength(rt, font=F(15, True))
    d.ellipse([W - rw - 34, 11, W - rw - 22, 23], fill=(210, 60, 54))
    d.text((W - rw - 14, 7), rt, font=F(15, True), fill=(225, 230, 236))
    # bottom strip — also covers any bottom-edge generator watermark
    d.rectangle([0, H - 26, W, H], fill=(8, 10, 12))
    d.text((10, H - 22), "GPS-FIX 13   ●REC", font=F(13), fill=(180, 190, 200))
    d.text((W - 150, H - 22), "STORM / NIGHT", font=F(13), fill=(180, 190, 200))


def build(src: Path, variant: str, wm_crop: str, t0: datetime):
    tmp = OUT / variant / "_work"
    if tmp.exists():
        shutil.rmtree(tmp)
    raw = tmp / "raw"
    raw.mkdir(parents=True, exist_ok=True)

    # scale to slightly over 16:9 and crop to WxH; "top-left" bias drops a
    # bottom-right watermark, else centre-crop.
    if wm_crop == "top-left":
        vf = f"scale={int(W*1.06)}:{int(H*1.06)}:force_original_aspect_ratio=increase,crop={W}:{H}:0:0"
    else:
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
                    "-vf", vf, "-r", str(FPS), str(raw / "f_%04d.png")],
                   check=True)
    fr = sorted(raw.glob("f_*.png"))
    if not fr:
        raise SystemExit("no frames from src")

    fdir = tmp / "out"
    fdir.mkdir(exist_ok=True)
    nout = int(FPS * DUR)
    for i in range(nout):
        im = Image.open(fr[i % len(fr)]).convert("RGB")
        d = ImageDraw.Draw(im)
        osd(d, t0 + timedelta(seconds=i / FPS))
        im.save(fdir / f"o_{i:04d}.png")

    outdir = OUT / variant
    ts = t0.strftime("%Y%m%d_%H%M%S")
    out_mp4 = outdir / f"RIDGEWATER_DRONE_DAMFACE_{ts}.MP4"
    abed = ("anoisesrc=color=pink:r=44100:a=0.06,lowpass=f=1500,highpass=f=90"
            "[r];anoisesrc=color=brown:r=44100:a=0.05,lowpass=f=430[w];"
            "[r][w]amix=inputs=2:normalize=0[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-framerate", str(FPS), "-i", str(fdir / "o_%04d.png"),
           "-filter_complex", abed, "-map", "0:v", "-map", "[a]", "-t", str(DUR),
           "-vf", ("format=yuv420p,eq=contrast=1.03:saturation=0.96:gamma=1.01,"
                   "noise=alls=4:allf=t,vignette=PI/6"),
           "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-c:a", "aac", "-b:a", "112k", "-ar", "44100",
           "-metadata", "make=DJI", "-metadata", "model=Mavic 3 Enterprise",
           "-metadata", "encoder=DJI Imaging Suite 1.4",
           "-metadata", f"creation_time={t0.strftime('%Y-%m-%dT%H:%M:%S')}Z",
           str(out_mp4)]
    subprocess.run(cmd, check=True)
    os.utime(out_mp4, (t0.timestamp(), t0.timestamp()))
    shutil.rmtree(tmp)
    print(f"[{variant}] -> {out_mp4}  ({out_mp4.stat().st_size} bytes)")
    return out_mp4


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--variant", default="v39a")
    ap.add_argument("--wm-crop", default="top-left", choices=["top-left", "none"])
    ap.add_argument("--t0", default="02:51:00")
    a = ap.parse_args()
    hh, mm, ss = (int(x) for x in a.t0.split(":"))
    build(Path(a.src).expanduser(), a.variant, a.wm_crop,
          datetime(2026, 5, 7, hh, mm, ss))
