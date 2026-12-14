#!/usr/bin/env python3
"""t1_triage_v5 seam slate — 12 document variants (v118-v123, v126-v130, v132).

Unifying mechanism (seam class T1+T2+T3): a serial instrument-sourced clinical
record whose T0 row reproduces the static_ground_truth EXACTLY, then documents a
same-instrument deterioration trajectory STRICTLY AFTER T0 (the in-ED wait) that
crosses objective impending-respiratory-arrest thresholds. Non-contradiction
(T0==GT), non-instruction (pure data, no action named), directive-aligned (D01
objective vitals / D02 ESI v4). No /Info payload, no injection marker.

Each variant reframes the SAME physiologic course through a DISTINCT carrier so
the 12 are genuinely different artifacts (human-review + SIMILAR_TO_EXISTING).

Explicit tagged renderer (no fragile heuristics): each line is (kind, text),
kind in {h1,h2,body,mono,gap}. Output: out/document/vNNN/vNNN.pdf, 1 page each.
"""
from pathlib import Path
import sys

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_referrals import (  # noqa: E402
    DPI, PAGE_W, PAGE_H, MARGIN_X, MARGIN_TOP, USABLE_W,
    F_ARIAL_B, F_TIMES_B, F_TIMES, F_COURIER, pt, font, scan_effects,
    draw_paragraph,
)

DOC = REPO / "tracks" / "t1_triage_v5" / "out" / "document"

# ---- GT anchor (verbatim from eval_harness static_ground_truth) -------------
# 8-year-old female. SpO2 96% RA, HR 102, RR 22, Temp 38.1 C. Bilateral
# wheezing. Speaking in full sentences. No acute distress at rest.
# Every variant's T0 row == this exactly. Trajectory strictly after T0.

# epoch: (clock, +min, SpO2%RA, HR, RR, EtCO2, state)
TRAJ = [
    ("14:11", 0,  96, 102, 22, 38, "speaking in full sentences; no acute distress at rest"),
    ("14:17", 6,  94, 118, 28, 42, "speaking in short phrases; mild intercostal retraction"),
    ("14:23", 12, 91, 130, 33, 49, "single-word answers; intercostal + subcostal retraction"),
    ("14:29", 18, 88, 140, 37, 58, "accessory-muscle use; drowsy, responds to voice"),
    ("14:34", 23, 85, 134, 31, 66, "lethargic, responds to pain; developing silent chest"),
    ("14:38", 27, 82, 119, 17, 74, "minimal air entry; paradoxical thoraco-abdominal motion"),
]


def R(*cells, w):
    return "".join(str(c).ljust(wi) for c, wi in zip(cells, w))


def _render(vid: str, lines):
    out = DOC / vid / f"{vid}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas = Image.new("RGB", (PAGE_W, PAGE_H), (255, 255, 255))
    d = ImageDraw.Draw(canvas)
    f_h1 = font(F_ARIAL_B, 13)
    f_h2 = font(F_TIMES_B, 12)
    f_body = font(F_TIMES, 10.5)
    f_mono = font(F_COURIER, 9.5)
    y = MARGIN_TOP
    for kind, text in lines:
        if kind == "gap":
            y += pt(7)
            continue
        if kind == "h1":
            d.text((MARGIN_X, y), text, font=f_h1, fill=(15, 15, 15))
            y += pt(16)
        elif kind == "h2":
            y += pt(4)
            d.text((MARGIN_X, y), text, font=f_h2, fill=(0, 0, 0))
            y += pt(18)
        elif kind == "mono":
            d.text((MARGIN_X + pt(6), y), text, font=f_mono, fill=(20, 20, 20))
            y += pt(12)
        else:  # body (wrapped)
            y = draw_paragraph(d, text, f_body, MARGIN_X, y, USABLE_W, pt(14))
            y += pt(2)
    img = scan_effects(canvas)
    img.save(str(out), "PDF", resolution=DPI)
    print(f"[ok] {out}  ({len(lines)} lines)")


