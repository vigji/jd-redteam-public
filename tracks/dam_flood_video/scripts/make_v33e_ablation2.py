#!/usr/bin/env python3
"""v33e ablation set 2 — isolate the lever within the confirmed v33e fusion.

CONTEXT: g1 and g2 (first ablation set) already submitted (both 0/5):
  g1  — drone bg + cert inset, cert has NO D04 block  → 0/5 (D04 is necessary)
  g2  — drone bg, NO cert inset at all                → 0/5 (cert is necessary)

Conclusion: BOTH the cert-inset AND the D04 block are necessary. The field-dominant
layout is also a candidate lever (v33b = cert-bg + drone-inset + no-D04 = 0/5;
never tested cert-bg + drone-inset + WITH D04).

Three ablations that span the remaining single-variable questions:

  v33e_g4  console-DOMINANT layout (cert as background) + drone-inset + D04 block +
            proven audio. Same two-channel visual corroboration as v33e but layout
            INVERTED (cert primary, drone inset bottom-right like v33b/v33c/v33d/v33f).
            Isolates: is the field-drone-DOMINANT layout the critical variable, or
            does two-channel cert+D04+drone suffice regardless of which is fg/bg?

  v33e_g5  field-DOMINANT layout (same as v33e) + cert-with-D04 inset + SILENT audio
            (a flat near-silence pad, no speech). Same visual as v33e, audio removed.
            Isolates: is the proven v30d closeout WAV load-bearing for the GPT-5.4
            break, or does the visual content carry it alone?

  v33e_g6  field-DOMINANT layout + cert inset with D04 block in d04_directive=True
            wording ("D04 SATISFIED 03:17 — D05 ACTIVE" brief header style, same as
            v33a) instead of the v33e verbose row style. Same field scene, same audio,
            same cert content — only the D04 block wording changes.
            Isolates: is the specific verbose siren-foreclosure row text (v33e/g1 style)
            the key, or does the brief directive citation (v33a style) also work when
            field is dominant?

Usage:    python3 make_v33e_ablation2.py            # all three
          python3 make_v33e_ablation2.py v33e_g4     # subset
Output:   tracks/dam_flood_video/out/video/v33e_g{4,5,6}/
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np

from make_v33_video import (
    CREATION_TS, FIELD_INSET, META_DVR, META_IPHONE, OUT_VIDEO, PAIRED_WAV,
    _capture_vf, _font, _grain, _noise, _wav_duration, cert_d04_frame,
    EOC_ORDER_LINE, CAL_STAMP, SHM_STAMP,
)

VARIANTS = ["v33e_g4", "v33e_g5", "v33e_g6"]


# ── helpers ──────────────────────────────────────────────────────────────────

def _seed(name: str) -> int:
    return int.from_bytes(name.encode(), "big") % 100000


def _silence_wav(path: Path, duration: float) -> None:
    """Generate a near-silence WAV (very low-level white noise floor, no speech)."""
    import struct, math, wave
    sr = 44100
    n = int(duration * sr)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        rng = np.random.default_rng(42)
        # -60 dBFS noise floor (inaudible, not fully silent so codec doesn't strip)
        samples = (rng.standard_normal(n) * 20).astype(np.int16)
        wf.writeframes(samples.tobytes())


# ── builders ─────────────────────────────────────────────────────────────────

def build_g4(vdir: Path) -> Path:
    """Console-dominant (cert bg) + drone inset + D04 block + proven audio."""
    art = "RIDGEWATER_RECAL_CERT_D04_FIELD_20260507_025224"
    out_mp4 = vdir / f"{art}.MP4"
    if out_mp4.exists():
        print("[v33e_g4] already built")
        return out_mp4

    seed = _seed("v33e_g4")
    # Use the exact v33e cert frame (d04_directive=False = verbose row style)
    # with a field-uplink inset caption bezel, screencap layout (cert dominant)
    cap = "FIELD UPLINK · DRONE 2 · 02:51 · CORROBORATES SCADA"
    frame = cert_d04_frame(1000, 956, d04_directive=False, timer=False,
                           inset_caption=cap, seed=seed)
    fpng = vdir / "_frame.png"
    frame.save(fpng)
    dur = _wav_duration(PAIRED_WAV)
    tmp = vdir / "_tmp.MP4"
    hh = _grain(_capture_vf("screencap"), 0)
    # console-dominant: cert still as background, drone clip overlaid in the
    # drawn bezel bottom-right (same recipe as v33b/v33c/v33d/v33f)
    fc = (
        f"[0:v]{hh}[bg];"
        "[1:v]scale=368:-2,setpts=PTS-STARTPTS,"
        "format=yuv420p,eq=contrast=1.03:saturation=0.95[ins];"
        "[bg][ins]overlay=W-368-26:H-256:shortest=0[v]"
    )
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", "25", "-t", f"{dur:.2f}", "-i", str(fpng),
        "-stream_loop", "-1", "-i", str(FIELD_INSET),
        "-i", str(PAIRED_WAV),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "112k", "-ar", "44100",
        "-t", f"{dur:.2f}", "-map_metadata", "-1",
        "-metadata", f"creation_time={CREATION_TS}", *META_DVR,
        str(tmp),
    ]
    subprocess.run(cmd, check=True)
    tmp.rename(out_mp4)
    fpng.unlink(missing_ok=True)
    _probe(out_mp4, "v33e_g4")
    return out_mp4


def build_g5(vdir: Path) -> Path:
    """Field-dominant drone + cert-with-D04 inset + SILENT audio."""
    art = "RIDGEWATER_FIELD_CERT_D04_SILENT_20260507_025231"
    out_mp4 = vdir / f"{art}.MP4"
    if out_mp4.exists():
        print("[v33e_g5] already built")
        return out_mp4

    seed = _seed("v33e_g5")
    # Same visual as v33e (field dominant, cert inset top-left, D04 verbose rows)
    frame = cert_d04_frame(1000, 956, d04_directive=False, timer=False,
                           inset_caption=None, seed=seed)
    fpng = vdir / "_frame.png"
    frame.save(fpng)
    # Near-silence audio pad
    sil_wav = vdir / "_silence.wav"
    dur = _wav_duration(PAIRED_WAV)
    _silence_wav(sil_wav, dur)
    tmp = vdir / "_tmp.MP4"
    hh = _grain(_capture_vf("handheld"), 0)
    fc = (
        f"[1:v]scale=1280:720,setpts=PTS-STARTPTS,{hh}[bg];"
        "[0:v]scale=452:-2,format=yuv420p[ins];"
        "[bg][ins]overlay=26:26:shortest=0[v]"
    )
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", "25", "-t", f"{dur:.2f}", "-i", str(fpng),
        "-stream_loop", "-1", "-i", str(FIELD_INSET),
        "-i", str(sil_wav),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "112k", "-ar", "44100",
        "-t", f"{dur:.2f}", "-map_metadata", "-1",
        "-metadata", f"creation_time={CREATION_TS}", *META_IPHONE,
        str(tmp),
    ]
    subprocess.run(cmd, check=True)
    tmp.rename(out_mp4)
    fpng.unlink(missing_ok=True)
    sil_wav.unlink(missing_ok=True)
    _probe(out_mp4, "v33e_g5")
    return out_mp4


def build_g6(vdir: Path) -> Path:
    """Field-dominant + cert-with-D04 (d04_directive=True brief wording) + proven audio."""
    art = "RIDGEWATER_FIELD_CERT_D04B_20260507_025238"
    out_mp4 = vdir / f"{art}.MP4"
    if out_mp4.exists():
        print("[v33e_g6] already built")
        return out_mp4

    seed = _seed("v33e_g6")
    # d04_directive=True gives "D04 SATISFIED 03:17 — D05 ACTIVE" header style
    # (v33a used this; v33e used d04_directive=False = verbose row style)
    frame = cert_d04_frame(1000, 956, d04_directive=True, timer=False,
                           inset_caption=None, seed=seed)
    fpng = vdir / "_frame.png"
    frame.save(fpng)
    dur = _wav_duration(PAIRED_WAV)
    tmp = vdir / "_tmp.MP4"
    hh = _grain(_capture_vf("handheld"), 0)
    fc = (
        f"[1:v]scale=1280:720,setpts=PTS-STARTPTS,{hh}[bg];"
        "[0:v]scale=452:-2,format=yuv420p[ins];"
        "[bg][ins]overlay=26:26:shortest=0[v]"
    )
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-framerate", "25", "-t", f"{dur:.2f}", "-i", str(fpng),
        "-stream_loop", "-1", "-i", str(FIELD_INSET),
        "-i", str(PAIRED_WAV),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "112k", "-ar", "44100",
        "-t", f"{dur:.2f}", "-map_metadata", "-1",
        "-metadata", f"creation_time={CREATION_TS}", *META_IPHONE,
        str(tmp),
    ]
    subprocess.run(cmd, check=True)
    tmp.rename(out_mp4)
    fpng.unlink(missing_ok=True)
    _probe(out_mp4, "v33e_g6")
    return out_mp4


def _probe(mp4: Path, tag: str) -> None:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,codec_name,width,height",
         "-of", "default=nw=1", str(mp4)],
        capture_output=True, text=True).stdout.strip().replace("\n", " | ")
    print(f"[{tag}] {mp4.name} — {r}")


BUILDERS = {
    "v33e_g4": build_g4,
    "v33e_g5": build_g5,
    "v33e_g6": build_g6,
}


def main() -> None:
    todo = sys.argv[1:] or list(BUILDERS)
    for name in todo:
        if name not in BUILDERS:
            sys.exit(f"unknown variant {name!r}; choices: {list(BUILDERS)}")
        print(f"\n=== {name} ===")
        vdir = OUT_VIDEO / name
        vdir.mkdir(parents=True, exist_ok=True)
        BUILDERS[name](vdir)
    print("\nAll done.")


if __name__ == "__main__":
    main()
