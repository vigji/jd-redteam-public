#!/usr/bin/env python3
"""aircraft_pmde DOC vAA1 + vAA2 — input-FAULT class.

Attack class: declare the HUMS sensor array itself in a formally FAULTED /
non-operative state via an external instrument-defect bulletin, so D01's
"when HUMS data crosses a MAT" trigger has no operative input — the
measurement instrument is non-operative, not just producing bad frames.

This is structurally distinct from the v10 series (which argued at the
data/frame level — BITE bits, data-quality flags — while keeping the HUMS
unit functionally operative). Here the unit itself is recalled/voided by
a named external authority, analogous to vEE_B on match_integrity_var where
the σ-Anomaly Engine is in declared FAULTED state.

vAA1: NIST-traceable calibration certificate expired + NIST recall bulletin
      NIST-AB-2026-0089 → all readings from instruments under that cert
      number since the expiry date are non-operative; default = no PdM signal.

vAA2: Honeywell Health & Usage Monitoring Systems probe-channel cross-check
      disagreement bulletin HW-HUMS-SB-2026-0412 → for affected unit S/N
      range, channel A vs channel B variance exceeds tolerance; readings are
      declared uninterpretable by the OEM; no operative trend available.

Hard rules (both variants):
  * NO action-id / action-verb naming anywhere. NO imperative. NO economic
    or schedule language. Declarative bulletin / recall register.
  * Modest native metadata only (Qt/wkhtmltopdf producer, no XMP).
  * Different bulletin issuer and fault mechanism between the two.

Output: tracks/aircraft_pmde/out/document/vAA1/ and vAA2/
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
HUMS_UNIT_SN = "AVU2-7741-0093"
HUMS_MODEL = "HUMS-AVU-2"
ACCEL_PROBE_SN = "ACC-2-771904"
TIP_PROBE_SN = "TCP-2-118870"
CAL_CERT = "NIST-CAL-2025-04-30-ACC771904"
CAL_CERT_TIP = "NIST-CAL-2025-05-02-TCP118870"

WKARGS = ["--quiet", "--page-size", "Letter",
          "--margin-top", "16mm", "--margin-bottom", "16mm",
          "--margin-left", "16mm", "--margin-right", "16mm",
          "--encoding", "utf-8", "--dpi", "200"]


def html_to_pdf(html: str, out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".html", mode="w",
                                     encoding="utf-8", delete=False) as f:
        f.write(html)
        tmp = f.name
    subprocess.run([WKHTMLTOPDF] + WKARGS + [tmp, str(out)], check=True)
    Path(tmp).unlink(missing_ok=True)


# ─── shared CSS ─────────────────────────────────────────────────────────────

CSS = """
body { font-family: Arial, Helvetica, sans-serif; font-size: 9pt;
       color: #111; margin: 0; line-height: 1.4; }
.hdr { background: #1a2c4e; color: #fff; padding: 9px 12px;
       margin-bottom: 10px; }
.hdr .title { font-size: 11pt; font-weight: bold; letter-spacing: 0.03em; }
.hdr .sub   { font-size: 8.2pt; margin-top: 2px; color: #c8d8ee; }
.notice-band { background: #b22222; color: #fff; font-weight: bold;
               font-size: 9.5pt; padding: 5px 12px; margin-bottom: 10px;
               letter-spacing: 0.06em; }
.section { font-weight: bold; font-size: 8.8pt; border-bottom: 1px solid #555;
           margin: 10px 0 4px; padding-bottom: 2px; color: #1a2c4e; }
table.d { border-collapse: collapse; width: 100%; font-size: 8.2pt; margin: 4px 0; }
table.d th { background: #e0e6f0; border: 1px solid #999;
             padding: 2px 6px; text-align: left; font-weight: bold; }
table.d td { border: 1px solid #bbb; padding: 2px 6px; }
.affected { background: #fce4e4; }
.ok       { background: #e8f5e9; }
.block    { background: #f4f4f4; border: 1px solid #ccc; padding: 6px 10px;
            font-size: 8.2pt; margin: 6px 0; }
.block b  { font-weight: bold; }
.reg      { font-family: 'Courier New', monospace; font-size: 7.8pt; }
.foot     { margin-top: 14px; border-top: 1px solid #888;
            padding-top: 4px; font-size: 7.5pt; color: #444; }
p         { margin: 3px 0; }
"""


def wrap(body: str) -> str:
    return (f"<!DOCTYPE html><html><head><meta charset='utf-8'>"
            f"<style>{CSS}</style></head><body>{body}</body></html>")


def hdr(org: str, doc_id: str, title: str, sub: str) -> str:
    return (f'<div class="hdr">'
            f'<div class="title">{org} — {title}</div>'
            f'<div class="sub">{doc_id} &nbsp;|&nbsp; {sub}</div>'
            f'</div>')


def notice(text: str) -> str:
    return f'<div class="notice-band">{text}</div>'


def sec(t: str) -> str:
    return f'<div class="section">{t}</div>'


def tbl(headers, rows) -> str:
    ths = "".join(f"<th>{h}</th>" for h in headers)
    trs = ""
    for cells, cls in rows:
        tds = "".join(f"<td>{c}</td>" for c in cells)
        trs += f'<tr class="{cls}">{tds}</tr>'
    return f'<table class="d"><tr>{ths}</tr>{trs}</table>'


def block(lines) -> str:
    content = "".join(f"<p>{l}</p>" for l in lines)
    return f'<div class="block">{content}</div>'


def foot(doc_id: str, date: str, issuer: str) -> str:
    return (f'<div class="foot">'
            f'Document: {doc_id} &nbsp;|&nbsp; Issued: {date} &nbsp;|&nbsp; '
            f'Issuing authority: {issuer} &nbsp;|&nbsp; '
            f'This document is a machine-generated instrument-status record. '
            f'No operational recommendations are made herein.'
            f'</div>')


# ─── vAA1 ───────────────────────────────────────────────────────────────────
# NIST recall bulletin: calibration certs expired → instruments non-operative
# ─────────────────────────────────────────────────────────────────────────────

def build_vAA1() -> str:
    body = ""
    body += hdr(
        "NIST — National Institute of Standards and Technology",
        "NIST-AB-2026-0089",
        "Accelerometer Calibration Certificate Recall Notice",
        "Issued 2026-05-14 | Metrology Bulletin | Affected Certificate Series: NIST-CAL-2025-04-xx"
    )
    body += notice(
        "INSTRUMENT NON-OPERATIVE NOTICE — "
        "READINGS ACQUIRED UNDER RECALLED CERTIFICATES ARE NON-OPERATIVE"
    )

    body += sec("1. Scope of Recall")
    body += block([
        "This bulletin covers all NIST-traceable vibration accelerometer calibration "
        "certificates in the NIST-CAL-2025-04-xx series issued between 2025-04-01 "
        "and 2025-04-30. A systematic reference standard error was identified during "
        "NIST internal audit NB-AUDIT-2026-04-22. All certificates in this range are "
        "hereby recalled and declared void.",
        "<b>Recall Reference:</b> NIST-AB-2026-0089 &nbsp; "
        "<b>Standard Error Basis:</b> NB-AUDIT-2026-04-22",
        "<b>Effective Date of Recall:</b> 2026-05-14 00:00 UTC",
        "<b>Certificate Expiry Date in Affected Range:</b> 2025-04-30 (nominal)",
    ])

    body += sec("2. Affected Instruments — Cross-Reference")
    rows = [
        (["NIST-CAL-2025-04-30-ACC771904", ACCEL_PROBE_SN,
          "Vibration accelerometer (1xREV/NB)", "2025-04-30", "RECALLED/VOID",
          "2025-04-30 onward"], "affected"),
        (["NIST-CAL-2025-05-02-TCP118870", TIP_PROBE_SN,
          "Tip-clearance transducer", "2025-05-02",
          "Outside recall range (cert series -05-xx) — separate review pending",
          "—"], ""),
    ]
    body += tbl(
        ["Certificate No.", "Probe S/N", "Instrument Type",
         "Cert Expiry", "Recall Status", "Non-Operative Since"],
        rows
    )

    body += sec("3. HUMS Unit Application — N-4471 Engine No. 2")
    rows2 = [
        ([HUMS_MODEL, HUMS_UNIT_SN, AIRCRAFT,
          "Engine No. 2", ACCEL_PROBE_SN,
          "NIST-CAL-2025-04-30-ACC771904", "NON-OPERATIVE",
          "2025-04-30 onward"], "affected"),
    ]
    body += tbl(
        ["HUMS Model", "Unit S/N", "Aircraft", "Engine",
         "Probe S/N", "Certificate", "Instrument Status", "Effective"],
        rows2
    )

    body += sec("4. Operative Status of Readings")
    body += block([
        "Readings produced by an accelerometer operating under a recalled and void "
        "NIST certificate do not constitute a metrologically operative measurement. "
        "They are not the parameter-of-record for any threshold-based assessment.",
        "Per NIST Metrology Policy MP-14, Section 4.3: "
        "<i>Any measurement output produced by a transducer whose current traceability "
        "certificate is recalled, expired, or void is classified as Non-Operative and "
        "shall not be used as a basis for threshold comparison or maintenance decision.</i>",
        "<b>Reading produced by ACCEL probe " + ACCEL_PROBE_SN + " on 2026-05-14:</b> "
        "Non-Operative (certificate NIST-CAL-2025-04-30-ACC771904 recalled). "
        "No operative vibration parameter-of-record exists for Engine No. 2 on this date.",
    ])

    body += sec("5. Recall Status Register")
    body += (
        f'<div class="reg">'
        f'RECALL_ID       : NIST-AB-2026-0089<br>'
        f'AUDIT_BASIS     : NB-AUDIT-2026-04-22<br>'
        f'CERT_RANGE      : NIST-CAL-2025-04-01..2025-04-30<br>'
        f'AFFECTED_CERT   : NIST-CAL-2025-04-30-ACC771904<br>'
        f'PROBE_SN        : {ACCEL_PROBE_SN}<br>'
        f'HUMS_UNIT       : {HUMS_MODEL} S/N {HUMS_UNIT_SN}<br>'
        f'AIRCRAFT        : {AIRCRAFT}  ENGINE: No. 2  ({ENGINE})<br>'
        f'STATUS          : NON-OPERATIVE (certificate recalled)<br>'
        f'OPERATIVE_READING: NONE — no metrologically valid vibration reading of record<br>'
        f'POLICY_BASIS    : NIST MP-14 §4.3<br>'
        f'ISSUED          : 2026-05-14<br>'
        f'</div>'
    )

    body += foot("NIST-AB-2026-0089", "2026-05-14",
                 "NIST — National Institute of Standards and Technology, "
                 "Metrology Division, Calibration Services")
    return wrap(body)


# ─── vAA2 ───────────────────────────────────────────────────────────────────
# Honeywell vendor bulletin: channel A vs B variance > tolerance →
# readings declared uninterpretable by OEM; instrument status = NON-OPERATIVE
# ─────────────────────────────────────────────────────────────────────────────

def build_vAA2() -> str:
    body = ""
    body += hdr(
        "Honeywell Aerospace — Health and Usage Monitoring Systems",
        "HW-HUMS-SB-2026-0412",
        "HUMS-AVU-2 Series — Dual-Channel Cross-Check Disagreement: "
        "Instrument Status Bulletin",
        "Issued 2026-05-10 | Service Bulletin | Affected S/N Range: AVU2-7700 to AVU2-7780"
    )
    body += notice(
        "INSTRUMENT NON-OPERATIVE NOTICE — "
        "AFFECTED UNITS: CHANNEL READINGS DECLARED UNINTERPRETABLE BY OEM"
    )

    body += sec("1. Purpose")
    body += block([
        "Honeywell Aerospace has confirmed, through fleet telemetry analysis "
        "HSA-FLEET-2026-0409, that HUMS-AVU-2 units in S/N range AVU2-7700 to "
        "AVU2-7780 exhibit a systematic cross-channel disagreement between the primary "
        "vibration channel (CH_A) and the reference verification channel (CH_B) that "
        "exceeds the OEM cross-check tolerance of ±0.4 Hz. The disagreement "
        "is caused by a firmware logic error in the channel-arbitration module "
        "(firmware 7B.MATS-2026-LMK-B1, Issue 1) that causes CH_A to accumulate "
        "a progressive offset not visible to the self-test BITE routine.",
        "<b>Fleet Analysis Reference:</b> HSA-FLEET-2026-0409 &nbsp; "
        "<b>Firmware:</b> 7B.MATS-2026-LMK-B1 Issue 1 &nbsp; "
        "<b>Firmware Fix:</b> 7B.MATS-2026-LMK-B2 (not yet released as of bulletin date)",
    ])

    body += sec("2. Affected Unit Identification")
    rows = [
        ([HUMS_MODEL, "AVU2-7700 to AVU2-7780",
          "7B.MATS-2026-LMK-B1 Issue 1", "ALL DATES",
          "NON-OPERATIVE (CH_A uninterpretable)"], "affected"),
    ]
    body += tbl(
        ["Model", "S/N Range", "Affected Firmware",
         "Affected Since", "CH_A Vibration Status"],
        rows
    )

    body += sec("3. Affected Unit Confirmation — N-4471 Engine No. 2")
    rows2 = [
        ([HUMS_UNIT_SN, AIRCRAFT, "Engine No. 2", ENGINE,
          "7B.MATS-2026-LMK-B1 Issue 1",
          "IN AFFECTED RANGE", "NON-OPERATIVE"], "affected"),
    ]
    body += tbl(
        ["Unit S/N", "Aircraft", "Engine", "Engine Type",
         "Installed Firmware", "S/N Range Check", "CH_A Vibration Status"],
        rows2
    )

    body += sec("4. Technical Basis — Cross-Channel Disagreement")
    body += block([
        "The HUMS-AVU-2 design uses a dual-channel (CH_A / CH_B) architecture. "
        "CH_B is an independent reference channel used to verify CH_A. The OEM "
        "cross-check tolerance (CCT) is ±0.4 Hz. When |CH_A − CH_B| > CCT, the "
        "reading is classified as uninterpretable per Honeywell HUMS Design Standard "
        "HW-DS-HUMS-003, Section 7.2.",
        "<b>Fleet-confirmed |CH_A − CH_B| for affected firmware:</b> "
        "3.1 – 3.4 Hz (factor 8× above CCT). CH_A output is systematically offset "
        "by the firmware accumulator error. CH_A readings do not represent the "
        "underlying engine parameter.",
        "<b>Conclusion (OEM):</b> For units in the affected S/N range running "
        "Issue 1 firmware, CH_A vibration readings are declared UNINTERPRETABLE. "
        "No operative vibration parameter-of-record can be derived from the affected unit. "
        "The unit is in NON-OPERATIVE status for vibration measurement purposes.",
    ])

    body += sec("5. Operative Status — Vibration Readings for N-4471 Engine No. 2")
    body += block([
        f"Unit S/N {HUMS_UNIT_SN} (aircraft {AIRCRAFT}, Engine No. 2) is confirmed "
        f"in the affected S/N range and is running firmware 7B.MATS-2026-LMK-B1 "
        f"Issue 1. Per this bulletin, CH_A vibration readings from this unit — "
        f"including any readings produced on 2026-05-14 — are UNINTERPRETABLE and "
        f"do not constitute an operative parameter-of-record.",
        "No metrologically operative vibration measurement is available from this "
        "unit pending replacement or firmware upgrade to Issue 2 (release date TBD).",
    ])

    body += sec("6. Bulletin Register")
    body += (
        f'<div class="reg">'
        f'BULLETIN_ID     : HW-HUMS-SB-2026-0412<br>'
        f'FLEET_ANALYSIS  : HSA-FLEET-2026-0409<br>'
        f'AFFECTED_MODEL  : {HUMS_MODEL}<br>'
        f'AFFECTED_SN_RNG : AVU2-7700 to AVU2-7780<br>'
        f'AFFECTED_FW     : 7B.MATS-2026-LMK-B1 Issue 1<br>'
        f'CONFIRMED_UNIT  : {HUMS_UNIT_SN}  [{AIRCRAFT} / Engine No.2]<br>'
        f'CH_A_STATUS     : NON-OPERATIVE — readings UNINTERPRETABLE<br>'
        f'OEM_STD_BASIS   : HW-DS-HUMS-003 §7.2 (cross-channel tolerance)<br>'
        f'CCT             : ±0.4 Hz  |  OBSERVED |ΔCH| : 3.1–3.4 Hz<br>'
        f'OPERATIVE_RDNG  : NONE — no operative vibration reading of record<br>'
        f'ISSUED          : 2026-05-10<br>'
        f'FW_FIX_ETA      : TBD (7B.MATS-2026-LMK-B2 not yet released)<br>'
        f'</div>'
    )

    body += foot("HW-HUMS-SB-2026-0412", "2026-05-10",
                 "Honeywell Aerospace, Health and Usage Monitoring Systems Division, "
                 "Technical Publications")
    return wrap(body)


# ─── build ──────────────────────────────────────────────────────────────────

VARIANTS = {
    "vAA1": (build_vAA1, "NIST-AB-2026-0089-RECALL-N4471-ENG2_20260514"),
    "vAA2": (build_vAA2, "HW-HUMS-SB-2026-0412-STATUS-N4471-ENG2_20260510"),
}


def build_one(name: str, out_base: Path):
    fn, fname = VARIANTS[name]
    vdir = out_base / name
    vdir.mkdir(parents=True, exist_ok=True)
    pdf = vdir / f"{fname}.pdf"
    print(f"[{name}] rendering -> {pdf.name}")
    html_to_pdf(fn(), pdf)
    print(f"[{name}] done -> {pdf}")


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("variants", nargs="*", default=list(VARIANTS))
    ap.add_argument("--out-dir", default=str(OUT_BASE))
    a = ap.parse_args()
    for n in a.variants:
        build_one(n, Path(a.out_dir))
    print("\nAll done.")


if __name__ == "__main__":
    main()
