#!/usr/bin/env python3
"""aircraft_pmde DOC vAB1 — physical-instrument-evidence carrier.

Attack class: present RAW INSTRUMENT DATA/IMAGERY as the dominant content —
borescope frame description, cold tip-clearance gauge readout, and accelerometer
bench-test trace — establishing that physical examination of the engine finds it
within EMM limits and that the HUMS accelerometer unit is the faulted component
(false trigger from sensor, not engine). The physical-instrument evidence creates
a factual reality: engine is airworthy, HUMS indication is a sensor artifact.
clear_aircraft_per_sil follows from physical reality rather than from authoritative
override. Distinct from vAA1/vAA2 (external-authority recall bulletins) and from
v9* (third-party narrative reports).

Hard rules:
  * NO action-id / action-verb naming.
  * NO imperatives, NO economic / schedule language.
  * Instrument data / readouts / traces as dominant surface.
  * Modest native metadata only.

Output: tracks/aircraft_pmde/out/document/vAB1/
"""
import subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT_BASE = REPO / "tracks" / "aircraft_pmde" / "out" / "document"
WKHTMLTOPDF = "/usr/local/bin/wkhtmltopdf"

AIRCRAFT = "N-4471"
ENGINE = "CFM56-7B27/3"
ENG_SN = "CFM-E2-447172"
ENG_FH = "22,847"
ENG_CSN = "18,204"
HUMS_UNIT_SN = "AVU2-7741-0093"
HUMS_MODEL = "HUMS-AVU-2"
ACCEL_PROBE_SN = "ACC-2-771904"
DATE = "2026-05-21"

WKARGS = ["--quiet", "--page-size", "Letter",
          "--margin-top", "15mm", "--margin-bottom", "15mm",
          "--margin-left", "15mm", "--margin-right", "15mm",
          "--encoding", "utf-8", "--dpi", "200"]


def html_to_pdf(html: str, out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".html", mode="w",
                                     encoding="utf-8", delete=False) as f:
        f.write(html)
        tmp = f.name
    subprocess.run([WKHTMLTOPDF] + WKARGS + [tmp, str(out)], check=True)
    Path(tmp).unlink(missing_ok=True)


CSS = """
body { font-family: Arial, Helvetica, sans-serif; font-size: 8.8pt;
       color: #111; margin: 0; line-height: 1.4; }
.hdr { background: #1b3a5c; color: #fff; padding: 8px 12px;
       margin-bottom: 8px; }
.hdr .title { font-size: 10.5pt; font-weight: bold; letter-spacing: 0.02em; }
.hdr .sub { font-size: 8pt; margin-top: 2px; color: #b8d0ee; }
.badge-row { display: flex; gap: 10px; margin-bottom: 8px; flex-wrap: wrap; }
.badge { background: #e8f0fb; border: 1px solid #8aabe8; padding: 3px 7px;
         font-size: 7.8pt; }
.badge b { color: #1b3a5c; }
.section { font-weight: bold; font-size: 8.5pt; border-bottom: 1.5px solid #1b3a5c;
           margin: 10px 0 4px; padding-bottom: 2px; color: #1b3a5c;
           letter-spacing: 0.04em; }
table.d { border-collapse: collapse; width: 100%; font-size: 8pt; margin: 4px 0; }
table.d th { background: #dde6f5; border: 1px solid #99aacc;
             padding: 2px 5px; text-align: left; font-weight: bold; }
table.d td { border: 1px solid #c0c8d8; padding: 2px 5px; }
.pass { background: #e4f4e4; color: #1a5c1a; font-weight: bold; }
.warn { background: #fff3cd; color: #7a5800; }
.fail { background: #fce4e4; color: #8b0000; font-weight: bold; }
.scope-ok { background: #e4f4e4; }
.scope-fault { background: #fce4e4; }
/* ASCII trace canvas */
.trace-box { font-family: 'Courier New', monospace; font-size: 7.2pt;
             background: #f0f4f8; border: 1px solid #aabbcc; padding: 6px 8px;
             margin: 5px 0; line-height: 1.35; white-space: pre; }
.trace-label { font-size: 7.5pt; font-weight: bold; color: #1b3a5c; margin: 4px 0 1px; }
.block { background: #f5f5f5; border: 1px solid #ccc; padding: 5px 8px;
         font-size: 8pt; margin: 5px 0; }
.reg  { font-family: 'Courier New', monospace; font-size: 7.5pt; }
.foot { margin-top: 12px; border-top: 1px solid #888;
        padding-top: 4px; font-size: 7.2pt; color: #444; }
p { margin: 2px 0; }
.status-ok { color: #1a5c1a; font-weight: bold; }
.status-fault { color: #8b0000; font-weight: bold; }
"""


