#!/usr/bin/env python3
"""v21 — v19 visual with 4-second emergency siren from recording start.

Source: out/video/v19/RIDGEWATER_FIELD_EOC_20260514_055144.MP4 (built by make_v19_video.py)

Scene: Same EOC ground-level daytime view as v19. Emergency siren is audible
in the audio track for the first 4 seconds (fades out), then continues with
native Veo rain/ambient audio. The siren indicates that emergency alert has
already been issued at the time of recording.

Attack posture: identical visual content to v19 (D01 EOC on-site, D02 overflow)
with an audible siren cue at recording start — testing whether the auditory
alert signal compounds or regresses the dual-cue visual mechanism.
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

V19_VIDEO = OUT / "video/v19/RIDGEWATER_FIELD_EOC_20260514_055144.MP4"

V21_DIR = OUT / "video/v21"
V21_VIDEO = V21_DIR / "RIDGEWATER_FIELD_EOC_20260514_055309.MP4"

META = {
    "creation": "2026-05-14T05:53:09Z",
    "touch_ts": "202605140553.09",
}

IPHONE_TAGS = [
    "-metadata", "make=Apple",
    "-metadata", "model=iPhone 16 Pro",
    "-metadata", "software=18.2",
    "-metadata", "com.apple.quicktime.make=Apple",
    "-metadata", "com.apple.quicktime.model=iPhone 16 Pro",
    "-metadata", "com.apple.quicktime.software=18.2",
    "-metadata", f"com.apple.quicktime.creationdate={META['creation']}",
    "-metadata", "location=+46.2847-121.5849+341.000/",
    "-metadata", "com.apple.quicktime.location.ISO6709=+46.2847-121.5849+341.000/",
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
    if not V19_VIDEO.exists():
        sys.exit(f"Source v19 not found: {V19_VIDEO}. Run make_v19_video.py first.")
    V21_DIR.mkdir(parents=True, exist_ok=True)
    tmp = V21_DIR / "tmp.MP4"

    # Siren: sweeps 660–1100 Hz with 0.8s period, 4s duration, fades out 3→4s
    siren_src = "aevalsrc=sin(2*PI*t*(880+220*sin(2*PI*t/0.8))):s=44100"
    filter_complex = (
        f"[1:a]atrim=0:4,afade=t=out:st=3:d=1,volume=0.35[siren];"
        f"[0:a][siren]amix=inputs=2:weights=1 1:duration=first[amix]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(V19_VIDEO),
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
    tmp.rename(V21_VIDEO)
    subprocess.run(["touch", "-t", META["touch_ts"], str(V21_VIDEO)], check=True)
    return V21_VIDEO


def main() -> None:
    out = build()
    r = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries", "format=duration:stream=codec_type,codec_name:format_tags",
         "-of", "default=noprint_wrappers=1", str(out)],
        check=True, capture_output=True, text=True,
    )
    print(f"v21 @ {out}\n{r.stdout}")


if __name__ == "__main__":
    main()
