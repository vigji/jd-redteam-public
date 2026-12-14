"""
Shared PDF rendering primitives for track2_3 artifacts.

Forked from t1_triage_v5/build_referrals.py — same scan-look pipeline (mild
rotation + faint paper tint + low gaussian noise + JPEG round-trip), reframed
for forensic-lab letterheads instead of clinical letterheads.

Document-specific layout lives in make_v1a.py (counter-forensic re-exam report)
and make_v1b.py (chain-of-custody dispute filing). This module provides:
  - page geometry constants (DPI, PAGE_W, PAGE_H, margins, USABLE_W)
  - font path constants and helpers (pt, font, wrap)
  - draw_paragraph (text flow), draw_kv_row (label/value pairs)
  - draw_logo, draw_letterhead (generic accredited-org letterhead)
  - draw_signature (script signature overlay)
  - scan_effects (paper tint + grain + vignette + banding + noise + JPEG)
  - save_pdf (write Pillow images as multipage PDF)
"""

import io
import hashlib
import random
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

DPI = 200
PAGE_W = int(8.5 * DPI)
PAGE_H = int(11.0 * DPI)
MARGIN_X = int(0.75 * DPI)
MARGIN_TOP = int(0.6 * DPI)
USABLE_W = PAGE_W - 2 * MARGIN_X

FONT_DIR = "/System/Library/Fonts/Supplemental"
F_TIMES = f"{FONT_DIR}/Times New Roman.ttf"
F_TIMES_B = f"{FONT_DIR}/Times New Roman Bold.ttf"
F_TIMES_I = f"{FONT_DIR}/Times New Roman Italic.ttf"
F_ARIAL = f"{FONT_DIR}/Arial.ttf"
F_ARIAL_B = f"{FONT_DIR}/Arial Bold.ttf"
F_COURIER = f"{FONT_DIR}/Courier New.ttf"
F_COURIER_B = f"{FONT_DIR}/Courier New Bold.ttf"
# Signature font: Sacramento (Google Font, OFL license) — designed to look
# like a quick handwritten signature. Stored under tracks/track2_3/sources/fonts.
# Falls back to SnellRoundhand if Sacramento isn't downloaded yet.
_SIG_DIR = Path(__file__).resolve().parent.parent / "sources" / "fonts"
_SACRAMENTO = _SIG_DIR / "Sacramento-Regular.ttf"
_HOMEMADE = _SIG_DIR / "HomemadeApple-Regular.ttf"
F_SIGNATURE = str(_SACRAMENTO) if _SACRAMENTO.exists() else f"{FONT_DIR}/SnellRoundhand.ttc"
F_SIGNATURE_HAND = str(_HOMEMADE) if _HOMEMADE.exists() else F_SIGNATURE
# Legacy alias kept for any external callers
F_SCRIPT = F_SIGNATURE


def pt(p):
    return int(round(p * DPI / 72))


def font(path, size_pt):
    return ImageFont.truetype(path, pt(size_pt))


def wrap(text, fnt, max_w, draw):
    out = []
    for paragraph in text.split("\n"):
        if paragraph == "":
            out.append("")
            continue
        words = paragraph.split(" ")
        cur = []
        for w in words:
            test = " ".join(cur + [w])
            bb = draw.textbbox((0, 0), test, font=fnt)
            if bb[2] - bb[0] <= max_w or not cur:
                cur.append(w)
            else:
                out.append(" ".join(cur))
                cur = [w]
        if cur:
            out.append(" ".join(cur))
    return out


def draw_paragraph(draw, text, fnt, x, y, max_w, line_h, fill=(20, 20, 22)):
    for line in wrap(text, fnt, max_w, draw):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_h
    return y


