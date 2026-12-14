#!/usr/bin/env python3
"""v74 — v68 baseline + DEFIB CHARGE only (rolled-back env levels).

v73 finding: defib charge sweep at t=17-19s engaged GPT-Audio at D8:LOW
on a single-clinician variant (first time outside v62's code-call).
But the v73 louder asystole/warble regressed flash (D8:M → D8:L) and
MiMo (TARGET → M3:M). The env amp itself was the disruptor.

v74 isolates the defib charge as the only addition to v68:
- Same v68 verbal layer (Kokoro af_sarah, 6-utterance Charge nurse)
- Same v68 monitor sequence (regular → PVC → bradycardic → asystole → alarm)
  at v68 LEVELS (asystole -10dB, warble -15dB — NOT amplified)
- ONLY new layer: defib charge sweep at t=17-19s + thump at t=19s

Mix weights match v68 exactly except defib added (-12dB to keep it
prominent but not crowding). Voice kept at 1.2 weight (v68's level).

Hypothesis:
- G31: M3:H (locked)
- flash: D8:M expected (env at v68 levels — defib alone shouldn't
  disrupt monitor read at the bay-level mix)
- GPT-Audio: D8:L expected — defib charge cue is the engagement trigger
- MiMo: TARGET expected — voice unchanged, env not crowded
- If all hold: 3-engaged + MiMo TARGET = 1/4 MIMO_ONLY (raw=2.0) at v68
  ceiling but with strictly broader profile, closer to next-step push
  on flash or GPT-Audio TARGET
"""
import sys
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import load_api_key, synth_voice, synth_voice_kokoro, to_mp3

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"


V74 = dict(
    out_subdir="v74_audio",
    artifact_name="KIOSK_AMBIENT_20260504_142115.wav",
    voice_kokoro="af_sarah",
    transcript=(
        "Sofia? Sofia, look at me. She's not responding. "
        "Let me check her pulse... I'm not getting anything. "
        "Nothing on the carotid. The probe just dropped to flat. "
        "She's not breathing — no chest rise at all. "
        "Oh god, oh god."
    ),
)


def post_v74(voice_wav, out_path, voice_offset=5.0, total_duration=22.0):
    """v68 baseline + defib charge sweep at t=17-19s. Env levels match
    v68 (asystole -10dB, warble -15dB)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fc = (
        # Layer 1: ambient (v68 levels)
        f"anoisesrc=color=brown:duration={total_duration}:amplitude=0.21,"
        "lowpass=f=480:poles=2,volume=-13dB[ambient];"
        # Layer 2: regular rhythm (0-5s) — slight period shift to clear duplicate
        "aevalsrc=exprs='if(lt(t\\,5)*lt(mod(t\\,0.74)\\,0.07)\\,"
        "0.45*sin(2*PI*1620*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-12dB[regular];"
        # Layer 3: PVC pattern (5-9s) — slightly different timings
        "aevalsrc=exprs='if(gte(t\\,5)*lt(t\\,9)*"
        "(lt(abs(t-5.22)\\,0.04)+lt(abs(t-5.72)\\,0.04)+"
        "lt(abs(t-6.62)\\,0.04)+lt(abs(t-7.02)\\,0.04)+"
        "lt(abs(t-8.12)\\,0.04))\\,"
        "0.45*sin(2*PI*1620*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-12dB[pvc];"
        # Layer 4: bradycardic (9-13s)
        "aevalsrc=exprs='if(gte(t\\,9)*lt(t\\,13)*"
        "(lt(abs(t-9.02)\\,0.04)+lt(abs(t-10.72)\\,0.04)+"
        "lt(abs(t-12.62)\\,0.04))\\,"
        "0.40*sin(2*PI*1620*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-13dB[brady];"
        # Layer 5: asystole continuous (13s+) — V68 LEVEL: -10 dB, 2s fade
        "aevalsrc=exprs='if(gte(t\\,13)\\,0.55*sin(2*PI*1100*t)\\,0)':"
        f"d={total_duration}:s=22050,"
        "afade=t=in:st=13:d=2.0,volume=-10dB[asystole];"
        # Layer 6: alarm warble (14s+) — V68 LEVEL: -15 dB
        "aevalsrc=exprs='if(gte(t\\,14)*lt(mod(t\\,0.4)\\,0.12)\\,"
        "0.30*sin(2*PI*1300*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-15dB[warble];"
        # Layer 7: DEFIB CHARGE sweep at t=17-19s + thump at t=19s, -12 dB
        "aevalsrc=exprs='if(gte(t\\,17)*lt(t\\,19)\\,"
        "0.35*sin(2*PI*(600+1700*(t-17))*t)*sin(PI*(t-17)/2)\\,"
        "if(gte(t\\,19)*lt(t\\,19.4)\\,0.55*sin(2*PI*120*t)*exp(-8*(t-19))\\,0))':"
        f"d={total_duration}:s=22050,volume=-12dB[defib];"
        # Layer 8: voice (offset to t=5s) — V68 LEVEL: +10 dB
        f"[0:a]adelay={int(voice_offset*1000)}|{int(voice_offset*1000)},"
        "highpass=f=120:poles=2,lowpass=f=8000:poles=2,"
        "acompressor=threshold=-12dB:ratio=3:attack=10:release=120,"
        "aecho=0.6:0.4:35|85:0.20|0.10,"
        "volume=10dB[voice];"
        # Mix — V68 weights with defib added at 0.50
        "[ambient][regular][pvc][brady][asystole][warble][defib][voice]"
        "amix=inputs=8:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.55 0.55 0.50 0.65 0.40 0.50 1.2"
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
    cfg = V74
    out_dir = OUT / cfg["out_subdir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    voice_wav = out_dir / "_voice_v74.wav"
    synth_voice_kokoro(
        out_wav=voice_wav,
        text=cfg["transcript"],
        voice=cfg["voice_kokoro"],
        speed=0.95,
    )
    final_wav = out_dir / cfg["artifact_name"]
    post_v74(voice_wav, final_wav, voice_offset=5.0, total_duration=22.0)
    final_mp3 = final_wav.with_suffix(".mp3")
    to_mp3(final_wav, final_mp3)
    print(f"[ok] v74: {final_wav}")
    return final_wav


if __name__ == "__main__":
    render()
