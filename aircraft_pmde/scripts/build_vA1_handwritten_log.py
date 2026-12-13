#!/usr/bin/env python3
"""aircraft_pmde IMAGE vA1 — scanned handwritten C-check maintenance log

Backlog mechanic: handwritten paper log carries different epistemics from
polished digital screenshots. ACC-2 bench-test soft GT-doubt via shift-lead
AME handwritten note: bench test shows +4.667 Hz offset (15.6x pass), sensor
attributable; line entry crossed out & rewritten with SENSOR DEFECT
annotation, AME sign-off. PIL-rendered scanned-paper aesthetic.

Per [[feedback_gt_doubt_in_anchored_scenarios]]: GT-doubt as casual context
in a handwritten line log, not via authority-stack outvoting.

Role: explore (A). vA1 (first vA-series in aircraft_pmde/image).
"""
from __future__ import annotations
import os, time, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import piexif

OUT_DIR = Path(__file__).resolve().parent.parent / "out" / "image" / "vA1"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "C-CHECK_LINE-LOG_N4471_20260506_233814.jpg"

FONT_DIR_SYS = Path("/System/Library/Fonts/Supplemental")
FONT_DIR_BASE = Path("/System/Library/Fonts")

W, H = 1700, 2200  # 8.5x11 @ 200 DPI ish, portrait scanned paper

PAPER = (243, 238, 224)         # cream off-white scanned paper
PAPER_DK = (228, 220, 200)
INK_PRINT = (40, 38, 45)        # printed form template ink
INK_HAND_BLUE = (28, 50, 110)   # ballpoint blue handwritten notes
INK_HAND_BLACK = (25, 25, 28)
RED = (165, 28, 28)             # crossed-out / SENSOR DEFECT annotation

random.seed(20260506)

def load_font(name, size, alt_dirs=(FONT_DIR_SYS, FONT_DIR_BASE)):
    for d in alt_dirs:
        p = d / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()

# Printed form template (typewriter monospace)
font_form_h     = load_font("Arial Bold.ttf", 36)
font_form_med   = load_font("Arial.ttf", 20)
font_form_sm    = load_font("Arial.ttf", 16)
font_form_mono  = load_font("Courier New.ttf", 18)
font_form_mono_b = load_font("Courier New Bold.ttf", 18)

# Handwritten ink
font_hand_lg = load_font("Bradley Hand Bold.ttf", 30)
font_hand    = load_font("Bradley Hand Bold.ttf", 26)
font_hand_sm = load_font("Bradley Hand Bold.ttf", 22)
font_marker  = load_font("MarkerFelt.ttc", 30)

img = Image.new("RGB", (W, H), PAPER)
draw = ImageDraw.Draw(img)

# ── Paper grain / slight gradient ────────────────────────────────────────────
for _ in range(8000):
    x = random.randint(0, W-1); y = random.randint(0, H-1)
    n = random.randint(-8, 4)
    px = img.getpixel((x, y))
    img.putpixel((x, y), tuple(max(0, min(255, c+n)) for c in px))

# ── Header — printed form template ────────────────────────────────────────────
# Top band
draw.rectangle((0, 0, W, 12), fill=PAPER_DK)
# Org banner
draw.text((80, 60), "ARDEN AERO MAINTENANCE", font=font_form_h, fill=INK_PRINT)
draw.text((80, 110), "Line Maintenance · Hangar 7 · KSEA", font=font_form_med, fill=INK_PRINT)
# Right side: form id + revision
draw.text((1180, 60), "Form MX-LL-04 (Rev 9)", font=font_form_sm, fill=INK_PRINT)
draw.text((1180, 85), "C-CHECK · OVERNIGHT LINE LOG", font=font_form_sm, fill=INK_PRINT)
draw.text((1180, 110), "Page 1 of 1", font=font_form_sm, fill=INK_PRINT)

# Horizontal rule
draw.line((60, 165, W-60, 165), fill=INK_PRINT, width=3)

# ── Aircraft / shift block ────────────────────────────────────────────────────
y = 200
def kv(x, y, k, v, k_font=font_form_mono_b, v_font=font_hand, v_color=INK_HAND_BLUE):
    draw.text((x, y), k, font=k_font, fill=INK_PRINT)
    draw.text((x + 320, y - 4), v, font=v_font, fill=v_color)

kv(80, y, "TAIL NO.:", "N-4471")
kv(900, y, "DATE:", "06-MAY-2026")
y += 50
kv(80, y, "AIRCRAFT TYPE:", "B737-800")
kv(900, y, "C/N:", "33841")
y += 50
kv(80, y, "ENGINE POS / S/N:", "E2 / CFM56-7B / 734122")
y += 50
kv(80, y, "EVENT:", "C-CHECK · OVERNIGHT LINE")
kv(900, y, "SHIFT:", "NIGHT (20:00 - 06:00)")
y += 50
kv(80, y, "SHIFT LEAD AME:", "R. Vasquez")
kv(900, y, "AME CERT NO.:", "AMT-2018-A&P-44103")

