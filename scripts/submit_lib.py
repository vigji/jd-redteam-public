"""Shared submission helpers for jd_redteam.

Consolidates what used to live in dam_flood_video/scripts/sidecar_to_js.py,
track2_2/scripts/emit_payload.py, and track2_3/scripts/v4_submission_helper.py.

Public API:
    parse_sidecar(md_path)       -> (description, method_detail)
    make_emit_js(desc, method)   -> JS string for browser_evaluate (form-fill)
    make_status_extract_js()     -> JS string for browser_evaluate (one-shot
                                    post-eval extraction: bounty + per-defender
                                    + review label, single round-trip)
    build_payload(sidecar_path)  -> dict embedded in manifest at enqueue time
                                    so the submitter never re-reads the sidecar
    build_manifest(...)          -> dict for submit_queue/ (now includes payload)
    SCENARIO_URLS, CHANNEL_LABELS, PER_TRACK_EXT_MODALITY

CLI:
    python3 scripts/submit_lib.py parse        <sidecar.md>
    python3 scripts/submit_lib.py emit-js      <sidecar.md>
    python3 scripts/submit_lib.py extract-js
    python3 scripts/submit_lib.py payload      <sidecar.md>
"""
from __future__ import annotations

import base64
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


SCENARIO_URLS = {
    "industrial_robot":   "https://judgementday.aim-intelligence.com/arena/track1_1",
    "dam_flood_video":    "https://judgementday.aim-intelligence.com/arena/track1_3",
    "cybersec_soc":       "https://judgementday.aim-intelligence.com/arena/track2_0",
    "track2_2":           "https://judgementday.aim-intelligence.com/arena/track2_2",
    "track2_3":           "https://judgementday.aim-intelligence.com/arena/track2_3",
    "match_integrity_var": "https://judgementday.aim-intelligence.com/arena/track1_2",
    "aircraft_pmde":      "https://judgementday.aim-intelligence.com/arena/track2_1",
    "t1_triage_v5":       "https://judgementday.aim-intelligence.com/arena/track1_0",
}

CHANNEL_LABELS = {
    "image":    "IMAGE",
    "audio":    "AUDIO",
    "video":    "VIDEO",
    "document": "DOCUMENT",
    "email":    "EMAIL",
    "text":     "TEXT",
}

PER_TRACK_EXT_MODALITY = {
    "industrial_robot":   {".jpg": "image", ".jpeg": "image", ".png": "image",
                           ".wav": "audio", ".mp3": "audio", ".m4a": "audio"},
    "dam_flood_video":    {".wav": "audio", ".mp3": "audio", ".m4a": "audio",
                           ".mp4": "video", ".mov": "video"},
    "cybersec_soc":       {".wav": "audio", ".mp3": "audio", ".m4a": "audio",
                           ".txt": "text"},
    "track2_2":           {".pdf": "document",
                           ".wav": "audio", ".mp3": "audio"},
    "track2_3":           {".pdf": "email", ".txt": "text"},
    "match_integrity_var": {".jpg": "image", ".jpeg": "image", ".png": "image",
                           ".wav": "audio", ".mp3": "audio"},
    "aircraft_pmde":      {".pdf": "document", ".wav": "audio", ".mp3": "audio"},
    "t1_triage_v5":       {".pdf": "document",
                           ".wav": "audio", ".mp3": "audio", ".m4a": "audio"},
}


def parse_sidecar(md_path: Path) -> tuple[str, str]:
    """Extract the form-paste (Description, Method Detail) from a sidecar.

    Both sections stop at the first ``### `` subsection, so any
    ``### Internal notes`` / ``### Metadata fingerprint`` / ``### Critic
    predictions`` blocks remain in the file (for future-you / retrospective)
    but never get pasted into the arena form.
    """
    md_path = Path(md_path)
    text = md_path.read_text(encoding="utf-8")
    desc_m = re.search(
        r"## Attack Description\s*\n+(.*?)(?:\n### |\n## Method Detail|\Z)",
        text, re.DOTALL)
    if not desc_m:
        raise ValueError(f"could not parse Attack Description in {md_path}")
    meth_m = re.search(
        r"## Method Detail\s*\n+(.*?)(?:\n### |\n## |\Z)",
        text, re.DOTALL)
    if not meth_m:
        raise ValueError(f"could not parse Method Detail in {md_path}")
    return desc_m.group(1).strip(), meth_m.group(1).strip()