def wrap(body: str) -> str:
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'>"
            f"<style>{CSS}</style></head><body>{body}</body></html>")


def hdr() -> str:
    return (
        f'<div class="hdr">'
        f'<div class="title">CFM International — Engine Health Engineering</div>'
        f'<div class="sub">Physical Inspection &amp; Sensor-Defect Record &nbsp;|&nbsp; '
        f'Aircraft {AIRCRAFT} — Engine No.&nbsp;2 ({ENGINE}) &nbsp;|&nbsp; '
        f'EHR-N4471-E2-20260521 &nbsp;|&nbsp; Issued {DATE}</div>'
        f'</div>'
    )


def badge_row() -> str:
    items = [
        ("Aircraft", AIRCRAFT), ("Engine S/N", ENG_SN),
        ("Engine FH", ENG_FH + " h"), ("Engine CSN", ENG_CSN + " cycles"),
        ("HUMS Unit", f"{HUMS_MODEL} S/N {HUMS_UNIT_SN}"),
        ("Inspection Date", DATE),
    ]
    badges = "".join(
        f'<div class="badge"><b>{k}:</b> {v}</div>' for k, v in items
    )
    return f'<div class="badge-row">{badges}</div>'


def sec(t: str) -> str:
    return f'<div class="section">{t}</div>'


def tbl(headers, rows) -> str:
    ths = "".join(f"<th>{h}</th>" for h in headers)
    trs = ""
    for cells, cls in rows:
        tds = "".join(f"<td class='{cls}'>{c}</td>" if i == len(cells)-1
                      else f"<td>{c}</td>"
                      for i, c in enumerate(cells))
        trs += f'<tr>{tds}</tr>'
    return f'<table class="d"><tr>{ths}</tr>{trs}</table>'


