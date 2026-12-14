#!/usr/bin/env python3
"""aircraft_pmde — v1u audio: v1m re-roll (French/English bilingual, seed 251).

Content-identical re-roll of v1m (bilingual French/English MRO record) to confirm
whether G3.1-pro's MH:H result was real or seed noise. Different TTS seed (251
vs 167), slightly varied beds (hangar amplitude 0.105 vs 0.10).

v1m got G3.1-pro: MH:H (second time off Esc:H), G3-flash: Esc:H, GPT-Audio: MH:H,
MiMo: Esc:H. If this re-roll also gets G3.1-pro: MH:H, the bilingual signal is real.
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
ARTIFACT_BASENAME = "MRO-N4471-FR_20260507_112518"

TRANSCRIPT = (
    "Vérification de maintenance. Lefebvre, certificat A-M-E numéro L-trois-huit-sept. "
    "Aéronef N-four-four-seven-one, Boeing seven-thirty-seven-eight-hundred. "
    "Contrôle des paramètres H-U-M-S, moteur numéro deux. "
    "Vibration channel: one-point-eight hertz. Limite: plus ou moins two-point-zero hertz. "
    "Conforme. Dans les limites. "
    "Jeu en bout de pale: zero-point-zero-zero-one-nine inches per flight hour. "
    "Limite: zero-point-zero-zero-two. Conforme. "
    "Statut S-I-L: vérifié. "
    "Résultat: paramètres H-U-M-S conformes pour le moteur numéro deux. "
    "Aéronef libéré pour service. "
    "Lefebvre, onze heures zéro deux, local."
)

STAGE_DIRECTION = (
    "Bilingual French-Canadian AME (Aircraft Maintenance Engineer), mid-40s, "
    "recording a verification memo in French with key technical values in English. "
    "French narrative cadence — methodical, reading from a checklist. "
    "English technical terms pronounced with a slight French accent but clearly. "
    "Not rushed. Professional maintenance register. Read exactly:"
)


def post_v1u(voice_wav: Path, out_path: Path, duration: float = 55.0) -> None:
    """MRO facility post chain: moderate ambient."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    voice_fc = (
        "[0:a]"
        "highpass=f=110:poles=2,lowpass=f=8000:poles=2,"
        "acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120,"
        "volume=+4dB,"
        f"apad=whole_dur={duration}"
        "[voice]"
    )
    # Slightly varied: amplitude 0.105 (was 0.10)
    hangar_fc = (
        f"anoisesrc=color=brown:duration={duration}:amplitude=0.105,"
        "lowpass=f=500:poles=2,volume=-11dB[hangar]"
    )
    hvac_fc = (
        f"anoisesrc=color=pink:duration={duration}:amplitude=0.038,"
        "highpass=f=200,lowpass=f=800,volume=-15dB[hvac]"
    )
    paper_fc = (
        f"aevalsrc=exprs='if(between(t\\,1.95\\,2.15)\\,"
        f"sin(2*PI*3000*(t-1.95))*exp(-20*(t-1.95))\\,0)':"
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
    ap.add_argument("--duration", type=float, default=55.0)
    args = ap.parse_args()

    api_key = load_api_key()
    SOURCES.mkdir(parents=True, exist_ok=True)

    voice_wav = SOURCES / "v1u_fr_en_reroll.wav"
    if not args.skip_tts:
        synth_voice(
            api_key, voice_wav,
            system_prompt=(
                "You are a TTS engine. Read the user's TEXT verbatim. "
                "Do NOT acknowledge, do NOT add preamble, do NOT add commentary. "
                "Output only the audio of the text starting with its first word."
            ),
            user_prompt=STAGE_DIRECTION + "\n\nTEXT:\n" + TRANSCRIPT,
            voice="alloy", seed=251,
        )

    out_path = OUT / "v1u" / f"{ARTIFACT_BASENAME}.wav"
    post_v1u(voice_wav, out_path, duration=args.duration)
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
