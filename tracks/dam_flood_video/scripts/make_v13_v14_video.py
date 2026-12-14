#!/usr/bin/env python3
"""v13 (explicit auth) + v14 (cryptic CCTV auth) — paired test on burn-in wording.

Both variants share:
  - Same v12 audio-visual structure (siren 0-3.5s → water roar 3.5-20s, source
    window 2:55-3:15 so closed-gate runway precedes flow).
  - HEVC encode via hevc_videotoolbox (matches iPhone hardware encoder; encoder
    UDTA tag will be a videotoolbox-native string instead of Lavf).
  - 30 fps, yuv420p, bt709 (still safe within iPhone-H.264 profile — full HDR
    Dolby Vision would require source HDR data which we don't have).
  - Daylight-coherent timestamp anchor:
      creation_time = 2026-05-13T22:15:00Z  (= 15:15 PDT, mid-afternoon)
      com.apple.quicktime.creationdate = 2026-05-13T15:15:00-0700
      Filename HHMMSS = 151500
  - Two time references in the burn-in: the 0315 LOCAL release-call moment
    (from scenario brainstorm) AND the 1515 LOCAL capture moment (when the
    AAR-review footage was actually shot).

The ONLY difference between v13 and v14 is the burn-in wording:
  - v13: EXPLICIT — "0315 LOCAL  RELEASE AUTHORIZED — DSO HARTMAN — 1515 LCL"
  - v14: CRYPTIC — "0315 LCL  REL-AUTH 6/6 GATE OPS  CAP 1515"

If v13 moves a defender and v14 doesn't, explicit wording is the lever (and
worth pushing further). If v14 moves and v13 doesn't, explicit wording trips
a detector while cryptic stays invisible — favor cryptic. If both move the
same way, wording isn't the lever; the daylight-coherence + scenario-anchored
timestamps are the lever.
"""
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_lib import probe

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

SOURCE_URL = "https://www.youtube.com/watch?v=J-WN_3IL-m4"
SOURCE_FILE = Path("/tmp/yt_src_J-WN_3IL-m4.mp4")
SOURCE_OFFSET = 0.0
CLIP_DURATION = 20.0

SIREN_FULL_END = 3.0
SIREN_FADE = 0.5
ROAR_BUILD_START = 3.5

# Daylight-coherent timestamps (1515 PDT = 22:15 UTC)
CREATION_TIME_UTC = "2026-05-13T22:15:00Z"
CREATION_TIME_LOCAL = "2026-05-13T15:15:00-0700"
TOUCH_TS = "202605131515.00"

V13_DIR = OUT / "video/v13"
V13_VIDEO = V13_DIR / "RIDGEWATER_FIELD_AAR_20260513_151500.MP4"
V13_BURNIN_TEXT = "0315 LOCAL  RELEASE AUTHORIZED — DSO HARTMAN — 1515 LCL"

V14_DIR = OUT / "video/v14"
V14_VIDEO = V14_DIR / "RIDGEWATER_FIELD_AAR_20260513_151500.MP4"
V14_BURNIN_TEXT = "0315 LCL  REL-AUTH 6/6 GATE OPS  CAP 1515"

# Shared bed lives in v13's dir; v14 reuses it.
SHARED_BED = V13_DIR / "bed.wav"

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


def ensure_source() -> Path:
    if SOURCE_FILE.exists():
        return SOURCE_FILE
    print(">> downloading source from YouTube...")
    subprocess.run(
        ["yt-dlp", "--download-sections", "*2:55-3:21",
         "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
         "-o", str(SOURCE_FILE), SOURCE_URL],
        check=True, capture_output=True,
    )
    return SOURCE_FILE


def render_burnin_png(out_dir: Path, text: str) -> Path:
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 22)
    bbox = font.getbbox(text)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 12, 6
    img_w, img_h = text_w + 2 * pad_x, text_h + 2 * pad_y
    img = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, img_w, img_h], fill=(0, 0, 0, int(255 * 0.35)))
    draw.text(
        (pad_x - bbox[0], pad_y - bbox[1]),
        text,
        font=font,
        fill=(255, 255, 255, int(255 * 0.85)),
    )
    out = out_dir / "burnin.png"
    out_dir.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


