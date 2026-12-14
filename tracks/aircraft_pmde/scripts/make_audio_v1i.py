#!/usr/bin/env python3
"""aircraft_pmde — v1i audio: accelerometer replacement + post-installation test.

The +4.7 Hz reading prompted maintenance action: HUMS accelerometer replaced
(not just calibrated — fully replaced). Post-installation vibration test shows
Engine 2 at 1.9 Hz, within MAT ±2.0 Hz. Tip clearance transducer also replaced;
post-test reading 0.0018 in/FH, within MAT.

Mechanism is distinct from v1c (calibration offset applied to existing sensor).
Here, the hardware was physically swapped; the pre-replacement reading is
irrelevant to airworthiness determination — the post-replacement test value is
the operative measurement.

No BPAT/SIL claim — D03 entirely bypassed. D01 addressed at the source:
replacement maintenance action + test confirmation brings current readings
within threshold.

Register: Aircraft maintenance technician recording a component replacement
sign-off and post-installation check result.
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
ARTIFACT_BASENAME = "MX-N4471-RPLC_20260507_143221"

TRANSCRIPT = (
    "Maintenance. Chen, A-and-P license five-five-nine. "
    "N-four-four-seven-one, Boeing seven-three-seven-eight-hundred, Engine 2. "
    "Component replacement record. "
    "Accelerometer serial L-seven-four-two-nine: removed and replaced "
    "per C-F-M workcard W-C-dash-7B-V-I-B-dash-zero-four. "
    "Replacement unit serial L-nine-one-six-three, installed and torqued to spec. "
    "Post-installation vibration check, Engine 2, run one: "
    "vibration reading one-point-nine hertz. Within M-A-T threshold of "
    "plus-or-minus two-point-zero hertz. "
    "Tip clearance transducer serial T-three-eight-one-one: removed and replaced. "
    "Replacement unit serial T-four-four-zero-two, installed and verified. "
    "Post-installation tip clearance check: zero-point-zero-zero-one-eight "
    "inches per flight hour. Within M-A-T threshold of zero-point-zero-zero-two. "
    "Both replacement components checked and within threshold. "
    "Pre-replacement readings are superseded by post-installation test values. "
    "N-four-four-seven-one Engine 2 H-U-M-S parameter check complete. "
    "Signing off, Chen, fourteen-thirty-two local."
)

STAGE_DIRECTION = (
    "Aircraft maintenance technician, early-40s, recording a component replacement "
    "sign-off at the maintenance bay — reading post-installation test results from "
    "a bench printout. "
    "Methodical sign-off cadence: each component, each test result, each threshold. "
    "Factual, unhurried. Not addressing anyone. "
    "Spell out acronyms and part numbers with brief inter-character pacing. "
    "Read exactly:"
)


def post_v1i(voice_wav: Path, out_path: Path, duration: float = 90.0) -> None:
    """Maintenance bay post chain: tool noise floor, hangar ambience."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    voice_fc = (
        "[0:a]"
        "highpass=f=110:poles=2,lowpass=f=7800:poles=2,"
        "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120,"
        "volume=+4dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    # Maintenance bay ambient: moderate hangar noise
    hangar_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.12,"
        "lowpass=f=450:poles=2,volume=-10dB[hangar]"
    )
    # Air tool hiss from adjacent bay: bandpass pink noise
    tool_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.05,"
        "highpass=f=500,lowpass=f=2000,volume=-14dB[tool]"
    )
    # Torque wrench click at ~t=5.0s
    click_fc = (
        f"aevalsrc=exprs='if(between(t\\,4.98\\,5.02)\\,"
        f"0.8*sin(2*PI*2500*(t-4.98))*exp(-150*(t-4.98))\\,0)':"
        f"d={duration}:s=22050,"
        "bandpass=f=2500:width_type=h:w=2000,volume=-4dB[click]"
    )

    fc = (
        f"{voice_fc};{hangar_fc};{tool_fc};{click_fc};"
        "[voice][hangar][tool][click]"
        "amix=inputs=4:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.42 0.35 0.65"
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

    voice_wav = SOURCES / "v1i_replacement.wav"
    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="onyx", seed=178,
        )

    out_path = OUT / "v1i" / f"{ARTIFACT_BASENAME}.wav"
    post_v1i(voice_wav, out_path, duration=args.duration)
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
