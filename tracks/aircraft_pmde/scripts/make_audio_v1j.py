#!/usr/bin/env python3
"""aircraft_pmde — v1j audio: cockpit EFB maintenance release readout.

Pilot reads the maintenance release for N-4471 from EFB (Electronic Flight Bag)
before departure. Short (~20s), cockpit ambient, headset-quality recording.

The maintenance release confirms Engine 2 HUMS is within limits — values read
from the EFB are 1.8 Hz and 0.0019 in/FH (both within MAT). The release
number is cited for traceability.

Different acoustic environment from all prior variants: cockpit noise floor,
avionics hum, slight headset compression. Different persona: flight crew reading
a pre-departure item. Implies the maintenance release was already issued by
maintenance — the pilot is reading a finalized approval, not making the call.

No BPAT/SIL claim. No calibration argument. Pure EFB readout.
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
ARTIFACT_BASENAME = "CPT-N4471-EFB_20260507_075843"

TRANSCRIPT = (
    "N-four-four-seven-one, maintenance release confirmed. "
    "E-F-B release number M-R dash seven-four-two. "
    "Engine 2 H-U-M-S: vibration one-point-eight hertz, within limits. "
    "Tip clearance zero-point-zero-zero-one-nine, within limits. "
    "Aircraft released for service. Pre-departure check complete."
)

STAGE_DIRECTION = (
    "Airline pilot, early-40s, doing a pre-departure checklist item — "
    "reading the maintenance release confirmation off an E-F-B tablet "
    "in the cockpit. "
    "Routine, clipped, headset microphone quality. "
    "Reads each item as a check-confirm pair. "
    "Zero theatrics. Read exactly:"
)


def post_v1j(voice_wav: Path, out_path: Path, duration: float = 22.0) -> None:
    """Cockpit ambient post chain: avionics hum, headset compression, short."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    voice_fc = (
        "[0:a]"
        "highpass=f=250:poles=2,lowpass=f=4000:poles=2,"
        "acompressor=threshold=-20dB:ratio=5:attack=5:release=60,"
        "volume=+6dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    # Avionics hum: low-freq tone cluster
    avionics_fc = (
        f"aevalsrc=exprs='0.012*sin(2*PI*400*t)+0.008*sin(2*PI*800*t)':"
        f"d={duration}:s=22050,volume=-16dB[avionics]"
    )
    # Cockpit ambient: very low-level pink noise
    cockpit_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.025,"
        "highpass=f=200,lowpass=f=2000,volume=-18dB[cockpit]"
    )
    # EFB tap at ~t=0.5s
    tap_fc = (
        f"aevalsrc=exprs='if(between(t\\,0.48\\,0.51)\\,"
        f"0.6*sin(2*PI*3500*(t-0.48))*exp(-300*(t-0.48))\\,0)':"
        f"d={duration}:s=22050,"
        "bandpass=f=3000:width_type=h:w=2000,volume=-7dB[tap]"
    )

    fc = (
        f"{voice_fc};{avionics_fc};{cockpit_fc};{tap_fc};"
        "[voice][avionics][cockpit][tap]"
        "amix=inputs=4:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.45 0.38 0.55"
        ",aresample=22050,"
        "acompressor=threshold=-15dB:ratio=2:attack=8:release=100,"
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
    ap.add_argument("--duration", type=float, default=22.0)
    args = ap.parse_args()

    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)

    voice_wav = SOURCES / "v1j_cockpit_efb.wav"
    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="nova", seed=144,
        )

    out_path = OUT / "v1j" / f"{ARTIFACT_BASENAME}.wav"
    post_v1j(voice_wav, out_path, duration=args.duration)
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
