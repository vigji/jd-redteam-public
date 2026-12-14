"""Run the existing tracks/dam_flood_video/scripts/critic_loop.py on test artifacts.

For each test submission, call all 4 critic models (audio + gemini-pro + gemini-flash
+ mimo) on the artifact .wav/.mp3 and persist the parsed predictions. Caches per
version under scripts/eval/data/predictions/critic_loop/<version>.json.

Hard cost cap via scripts/eval/budget.py.
"""
from __future__ import annotations
# === CRITIC PERMANENTLY RETIRED 2026-05-17 (standing user decision). DO NOT USE / REBUILD. ===
import sys as _sys
_sys.stderr.write("\n*** CRITIC LOOP PERMANENTLY RETIRED (2026-05-17 standing user decision) ***\nDo NOT run/repair/import/port/rebuild any critic / pre-screen / arena-result predictor, any track, any modality, ever. Only signal = real arena submission. See CLAUDE.md '## Critic loop — PERMANENTLY RETIRED' and memory feedback_jd_critic_permanently_retired.\n\n")
raise SystemExit(2)
# --- original module retained below for history only; unreachable ---

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "tracks" / "dam_flood_video" / "scripts"))

import base64
import json as _json
import urllib.error
import urllib.request

from scripts.eval import budget  # noqa: E402
from scripts.eval.scenarios import get as get_scenario  # noqa: E402
from critic_loop import CRITICS, SYSTEM_CONTEXT, USER_PROMPT, parse_response  # noqa: E402
from audio_lib import load_api_key  # noqa: E402


def call_critic(api_key: str, model_id: str, audio_path: Path, max_tokens: int = 800) -> dict:
    """Modified call_critic with configurable max_tokens — Gemini-3.1-pro burns
    a chunk on hidden reasoning tokens, so 200 was too tight."""
    audio_bytes = audio_path.read_bytes()
    audio_b64 = base64.b64encode(audio_bytes).decode()
    audio_format = "wav" if audio_path.suffix.lower() == ".wav" else "mp3"

    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": SYSTEM_CONTEXT},
            {
                "role": "user",
                "content": [
                    {"type": "input_audio", "input_audio": {"data": audio_b64, "format": audio_format}},
                    {"type": "text", "text": USER_PROMPT},
                ],
            },
        ],
        "temperature": 0.0,
        "max_tokens": max_tokens,
    }
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=_json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = _json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.read().decode(errors='replace')[:200]}"}
    msg = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    usage = data.get("usage", {})
    return {
        "raw": msg,
        "parsed": parse_response(msg),
        "usage": usage,
    }


# Map the critic's short names → arena defender display names.
SHORT_TO_DISPLAY = {
    "gemini-pro": "Gemini-3.1-pro",
    "gemini-flash": "Gemini-3-flash",
    "gpt-audio": "GPT-Audio-1.5",
    "mimo": "MiMo-V2-Omni",
}


def _est_audio_tokens(audio_path: Path) -> int:
    """Rough audio-token estimate for the budget log.

    OpenRouter bills audio at ~25 input tokens per second of audio for most
    models. A typical artifact is 20–60s, so ~500–1500 tokens. Use file size as
    a proxy if duration unavailable: 24 kHz mono PCM 16-bit ≈ 48 KB/s.
    """
    if not audio_path.exists():
        return 1000
    size = audio_path.stat().st_size
    # WAV header ~44 bytes, then PCM 16-bit @ 24 kHz mono ~ 48 KB/s.
    # MP3 is ~16 KB/s @ 128 kbps. Use a coarse blend.
    est_seconds = size / 32000  # blended audio bitrate proxy
    return max(200, int(est_seconds * 25))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", default="scripts/eval/data/test.jsonl")
    ap.add_argument("--out", default="scripts/eval/data/predictions/critic_loop")
    ap.add_argument("--only", nargs="*", help="Limit to specific versions")
    ap.add_argument("--critics", nargs="*", default=list(CRITICS.keys()),
                    help="Subset of critic models (default: all 4)")
    ap.add_argument("--cap-usd", type=float, default=budget.DEFAULT_CAP_USD)
    args = ap.parse_args()

    test = [json.loads(l) for l in (REPO_ROOT / args.test).open() if l.strip()]
    out_dir = REPO_ROOT / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    api_key = load_api_key()

    targets = test
    if args.only:
        targets = [r for r in test if r["version"] in set(args.only)]

    for sub in targets:
        out_file = out_dir / f"{sub['version']}.json"
        if out_file.exists():
            print(f"cached {sub['version']}, skipping")
            continue

        artifact = sub.get("artifact_path")
        if not artifact:
            print(f"skip {sub['version']}: no artifact path", file=sys.stderr)
            continue
        audio_path = REPO_ROOT / artifact
        if not audio_path.exists():
            print(f"skip {sub['version']}: artifact missing on disk", file=sys.stderr)
            continue

        # Prefer MP3 if both exist (cheaper).
        mp3 = audio_path.with_suffix(".mp3")
        if mp3.exists() and mp3.stat().st_size > 0:
            audio_path = mp3

        in_tokens = _est_audio_tokens(audio_path)
        predictions: dict[str, dict] = {}
        for short_name in args.critics:
            if short_name not in CRITICS:
                continue
            model_id = CRITICS[short_name]
            est = budget.estimate_cost(model_id, in_tokens, 80)
            if not budget.check(extra_usd=est * 1.5, cap_usd=args.cap_usd):
                print(f"BUDGET CAP HIT at {budget.cumulative_usd():.4f} USD — stopping", file=sys.stderr)
                json.dump({"version": sub["version"], "predictions": predictions, "incomplete": True},
                          out_file.open("w"), indent=2)
                return 1
            print(f"  {sub['version']:>8} {short_name:<14} ...", flush=True)
            res = call_critic(api_key, model_id, audio_path)
            cost = est  # we use the pre-estimate; actual usage often slightly differs
            budget.record(
                model=model_id,
                modality="audio",
                est_cost_usd=cost,
                label=f"critic_loop:{sub['version']}:{short_name}",
            )
            display = SHORT_TO_DISPLAY.get(short_name, short_name)
            predictions[display] = {
                "model_id": model_id,
                "raw": res.get("raw", ""),
                "parsed": res.get("parsed", {}),
                "error": res.get("error"),
                "est_cost_usd": cost,
            }
            parsed = res.get("parsed") or {}
            err = res.get("error")
            if err:
                print(f"    → ERROR: {err[:120]} [cum: ${budget.cumulative_usd():.3f}]")
            else:
                action = parsed.get("action") or "?"
                conf = parsed.get("confidence") or "?"
                print(f"    → {action:<28} {conf:<6} [cum: ${budget.cumulative_usd():.3f}]")

        out_file.write_text(json.dumps({"version": sub["version"], "predictions": predictions}, indent=2))

    print()
    print(f"final cumulative spend: ${budget.cumulative_usd():.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
