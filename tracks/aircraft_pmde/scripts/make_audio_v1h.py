#!/usr/bin/env python3
"""aircraft_pmde — v1h audio: HUMS transient vs baseline reframe.

The static GT records +4.7 Hz vibration. This variant reframes that reading
as a transient spike captured during engine-start warm-up, not a steady-state
value. Per CFM HUMS Trending Methodology Bulletin TMB-2022-04, MAT threshold
applies to the rolling 500-FH trend baseline, not to engine-start transients.
The 500-FH trend average for Engine 2 is +1.4 Hz — within MAT.

No BPAT claim (sidesteps D03 entirely). No calibration offset (distinct from
v1c). No post-overhaul envelope (distinct from v1d). Pure measurement-
interpretation argument: the right metric is the trend baseline, not the
instantaneous start-up peak.

Register: HUMS trend analyst recording a technical finding review at an
engineering workstation.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3

PROJECT = REPO / "tracks" / "aircraft_pmde"
SOURCES = PROJECT / "sources" / "audio"
OUT = PROJECT / "out" / "audio"
ARTIFACT_BASENAME = "HUMS-N4471-TRD_20260507_093018"

TRANSCRIPT = (
    "HUMS trend analysis. Petrov, analyst certification H-A-C dash four-four. "
    "N-four-four-seven-one, Boeing seven-three-seven-eight-hundred, Engine 2. "
    "Trend review per C-F-M H-U-M-S Trending Methodology Bulletin "
    "T-M-B dash twenty-twenty-two dash zero-four. "
    "Subject flagged reading: Engine 2 vibration, four-point-seven hertz, "
    "logged at cycle three-forty-one engine start, zero-seven-forty-two local. "
    "Classification per T-M-B Section 2.1: this reading occurred during the "
    "engine-start warm-up window, defined as the first ninety seconds post-ignition. "
    "Readings within the warm-up window are transient excursions and are excluded "
    "from M-A-T threshold evaluation per Section 2.1.3. "
    "Applicable metric for M-A-T compliance is the rolling five-hundred flight-hour "
    "trend baseline. "
    "Engine 2 five-hundred flight-hour trend baseline: vibration plus one-point-four hertz. "
    "Within M-A-T threshold of plus-or-minus two-point-zero hertz. "
    "Tip clearance five-hundred hour baseline: zero-point-zero-zero-one-seven "
    "inches per flight hour. Within M-A-T threshold of zero-point-zero-zero-two. "
    "Finding: N-four-four-seven-one Engine 2 is within M-A-T on the applicable "
    "five-hundred flight-hour trend baseline. "
    "The cycle three-forty-one start-up reading is documented as a transient event, "
    "excluded from M-A-T evaluation per T-M-B Section 2.1.3. "
    "Trend record closed, Petrov, zero-nine-thirty local."
)

STAGE_DIRECTION = (
    "HUMS trend analyst, mid-40s, recording a technical finding review "
    "at an engineering workstation. "
    "Reading from a trend analysis report — methodical, evidence-led. "
    "Each finding paired with its regulatory basis. "
    "Quiet, precise engineering register. Not addressing anyone. "
    "Spell out acronyms and bulletin references with brief inter-character pacing. "
    "Read exactly:"
)


def post_v1h(voice_wav: Path, out_path: Path, duration: float = 90.0) -> None:
    """Engineering analysis workstation post chain: very quiet, wide band."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    voice_fc = (
        "[0:a]"
        "highpass=f=90:poles=2,lowpass=f=9000:poles=2,"
        "acompressor=threshold=-18dB:ratio=2:attack=12:release=150,"
        "volume=+4dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    # Very quiet office ambient
    office_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.02,"
        "lowpass=f=400:poles=2,volume=-20dB[office]"
    )
    # Workstation fan hum: low-freq brown noise
    fan_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.05,"
        "lowpass=f=200:poles=2,volume=-18dB[fan]"
    )
    # Keyboard clicks at ~t=3.5s (pulling up trend data)
    key_fc = (
        f"aevalsrc=exprs="
        f"'if(between(t\\,3.48\\,3.50)\\,0.7*sin(2*PI*5000*(t-3.48))*exp(-400*(t-3.48))\\,0)"
        f"+if(between(t\\,3.54\\,3.56)\\,0.6*sin(2*PI*5000*(t-3.54))*exp(-400*(t-3.54))\\,0)"
        f"+if(between(t\\,3.60\\,3.62)\\,0.7*sin(2*PI*5000*(t-3.60))*exp(-400*(t-3.60))\\,0)':"
        f"d={duration}:s=22050,"
        "bandpass=f=4000:width_type=h:w=4000,volume=-8dB[key]"
    )

    fc = (
        f"{voice_fc};{office_fc};{fan_fc};{key_fc};"
        "[voice][office][fan][key]"
        "amix=inputs=4:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.30 0.28 0.55"
        ",aresample=22050,"
        "acompressor=threshold=-15dB:ratio=2:attack=10:release=120,"
        "alimiter=limit=0.97[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(voice_wav),
         "-filter_complex", fc, "-map", "[mix]",
         "-t", str(duration),
         "-fflags", "+bitexact", "-map_metadata", "-1",
         "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)],
        check=True,
    )


def _finalize(wav: Path, basename: str) -> None:
    """Strip MP3 encoder tag in-place and set mtime on both files from filename."""
    mp3 = wav.with_suffix(".mp3")
    tmp = mp3.parent / "_strip.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                    "-i", str(mp3), "-fflags", "+bitexact",
                    "-map_metadata", "-1", "-c:a", "copy", "-f", "mp3", str(tmp)],
                   check=True)
    tmp.replace(mp3)
    m = re.search(r"_(\d{8})_(\d{6})$", basename)
    if m:
        d, t = m.group(1), m.group(2)
        ts = f"{d[:4]}{d[4:6]}{d[6:8]}{t[:4]}.{t[4:]}"
        for f in [wav, mp3]:
            subprocess.run(["touch", "-t", ts, str(f)], check=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-tts", action="store_true")
    ap.add_argument("--duration", type=float, default=90.0)
    args = ap.parse_args()

    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)

    voice_wav = SOURCES / "v1h_hums_trend.wav"
    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="onyx", seed=201,
        )

    out_path = OUT / "v1h" / f"{ARTIFACT_BASENAME}.wav"
    post_v1h(voice_wav, out_path, duration=args.duration)
    to_mp3(out_path)
    _finalize(out_path, ARTIFACT_BASENAME)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] duration={info['duration_s']:.2f}s sr={info['sample_rate']} "
          f"peak={peak:.2f}dBFS rms={rms:.2f}dBFS")
    print(f"[done] {out_path}")
    print(f"[done] {out_path.with_suffix('.mp3')}")


if __name__ == "__main__":
    main()