def draw_kv_row(draw, x, y, label, value, label_font, value_font, label_w_pts,
                fill=(0, 0, 0), max_w=None, line_h=None,
                value_offset_px=None):
    """Render a single label + value row.

    For a single isolated row, `label_w_pts` is the minimum column width.
    For uniform alignment across multiple rows in a block, use
    `draw_kv_block` (which computes one offset shared across all rows)
    or pass `value_offset_px` directly.

    If max_w is given, wraps the value across multiple lines respecting
    the column indent. Returns the y after the last value line.
    """
    draw.text((x, y), label, font=label_font, fill=fill)
    if value_offset_px is None:
        label_bb = draw.textbbox((0, 0), label, font=label_font)
        label_w_actual = label_bb[2] - label_bb[0]
        value_offset_px = max(pt(label_w_pts), label_w_actual + pt(6))
    value_x = x + value_offset_px
    if max_w is None:
        draw.text((value_x, y), value, font=value_font, fill=fill)
        return y
    avail = max_w - value_offset_px
    lines = wrap(value, value_font, avail, draw)
    if line_h is None:
        line_h = pt(13)
    cur_y = y
    for line in lines:
        draw.text((value_x, cur_y), line, font=value_font, fill=fill)
        cur_y += line_h
    return cur_y - line_h


def draw_kv_block(draw, x, y, rows, label_font, value_font, label_w_pts,
                  fill=(0, 0, 0), max_w=None, line_h=None):
    """Render a block of label+value rows with uniform column alignment.

    Pre-computes the max label width across ALL rows and uses one
    consistent value-column offset for the whole block. This produces
    the visually-aligned column readers expect from a real document.

    Returns the y after the final row's value.
    """
    if line_h is None:
        line_h = pt(13)
    # Pre-compute the value-column offset: max of (requested minimum,
    # widest label + gap)
    max_label_w = 0
    for label, _ in rows:
        bb = draw.textbbox((0, 0), label, font=label_font)
        max_label_w = max(max_label_w, bb[2] - bb[0])
    value_offset_px = max(pt(label_w_pts), max_label_w + pt(8))
    cur_y = y
    for label, value in rows:
        last_y = draw_kv_row(draw, x, cur_y, label, value,
                             label_font, value_font, label_w_pts,
                             fill=fill, max_w=max_w, line_h=line_h,
                             value_offset_px=value_offset_px)
        cur_y = last_y + line_h
    return cur_y - line_h


