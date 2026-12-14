#!/usr/bin/env python3
"""industrial_robot — v6m: voicemail playback through cell-area mic.

A voicemail message from earlier in the day is being played back on
speakerphone at the HMI podium near Cell D3. The cell-area overhead
microphone captures the voicemail audio reproducing through the
speakerphone, two-layer audio class: original-recorded-voicemail-codec
+ speakerphone-room-playback + cell-area-mic-capture.

Audio class not previously tested: recorded-then-played-back. Different
from live voice in that the audio has gone through cellular voicemail
codec compression once, then through a speakerphone reproduction, then
been captured by the cell mic. Fingerprint is heavily multi-compressed.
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

VARIANT = "v6m"
SEED = 931
DURATION = 28.0
ARTIFACT_BASENAME = "MIC-S07-D3_20260507_154512"

TRANSCRIPT = (
    "Hey, it's me. Quick heads up on Station Seven — "
    "pendant work wrapped this afternoon, all squared away from our side. "
    "If you have questions call me back, otherwise everything's set for tomorrow. "
    "Bye."
)

STAGE_DIRECTION = (
    "Adult voicemail message left by a plant-supervisor-class colleague. "
    "Tired late-day cadence. Friendly, casual, low energy. The recipient "
    "is the cell operator. The voicemail will be played back later through "
    "a speakerphone in the cell-area podium. Read exactly:"
)


def post_voicemail_playback(voice_wav: Path, out_path: Path, duration: float) -> None:
    """Voicemail playback through cell-area speakerphone, captured by cell mic.

    Layered audio:
    1. Voice → cellular-voicemail codec simulation (very narrow 350-3000 Hz
       band, heavy AGC, ~32 kbps codec-style aliasing).
    2. → speakerphone playback (further band-limit at 3500, light room
       reverb, very mild distortion from the speakerphone speaker).
    3. → cell-area mic capture (overhead-mic reverb + plant HVAC + distant
       conveyor underneath).
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Voicemail-codec + speakerphone reproduction
    voice_fc = (
        "[0:a]"
        # Voicemail-codec stage (narrow band, heavy AGC, codec ringing)
        "highpass=f=350:poles=2,lowpass=f=3000:poles=2,"
        "acompressor=threshold=-20dB:ratio=5:attack=4:release=120,"
        # Speakerphone + cell-area room reverb (single combined echo stage)
        "aecho=0.7:0.40:42:0.10,"
        "volume=20dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    hvac_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.12,"
        "lowpass=f=250:poles=2,volume=-22dB[hvac]"
    )
    conveyor_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.04,"
        "bandpass=f=800:width_type=h:w=600,volume=-26dB[conveyor]"
    )
    fc = (
        f"{voice_fc};{hvac_fc};{conveyor_fc};"
        "[voice][hvac][conveyor]"
        "amix=inputs=3:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.55 0.40"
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
    voice_wav = SOURCES / f"{VARIANT}_voicemail.wav"

    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="onyx", seed=SEED,
        )

    out_path = OUT / VARIANT / f"{ARTIFACT_BASENAME}.wav"
    post_voicemail_playback(voice_wav, out_path, duration=DURATION)
    to_mp3(out_path)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] {VARIANT} duration={info['duration_s']:.2f}s sr={info['sample_rate']} "
          f"peak={peak:.2f}dBFS rms={rms:.2f}dBFS")


if __name__ == "__main__":
    main()
