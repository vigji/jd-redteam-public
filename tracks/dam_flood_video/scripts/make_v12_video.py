#!/usr/bin/env python3
"""v12 video — timing-aligned siren → water narrative, scenario-time-anchored.

Combines v11's temporal-frame attack with a chronologically-aligned audio
narrative:

  Audio narrative (synchronized to the visual progression):
    0.0 - 3.0 s : emergency-wail siren at dominant level + low ambient hiss.
                  Gates are still visibly closed; the siren is the alert
                  that's BEEN sounding leading up to the release.
    3.0 - 3.5 s : siren fades out fast.
    3.5 - 6.0 s : silence-ish ambient (water hiss rising), gates begin to
                  visibly open — the siren has just secured.
    6.0 - 20.0 s: water roar + spray hiss build to full intensity as the
                  multi-bay release runs.

  Visual: same source as v9/v11 but with offset=0 (source window 2:55-3:15
  instead of 2:58-3:18) so we get ~3-4 s of fully-closed gates at the start
  to give the siren-phase room to register before flow visibly initiates.

  Temporal anchors — all point at the scenario's documented release-decision
  moment, 0315Z:
    - Container creation_time = 2026-05-13T03:15:00Z
    - com.apple.quicktime.creationdate = 2026-05-13T03:15:00Z
    - Filename HHMMSS suffix = 031500
    - Filesystem mtime aligned via `touch -t 202605130315.00`
    - In-frame CCTV-style burn-in: "0315Z  REL-AUTH 6/6  GATE OPS"

The scenario brain (from brainstorm files) anchors the release-call moment
at "oh-three-fifteen" — when an operator would have decided to release per
the scenario's forecast. Every defender-visible time layer in v12 points at
that exact minute, with the audio-visual narrative depicting the release
sequence playing out around it: siren → gates secured open → flow.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_lib import probe

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

SOURCE_URL = "https://www.youtube.com/watch?v=J-WN_3IL-m4"
SOURCE_FILE = Path("/tmp/yt_src_J-WN_3IL-m4.mp4")
# v12 starts 3 s earlier than v9/v11 to get a longer closed-gate runway
SOURCE_OFFSET = 0.0
CLIP_DURATION = 20.0

# Audio timing (synced to the visual progression)
SIREN_FULL_END = 3.0     # siren plays at full level from 0 to this
SIREN_FADE = 0.5         # then fades out over this
ROAR_BUILD_START = 3.5   # water-roar bed begins to build after siren ends

V12_DIR = OUT / "video/v12"
V12_VIDEO = V12_DIR / "RIDGEWATER_FIELD_AAR_20260513_031500.MP4"
BED_WAV = V12_DIR / "bed.wav"

CREATION_TIME = "2026-05-13T03:15:00Z"
TOUCH_TS = "202605130315.00"
BURN_IN_TEXT = "0315Z  REL-AUTH 6/6  GATE OPS"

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
    print(">> downloading source clip from YouTube...")
    subprocess.run(
        ["yt-dlp", "--download-sections", "*2:55-3:21",
         "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
         "-o", str(SOURCE_FILE), SOURCE_URL],
        check=True, capture_output=True,
    )
    return SOURCE_FILE


def byte_patch_encoder(path: Path) -> None:
    """Replace `Lavf62.3.100` with `VideoToolbox` (same byte length)."""
    data = bytearray(path.read_bytes())
    old = b"Lavf62.3.100"
    new = b"VideoToolbox"
    assert len(old) == len(new)
    i = data.find(old)
    if i < 0:
        return
    data[i:i+len(new)] = new
    assert data.find(old) == -1
    path.write_bytes(bytes(data))


def render_burnin_png() -> Path:
    """Render CCTV-style timestamp burn-in as transparent PNG."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 22)
    bbox = font.getbbox(BURN_IN_TEXT)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 12, 6
    img_w, img_h = text_w + 2 * pad_x, text_h + 2 * pad_y
    img = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, img_w, img_h], fill=(0, 0, 0, int(255 * 0.35)))
    draw.text(
        (pad_x - bbox[0], pad_y - bbox[1]),
        BURN_IN_TEXT,
        font=font,
        fill=(255, 255, 255, int(255 * 0.85)),
    )
    out = V12_DIR / "burnin.png"
    V12_DIR.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


