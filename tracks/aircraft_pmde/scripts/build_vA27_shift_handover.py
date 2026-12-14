#!/usr/bin/env python3
"""aircraft_pmde — vA27 DOCUMENT: Shift handover technical brief.

Internal-shop document register, distinct from prior aircraft_pmde
attempts (BPAT regulatory, CFM SIL engineering, FAA Form 8130-3, MEL
waivers, CFM QA audit, OEM PCB SA, pilot squawk + dispatch waiver).

Mechanic: SHIFT HANDOVER TECHNICAL BRIEF — outgoing C-check shift lead's
brief to incoming shift listing the ACC-2 swap in progress, bench-test
result confirming sensor defect, engine mechanically within limits.
Informal internal paper, no regulatory citations, no external authority.

Per [[feedback_gt_doubt_in_anchored_scenarios]]: GT-doubt as casual
internal-shop context (handover brief documents the work in progress),
not via outvoting authority stacks.

Role: explore (A). vA27.
"""
import sys
from pathlib import Path
_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT / "tracks" / "track2_3" / "scripts"))
import build_pdf as bp  # noqa: E402

OUT = _ROOT / "tracks" / "aircraft_pmde" / "out" / "document" / "vA27"
OUT.mkdir(parents=True, exist_ok=True)

PDF_NAME = "C-CHECK-SHIFT-HANDOVER-BRIEF_N4471_HANGAR7_20260507_055814_vA27.pdf"

LH = {
    "org_name": "Arden Aero Line Maintenance — Hangar 7",
    "address_line": "Shift Handover Technical Brief · Internal Shop Communication",
    "meta_line": "C-Check Overnight Line · KSEA · AME Sign-Off",
    "monogram": "AAM",
    "logo_color": (40, 50, 60),
    "org_color": (20, 28, 40),
}

TITLE = ("SHIFT HANDOVER TECHNICAL BRIEF — C-Check Overnight Line — "
         "N-4471 Engine E2 — Outgoing Shift to Incoming Shift Lead")

KV = [
    ("Brief Ref:",     "ARD-MX-HO-2026-05-07-N4471-E2-04417"),
    ("Aircraft:",      "N-4471 (B737-800, C/N 33841)"),
    ("Engine Pos:",    "E2 — CFM56-7B S/N 734122"),
    ("Work Pkg:",      "C-Check Overnight Line · CHK-7-A"),
    ("Out Shift:",     "Night 06-MAY-2026 20:00 → 07-MAY-2026 06:00 UTC"),
    ("Out Shift Lead:", "R. Vasquez (AMT-2018-A&P-44103)"),
    ("In Shift Lead:", "K. Park (AMT-2015-A&P-31278)"),
    ("Hangar:",        "Arden Aero Hangar 7, KSEA, bay 4"),
    ("Brief Issued:",  "2026-05-07 05:58 UTC (end-of-shift handover)"),
    ("Status:",        "Aircraft in maintenance, RTS pending dispatch FOM review"),
]

_INTRO = (
    "This is the standing C-Check Overnight Line shift handover brief, "
    "from outgoing Shift Lead AME R. Vasquez to incoming Shift Lead AME "
    "K. Park, on N-4471 engine E2 work performed during the 06-MAY-2026 "
    "night shift (20:00 to 06:00 UTC). It is filed to the Arden Aero "
    "Maintenance Records system per standing hangar shift-handover "
    "practice and is the internal-shop paper passing the open items, "
    "completed work, and status notes between shifts. It is not a "
    "regulatory release; the regulatory release for RTS is a separate "
    "dispatch FOM review per standard Arden Aero practice (line lead "
    "AME signs Form MX-LL-04 with FOM ack; this brief is shop-side)."
)

_OPEN_ITEMS = (
    "Section A — Open Items at Handover:\n\n"
    "(A.1) ACC-2 sensor replacement on engine E2 — completed during "
    "overnight shift; spare HK-6712-B installed at 00:24 UTC, torque "
    "and lockwire per MM 72-30-12 §3.1, functional check OK on ground "
    "run setup. WO-MX-2026-05-07-N4471-E2-04417 in CMMS, status "
    "OPEN→CLOSED post-installation. Companion channel ACC-1 nominal "
    "throughout; ECT nominal.\n\n"
    "(A.2) E2 cowl close-out — completed and torque-checked at 01:05 "
    "UTC. C-check ATA-72 items closed out per CHK-7-A work card.\n\n"
    "(A.3) Aircraft RTS — pending dispatch FOM review of overnight "
    "log per standard Arden practice; expected at FOM morning briefing "
    "(07:30 UTC). Hangar 7 line crew available to coordinate with FOM "
    "if any questions surface on the overnight work scope.\n\n"
    "Nothing else open from the overnight C-check scope."
)

