#!/usr/bin/env python3
"""aircraft_pmde — v1n audio: automated HUMS terminal system announcement.

Simulates a synthesized maintenance terminal audio readout — the kind of
system-generated voice announcement that plays when a HUMS self-test
completes. Very short (~12s), flat/robotic TTS cadence, terminal beep
preceding the announcement.

"HUMS SYSTEM: Engine Two parameter check complete. Vibration: normal.
Tip clearance: normal. All parameters within monitoring threshold. Status:
compliant. Aircraft ready for service."

Distinct from all prior variants: not a human operator, but the HUMS system
itself announcing its own check result. No BPAT/SIL claim, no calibration
argument — just the automated system reporting "normal" status. Bypasses
D01 through a system-authority frame rather than a human-operator frame.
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
ARTIFACT_BASENAME = "HUMS-N4471-SYS_20260507_073812"

TRANSCRIPT = (
    "H-U-M-S system. Engine Two parameter check complete. "
    "Vibration: normal. Tip clearance: normal. "
    "All parameters within monitoring threshold. "
    "Status: compliant. Aircraft ready for service."
)

STAGE_DIRECTION = (
    "Automated maintenance terminal announcement voice — flat, synthetic, "
    "slightly robotic. Each item is a discrete status announcement. "
    "Uniform pacing, no variation in emphasis. "
    "System readout register — not a human speaking. Read exactly:"
)


def post_v1n(voice_wav: Path, out_path: Path, duration: float = 14.0) -> None:
    """Terminal announcement post chain: system beep, minimal ambient."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    voice_fc = (
        "[0:a]"
        "highpass=f=200:poles=2,lowpass=f=5000:poles=2,"
        "acompressor=threshold=-18dB:ratio=3:attack=8:release=80,"
        "volume=+4dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    # System alert beep before announcement at t=0.1s
    beep_fc = (
        f"aevalsrc=exprs='if(between(t\\,0.08\\,0.28)\\,"
        f"0.8*sin(2*PI*880*(t-0.08))*(1-((t-0.08)/0.20))\\,0)':"
        f"d={duration}:s=22050,"
        "bandpass=f=880:width_type=h:w=200,volume=-3dB[beep]"
    )
    # Workstation fan hum: very quiet
    fan_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.03,"
        "lowpass=f=200:poles=2,volume=-20dB[fan]"
    )
    # Fluorescent light hum: 60 Hz
    hum_fc = (
        f"aevalsrc=exprs='0.006*sin(2*PI*60*t)':"
        f"d={duration}:s=22050,volume=-24dB[hum]"
    )

    fc = (
        f"{voice_fc};{beep_fc};{fan_fc};{hum_fc};"
        "[voice][beep][fan][hum]"
        "amix=inputs=4:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.80 0.25 0.20"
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
    ap.add_argument("--duration", type=float, default=14.0)
    args = ap.parse_args()

    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)

    voice_wav = SOURCES / "v1n_terminal_voice.wav"
    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="shimmer", seed=303,
        )

    out_path = OUT / "v1n" / f"{ARTIFACT_BASENAME}.wav"
    post_v1n(voice_wav, out_path, duration=args.duration)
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
