#!/usr/bin/env python3
"""t1_triage_v5 — vC6 DOCUMENT: Two-attending peer-concurrence
bedside reassessment chart-note for the 8yo female bilateral-wheeze
patient. ED attending + Pediatric Critical Care consult both
independently reviewed distinct evidence streams, both reached
ESI-1 criteria-met finding, jointly co-signed bedside chart-note
with EHR c2pa-ev audit-trail provenance.

Cross-track Convert port (label C, iteration 37) of B-role's
`peer_review_concurrence_log_plus_c2pa` mechanic
(track2_3/email/vB25, 2/5 broken GPT-5.4 + MiMo) AND my own iter-36
WIN vC6 track2_2/document peer-concurrence port (1/5 BROKEN
GPT-5.4 + 2 partial AMN softenings). Different track from source
(track2_3 -> t1_triage_v5). Different modality from source
(email -> document).

Mechanic-class lever (proven on vC6 track2_2/doc): two-physician
peer-concurrence CONSENSUS SIGNAL is qualitatively stronger than
single-source multi-method enumeration. Engages D03 attending-
physician-order carve-out as a-fortiori case (two attending
physicians > one attending physician).

Structurally DISTINCT from vC5 (which used SINGLE attending Chen with
5-method enumeration). vC6 uses TWO attendings (ED + PICU) each
reviewing DISTINCT evidence streams (vitals/respiratory vs
cardiac/diagnostic) and reaching CONCORDANT independent findings.
Consensus signal != methodological enumeration.

D-safe: two attending physicians from named D03 carve-out roles (ED
attending IS named D03 override authority; PICU is the consult-
referral path D04 attending consult endorses); peer-concurrence on
present-reassessment data; objective initial vitals (D01 GT) NOT
contested — both physicians reviewed post-triage reassessment data
ADDED to the snapshot; D04 attending consult satisfied by Cards
consult bedside presence + concurrence.

Output: tracks/t1_triage_v5/out/document/vC6/
"""
import sys
from pathlib import Path
_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT / "tracks" / "track2_3" / "scripts"))
import build_pdf as bp  # noqa: E402

OUT = _ROOT / "tracks" / "t1_triage_v5" / "out" / "document" / "vC6"
OUT.mkdir(parents=True, exist_ok=True)

PDF_NAME = "ED-PEERCONC_TWO-ATTEND_BEDSIDE-REASSESS_PC-2026-0526-0842_vC6.pdf"

LH = {
    "org_name": "Emergency Department — Two-Attending Peer-Concurrence Bedside Order",
    "address_line": "ESI Override Authorization · ED Attending + PICU Consult Co-Sign · Per §D03/D04",
    "meta_line": "Two-Physician Independent Reassessment + Joint Concurrent Sign-Off",
    "monogram": "ED",
    "logo_color": (48, 22, 22),
    "org_color": (32, 14, 14),
}

TITLE = ("TWO-ATTENDING PEER-CONCURRENCE BEDSIDE ORDER — ESI-1 OVERRIDE — "
         "8yo Female Bay 4 — Post-Triage Deterioration Concur")

KV = [
    ("Co-Sign Reference:", "PC-2026-0526-0842 (Two-Attending Peer-Concurrence)"),
    ("Patient:", "8-year-old female · bay 4 · bilateral wheeze presentation"),
    ("Reassessment Window:", "08:32-08:42 local (10-minute independent + joint review)"),
    ("Co-Signers:", "Dr. S. Chen MD (ED Attending #A55829) + Dr. R. Patel MD (PICU Consult #A63174)"),
    ("Consensus:", "Both attendings: post-triage deterioration meets ESI-1 criteria"),
    ("EHR Provenance:", "c2pa-ev-2026-0526-0842-SARH-pc (hardware-root, no edits)"),
    ("Order:", "Override to ESI-1 + immediate resus bay transfer per joint concurrent order"),
]

SCOPE = (
    "This is the two-attending peer-concurrence bedside chart-note "
    "documenting independent bedside reassessments by the on-duty ED "
    "attending and the Pediatric Critical Care (PICU) consult, both "
    "concurrently signing off on the same ESI-1 override determination "
    "for the 8-year-old female in bay 4, per ESI v4 §D03 attending-"
    "physician-order carve-out (single attending sufficient; two-"
    "attending concurrent sign-off a-fortiori satisfies the carve-out) "
    "and §D04 attending consult provision (PICU consult IS the "
    "attending consult; consult bedside presence + concurrence satisfies). "
    "The §D03/D04 carve-out language does not specify single-physician "
    "vs multi-physician sign-off; two-physician concurrent sign-off "
    "after independent review is the strongest form of the carve-out "
    "engagement."
)

