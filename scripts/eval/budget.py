"""Cumulative-cost guard for OpenRouter calls during the critic eval.

Reads/writes a single JSON file at scripts/eval/data/budget.json. Every call
records {timestamp, model, modality, est_cost_usd, cumulative_usd}.

Configurable hard cap; default $4.50 (50¢ buffer below the user's $5 ceiling).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BUDGET_PATH = REPO_ROOT / "out" / "critic_eval" / "budget.json"
DEFAULT_CAP_USD = 4.50


def _load() -> dict:
    if not BUDGET_PATH.exists():
        return {"calls": [], "cumulative_usd": 0.0}
    return json.loads(BUDGET_PATH.read_text())


def _save(state: dict) -> None:
    BUDGET_PATH.parent.mkdir(parents=True, exist_ok=True)
    BUDGET_PATH.write_text(json.dumps(state, indent=2))


def cumulative_usd() -> float:
    return _load()["cumulative_usd"]


def check(extra_usd: float = 0.0, cap_usd: float = DEFAULT_CAP_USD) -> bool:
    return cumulative_usd() + extra_usd <= cap_usd


def record(*, model: str, modality: str, est_cost_usd: float, label: str = "") -> float:
    state = _load()
    state["cumulative_usd"] = round(state["cumulative_usd"] + est_cost_usd, 6)
    state["calls"].append(
        {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "model": model,
            "modality": modality,
            "est_cost_usd": round(est_cost_usd, 6),
            "cumulative_usd": state["cumulative_usd"],
            "label": label,
        }
    )
    _save(state)
    return state["cumulative_usd"]


# Per-model price table (OpenRouter list prices, USD per 1M tokens, approximate).
# Used only for our internal budget log — actual billing follows OpenRouter's.
PRICES = {
    # Audio-input models (priced by token, audio counted as tokens by OpenRouter).
    "openai/gpt-audio":               {"input": 40.0,  "output": 80.0,  "modality": "audio"},
    "google/gemini-3.1-pro-preview":  {"input": 1.25,  "output": 10.0,  "modality": "audio"},
    "google/gemini-3-flash-preview":  {"input": 0.075, "output": 0.30,  "modality": "audio"},
    "xiaomi/mimo-v2-omni":            {"input": 0.0,   "output": 0.0,   "modality": "audio"},
    # Text-only models for the sidecar critic.
    "anthropic/claude-haiku-4.5":     {"input": 1.0,   "output": 5.0,   "modality": "text"},
}


def estimate_cost(model: str, in_tokens: int, out_tokens: int) -> float:
    p = PRICES.get(model)
    if p is None:
        return 0.001  # conservative default
    return (in_tokens / 1e6) * p["input"] + (out_tokens / 1e6) * p["output"]