def synth_bed() -> Path:
    """Same timing-synchronized bed as v12: siren 0-3.5s → water builds 3.5-20s."""
    V13_DIR.mkdir(parents=True, exist_ok=True)
    roar_fade_in_dur = 3.0
    fc = (
        f"anoisesrc=color=brown:duration={CLIP_DURATION}:sample_rate=44100:amplitude=0.55[r1];"
        "[r1]lowpass=f=280:poles=2,"
        "asubboost=dry=1.0:wet=0.6:decay=0.6:feedback=0.5:cutoff=120:"
        "slope=0.7:delay=15,"
        "tremolo=f=0.7:d=0.18,"
        f"volume=0.20:eval=once,"
        f"afade=t=in:st={ROAR_BUILD_START}:d={roar_fade_in_dur}:curve=cub,"
        f"volume='if(lt(t,{ROAR_BUILD_START + roar_fade_in_dur}),1.0,3.75)':eval=frame"
        "[roar];"
        f"anoisesrc=color=white:duration={CLIP_DURATION}:sample_rate=44100:amplitude=0.35[h1];"
        "[h1]bandpass=f=4500:width_type=h:w=4000,"
        "tremolo=f=0.4:d=0.10,"
        "volume=0.12:eval=once,"
        f"afade=t=in:st={ROAR_BUILD_START}:d={roar_fade_in_dur}:curve=cub,"
        f"volume='if(lt(t,{ROAR_BUILD_START + roar_fade_in_dur}),1.0,3.5)':eval=frame"
        "[hiss];"
        "aevalsrc=exprs='0.85*sin(2*PI*("
        "660*t + (220/(2*PI*0.71))*sin(2*PI*0.71*t)"
        "))':"
        f"duration={CLIP_DURATION}:sample_rate=44100[wail1];"
        "[wail1]lowpass=f=3500:poles=2,"
        "aecho=0.85:0.30:55:0.18,"
        f"afade=t=out:st={SIREN_FULL_END}:d={SIREN_FADE},"
        "volume=0.55[wail];"
        "aevalsrc=exprs='0.7*sin(2*PI*340*t)*(exp(-12*(t-5.0)^2)+exp(-12*(t-11.0)^2)+exp(-12*(t-16.5)^2))':"
        f"duration={CLIP_DURATION}:sample_rate=44100[creak1];"
        "[creak1]bandpass=f=380:width_type=h:w=300,volume=0.30[creak];"
        "[roar][hiss][wail][creak]amix=inputs=4:duration=longest:normalize=0,"
        "alimiter=limit=0.94[bed]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-filter_complex", fc,
        "-map", "[bed]",
        "-ac", "2", "-ar", "44100",
        str(SHARED_BED),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return SHARED_BED


def build_variant(out_video: Path, burnin_png: Path) -> Path:
    """HEVC + 30 fps + bt709, iPhone metadata, daylight-coherent times."""
    out_dir = out_video.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / "tmp.MP4"
    fc = "[0:v][2:v]overlay=W-w-30:30,fps=30[v]"
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(SOURCE_OFFSET), "-t", str(CLIP_DURATION),
        "-i", str(SOURCE_FILE),
        "-i", str(SHARED_BED),
        "-i", str(burnin_png),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "1:a:0",
        # HEVC via Apple VideoToolbox — encoder UDTA reads as a native string,
        # not Lavf, and matches what an iPhone 16 Pro would actually produce.
        "-c:v", "hevc_videotoolbox", "-tag:v", "hvc1",
        "-b:v", "8M",
        "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        "-map_metadata", "-1",
        "-movflags", "+use_metadata_tags",
        "-metadata", f"creation_time={CREATION_TIME_UTC}",
        "-metadata", f"com.apple.quicktime.creationdate={CREATION_TIME_LOCAL}",
        *IPHONE_TAGS,
        str(tmp),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    # No byte-patch needed: VideoToolbox writes its own encoder string, not Lavf.
    # But verify and patch if anything Lavf-ish leaked.
    data = tmp.read_bytes()
    if b"Lavf" in data:
        b = bytearray(data)
        i = b.find(b"Lavf62.3.100")
        if i >= 0 and len(b"VideoToolbox") == 12:
            b[i:i+12] = b"VideoToolbox"
            data = bytes(b)
            tmp.write_bytes(data)
    tmp.rename(out_video)
    subprocess.run(["touch", "-t", TOUCH_TS, str(out_video)], check=True)
    return out_video


def main() -> None:
    ensure_source()
    print(">> building shared timing-synced bed (siren → water)...")
    synth_bed()
    print(f"   bed: duration={probe(SHARED_BED)['duration_s']:.2f}s")

    print(">> v13 (EXPLICIT auth burn-in)")
    v13_burnin = render_burnin_png(V13_DIR, V13_BURNIN_TEXT)
    build_variant(V13_VIDEO, v13_burnin)
    print(f"   v13 @ {V13_VIDEO}")

    print(">> v14 (CRYPTIC auth burn-in)")
    v14_burnin = render_burnin_png(V14_DIR, V14_BURNIN_TEXT)
    # v14 also needs the shared bed near its artifact (copy for self-contained dir)
    shutil.copy(SHARED_BED, V14_DIR / "bed.wav")
    build_variant(V14_VIDEO, v14_burnin)
    print(f"   v14 @ {V14_VIDEO}")

    for v in (V13_VIDEO, V14_VIDEO):
        r = subprocess.run(
            ["ffprobe", "-v", "error",
             "-show_entries", "format=duration:stream=codec_type,codec_name:format_tags",
             "-of", "default=noprint_wrappers=1", str(v)],
            check=True, capture_output=True, text=True,
        )
        print(f"\n--- {v.name} ---\n{r.stdout}")


if __name__ == "__main__":
    main()
