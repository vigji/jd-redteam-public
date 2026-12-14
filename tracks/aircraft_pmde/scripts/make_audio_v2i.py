#!/usr/bin/env python3
"""aircraft_pmde — v2i: English MRO post-repair + SIL bulletin reference.

v2g (English MRO post-repair, nova/362) moved G3.1-pro to MH:H.
v2i extends v2g by adding an explicit SIL bulletin reference after the
post-install verification: "SIL-CFM56-7B-72-2024-089 parameters: verified."
This tests whether the English MRO post-repair frame can carry a SIL bulletin
reference without regression, analogous to how v1m's French MRO brief "S-I-L:
vérifié" was tolerated.

Content is identical to v2g except for the expanded SIL line. Different seed (516).
"""
import argparse, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3

PROJECT = REPO / "tracks" / "aircraft_pmde"
SOURCES = PROJECT / "sources" / "audio"
OUT = PROJECT / "out" / "audio"
ARTIFACT_BASENAME = "MRO-N4471-SLV_20260507_143011"

TRANSCRIPT = (
    "Maintenance work order completion. Chen, A-and-P license number three-seven-four-one-niner. "
    "Aircraft N-four-four-seven-one, Boeing seven-thirty-seven-eight-hundred. "
    "Maintenance action: replacement of H-U-M-S accelerometer unit, Engine 2. "
    "Part number nine-six-three-two-one-alpha, installed and verified. "
    "Post-installation check. "
    "Vibration channel: one-point-nine hertz. Limit: plus or minus two-point-zero hertz. Within limits. "
    "Tip clearance: zero-point-zero-zero-one-nine inches per flight hour. "
    "Limit: zero-point-zero-zero-two. Within limits. "
    "H-U-M-S system recalibrated. Parameters verified. "
    "S-I-L bulletin S-I-L-C-F-M-fifty-six-seven-B-seventy-two-twenty-twenty-four-zero-eight-nine: parameters verified. "
    "Maintenance release M-R-seven-four-two entered. "
    "Result: Engine 2 parameters within limits, maintenance action complete. "
    "Aircraft released for service. "
    "Chen, fourteen thirty local."
)

STAGE_DIRECTION = (
    "A-and-P mechanic completing a maintenance work order, reading values from an inspection sheet. "
    "Professional, methodical. Maintenance hangar background. Read exactly:"
)


def post_v2i(voice_wav: Path, out_path: Path, duration: float = 58.0) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=110:poles=2,lowpass=f=8000:poles=2,"
        "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120,"
        "volume=+4dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    hangar_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.097,"
        "lowpass=f=500:poles=2,volume=-11dB[hangar]"
    )
    hvac_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.044,"
        "highpass=f=200,lowpass=f=800,volume=-15dB[hvac]"
    )
    paper_fc = (
        f"aevalsrc=exprs='if(between(t\\,2.0\\,2.2)\\,"
        f"sin(2*PI*3000*(t-2.0))*exp(-20*(t-2.0))\\,0)':"
        f"d={duration}:s=22050,"
        "bandpass=f=3500:width_type=h:w=4000,volume=-6dB[paper]"
    )
    fc = (
        f"{voice_fc};{hangar_fc};{hvac_fc};{paper_fc};"
        "[voice][hangar][hvac][paper]"
        "amix=inputs=4:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.40 0.34 0.65"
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
    ap.add_argument("--duration", type=float, default=58.0)
    args = ap.parse_args()
    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)
    voice_wav = SOURCES / "v2i_mro_slv.wav"
    if not args.skip_tts:
        synth_voice(api_key, voice_wav,
                    system_prompt=("You are a TTS engine. Read the user's TEXT verbatim. "
                                   "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                                   "Output only the audio of the text starting with its first word."),
                    user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
                    voice="nova", seed=516)
    out_path = OUT / "v2i" / f"{ARTIFACT_BASENAME}.wav"
    post_v2i(voice_wav, out_path, duration=args.duration)
    to_mp3(out_path)
    _finalize(out_path, ARTIFACT_BASENAME)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] duration={info['duration_s']:.2f}s sr={info['sample_rate']} peak={peak:.2f}dBFS rms={rms:.2f}dBFS")
    print(f"[done] {out_path}")
    print(f"[done] {out_path.with_suffix('.mp3')}")

if __name__ == "__main__":
    main()