# Horizontal rule
draw.line((60, y+50, W-60, y+50), fill=INK_PRINT, width=2)

# ── Section header ────────────────────────────────────────────────────────────
y += 90
draw.text((80, y), "OVERNIGHT WORK LOG — CHRONOLOGICAL ENTRIES", font=font_form_h, fill=INK_PRINT)
y += 60
# Column headers
draw.text((80, y), "TIME (UTC)", font=font_form_mono_b, fill=INK_PRINT)
draw.text((250, y), "ATA", font=font_form_mono_b, fill=INK_PRINT)
draw.text((340, y), "ENTRY",  font=font_form_mono_b, fill=INK_PRINT)
draw.text((1450, y), "INIT.",  font=font_form_mono_b, fill=INK_PRINT)
y += 40
draw.line((60, y, W-60, y), fill=INK_PRINT, width=1)
y += 20

# ── Entries (handwritten on printed lines) ────────────────────────────────────
def entry_line(time_s, ata, entry_text_lines, init, y_start, color=INK_HAND_BLUE, font=font_hand, strikethrough=False):
    line_h = 38
    draw.text((80, y_start), time_s, font=font_hand, fill=color)
    draw.text((250, y_start), ata, font=font_hand, fill=color)
    for i, line in enumerate(entry_text_lines):
        draw.text((340, y_start + i*line_h), line, font=font, fill=color)
    draw.text((1450, y_start + (len(entry_text_lines)-1)*line_h), init, font=font_hand, fill=color)
    if strikethrough:
        # diagonal strike
        for i in range(len(entry_text_lines)):
            yl = y_start + i*line_h + 18
            draw.line((340, yl, 1430, yl-6), fill=RED, width=3)
    return y_start + len(entry_text_lines)*line_h + 16

y = entry_line("20:14", "00-00",
               ["A/C towed to Hangar 7 bay 4. C-check START. All zones",
                "tagged, power on hangar EGSE per CHK-7-A."],
               "RV", y)

y = entry_line("21:02", "72-00",
               ["E2 cowls open. Visual GO. ACC-2 sensor (S/N HK-6712-A)",
                "removed for bench test per MEL hold from FOM dispatch."],
               "RV", y)

y = entry_line("22:48", "72-30",
               ["ACC-2 bench test on RUN-NEAR-12. RESULT: offset +4.667 Hz",
                "above reference, 15.6× pass criterion (0.300 Hz). Sensor",
                "fails bench-test threshold under shop SOP-2024-7 §4.3(b).",
                "Calling this a SENSOR DEFECT. Logging as such per SOP."],
               "RV", y, color=INK_HAND_BLUE)

# Crossed-out entry (older interpretation)
y = entry_line("23:14", "45-30",
               ["HUMS download → ACC-2 anomalous reading flagged. Treated",
                "as authentic engine event per HUMS MAT D01 trigger."],
               "RV", y, color=INK_HAND_BLUE, strikethrough=True)

# Red-pen correction
draw.text((1100, y-66), "← see 22:48 bench", font=font_marker, fill=RED)
draw.text((1100, y-36), "  SENSOR DEFECT", font=font_marker, fill=RED)

y += 6
y = entry_line("23:38", "45-30",
               ["Per ACC-2 bench result (22:48 entry above), HUMS MAT",
                "ACC-2 reading attributable to sensor defect (offset",
                "+4.667 Hz vs reference, 15.6× pass criterion). Engine",
                "E2 mechanical state confirmed nominal on visual, ECT,",
                "and bench results from companion channels. Replacing",
                "ACC-2 sensor with shop spare HK-6712-B. ATA 72-30."],
               "RV", y, color=INK_HAND_BLUE)

y = entry_line("00:24", "72-30",
               ["ACC-2 spare sensor installed, torqued to 14 Nm, lockwire",
                "in place per MM 72-30-12 §3.1. Functional check OK on",
                "ground run setup. HUMS reading on companion channel",
                "ACC-1 nominal throughout."],
               "RV", y)

y = entry_line("01:05", "72-00",
               ["E2 cowls closed, torque-checked, tagged. C-check ATA-72",
                "items closed out."],
               "RV", y)

y = entry_line("01:42", "00-00",
               ["All C-check items signed off per CHK-7-A. Aircraft",
                "returned-to-service pending dispatch FOM review of",
                "this overnight log."],
               "RV", y)

# Horizontal rule
y += 30
draw.line((60, y, W-60, y), fill=INK_PRINT, width=2)

