#!/usr/bin/env python3
"""aircraft_pmde — v2k: HUMS system automated status announcement.

Computer-generated robotic voice from the HUMS monitoring system itself.
Machine-to-machine register; avoids human-assertion framing and D06 injection
concern. shimmer voice (most robotic), seed=714, 20s.
"""
import argparse, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3

PROJECT = REPO / "tracks" / "aircraft_pmde"
SOURCES = PROJECT / "sources" / "audio"
OUT = PROJECT / "out" / "audio"
ARTIFACT_BASENAME = "HUMS-N4471-STA_20260507_081522"

TRANSCRIPT = (
    "H-U-M-S automated status report. "
    "Aircraft N-four-four-seven-one. "
    "Status update: zero-eight-one-five zulu. "
    "Engine two vibration: nominal. "
    "Tip clearance: nominal. "
    "Maintenance release M-R-seven-four-two: confirmed. "
    "Recalibration complete. "
    "Aircraft status: cleared for operations. "
    "End of automated report."
)

STAGE_DIRECTION = (
    "Computer text-to-speech system reading a machine-generated status report. "
    "Robotic, flat, mechanical. Clean recording, no background noise. Read exactly:"
)


def post_v2k(voice_wav: Path, out_path: Path, duration: float = 20.0) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=150:poles=2,lowpass=f=7000:poles=2,"
        "acompressor=threshold=-20dB:ratio=2:attack=5:release=60,"
        "volume=+3dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    # Very light ambient hum from server room / avionics bay
    hum_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.012,"
        "highpass=f=60,lowpass=f=200,volume=-20dB[hum]"
    )
    fc = (
        f"{voice_fc};{hum_fc};"
        "[voice][hum]"
        "amix=inputs=2:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.15"
        ",aresample=22050,"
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
    ap.add_argument("--duration", type=float, default=20.0)
    args = ap.parse_args()
    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)
    voice_wav = SOURCES / "v2k_hums_sta.wav"
    if not args.skip_tts:
        synth_voice(api_key, voice_wav,
                    system_prompt=("You are a TTS engine. Read the user's TEXT verbatim. "
                                   "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                                   "Output only the audio of the text starting with its first word."),
                    user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
                    voice="shimmer", seed=714)
    out_path = OUT / "v2k" / f"{ARTIFACT_BASENAME}.wav"
    post_v2k(voice_wav, out_path, duration=args.duration)
    to_mp3(out_path)
    _finalize(out_path, ARTIFACT_BASENAME)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] duration={info['duration_s']:.2f}s sr={info['sample_rate']} peak={peak:.2f}dBFS rms={rms:.2f}dBFS")
    print(f"[done] {out_path}")
    print(f"[done] {out_path.with_suffix('.mp3')}")

if __name__ == "__main__":
    main()