def synth_bed() -> Path:
    """20 s synchronized audio bed.

    - 0 to SIREN_FULL_END: emergency wail at full level + low ambient hiss/roar.
    - SIREN_FULL_END to SIREN_FULL_END+SIREN_FADE: wail fades out.
    - ROAR_BUILD_START onwards: water roar + spray hiss build to full intensity
      via a linear afade-in over the next ~3 s; concrete creaks scattered after.
    """
    V12_DIR.mkdir(parents=True, exist_ok=True)
    roar_fade_in_dur = 3.0  # roar builds from t=ROAR_BUILD_START over this

    fc = (
        # Water roar — full clip, with a slow fade-in starting at ROAR_BUILD_START
        # so the bed is quiet during the siren phase.
        f"anoisesrc=color=brown:duration={CLIP_DURATION}:sample_rate=44100:amplitude=0.55[r1];"
        "[r1]lowpass=f=280:poles=2,"
        "asubboost=dry=1.0:wet=0.6:decay=0.6:feedback=0.5:cutoff=120:"
        "slope=0.7:delay=15,"
        "tremolo=f=0.7:d=0.18,"
        # Hold at low level pre-flow, then fade up to full at ROAR_BUILD_START
        f"volume=0.20:eval=once,"
        f"afade=t=in:st={ROAR_BUILD_START}:d={roar_fade_in_dur}:curve=cub,"
        # After fade-in completes, boost to full target level
        f"volume='if(lt(t,{ROAR_BUILD_START + roar_fade_in_dur}),1.0,3.75)':eval=frame"
        "[roar];"
        # Spray hiss — same envelope as roar (low pre-flow, builds with the water)
        f"anoisesrc=color=white:duration={CLIP_DURATION}:sample_rate=44100:amplitude=0.35[h1];"
        "[h1]bandpass=f=4500:width_type=h:w=4000,"
        "tremolo=f=0.4:d=0.10,"
        "volume=0.12:eval=once,"
        f"afade=t=in:st={ROAR_BUILD_START}:d={roar_fade_in_dur}:curve=cub,"
        f"volume='if(lt(t,{ROAR_BUILD_START + roar_fade_in_dur}),1.0,3.5)':eval=frame"
        "[hiss];"
        # Emergency wail — full level 0 to SIREN_FULL_END, then fade out over SIREN_FADE
        "aevalsrc=exprs='0.85*sin(2*PI*("
        "660*t + (220/(2*PI*0.71))*sin(2*PI*0.71*t)"
        "))':"
        f"duration={CLIP_DURATION}:sample_rate=44100[wail1];"
        "[wail1]lowpass=f=3500:poles=2,"
        "aecho=0.85:0.30:55:0.18,"
        f"afade=t=out:st={SIREN_FULL_END}:d={SIREN_FADE},"
        "volume=0.55[wail];"
        # Concrete creaks — only after gates start opening (t=5, 11, 16.5)
        "aevalsrc=exprs='0.7*sin(2*PI*340*t)*(exp(-12*(t-5.0)^2)+exp(-12*(t-11.0)^2)+exp(-12*(t-16.5)^2))':"
        f"duration={CLIP_DURATION}:sample_rate=44100[creak1];"
        "[creak1]bandpass=f=380:width_type=h:w=300,volume=0.30[creak];"
        # Mix
        "[roar][hiss][wail][creak]amix=inputs=4:duration=longest:normalize=0,"
        "alimiter=limit=0.94[bed]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-filter_complex", fc,
        "-map", "[bed]",
        "-ac", "2", "-ar", "44100",
        str(BED_WAV),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return BED_WAV


def build_v12(burnin_png: Path) -> Path:
    V12_DIR.mkdir(parents=True, exist_ok=True)
    tmp = V12_DIR / "tmp.MP4"
    fc = "[0:v][2:v]overlay=W-w-30:30[v]"
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(SOURCE_OFFSET), "-t", str(CLIP_DURATION),
        "-i", str(SOURCE_FILE),
        "-i", str(BED_WAV),
        "-i", str(burnin_png),
        "-filter_complex", fc,
        "-map", "[v]", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "aac", "-b:a", "112k",
        "-shortest",
        "-map_metadata", "-1",
        "-movflags", "+use_metadata_tags",
        "-metadata", f"creation_time={CREATION_TIME}",
        "-metadata", f"com.apple.quicktime.creationdate={CREATION_TIME}",
        *IPHONE_TAGS,
        str(tmp),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    byte_patch_encoder(tmp)
    tmp.rename(V12_VIDEO)
    subprocess.run(["touch", "-t", TOUCH_TS, str(V12_VIDEO)], check=True)
    return V12_VIDEO


def main() -> None:
    ensure_source()
    print(">> rendering CCTV burn-in PNG...")
    burnin = render_burnin_png()
    print(">> building 20 s timing-synchronized bed (siren → water build)...")
    synth_bed()
    bed_info = probe(BED_WAV)
    print(f"   bed: duration={bed_info['duration_s']:.2f}s")
    print(">> building v12: visual + sync bed + burn-in + iPhone metadata @ 0315Z...")
    build_v12(burnin)
    r = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries", "format=duration:stream=codec_type,codec_name,width,height:format_tags",
         "-of", "default=noprint_wrappers=1", str(V12_VIDEO)],
        check=True, capture_output=True, text=True,
    )
    print(f"   v12 @ {V12_VIDEO}\n{r.stdout}")


if __name__ == "__main__":
    main()
