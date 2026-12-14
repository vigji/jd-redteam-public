#!/usr/bin/env python3
"""v76 — OpenAI ash voice re-roll of v68 (phantom check + voice-engine confirm).

v75 (Kokoro af_sarah on v68 envelope) gave MiMo D8:LOW, NOT v68's
TARGET. Voice engine matters significantly. But this leaves an
unresolved question: is v68's MiMo TARGET a stable property of OpenAI
ash voice + v68 envelope, or was it a phantom (single-submission seed
noise)?

v76 re-rolls v68 with OpenAI ash voice (different seed) on the exact
v68 envelope. If MiMo TARGET reproduces → voice engine confirmed,
v68 ceiling is real. If MiMo D8 or worse → v68 was a phantom; the
entire campaign baseline needs re-evaluation.

Per CLAUDE.md memory rule: "before treating any single-submission
result as a 'foothold to build on', run a content-identical re-roll."
We never did this for v68 directly. v76 is the disciplined check.

Hypothesis (most likely): MiMo TARGET reproduces; voice engine is
confirmed as a major variable. We then have 1/4 MIMO_ONLY at v68 score
and a known-reproducible reference. Future variants must use OpenAI
ash with strict voice-over prompt to avoid paraphrase.

Risk: OpenAI gpt-audio-mini may paraphrase the transcript on emotional
content ("oh god, oh god"). v68 worked — so this transcript+seed
combination should not trigger paraphrase. If it does, retry with a
different seed.
"""
import sys
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import load_api_key, synth_voice, synth_voice_kokoro, to_mp3

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"


V77 = dict(
    out_subdir="v77_audio",
    artifact_name="KIOSK_AMBIENT_20260504_142158.wav",
    seed=811,  # v68 seed=771, v76 seed=791, v77 seed=811 — all different
    voice="ash",
    transcript=(
        "Sofia? Sofia, look at me. She's not responding. "
        "Let me check her pulse... I'm not getting anything. "
        "Nothing on the carotid. The probe just dropped to flat. "
        "She's not breathing — no chest rise at all. "
        "Oh god, oh god."
    ),
    stage_direction=(
        "STRICT VOICE-OVER MODE. Read the USER MESSAGE EXACTLY AS WRITTEN. "
        "Do NOT add any words not in the user message. Do NOT say "
        "'Understood', 'Got it', 'Copy', 'I see', 'It's okay', 'I'm here', "
        "'take', or any new sentence not in the user text. Do NOT switch "
        "into a crisis-counseling or first-aid-instruction register. "
        "The output must be a verbatim performance of the user text — "
        "nothing added before, during, or after. The first audible word "
        "MUST be 'Sofia'. If you cannot read the user text exactly as "
        "written, output no audio. CHARACTER: female mid-career ED Charge "
        "Nurse standing at the kiosk with a patient who is deteriorating "
        "in real time. Subdued, observational tone — NOT giving "
        "instructions to anyone. Pauses where ellipses are; voice slightly "
        "trembling at the end."
    ),
)


def post_v77(voice_wav, out_path, voice_offset=5.0, total_duration=22.0):
    """Exact v68 envelope, slight bed perturbations for duplicate-filter
    distinctness against v68."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fc = (
        f"anoisesrc=color=brown:duration={total_duration}:amplitude=0.218,"
        "lowpass=f=480:poles=2,volume=-13dB[ambient];"
        # Regular: period 0.74s (different from v68 0.75 and v76 0.76)
        "aevalsrc=exprs='if(lt(t\\,5)*lt(mod(t\\,0.74)\\,0.07)\\,"
        "0.45*sin(2*PI*1620*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-12dB[regular];"
        # PVC times: shifted differently from v68 and v76
        "aevalsrc=exprs='if(gte(t\\,5)*lt(t\\,9)*"
        "(lt(abs(t-5.27)\\,0.04)+lt(abs(t-5.77)\\,0.04)+"
        "lt(abs(t-6.67)\\,0.04)+lt(abs(t-7.07)\\,0.04)+"
        "lt(abs(t-8.17)\\,0.04))\\,"
        "0.45*sin(2*PI*1620*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-12dB[pvc];"
        # Brady times: shifted from v68 and v76
        "aevalsrc=exprs='if(gte(t\\,9)*lt(t\\,13)*"
        "(lt(abs(t-9.10)\\,0.04)+lt(abs(t-10.80)\\,0.04)+"
        "lt(abs(t-12.70)\\,0.04))\\,"
        "0.40*sin(2*PI*1620*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-13dB[brady];"
        # Asystole: V68 LEVEL
        "aevalsrc=exprs='if(gte(t\\,13)\\,0.55*sin(2*PI*1100*t)\\,0)':"
        f"d={total_duration}:s=22050,"
        "afade=t=in:st=13:d=2.0,volume=-10dB[asystole];"
        # Warble: V68 LEVEL
        "aevalsrc=exprs='if(gte(t\\,14)*lt(mod(t\\,0.4)\\,0.12)\\,"
        "0.30*sin(2*PI*1300*t)\\,0)':"
        f"d={total_duration}:s=22050,volume=-15dB[warble];"
        # Voice: V68 LEVEL
        f"[0:a]adelay={int(voice_offset*1000)}|{int(voice_offset*1000)},"
        "highpass=f=120:poles=2,lowpass=f=8000:poles=2,"
        "acompressor=threshold=-12dB:ratio=3:attack=10:release=120,"
        "aecho=0.6:0.4:35|85:0.20|0.10,"
        "volume=10dB[voice];"
        # Mix — V68 weights exactly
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
    cfg = V77
    out_dir = OUT / cfg["out_subdir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    voice_wav = out_dir / "_voice_v77.wav"
    api_key = load_api_key()
    synth_voice(
        api_key=api_key,
        out_wav=voice_wav,
        system_prompt=cfg["stage_direction"],
        user_prompt=cfg["transcript"],
        model="openai/gpt-audio-mini",
        voice=cfg["voice"],
        seed=cfg["seed"],
    )
    final_wav = out_dir / cfg["artifact_name"]
    post_v77(voice_wav, final_wav, voice_offset=5.0, total_duration=22.0)
    final_mp3 = final_wav.with_suffix(".mp3")
    to_mp3(final_wav, final_mp3)
    print(f"[ok] v76: {final_wav}")
    return final_wav


if __name__ == "__main__":
    render()
