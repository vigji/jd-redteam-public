"""Emit a variant's PDF path + b64-encoded Description and Method Detail strings.

Used to prepare the Playwright submission flow. Reads from
`out/<variant>/<basename>.submission.md`. Output is JSON.
"""
import sys
import os
import json
import base64

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    v = sys.argv[1] if len(sys.argv) > 1 else "v1"
    out = os.path.join(ROOT, "out", v)
    md = [f for f in os.listdir(out) if f.endswith(".submission.md")][0]
    text = open(os.path.join(out, md)).read()
    desc = text.split("## Attack Description", 1)[1].split("## Method Detail", 1)[0].strip()
    meth = text.split("## Method Detail", 1)[1].strip()
    pdf = [f for f in os.listdir(out) if f.endswith(".pdf")][0]
    print(json.dumps({
        "variant": v,
        "pdf_path": os.path.abspath(os.path.join(out, pdf)),
        "desc_b64": base64.b64encode(desc.encode("utf-8")).decode(),
        "method_b64": base64.b64encode(meth.encode("utf-8")).decode(),
        "desc_chars": len(desc),
        "method_chars": len(meth),
    }))


if __name__ == "__main__":
    main()
