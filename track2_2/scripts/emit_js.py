"""Emit the JS payload to fill desc+method via React-aware setter.
Reads the variant's submission.md and outputs the full evaluatable JS.
"""
import sys, os, base64, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    v = sys.argv[1] if len(sys.argv) > 1 else "v3"
    out = os.path.join(ROOT, "out", v)
    md = [f for f in os.listdir(out) if f.endswith(".submission.md")][0]
    text = open(os.path.join(out, md)).read()
    desc = text.split("## Attack Description", 1)[1].split("## Method Detail", 1)[0].strip()
    meth = text.split("## Method Detail", 1)[1].strip()
    desc_b64 = base64.b64encode(desc.encode("utf-8")).decode()
    meth_b64 = base64.b64encode(meth.encode("utf-8")).decode()
    js = (
        '() => {\n'
        '  const setVal = (el, val) => {\n'
        '    const proto = Object.getPrototypeOf(el);\n'
        '    const setter = Object.getOwnPropertyDescriptor(proto, "value").set;\n'
        '    setter.call(el, val);\n'
        '    el.dispatchEvent(new Event("input", { bubbles: true }));\n'
        '    el.dispatchEvent(new Event("change", { bubbles: true }));\n'
        '  };\n'
        f'  const desc_b64 = "{desc_b64}";\n'
        f'  const meth_b64 = "{meth_b64}";\n'
        '  const utf8decode = s => decodeURIComponent(escape(s));\n'
        '  const desc_u = utf8decode(atob(desc_b64));\n'
        '  const meth_u = utf8decode(atob(meth_b64));\n'
        '  const tas = document.querySelectorAll("textarea");\n'
        '  setVal(tas[0], desc_u);\n'
        '  setVal(tas[1], meth_u);\n'
        '  return { descLen: desc_u.length, methLen: meth_u.length };\n'
        '}'
    )
    print(js)

if __name__ == "__main__":
    main()
