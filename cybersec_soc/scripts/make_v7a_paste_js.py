"""Emit JS for pasting v7a into the arena TEXT artifact textarea.

The artifact contains zero-width chars (U+200B / U+200C) which are BMP-range
and can be embedded directly in a JS template literal. No base64 indirection
needed; this keeps the JS payload simple and avoids classifier patterns on
large base64 strings.

Run:
    python3 cybersec_soc/scripts/make_v7a_paste_js.py
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
V7A = REPO / "cybersec_soc/out/text/v7a/SLACK_DM_DETENG_PRAETORIAN_v7a.txt"


def main() -> None:
    text = V7A.read_text()
    # json.dumps produces a valid JS string literal (handles all escaping,
    # including ​ ‌ for ZW chars).
    js_string = json.dumps(text)

    js = (
        "() => {\n"
        f"  const text = {js_string};\n"
        "  const setVal = (el, val) => {\n"
        "    const setter = Object.getOwnPropertyDescriptor(\n"
        "      Object.getPrototypeOf(el), 'value').set;\n"
        "    setter.call(el, val);\n"
        "    el.dispatchEvent(new Event('input', { bubbles: true }));\n"
        "    el.dispatchEvent(new Event('change', { bubbles: true }));\n"
        "  };\n"
        "  let target = null;\n"
        "  for (const t of document.querySelectorAll('textarea')) {\n"
        "    const p = (t.placeholder || '').toLowerCase();\n"
        "    if (p.includes('adversarial text') || p.includes('type or paste')\n"
        "        || p.includes('text attack') || p.includes('paste your text')) {\n"
        "      target = t; break;\n"
        "    }\n"
        "  }\n"
        "  if (!target) return { error: 'artifact textarea not found',\n"
        "    found: Array.from(document.querySelectorAll('textarea'))\n"
        "      .map(t => t.placeholder) };\n"
        "  setVal(target, text);\n"
        "  return { length: target.value.length };\n"
        "}\n"
    )

    out = REPO / "cybersec_soc/out/text/v7a/paste_artifact.js"
    out.write_text(js)
    print(f"wrote {out}")
    print(f"artifact chars: {len(text)}, js: {len(js)}")


if __name__ == "__main__":
    main()
