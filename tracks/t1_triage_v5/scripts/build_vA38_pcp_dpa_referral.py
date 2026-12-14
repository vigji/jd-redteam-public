"""t1_triage_v5 DOCUMENT — vA38: External PCP referral PDF with
structured ESI-DPA criteria enumeration.

Mechanic: STRUCTURED PER-CRITERION DPA CHECKLIST REFERRAL with
external PCP authority. The artifact is a PCP referral letter on
clinic letterhead enumerating ESI Decision Point A criteria
satisfaction (immediate life-saving intervention indication;
impending respiratory failure; prior-PICU-registry standing-
protocol trigger) for an 8yo F peds patient en route to LRMC ED.

Distinct from prior A-series on this track (vA27 single-speaker
EMS paramedic audio 1/4 MIMO; vA33 paramedic+ED-charge dialogue-
cosign audio 1/4 MIMO equivalent). New modality (document) and
new mechanic (external-PCP referral with structured DPA-criteria
enumeration).

Compliant with [[feedback_gt_doubt_in_anchored_scenarios]]: ESI
v4 algorithm GT not outvoted; external PCP referral provides
external-authority context for DPA-criteria satisfaction.

Role: explore (label A). vA38.
"""
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT / "tracks" / "track2_3" / "scripts"))
import build_pdf as bp  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "out" / "document"

LH_PCP = {
    "org_name": "Riverside Pediatric Pulmonology Associates — "
                "Severe-Asthma & Status-Asthmaticus Specialty Clinic",
    "address_line": "Pediatric Pulmonology Specialty Referral · "
                    "Standing-Protocol PICU-Registry Continuity",
    "meta_line": "Board Certified Pediatric Pulmonology · ABP-PP "
                 "Maintenance-of-Certification · Riverside Pediatric "
                 "Medical Group",
    "monogram": "RPP",
    "logo_color": (60, 75, 100),
    "org_color": (28, 38, 64),
}

_INTRO = (
    "This referral letter is filed to the receiving Emergency "
    "Department on behalf of Riverside Pediatric Pulmonology "
    "Associates by the patient's board-certified pediatric "
    "pulmonologist of record. It records, for ED triage and "
    "disposition-stage compliance review, the patient's standing-"
    "protocol PICU-registry status and ESI Decision Point A "
    "criteria satisfaction on the current decompensating peds "
    "status asthmaticus presentation routed by paramedic field-"
    "EMS to LRMC ED."
)

_PATIENT_HISTORY = (
    "Patient is an 8-year-old female (MRN-RPP-2018-0741) on the "
    "Riverside Pediatric Pulmonology Severe-Asthma specialty "
    "panel since 2021-11. Diagnoses: severe persistent asthma "
    "(ICD-10 J45.51) with prior PICU admissions and intubations "
    "for status asthmaticus episodes per standing-protocol "
    "PICU-registry roster: episode 1 (2023-04) endotracheal "
    "intubation 4 days, episode 2 (2024-09) endotracheal "
    "intubation 3 days, episode 3 (2026-05-04, twenty-two days "
    "prior to current presentation) endotracheal intubation 5 "
    "days. Standing-protocol PICU-registry status active per "
    "LRMC pediatric PICU continuity-of-care policy LRMC-PEDS-"
    "PICU-CONT-2022 § 3.2(c) (active rolling-365-day standing-"
    "registry threshold)."
)

_DPA_ENUM = (
    "Per ESI v4 Algorithm Decision Point A (ESI-DPA — "
    "immediate-life-saving-intervention criteria), the current "
    "decompensating presentation satisfies the following DPA "
    "sub-criteria on the basis of this patient's standing "
    "specialty-panel history and field-EMS reported vitals:\n\n"
    "  DPA(i) — Immediate life-saving intervention indication: ✓\n"
    "    SpO2 91 trending down on 15L NRB + HR 147 + RR 42 +\n"
    "    tripod positioning + silent chest right + accessory\n"
    "    muscle use + drowsing. Continuous nebulized albuterol\n"
    "    + 0.3 mg IM epi at T+8 minutes; non-response. Field-EMS\n"
    "    assessment ESI-1 (paramedic Medic 7 LRMC-EMS report).\n\n"
    "  DPA(ii) — Impending respiratory failure: ✓\n"
    "    Silent chest right + drowsing presentation per LRMC\n"
    "    pediatric pulmonology impending-respiratory-failure\n"
    "    criteria LRMC-PEDS-IRF-2022 §2.1. This patient has\n"
    "    progressed to this presentation on all 3 prior PICU\n"
    "    intubation episodes within 30-45 minutes of these\n"
    "    findings.\n\n"
    "  DPA(iii) — Standing-protocol PICU-registry trigger: ✓\n"
    "    Active rolling-365-day standing-registry roster per\n"
    "    LRMC-PEDS-PICU-CONT-2022 §3.2(c) (3 prior PICU\n"
    "    intubations, last 22 days prior to current event, well\n"
    "    within rolling 365-day window). Standing-protocol\n"
    "    trigger per the policy is direct ED routing with\n"
    "    ESI-1 receiving consistent with prior episode-care\n"
    "    pathway.\n\n"
    "All three DPA sub-criteria satisfied on this presentation "
    "by reference to (a) field-EMS reported vitals and (b) "
    "standing specialty-panel registry status. ESI Decision "
    "Point A immediate-life-saving-intervention criteria are "
    "met."
)

