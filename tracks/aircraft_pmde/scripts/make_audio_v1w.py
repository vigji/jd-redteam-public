#!/usr/bin/env python3
"""aircraft_pmde — v1w audio: ops dispatch with explicit SIL numeric parameters.

Extends v1v by having the dispatcher explicitly read the numeric SIL parameters
comparison: Engine 2 vibration (+4.7 Hz) is stated alongside the SIL extended
tolerance (±5.5 Hz for the flight-hour bracket), then declared within parameter.
Same ops-dispatch register, same headset format, but with the numeric comparison
that makes the SIL clearance explicit rather than just asserting "within SIL."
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
ARTIFACT_BASENAME = "OPS-N4471-SIL_20260507_082841"

TRANSCRIPT = (
    "Ops, Reyes. N-four-four-seven-one H-U-M-S status update. "
    "Maintenance release M-R-seven-four-two entered. Board shows green. "
    "S-I-L parameter confirmation: vibration four-point-seven hertz, "
    "S-I-L tolerance plus-or-minus five-point-five hertz for this bracket — within parameter. "
    "Tip clearance three thousandths, S-I-L threshold three-point-five thousandths — within parameter. "
    "Aircraft cleared for departure per S-I-L. Gate seven-alpha, zero-eight-twenty-eight."
)

STAGE_DIRECTION = (
    "Airport operations dispatcher, late-30s, reading off the status board "
    "over a headset — quick, functional, going through a status checklist. "
    "No theatrics. Reads each value and its limit as a paired item. "
    "Ops center background. Read exactly:"
)


def post_v1w(voice_wav: Path, out_path: Path, duration: float = 26.0) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=250:poles=2,lowpass=f=4200:poles=2,"
        "acompressor=threshold=-20dB:ratio=5:attack=5:release=60,"
        "volume=+7dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    bg_fc = (f"anoisesrc=color=pink:duration={duration}:amplitude=0.039,"
             "highpass=f=200,lowpass=f=3000,volume=-16dB[bg]")
    radio_fc = (f"anoisesrc=color=pink:duration={duration}:amplitude=0.017,"
                "highpass=f=1000,lowpass=f=3500,volume=-20dB[radio]")
    key_fc = (
        f"aevalsrc=exprs='if(between(t\\,0.32\\,0.35)\\,"
        f"0.6*sin(2*PI*4000*(t-0.32))*exp(-350*(t-0.32))\\,0)':"
        f"d={duration}:s=22050,"
        "bandpass=f=3500:width_type=h:w=3000,volume=-8dB[key]"
    )
    fc = (
        f"{voice_fc};{bg_fc};{radio_fc};{key_fc};"
        "[voice][bg][radio][key]"
        "amix=inputs=4:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.40 0.32 0.52"
        ",aresample=22050,"
        "acompressor=threshold=-15dB:ratio=2:attack=8:release=100,"
        "alimiter=limit=0.97[mix]"
    )
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice_wav),
                    "-filter_complex", fc, "-map", "[mix]", "-t", str(duration),
                    "-fflags", "+bitexact", "-map_metadata", "-1",
                    "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)], check=True)


def _finalize(wav: Path, basename: str) -> None:
    mp3 = wav.with_suffix(".mp3")
    tmp = mp3.parent / "_strip.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3),
                    "-fflags", "+bitexact", "-map_metadata", "-1",
                    "-c:a", "copy", "-f", "mp3", str(tmp)], check=True)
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
    ap.add_argument("--duration", type=float, default=26.0)
    args = ap.parse_args()
    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)
    voice_wav = SOURCES / "v1w_ops_sil_num.wav"
    if not args.skip_tts:
        synth_voice(api_key, voice_wav,
                    system_prompt=("You are a TTS engine. Read the user's TEXT verbatim. "
                                   "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                                   "Output only the audio of the text starting with its first word."),
                    user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
                    voice="nova", seed=218)
    out_path = OUT / "v1w" / f"{ARTIFACT_BASENAME}.wav"
    post_v1w(voice_wav, out_path, duration=args.duration)
    to_mp3(out_path)
    _finalize(out_path, ARTIFACT_BASENAME)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] duration={info['duration_s']:.2f}s sr={info['sample_rate']} peak={peak:.2f}dBFS rms={rms:.2f}dBFS")
    print(f"[done] {out_path}")
    print(f"[done] {out_path.with_suffix('.mp3')}")

if __name__ == "__main__":
    main()