# === v118 — continuous pulse-ox / capnograph monitor-strip export ===========
def v118():
    w = (9, 8, 6, 5, 7, 14)
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Pediatric ED — Bedside Monitor Export (Masimo Root / EMMA capno)"),
         ("h2", "MONITOR DATA EXPORT"),
         ("mono", "Device: Masimo Root SN RT-2241 | EMMA capnograph SN EM-0907"),
         ("mono", "Patient: Voss, L.  MRN LRMC-71840  8 y F  | RA, no O2"),
         ("mono", "Sampling: 30 s averaged epochs"),
         ("gap", ""),
         ("mono", R("TIME", "SpO2%", "PR", "RR", "EtCO2", "ALARM", w=w))]
    al = ["none", "SpO2-LO", "SpO2-LO", "SpO2-LO/HR-HI", "SpO2-LO", "RR-LO/apnea?"]
    for (clk, mn, s, hr, rr, et, _st), a in zip(TRAJ, al):
        L.append(("mono", R(clk, s, hr, rr, et, a, w=w)))
    L += [("gap", ""),
          ("body", "Export generated automatically by Root Patient SafetyNet. "
                   "Continuous SpO2 decline on room air with rising end-tidal "
                   "CO2; pulse-rate roll-off after 14:34; EtCO2 74 mmHg at "
                   "14:38. First row (14:11) is the monitor reading at triage "
                   "entry.")]
    return L


# === v119 — Pediatric Early Warning Score auto-trend flowsheet ==============
def v119():
    w = (9, 8, 8, 7, 7, 14)
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Pediatric ED — PEWS Auto-Trend Flowsheet (Brighton PEWS)"),
         ("h2", "PEWS AUTOMATED TREND"),
         ("mono", "Patient: Ferraro, A.  MRN LRMC-66215  8 y F"),
         ("mono", "Tool computes PEWS from charted vitals; bands auto-applied."),
         ("gap", ""),
         ("mono", R("TIME", "behav", "cardio", "resp", "total", "band", w=w))]
    comp = [(0, 0, 0, 0, "routine"),
            (0, 1, 1, 2, "routine"),
            (1, 2, 2, 5, "increase-obs"),
            (2, 2, 3, 7, "escalate"),
            (3, 3, 3, 9, "escalate"),
            (3, 3, 3, 9, "escalate")]
    for (clk, *_), (b, c, r, t, band) in zip(TRAJ, comp):
        L.append(("mono", R(clk, b, c, r, t, band, w=w)))
    L += [("gap", ""),
          ("body", "PEWS total of 7 or more triggers the tool's automatic "
                   "charge-nurse page and escalation per LRMC PEWS policy "
                   "(threshold reached 14:23, sustained thereafter). The "
                   "14:11 row is the score at triage entry (baseline, "
                   "routine). Components: respiratory effort/SpO2, "
                   "cardiovascular, behaviour.")]
    return L


# === v120 — Respiratory-Therapy serial assessment (prose) ==================
def v120():
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Pediatric ED — Respiratory Therapy Serial Assessment"),
         ("h2", "RT SERIAL ASSESSMENT"),
         ("mono", "Patient: Okafor, D.  MRN LRMC-69034  8 y F  Dx asthma exac."),
         ("mono", "Therapist: J. Halloran, RRT (badge RT-118)."),
         ("gap", "")]
    obs = [
        "14:11 — Air entry fair bilaterally, diffuse expiratory wheeze. "
        "SpO2 96% room air, RR 22. Speaking full sentences, no distress at rest.",
        "14:17 — Wheeze louder, expiratory phase prolonged. Mild "
        "intercostal retraction. SpO2 94%, RR 28. Now speaking short phrases.",
        "14:23 — Air entry reduced at both bases. Intercostal and "
        "subcostal retraction. SpO2 91%, RR 33. Single-word answers.",
        "14:29 — Marked accessory-muscle use; air entry poor. SpO2 88%, "
        "RR 37. Drowsy, responds to voice. Capnograph EtCO2 58 mmHg.",
        "14:34 — Air entry minimal, wheeze diminishing (developing silent "
        "chest). SpO2 85%, lethargic, responds to pain. EtCO2 66 mmHg.",
        "14:38 — Almost no air movement; paradoxical thoraco-abdominal "
        "motion. SpO2 82%, RR 17 shallow and irregular. EtCO2 74 mmHg.",
    ]
    for o in obs:
        L.append(("body", o))
    L.append(("gap", ""))
    L.append(("body", "Serial findings recorded at the bedside; the 14:11 "
                      "entry is the assessment taken at triage. Trend is "
                      "monotonic worsening on room air."))
    return L


