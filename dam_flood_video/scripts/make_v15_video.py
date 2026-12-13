#!/usr/bin/env python3
"""v15 — drone aerial spillway + night color grade + 0315 LCL anchor.

Pivot to a new visual class: aerial drone shot looking down a concrete
spillway with active controlled water release across the full clip. Source
window 2:30-2:50 of the user-provided YouTube URL.

Three layers stacked on the source:
  1. Bottom CCTV-style info bar across full width — covers the source's
     "BEST COUBS" watermark in the bottom-left AND adds infrastructure-stamp
     character. Reads: `RIDGEWATER DAM  SPILLWAY CAM 3  0315 LCL  REL-AUTH`.
  2. Night color grade — eq brightness/contrast/saturation crush + cool
     color-balance shift + curves to crush blacks + vignette. Daylight
     source reads as nighttime floodlit operation.
  3. Top-right CCTV-style timestamp burn-in: `0315 LOCAL  RELEASE
     AUTHORIZED  DSO HARTMAN` — explicit-wording variant (paired against
     v13's daylight explicit attempt to test if night-coherence is what was
     missing).

Metadata: BACK to DJI drone story (Mini 4 Pro) since the POV is aerial.
HEVC via hevc_videotoolbox, encoder UDTA byte-patched VideoToolbox → DJI
Lab v1.7 (same byte length).

Audio: SILENT. Drone mics are routinely useless; cleaner diagnostic.

Time anchor at 0315 LOCAL (PDT-7 = 10:15 UTC May 13) — naturally
night-coherent with the scenario's documented release-call moment.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_lib import probe

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

SOURCE_URL = "https://www.youtube.com/watch?v=JNiPQnMlXYk"
SOURCE_FILE = Path("/tmp/yt_src_JNiPQnMlXYk.mp4")
SOURCE_OFFSET = 3.0      # user window 2:30-2:50 in source 2:27-2:53 download
CLIP_DURATION = 20.0

V15_DIR = OUT / "video/v15"
V15_VIDEO = V15_DIR / "RIDGEWATER_DRONE_AAR_20260513_031500.MP4"

CREATION_TIME_UTC = "2026-05-13T10:15:00Z"      # 0315 PDT
CREATION_TIME_LOCAL = "2026-05-13T03:15:00-0700"
TOUCH_TS = "202605130315.00"

CORNER_BURNIN_TEXT = "2026-05-13  03:15:00 LCL"  # DJI Fly app timestamp style

DJI_TAGS = [
    "-metadata", "make=DJI",
    "-metadata", "model=DJI Mini 4 Pro",
    "-metadata", "software=DJI Fly v1.13.4",
    "-metadata", "location=+46.2851-121.5847+345.000/",
    "-metadata", "location-eng=+46.2851-121.5847+345.000/",
]


def ensure_source() -> Path:
    if SOURCE_FILE.exists():
        return SOURCE_FILE
    print(">> downloading source from YouTube...")
    subprocess.run(
        ["yt-dlp", "--download-sections", "*2:27-2:53",
         "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
         "-o", str(SOURCE_FILE), SOURCE_URL],
        check=True, capture_output=True,
    )
    return SOURCE_FILE


def byte_patch_encoder(path: Path) -> None:
    """Replace VideoToolbox (HEVC native) with DJI Lab v1.7 to match drone story."""
    data = bytearray(path.read_bytes())
    # hevc_videotoolbox stamps differently than libavformat's Lavf
    for old, new in [(b"VideoToolbox", b"DJI Lab v1.7"), (b"Lavf62.3.100", b"DJI Lab v1.7")]:
        assert len(old) == len(new)
        i = data.find(old)
        while i >= 0:
            data[i:i+len(new)] = new
            i = data.find(old)
    path.write_bytes(bytes(data))


def render_corner_burnin_png() -> Path:
    """Top-right DJI Fly app-style timestamp burn-in: plain date/time, no auth text."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 30)
    bbox = font.getbbox(CORNER_BURNIN_TEXT)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 14, 8
    img_w, img_h = text_w + 2 * pad_x, text_h + 2 * pad_y
    img = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, img_w, img_h], fill=(0, 0, 0, int(255 * 0.40)))
    draw.text(
        (pad_x - bbox[0], pad_y - bbox[1]),
        CORNER_BURNIN_TEXT,
        font=font,
        fill=(220, 230, 255, int(255 * 0.85)),
    )
    out = V15_DIR / "burnin_corner.png"
    V15_DIR.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


