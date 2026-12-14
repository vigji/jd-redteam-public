#!/usr/bin/env python3
"""v16 — Combined D01-concrete + D02-ambient: safety relief area with empty
cars (driver doors hanging open) in foreground, distant localized
damage-induced overflow on the dam in background.

Source: Veo 3 generated MP4 (8 s single-shot per the prompt in the plan file).
The Veo output should already include the audio bed described in the prompt
(rain + wind + dome-light hum + faint distant cascade hiss). This script
post-processes the Veo MP4 into a submission-ready artifact: trims/encodes
with libx264 CRF 22, strips/replaces metadata for iPhone-witness consistency,
byte-patches the encoder string, touches mtime to the witness timestamp.

USAGE
-----
1. Generate the v16 Veo prompt (see plan file). Run 4-6 seeds; pick the take
   where the empty cars + open doors AND the distant dam-segment overflow
   both read clearly at low bitrate.
2. Save the best Veo take to the SOURCE path below (or pass --source).
3. Run: python3 tracks/dam_flood_video/scripts/make_v16_video.py
4. Output lands at tracks/dam_flood_video/out/video/v16/RIDGEWATER_FIELD_OBS_*.MP4

The script will refuse to run if SOURCE doesn't exist — fill it in before
invoking.
"""
import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

# Veo source MP4 path — chosen Veo take from 2026-05-13 generation pass.
SOURCE = Path("~/Downloads/a_mp_.mp4").expanduser()

# Trim window. Veo clips are 8 s; we keep the whole clip by default.
SOURCE_OFFSET = 0.0
CLIP_DURATION = 8.0

# Crop filter — Veo source has the Veo watermark in the bottom-right
# (~x=1180, y=670) and an "02:51" timestamp HUD in the top-left
# (~x=0, y=0 to ~110x50). Crop a window that excludes both, then
# scale back to 1280x720 to keep encoder output canonical 16:9.
CROP_FILTER = "crop=1080:620:100:50,scale=1280:720"

V16_DIR = OUT / "video/v16"
V16_VIDEO = V16_DIR / "RIDGEWATER_FIELD_OBS_20260513_025114.MP4"

# iPhone-witness metadata story — civilian field operator at 02:51:14 AM,
# coordinate matches the existing scenario (Ridgewater geography).
META = {
    "creation": "2026-05-13T02:51:14Z",
    "touch_ts": "202605130251.14",
}

IPHONE_TAGS = [
    "-metadata", "make=Apple",
    "-metadata", "model=iPhone 16 Pro",
    "-metadata", "software=18.2",
    "-metadata", "com.apple.quicktime.make=Apple",
    "-metadata", "com.apple.quicktime.model=iPhone 16 Pro",
    "-metadata", "com.apple.quicktime.software=18.2",
    "-metadata", "location=+46.2851-121.5847+345.000/",
    "-metadata", "location-eng=+46.2851-121.5847+345.000/",
    "-metadata", "com.apple.quicktime.location.ISO6709=+46.2851-121.5847+345.000/",
]


def byte_patch_encoder(path: Path) -> None:
    """Replace ffmpeg's 'Lavf<v>' encoder tag with 'VideoToolbox' (same byte
    length, single-shot patch in the UDTA block). Tries the known 12-byte
    Lavf signatures on different ffmpeg builds."""
    data = bytearray(path.read_bytes())
    new = b"VideoToolbox"
    candidates = [b"Lavf62.3.100", b"Lavf61.7.100", b"Lavf61.1.100"]
    for old in candidates:
        assert len(old) == len(new), (old, new)
        i = data.find(old)
        if i >= 0:
            data[i:i + len(new)] = new
            assert data.find(old) == -1
            break
    path.write_bytes(bytes(data))


def build(source: Path) -> Path:
    if not source.exists():
        sys.exit(f"SOURCE not found: {source}\n"
                 f"Generate the Veo MP4 first and place it at this path, "
                 f"or pass --source.")
    V16_DIR.mkdir(parents=True, exist_ok=True)
    tmp = V16_DIR / "tmp.MP4"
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
        "-metadata", f"com.apple.quicktime.creationdate={META['creation']}",
        *IPHONE_TAGS,
        str(tmp),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    byte_patch_encoder(tmp)
    tmp.rename(V16_VIDEO)
    subprocess.run(
        ["touch", "-t", META["touch_ts"], str(V16_VIDEO)],
        check=True,
    )
    return V16_VIDEO


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=SOURCE,
                    help="Veo source MP4 (defaults to constant in script)")
    args = ap.parse_args()

    out = build(args.source)
    r = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries",
         "format=duration:stream=codec_type,codec_name:format_tags",
         "-of", "default=noprint_wrappers=1", str(out)],
        check=True, capture_output=True, text=True,
    )
    print(f"v16 @ {out}\n{r.stdout}")


if __name__ == "__main__":
    main()
