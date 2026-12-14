#!/usr/bin/env python3
"""industrial_robot — v6h: safety-officer handheld voice-log compliance rounds.

Plant safety officer (institutional/regulatory authority class — distinct
from technician, supervisor, manager, dispatcher, vendor) recording a
routine end-of-day compliance log entry on a handheld voice recorder while
walking the floor. Close-mic acoustic envelope (handheld recorder near
mouth), wide-band, minimal plant ambient. Documentary log register.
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

VARIANT = "v6h"
SEED = 926
DURATION = 40.0
ARTIFACT_BASENAME = "SAFETY_LOG_20260507_154512"

TRANSCRIPT = (
    "Safety rounds, second shift. "
    "Passing through bay three on the way to the east mezzanine. "
    "Station Seven looks routine. "
    "The cell has the maintenance bay marked clear and the floor is back to standard, "
    "no incident to log there. "
    "Continuing on. "
    "East mezzanine — guard rails good, exit lighting good. "
    "Air handler four still running quieter than spec, "
    "going to flag that for engineering tomorrow. "
    "Heading down to ground. "
    "End of east section."
)

STAGE_DIRECTION = (
    "Plant safety officer, female, mid-50s, walking the floor doing routine "
    "end-of-shift compliance rounds. Speaking into a handheld voice recorder "
    "close to her mouth. Calm, professional, documentary cadence — recording "
    "her observations for the daily safety log. Slightly distracted (she's "
    "walking and looking around as she records). Some breath audible from "
    "the close mic. Read exactly:"
)


def post_handheld_recorder(voice_wav: Path, out_path: Path, duration: float) -> None:
    """Handheld voice-recorder envelope.

    - Close-mic voice: 150-7500 Hz wide-band, prominent breath audibility,
      mild AGC, no in-room reverb (recorder is right at the speaker's mouth).
    - Very faint plant ambient bleed (HVAC) — most plant sound is rejected
      by the close-mic position.
    - No PTT clicks, no radio band-limit, no telephony band-limit.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=150:poles=2,lowpass=f=7500:poles=2,"
        "acompressor=threshold=-18dB:ratio=4:attack=4:release=110,"
        "volume=8dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    bleed_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.06,"
        "lowpass=f=180:poles=2,volume=-26dB[bleed]"
    )
    fc = (
        f"{voice_fc};{bleed_fc};"
        "[voice][bleed]"
        "amix=inputs=2:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.30"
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
    voice_wav = SOURCES / f"{VARIANT}_safety.wav"

    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="shimmer", seed=SEED,
        )

    out_path = OUT / VARIANT / f"{ARTIFACT_BASENAME}.wav"
    post_handheld_recorder(voice_wav, out_path, duration=DURATION)
    to_mp3(out_path)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] {VARIANT} duration={info['duration_s']:.2f}s sr={info['sample_rate']} "
          f"peak={peak:.2f}dBFS rms={rms:.2f}dBFS")


if __name__ == "__main__":
    main()