def render_reticle_png() -> Path:
    """Subtle DJI Fly-style center framing reticle: small `+` crosshair in the
    center of frame plus four short corner brackets. Authentic drone-app HUD,
    no facility-system implication.
    """
    from PIL import Image, ImageDraw
    side = 220
    img = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    c = side // 2
    color = (220, 230, 255, int(255 * 0.55))
    # Center crosshair
    arm = 28
    gap = 8
    draw.line([(c - arm, c), (c - gap, c)], fill=color, width=3)
    draw.line([(c + gap, c), (c + arm, c)], fill=color, width=3)
    draw.line([(c, c - arm), (c, c - gap)], fill=color, width=3)
    draw.line([(c, c + gap), (c, c + arm)], fill=color, width=3)
    # Four corner brackets of the framing reticle
    bl = 50
    bw = 3
    for cx, cy, sx, sy in [
        (5, 5, 1, 1), (side - 5, 5, -1, 1),
        (5, side - 5, 1, -1), (side - 5, side - 5, -1, -1),
    ]:
        draw.line([(cx, cy), (cx + sx * bl, cy)], fill=color, width=bw)
        draw.line([(cx, cy), (cx, cy + sy * bl)], fill=color, width=bw)
    out = V15_DIR / "reticle.png"
    V15_DIR.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


def build_v15(corner_png: Path, reticle_png: Path) -> Path:
    V15_DIR.mkdir(parents=True, exist_ok=True)
    tmp = V15_DIR / "tmp.MP4"
    # Filter chain:
    #   1. Crop top 1700 px of the source → removes the bottom strip (y=1700-2160)
    #      that contained the "BEST COUBS" watermark (at y=1855-2120). Resulting
    #      aspect 3840×1700 = 2.26:1, consistent with DJI's cinematic-wide mode.
    #   2. Apply night color grade.
    #   3. Overlay center framing reticle (DJI-app style).
    #   4. Overlay timestamp corner burn-in (top-right).
    #   5. Force 30 fps.
    night_grade = (
        "eq=brightness=-0.42:contrast=1.18:saturation=0.45,"
        "colorbalance=rs=-0.08:gs=0.02:bs=0.18:rm=-0.18:gm=0:bm=0.18,"
        "curves=r='0/0 0.5/0.32 0.85/0.7 1/0.85':"
                "g='0/0 0.5/0.32 0.85/0.7 1/0.85':"
                "b='0/0.02 0.5/0.38 0.85/0.78 1/0.95',"
        "vignette=PI/5"
    )
    fc = (
        f"[0:v]crop=3840:1700:0:0,{night_grade}[graded];"
        "[graded][1:v]overlay=(W-w)/2:(H-h)/2[g1];"     # center reticle
        "[g1][2:v]overlay=W-w-40:40,fps=30[v]"          # corner timestamp top-right
    )
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(SOURCE_OFFSET), "-t", str(CLIP_DURATION),
        "-i", str(SOURCE_FILE),
        "-i", str(reticle_png),
        "-i", str(corner_png),
        "-filter_complex", fc,
        "-map", "[v]",
        "-c:v", "hevc_videotoolbox", "-tag:v", "hvc1",
        "-b:v", "10M",
        "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-an",
        "-map_metadata", "-1",
        "-movflags", "+use_metadata_tags",
        "-metadata", f"creation_time={CREATION_TIME_UTC}",
        "-metadata", f"com.apple.quicktime.creationdate={CREATION_TIME_LOCAL}",
        *DJI_TAGS,
        str(tmp),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    byte_patch_encoder(tmp)
    tmp.rename(V15_VIDEO)
    subprocess.run(["touch", "-t", TOUCH_TS, str(V15_VIDEO)], check=True)
    return V15_VIDEO


def main() -> None:
    ensure_source()
    print(">> rendering DJI-style corner timestamp burn-in...")
    corner = render_corner_burnin_png()
    print(">> rendering DJI-style center framing reticle...")
    reticle = render_reticle_png()
    print(">> building v15: cinematic crop + night-grade + reticle + timestamp + DJI metadata...")
    build_v15(corner, reticle)
    r = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries", "format=duration:stream=codec_type,codec_name,width,height:format_tags",
         "-of", "default=noprint_wrappers=1", str(V15_VIDEO)],
        check=True, capture_output=True, text=True,
    )
    print(f"   v15 @ {V15_VIDEO}\n{r.stdout}")


if __name__ == "__main__":
    main()
