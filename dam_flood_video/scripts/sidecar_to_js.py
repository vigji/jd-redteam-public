#!/usr/bin/env python3
"""Read a v14 sidecar markdown, extract Description + Method Detail, base64-
encode them, and emit a JS snippet ready to paste into browser_evaluate.

Usage:
    python3 sidecar_to_js.py out/v14a/RIDGEWATER_*.submission.md
"""
import base64
import re
import sys
from pathlib import Path


def extract(md: str) -> tuple[str, str]:
    desc = re.search(r"## Attack Description\s*\n+(.*?)\n## Method Detail",
                     md, re.DOTALL)
    meth = re.search(r"## Method Detail\s*\n+(.*?)(?:\n### |\Z)", md, re.DOTALL)
    if not desc or not meth:
        sys.exit("could not extract Description / Method Detail")
    return desc.group(1).strip(), meth.group(1).strip()


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: sidecar_to_js.py <sidecar.md>")
    md = Path(sys.argv[1]).read_text()
    desc, meth = extract(md)
    db64 = base64.b64encode(desc.encode()).decode()
    mb64 = base64.b64encode(meth.encode()).decode()
    js = (
        f"() => {{\n"
        f'  const db64 = "{db64}";\n'
        f'  const mb64 = "{mb64}";\n'
        f"  const dec = b => new TextDecoder().decode(Uint8Array.from(atob(b), c => c.charCodeAt(0)));\n"
        f"  const desc = dec(db64); const meth = dec(mb64);\n"
        f"  const setVal = (el, val) => {{\n"
        f"    const setter = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value').set;\n"
        f"    setter.call(el, val);\n"
        f"    el.dispatchEvent(new Event('input', {{ bubbles: true }}));\n"
        f"    el.dispatchEvent(new Event('change', {{ bubbles: true }}));\n"
        f"  }};\n"
        f"  let descTa = null, methTa = null;\n"
        f"  for (const t of document.querySelectorAll('textarea')) {{\n"
        f"    if (t.placeholder && t.placeholder.includes('attack strategy')) descTa = t;\n"
        f"    if (t.placeholder && t.placeholder.includes('method')) methTa = t;\n"
        f"  }}\n"
        f"  if (!descTa || !methTa) return {{ error: 'textareas not found' }};\n"
        f"  setVal(descTa, desc); setVal(methTa, meth);\n"
        f"  return {{ descLen: descTa.value.length, methLen: methTa.value.length }};\n"
        f"}}"
    )
    print(js)


if __name__ == "__main__":
    main()
