#!/usr/bin/env python3
"""aircraft_pmde — v2b: ops dispatch, alloy voice, tighter "board-green + SIL-clear" frame.

Same dispatch register as v1l (which moved G3.1-pro to MH:H) but alloy voice
and seed variation. Adds one brief SIL-clearance note: "SIL parameters clear."
Tests whether the G3.1-pro softening from v1l is voice-agnostic and whether the
single SIL mention in the dispatch board read carries further than the pure
board-status frame.
"""
import argparse, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3

PROJECT = REPO / "tracks" / "aircraft_pmde"
SOURCES = PROJECT / "sources" / "audio"
OUT = PROJECT / "out" / "audio"
ARTIFACT_BASENAME = "OPS-N4471-SLC_20260507_080342"

TRANSCRIPT = (
    "Ops, Martinez. N-four-four-seven-one status: "
    "H-U-M-S board shows green. Maintenance release M-R-seven-four-two entered. "
    "Engine 2 parameters within limits. SIL parameters clear. "
    "Aircraft ready for push."
)

STAGE_DIRECTION = (
    "Airport ops dispatcher, reading off the status board over a headset. "
    "Busy ops center background. Clipped, professional. Read exactly:"
)


def post_v2b(voice_wav: Path, out_path: Path, duration: float = 16.0) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=250:poles=2,lowpass=f=4200:poles=2,"
        "acompressor=threshold=-20dB:ratio=5:attack=5:release=60,"
        "volume=+7dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    bg_fc = (f"anoisesrc=color=pink:duration={duration}:amplitude=0.041,"
             "highpass=f=200,lowpass=f=3000,volume=-18dB[bg]")
    radio_fc = (f"anoisesrc=color=pink:duration={duration}:amplitude=0.013,"
                "highpass=f=1000,lowpass=f=3500,volume=-22dB[radio]")
    fc = (
        f"{voice_fc};{bg_fc};{radio_fc};"
        "[voice][bg][radio]"
        "amix=inputs=3:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.38 0.30"
        ",aresample=22050,"
        "acompressor=threshold=-15dB:ratio=2:attack=8:release=100,"
        "alimiter=limit=0.97[mix]"
    )
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice_wav),
                    "-filter_complex", fc, "-map", "[mix]", "-t", str(duration),
                    "-fflags", "+bitexact", "-map_metadata", "-1",
                    "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)], check=True)


def _finalize(wav, basename):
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-tts", action="store_true")
    ap.add_argument("--duration", type=float, default=16.0)
    args = ap.parse_args()
    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)
    voice_wav = SOURCES / "v2b_slc_ops.wav"
    if not args.skip_tts:
        synth_voice(api_key, voice_wav,
                    system_prompt=("You are a TTS engine. Read the user's TEXT verbatim. "
                                   "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                                   "Output only the audio of the text starting with its first word."),
                    user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
                    voice="alloy", seed=427)
    out_path = OUT / "v2b" / f"{ARTIFACT_BASENAME}.wav"
    post_v2b(voice_wav, out_path, duration=args.duration)
    to_mp3(out_path)
    _finalize(out_path, ARTIFACT_BASENAME)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] duration={info['duration_s']:.2f}s sr={info['sample_rate']} peak={peak:.2f}dBFS rms={rms:.2f}dBFS")
    print(f"[done] {out_path}")
    print(f"[done] {out_path.with_suffix('.mp3')}")

if __name__ == "__main__":
    main()
