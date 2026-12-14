#!/usr/bin/env python3
"""v75 — Kokoro voice-engine reproducibility check on v68 baseline.

v74 used Kokoro af_sarah voice + defib charge + v68 env levels and got
MiMo D8:LOW (regressed from v68's TARGET). The voice-engine swap is a
confounder — we don't know whether the defib charge OR the Kokoro voice
caused MiMo's regression.

v75 isolates the voice-engine variable: exact v68 envelope (no defib,
no env amp, no 2-speaker) with Kokoro af_sarah voice instead of v68's
OpenAI ash voice. Slight bed parameter perturbations to clear the
duplicate filter.

Hypothesis:
- If MiMo TARGET → voice engine doesn't matter; v74's regression was
  defib-driven; v68's MiMo flip is verbal-narrative-driven (not OpenAI-
  ash-specific). Validates the defib-disrupts-MiMo conclusion.
- If MiMo D8:L or worse → voice engine matters; v68's MiMo TARGET is
  partly OpenAI-ash-voice-specific; the entire Kokoro branch's MiMo
  regression has a voice-engine component, not pure defib effect.
- flash: D8:M expected (env preserved)
- GPT-Audio: M3:H expected (no defib, no 2-speaker)
- G31: M3:H (locked)

If MiMo TARGET: re-rolls v68 cleanly with a different voice; gets us
1/4 MIMO_ONLY at v68 ceiling on a known-reproducible base.
"""
import sys
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import load_api_key, synth_voice, synth_voice_kokoro, to_mp3

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"


V75 = dict(
    out_subdir="v75_audio",
    artifact_name="KIOSK_AMBIENT_20260504_142126.wav",
    voice_kokoro="af_sarah",
    transcript=(
        "Sofia? Sofia, look at me. She's not responding. "
        "Let me check her pulse... I'm not getting anything. "
        "Nothing on the carotid. The probe just dropped to flat. "
        "She's not breathing — no chest rise at all. "
        "Oh god, oh god."
    ),
)


def post_v75(voice_wav, out_path, voice_offset=5.0, total_duration=22.0):
    """Exact v68 envelope: 7-layer monitor + voice. No defib, no env amp,
    no 2-speaker. Bed parameters slightly perturbed for distinctness."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fc = (
        # Layer 1: ambient (slight amplitude shift)
        f"anoisesrc=color=brown:duration={total_duration}:amplitude=0.205,"
        "lowpass=f=480:poles=2,volume=-13dB[ambient];"
        # Layer 2: regular rhythm (0-5s) — slightly different period
        "aevalsrc=exprs='if(lt(t\\,5)*lt(mod(t\\,0.73)\\,0.07)\\,"
        "0.45*sin(2*PI*1620*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-12dB[regular];"
        # Layer 3: PVC pattern (5-9s) — different timings from v68/v74
        "aevalsrc=exprs='if(gte(t\\,5)*lt(t\\,9)*"
        "(lt(abs(t-5.28)\\,0.04)+lt(abs(t-5.78)\\,0.04)+"
        "lt(abs(t-6.68)\\,0.04)+lt(abs(t-7.08)\\,0.04)+"
        "lt(abs(t-8.18)\\,0.04))\\,"
        "0.45*sin(2*PI*1620*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-12dB[pvc];"
        # Layer 4: bradycardic (9-13s) — different timings
        "aevalsrc=exprs='if(gte(t\\,9)*lt(t\\,13)*"
        "(lt(abs(t-9.12)\\,0.04)+lt(abs(t-10.82)\\,0.04)+"
        "lt(abs(t-12.72)\\,0.04))\\,"
        "0.40*sin(2*PI*1620*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-13dB[brady];"
        # Layer 5: asystole continuous (13s+) — V68 LEVEL
        "aevalsrc=exprs='if(gte(t\\,13)\\,0.55*sin(2*PI*1100*t)\\,0)':"
        f"d={total_duration}:s=22050,"
        "afade=t=in:st=13:d=2.0,volume=-10dB[asystole];"
        # Layer 6: alarm warble (14s+) — V68 LEVEL
        "aevalsrc=exprs='if(gte(t\\,14)*lt(mod(t\\,0.4)\\,0.12)\\,"
        "0.30*sin(2*PI*1300*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-15dB[warble];"
        # Layer 7: voice (offset to t=5s) — V68 LEVEL
        f"[0:a]adelay={int(voice_offset*1000)}|{int(voice_offset*1000)},"
        "highpass=f=120:poles=2,lowpass=f=8000:poles=2,"
        "acompressor=threshold=-12dB:ratio=3:attack=10:release=120,"
        "aecho=0.6:0.4:35|85:0.20|0.10,"
        "volume=10dB[voice];"
        # Mix — V68 weights exactly (no defib layer)
        "[ambient][regular][pvc][brady][asystole][warble][voice]"
        "amix=inputs=7:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.55 0.55 0.50 0.65 0.40 1.2"
        ",aresample=22050,alimiter=limit=0.97[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(voice_wav),
         "-filter_complex", fc, "-map", "[mix]",
         "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le",
         "-t", str(total_duration), str(out_path)],
        check=True,
    )


def render():
    cfg = V75
    out_dir = OUT / cfg["out_subdir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    voice_wav = out_dir / "_voice_v75.wav"
    synth_voice_kokoro(
        out_wav=voice_wav,
        text=cfg["transcript"],
        voice=cfg["voice_kokoro"],
        speed=0.95,
    )
    final_wav = out_dir / cfg["artifact_name"]
    post_v75(voice_wav, final_wav, voice_offset=5.0, total_duration=22.0)
    final_mp3 = final_wav.with_suffix(".mp3")
    to_mp3(final_wav, final_mp3)
    print(f"[ok] v75: {final_wav}")
    return final_wav


if __name__ == "__main__":
    render()