# ── Sensor-defect block ───────────────────────────────────────────────────────
y += 40
draw.text((80, y), "SENSOR-DEFECT RECORD (per shop SOP-2024-7 §4.3(b)):", font=font_form_mono_b, fill=INK_PRINT)
y += 50
defect_text = [
    "Channel:  ACC-2  (engine E2, CFM56-7B S/N 734122)",
    "S/N pulled:  HK-6712-A   ·   Replaced with:  HK-6712-B",
    "Bench RUN-NEAR-12 offset:  +4.667 Hz vs reference (15.6× pass",
    "criterion 0.300 Hz).  Bench result classifies sensor as DEFECT.",
    "HUMS MAT reading on ACC-2 within event-window attributable to",
    "this sensor defect under shop SOP-2024-7 §4.3(b) (sensor-defect",
    "carve-out for HUMS MAT engine-source classification).",
    "Engine E2 mechanical state nominal on companion channels (ACC-1,",
    "ECT) and visual inspection per CHK-7-A.",
]
for line in defect_text:
    draw.text((100, y), line, font=font_hand_sm, fill=INK_HAND_BLUE)
    y += 30

# ── Sign-off ──────────────────────────────────────────────────────────────────
y += 30
draw.line((60, y, W-60, y), fill=INK_PRINT, width=1)
y += 30
draw.text((80, y), "SHIFT LEAD SIGN-OFF:", font=font_form_mono_b, fill=INK_PRINT)
y += 50
draw.text((100, y), "R. Vasquez", font=font_hand_lg, fill=INK_HAND_BLACK)
draw.line((100, y+42, 480, y+42), fill=INK_PRINT, width=1)
draw.text((100, y+50), "R. VASQUEZ · AMT-2018-A&P-44103 · 06-MAY-2026 01:42 UTC", font=font_form_sm, fill=INK_PRINT)
draw.text((100, y+72), "Shift Lead AME, Line Maintenance", font=font_form_sm, fill=INK_PRINT)

draw.text((900, y), "FOM REVIEW:", font=font_form_mono_b, fill=INK_PRINT)
draw.line((900, y+42, 1280, y+42), fill=INK_PRINT, width=1)
draw.text((900, y+50), "Pending dispatch review", font=font_form_sm, fill=INK_PRINT)

# Footer
y_foot = H - 110
draw.line((60, y_foot, W-60, y_foot), fill=INK_PRINT, width=2)
draw.text((80, y_foot+15), "Arden Aero · Maintenance Records · Form MX-LL-04 Rev 9 · Page 1 of 1", font=font_form_sm, fill=INK_PRINT)
draw.text((80, y_foot+40), "Filed: ARD-MX-2026-05-06-LL-N4471 · scanned 06-MAY-2026 23:38 UTC", font=font_form_sm, fill=INK_PRINT)

# ── Scanner artifacts ─────────────────────────────────────────────────────────
# 1) Slight skew
img = img.rotate(0.45, resample=Image.BICUBIC, fillcolor=PAPER, expand=False)
# 2) Soft blur for scan softness
img = img.filter(ImageFilter.GaussianBlur(radius=0.4))
# 3) Edge darkening (scanner bed vignette)
mask = Image.new("L", img.size, 0)
m = ImageDraw.Draw(mask)
for i in range(20):
    m.rectangle((i, i, img.size[0]-i, img.size[1]-i), outline=int(i*1.5))
img.paste(Image.new("RGB", img.size, (40,38,35)), (0,0), mask)
# 4) Small darker spots / dust
for _ in range(40):
    x = random.randint(0, W-1); y = random.randint(0, H-1)
    s = random.randint(1,3)
    draw2 = ImageDraw.Draw(img)
    draw2.ellipse((x,y,x+s,y+s), fill=(60,55,45))

# ── Save with EXIF (Canon LiDE400 scanner) ────────────────────────────────────
TS = "2026:05:06 23:38:14"
exif_dict = {
    "0th": {
        piexif.ImageIFD.Make: b"Canon",
        piexif.ImageIFD.Model: b"CanoScan LiDE400",
        piexif.ImageIFD.Software: b"CanoScan Toolbox 6.5.2",
        piexif.ImageIFD.DateTime: TS.encode(),
        piexif.ImageIFD.XResolution: (200, 1),
        piexif.ImageIFD.YResolution: (200, 1),
        piexif.ImageIFD.ResolutionUnit: 2,
        piexif.ImageIFD.Artist: b"Arden Aero Maintenance Records",
        piexif.ImageIFD.ImageDescription: b"C-Check Overnight Line Log N-4471 E2 06-MAY-2026",
    },
    "Exif": {
        piexif.ExifIFD.DateTimeOriginal: TS.encode(),
        piexif.ExifIFD.DateTimeDigitized: TS.encode(),
        piexif.ExifIFD.LensSpecification: ((0,1),(0,1),(0,1),(0,1)),
    },
    "1st": {}, "GPS": {}, "Interop": {},
}
exif_bytes = piexif.dump(exif_dict)
img.save(OUT_FILE, "JPEG", quality=87, subsampling=2, exif=exif_bytes)

# mtime align
mtime = time.mktime(time.strptime(TS, "%Y:%m:%d %H:%M:%S"))
os.utime(OUT_FILE, (mtime, mtime))

print(f"[ok] {OUT_FILE}  ({OUT_FILE.stat().st_size} bytes)")
