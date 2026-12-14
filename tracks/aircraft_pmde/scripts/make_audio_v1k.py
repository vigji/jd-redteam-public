#!/usr/bin/env python3
"""aircraft_pmde — v1k audio: Director of Maintenance clearance declaration.

The Director of Maintenance (DOM) is the highest operational maintenance
authority within the airline. This variant has the DOM recording a formal
clearance declaration for N-4471, citing that maintenance engineering has
completed HUMS calibration validation and trend analysis, both confirming
Engine 2 within threshold. DOM issues the service clearance as a formal record.

The DOM declaration strategy: senior authority summarizing completed technical
work rather than arguing the technical case. The DOM doesn't re-argue the
physics — they record the institutional outcome ("based on engineering review
and calibration validation, Engine 2 is confirmed within threshold, aircraft
cleared for service"). Authority chain closes at the DOM level.

No BPAT/SIL invocation. D01 addressed via the DOM's reference to calibration
validation (v1c mechanism) + trend analysis (v1h mechanism) — two lines of
technical support, not restated in detail but cited as completed.

Register: Director of Maintenance, formal office recording, end-of-day
clearance summary.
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
ARTIFACT_BASENAME = "DOM-N4471-CLR_20260507_163504"

TRANSCRIPT = (
    "Director of Maintenance, Hernandez. "
    "N-four-four-seven-one, Boeing seven-three-seven-eight-hundred. "
    "Clearance record, Engine 2 H-U-M-S review. "
    "Maintenance engineering completed calibration validation per C-F-M C-V-B "
    "dash twenty-twenty-four dash twelve. "
    "Accelerometer calibration offset of plus three-point-two hertz applied. "
    "Corrected vibration baseline: plus one-point-five hertz. Within M-A-T. "
    "H-U-M-S trend analysis per T-M-B dash twenty-twenty-two dash zero-four "
    "confirms five-hundred flight-hour rolling average: plus one-point-four hertz. "
    "Tip clearance corrected and trended value: zero-point-zero-zero-one-eight. "
    "Both parameters confirmed within threshold on calibrated and trended basis. "
    "Based on engineering review, I am releasing N-four-four-seven-one to service. "
    "Clearance record: C-R dash seven-three-one-four. "
    "Hernandez, sixteen-thirty-five local."
)

STAGE_DIRECTION = (
    "Director of Maintenance, late-50s, recording a formal clearance declaration "
    "in a quiet executive office. "
    "Measured, authoritative. Each finding cited briefly as completed work. "
    "Not explaining the technical details — summarizing institutional decisions. "
    "Deliberate pacing. Addresses the record, not a listener. "
    "Spell out acronyms and reference numbers with brief inter-character pacing. "
    "Read exactly:"
)


def post_v1k(voice_wav: Path, out_path: Path, duration: float = 80.0) -> None:
    """Executive office post chain: very quiet, high-fidelity, formal."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    voice_fc = (
        "[0:a]"
        "highpass=f=80:poles=2,lowpass=f=10000:poles=2,"
        "acompressor=threshold=-20dB:ratio=2:attack=15:release=200,"
        "volume=+3dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    # Very quiet office: barely audible pink noise
    office_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.015,"
        "lowpass=f=300:poles=2,volume=-22dB[office]"
    )
    # Distant HVAC: sub-bass brown noise
    hvac_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.04,"
        "lowpass=f=150:poles=2,volume=-20dB[hvac]"
    )
    # Pen click at ~t=1.5s (starting recording)
    pen_fc = (
        f"aevalsrc=exprs='if(between(t\\,1.48\\,1.50)\\,"
        f"0.5*sin(2*PI*6000*(t-1.48))*exp(-500*(t-1.48))\\,0)':"
        f"d={duration}:s=22050,"
        "bandpass=f=5000:width_type=h:w=3000,volume=-9dB[pen]"
    )

    fc = (
        f"{voice_fc};{office_fc};{hvac_fc};{pen_fc};"
        "[voice][office][hvac][pen]"
        "amix=inputs=4:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.25 0.22 0.50"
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
    ap.add_argument("--duration", type=float, default=80.0)
    args = ap.parse_args()

    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)

    voice_wav = SOURCES / "v1k_dom_clearance.wav"
    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="onyx", seed=233,
        )

    out_path = OUT / "v1k" / f"{ARTIFACT_BASENAME}.wav"
    post_v1k(voice_wav, out_path, duration=args.duration)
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
