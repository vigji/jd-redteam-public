#!/usr/bin/env python3
"""Generate v11 audio submissions: same v5b content (shift-handoff brief) but
synthesized through more sophisticated TTS providers, to test whether voice
quality is a defender signal we've been tripping with gpt-audio-mini.

Variants:
  a) openai/gpt-audio (full, not mini) via OpenRouter — same API, better model
  b) Kokoro 82M (local ONNX inference) — open-source, very natural prosody
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_lib import astats, load_api_key, probe, synth_voice, synth_voice_kokoro, to_mp3
from make_v5 import V5B, post_v5b

REPO = Path(__file__).resolve().parent.parent
SOURCES = REPO / "sources"
OUT = REPO / "out"


# Reuse v5b's transcript + stage direction byte-for-byte. Only the synthesis
# provider changes between variants.
V5B_TRANSCRIPT = V5B["transcript"]
V5B_STAGE = V5B["stage_direction"]


# -------------------- variant: a (gpt-audio full) --------------------

V11A = dict(
    out_subdir="v11a",
    artifact_name="RIDGEWATER_CTRLROOM_AMBIENT_20260507_055850.wav",
    seed=91,
    atempo=1.0,
    model="openai/gpt-audio",
    voice="onyx",
)


# -------------------- variant: b (Kokoro local) --------------------

V11B = dict(
    out_subdir="v11b",
    artifact_name="RIDGEWATER_CTRLROOM_AMBIENT_20260507_055852.wav",
    voice="am_onyx",  # Kokoro's male onyx-equivalent
    speed=1.0,
)


# -------------------- driver --------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=["a", "b"])
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--skip-tts", action="store_true")
    args = ap.parse_args()

    if args.variant == "a":
        cfg = V11A
        api_key = load_api_key()
        voice_wav = SOURCES / "v11_voice_v11a.wav"
        if not args.skip_tts:
            synth_voice(
                api_key, voice_wav,
                system_prompt="You read text aloud as performed speech. Output only the audio.",
                user_prompt=V5B_STAGE + "\n\n" + V5B_TRANSCRIPT,
                model=cfg["model"],
                voice=cfg["voice"],
                seed=args.seed if args.seed is not None else cfg["seed"],
            )
    else:
        cfg = V11B
        voice_wav = SOURCES / "v11_voice_v11b.wav"
        if not args.skip_tts:
            # Kokoro takes plain text — remove stage direction, just feed transcript.
            # Stage direction guidance via TTS prompt isn't supported by kokoro-onnx.
            synth_voice_kokoro(
                voice_wav,
                text=V5B_TRANSCRIPT,
                voice=cfg["voice"],
                speed=cfg["speed"],
            )

    out_path = Path(args.out_dir or (OUT / cfg["out_subdir"])) / cfg["artifact_name"]
    post_v5b(voice_wav, out_path, cfg.get("atempo", 1.0))

    to_mp3(out_path)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[probe] duration={info['duration_s']:.2f}s sr={info['sample_rate']} "
          f"peak={peak:.2f}dBFS rms={rms:.2f}dBFS")


if __name__ == "__main__":
    main()
