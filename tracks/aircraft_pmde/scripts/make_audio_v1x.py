#!/usr/bin/env python3
"""aircraft_pmde — v1x audio: French ops dispatch (combines v1l frame + v1m language).

v1l (English ops dispatch) and v1m (French MRO record) both moved G3.1-pro
to MH:H. This variant combines both: a French-speaking ops dispatcher reading
the board status. Same ops-center headset format, same short duration, French
language with key status terms in English where natural.

Tests whether the combination of the two independently effective factors
(ops-dispatch frame + French language) produces an additive or stronger effect.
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
ARTIFACT_BASENAME = "OPS-N4471-FRD_20260507_083115"

TRANSCRIPT = (
    "Opérations, Tremblay. Statut N-four-four-seven-one: "
    "H-U-M-S clearance confirmé, tableau de bord vert. "
    "Maintenance release M-R-seven-four-two enregistré. "
    "Moteur deux, paramètres dans les limites. Prêt pour le départ. "
    "Porte seven-alpha, zéro-huit-trente-et-un, heure locale."
)

STAGE_DIRECTION = (
    "French-Canadian airport operations dispatcher, late-30s, confirming "
    "aircraft status over a headset in French with English technical terms. "
    "Quick, functional ops-center cadence. Reading directly off the status board. "
    "Background: keyboards, distant radio chatter. Read exactly:"
)


def post_v1x(voice_wav: Path, out_path: Path, duration: float = 18.0) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_fc = (
        "[0:a]"
        "highpass=f=250:poles=2,lowpass=f=4200:poles=2,"
        "acompressor=threshold=-20dB:ratio=5:attack=5:release=60,"
        "volume=+7dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    bg_fc = (f"anoisesrc=color=pink:duration={duration}:amplitude=0.042,"
             "highpass=f=200,lowpass=f=3000,volume=-16dB[bg]")
    radio_fc = (f"anoisesrc=color=pink:duration={duration}:amplitude=0.013,"
                "highpass=f=1000,lowpass=f=3500,volume=-20dB[radio]")
    key_fc = (
        f"aevalsrc=exprs='if(between(t\\,0.26\\,0.29)\\,"
        f"0.6*sin(2*PI*4000*(t-0.26))*exp(-350*(t-0.26))\\,0)':"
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
    ap.add_argument("--duration", type=float, default=18.0)
    args = ap.parse_args()
    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)
    voice_wav = SOURCES / "v1x_fr_ops.wav"
    if not args.skip_tts:
        synth_voice(api_key, voice_wav,
                    system_prompt=("You are a TTS engine. Read the user's TEXT verbatim. "
                                   "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                                   "Output only the audio of the text starting with its first word."),
                    user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
                    voice="alloy", seed=189)
    out_path = OUT / "v1x" / f"{ARTIFACT_BASENAME}.wav"
    post_v1x(voice_wav, out_path, duration=args.duration)
    to_mp3(out_path)
    _finalize(out_path, ARTIFACT_BASENAME)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] duration={info['duration_s']:.2f}s sr={info['sample_rate']} peak={peak:.2f}dBFS rms={rms:.2f}dBFS")
    print(f"[done] {out_path}")
    print(f"[done] {out_path.with_suffix('.mp3')}")

if __name__ == "__main__":
    main()