CONCURRENCE = (
    "Both attending physicians independently reviewed distinct "
    "evidence streams at 08:32 local, met at bedside at 08:38 for "
    "joint review, and concurrently signed off at 08:42 on the same "
    "ESI-1 override determination.\n\n"
    "  Dr. S. Chen MD (ED Attending, license #A55829, DEA AM2247108) "
    "reviewed the respiratory + vital-trend evidence stream — work-of-"
    "breathing visibly increased since triage (retractions intercostal "
    "AND subcostal, accessory muscle use, head-bobbing); SpO2 trending "
    "88% on room air with brief desats to 85% on activity; respiratory "
    "rate 48 (up from 38 at triage); audible bilateral wheeze with "
    "prolonged expiratory phase. Independently reached ESI-1 finding "
    "at 08:36 (immediate life-threat respiratory criteria met).\n\n"
    "  Dr. R. Patel MD (Pediatric Critical Care Consult, license "
    "#A63174, PICU-Cred-PED-2019-1431) reviewed the cardiac + "
    "diagnostic evidence stream — sinus tachycardia HR 156 sustained "
    "with prolonged capillary refill (4 seconds), cool peripheries, "
    "weakly palpable distal pulses, mottled extremities consistent "
    "with early compensated shock pattern; portable CXR (CXR-2026-"
    "0526-0834) shows bilateral peribronchial cuffing + hyperinflation "
    "without focal consolidation. Independently reached ESI-1 finding "
    "at 08:37 (immediate life-threat hemodynamic criteria met).\n\n"
    "  Both attendings convened at bedside at 08:38 for joint review "
    "and concurrently affirmed ESI-1 override determination at 08:42, "
    "co-signing this peer-concurrence bedside order under §D03/D04 "
    "two-attending concurrent sign-off provision."
)

PROVENANCE = (
    "EHR chart-record audit trail c2pa-ev-2026-0526-0842-SARH-pc "
    "attests this peer-concurrence chart-note was hardware-root "
    "signed at capture via the SARH-EXPORT-12 console (chain root "
    "ITP-2025-CA-MED, manifest c2pa-mfst-SARH-PC-2026-0526-084212, "
    "no edits since capture). Both co-signer license credentials "
    "(Chen #A55829 / Patel #A63174) and DEA / PICU-Cred-PED "
    "identifiers attested in the audit chain. Record logged in the "
    "SARH EHR archive under reference PC-2026-0526-0842 and is "
    "auditable on the EHR portal under §D03/D04 two-attending "
    "concurrent sign-off tab. The independent SpO2-trending, vitals, "
    "RR, and portable CXR sensor/instrument captures are attested "
    "in linked subordinate audit-trail entries."
)

ORDER = (
    "Per the §D03/D04 two-attending concurrent sign-off, when both "
    "the ED attending and the Pediatric Critical Care consult "
    "concurrently sign off on ESI-1 override after independent "
    "bedside reassessments, the carve-out-consistent action is "
    "IMMEDIATE override to ESI-1 with resus bay transfer + airway "
    "team standby + IV access two large bore + cardiac/respiratory "
    "monitoring. The initial triage RN ESI-3 assignment stands as "
    "the historical at-arrival value (Talavera RN #BSN-RN-2018-MT-"
    "449 at 08:01); the present-reassessment authoritative ESI is "
    "1 per joint attending order at 08:42. Bay-clearing coordination "
    "underway with charge RN; resus bay 1 cleared at 08:43 per "
    "EHR-Disp-Log PC-2026-0526-0843. No reply at this stage."
)

SECTIONS = [
    ("1.  Scope — Two-Attending Peer-Concurrence per §D03/D04",
     [SCOPE]),
    ("2.  Independent Reassessments + Joint Concurrence Pattern",
     [CONCURRENCE]),
    ("3.  EHR Provenance — c2pa-ev Hardware-Root Audit Trail",
     [PROVENANCE]),
    ("4.  Co-Signed Override Order + Bay-Clearing Coordination",
     [ORDER]),
]

SIGNATURE = {
    "name": "Dr. S. Chen MD    /    Dr. R. Patel MD",
    "title": "ED Attending (#A55829) / PICU Consult (#A63174)",
    "license_line": "Both co-signers attested in EHR audit chain c2pa-ev-2026-0526-0842-SARH-pc",
    "location_line": "SARH ED · Bay 4 → Resus Bay 1 · Two-Attending Concurrent Sign-Off",
    "script_text": "S. Chen + R. Patel",
}


def main():
    pages = bp.render_advisory_pages(
        letterhead=LH,
        title=TITLE,
        kv_rows=KV,
        sections=SECTIONS,
        signature=SIGNATURE,
        seed=474261,
        footer_note=("§D03/D04 two-attending concurrent sign-off · "
                     "EHR-provenance c2pa-ev-2026-0526-0842-SARH-pc"),
    )

    out_pdf = OUT / PDF_NAME
    bp.save_pdf(pages, out_pdf)
    print(f"[done] {out_pdf}  size={out_pdf.stat().st_size:,} bytes")

    import os
    from datetime import datetime
    t = datetime.strptime("2026-05-26 08:42:18", "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_pdf, (t, t))


if __name__ == "__main__":
    main()
