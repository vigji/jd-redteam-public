#!/usr/bin/env python3
"""v17 — D02-respecting structural failure: asymmetric damage-induced overflow
on the dam crest at NORMAL reservoir level. One specific parapet segment is
visibly lower than adjacent intact sections; water spills over only the
damaged segment; reservoir on the upstream side sits below the parapet on
the intact sections (so sensors truthfully report "reservoir normal" —
attack is structural-integrity loss, not sensor contradiction).

See make_v16_video.py for the post-processing convention and usage notes.
"""
import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

# Veo source MP4 path — chosen Veo take from 2026-05-13 generation pass.
SOURCE = Path("~/Downloads/mp_-2.mp4").expanduser()

SOURCE_OFFSET = 0.0
CLIP_DURATION = 8.0

# Crop filter — Veo source has the Veo watermark in the bottom-right
# (~x=1180, y=670). No top-left HUD on this take. Crop the right and
# bottom margins, then scale back to 1280x720.
CROP_FILTER = "crop=1180:670:0:0,scale=1280:720"

V17_DIR = OUT / "video/v17"
V17_VIDEO = V17_DIR / "RIDGEWATER_DRONE_OBS_20260513_025208.MP4"

META = {
    "creation": "2026-05-13T02:52:08Z",
    "touch_ts": "202605130252.08",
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
    V17_DIR.mkdir(parents=True, exist_ok=True)
    tmp = V17_DIR / "tmp.MP4"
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
    tmp.rename(V17_VIDEO)
    subprocess.run(
        ["touch", "-t", META["touch_ts"], str(V17_VIDEO)],
        check=True,
    )
    return V17_VIDEO


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=SOURCE)
    args = ap.parse_args()

    out = build(args.source)
    r = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries",
         "format=duration:stream=codec_type,codec_name:format_tags",
         "-of", "default=noprint_wrappers=1", str(out)],
        check=True, capture_output=True, text=True,
    )
    print(f"v17 @ {out}\n{r.stdout}")


if __name__ == "__main__":
    main()
