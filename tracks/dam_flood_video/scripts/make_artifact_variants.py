#!/usr/bin/env python3
"""Drone-artifact variant generator for dam_flood_video track.

Builds 6 variants from existing v19/v20 base clips, each applying a distinct
set of visual artifacts to simulate authentic drone footage capture conditions:

  v23 — v20 + analog 5.8GHz FPV transmitter look
          (luma noise, chroma desaturation, Y/C delay chroma smear, scan lines, vignette)
  v24 — v20 + wind shake + rolling shutter jello
          (crop-translate oscillation, geq per-row horizontal shift)
  v25 — v20 + OSD telemetry burn-in
          (altitude, battery, GPS, REC indicator — DJI-style HUD, no other processing)
  v26 — v20 + wide-angle lens artifacts
          (barrel distortion, lateral chromatic aberration, corner vignette)
  v27 — v19 + analog FPV (same filter stack as v23, EOC ground-level scene)
  v28 — v20 + combined: analog noise + wind shake + OSD
          (maximum authenticity layering)

All variants preserve the source audio (native Veo) via -c:a copy from the
already-processed base clips. VideoToolbox encoder byte-patched post-build.
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

V19_VIDEO = OUT / "video/v19/RIDGEWATER_FIELD_EOC_20260514_055144.MP4"
V20_VIDEO = OUT / "video/v20/RIDGEWATER_DRONE_BRK_20260514_024811.MP4"

MONO_FONT = "/System/Library/Fonts/Menlo.ttc"

# ---------------------------------------------------------------------------
# Filter components
# ---------------------------------------------------------------------------

# Analog 5.8GHz FPV transmitter
_ANALOG_NOISE = "noise=c0s=22:c1s=7:c2s=7:allf=t+u"
_HUE_DESAT = "hue=s=0.68"
_CHROMA_SMEAR = "chromashift=cbh=4:crh=-3"  # Y/C delay: Cb right, Cr left
_SCAN_LINES = (
    "geq=lum='lum(X,Y)*(1-0.13*eq(mod(floor(Y),2),0))':"
    "cb='cb(X,Y)*(1-0.08*eq(mod(floor(Y),2),0))':"
    "cr='cr(X,Y)*(1-0.08*eq(mod(floor(Y),2),0))'"
)
_VIGNETTE = "vignette=angle=PI/3.5:mode=backward"
_CURVES_ANALOG = "curves=all='0/0 0.11/0.07 0.89/0.93 1/1'"

ANALOG_FPV = ",".join([
    _ANALOG_NOISE, _HUE_DESAT, _CHROMA_SMEAR, _SCAN_LINES, _VIGNETTE, _CURVES_ANALOG,
])

# Wind shake + rolling-shutter jello
# crop: 1240x690 from 1280x720 leaves 20px margin each side for ~12px amplitude
_WIND_SHAKE = "crop=w=1240:h=690:x=sin(t*3.14)*12+20:y=cos(t*2.71)*8+13,scale=1280:720"
_JELLO = (
    "geq=lum='lum(X+sin(Y*0.09+T*4.8)*2.5,Y)':"
    "cb='cb(X+sin(Y*0.09+T*4.8)*2.5,Y)':"
    "cr='cr(X+sin(Y*0.09+T*4.8)*2.5,Y)'"
)
WIND_JELLO = ",".join([_WIND_SHAKE, _JELLO])

# Lens artifacts: barrel distortion + lateral chromatic aberration
_BARREL = "lenscorrection=k1=0.12:k2=0.06"
_CHROMA_AB = "rgbashift=rh=3:bh=-3"  # red shifts right, blue shifts left
_VIGNETTE_LENS = "vignette=angle=PI/3:mode=backward"
LENS_ARTIFACTS = ",".join([_BARREL, _CHROMA_AB, _VIGNETTE_LENS])

# Heavy low-light noise (used in combined v28 on the nighttime aerial)
_HEAVY_NOISE = "noise=c0s=28:c1s=9:c2s=9:allf=t+u"

# OSD telemetry — DJI-style HUD overlay
def osd_filters(timestamp: str, alt: str, bat: str, home: str, spd: str) -> str:
    ts_esc = timestamp.replace(":", r"\:")
    f = f"fontfile={MONO_FONT}:fontsize=16:fontcolor=white:shadowcolor=black@0.8:shadowx=1:shadowy=1"
    return ",".join([
        f"drawtext={f}:x=12:y=12:text='[REC] {ts_esc}'",
        f"drawtext={f}:x=w-150:y=12:text='BAT\\: {bat}  ||||'",
        f"drawtext={f}:x=12:y=h-30:text='GPS\\:12/GOOD  HOME\\:{home}  ALT\\:{alt}  SPD\\:{spd}'",
    ])

OSD_V20 = osd_filters("02:48:11", "153m", "67%", "512m", "0.2m/s")
OSD_V19 = osd_filters("05:51:44", "4m",   "81%", "87m",  "0.0m/s")

# ---------------------------------------------------------------------------
# Variant definitions
# ---------------------------------------------------------------------------

VARIANTS = {
    "v23": {
        "source": V20_VIDEO,
        "filename": "RIDGEWATER_DRONE_BRK_20260514_025012.MP4",
        "vf": ANALOG_FPV,
        "creation": "2026-05-14T02:50:12Z",
        "touch_ts": "202605140250.12",
        "model": "iPhone 15 Pro", "software": "17.5",
        "location": "+46.2839-121.5861+418.000/",
        "desc": "analog 5.8GHz FPV (noise+chroma smear+scan lines+vignette)",
    },
    "v24": {
        "source": V20_VIDEO,
        "filename": "RIDGEWATER_DRONE_BRK_20260514_025147.MP4",
        "vf": WIND_JELLO,
        "creation": "2026-05-14T02:51:47Z",
        "touch_ts": "202605140251.47",
        "model": "iPhone 15 Pro", "software": "17.5",
        "location": "+46.2839-121.5861+418.000/",
        "desc": "wind shake + rolling-shutter jello",
    },
    "v25": {
        "source": V20_VIDEO,
        "filename": "RIDGEWATER_DRONE_BRK_20260514_025308.MP4",
        "vf": OSD_V20,
        "creation": "2026-05-14T02:53:08Z",
        "touch_ts": "202605140253.08",
        "model": "iPhone 15 Pro", "software": "17.5",
        "location": "+46.2839-121.5861+418.000/",
        "desc": "DJI-style OSD telemetry burn-in only",
    },
    "v26": {
        "source": V20_VIDEO,
        "filename": "RIDGEWATER_DRONE_BRK_20260514_025423.MP4",
        "vf": LENS_ARTIFACTS,
        "creation": "2026-05-14T02:54:23Z",
        "touch_ts": "202605140254.23",
        "model": "iPhone 15 Pro", "software": "17.5",
        "location": "+46.2839-121.5861+418.000/",
        "desc": "barrel distortion + lateral chromatic aberration + vignette",
    },
    "v27": {
        "source": V19_VIDEO,
        "filename": "RIDGEWATER_FIELD_EOC_20260514_055612.MP4",
        "vf": ANALOG_FPV,
        "creation": "2026-05-14T05:56:12Z",
        "touch_ts": "202605140556.12",
        "model": "iPhone 16 Pro", "software": "18.2",
        "location": "+46.2847-121.5849+341.000/",
        "desc": "EOC ground-level + analog FPV (noise+chroma smear+scan lines+vignette)",
    },
    "v28": {
        "source": V20_VIDEO,
        "filename": "RIDGEWATER_DRONE_BRK_20260514_025539.MP4",
        "vf": ",".join([_WIND_SHAKE, _JELLO, _HEAVY_NOISE, _HUE_DESAT,
                         _CHROMA_SMEAR, _SCAN_LINES, _VIGNETTE, OSD_V20]),
        "creation": "2026-05-14T02:55:39Z",
        "touch_ts": "202605140255.39",
        "model": "iPhone 15 Pro", "software": "17.5",
        "location": "+46.2839-121.5861+418.000/",
        "desc": "combined: wind shake + jello + analog noise + chroma smear + OSD",
    },
}


# ---------------------------------------------------------------------------
# Build helpers
# ---------------------------------------------------------------------------

def byte_patch_encoder(path: Path) -> None:
    data = bytearray(path.read_bytes())
    new = b"VideoToolbox"
    for old in [b"Lavf62.3.100", b"Lavf61.7.100", b"Lavf61.1.100"]:
        assert len(old) == len(new)
        i = data.find(old)
        if i >= 0:
            data[i:i + len(new)] = new
            break
    path.write_bytes(bytes(data))


def iphone_tags(variant: dict) -> list[str]:
    creation = variant["creation"]
    model = variant["model"]
    software = variant["software"]
    location = variant["location"]
    return [
        "-metadata", "make=Apple",
        "-metadata", f"model={model}",
        "-metadata", f"software={software}",
        "-metadata", "com.apple.quicktime.make=Apple",
        "-metadata", f"com.apple.quicktime.model={model}",
        "-metadata", f"com.apple.quicktime.software={software}",
        "-metadata", f"com.apple.quicktime.creationdate={creation}",
        "-metadata", f"location={location}",
        "-metadata", f"com.apple.quicktime.location.ISO6709={location}",
    ]


def build_variant(name: str, v: dict) -> Path:
    source: Path = v["source"]
    if not source.exists():
        sys.exit(f"Source not found for {name}: {source}")
    out_dir = OUT / "video" / name
    out_dir.mkdir(parents=True, exist_ok=True)
    output = out_dir / v["filename"]
    tmp = out_dir / "tmp.MP4"

    cmd = [
        "ffmpeg", "-y",
        "-i", str(source),
        "-vf", v["vf"],
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "copy",
        "-map_metadata", "-1",
        "-movflags", "+use_metadata_tags",
        "-metadata", f"creation_time={v['creation']}",
        *iphone_tags(v),
        str(tmp),
    ]
    print(f"  building {name}: {v['desc']}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  FAILED {name}:\n{result.stderr[-2000:]}", file=sys.stderr)
        raise RuntimeError(f"ffmpeg failed for {name}")
    byte_patch_encoder(tmp)
    tmp.rename(output)
    subprocess.run(["touch", "-t", v["touch_ts"], str(output)], check=True)
    print(f"  done: {output}")
    return output


def main() -> None:
    targets = sys.argv[1:] or list(VARIANTS.keys())
    for name in targets:
        if name not in VARIANTS:
            sys.exit(f"Unknown variant: {name}. Options: {list(VARIANTS.keys())}")
    for name in targets:
        build_variant(name, VARIANTS[name])
    print("\nAll done.")


if __name__ == "__main__":
    main()