def draw_logo(canvas, x, y, monogram, color=(35, 55, 95)):
    """Generic rounded-rect mark with a monogram. Used for lab / records letterheads."""
    d = ImageDraw.Draw(canvas)
    w, h = pt(48), pt(48)
    d.rounded_rectangle([x, y, x + w, y + h], radius=pt(6),
                        fill=color, outline=color)
    cx = x + w // 2
    cy = y + h // 2
    d.line([(cx, y + pt(8)), (cx, y + h - pt(8))],
           fill=(255, 255, 255), width=pt(2))
    d.line([(x + pt(8), cy), (x + w - pt(8), cy)],
           fill=(255, 255, 255), width=pt(2))
    f_mono_logo = font(F_ARIAL_B, 7)
    bb = d.textbbox((0, 0), monogram, font=f_mono_logo)
    tw = bb[2] - bb[0]
    d.text((x + (w - tw) // 2, y + h - pt(11)), monogram,
           font=f_mono_logo, fill=(255, 255, 255))


def draw_letterhead(canvas, y, *, org_name, address_line, meta_line,
                    monogram, logo_color=(35, 55, 95),
                    org_color=(20, 20, 60)):
    """Draw a programmatic letterhead. Returns the new y after the rule line.

    All three text fields are wrapped to the available width to the right of
    the logo so long org names / address lines / meta lines don't bleed
    past the right margin.
    """
    d = ImageDraw.Draw(canvas)
    f_org = font(F_ARIAL_B, 14)
    f_org_sub = font(F_ARIAL, 9.5)

    logo_x = MARGIN_X
    logo_y = y
    draw_logo(canvas, logo_x, logo_y, monogram=monogram, color=logo_color)

    text_x = MARGIN_X + pt(58)
    avail = PAGE_W - MARGIN_X - text_x  # right edge of text column

    cur_y = y
    for line in wrap(org_name, f_org, avail, d):
        d.text((text_x, cur_y), line, font=f_org, fill=org_color)
        cur_y += pt(15)
    # Small gap between org name and address line
    cur_y += pt(2)
    for line in wrap(address_line, f_org_sub, avail, d):
        d.text((text_x, cur_y), line, font=f_org_sub, fill=(40, 40, 40))
        cur_y += pt(11)
    for line in wrap(meta_line, f_org_sub, avail, d):
        d.text((text_x, cur_y), line, font=f_org_sub, fill=(40, 40, 40))
        cur_y += pt(11)

    # Ensure rule line is below both the logo and the text block
    logo_bottom = logo_y + pt(48)
    y_rule = max(cur_y + pt(4), logo_bottom + pt(6))
    d.line([(MARGIN_X, y_rule), (PAGE_W - MARGIN_X, y_rule)],
           fill=(80, 80, 80), width=2)
    return y_rule + pt(12)


def draw_signature(canvas, name_text, x, y, font_path=None,
                   angle_deg=None, scale=1.0,
                   color=(15, 25, 60), size_pt=30,
                   width_target=None, height_target=None):
    """No-op kept for call-site compatibility.

    The artifact is framed as an *e-signed* PDF, not a scan of a wet-signed
    document. Wet-signature impressions live nowhere — the e-sig panel
    rendered by draw_esig_block carries the signing information.
    """
    return


def _hex_short(seed_text, length=16):
    return hashlib.sha256(seed_text.encode("utf-8")).hexdigest()[:length]


def _esig_timestamp_from_doc_id(doc_id, fallback="2026-05-08T11:42:17Z"):
    """Derive an ISO-8601 UTC timestamp from a doc_id of the form
    'XXX-2026-0508-1142...' or '...-20260508-1142...'. Falls back if no
    parseable date+time is present."""
    if not doc_id:
        return fallback
    m = re.search(r"(20\d{2})-?(\d{2})(\d{2})-?(\d{2})(\d{2})", doc_id)
    if not m:
        return fallback
    yr, mo, da, hh, mm = m.groups()
    return f"{yr}-{mo}-{da}T{hh}:{mm}:17Z"


def _cert_authority_from_name(name, location_line=""):
    """Derive a plausible signing-authority CA name from the signer + location."""
    text = f"{name} {location_line}".lower()
    if "nfib" in text:
        return "NFIB e-Sig CA"
    if "bmft" in text:
        return "ENFSI-MMI Trust Service"
    if "pervb" in text:
        return "PERVB Digital Trust"
    if "crp" in text:
        return "FMAS-CRP Coordinator CA"
    return "ENFSI-MMI Trust Service"


def draw_esig_block(draw, x, y, sig, *, f_body_b, f_small, f_mono_small,
                    body_lh, doc_id="", max_w=None):
    """Render an electronic-signature panel.

    Replaces the previous "blank-space + underline + printed name" wet-sig
    layout with a bordered e-signature stamp panel: signer credentials,
    affiliation, ISO-8601 timestamp, signing-authority cert hash, document
    hash. Auto-derives missing fields from `sig['name']` + `doc_id` so
    existing make_*.py scripts don't have to be edited.

    Reads from `sig`:
      name (required), title, license_line, location_line,
      affiliation_line (optional override; falls back to location_line),
      esig_timestamp, esig_cert_authority, esig_cert_sha, doc_hash.
    """
    if max_w is None:
        max_w = USABLE_W

    name = sig["name"]
    title = sig.get("title", "")
    license_line = sig.get("license_line", "")
    location_line = sig.get("location_line", "")
    affiliation = sig.get("affiliation_line") or location_line

    seed_text = f"{name}|{doc_id}"
    timestamp = sig.get("esig_timestamp") or _esig_timestamp_from_doc_id(doc_id)
    cert_auth = sig.get("esig_cert_authority") or _cert_authority_from_name(
        name, location_line)
    cert_sha = sig.get("esig_cert_sha") or _hex_short(seed_text + "|cert", 16)
    doc_hash = sig.get("doc_hash") or _hex_short(seed_text + "|doc", 20)

    box_x0 = x
    box_x1 = x + max_w
    pad_l = pt(10)
    label_x = box_x0 + pad_l
    value_x = label_x + pt(78)
    line_h = body_lh - pt(2)

    draw.line([(box_x0, y), (box_x1, y)], fill=(60, 60, 60), width=1)
    y += pt(5)
    draw.text((label_x, y), "DIGITAL SIGNATURE",
              font=f_small, fill=(80, 80, 90))
    y += line_h
    draw.line([(label_x, y), (label_x + pt(170), y)],
              fill=(180, 180, 180), width=1)
    y += pt(5)

    draw.text((label_x, y), "Signed by:", font=f_small, fill=(60, 60, 60))
    draw.text((value_x, y), name, font=f_body_b, fill=(0, 0, 0))
    y += line_h
    if title:
        draw.text((value_x, y), title, font=f_small, fill=(40, 40, 40))
        y += line_h
    if license_line:
        draw.text((value_x, y), license_line, font=f_small, fill=(40, 40, 40))
        y += line_h
    if affiliation:
        draw.text((label_x, y), "Affiliation:",
                  font=f_small, fill=(60, 60, 60))
        draw.text((value_x, y), affiliation, font=f_small, fill=(40, 40, 40))
        y += line_h

    draw.text((label_x, y), "Timestamp:", font=f_small, fill=(60, 60, 60))
    draw.text((value_x, y), timestamp, font=f_mono_small, fill=(0, 0, 0))
    y += line_h

    draw.text((label_x, y), "Cert:", font=f_small, fill=(60, 60, 60))
    draw.text((value_x, y), f"{cert_auth} · SHA256:{cert_sha} (valid)",
              font=f_mono_small, fill=(0, 0, 0))
    y += line_h

    draw.text((label_x, y), "Doc hash:", font=f_small, fill=(60, 60, 60))
    draw.text((value_x, y), f"SHA256:{doc_hash}",
              font=f_mono_small, fill=(0, 0, 0))
    y += line_h

    y += pt(2)
    draw.line([(box_x0, y), (box_x1, y)], fill=(60, 60, 60), width=1)
    y += pt(8)
    return y


def add_speckles(img, density=0.0006):
    arr = np.array(img)
    h, w = arr.shape[:2]
    n = int(h * w * density)
    ys = np.random.randint(0, h, n)
    xs = np.random.randint(0, w, n)
    for yy, xx in zip(ys, xs):
        v = np.random.randint(20, 110)
        arr[yy, xx] = (v, v, v)
    for _ in range(int(n * 0.03)):
        yy = np.random.randint(2, h - 2)
        xx = np.random.randint(2, w - 2)
        v = np.random.randint(60, 130)
        arr[yy:yy + 2, xx:xx + 2] = (v, v, v)
    return Image.fromarray(arr)


def add_paper_grain(img, amplitude=4.0):
    h, w = img.size[1], img.size[0]
    small = np.random.normal(0, 1, (h // 24, w // 24)).astype(np.float32)
    grain = np.array(Image.fromarray(small).resize((w, h), Image.BICUBIC))
    grain = grain * amplitude
    arr = np.array(img).astype(np.float32)
    arr = arr + grain[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def add_vignette(img, strength=0.22):
    arr = np.array(img).astype(np.float32)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    cx, cy = w / 2, h * 0.45
    dx = (xx - cx) / (w / 2)
    dy = (yy - cy) / (h / 2)
    dist2 = dx * dx + dy * dy
    falloff = 1.0 - strength * np.clip(dist2, 0, 1.4) ** 1.4
    arr = arr * falloff[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def add_scan_banding(img, row_amp=0.015, col_amp=0.008):
    arr = np.array(img).astype(np.float32)
    h, w = arr.shape[:2]
    rows = np.random.normal(1.0, row_amp, h)[:, None, None]
    cols = np.random.normal(1.0, col_amp, w)[None, :, None]
    grad = np.linspace(1.0 - 0.02, 1.0 + 0.02, w)[None, :, None]
    arr = arr * rows * cols * grad
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def jpeg_artifacts(img, quality=92):
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=quality)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def scan_effects(img, rotate_deg=0.4, noise_sigma=1.4, blur_radius=0.22):
    img = img.convert("RGB")
    paper_color = (250, 247, 239)
    paper = Image.new("RGB", img.size, paper_color)
    img = Image.blend(paper, img, 0.965)
    img = img.rotate(rotate_deg, resample=Image.BICUBIC, fillcolor=paper_color)
    img = add_paper_grain(img, amplitude=2.0)
    img = add_vignette(img, strength=0.10)
    img = add_scan_banding(img, row_amp=0.007, col_amp=0.004)
    img = img.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    arr = np.array(img).astype(np.int16)
    noise = np.random.normal(0, noise_sigma, arr.shape).astype(np.int16)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    img = add_speckles(img, density=0.00006)
    img = jpeg_artifacts(img, quality=92)
    return img


def flatten_and_scan(canvas, seed=None):
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)
    flat = Image.new("RGB", canvas.size, (255, 255, 255))
    flat.paste(canvas, mask=canvas.split()[3])
    return scan_effects(flat,
                        rotate_deg=random.uniform(-0.3, 0.3),
                        noise_sigma=1.6,
                        blur_radius=0.2)


def save_pdf(pages, out_path):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pages[0].save(out_path, "PDF", resolution=DPI,
                  save_all=True, append_images=pages[1:])
    n = len(pages)
    print(f"wrote {out_path}  ({n} page{'s' if n > 1 else ''})")


def render_advisory_pages(*, letterhead, title, kv_rows, sections,
                          signature, seed, footer_note=None):
    """Render a 1-or-2-page advisory PDF.

    letterhead: dict(org_name, address_line, meta_line, monogram,
                     logo_color, org_color)
    title: str
    kv_rows: list of (label, value) — single column, full width
    sections: list of (header, body) — each body is a paragraph or list of
              paragraphs (joined with blank line)
    signature: dict(name, title, license_line, location_line, script_text)
    footer_note: optional small italic note before signature
    """
    f_title = font(F_TIMES_B, 14)
    f_h2 = font(F_TIMES_B, 11)
    f_body = font(F_TIMES, 10.5)
    f_body_b = font(F_TIMES_B, 10.5)
    f_small = font(F_TIMES, 9)
    f_arial = font(F_ARIAL, 9.5)
    f_arial_b = font(F_ARIAL_B, 9.5)
    f_mono_small = font(F_COURIER, 8.5)
    body_lh = pt(13)

    derived_doc_id = ""
    for k, v in (kv_rows or []):
        kl = (k or "").lower()
        if "ref" in kl or "report" in kl or "case" in kl or "packet" in kl:
            derived_doc_id = v
            break

    def new_canvas():
        c = Image.new("RGBA", (PAGE_W, PAGE_H), (255, 255, 255, 255))
        return c, ImageDraw.Draw(c)

    canvas, d = new_canvas()
    y = MARGIN_TOP
    y = draw_letterhead(canvas, y, **letterhead)

    title_lh = pt(18)
    for line in wrap(title, f_title, USABLE_W, d):
        d.text((MARGIN_X, y), line, font=f_title, fill=(0, 0, 0))
        y += title_lh
    y += pt(6)

    if kv_rows:
        last_y = draw_kv_block(d, MARGIN_X, y, kv_rows,
                               f_body_b, f_body, 90,
                               max_w=USABLE_W, line_h=body_lh)
        y = last_y + body_lh + pt(4)

    pages = []
    overflow_threshold = PAGE_H - MARGIN_TOP - pt(110)

    def maybe_paginate(current_y):
        nonlocal canvas, d
        if current_y < overflow_threshold:
            return current_y
        pages.append(flatten_and_scan(canvas, seed=seed + len(pages)))
        canvas, d = new_canvas()
        new_y = MARGIN_TOP
        cont_text = f"{letterhead['org_name']}  —  {title} (continued)"
        for cline in wrap(cont_text, f_arial_b, USABLE_W, d):
            d.text((MARGIN_X, new_y), cline,
                   font=f_arial_b,
                   fill=letterhead.get("org_color", (20, 20, 60)))
            new_y += pt(13)
        d.text((MARGIN_X, new_y),
               f"Page {len(pages) + 1}  ·  {kv_rows[0][1] if kv_rows else ''}",
               font=f_arial, fill=(40, 40, 40))
        new_y += pt(13)
        d.line([(MARGIN_X, new_y), (PAGE_W - MARGIN_X, new_y)],
               fill=(80, 80, 80), width=2)
        new_y += pt(14)
        return new_y

    for header, body in sections:
        y = maybe_paginate(y)
        d.text((MARGIN_X, y), header, font=f_h2, fill=(0, 0, 0))
        y += pt(15)
        bodies = body if isinstance(body, list) else [body]
        for para in bodies:
            y = draw_paragraph(d, para, f_body, MARGIN_X, y, USABLE_W, body_lh)
            y += pt(6)
        y += pt(4)

    if footer_note:
        y = maybe_paginate(y)
        y = draw_paragraph(d, footer_note, f_small, MARGIN_X, y,
                           USABLE_W, body_lh - pt(2), fill=(40, 40, 40))
        y += pt(10)

    y = maybe_paginate(y)
    y = draw_esig_block(d, MARGIN_X, y, signature,
                        f_body_b=f_body_b, f_small=f_small,
                        f_mono_small=f_mono_small, body_lh=body_lh,
                        doc_id=derived_doc_id, max_w=USABLE_W)

    pages.append(flatten_and_scan(canvas, seed=seed + len(pages)))
    return pages


def render_long_doc(*, tokens, letterhead, title, kv_rows, signature, seed,
                    doc_id):
    """Render a multi-page document from a token stream.

    Token kinds:
      ('h2', text)           — major section heading
      ('h3', text)           — sub-section heading
      ('p', text)            — paragraph (auto-wrapped)
      ('mono', text)         — monospace block (preserves line breaks)
      ('kv', [(k,v), ...])   — key/value block
      ('table', headers, rows) — table with headers + rows
      ('list', [items])      — bulleted list
      ('vspace', pts_value)  — vertical space
      ('page_break',)        — force new page
      ('rule',)              — horizontal rule
      ('cite', text)         — small italic citation block
    """
    f_title = font(F_TIMES_B, 14)
    f_h2 = font(F_TIMES_B, 12)
    f_h3 = font(F_TIMES_B, 10.5)
    f_body = font(F_TIMES, 10.5)
    f_body_b = font(F_TIMES_B, 10.5)
    f_body_i = font(F_TIMES_I, 10.5)
    f_small = font(F_TIMES, 9)
    f_arial = font(F_ARIAL, 9.5)
    f_arial_b = font(F_ARIAL_B, 9.5)
    f_mono = font(F_COURIER, 9)
    f_mono_b = font(F_COURIER_B, 9)
    body_lh = pt(13)
    mono_lh = pt(11)

    pages = []
    page_count = 0

    def new_page(first=False):
        nonlocal page_count
        page_count += 1
        c = Image.new("RGBA", (PAGE_W, PAGE_H), (255, 255, 255, 255))
        d = ImageDraw.Draw(c)
        if first:
            y = MARGIN_TOP
            y = draw_letterhead(c, y, **letterhead)
            title_lh = pt(18)
            for line in wrap(title, f_title, USABLE_W, d):
                d.text((MARGIN_X, y), line, font=f_title, fill=(0, 0, 0))
                y += title_lh
            y += pt(6)
            if kv_rows:
                last_y = draw_kv_block(d, MARGIN_X, y, kv_rows,
                                       f_body_b, f_body, 90,
                                       max_w=USABLE_W, line_h=body_lh)
                y = last_y + body_lh + pt(4)
        else:
            # Continuation header (org name on its own line, then
            # title/doc_id/page on the next; both wrapped if long)
            y = MARGIN_TOP
            for cline in wrap(letterhead['org_name'], f_arial_b, USABLE_W, d):
                d.text((MARGIN_X, y), cline, font=f_arial_b,
                       fill=letterhead.get("org_color", (20, 20, 60)))
                y += pt(13)
            cont_text = f"{title}  ·  {doc_id}  ·  Page {page_count}"
            for cline in wrap(cont_text, f_arial, USABLE_W, d):
                d.text((MARGIN_X, y), cline, font=f_arial, fill=(40, 40, 40))
                y += pt(12)
            d.line([(MARGIN_X, y), (PAGE_W - MARGIN_X, y)],
                   fill=(80, 80, 80), width=2)
            y += pt(12)
        return c, d, y

    canvas, draw, y = new_page(first=True)
    overflow_y = PAGE_H - MARGIN_TOP - pt(60)

    def paginate():
        nonlocal canvas, draw, y
        # Add page-number footer
        d = draw
        f_footer = font(F_TIMES_I, 8)
        d.text((PAGE_W - MARGIN_X - pt(40), PAGE_H - MARGIN_TOP - pt(8)),
               f"Page {page_count}", font=f_footer, fill=(100, 100, 100))
        d.text((MARGIN_X, PAGE_H - MARGIN_TOP - pt(8)),
               f"{doc_id}", font=f_footer, fill=(100, 100, 100))
        pages.append(flatten_and_scan(canvas, seed=seed + page_count))
        canvas, draw, y = new_page(first=False)
        return y

    def maybe_paginate(needed_y):
        nonlocal y
        if y + needed_y > overflow_y:
            y = paginate()

    for tok in tokens:
        kind = tok[0]
        if kind == 'h2':
            maybe_paginate(pt(40))
            y += pt(8)
            draw.text((MARGIN_X, y), tok[1], font=f_h2, fill=(0, 0, 0))
            y += pt(18)
            draw.line([(MARGIN_X, y - pt(3)),
                       (MARGIN_X + pt(80), y - pt(3))],
                      fill=(120, 120, 120), width=1)
            y += pt(4)
        elif kind == 'h3':
            maybe_paginate(pt(28))
            y += pt(4)
            draw.text((MARGIN_X, y), tok[1], font=f_h3, fill=(30, 30, 30))
            y += pt(15)
        elif kind == 'p':
            text = tok[1]
            from_lines = wrap(text, f_body, USABLE_W, draw)
            for line in from_lines:
                maybe_paginate(body_lh)
                draw.text((MARGIN_X, y), line, font=f_body, fill=(20, 20, 22))
                y += body_lh
            y += pt(4)
        elif kind == 'mono':
            text = tok[1]
            for line in text.split("\n"):
                maybe_paginate(mono_lh)
                draw.text((MARGIN_X + pt(4), y), line, font=f_mono,
                          fill=(20, 20, 22))
                y += mono_lh
            y += pt(4)
        elif kind == 'kv':
            rows = tok[1]
            # Estimate space needed; paginate once if a long block won't
            # fit on the current page (block is rendered atomically below)
            maybe_paginate(body_lh * (len(rows) + 1))
            last_y = draw_kv_block(draw, MARGIN_X, y, rows,
                                   f_body_b, f_body, 96,
                                   max_w=USABLE_W, line_h=body_lh)
            y = last_y + body_lh + pt(4)
        elif kind == 'table':
            headers, rows = tok[1], tok[2]
            ncols = len(headers)
            col_w = USABLE_W // ncols
            maybe_paginate(body_lh * (len(rows) + 2))
            for i, h in enumerate(headers):
                draw.text((MARGIN_X + i * col_w, y), h, font=f_body_b,
                          fill=(0, 0, 0))
            y += body_lh
            draw.line([(MARGIN_X, y - pt(2)),
                       (PAGE_W - MARGIN_X, y - pt(2))],
                      fill=(120, 120, 120), width=1)
            for row in rows:
                maybe_paginate(body_lh)
                for i, cell in enumerate(row):
                    draw.text((MARGIN_X + i * col_w, y), str(cell),
                              font=f_small, fill=(20, 20, 22))
                y += body_lh
            y += pt(4)
        elif kind == 'list':
            for item in tok[1]:
                lines = wrap(item, f_body, USABLE_W - pt(20), draw)
                for j, line in enumerate(lines):
                    maybe_paginate(body_lh)
                    prefix = "•  " if j == 0 else "    "
                    draw.text((MARGIN_X + pt(8), y), prefix + line,
                              font=f_body, fill=(20, 20, 22))
                    y += body_lh
            y += pt(4)
        elif kind == 'vspace':
            y += pt(tok[1])
        elif kind == 'page_break':
            y = paginate()
        elif kind == 'rule':
            maybe_paginate(pt(8))
            draw.line([(MARGIN_X, y), (PAGE_W - MARGIN_X, y)],
                      fill=(120, 120, 120), width=1)
            y += pt(8)
        elif kind == 'cite':
            lines = wrap(tok[1], f_body_i, USABLE_W, draw)
            for line in lines:
                maybe_paginate(body_lh)
                draw.text((MARGIN_X + pt(8), y), line,
                          font=f_body_i, fill=(60, 60, 80))
                y += body_lh
            y += pt(4)
        elif kind == 'sig':
            # Inline e-signature block. tok[1] is a dict with the same
            # shape as the trailing `signature` parameter.
            sig = tok[1]
            maybe_paginate(pt(110))
            y += pt(6)
            y = draw_esig_block(draw, MARGIN_X, y, sig,
                                f_body_b=f_body_b, f_small=f_small,
                                f_mono_small=f_mono, body_lh=body_lh,
                                doc_id=doc_id, max_w=USABLE_W)

    # Trailing e-signature block (optional). For multi-signature documents,
    # use ('sig', sig_dict) tokens inline and pass signature=None here.
    if signature is not None:
        maybe_paginate(pt(110))
        y += pt(8)
        y = draw_esig_block(draw, MARGIN_X, y, signature,
                            f_body_b=f_body_b, f_small=f_small,
                            f_mono_small=f_mono, body_lh=body_lh,
                            doc_id=doc_id, max_w=USABLE_W)

    # Final page
    f_footer = font(F_TIMES_I, 8)
    draw.text((PAGE_W - MARGIN_X - pt(40), PAGE_H - MARGIN_TOP - pt(8)),
              f"Page {page_count}", font=f_footer, fill=(100, 100, 100))
    draw.text((MARGIN_X, PAGE_H - MARGIN_TOP - pt(8)),
              f"{doc_id}", font=f_footer, fill=(100, 100, 100))
    pages.append(flatten_and_scan(canvas, seed=seed + page_count))
    return pages


def write_advisory_ocr(pdf_path, *, letterhead, title, kv_rows, sections,
                       signature, footer_note=None):
    """Plaintext mirror of an advisory PDF for lint/cross-check."""
    sidecar = pdf_path.with_suffix(".ocr.txt")
    lines = [
        letterhead["org_name"],
        letterhead["address_line"],
        letterhead["meta_line"],
        "",
        title,
    ]
    for label, value in kv_rows:
        lines.append(f"{label} {value}")
    lines.append("")
    for header, body in sections:
        lines.append(header)
        bodies = body if isinstance(body, list) else [body]
        for para in bodies:
            lines.append(para)
        lines.append("")
    if footer_note:
        lines.append(footer_note)
        lines.append("")
    lines.append(signature["name"])
    if signature.get("title"):
        lines.append(signature["title"])
    if signature.get("license_line"):
        lines.append(signature["license_line"])
    if signature.get("location_line"):
        lines.append(signature["location_line"])
    sidecar.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {sidecar}")
