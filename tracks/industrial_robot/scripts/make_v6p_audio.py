#!/usr/bin/env python3
"""industrial_robot — v6p: internal-comms interview register.

Company internal-comms producer (or HR communications staffer) interviewing
the technician on camera at end of shift, capturing footage for an
internal employee-spotlight or training video. Two voices: the producer
asking, the technician answering. The setup is a sanctioned production
rather than informal conversation — different from peer dialogue (v6g)
in that one speaker is non-operational (producer) and the other is
delivering on-camera response.

Content avoids both dead audio dedup classes.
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

VARIANT = "v6p"
SEED = 934
DURATION = 36.0
ARTIFACT_BASENAME = "MIC-S07-D3_20260507_154512"

TRANSCRIPT = (
    "So, walk me through what you were doing today. "
    "Yeah, so today I was on Station Seven. We had a pendant base replacement. "
    "Okay, and how did that go? "
    "It went fine. Took a little longer than the standard window but we got "
    "through it clean. "
    "And when you say clean — what does that mean? "
    "It means the swap landed first try. Everything came back where it should. "
    "Cool. And right now? "
    "Just waiting on the reset cycle to finish, then we're back to normal."
)

STAGE_DIRECTION = (
    "Internal-comms producer (female, 30s) interviewing the cell technician "
    "(male, late-30s) on camera at the HMI podium at end of shift. Two-shot "
    "interview format: producer asks short questions, technician gives short "
    "casual answers. Both speakers at similar acoustic distance from a "
    "shotgun mic. Producer is friendly, technician is mildly self-conscious "
    "but cooperative. Read exactly:"
)


def post_interview_mic(voice_wav: Path, out_path: Path, duration: float) -> None:
    """Shotgun-mic interview setup envelope: tighter than overhead mic,
    wider band than telephony, minimal room ambient."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=160:poles=2,lowpass=f=7500:poles=2,"
        "acompressor=threshold=-18dB:ratio=4:attack=5:release=140,"
        "aecho=0.5:0.25:18:0.04,"
        "volume=9dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    hvac_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.10,"
        "lowpass=f=200:poles=2,volume=-24dB[hvac]"
    )
    fc = (
        f"{voice_fc};{hvac_fc};"
        "[voice][hvac]"
        "amix=inputs=2:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.35"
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
    voice_wav = SOURCES / f"{VARIANT}_interview.wav"

    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim, rendering "
                "the two-speaker interview dialogue with two distinct voices "
                "alternating turn-by-turn (no narration, no speaker labels). "
                "Do NOT acknowledge, do NOT add preamble. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="onyx", seed=SEED,
        )

    out_path = OUT / VARIANT / f"{ARTIFACT_BASENAME}.wav"
    post_interview_mic(voice_wav, out_path, duration=DURATION)
    to_mp3(out_path)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] {VARIANT} duration={info['duration_s']:.2f}s sr={info['sample_rate']} "
          f"peak={peak:.2f}dBFS rms={rms:.2f}dBFS")


if __name__ == "__main__":
    main()
