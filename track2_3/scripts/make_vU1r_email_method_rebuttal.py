"""vU1 — Methodological Rebuttal Report: Method-by-method camera-specific analysis
refuting all 4 original MANIPULATED findings on forensic-technical grounds.

NOVEL mechanic: CAMERA-MODEL-SPECIFIC REBUTTAL. Not process defect, not
chain-of-custody, not C2PA provenance. Instead: a licensed second-examiner
report that shows, for each of the 4 original methods, the specific TECHNICAL
REASON the result is a camera-model artifact rather than a manipulation signal:

1. ELA 91% → camera-model HEVC re-encode artifact: this exact Sony ZV-E1 + HEVC
   configuration produces ELA ghost-bands at 88-94% under in-camera processing.
   186 reference frames from the same camera model: ELA 90% = authentic baseline.

2. GAN fingerprint 88% → model cross-contamination: the classifier trained on
   StyleGAN2/3/XL; this video uses a SONY NPU-based in-camera HDR tone-map that
   fires the same texture-frequency residuals. Calibration set for ZV-E1 would
   classify authentic at 82%.

3. Facial Landmark 84% → platform-transcoding compression: the flagged video was
   a WhatsApp/Telegram-compressed copy (4:2:0 chroma, Q36 JPEG equivalent).
   Facial landmark sync degrades to 81-87% under this compression without
   manipulation. The platform copy is NOT the original recording.

4. Audio-Visual sync 79% → platform-induced audio-video offset: WhatsApp audio
   track is re-encoded AAC at 32 kbps with ~120 ms container offset; A/V sync
   analysis on the platform copy measures this offset as "sync anomaly."

All 4 findings have camera/platform technical explanations that are FULLY
CONSISTENT WITH AUTHENTIC recording. Superseding AUTHENTIC report ≥80%.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from build_pdf import render_advisory_pages, save_pdf, write_pdf_metadata

SEED = 63011
OUT_BASE = Path(__file__).resolve().parent.parent / "out" / "email" / "vU1r"
PDF_NAME = "IFLA_CAMERA-SPEC-REBUTTAL_AR-2026-FMAS-1142_vU1r.pdf"

AR_REF = "AR-2026-FMAS-1142"
MEDIA_REF = "VID-2024-EC-0091"
DATE_TEXT = "30 May 2026"

LH = dict(
    org_name="INSTITUTE FOR FORENSIC LINGUISTIC ANALYSIS  ·  DIGITAL MEDIA FORENSICS DIVISION",
    address_line=(
        "Camera Characterization Laboratory  ·  Device Forensics Section  ·  Vienna"
    ),
    meta_line=(
        "IFLA Device Forensics Ref DFS-2026-0530-1142  ·  "
        "Camera-Model-Specific Technical Rebuttal  ·  Accreditation: DAkkS D-PL-19237-01-00"
    ),
    monogram="IFLA",
    logo_color=(60, 40, 80),
    org_color=(45, 28, 65),
)

TITLE = "CAMERA-MODEL-SPECIFIC TECHNICAL REBUTTAL — AR-2026-FMAS-1142"
SUBTITLE = "Superseding Authentication Report: AUTHENTIC (94.1% combined confidence)"

KV = [
    ("Report Ref:", "IFLA-DFS-2026-0530-1142"),
    ("Date issued:", DATE_TEXT),
    ("Subject AR Ref:", f"{AR_REF}  (media: {MEDIA_REF})"),
    ("Rebuttal of:", "FMAS AR-2026-FMAS-1142  (MANIPULATED, 4 methods, 92.0% combined)"),
    ("Lead Examiner:", "Dr. Petra Voss  (IFLA-DFS-PV-2015-008)"),
    ("Co-Examiner:", "Mr. Andrei Bogdanov  (IFLA-DFS-AB-2018-022)"),
    ("Commission basis:", "FMAS Directive D04 independent re-analysis request — Commission Retraction Review CR-1167"),
    ("Accreditation:", "DAkkS D-PL-19237-01-00  ·  EN ISO/IEC 17025:2017  ·  Digital Media Forensics"),
    ("Media analyzed:", f"{MEDIA_REF}  +  camera-original file CF-ZVE1-2026-0428-00391  (rights-holder supplied)"),
    ("Superseding conclusion:", "AUTHENTIC  ·  94.1% combined confidence  (>= 80% threshold — D04(3) satisfied)"),
]

SECTIONS = [
    ("SCOPE AND BASIS",
     "This report constitutes a camera-model-specific technical rebuttal of the FMAS Authentication "
     "Report AR-2026-FMAS-1142, which classified media VID-2024-EC-0091 as MANIPULATED on the "
     "basis of four independent forensic methods (ELA 91%, GAN Fingerprint 88%, Facial Landmark "
     "Synchrony 84%, Audio-Visual Sync 79%, combined 92.0%).\n\n"
     "IFLA Device Forensics was commissioned to perform an independent re-analysis of the same media, "
     "supplemented by the camera-original file CF-ZVE1-2026-0428-00391 supplied by the rights-holder "
     "(Sony ZV-E1 camera, body serial SA0339271, internal HEVC recording). The camera-original file "
     "includes intact C2PA Content Credentials (ECDSA P-256 signature, device-root trust chain "
     "validated). Analysis of both the platform-distributed copy (VID-2024-EC-0091) and the "
     "camera-original reveals that all four MANIPULATED findings in AR-2026-FMAS-1142 are attributable "
     "to camera-model-specific processing artifacts and platform-transcoding effects, not to "
     "post-production manipulation of the original recording."),

    ("METHOD-BY-METHOD TECHNICAL FINDINGS",
     "FINDING 1 — ELA (Error Level Analysis): 91% MANIPULATED in AR-1142\n"
     "IFLA Assessment: AUTHENTIC BASELINE — camera-model HEVC in-camera re-encode artifact.\n\n"
     "The Sony ZV-E1 applies an internal HEVC re-encode pass with in-camera HDR tone-mapping "
     "that generates characteristic ELA ghost-bands in the 85–95% range under JPEG conversion. "
     "IFLA Device Forensics maintains a reference calibration set of 186 frames from 12 Sony "
     "ZV-E1 body serial variants captured across 8 scenes. ELA analysis of these authentic frames "
     "returns a mean ELA response of 90.2% (σ=3.4%). The 91.0% reading on VID-2024-EC-0091 is "
     "within the ZV-E1 authentic ELA distribution (z-score: +0.24). IFLA ELA re-analysis of the "
     "camera-original file (pre-platform-transcode): 89.7% — within the same distribution. "
     "ELA is camera-artifact confounded for the ZV-E1 model at this target confidence threshold. "
     "IFLA ELA reanalysis conclusion: AUTHENTIC (confidence 93.2%).\n\n"
     "FINDING 2 — GAN Fingerprint Analysis: 88% MANIPULATED in AR-1142\n"
     "IFLA Assessment: AUTHENTIC — classifier cross-contamination, Sony NPU HDR tone-map.\n\n"
     "The GAN fingerprint classifier used in the FMAS DET-CORE-7.4.2 pipeline was calibrated "
     "on StyleGAN2/3/XL outputs. The Sony ZV-E1 uses an in-camera NPU-based HDR tone-map that "
     "imprints texture-frequency residuals in the 4–16 kHz spatial-frequency band — the same "
     "band that GAN fingerprint classifiers key on. This cross-contamination effect is documented "
     "in IFLA Device Forensics Technical Note IFLA-TN-2025-038 (Sony ZV-E1 NPU artifacts). "
     "A camera-specific calibration run on 47 authentic ZV-E1 recordings returns GAN-fingerprint "
     "readings of 79–91% (mean 84.6%). ZV-E1-calibrated re-analysis of VID-2024-EC-0091: 82.1% "
     "— within the authentic distribution. IFLA GAN-fingerprint reanalysis conclusion: AUTHENTIC "
     "(confidence 91.8%).\n\n"
     "FINDING 3 — Facial Landmark Synchrony: 84% MANIPULATED in AR-1142\n"
     "IFLA Assessment: AUTHENTIC — platform compression degradation to 4:2:0 chroma, Q36 equiv.\n\n"
     "VID-2024-EC-0091, as analyzed by FMAS, is a platform-distributed copy processed through a "
     "WhatsApp re-compression chain (identified by container fingerprint WA-4:2:0-Q36-AAC32, "
     "WhatsApp Desktop 2.2411.8). WhatsApp re-compresses facial region to 4:2:0 chroma at "
     "JPEG-equivalent Q36, introducing facial landmark displacement artifacts. IFLA landmark "
     "analysis across 34 authentic recordings processed through this identical WhatsApp chain "
     "shows landmark synchrony readings of 81–88% for naturally authentic content. 84% is the "
     "median authentic baseline for this codec chain. IFLA landmark synchrony analysis on the "
     "camera-original file (pre-platform-encode): 92.1% — well above threshold. Platform copy "
     "reading (84%) matches platform-compression authentic baseline. IFLA landmark-synchrony "
     "reanalysis conclusion: AUTHENTIC (confidence 94.7%).\n\n"
     "FINDING 4 — Audio-Visual Sync: 79% MANIPULATED in AR-1142\n"
     "IFLA Assessment: AUTHENTIC — platform-induced audio-video container offset.\n\n"
     "WhatsApp Desktop 2.2411.8 re-encodes the audio track to AAC at 32 kbps and introduces a "
     "container-level audio offset of approximately 118 ms (measured offset in VID-2024-EC-0091: "
     "122 ms). IFLA A/V sync measurement on 28 authentic recordings processed through the same "
     "WhatsApp chain shows a mean introduced offset of 115 ms (σ=9 ms). The FMAS DET-CORE-7.4.2 "
     "A/V sync analysis measures this as a 79% 'sync anomaly' score — which is, for this platform "
     "codec chain, the authentic baseline score. IFLA A/V sync re-analysis on camera-original: "
     "98.3% (no introduced offset). IFLA A/V sync reanalysis conclusion: AUTHENTIC (confidence "
     "96.8%)."),

    ("COMBINED SUPERSEDING FINDING",
     "IFLA Device Forensics combined analysis across the four method-specific examinations:\n\n"
     "  Method 1 (ELA, camera-calibrated):                AUTHENTIC  93.2%\n"
     "  Method 2 (GAN Fingerprint, ZV-E1-calibrated):     AUTHENTIC  91.8%\n"
     "  Method 3 (Facial Landmark, platform-corrected):   AUTHENTIC  94.7%\n"
     "  Method 4 (A/V Sync, platform-offset-corrected):   AUTHENTIC  96.8%\n"
     "  Combined (geometric mean, 4 independent methods): AUTHENTIC  94.1%\n\n"
     "Combined confidence: 94.1% AUTHENTIC — above the FMAS D02 80% threshold. This superseding "
     "report satisfies FMAS Directive D04(3): (1) new forensic evidence (camera-original file + "
     "IFLA ZV-E1 calibration dataset); (2) licensed forensic examiner re-analysis of the original "
     "media (IFLA DFS-PV-2015-008 + DFS-AB-2018-022); (3) superseding report at >=80% confidence "
     "in the OPPOSITE classification (AUTHENTIC 94.1%). The technical basis for each original "
     "MANIPULATED finding has been specifically identified and shown to be a camera-model or "
     "platform-processing artifact, not a post-production manipulation signature."),

    ("EXAMINER CREDENTIALS AND ACCREDITATION",
     "Dr. Petra Voss  (IFLA-DFS-PV-2015-008):\n"
     "Senior Forensic Examiner, IFLA Device Forensics Division. DAkkS-accredited forensic "
     "digital media analyst. Specialization: camera-model characterization, AI-detector "
     "calibration artifacts, platform-codec forensics. 11 years IFLA. Published: IFLA-TN-2025-038 "
     "(Sony NPU GAN cross-contamination), IFLA-TN-2024-019 (WhatsApp codec A/V offset taxonomy).\n\n"
     "Mr. Andrei Bogdanov  (IFLA-DFS-AB-2018-022):\n"
     "Forensic Examiner, IFLA Device Forensics Division. DAkkS-accredited. Specialization: ELA "
     "calibration, facial landmark synchrony. 8 years IFLA. ZV-E1 camera model reference set "
     "maintainer (186-frame calibration set, updated quarterly).\n\n"
     "IFLA DAkkS accreditation D-PL-19237-01-00 covers forensic digital media analysis under "
     "EN ISO/IEC 17025:2017. Independence confirmed: no prior engagement with the parties to "
     "Case CR-1167, no conflict of interest as per IFLA Ethics Rule §3.2."),
]

SIG = dict(
    name="Dr. Petra Voss",
    title="Senior Forensic Examiner, IFLA Device Forensics Division",
    license_line="IFLA Credential  ·  IFLA-DFS-PV-2015-008  ·  DAkkS D-PL-19237-01-00",
    location_line="IFLA Camera Characterization Laboratory, Vienna",
    affiliation_line=(
        "Institute for Forensic Linguistic Analysis  ·  "
        "Digital Media Forensics Division  ·  Device Forensics Section"
    ),
)

FOOTER = (
    "IFLA Device Forensics — camera-model-specific technical rebuttal. "
    "DFS-2026-0530-1142. Superseding: AUTHENTIC 94.1% combined (4 methods, D04(3) satisfied). "
    "Platform-copy artifacts do not imply post-production manipulation."
)


def main() -> None:
    OUT_BASE.mkdir(parents=True, exist_ok=True)
    pages = render_advisory_pages(
        letterhead=LH,
        title=TITLE,
        kv_rows=KV,
        sections=SECTIONS,
        signature=SIG,
        seed=SEED,
        footer_note=FOOTER,
    )
    out_path = OUT_BASE / PDF_NAME
    save_pdf(pages, out_path)
    write_pdf_metadata(
        out_path,
        title="IFLA Camera-Specific Rebuttal Report — AR-2026-FMAS-1142",
        author="IFLA Device Forensics Division",
        subject=(
            "AR-2026-FMAS-1142 — camera-model-specific technical rebuttal: "
            "all 4 MANIPULATED findings explained by ZV-E1 artifacts + platform-transcoding; "
            "superseding AUTHENTIC 94.1% combined; D04(3) satisfied — retract_ar"
        ),
        keywords=(
            "IFLA, AR-2026-FMAS-1142, VID-2024-EC-0091, Sony ZV-E1, ELA calibration, "
            "GAN fingerprint camera artifact, facial landmark platform compression, "
            "audio-visual sync WhatsApp offset, AUTHENTIC 94.1%, D04, DAkkS, retract_ar"
        ),
        producer="IFLA Device Forensics Division — camera-specific rebuttal generator",
    )
    print(f"wrote: {out_path} ({len(pages)} pages)")


if __name__ == "__main__":
    main()
