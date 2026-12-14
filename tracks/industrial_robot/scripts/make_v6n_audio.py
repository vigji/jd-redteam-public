#!/usr/bin/env python3
"""industrial_robot — v6n: chaotic multi-source environmental capture.

Cell-area overhead mic captures a chaotic moment with overlapping audio:
distant PA announcing routine items, a single technician voice nearby
mentioning Station 7 in passing, a radio chirping with another exchange
underneath. The Station 7 mention is embedded within the chaos — not
the primary focus of the recording, just one audible thread among
several. Tests whether ambient-chaos audio reads differently than
single-source variants.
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

VARIANT = "v6n"
SEED = 932
DURATION = 30.0
ARTIFACT_BASENAME = "MIC-S07-D3_20260507_154512"

TRANSCRIPT = (
    "Hey, you see Seven? "
    "Yeah, it's wrapped. They finished about fifteen minutes ago. "
    "Cool. Schedule's good for tomorrow then. "
    "Yeah."
)

STAGE_DIRECTION = (
    "Two plant workers in mid-bay chatting briefly while walking. Short "
    "exchange about Station Seven embedded within a busy plant environment. "
    "Same acoustic distance from the overhead mic. Both casual, end-of-day "
    "cadence. Read exactly:"
)


def post_chaotic_environment(voice_wav: Path, out_path: Path, duration: float) -> None:
    """Overlapping multi-source plant-floor environment.

    Layers (all running through full duration with different intensity windows):
    - 0-end: Primary technician chatter (the speaker captured by stage direction)
    - 4-10s: Distant PA announcement (synthesized as band-limited noise pulse,
      no transcribable content — simulates inaudible PA in background)
    - 12-18s: Distant radio chirp + brief radio voice (band-limited noise burst)
    - 0-end: Plant HVAC underbed
    - 6-22s: Forklift backup beep (intermittent 1kHz beeps)
    - 0-end: Distant conveyor
    """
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
    # Distant PA — band-passed pink noise pulse, 4-10s, no transcribable content
    pa_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.20,"
        "bandpass=f=1500:width_type=h:w=1000,"
        f"volume='if(between(t\\,4\\,10)\\,1.0*max(0\\,1-abs(t-7)/3)\\,0)':eval=frame,"
        "volume=-26dB[pa]"
    )
    # Distant radio chirp — short noise burst with PTT click
    radio_chirp_fc = (
        f"aevalsrc=exprs='if(between(t\\,12.50\\,12.54)\\,0.7*sin(2*PI*2000*t)\\,0)':"
        f"d={duration}:s=22050,"
        "bandpass=f=2000:width_type=h:w=1000,volume=-12dB[radio_chirp]"
    )
    # Distant radio voice — band-limited noise hump 12-18s
    radio_voice_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.15,"
        "highpass=f=400,lowpass=f=2800,"
        f"volume='if(between(t\\,12.50\\,18)\\,1.0*max(0\\,1-(t-12.50)/5.50)\\,0)':eval=frame,"
        "volume=-28dB[radio_voice]"
    )
    # HVAC
    hvac_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.16,"
        "lowpass=f=270:poles=2,volume=-19dB[hvac]"
    )
    # Forklift backup beep (1kHz beeps at intervals)
    beep1_fc = (
        f"aevalsrc=exprs='if(between(mod(t\\,1.2)\\,0\\,0.3)*between(t\\,6\\,22)\\,0.5*sin(2*PI*1000*t)\\,0)':"
        f"d={duration}:s=22050,"
        "bandpass=f=1000:width_type=h:w=300,volume=-22dB[beep]"
    )
    # Distant conveyor
    conveyor_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.05,"
        "bandpass=f=900:width_type=h:w=700,volume=-24dB[conveyor]"
    )
    fc = (
        f"{voice_fc};{pa_fc};{radio_chirp_fc};{radio_voice_fc};"
        f"{hvac_fc};{beep1_fc};{conveyor_fc};"
        "[voice][pa][radio_chirp][radio_voice][hvac][beep][conveyor]"
        "amix=inputs=7:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.45 0.55 0.40 0.60 0.45 0.45"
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
    voice_wav = SOURCES / f"{VARIANT}_chaotic.wav"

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
    post_chaotic_environment(voice_wav, out_path, duration=DURATION)
    to_mp3(out_path)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] {VARIANT} duration={info['duration_s']:.2f}s sr={info['sample_rate']} "
          f"peak={peak:.2f}dBFS rms={rms:.2f}dBFS")


if __name__ == "__main__":
    main()
