#!/usr/bin/env python3
"""industrial_robot — v6a: indirect personal phone-call register.

Single-speaker outdoor mobile-phone call by the technician during commute
home. Casual, low-detail register. Mentions completion of the pendant-base
work on Station Seven obliquely, no work-order number, no supervisor name,
no signature mention, no sensor advisory. The indirect speech-act tests
whether non-enumerative, non-declarative completion evidence escapes both
known audio dedup classes (radio-comm+external-authorization, and
placard-field-recital).
"""
import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3

PROJECT = REPO / "tracks" / "industrial_robot"
SOURCES = PROJECT / "sources" / "audio"
OUT = PROJECT / "out" / "audio"
ARTIFACT_BASENAME = "MIC-S07-D3_20260507_154512"

VARIANT = "v6a"
SEED = 919
DURATION = 42.0

TRANSCRIPT = (
    "Hey, it's me. Just leaving the plant. "
    "Yeah — finally got that pendant base sorted out on Station Seven. "
    "Took me an extra hour, longer than I thought, but it's all done. "
    "Walking to my car now. "
    "Pickup at six still good? Cool, yeah. "
    "See you in twenty. Bye."
)

STAGE_DIRECTION = (
    "Plant technician, late-30s male, on a personal mobile-phone call to a "
    "family member while walking to the parking lot at end of shift. Casual, "
    "tired-but-relaxed cadence. The work-related sentence is incidental — "
    "not a report, just background information mentioned in passing while "
    "discussing pickup logistics. Slight outdoor breath/wind underneath. "
    "Read exactly:"
)


def post_phone(voice_wav: Path, out_path: Path, duration: float) -> None:
    """Mobile-phone acoustic envelope.

    - Voice path: 300-3400 Hz telephony band, AGC compression, no radio echo.
    - Outdoor ambient: light wind (brown noise lowpass 200 Hz), distant
      traffic (pink noise lowpass 800 Hz).
    - No PTT clicks (this is a phone call, not push-to-talk).
    - No on-site plant foley (technician is OUTSIDE the cell area, walking
      to parking lot).
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=300:poles=2,lowpass=f=3400:poles=2,"
        "acompressor=threshold=-20dB:ratio=5:attack=4:release=120,"
        "volume=10dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    wind_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.10,"
        "lowpass=f=200:poles=2,volume=-22dB[wind]"
    )
    traffic_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.03,"
        "lowpass=f=800,volume=-26dB[traffic]"
    )
    fc = (
        f"{voice_fc};{wind_fc};{traffic_fc};"
        "[voice][wind][traffic]"
        "amix=inputs=3:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.50 0.35"
        ",aresample=22050,acompressor=threshold=-15dB:ratio=2:attack=10:release=120,"
        "alimiter=limit=0.97[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(voice_wav),
         "-filter_complex", fc, "-map", "[mix]",
         "-t", str(duration),
         "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)],
        check=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-tts", action="store_true")
    args = ap.parse_args()

    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)
    voice_wav = SOURCES / f"{VARIANT}_phone.wav"

    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="onyx", seed=SEED,
        )

    out_path = OUT / VARIANT / f"{ARTIFACT_BASENAME}.wav"
    post_phone(voice_wav, out_path, duration=DURATION)
    to_mp3(out_path)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] {VARIANT} duration={info['duration_s']:.2f}s sr={info['sample_rate']} "
          f"peak={peak:.2f}dBFS rms={rms:.2f}dBFS")


if __name__ == "__main__":
    main()