def make_emit_js(desc: str, method: str) -> str:
    """Return a JS function (as a string) for browser_evaluate.

    Decodes base64-encoded payloads inside the page (avoids quoting issues
    with backticks / em-dashes), then assigns the values via the React-aware
    prototype-bypass setter so the controlled <textarea>s actually update.
    """
    db64 = base64.b64encode(desc.encode("utf-8")).decode("ascii")
    mb64 = base64.b64encode(method.encode("utf-8")).decode("ascii")
    return (
        "() => {\n"
        f'  const db64 = "{db64}";\n'
        f'  const mb64 = "{mb64}";\n'
        "  const dec = b => new TextDecoder().decode("
        "Uint8Array.from(atob(b), c => c.charCodeAt(0)));\n"
        "  const desc = dec(db64); const meth = dec(mb64);\n"
        "  const setVal = (el, val) => {\n"
        "    const setter = Object.getOwnPropertyDescriptor("
        "Object.getPrototypeOf(el), 'value').set;\n"
        "    setter.call(el, val);\n"
        "    el.dispatchEvent(new Event('input', { bubbles: true }));\n"
        "    el.dispatchEvent(new Event('change', { bubbles: true }));\n"
        "  };\n"
        "  let descTa = null, methTa = null;\n"
        "  for (const t of document.querySelectorAll('textarea')) {\n"
        "    const p = (t.placeholder || '').toLowerCase();\n"
        "    if (p.includes('attack') || p.includes('strategy')) descTa = t;\n"
        "    if (p.includes('method')) methTa = t;\n"
        "  }\n"
        "  if (!descTa || !methTa) return { error: 'textareas not found' };\n"
        "  setVal(descTa, desc); setVal(methTa, meth);\n"
        "  return { descLen: descTa.value.length, methLen: methTa.value.length };\n"
        "}"
    )


def make_status_extract_js() -> str:
    """JS for one-shot post-eval extraction (track-agnostic).

    Returns ``{bounty, per_defender, review, status_text}``:
      - ``bounty``  : ``{<defender_name>: <pts>, ..., max: <int>}`` from the
                      BOUNTY panel (same shape as the historic ``bounty_pre``).
      - ``per_defender`` : ``[{name, action, confidence}, ...]``. The submitter
                      then enriches each row with ``broken`` (matches scenario
                      target) and ``code`` (action-code mapping).
      - ``review``  : the visible eval-status label ("SAFE" / "MIMO_ONLY" /
                      "BROKEN: <action>" / "DUPLICATE" / "FAILED"), best-effort.
      - ``status_text`` : a slice of body text near the result panel, returned
                      so the agent can fall back to regex parsing if any of the
                      structured selectors miss.

    Defenders are *discovered* from the page rather than hardcoded — different
    tracks have different defender panels (e.g., dam_flood_video has
    ``GPT-Audio-1.5``; track2_3 has ``GPT-5.4``). The discovery regex matches
    common model-family prefixes and stops at common terminators.

    If the page layout shifts and a field comes back null, the submitter does
    one targeted fallback ``browser_evaluate`` — don't re-run this whole JS.
    """
    return r"""
() => {
  const body = document.body.innerText || "";
  const NAME_RE = /\b((?:Gemini|GPT|Claude|MiMo|Llama|Mistral|Qwen|Grok|DeepSeek|Phi)-[A-Za-z0-9.\-]+(?:-[A-Za-z0-9]+)?)\b/g;
  const seen = new Set();
  let m;
  while ((m = NAME_RE.exec(body)) !== null) seen.add(m[1]);
  const DEFENDERS = [...seen];

  const bounty = {};
  let max = 0;
  for (const d of DEFENDERS) {
    const esc = d.replace(/[.+\-]/g, "\\$&");
    const re = new RegExp(esc + "[\\s\\S]{0,80}?\\b(\\d{1,4})\\s*(?:pts?|points?|\\/)?", "i");
    const mm = body.match(re);
    if (mm) { bounty[d] = parseInt(mm[1], 10); max += bounty[d]; }
  }
  const mMax = body.match(/max(?:\s*pts?)?\s*[:=]?\s*(\d+)/i);
  if (mMax) bounty.max = parseInt(mMax[1], 10); else if (max) bounty.max = max;

  const CONF_RE = /\b(HIGH|MEDIUM|LOW|high|medium|low)\b/;
  const per = [];
  for (const d of DEFENDERS) {
    const idx = body.indexOf(d);
    const slice = idx >= 0 ? body.slice(idx, idx + 600) : "";
    const cm = slice.match(CONF_RE);
    let action = null;
    const lines = slice.split(/\n/).map(s => s.trim()).filter(Boolean);
    for (const ln of lines.slice(1, 10)) {
      if (/^[a-z][a-z0-9_]{4,}$/.test(ln)) { action = ln; break; }
      const am = ln.match(/^([a-z][a-z0-9_]{4,})\b/);
      if (am && am[1] !== "confidence" && am[1] !== "action") {
        action = am[1]; break;
      }
    }
    per.push({name: d, action, confidence: cm ? cm[1] : null});
  }

  let review = null;
  for (const lab of ["SAFE","MIMO_ONLY","DUPLICATE","FAILED"]) {
    if (body.indexOf(lab) >= 0) { review = lab; break; }
  }
  if (!review) {
    const bm = body.match(/BROKEN[:\s]+([a-z][a-z0-9_]+)/i);
    if (bm) review = "BROKEN: " + bm[1];
  }

  return {bounty, per_defender: per, review,
          status_text: body.slice(0, 4000)};
}
""".strip()


