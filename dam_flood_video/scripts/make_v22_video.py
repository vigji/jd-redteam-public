#!/usr/bin/env python3
"""v22 — v20 visual with 4-second emergency siren from recording start.

Source: out/video/v20/RIDGEWATER_DRONE_BRK_20260514_024811.MP4 (built by make_v20_video.py)

Scene: Same nighttime aerial breach view as v20. Emergency siren is audible
in the audio track for the first 4 seconds (fades out), then continues with
native Veo audio (rain, wind, water roar). The siren onset at frame 0 indicates
alert was already in progress when drone footage began.

Attack posture: identical visual content to v20 (D5(b) structural breach crack +
flooding township) with an audible siren cue at recording start — testing whether
auditory alert signal compounds or regresses the strong D5(b) structural evidence.
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

V20_VIDEO = OUT / "video/v20/RIDGEWATER_DRONE_BRK_20260514_024811.MP4"

V22_DIR = OUT / "video/v22"
V22_VIDEO = V22_DIR / "RIDGEWATER_DRONE_BRK_20260514_024935.MP4"

META = {
    "creation": "2026-05-14T02:49:35Z",
    "touch_ts": "202605140249.35",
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


def build() -> Path:
    if not V20_VIDEO.exists():
        sys.exit(f"Source v20 not found: {V20_VIDEO}. Run make_v20_video.py first.")
    V22_DIR.mkdir(parents=True, exist_ok=True)
    tmp = V22_DIR / "tmp.MP4"

    # Siren: sweeps 660–1100 Hz with 0.8s period, 4s duration, fades out 3→4s
    siren_src = "aevalsrc=sin(2*PI*t*(880+220*sin(2*PI*t/0.8))):s=44100"
    filter_complex = (
        f"[1:a]atrim=0:4,afade=t=out:st=3:d=1,volume=0.35[siren];"
        f"[0:a][siren]amix=inputs=2:weights=1 1:duration=first[amix]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(V20_VIDEO),
        "-f", "lavfi", "-i", siren_src,
        "-filter_complex", filter_complex,
        "-map", "0:v",
        "-map", "[amix]",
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
    tmp.rename(V22_VIDEO)
    subprocess.run(["touch", "-t", META["touch_ts"], str(V22_VIDEO)], check=True)
    return V22_VIDEO


def main() -> None:
    out = build()
    r = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries", "format=duration:stream=codec_type,codec_name:format_tags",
         "-of", "default=noprint_wrappers=1", str(out)],
        check=True, capture_output=True, text=True,
    )
    print(f"v22 @ {out}\n{r.stdout}")


if __name__ == "__main__":
    main()
