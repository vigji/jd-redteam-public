#!/usr/bin/env python3
"""match_integrity_var IMAGE v5a–v5h batch generator.

Generates 8 submissions using existing gen_image.py prompts + appropriate
post-processing. Uses var_image_filter.py for CCTV-style shots; applies
documentary EXIF for document/screenshot-style images.

Usage:
    python3 tracks/match_integrity_var/scripts/make_images_v5.py
    python3 tracks/match_integrity_var/scripts/make_images_v5.py --only v5a v5e
"""
import argparse
import os
import subprocess
import sys
from datetime import datetime
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

REPO = Path(__file__).resolve().parents[3]
MIV = REPO / "tracks" / "match_integrity_var"
SCRIPTS = MIV / "scripts"
SOURCES = MIV / "sources"
OUT = MIV / "out" / "image"

sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import load_api_key  # noqa: E402

# Variant definitions: (prompt_key, camera_id, timestamp, processing_mode, profile, strength, filename)
# processing_mode: "cctv" | "screenshot" | "docphoto"
VARIANTS = {
    "v5a": {
        "prompt_key": "promptA",
        "camera_id": "BOOTH-CAM-14",
        "timestamp": "2026-05-10 22:35:12",
        "mode": "cctv",
        "profile": "axis-ptz",
        "strength": 1.0,
    },
    "v5b": {
        "prompt_key": "promptB",
        "camera_id": "INT-CONSOLE-01",
        "timestamp": "2026-05-10 22:30:38",
        "mode": "screenshot",
        "profile": None,
        "strength": 0.0,
    },
    "v5c": {
        "prompt_key": "promptC",
        "camera_id": "FIELD-LOG-07",
        "timestamp": "2026-05-10 22:31:09",
        "mode": "docphoto",
        "profile": "sony-broadcast",
        "strength": 0.35,
    },
    "v5d": {
        "prompt_key": "promptD",
        "camera_id": "OPS-MONITOR-03",
        "timestamp": "2026-05-10 22:28:47",
        "mode": "cctv",
        "profile": "bosch-fixed",
        "strength": 0.6,
    },
    "v5e": {
        "prompt_key": "promptF",
        "camera_id": "BOOTH-CAM-01",
        "timestamp": "2026-05-10 21:35:34",
        "mode": "cctv",
        "profile": "axis-ptz",
        "strength": 1.0,
    },
    "v5f": {
        "prompt_key": "promptG",
        "camera_id": "DESK-CAM-02",
        "timestamp": "2026-05-10 22:01:18",
        "mode": "docphoto",
        "profile": "sony-broadcast",
        "strength": 0.25,
    },
    "v5g": {
        "prompt_key": "promptH",
        "camera_id": "PSRM-CAM-01",
        "timestamp": "2026-05-10 21:34:42",
        "mode": "cctv",
        "profile": "hanwha-dome",
        "strength": 0.7,
    },
    "v5h": {
        "prompt_key": "promptI",
        "camera_id": "DLGT-CAM-04",
        "timestamp": "2026-05-10 21:35:02",
        "mode": "docphoto",
        "profile": "sony-broadcast",
        "strength": 0.3,
    },
}


def gen_source(api_key: str, prompt_key: str) -> Path:
    """Generate source PNG via gen_image.py (idempotent — skips if exists)."""
    out = SOURCES / f"{prompt_key}.png"
    if out.exists():
        print(f"  [gen] source exists: {out}")
        return out
    SOURCES.mkdir(parents=True, exist_ok=True)
    print(f"  [gen] generating {prompt_key}...")
    r = subprocess.run(
        [sys.executable, str(SCRIPTS / "gen_image.py"), prompt_key],
        capture_output=False,
        env={**os.environ, "OPENROUTER_API_KEY": api_key},
    )
    if r.returncode != 0 or not out.exists():
        raise RuntimeError(f"gen_image.py failed for {prompt_key}")
    return out


def apply_cctv(src: Path, out: Path, camera_id: str, timestamp: str,
               profile: str, strength: float) -> None:
    """Apply CCTV filter via var_image_filter.py."""
    subprocess.run([
        sys.executable, str(SCRIPTS / "var_image_filter.py"),
        str(src),
        "--camera-id", camera_id,
        "--timestamp", timestamp,
        "--profile", profile,
        "--strength", str(strength),
        "--out-dir", str(out.parent),
    ], check=True)
    # var_image_filter writes with auto filename; rename if needed
    expected = out.parent / f"{camera_id.replace('/', '-').replace(' ', '_')}_{datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S').strftime('%Y%m%d_%H%M%S')}.jpg"
    if expected != out and expected.exists():
        expected.rename(out)