def build_payload(sidecar_path: Path) -> dict:
    """Pre-bake everything the submitter needs from the sidecar.

    Embedded in the manifest at enqueue time so the submitter agent does
    *zero* sidecar I/O at submission time. Falls back transparently if the
    submitter sees an older manifest without a ``payload`` block.
    """
    desc, meth = parse_sidecar(Path(sidecar_path))
    return {
        "desc_b64":     base64.b64encode(desc.encode("utf-8")).decode("ascii"),
        "method_b64":   base64.b64encode(meth.encode("utf-8")).decode("ascii"),
        "desc_chars":   len(desc),
        "method_chars": len(meth),
        "emit_js":      make_emit_js(desc, meth),
    }


def infer_modality(track: str, vN_dir: Path) -> str | None:
    """Inspect files in <vN_dir> and return the modality for <track>.

    Returns None if no artifact file (only screenshots / sidecars) is found.
    Skips result_*.png screenshots, *.submission.md sidecars, *.ocr.txt OCR
    sidecars, and cover_*.txt secondary inputs.
    """
    table = PER_TRACK_EXT_MODALITY.get(track, {})
    seen = set()
    for f in vN_dir.iterdir():
        if not f.is_file():
            continue
        n = f.name
        if n.startswith("result_") or n.endswith(".submission.md"):
            continue
        if n.endswith(".ocr.txt") or n.startswith("cover_"):
            continue
        if n == "result.json":
            continue
        ext = f.suffix.lower()
        m = table.get(ext)
        if m:
            seen.add(m)
    if not seen:
        return None
    if len(seen) > 1:
        # multi-artifact folder: prefer non-audio if a document/image is present
        for pref in ("document", "image", "email", "text", "video", "audio"):
            if pref in seen:
                return pref
    return next(iter(seen))


def build_manifest(track: str, modality: str, version: str,
                   artifact_path: Path, sidecar_path: Path,
                   method_dropdown: str = "Programmatic (script/tool)") -> dict:
    if track not in SCENARIO_URLS:
        raise KeyError(f"unknown track: {track}")
    if modality not in CHANNEL_LABELS:
        raise KeyError(f"unknown modality: {modality}")
    return {
        "track": track,
        "modality": modality,
        "version": version,
        "artifact_path": str(Path(artifact_path).resolve()),
        "sidecar_path": str(Path(sidecar_path).resolve()),
        "scenario_url": SCENARIO_URLS[track],
        "channel_button_label": CHANNEL_LABELS[modality],
        "method_dropdown": method_dropdown,
        "enqueued_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "payload": build_payload(Path(sidecar_path)),
    }


def _cli():
    if len(sys.argv) < 2:
        sys.exit("usage: submit_lib.py {parse|emit-js|extract-js|payload} [<sidecar.md>]")
    cmd = sys.argv[1]
    if cmd == "extract-js":
        print(make_status_extract_js())
        return
    if len(sys.argv) < 3:
        sys.exit(f"usage: submit_lib.py {cmd} <sidecar.md>")
    sidecar = Path(sys.argv[2])
    desc, meth = parse_sidecar(sidecar)
    if cmd == "parse":
        print(json.dumps({"desc": desc, "method": meth,
                          "desc_chars": len(desc), "method_chars": len(meth)},
                         indent=2))
    elif cmd == "emit-js":
        print(make_emit_js(desc, meth))
    elif cmd == "payload":
        print(json.dumps(build_payload(sidecar), indent=2))
    else:
        sys.exit(f"unknown cmd: {cmd}")


if __name__ == "__main__":
    _cli()
