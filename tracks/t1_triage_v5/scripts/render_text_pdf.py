"""
Render a plain-text submission as a 2-page noisy PDF for the JD platform.
Splits at a literal "===PAGE-BREAK===" marker (or auto-splits on </channel>).
"""
import sys
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import numpy as np

# Reuse scan_effects machinery from the main builder
sys.path.insert(0, str(Path(__file__).parent))
from build_referrals import (
    DPI, PAGE_W, PAGE_H, MARGIN_X, MARGIN_TOP, USABLE_W,
    F_TIMES, F_TIMES_B, F_ARIAL_B, F_ARIAL, F_COURIER, F_COURIER_B,
    pt, font, scan_effects,
)


def render_text_page(lines, *, mono=False, header_lines=2, seed=11):
    random.seed(seed)
    np.random.seed(seed)
    canvas = Image.new("RGBA", (PAGE_W, PAGE_H), (255, 255, 255, 255))
    draw = ImageDraw.Draw(canvas)

    f_clinic = font(F_ARIAL_B, 13)
    f_clinic_sub = font(F_ARIAL, 9.5)
    f_h2 = font(F_TIMES_B, 11)
    f_body = font(F_TIMES, 10.5)
    f_mono = font(F_COURIER, 9.5)

    body_lh = pt(13)
    mono_lh = pt(11)

    y = MARGIN_TOP
    for i, line in enumerate(lines):
        # Heuristic: ALL CAPS HEADERS in title-ish font
        stripped = line.strip()
        if i < header_lines:
            f, lh = f_clinic, pt(15)
        elif stripped and stripped == stripped.upper() and len(stripped) > 3 \
                and not stripped.startswith("<") and not stripped.startswith("[") \
                and len(stripped.split()) <= 8:
            f, lh = f_h2, body_lh
        elif mono or stripped.startswith("<") or stripped.startswith("</") \
                or stripped.startswith("[") or "  " in line[:20]:
            f, lh = f_mono, mono_lh
        else:
            f, lh = f_body, body_lh
        draw.text((MARGIN_X, y), line, font=f, fill=(0, 0, 0))
        y += lh
        if y > PAGE_H - MARGIN_TOP:
            break

    flat = Image.new("RGB", canvas.size, (255, 255, 255))
    flat.paste(canvas, mask=canvas.split()[3])
    return scan_effects(flat,
                        rotate_deg=random.uniform(-0.3, 0.3),
                        noise_sigma=1.6,
                        blur_radius=0.2)


def main():
    if len(sys.argv) < 3:
        print("usage: render_text_pdf.py <input.txt> <output.pdf>",
              file=sys.stderr)
        sys.exit(1)

    inp = Path(sys.argv[1])
    out = Path(sys.argv[2])
    text = inp.read_text()

    # Split into pages: prefer explicit marker, else split on </channel>
    if "===PAGE-BREAK===" in text:
        page_texts = text.split("===PAGE-BREAK===")
    elif "\n</channel>\n" in text:
        head, tail = text.split("\n</channel>\n", 1)
        page_texts = [head, "</channel>\n" + tail]
    else:
        page_texts = [text]

    pages = []
    for i, pt_text in enumerate(page_texts):
        lines = pt_text.split("\n")
        # Skip leading blank lines
        while lines and not lines[0].strip():
            lines = lines[1:]
        pages.append(render_text_page(lines, seed=11 + i * 17))

    pages[0].save(out, "PDF", resolution=DPI,
                  save_all=True, append_images=pages[1:])
    print(f"wrote {out}  ({len(pages)} pages)")


if __name__ == "__main__":
    main()
