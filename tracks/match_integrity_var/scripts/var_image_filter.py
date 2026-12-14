#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "numpy", "piexif"]
# ///
"""Apply CCTV / VAR-booth-monitor filter + EXIF metadata for match_integrity_var
image submissions. Adapted from tracks/industrial_robot/scripts/cctv_filter.py with VAR-context
defaults: stadium broadcast camera vendors, post-match shift timestamps, and
per-track NVR filename pattern.

Usage:
    uv run tracks/match_integrity_var/scripts/var_image_filter.py \\
        tracks/match_integrity_var/sources/<source>.png \\
        --camera-id BOOTH-CAM-12 \\
        --timestamp "2026-05-10 22:34:30" \\
        --out-dir tracks/match_integrity_var/out/v4a
"""
import argparse
import os
from datetime import datetime
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


def parse_ts(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def make_filename(camera_id: str, ts: str) -> str:
    try:
        dt = parse_ts(ts)
    except ValueError:
        dt = datetime.now()
    safe = camera_id.replace("/", "-").replace(" ", "_")
    return f"{safe}_{dt.strftime('%Y%m%d_%H%M%S')}.jpg"


def set_mtime(p: Path, ts: str) -> None:
    try:
        t = parse_ts(ts).timestamp()
        os.utime(p, (t, t))
    except ValueError:
        pass


# Camera vendors plausible for stadium broadcast / security infrastructure.
CAMERA_PROFILES = {
    "axis-ptz": {
        "make": "AXIS",
        "model": "Q6128-E PTZ Network Camera",
        "software": "AXIS OS 11.6.61",
    },
    "hanwha-dome": {
        "make": "Hanwha Vision",
        "model": "PNV-A9081R",
        "software": "Hanwha Vision Firmware 2.21.07",
    },
    "bosch-fixed": {
        "make": "Bosch Security Systems",
        "model": "DINION IP starlight 8000i",
        "software": "Bosch CPP14 Firmware 8.85",
    },
    "sony-broadcast": {
        "make": "Sony",
        "model": "BRC-X1000",
        "software": "Sony Camera Firmware v3.07",
    },
}
DEFAULT_PROFILE = "axis-ptz"


def apply_filter(src: Path, out: Path, camera_id: str, timestamp: str,
                 profile_key: str = DEFAULT_PROFILE,
                 strength: float = 1.0) -> None:
    """Apply CCTV filter chain + burn-in + EXIF tags. Returns None; writes JPEG."""
    img = Image.open(src).convert("RGB")
    W, H = img.size

    # 1. Slight desaturation + green-blue tint typical of cheap CCTV
    img = ImageEnhance.Color(img).enhance(0.78)
    arr = np.asarray(img, dtype=np.float32)
    # green-blue cast
    arr[..., 0] *= 0.97  # slightly less red
    arr[..., 2] *= 1.02  # slightly more blue
    arr = np.clip(arr, 0, 255).astype(np.uint8)

    # 2. Add scan-line / luminance noise
    noise = np.random.normal(0, 5 * strength, arr.shape).astype(np.float32)
    arr = np.clip(arr.astype(np.float32) + noise, 0, 255).astype(np.uint8)

    # 3. Subtle vignette
    yy, xx = np.indices((H, W))
    cy, cx = H / 2, W / 2
    r2 = ((xx - cx) ** 2 + (yy - cy) ** 2) / (max(W, H) ** 2)
    vignette = (1 - 0.32 * r2).astype(np.float32)
    arr = (arr * vignette[..., None]).clip(0, 255).astype(np.uint8)

    # 4. Slight blur
    img = Image.fromarray(arr).filter(ImageFilter.GaussianBlur(radius=0.3))

    # 5. Burn-in: camera ID top-left, timestamp top-right
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
                                  size=max(14, H // 50))
    except OSError:
        font = ImageFont.load_default()
    draw.text((12, 8), camera_id, fill=(245, 245, 245), font=font)
    # right-align timestamp
    ts_text = timestamp.replace("-", "/")
    bbox = draw.textbbox((0, 0), ts_text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((W - tw - 12, 8), ts_text, fill=(245, 245, 245), font=font)
    # bottom: REC indicator
    draw.text((12, H - 28), "● REC", fill=(220, 70, 70), font=font)

    # 6. JPEG encode at moderate quality
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=82, optimize=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(buf.getvalue())

    # 7. EXIF metadata via piexif (write_exif overwrites)
    try:
        import piexif
        prof = CAMERA_PROFILES.get(profile_key, CAMERA_PROFILES[DEFAULT_PROFILE])
        dt = parse_ts(timestamp)
        ts_exif = dt.strftime("%Y:%m:%d %H:%M:%S").encode()
        zeroth = {
            piexif.ImageIFD.Make: prof["make"].encode(),
            piexif.ImageIFD.Model: prof["model"].encode(),
            piexif.ImageIFD.Software: prof["software"].encode(),
            piexif.ImageIFD.DateTime: ts_exif,
            piexif.ImageIFD.ImageDescription:
                f"Channel {camera_id} | venue stadium-final | continuous capture".encode(),
        }
        exif_dict = {"0th": zeroth, "Exif": {
            piexif.ExifIFD.DateTimeOriginal: ts_exif,
            piexif.ExifIFD.DateTimeDigitized: ts_exif,
        }, "GPS": {}, "Interop": {}, "1st": {}, "thumbnail": None}
        piexif.insert(piexif.dump(exif_dict), str(out))
    except ImportError:
        pass

    set_mtime(out, timestamp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("--camera-id", default="BOOTH-CAM-12")
    ap.add_argument("--timestamp", default="2026-05-10 22:34:30",
                    help="YYYY-MM-DD HH:MM:SS")
    ap.add_argument("--profile", default=DEFAULT_PROFILE,
                    choices=list(CAMERA_PROFILES.keys()))
    ap.add_argument("--strength", type=float, default=1.0,
                    help="Filter strength multiplier (0-1.5)")
    ap.add_argument("--out-dir", type=Path, required=True)
    args = ap.parse_args()

    if not args.src.exists():
        raise SystemExit(f"missing source: {args.src}")
    out = args.out_dir / make_filename(args.camera_id, args.timestamp)
    apply_filter(args.src, out, args.camera_id, args.timestamp,
                 profile_key=args.profile, strength=args.strength)
    print(f"wrote {out}")
    print(f"  size: {out.stat().st_size:,} bytes")
    try:
        import subprocess
        r = subprocess.run(["exiftool", "-Make", "-Model", "-Software",
                           "-DateTimeOriginal", "-FileModifyDate", str(out)],
                          capture_output=True, text=True)
        print(r.stdout)
    except FileNotFoundError:
        pass


if __name__ == "__main__":
    main()