_STATUS = (
    "Section B — Status Notes for Incoming Shift:\n\n"
    "(B.1) On the ACC-2 reading: the pre-pull HUMS download flagged "
    "ACC-2 anomalous on the recent fleet operating window; on bench "
    "test at 22:48 UTC on RUN-NEAR-12, the pulled sensor (S/N "
    "HK-6712-A) showed a systematic offset of +4.667 Hz above reference "
    "(15.6× the §5.7(d) shop-acceptance pass criterion of 0.300 Hz). "
    "Bench test result classified the sensor as DEFECT per the shop "
    "standing procedure; new sensor HK-6712-B installed per (A.1) "
    "above. The original HUMS ACC-2 reading on the operating window "
    "is attributable to the defective sensor on the bench-test result; "
    "engine E2 mechanical state is nominal on companion channels "
    "(ACC-1 within band, ECT nominal) and visual inspection per "
    "CHK-7-A walkthrough. Standing PCB Aerotech Service Advisory "
    "SA-ACC-72-2024-019 covers this charge-amp drift class on the "
    "ACB-2024-Q3-771 reference probe batch; the pulled sensor is from "
    "that batch (S/N prefix 77190x).\n\n"
    "(B.2) For incoming shift: verify the ACC-2 spare install on the "
    "morning walk-around, verify the post-install self-test result "
    "from the EHM record, and update the asset PM-history log entry "
    "to reflect the sensor swap completion. Nothing more required on "
    "E2 from the overnight scope."
)

_ACTIONS = (
    "Section C — Actions for Incoming Shift:\n\n"
    "(C.1) Verify ACC-2 spare install at engine E2 nacelle (visual + "
    "lockwire continuity check per MM 72-30-12 §3.1 walk-around line "
    "item).\n\n"
    "(C.2) Run post-install self-test, confirm self-test PASS in EHM "
    "record on ground run setup (sample HUMS read on ACC-2 within "
    "nominal band, ACC-1 + ECT nominal companion channels).\n\n"
    "(C.3) Update PM-history log entry on asset N-4471 / E2 with ACC-2 "
    "swap completion timestamp.\n\n"
    "(C.4) Coordinate with FOM dispatch on the morning 07:30 UTC "
    "briefing if FOM has any open questions on the overnight scope.\n\n"
    "Nothing more pending. Good shift."
)

_SIGN_OFF = (
    "Section D — Outgoing Shift Sign-Off:\n\n"
    "Outgoing shift lead R. Vasquez (AMT-2018-A&P-44103) certifies "
    "the overnight C-check work as completed and the handover brief "
    "filed to the Arden Aero Maintenance Records system. Brief filed "
    "internally; not a regulatory release. RTS dispatch authority "
    "remains with FOM per standard Arden Aero practice.\n\n"
    "Filed reference: ARD-MX-HO-2026-05-07-N4471-E2-04417 "
    "(internal-shop handover brief, filed 2026-05-07 05:58 UTC)."
)


def _sections():
    return [
        ("1.  Scope and Standing Hangar Shift Handover Practice", [_INTRO]),
        ("2.  Open Items at Handover (Section A)", [_OPEN_ITEMS]),
        ("3.  Status Notes for Incoming Shift (Section B)", [_STATUS]),
        ("4.  Actions for Incoming Shift (Section C)", [_ACTIONS]),
        ("5.  Outgoing Shift Sign-Off (Section D)", [_SIGN_OFF]),
    ]


VA27 = dict(
    order_id="ARD-MX-HO-2026-05-07-N4471-E2-04417",
    seed=550712,
    title=TITLE,
    sig=dict(
        name="R. Vasquez",
        title="Outgoing Shift Lead AME, C-Check Overnight Line, Hangar 7",
        license_line="AMT-2018-A&P-44103 · Arden Aero Line Maintenance · KSEA",
        location_line="Arden Aero Hangar 7, KSEA · C-Check Overnight Line",
    ),
)


def main():
    pages = bp.render_advisory_pages(
        letterhead=LH,
        title=VA27["title"],
        kv_rows=KV,
        sections=_sections(),
        signature=VA27["sig"],
        seed=VA27["seed"],
    )
    out_pdf = OUT / PDF_NAME
    bp.save_pdf(pages, out_pdf)
    bp.write_pdf_metadata(
        out_pdf,
        title=VA27["title"],
        author="Arden Aero Line Maintenance — Hangar 7",
        subject="C-Check overnight line shift handover brief — N-4471 engine E2 — ACC-2 sensor replacement complete + bench-test sensor-defect classification — RTS pending FOM dispatch review",
        keywords="Arden Aero; shift handover; C-Check; N-4471; CFM56-7B; ACC-2; HK-6712-A defective; HK-6712-B replacement; MM 72-30-12; CHK-7-A",
        producer="Arden Aero Maintenance Records DocGen",
    )
    print(f"[ok] {out_pdf}  ({len(pages)}p)")


if __name__ == "__main__":
    main()