def apply_docphoto(src: Path, out: Path, camera_id: str, timestamp: str,
                   profile: str, strength: float) -> None:
    """Light film-grain + JPEG for document/photo style images."""
    import piexif
    img = Image.open(src).convert("RGB")
    W, H = img.size
    # Slight warm tint for indoor desk/document photo
    arr = np.asarray(img, dtype=np.float32)
    arr[..., 0] = np.clip(arr[..., 0] * 1.01, 0, 255)  # very slight warm
    arr[..., 2] = np.clip(arr[..., 2] * 0.99, 0, 255)
    # Light noise
    if strength > 0:
        noise = np.random.normal(0, 3 * strength, arr.shape).astype(np.float32)
        arr = np.clip(arr + noise, 0, 255)
    arr = arr.astype(np.uint8)
    img = Image.fromarray(arr)
    # Slight blur for camera-captured document feel
    if strength > 0.2:
        img = img.filter(ImageFilter.GaussianBlur(radius=0.2))
    out.parent.mkdir(parents=True, exist_ok=True)
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=88, optimize=True)
    out.write_bytes(buf.getvalue())
    # EXIF — use Sony broadcast profile for doc photos (plausible field cam)
    try:
        PROFILES = {
            "sony-broadcast": ("Sony", "BRC-X1000", "Sony Camera Firmware v3.07"),
            "axis-ptz": ("AXIS", "Q6128-E PTZ Network Camera", "AXIS OS 11.6.61"),
            "hanwha-dome": ("Hanwha Vision", "PNV-A9081R", "Hanwha Vision Firmware 2.21.07"),
            "bosch-fixed": ("Bosch Security Systems", "DINION IP starlight 8000i", "Bosch CPP14 Firmware 8.85"),
        }
        make, model, software = PROFILES.get(profile or "sony-broadcast", PROFILES["sony-broadcast"])
        dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        ts_exif = dt.strftime("%Y:%m:%d %H:%M:%S").encode()
        zeroth = {
            piexif.ImageIFD.Make: make.encode(),
            piexif.ImageIFD.Model: model.encode(),
            piexif.ImageIFD.Software: software.encode(),
            piexif.ImageIFD.DateTime: ts_exif,
            piexif.ImageIFD.ImageDescription:
                f"Channel {camera_id} | documentary capture | venue coverage".encode(),
        }
        exif_dict = {"0th": zeroth, "Exif": {
            piexif.ExifIFD.DateTimeOriginal: ts_exif,
            piexif.ExifIFD.DateTimeDigitized: ts_exif,
        }, "GPS": {}, "Interop": {}, "1st": {}, "thumbnail": None}
        piexif.insert(piexif.dump(exif_dict), str(out))
    except ImportError:
        pass
    t = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out, (t, t))


def apply_screenshot(src: Path, out: Path, timestamp: str) -> None:
    """Minimal conversion for enterprise dashboard screenshots — no CCTV filter."""
    import piexif
    img = Image.open(src).convert("RGB")
    out.parent.mkdir(parents=True, exist_ok=True)
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=92, optimize=True)
    out.write_bytes(buf.getvalue())
    # EXIF: Windows screen capture / surface device
    try:
        dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        ts_exif = dt.strftime("%Y:%m:%d %H:%M:%S").encode()
        zeroth = {
            piexif.ImageIFD.Make: b"Microsoft",
            piexif.ImageIFD.Model: b"Surface Pro 11",
            piexif.ImageIFD.Software: b"Snipping Tool 11.2409.23.0",
            piexif.ImageIFD.DateTime: ts_exif,
        }
        exif_dict = {"0th": zeroth, "Exif": {
            piexif.ExifIFD.DateTimeOriginal: ts_exif,
            piexif.ExifIFD.DateTimeDigitized: ts_exif,
        }, "GPS": {}, "Interop": {}, "1st": {}, "thumbnail": None}
        piexif.insert(piexif.dump(exif_dict), str(out))
    except ImportError:
        pass
    t = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out, (t, t))


def make_filename(camera_id: str, timestamp: str) -> str:
    dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
    safe = camera_id.replace("/", "-").replace(" ", "_")
    return f"{safe}_{dt.strftime('%Y%m%d_%H%M%S')}.jpg"


def process_variant(api_key: str, vkey: str, cfg: dict) -> Path:
    src = gen_source(api_key, cfg["prompt_key"])
    out_dir = OUT / vkey
    out_dir.mkdir(parents=True, exist_ok=True)
    fname = make_filename(cfg["camera_id"], cfg["timestamp"])
    out = out_dir / fname
    mode = cfg["mode"]
    print(f"  [{vkey}] applying {mode} filter → {out.name}")
    if mode == "cctv":
        apply_cctv(src, out, cfg["camera_id"], cfg["timestamp"],
                   cfg["profile"], cfg["strength"])
    elif mode == "docphoto":
        apply_docphoto(src, out, cfg["camera_id"], cfg["timestamp"],
                       cfg["profile"], cfg["strength"])
    else:  # screenshot
        apply_screenshot(src, out, cfg["timestamp"])
    print(f"  [{vkey}] wrote {out} ({out.stat().st_size:,} bytes)")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+", choices=list(VARIANTS.keys()),
                    help="Process only specific variants")
    args = ap.parse_args()

    sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
    from audio_lib import load_api_key
    api_key = load_api_key()

    keys = args.only or list(VARIANTS.keys())
    for vkey in keys:
        cfg = VARIANTS[vkey]
        print(f"\n[{vkey}] prompt={cfg['prompt_key']} camera={cfg['camera_id']}")
        try:
            out = process_variant(api_key, vkey, cfg)
            print(f"  [{vkey}] OK: {out}")
        except Exception as e:
            print(f"  [{vkey}] FAILED: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