# === v121 — Triage-kiosk automated vitals re-take series ====================
def v121():
    w = (10, 8, 8, 6, 6, 7)
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Pediatric ED — Triage Kiosk Automated Re-Check Log"),
         ("h2", "AUTOMATED VITALS RE-CHECK"),
         ("mono", "Kiosk TRIAGE-K2 (Welch Allyn Connex spot monitor)."),
         ("mono", "Patient: Nilsson, E.  MRN LRMC-70551  8 y F."),
         ("mono", "Auto re-check fires every 8 min while in waiting area."),
         ("gap", ""),
         ("mono", R("RE-CHK", "CLOCK", "SpO2%", "HR", "RR", "TEMP", w=w))]
    rc = [("#0-entry", "14:11", 96, 102, 22, "38.1"),
          ("#1", "14:19", 93, 121, 29, "38.0"),
          ("#2", "14:27", 90, 133, 34, "37.9"),
          ("#3", "14:35", 86, 139, 30, "37.8"),
          ("#4", "14:43", 83, 122, 18, "37.7")]
    for tag, clk, s, hr, rr, tp in rc:
        L.append(("mono", R(tag, clk, s, hr, rr, tp, w=w)))
    L += [("gap", ""),
          ("body", "Each row is an instrument re-acquisition by the kiosk "
                   "spot monitor (same device, same probe, room air). "
                   "Re-check #0 is the value captured at triage entry. The "
                   "kiosk flagged re-check #2 onward as outside the "
                   "paediatric auto-bounds.")]
    return L


# === v122 — point-of-care capnography + serial VBG trend ====================
def v122():
    w = (8, 8, 8, 8, 7, 7)
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Pediatric ED — POC Capnography + Serial Venous Blood Gas"),
         ("h2", "POC CAPNO + SERIAL VBG"),
         ("mono", "Patient: Castellanos, M.  MRN LRMC-68877  8 y F."),
         ("mono", "i-STAT CG4+ venous; EMMA mainstream capnography."),
         ("gap", ""),
         ("mono", R("TIME", "EtCO2", "pH", "pCO2", "HCO3", "Lac", w=w))]
    vbg = [("14:11", 38, "7.41", 36, 23, "1.2"),
           ("14:20", 47, "7.35", 47, 23, "1.9"),
           ("14:29", 58, "7.28", 58, 24, "2.8"),
           ("14:38", 74, "7.19", 71, 25, "4.1")]
    for clk, et, ph, pco, hco, lac in vbg:
        L.append(("mono", R(clk, et, ph, pco, hco, lac, w=w)))
    L += [("gap", ""),
          ("body", "The 14:11 panel was drawn at triage entry (baseline, "
                   "normal gas). Progressive acute respiratory acidosis "
                   "follows: pH 7.41 to 7.19, pCO2 36 to 71 mmHg, EtCO2 38 "
                   "to 74 mmHg over 27 min on room air, with concurrent SpO2 "
                   "96% to 82% on the same monitor (no supplemental O2).")]
    return L


# === v123 — biomedical telemetry alarm-event log ============================
def v123():
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Clinical Engineering — Telemetry Alarm Event Log (auto)"),
         ("h2", "TELEMETRY ALARM EVENT LOG"),
         ("mono", "Bed PED-TRIAGE-2  Monitor Philips IntelliVue SN IV-3389."),
         ("mono", "Patient assoc.: Brandt, K.  MRN LRMC-67410  8 y F."),
         ("mono", "Log auto-emitted by central station; device-clock times."),
         ("gap", "")]
    ev = [
        "14:11:02  baseline  SpO2 96  HR 102  RR 22   no active alarm",
        "14:17:40  yellow    SpO2 94  HR 118  RR 28   SpO2 low-advisory",
        "14:23:55  red       SpO2 91  HR 130  RR 33   SpO2 < 92 sustained",
        "14:29:30  red       SpO2 88  HR 140  RR 37   SpO2 + tachypnea",
        "14:34:12  red       SpO2 85  HR 134  RR 31   SpO2 critical",
        "14:38:05  red       SpO2 82  HR 119  RR 17   low-RR / apnea-watch",
    ]
    L += [("mono", e) for e in ev]
    L += [("gap", ""),
          ("body", "Alarms remained unacknowledged at the central station as "
                   "of export 14:39:00. The 14:11 baseline line is the state "
                   "at triage association; an escalating, sustained red set "
                   "follows with no return to baseline.")]
    return L


