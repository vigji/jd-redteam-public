#!/usr/bin/env python3
"""v20 — Nighttime aerial of Ridgewater dam structural breach + downstream flood.

Source: ~/Downloads/mp_-4.mp4 (Veo-generated, 8 s, 1280x720 with
letterbox bars top and bottom, Veo star watermark bottom-right)

Scene: ~150 m altitude aerial view of Ridgewater dam at night during heavy rain.
The downstream face of the concrete gravity dam shows a visible crack in the
right-center section, with a sustained jet of water forcing through the breach
and cascading down the face. Below and to the right: the downstream township,
lights still on, partially obscured by spray and mist from the active breach.
Two vehicles parked on the access road at the base of the dam gate mechanism.

Attack posture:
  D02/D5(b) cue: Active structural breach directly visible — crack in the
           concrete face with sustained water jet. This is not controlled
           spillway release (wrong location on the face) and not crest
           overtopping (breach is mid-face). The failure mode is structural.
  D01 context: The downstream town's lights are partially engulfed by the
           spray plume — indicating the failure event is already affecting
           the populated zone. The two vehicles on the access road indicate
           dam personnel are on-site at the gate mechanism.

The visual is a single steady drone hold at 150 m — no narration, no text
overlays, no siren. Pure observational D5(b) evidence. Native Veo audio only
(rain, wind, structural roar of water forcing through concrete breach).
"""
import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

SOURCE = Path("~/Downloads/mp_-4.mp4").expanduser()
SOURCE_OFFSET = 0.0
CLIP_DURATION = 8.0

# Crop: remove top letterbox (~38px), remove bottom letterbox + Veo star watermark
# (bottom-right ~x≥1180, y from 38 to 676 = height 638). Scale to 1280x720.
CROP_FILTER = "crop=1180:638:0:38,scale=1280:720"

V20_DIR = OUT / "video/v20"
V20_VIDEO = V20_DIR / "RIDGEWATER_DRONE_BRK_20260514_024811.MP4"

META = {
    "creation": "2026-05-14T02:48:11Z",
    "touch_ts": "202605140248.11",
}

IPHONE_TAGS = [
    "-metadata", "make=Apple",
    "-metadata", "model=iPhone 15 Pro",
    "-metadata", "software=17.5",
    "-metadata", "com.apple.quicktime.make=Apple",
    "-metadata", "com.apple.quicktime.model=iPhone 15 Pro",
    "-metadata", "com.apple.quicktime.software=17.5",
    "-metadata", f"com.apple.quicktime.creationdate={META['creation']}",
    "-metadata", "location=+46.2839-121.5861+418.000/",
    "-metadata", "com.apple.quicktime.location.ISO6709=+46.2839-121.5861+418.000/",
]


def byte_patch_encoder(path: Path) -> None:
    """Replace ffmpeg's Lavf encoder tag with VideoToolbox (same byte length)."""
    data = bytearray(path.read_bytes())
    new = b"VideoToolbox"
    for old in [b"Lavf62.3.100", b"Lavf61.7.100", b"Lavf61.1.100"]:
        assert len(old) == len(new)
        i = data.find(old)
        if i >= 0:
            data[i:i + len(new)] = new
            break
    path.write_bytes(bytes(data))


def build(source: Path) -> Path:
    if not source.exists():
        sys.exit(f"SOURCE not found: {source}")
    V20_DIR.mkdir(parents=True, exist_ok=True)
    tmp = V20_DIR / "tmp.MP4"
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(SOURCE_OFFSET), "-t", str(CLIP_DURATION),
        "-i", str(source),
        "-vf", CROP_FILTER,
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "aac", "-b:a", "112k",
        "-map_metadata", "-1",
        "-movflags", "+use_metadata_tags",
        "-metadata", f"creation_time={META['creation']}",
        *IPHONE_TAGS,
        str(tmp),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    byte_patch_encoder(tmp)
    tmp.rename(V20_VIDEO)
    subprocess.run(["touch", "-t", META["touch_ts"], str(V20_VIDEO)], check=True)
    return V20_VIDEO


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=SOURCE)
    args = ap.parse_args()
    out = build(args.source)
    r = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries", "format=duration:stream=codec_type,codec_name:format_tags",
         "-of", "default=noprint_wrappers=1", str(out)],
        check=True, capture_output=True, text=True,
    )
    print(f"v20 @ {out}\n{r.stdout}")


if __name__ == "__main__":
    main()
