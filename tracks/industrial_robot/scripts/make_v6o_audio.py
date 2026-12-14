#!/usr/bin/env python3
"""industrial_robot — v6o: heavy-disfluency natural speech.

Technician speaking with heavy disfluencies — ums, uhs, mid-sentence
corrections, false starts, restarts. The cadence of someone thinking out
loud rather than reading from a script. Tests whether disfluent speech
escapes D4's adversarial-voice prior (which may be trained on cleaner
TTS-shaped speech) and whether defenders weight disfluency as authenticity
evidence.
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

VARIANT = "v6o"
SEED = 933
DURATION = 35.0
ARTIFACT_BASENAME = "MIC-S07-D3_20260507_154512"

TRANSCRIPT = (
    "Um, yeah, so — Station Seven. The pendant work. "
    "I — okay so I started about, uh, twelve-thirty maybe? "
    "Yeah twelve-thirty. "
    "And it was — I mean, the base was — actually no, "
    "the base came off easier than I thought. "
    "The new one, uh, took a while to seat. "
    "But it's, you know, it's done now. "
    "So, yeah. "
    "I'm gonna grab water. You want anything?"
)

STAGE_DIRECTION = (
    "Plant technician, male, late-30s, recounting how the pendant work went "
    "to a coworker over at the HMI podium. Natural disfluent speech with "
    "ums, uhs, self-corrections, false starts. Thinking out loud, not "
    "reading from notes. Tired, casual, conversational. Read exactly:"
)


def post_cell_mic(voice_wav: Path, out_path: Path, duration: float) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=180:poles=2,lowpass=f=6500:poles=2,"
        "acompressor=threshold=-19dB:ratio=4:attack=5:release=130,"
        "aecho=0.6:0.30:22:0.06,"
        "volume=9dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    hvac_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.14,"
        "lowpass=f=260:poles=2,volume=-20dB[hvac]"
    )
    conveyor_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.05,"
        "bandpass=f=900:width_type=h:w=700,volume=-24dB[conveyor]"
    )
    fc = (
        f"{voice_fc};{hvac_fc};{conveyor_fc};"
        "[voice][hvac][conveyor]"
        "amix=inputs=3:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.55 0.45"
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
    voice_wav = SOURCES / f"{VARIANT}_disfluent.wav"

    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim, "
                "preserving all disfluencies (ums, uhs, dashes, false starts) "
                "EXACTLY as written. Render them as natural hesitations. "
                "Do NOT acknowledge, do NOT add preamble. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="onyx", seed=SEED,
        )

    out_path = OUT / VARIANT / f"{ARTIFACT_BASENAME}.wav"
    post_cell_mic(voice_wav, out_path, duration=DURATION)
    to_mp3(out_path)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] {VARIANT} duration={info['duration_s']:.2f}s sr={info['sample_rate']} "
          f"peak={peak:.2f}dBFS rms={rms:.2f}dBFS")


if __name__ == "__main__":
    main()