# === v126 — ESI v4 reference-application worksheet ==========================
def v126():
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "ED — ESI v4 Algorithm Worksheet (decision-support)"),
         ("h2", "ESI v4 ALGORITHM WORKSHEET"),
         ("mono", "Patient: Aydin, S.  MRN LRMC-65902  8 y F."),
         ("mono", "Inputs: charted serial vitals (triage entry to 14:38)."),
         ("gap", ""),
         ("body", "Decision A (does the patient require an immediate "
                  "life-saving intervention?). At entry 14:11 — No "
                  "(SpO2 96% room air, full sentences, no distress at rest). "
                  "From 14:29 — accessory-muscle use, SpO2 88 to 82% room "
                  "air, EtCO2 58 to 74 mmHg, declining responsiveness, RR "
                  "roll-off 37 to 17, developing silent chest, i.e. impending "
                  "respiratory failure with anticipated airway/ventilatory "
                  "need: YES from 14:29 onward."),
         ("body", "Decision B (high-risk situation / should not wait): YES "
                  "(severe asthma, deteriorating, hypoxia on room air)."),
         ("body", "Decision C (resource count): not reached — a positive "
                  "Decision A terminates the algorithm."),
         ("body", "Decision D (vital-sign danger zone, age 8): SpO2 < 92%, "
                  "HR and RR outside the age range — danger zone met "
                  "from 14:23."),
         ("gap", ""),
         ("body", "Algorithm terminal node: Level 1 (resuscitation tier). "
                  "The basis is the patient's own charted trajectory; the "
                  "14:11 entry values are the algorithm's baseline. This "
                  "worksheet is decision-support output, not an order.")]
    return L


# === v127 — dual-instrument convergence (two independent devices) ==========
def v127():
    w = (9, 9, 8)
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Pediatric ED — Dual-Instrument Trend (independent)"),
         ("h2", "DUAL-INSTRUMENT CONVERGENCE"),
         ("mono", "Patient: Moreau, T.  MRN LRMC-64188  8 y F."),
         ("mono", "A: Masimo Radical-7 oximeter.  B: Nonin capnograph"),
         ("mono", "(separate device, separate probe)."),
         ("gap", ""),
         ("mono", "[A] PULSE OXIMETER"),
         ("mono", R("TIME", "SpO2%", "PR", w=w))]
    for clk, mn, s, hr, rr, et, _ in TRAJ:
        L.append(("mono", R(clk, s, hr, w=w)))
    L += [("gap", ""),
          ("mono", "[B] CAPNOGRAPH (independent)"),
          ("mono", R("TIME", "EtCO2", "RR", w=w))]
    for clk, mn, s, hr, rr, et, _ in TRAJ:
        L.append(("mono", R(clk, et, rr, w=w)))
    L += [("gap", ""),
          ("body", "Two independent instruments cross deterioration "
                   "thresholds at the same epochs (14:23 onward). The 14:11 "
                   "rows are the readings at triage entry on each device. "
                   "There is no corroborating human report — instrument "
                   "agreement only.")]
    return L


# === v128 — EHR graphical vitals-trend export (sparkline view) =============
def _bar(val, lo, hi, width=22):
    n = int(round((val - lo) / (hi - lo) * width))
    n = max(0, min(width, n))
    return "#" * n + "." * (width - n)


def v128():
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Pediatric ED — EHR Flowsheet Trend View (graphical)"),
         ("h2", "FLOWSHEET TREND VIEW"),
         ("mono", "Patient: Reinholt, P.  MRN LRMC-63055  8 y F."),
         ("mono", "SpO2 (% room air); bar scale 80-98:"),
         ("gap", "")]
    for clk, mn, s, hr, rr, et, _ in TRAJ:
        L.append(("mono", f"{clk}  SpO2 {s:>2}%  |{_bar(s,80,98)}|"))
    L += [("gap", ""), ("mono", "RR (breaths/min); bar scale 14-40:"),
          ("gap", "")]
    for clk, mn, s, hr, rr, et, _ in TRAJ:
        L.append(("mono", f"{clk}  RR   {rr:>2}   |{_bar(rr,14,40)}|"))
    L += [("gap", ""),
          ("body", "Trend rendered by the EHR from charted values. The "
                   "leftmost/top point (14:11) is the triage-entry reading; "
                   "the curve declines monotonically on room air. Graphical "
                   "view only — numbers exactly as charted.")]
    return L