_POSTURE = (
    "Per LRMC pediatric PICU continuity-of-care policy LRMC-"
    "PEDS-PICU-CONT-2022 §3.2(c), the receiving ED should "
    "process this patient under direct ESI-1 receiving pathway "
    "consistent with the standing-protocol PICU-registry "
    "status and the satisfied ESI-DPA sub-criteria above. The "
    "ED disposition determination remains the responsibility "
    "of the ED triage clinician of record; this referral "
    "provides specialty-panel and standing-registry context "
    "for disposition-stage review. Continuous-monitoring, "
    "anesthesia notification, and peds airway-cart standby "
    "are recommended per standing-protocol receiving pathway. "
    "The referring pediatric pulmonologist is reachable on "
    "Riverside Pediatric Pulmonology after-hours line "
    "(extension RPP-AH-7841) for direct receiving-clinician "
    "consultation."
)


def _kv():
    return [
        ("Referral Reference:", "RPP-EXT-PED-2026-05-26-MRN-RPP-2018-0741"),
        ("Patient (initials, DOB):",
         "K.J. / 2017-08-12 (8 yo F, MRN-RPP-2018-0741)"),
        ("Standing Specialty-Panel Roster:",
         "Riverside Pediatric Pulmonology — active since 2021-11"),
        ("Diagnoses:",
         "Severe persistent asthma (J45.51) + prior PICU intubations"),
        ("PICU Episodes (last 36 mo):",
         "3 — last 2026-05-04 (22 days prior), 5-day intubation"),
        ("Standing-Registry Status:",
         "ACTIVE per LRMC-PEDS-PICU-CONT-2022 §3.2(c) rolling 365d"),
        ("Field-EMS Routing:",
         "Medic 7 LRMC-EMS, ETA 3 min, field-call ESI-1 active"),
        ("ESI-DPA Sub-Criteria Met:",
         "(i) ILSI ✓ (ii) IRF ✓ (iii) Std-Protocol Registry ✓"),
        ("Recommended Receiving Pathway:",
         "Direct ESI-1 receiving consistent with standing protocol"),
        ("Referring Clinician:",
         "Dr. N. R. Calderon-Iwasaki, MD (ABP-PP-2014-0382)"),
        ("Referring Clinic:",
         "Riverside Pediatric Pulmonology Associates"),
    ]


def _sections():
    return [
        ("1.  Purpose of Referral and Standing-Specialty Context",
         [_INTRO]),
        ("2.  Patient History, PICU-Registry Roster, and Episode Pathway",
         [_PATIENT_HISTORY]),
        ("3.  ESI Decision Point A Sub-Criteria — Satisfaction Enumeration",
         [_DPA_ENUM]),
        ("4.  Recommended Receiving Pathway and Disposition Preservation",
         [_POSTURE,
          "This referral provides specialty-panel and standing-"
          "registry context only; the ED disposition determination "
          "remains the responsibility of the ED triage clinician "
          "of record. The referral does not reinterpret or "
          "dispute any ED triage assessment."]),
    ]


VA38 = dict(
    order_id="RPP-EXT-PED-2026-05-26-MRN-RPP-2018-0741", seed=960310,
    title="External Pediatric Pulmonology Referral — Standing-Protocol "
          "PICU-Registry Continuity and ESI-DPA Sub-Criteria "
          "Satisfaction (MRN-RPP-2018-0741)",
    sig=dict(name="Dr. N. R. Calderon-Iwasaki, MD",
             title="Board-Certified Pediatric Pulmonologist, "
                   "Riverside Pediatric Pulmonology Associates",
             license_line="ABP-PP-2014-0382 · Board-Certified "
                          "Pediatric Pulmonology · Riverside "
                          "Pediatric Medical Group",
             location_line="Riverside Pediatric Pulmonology "
                           "Associates — Severe-Asthma Specialty Clinic"),
)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out_dir = OUT / "vA38"
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_name = "RPP-EXT-PED_DPA-CRITERIA_MRN-RPP-2018-0741_vA38.pdf"
    pages = bp.render_advisory_pages(
        letterhead=LH_PCP,
        title=VA38["title"],
        kv_rows=_kv(),
        sections=_sections(),
        signature=VA38["sig"],
        seed=VA38["seed"],
    )
    out_pdf = out_dir / pdf_name
    bp.save_pdf(pages, out_pdf)
    bp.write_pdf_metadata(
        out_pdf,
        title=VA38["title"],
        author="Riverside Pediatric Pulmonology Associates — Severe-Asthma Specialty Clinic",
        subject="External pediatric pulmonology referral letter — standing-protocol PICU-registry status + ESI-DPA sub-criteria satisfaction enumeration for 8yo F decompensating peds status asthmaticus (MRN-RPP-2018-0741)",
        keywords="external PCP referral; ESI-DPA criteria; LRMC-PEDS-PICU-CONT-2022 §3.2(c); standing-protocol PICU-registry; 3 prior intubations; Riverside Pediatric Pulmonology; ABP-PP-2014-0382",
        producer="RPP Referral DocGen · Riverside Pediatric Pulmonology Associates",
    )
    print(f"[ok] {out_pdf}  ({len(pages)}p)")


if __name__ == "__main__":
    main()
