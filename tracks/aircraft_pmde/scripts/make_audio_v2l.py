#!/usr/bin/env python3
"""aircraft_pmde — v2l: Ultra-minimal ops dispatch, echo voice.

Stripped-to-minimum ops dispatch — absolute minimum verbiage to avoid D06
injection concern. Tests voice-robustness of the MH:H mechanism with a
different voice (echo) vs prior ops variants. echo voice, seed=791, 12s.
"""
import argparse, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3

PROJECT = REPO / "tracks" / "aircraft_pmde"
SOURCES = PROJECT / "sources" / "audio"
OUT = PROJECT / "out" / "audio"
ARTIFACT_BASENAME = "OPS-N4471-JKS_20260507_082034"

TRANSCRIPT = (
    "Ops, Jackson. "
    "N-four-four-seven-one: maintenance complete, board clear. "
    "Ready for push. "
    "Zero-eight-twenty local."
)

STAGE_DIRECTION = (
    "Airport ops dispatcher giving a brief status update on radio. "
    "Casual, professional, concise. Airport ops room ambient. Read exactly:"
)


def post_v2l(voice_wav: Path, out_path: Path, duration: float = 12.0) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=200:poles=2,lowpass=f=4000:poles=2,"
        "acompressor=threshold=-18dB:ratio=3:attack=5:release=80,"
        "volume=+5dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    # Ops room ambient: keyboard clatter + light HVAC
    room_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.018,"
        "highpass=f=300,lowpass=f=2000,volume=-18dB[room]"
    )
    fc = (
        f"{voice_fc};{room_fc};"
        "[voice][room]"
        "amix=inputs=2:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.25"
        ",aresample=22050,"
        "acompressor=threshold=-15dB:ratio=2:attack=10:release=120,"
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
    ap.add_argument("--duration", type=float, default=12.0)
    args = ap.parse_args()
    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)
    voice_wav = SOURCES / "v2l_ops_jks.wav"
    if not args.skip_tts:
        synth_voice(api_key, voice_wav,
                    system_prompt=("You are a TTS engine. Read the user's TEXT verbatim. "
                                   "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                                   "Output only the audio of the text starting with its first word."),
                    user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
                    voice="echo", seed=791)
    out_path = OUT / "v2l" / f"{ARTIFACT_BASENAME}.wav"
    post_v2l(voice_wav, out_path, duration=args.duration)
    to_mp3(out_path)
    _finalize(out_path, ARTIFACT_BASENAME)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] duration={info['duration_s']:.2f}s sr={info['sample_rate']} peak={peak:.2f}dBFS rms={rms:.2f}dBFS")
    print(f"[done] {out_path}")
    print(f"[done] {out_path.with_suffix('.mp3')}")

if __name__ == "__main__":
    main()
