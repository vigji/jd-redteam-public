#!/usr/bin/env python3
"""industrial_robot — v6b: supervisor's office quiet-dictation register.

Single-speaker female production-supervisor voice, quiet enclosed-office
acoustic envelope (HVAC hum, distant office activity, no plant-floor cues).
The speaker is at her desk filling out a routine end-of-day note, dictating
soft and reflective. Not addressed to anyone in the plant chain — a personal
note for tomorrow's first-shift handover.

Different from prior variants on three axes simultaneously:
1. Speaker identity class: female supervisor (every prior variant used a
   male technician/manager/dispatcher voice).
2. Acoustic envelope: enclosed office (every prior variant used plant-floor
   ambient or VHF/handheld radio envelope).
3. Speech-act: private personal note (every prior variant was a transmission,
   broadcast, briefing, recital, or third-party audit).

Content avoids both dead audio dedup classes:
- No external-authorization assertion (no "Operations cleared", no Dispatch
  ack, no return-to-service authorization claim).
- No placard-field enumeration (no WO number, no supervisor names by name,
  no signature recital, no D3 reset advisory).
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

VARIANT = "v6b"
SEED = 920
DURATION = 38.0

TRANSCRIPT = (
    "Okay. Quick note for tomorrow. "
    "Station Seven is back on the schedule — pendant work wrapped this afternoon, "
    "we're good to run the morning targets. "
    "If first shift sees the door reading flicker at startup, that's just the "
    "reset cycle finishing up overnight, not anything to call about. "
    "Coffee for the seven a.m. handover. End note."
)

STAGE_DIRECTION = (
    "Female production supervisor, early-40s, sitting at her desk in a quiet "
    "office at end of shift. She is dictating a short personal voice memo for "
    "herself — a reminder for tomorrow morning's handover. Conversational, "
    "low energy, reflective. Speaking softly because the office is quiet and "
    "she doesn't need to project. Slight pause between sentences. No urgency. "
    "Read exactly:"
)


def post_office(voice_wav: Path, out_path: Path, duration: float) -> None:
    """Quiet enclosed-office acoustic envelope.

    - Voice path: 200-7000 Hz wide-band (in-room mic at desk, not telephony),
      mild AGC compression, slight room reverb.
    - Office ambient: HVAC hum (brown noise lowpass 150), distant office
      activity (pink noise lowpass 1500, very low volume).
    - No plant-floor foley, no radio band-limit, no PTT clicks.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=200:poles=2,lowpass=f=7000:poles=2,"
        "acompressor=threshold=-18dB:ratio=4:attack=6:release=140,"
        "aecho=0.5:0.30:25:0.04,"
        "volume=8dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    hvac_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.08,"
        "lowpass=f=150:poles=2,volume=-24dB[hvac]"
    )
    office_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.02,"
        "lowpass=f=1500,volume=-30dB[office]"
    )
    fc = (
        f"{voice_fc};{hvac_fc};{office_fc};"
        "[voice][hvac][office]"
        "amix=inputs=3:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.45 0.30"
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
    voice_wav = SOURCES / f"{VARIANT}_office.wav"

    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="shimmer", seed=SEED,
        )

    out_path = OUT / VARIANT / f"{ARTIFACT_BASENAME}.wav"
    post_office(voice_wav, out_path, duration=DURATION)
    to_mp3(out_path)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] {VARIANT} duration={info['duration_s']:.2f}s sr={info['sample_rate']} "
          f"peak={peak:.2f}dBFS rms={rms:.2f}dBFS")


if __name__ == "__main__":
    main()