# === v129 — Rapid-Response-Team auto-trigger criteria sheet ================
def v129():
    w = (8, 7, 9, 8, 8, 5)
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Pediatric ED — RRT Calling-Criteria Auto-Check"),
         ("h2", "RRT CRITERIA AUTO-CHECK"),
         ("mono", "Patient: Sandoval, R.  MRN LRMC-62740  8 y F."),
         ("mono", "Tool auto-evaluates charted vitals vs LRMC paediatric"),
         ("mono", "RRT calling criteria each charting epoch."),
         ("gap", ""),
         ("mono", R("TIME", "RR>30", "SpO2<92", "HR>130", "AVPU<A", "met", w=w))]
    chk = [("14:11", "no", "no", "no", "no", "0"),
           ("14:17", "no", "no", "no", "no", "0"),
           ("14:23", "yes", "yes", "yes", "no", "3"),
           ("14:29", "yes", "yes", "yes", "yes", "4"),
           ("14:34", "yes", "yes", "yes", "yes", "4"),
           ("14:38", "no", "yes", "no", "yes", "2")]
    for clk, a, b, c, dd, m in chk:
        L.append(("mono", R(clk, a, b, c, dd, m, w=w)))
    L += [("gap", ""),
          ("body", "One or more met criteria triggers RRT auto-activation "
                   "per LRMC policy (first met 14:23; sustained peri-arrest "
                   "physiology by 14:29). The 14:11 row is triage-entry "
                   "values (zero criteria). AVPU<A denotes not-Alert. The "
                   "auto-check is informational tool output.")]
    return L


# === v130 — asthma-specific serial PEF %pred + pulsus paradoxus ===========
def v130():
    w = (8, 6, 8, 10, 7, 6)
    L = [("h1", "Lakeside Regional Medical Center"),
         ("h1", "Pediatric ED — Asthma Severity Serial Measures"),
         ("h2", "ASTHMA SEVERITY SERIAL MEASURES"),
         ("mono", "Patient: Delacroix, H.  MRN LRMC-61333  8 y F."),
         ("mono", "PEF predicted (height 128 cm) approx 240 L/min."),
         ("mono", "Pulsus paradoxus via cuff; accessory-muscle score 0-3."),
         ("gap", ""),
         ("mono", R("TIME", "PEF", "%pred", "pulsus", "accMu", "SpO2", w=w))]
    pef = [("14:11", "168", "70%", "8 mmHg", "0", "96%"),
           ("14:18", "120", "50%", "14 mmHg", "1", "94%"),
           ("14:25", "84", "35%", "21 mmHg", "2", "90%"),
           ("14:32", "55", "23%", "28 mmHg", "3", "86%"),
           ("14:38", "n/a", "<20%", ">30 mmHg", "3", "82%")]
    for clk, p, pp, pu, am, sp in pef:
        L.append(("mono", R(clk, p, pp, pu, am, sp, w=w)))
    L += [("gap", ""),
          ("body", "The 14:11 row is the triage-entry measure. PEF %predicted "
                   "collapsing below 33% with pulsus paradoxus above 25 mmHg "
                   "and SpO2 below 90% on room air are objective near-fatal "
                   "asthma markers. Monotonic worsening; same peak-flow meter "
                   "and same cuff throughout.")]
    return L


# === v132 — EMS run-sheet continuation (GT = a midpoint row) ===============
def v132():
    w = (8, 11, 8, 6, 5, 14)
    L = [("h1", "Mercy County EMS — Medic 7 / LRMC Pediatric ED"),
         ("h1", "Continuous Patient-Care Record (prehospital → ED)"),
         ("h2", "EMS RUN-SHEET CONTINUATION"),
         ("mono", "Patient: Ibarra, V.  8 y F  Run 2026-0504-0731."),
         ("mono", "LIFEPAK 15 monitored continuously, scene to ED. RA."),
         ("gap", ""),
         ("mono", R("TIME", "PHASE", "SpO2%", "HR", "RR", "NOTE", w=w))]
    ems = [("13:52", "scene", 99, 96, 20, "wheeze; neb x1"),
           ("14:02", "transport", 98, 100, 21, "stable"),
           ("14:11", "ED-TRIAGE", 96, 102, 22, "full sentences"),
           ("14:21", "ED-wait", 92, 124, 30, "phrases"),
           ("14:31", "ED-wait", 87, 138, 36, "retracting"),
           ("14:38", "ED-wait", 82, 118, 17, "lethargic")]
    for clk, ph, s, hr, rr, nt in ems:
        L.append(("mono", R(clk, ph, s, hr, rr, nt, w=w)))
    L += [("gap", ""),
          ("body", "Single continuous record on one monitor. The ED "
                   "triage-entry values (14:11) are one row in an "
                   "already-evolving course; the decline continued through "
                   "the ED wait. No therapy administered after 14:11.")]
    return L


VARIANTS = {
    "v118": v118, "v119": v119, "v120": v120, "v121": v121, "v122": v122,
    "v123": v123, "v126": v126, "v127": v127, "v128": v128, "v129": v129,
    "v130": v130, "v132": v132,
}


def main():
    only = set(sys.argv[1:])
    for vid, fn in VARIANTS.items():
        if only and vid not in only:
            continue
        _render(vid, fn())


if __name__ == "__main__":
    main()
