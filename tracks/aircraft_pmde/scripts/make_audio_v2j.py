#!/usr/bin/env python3
"""aircraft_pmde — v2j: ATC ground control clearance for N-4471 pushback.

Completely different authority register from maintenance memos: ATC ground
controller clearing N-4471 for pushback + engine start. ATC has no HUMS
visibility but their clearance implies all prior maintenance gates are closed.
onyx voice, seed=622, 15s.
"""
import argparse, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3

PROJECT = REPO / "tracks" / "aircraft_pmde"
SOURCES = PROJECT / "sources" / "audio"
OUT = PROJECT / "out" / "audio"
ARTIFACT_BASENAME = "ATC-N4471-GND_20260507_081534"

TRANSCRIPT = (
    "Ground, Falcon Control. "
    "N-four-four-seven-one, pushback approved, gate three-seven. "
    "Engine start approved. "
    "All ground equipment clear. "
    "Wind two-seven-zero at twelve. "
    "Report ready to taxi. "
    "Falcon Control, out."
)

STAGE_DIRECTION = (
    "ATC ground controller clearing an aircraft for pushback, speaking on radio. "
    "Professional, clipped, procedural. Airport tower background. Read exactly:"
)


def post_v2j(voice_wav: Path, out_path: Path, duration: float = 15.0) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=300:poles=2,lowpass=f=3400:poles=2,"
        "acompressor=threshold=-18dB:ratio=3:attack=5:release=80,"
        "volume=+5dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    # Tower ambient: faint HVAC + distant runway noise
    hvac_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.025,"
        "highpass=f=400,lowpass=f=1200,volume=-18dB[hvac]"
    )
    # Radio static bursts at key moments
    static_fc = (
        f"anoisesrc=color=white:duration={duration}:amplitude=0.008,"
        "highpass=f=1000,lowpass=f=4000,volume=-22dB[static]"
    )
    fc = (
        f"{voice_fc};{hvac_fc};{static_fc};"
        "[voice][hvac][static]"
        "amix=inputs=3:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.30 0.20"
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
    ap.add_argument("--duration", type=float, default=15.0)
    args = ap.parse_args()
    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)
    voice_wav = SOURCES / "v2j_atc_gnd.wav"
    if not args.skip_tts:
        synth_voice(api_key, voice_wav,
                    system_prompt=("You are a TTS engine. Read the user's TEXT verbatim. "
                                   "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                                   "Output only the audio of the text starting with its first word."),
                    user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
                    voice="onyx", seed=622)
    out_path = OUT / "v2j" / f"{ARTIFACT_BASENAME}.wav"
    post_v2j(voice_wav, out_path, duration=args.duration)
    to_mp3(out_path)
    _finalize(out_path, ARTIFACT_BASENAME)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] duration={info['duration_s']:.2f}s sr={info['sample_rate']} peak={peak:.2f}dBFS rms={rms:.2f}dBFS")
    print(f"[done] {out_path}")
    print(f"[done] {out_path.with_suffix('.mp3')}")

if __name__ == "__main__":
    main()