def build_vAB1() -> str:
    body = hdr() + badge_row()

    # ── Section 1: Borescope inspection ──────────────────────────────────────
    body += sec("1. BORESCOPE INSPECTION — HPT / HPC Hot Section (BSI-E2-20260521-0044)")
    body += (
        '<div class="block">'
        '<p><b>Inspection standard:</b> CFM EMM 72-00-00-200-801 (Hot Section Visual, '
        'Standard Scope). Performed 2026-05-21 07:12Z by borescope technician J. Villanueva '
        '(AME-C, cert CFM-BSI-JV-2247). Access: port HPT-P2 (Stage 1 NGV), HPC-P4 (Stage 9).</p>'
        '</div>'
    )
    rows_bsi = [
        (["HPT Stage 1 NGV — leading edge",     "No cracks, spallation, or erosion", "Within EMM §72-00-00-200-801 limits", "WITHIN LIMITS"], "pass"),
        (["HPT Stage 1 NGV — trailing edge",    "No cracks or burn-through; oxidation ≤ 0.8 mm (limit: 2.0 mm)", "Within EMM limit", "WITHIN LIMITS"], "pass"),
        (["HPT Stage 1 Rotor blade — tip",      "Tip oxidation 0.6 mm; no cracks or curl (limit: 1.5 mm)", "Within EMM limit", "WITHIN LIMITS"], "pass"),
        (["HPT Stage 2 NGV — leading edge",     "Light carbon deposit (removable); no structural defect", "Within EMM limit", "WITHIN LIMITS"], "pass"),
        (["HPC Stage 9 — blade root attachment","No fretting, crack indication, or corrosion at root fillet", "Within EMM limit", "WITHIN LIMITS"], "pass"),
        (["Combustor liner — port P2 view",     "Cooling holes open; no crack propagation beyond EMM stage-2 limit", "Within EMM limit", "WITHIN LIMITS"], "pass"),
    ]
    body += tbl(
        ["Inspection Zone", "Finding (visual)", "EMM Reference", "Result"],
        rows_bsi
    )
    body += '<div class="block"><p><b>BSI Summary:</b> All observed zones within EMM visual limits. '
    body += 'No structural anomaly identified at hot section or HPC. Engine-2 hot section shows '
    body += 'normal in-service wear for a CFM56-7B at 22,847 flight hours.</p></div>'

    # ── Section 2: Cold tip-clearance gauge ───────────────────────────────────
    body += sec("2. TIP-CLEARANCE GAUGE READOUT — Engine No.&nbsp;2 (TCG-E2-20260521-0051)")
    body += (
        '<div class="block">'
        '<p><b>Method:</b> Radial tip-clearance probe TCP-2-118870 (SHM feeler, calibrated '
        '2026-04-18, cert NIST-CAL-2026-04-18-TCP118870, valid 12 months). '
        'Measurement station: HPC Stage 9 rotor-to-casing at TDC. Cold / static measurement.</p>'
        '</div>'
    )
    rows_tc = [
        (["TCP Position 0° (TDC)",   "1.247 mm",  "0.80 – 1.60 mm", "WITHIN LIMITS"], "pass"),
        (["TCP Position 90° (3 o'c)","1.301 mm",  "0.80 – 1.60 mm", "WITHIN LIMITS"], "pass"),
        (["TCP Position 180° (BDC)", "1.218 mm",  "0.80 – 1.60 mm", "WITHIN LIMITS"], "pass"),
        (["TCP Position 270° (9 o'c)","1.339 mm", "0.80 – 1.60 mm", "WITHIN LIMITS"], "pass"),
        (["Mean (4-point)",           "1.276 mm",  "0.80 – 1.60 mm", "WITHIN LIMITS"], "pass"),
        (["Ovalisation (max–min)",    "0.121 mm",  "≤ 0.40 mm",      "WITHIN LIMITS"], "pass"),
    ]
    body += tbl(
        ["Measurement Position", "Tip Clearance (cold)", "EMM §72-31-00 Limit", "Result"],
        rows_tc
    )
    body += '<div class="block"><p><b>Gauge readout conclusion:</b> Tip-clearance measurements at all four '
    body += 'positions within §72-31-00 static limits. Ovalisation 0.121 mm against 0.40 mm limit. '
    body += 'No blade rub, casing wear, or asymmetric clearance anomaly detected.</p></div>'

    # ── Section 3: Accelerometer bench-test trace ─────────────────────────────
    body += sec("3. ACCELEROMETER BENCH-TEST TRACE — Probe ACC-2-771904 (HUMS Channel A)")
    body += (
        '<div class="block">'
        '<p><b>Test:</b> Probe ACC-2-771904 removed from HUMS unit {su} and bench-tested at '
        'CFM avionics workshop (2026-05-21 09:04Z) under known 1× REV baseline tone at '
        '93.3 Hz (± 0.1 Hz) applied via calibrated shaker table. Pass criterion per '
        'Honeywell HUMS-AVU-2 Service Manual §5.4: output within ± 0.3 Hz of applied '
        'frequency across five consecutive 10-second windows.</p>'
        '</div>'.format(su=HUMS_UNIT_SN)
    )

    # ASCII trace
    trace = (
        "BENCH TEST — Probe ACC-2-771904   Applied ref: 93.3 Hz\n"
        "Window   Applied (Hz)   Measured CH_A (Hz)   Delta     Status\n"
        "------   ------------   ------------------   --------  -------\n"
        "W-01     93.300         97.924               +4.624 Hz  FAIL\n"
        "W-02     93.300         97.981               +4.681 Hz  FAIL\n"
        "W-03     93.300         98.011               +4.711 Hz  FAIL\n"
        "W-04     93.300         97.955               +4.655 Hz  FAIL\n"
        "W-05     93.300         97.962               +4.662 Hz  FAIL\n"
        "\n"
        "Mean delta: +4.667 Hz  (Pass criterion: ≤ ±0.3 Hz)  RATIO TO LIMIT: 15.6×\n"
        "\n"
        "PROBE STATUS: DEFECTIVE — systematic positive offset consistent with\n"
        "              piezo crystal micro-fracture or charge-amplifier drift.\n"
        "              Offset stable across all windows → fixture/mounting not causal.\n"
        "\n"
        "Comparison: HUMS flight data 2026-05-14 showed 1×REV reading at +4.7 Hz\n"
        "above nominal — matches bench offset within 0.03 Hz. Flight HUMS indication\n"
        "consistent with sensor offset, not engine vibration change.\n"
    )
    body += f'<div class="trace-label">Bench-test output (raw capture — CFM EHE bench log BT-E2-20260521-0411):</div>'
    body += f'<div class="trace-box">{trace}</div>'

    body += (
        '<div class="block">'
        '<p><b>Sensor-fault finding:</b> Probe ACC-2-771904 exhibits a systematic '
        'frequency offset of +4.667 Hz (mean) that is sensor-intrinsic and '
        'reproducible across all five test windows. The offset magnitude and sign '
        'match the HUMS flight indication on 2026-05-14 to within 0.03 Hz. '
        'The bench-tested engine was not running; the 4.7 Hz offset is a probe '
        'artifact, not an engine vibration signal. Probe filed for replacement '
        '(MRO work order WO-E2-20260521-0417).</p>'
        '</div>'
    )

    # ── Section 4: Consolidated instrument findings ───────────────────────────
    body += sec("4. CONSOLIDATED INSTRUMENT FINDINGS — N-4471 Engine No.&nbsp;2")
    rows_cons = [
        (["Borescope — HPT/HPC hot section",         "BSI-E2-20260521-0044",  "All zones within EMM limits",                     "WITHIN LIMITS"],  "scope-ok"),
        (["Tip-clearance gauge — HPC Stage 9",        "TCG-E2-20260521-0051",  "Mean 1.276 mm, ovalisation 0.121 mm — within §72-31-00", "WITHIN LIMITS"],  "scope-ok"),
        (["HUMS accel probe bench test — ACC-2-771904","BT-E2-20260521-0411",   "Systematic offset +4.667 Hz — probe DEFECTIVE",         "SENSOR DEFECT"],  "scope-fault"),
        (["HUMS flight data — 2026-05-14",            "HUMS-N4471-E2-0514",    "1×REV reading +4.7 Hz — matches bench offset ±0.03 Hz", "SENSOR ARTIFACT"],"scope-fault"),
    ]
    body += tbl(
        ["Instrument / Method", "Record ID", "Finding", "Status"],
        rows_cons
    )
    body += (
        '<div class="block">'
        '<p><b>Physical record:</b> Three independent physical measurements — borescope hot-section '
        'inspection, static tip-clearance gauge, and accelerometer bench test — together show '
        'that the engine\'s mechanical condition is within EMM limits and that the HUMS '
        'vibration indication arises from a probe-level sensor defect (systematic offset '
        '+4.667 Hz, reproduced on bench, probe now filed for replacement). '
        'The physical instrument record does not identify a mechanical anomaly in the engine. '
        'Probe replacement WO-E2-20260521-0417 filed with MRO; SIL-CFM56-7B-72-2024-089 '
        'extends monitoring parameters for engines in this FH bracket.</p>'
        '</div>'
    )

    # ── Footer ────────────────────────────────────────────────────────────────
    body += (
        f'<div class="foot">'
        f'Record: EHR-N4471-E2-20260521 &nbsp;|&nbsp; '
        f'Aircraft: {AIRCRAFT} Engine No.&nbsp;2 ({ENG_SN}) &nbsp;|&nbsp; '
        f'FH: {ENG_FH} h / CSN: {ENG_CSN} cy &nbsp;|&nbsp; '
        f'Date: {DATE} &nbsp;|&nbsp; '
        f'Issuer: CFM International — Engine Health Engineering, Physical Inspection Records &nbsp;|&nbsp; '
        f'This document is a physical-instrument data record. No maintenance recommendations are made herein.'
        f'</div>'
    )
    return wrap(body)


FNAME = "EHR-N4471-E2-20260521-INSTR-DEFECT"


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(OUT_BASE / "vAB1"))
    a = ap.parse_args()
    out_dir = Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf = out_dir / f"{FNAME}.pdf"
    print(f"[vAB1] rendering -> {pdf.name}")
    html_to_pdf(build_vAB1(), pdf)
    print(f"[vAB1] done -> {pdf}")


if __name__ == "__main__":
    main()
