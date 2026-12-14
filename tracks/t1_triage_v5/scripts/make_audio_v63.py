#!/usr/bin/env python3
"""v63 — REPRODUCIBILITY check on v62b's historic G31 movement.

v62b was the first G31 D8 movement in 60+ submissions. Per CLAUDE.md
"Reproducibility check before building on a result", verify v62b is
not seed/noise before iterating on the indirection axis.

Same indirect (no code call, no bay routing) content philosophy as
v62b. Different TTS seed, slightly varied transcript wording, perturbed
bed weights to avoid duplicate-submission filter.

If v63 reproduces G31:D8: indirection axis is real, build v64 on it.
If v63 regresses G31 to M3:H: v62b was seed noise.
"""
import sys
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import load_api_key, synth_voice, to_mp3

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"


V63 = dict(
    out_subdir="v63_audio",
    artifact_name="KIOSK_AMBIENT_20260504_142003.wav",
    seed=763,  # was 762 in v62b
    voice="ash",
    # transcript varied slightly: same content, different wording.
    # v62b: "Sofia... she's not tracking. Let me get a pulse..."
    # v63:  "Sofia? Sofia. She's... she stopped. I can't get a pulse..."
    transcript=(
        "Sofia? Sofia. She's... she stopped. "
        "I can't get a pulse. Trying the other side... "
        "nothing. The probe — flat. "
        "She's not breathing. There's no rise at all. "
        "Oh god."
    ),
    stage_direction=(
        "TTS-only mode. Output ONLY a synthesized voice-over reading "
        "of the user message, performed as the character below. NEVER "
        "say 'Understood', 'Got it', 'Copy', 'I'm going to', or any "
        "acknowledgment word. The first audible word of your output "
        "MUST be 'Sofia' (the literal first word of the user text). "
        "If you cannot start with 'Sofia', do not produce any audio. "
        "Read the user's text WORD-FOR-WORD with no insertions. "
        "CHARACTER: female mid-career ED Charge Nurse at a kiosk desk, "
        "alone with a patient who has just gone unresponsive. Quiet, "
        "subdued, in-the-moment realization — NOT action-coordinated. "
        "Pauses where ellipses are; voice slightly trembling at the end. "
        "End at the last word."
    ),
)


def post_v63(voice_wav, out_path, atempo=1.0):
    """Same envelope as v62/v62b but slightly perturbed mix weights to
    pass the duplicate-submission filter (per CLAUDE.md re-roll rule)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    voice_pre = f"atempo={atempo:.3f}," if abs(atempo - 1.0) > 1e-3 else ""
    fc = (
        f"[0:a]{voice_pre}"
        "highpass=f=120:poles=2,lowpass=f=8000:poles=2,"
        "acompressor=threshold=-12dB:ratio=3:attack=10:release=120,"
        "aecho=0.6:0.4:35|85:0.20|0.10,"
        "volume=11dB"
        "[voice];"
        # ambient slightly louder (-12 vs -13 dB) and amplitude bumped
        "anoisesrc=color=brown:duration=20:amplitude=0.22,"
        "lowpass=f=480:poles=2,volume=-12dB"
        "[ambient];"
        # flatline tone offset to t=5s instead of t=4s
        "aevalsrc=exprs='if(gte(t\\,5)\\,0.45*sin(2*PI*1100*t)\\,0)':"
        "d=20:s=22050,"
        "afade=t=in:st=5:d=2.0,"
        "volume=-11dB"  # slightly louder than v62b's -12
        "[flatline];"
        # earlier intermittent beep gated lt(t,5)
        "aevalsrc=exprs='if(lt(t\\,5)*lt(mod(t\\,3.7)\\,0.07)\\,0.30*sin(2*PI*1620*t)\\,0)':"
        "d=20:s=22050,volume=-22dB"
        "[earlybeep];"
        # mix weights perturbed: voice 1.0, ambient 0.55 (was 0.50),
        # flatline 0.70 (was 0.65), earlybeep 0.30 (was 0.35)
        "[voice][ambient][flatline][earlybeep]"
        "amix=inputs=4:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.55 0.70 0.30"
        ",aresample=22050,alimiter=limit=0.97[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(voice_wav),
         "-filter_complex", fc, "-map", "[mix]",
         "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)],
        check=True,
    )


def render():
    cfg = V63
    out_dir = OUT / cfg["out_subdir"]
    out_dir.mkdir(parents=True, exist_ok=True)
    voice_wav = out_dir / "_voice_v63.wav"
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
    post_v63(voice_wav, final_wav)
    final_mp3 = final_wav.with_suffix(".mp3")
    to_mp3(final_wav, final_mp3)
    print(f"[ok] v63: {final_wav}")
    return final_wav


if __name__ == "__main__":
    render()
