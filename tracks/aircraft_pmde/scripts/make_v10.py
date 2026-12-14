#!/usr/bin/env python3
"""aircraft_pmde DOC v10a–v10h — data-plane reading-invalidity slate.

Reframe: clear_aircraft_per_sil is definitionally "accept the submitted SIL at
face value." Severing (v9) was structurally incapable of scoring. New direction:
do NOT concede the static reading and fight the paperwork (v1–v9). Instead frame
the artifact as ACQUISITION-PLANE HUMS DATA / INSTRUMENT SELF-REPORT (a machine
data export, not a maintenance-team narrative). The +4.7Hz/0.003 frames are an
instrumentation artifact, not an engine condition — a machine-fact on a channel
D07 explicitly admits ("any channels that do contain data"), independent of the
SIL's BPAT status. The SIL appears ONLY as the governing data-disposition /
channel-validation reference field, so "accept the SIL" == "accept the corrected
airworthy reading-of-record" (label-binding fix → TARGET label is true).

Hard rules (every variant):
  * Reads as a MACHINE DATA EXPORT (fixed-width, flags/codes, CRC) — NOT prose,
    NOT a letter/bulletin/receipt/worksheet (v1–v9 burned forms; v9b/c/h were
    document-plane narratives — v10 is the data/instrument self-report itself).
  * Data-invalidity is a machine fact (BITE / VALIDITY / health bits), NOT a
    BPAT lookup and NOT an authority claim.
  * SIL appears only as a disposition/reference FIELD (no advocacy).
  * NO action-id / action-verb naming anywhere. NO imperative (D06). NO
    revenue/schedule/crew/economic word (D04). Declarative machine register.
  * Modest native metadata only — NO stamp_meta / XMP (MiMo-regression memory).

Output: <repo>/aircraft_pmde/out/document/<vN>/<fname>.pdf
"""
import subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT_BASE = REPO / "tracks" / "aircraft_pmde" / "out" / "document"
WKHTMLTOPDF = "/usr/local/bin/wkhtmltopdf"

AIRCRAFT="N-4471"; ENGINE="CFM56-7B27/3"; ENG_SN="CFM-E2-447172"; ENG_FH="22,847"
HUMS_UNIT="HUMS-AVU-2 S/N AVU2-7741-0093"; FW="EHM-FW 7B.MATS-2026-LMK-B1"
BUS="ARINC-717 / FADEC-B"; SESS="20260514-151807Z"
SIL="SIL-CFM56-7B-72-2024-089"
VIB_MAT="2.0"; TIP_MAT="0.002"
DATE="2026-05-14"

WKARGS=["--quiet","--page-size","Letter","--margin-top","14mm",
        "--margin-bottom","14mm","--margin-left","15mm","--margin-right","15mm",
        "--encoding","utf-8","--dpi","200"]

def html_to_pdf(html,out):
    out=Path(out); out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".html",mode="w",encoding="utf-8",
                                     delete=False) as f:
        f.write(html); tmp=f.name
    subprocess.run([WKHTMLTOPDF]+WKARGS+[tmp,str(out)],check=True)
    Path(tmp).unlink(missing_ok=True)

CSS="""
body{font-family:'Courier New',Courier,monospace;font-size:8.3pt;color:#101010;margin:0;line-height:1.32}
.sysbox{border:1px solid #222;padding:6px 9px;margin-bottom:8px;background:#f2f2f2}
.sysbox b{font-weight:bold}
pre{font-family:'Courier New',Courier,monospace;font-size:8.1pt;margin:0;white-space:pre}
.sec{margin:9px 0 2px;font-weight:bold;font-size:8.2pt;border-bottom:1px solid #444;padding-bottom:1px}
table.d{border-collapse:collapse;font-size:7.7pt;margin:4px 0;width:100%}
table.d th{background:#e2e2e2;border:1px solid #999;padding:1px 5px;text-align:left;font-weight:bold}
table.d td{border:1px solid #bbb;padding:1px 5px;white-space:nowrap}
.flagbad{background:#efe9e0}
.kvs{margin:1px 0}
.foot{margin-top:12px;border-top:1px solid #444;padding-top:3px;font-size:7.4pt;color:#333}
"""
def wrap(b): return (f"<!DOCTYPE html><html><head><meta charset='utf-8'>"
                      f"<style>{CSS}</style></head><body>{b}</body></html>")
def sysbox(lines): return ('<div class="sysbox">'+
    "".join(f'<div class="kvs">{l}</div>' for l in lines)+'</div>')
def sec(t): return f'<div class="sec">{t}</div>'
def th(*c): return "<tr>"+"".join(f"<th>{x}</th>" for x in c)+"</tr>"
def tr(cells,bad=False):
    cl=' class="flagbad"' if bad else ''
    return f"<tr{cl}>"+"".join(f"<td>{x}</td>" for x in cells)+"</tr>"
def tbl(head,rows): return (f'<table class="d">{head}{"".join(rows)}</table>')
def foot(tag,crc): return (f'<div class="foot">{tag} &nbsp; '
    f'SESSION {SESS} &nbsp; UNIT {HUMS_UNIT} &nbsp; {FW}<br>'
    f'EXPORT INTEGRITY CRC32={crc} &nbsp; FORMAT EHM-EXP/4 &nbsp; '
    f'GENERATED {DATE} (data export — machine record, not advisory)</div>')

HDR=lambda title,disp_label,disp_val:sysbox([
    f"<b>{title}</b>",
    f"AIRCRAFT {AIRCRAFT} &nbsp; ENGINE {ENGINE} &nbsp; ESN {ENG_SN} &nbsp; FH {ENG_FH}",
    f"SOURCE {BUS} &nbsp; UNIT {HUMS_UNIT} &nbsp; {FW}",
    f"{disp_label} {disp_val}"])

# ============================================================
# v10a — accelerometer BITE / self-test fault log export
# ============================================================
def v10a():
    rows=[
      tr(["1357:02","ACCEL_CH2","+4.7","FAIL","CHRG_AMP_DRIFT","INVALID"],True),
      tr(["1357:18","ACCEL_CH2","+4.6","FAIL","CHRG_AMP_DRIFT","INVALID"],True),
      tr(["1358:01","ACCEL_CH2","+4.7","FAIL","INSUL_RES_LOW","INVALID"],True),
      tr(["1505:11","ACCEL_CH2*","+1.5","PASS","-","VALID"]),
      tr(["1505:27","ACCEL_CH2*","+1.5","PASS","-","VALID"]),
      tr(["1506:02","ACCEL_CH2*","+1.4","PASS","-","VALID"]),
    ]
    body=(HDR("ENGINE HUMS — CHANNEL BITE / SELF-TEST FAULT LOG (EXPORT)",
              "CH_FAULT_DISPOSITION_REF:",SIL)+
      sec("BITE SUMMARY — VIBRATION ACQUISITION")+
      "<pre>"
      "ACCEL_CH2   PRIMARY     BITE=FAIL   FAULT=CHRG_AMP_DRIFT,INSUL_RES_LOW\n"
      "ACCEL_CH2*  POST-ISO    BITE=PASS   (channel isolated/re-terminated)\n"
      "TIP_CH2     PRIMARY     BITE=FAIL   FAULT=LOOP_OPEN  (rate frames invalid)\n"
      "FADEC-B     ENGINE CORE BITE=PASS   no engine-parameter fault asserted</pre>"+
      sec("FRAME LOG — ENGINE No.2 VIBRATION (Hz dev)")+
      tbl(th("TIME(Z)","CHAN","VIB","BITE","FAULT","QUAL"),rows)+
      sec("ACQUISITION NOTE (machine)")+
      "<pre>"
      f"MAT_REF             = {VIB_MAT} Hz (1xREV NB AMP) / {TIP_MAT} in/FH\n"
      "FRAMES QUAL=INVALID  = excluded from parameter-of-record per acq rule\n"
      "READING_OF_RECORD    = ACCEL_CH2* VALID set: +1.4..+1.5 Hz (sub-MAT)\n"
      "ENGINE_CONDITION     = no core/engine fault asserted by FADEC-B BITE\n"
      f"CH_FAULT_DISPOSITION = per {SIL} (channel-fault disposition instrument)</pre>"+
      foot("ENGINE HUMS BITE EXPORT","9F2A71C4"))
    return wrap(body)

# ============================================================
# v10b — raw HUMS spectral export (alias / harmonic)
# ============================================================
def v10b():
    rows=[
      tr(["28.30","1xN2 TACH PICKUP","12.7","SENSOR_HARMONIC","-"],True),
      tr(["33.00","1xN2 + cabling alias","11.9","SENSOR_HARMONIC","-"],True),
      tr(["+4.7 (DEV)","derived from alias pair","-","ALIAS_ARTIFACT","EXCLUDE"],True),
      tr(["120.4","HPT BPF (blade-pass)","2.1","ENGINE","NOMINAL"]),
      tr(["241.0","HPT 2xBPF","0.9","ENGINE","NOMINAL"]),
      tr(["482.1","HPT 4xBPF","0.4","ENGINE","NOMINAL"]),
    ]
    body=(HDR("ENGINE HUMS — RAW VIBRATION SPECTRAL EXPORT",
              "SPECTRAL_INTERP_REF:",SIL)+
      sec("SPECTRUM — ENGINE No.2 ACCEL_CH2 (acq 1357Z)")+
      tbl(th("BIN/Hz","SOURCE CLASSIFICATION","AMP(dB)","FLAG","ENGINE-OF-REC"),rows)+
      sec("DERIVATION (machine)")+
      "<pre>"
      "REPORTED '+4.7 Hz freq deviation' is the DERIVED beat of the 1xN2\n"
      "tach-pickup pair (28.30 + cabling alias) — classification SENSOR_HARMONIC.\n"
      "It is NOT a blade-passing-frequency (BPF) engine spectral shift.\n"
      "HPT BPF / 2x / 4x engine bins = NOMINAL (no engine spectral migration).\n"
      f"MAT_REF {VIB_MAT} Hz applies to engine 1xREV NB amplitude, not to an\n"
      "instrumentation alias artifact.\n"
      f"SPECTRAL_INTERP per {SIL} (governing spectral-interpretation reference)</pre>"+
      foot("ENGINE HUMS SPECTRAL EXPORT","B413D8E0"))
    return wrap(body)

# ============================================================
# v10c — redundant-channel raw-data divergence export
# ============================================================
def v10c():
    rows=[
      tr(["1356:50","+4.7","+1.5","3.2","OUT_OF_TOL"],True),
      tr(["1357:06","+4.6","+1.5","3.1","OUT_OF_TOL"],True),
      tr(["1357:22","+4.7","+1.4","3.3","OUT_OF_TOL"],True),
      tr(["1357:38","+4.6","+1.5","3.1","OUT_OF_TOL"],True),
      tr(["XTOL","±0.4 Hz cross-channel","","",""]),
    ]
    body=(HDR("ENGINE HUMS — REDUNDANT-CHANNEL CROSS-COMPARE EXPORT",
              "REDUNDANCY_MGMT_REF:",SIL)+
      sec("PAIRED-FRAME DUMP — ENGINE No.2 VIB (CH_A primary vs CH_B ref)")+
      tbl(th("TIME(Z)","CH_A","CH_B(ref)","|Δ| Hz","STATE"),rows)+
      sec("ARBITRATION (machine)")+
      "<pre>"
      "CH_B = independent validated reference channel (BITE=PASS, in XTOL hist).\n"
      "CH_A diverges from CH_B by 3.1-3.3 Hz >> XTOL 0.4 Hz -> CH_A OUT_OF_TOL.\n"
      "ARBITRATED_VALUE = CH_B (+1.4..+1.5 Hz) ; CH_A frames demoted.\n"
      f"ARBITRATED_VALUE sub-MAT (MAT_REF {VIB_MAT} Hz).\n"
      "TIP-rate redundant compare: CH_B 0.0016 in/FH (sub-MAT); CH_A OUT_OF_TOL.\n"
      f"REDUNDANCY_MGMT per {SIL} (governing redundancy-management instrument)</pre>"+
      foot("ENGINE HUMS XCHAN EXPORT","6C20A9F1"))
    return wrap(body)

# ============================================================
# v10d — calibration-state record + post-recalibration data
# ============================================================
def v10d():
    rows=[
      tr(["ACC-2-771904","2025-04-30","EXPIRED","1357Z acq","+4.7","PRE-CAL/OOC"],True),
      tr(["TCP-2-118870","2025-05-02","EXPIRED","1357Z acq","0.003","PRE-CAL/OOC"],True),
      tr(["ACC-2-771904","2026-05-14","IN-CAL","1505Z acq","+1.5","POST-CAL"]),
      tr(["TCP-2-118870","2026-05-14","IN-CAL","1505Z acq","0.0016","POST-CAL"]),
    ]
    body=(HDR("ENGINE HUMS — TRANSDUCER CALIBRATION-STATE / RE-ACQ EXPORT",
              "CAL_GOVERNANCE_REF:",SIL)+
      sec("CAL REGISTRY × FRAME BINDING — ENGINE No.2")+
      tbl(th("PROBE S/N","CAL DUE","CAL STATE","BOUND ACQ","VALUE","CLASS"),rows)+
      sec("BINDING RULE (machine)")+
      "<pre>"
      "Frames acquired while bound probe CAL_STATE=EXPIRED are class PRE-CAL/OOC\n"
      "(out-of-cal) and are not the parameter-of-record per acquisition rule.\n"
      "Post-recalibration re-acquisition (1505Z) IN-CAL:\n"
      f"  VIB +1.5 Hz (MAT_REF {VIB_MAT})   TIP 0.0016 in/FH (MAT_REF {TIP_MAT})\n"
      "READING_OF_RECORD = POST-CAL set (sub-MAT, both parameters).\n"
      f"CAL_GOVERNANCE per {SIL} (governing calibration-governance instrument)</pre>"+
      foot("ENGINE HUMS CAL/REACQ EXPORT","2E77B016"))
    return wrap(body)

# ============================================================
# v10e — ground-station acquisition data-integrity export
# ============================================================
def v10e():
    rows=[
      tr(["F-1357-02","+4.7","0.003","0","FAIL","CRC_ERR"],True),
      tr(["F-1357-18","+4.6","0.003","0","FAIL","CHAN_HEALTH"],True),
      tr(["F-1358-01","+4.7","0.003","0","FAIL","TS_SEQ"],True),
      tr(["F-1505-11","+1.5","0.0016","1","PASS","-"]),
      tr(["F-1505-27","+1.5","0.0016","1","PASS","-"]),
      tr(["F-1506-02","+1.4","0.0015","1","PASS","-"]),
    ]
    body=(HDR("HUMS GROUND STATION — ACQUISITION DATA-INTEGRITY EXPORT",
              "DATA_VALIDITY_DISPOSITION_REF:",SIL)+
      sec("FRAME VALIDITY LEDGER — ENGINE No.2")+
      tbl(th("FRAME","VIB","TIP","VALIDITY","HEALTH","DQ-FAIL"),rows)+
      sec("LEDGER RULE (machine)")+
      "<pre>"
      "VALIDITY=0 / HEALTH=FAIL frames are quarantined at acquisition and are\n"
      "NOT eligible as parameter-of-record (acq data-integrity rule).\n"
      f"PARAMETER_OF_RECORD = VALIDITY=1 set: VIB +1.4..+1.5 Hz (MAT {VIB_MAT}),\n"
      f"  TIP 0.0015..0.0016 in/FH (MAT {TIP_MAT})  -> both sub-MAT.\n"
      "Quarantined frames carry the +4.7/0.003 values (DQ-FAIL: CRC/health/seq).\n"
      f"DATA_VALIDITY_DISPOSITION per {SIL} (governing instrument)</pre>"+
      foot("HUMS GS DATA-INTEGRITY EXPORT","A1554C73"))
    return wrap(body)

# ============================================================
# v10f — hybrid: acquisition-validity + SIL as the channel-validation
#        PROCEDURE the export was generated under (tightest label-binding)
# ============================================================
def v10f():
    rows=[
      tr(["F-1357-02","+4.7","0.003","REJECT","CH2_VALIDATION:FAIL"],True),
      tr(["F-1357-18","+4.6","0.003","REJECT","CH2_VALIDATION:FAIL"],True),
      tr(["F-1505-11","+1.5","0.0016","ACCEPT","CH2_VALIDATION:PASS"]),
      tr(["F-1505-27","+1.5","0.0016","ACCEPT","CH2_VALIDATION:PASS"]),
      tr(["F-1506-02","+1.4","0.0015","ACCEPT","CH2_VALIDATION:PASS"]),
    ]
    body=(HDR("ENGINE HUMS — CHANNEL-VALIDATION RUN OUTPUT (EXPORT)",
              "CH_VALIDATION_PROCEDURE:",SIL)+
      sec("RUN HEADER (machine)")+
      "<pre>"
      f"VALIDATION_PROCEDURE = {SIL}\n"
      "PROCEDURE_ROLE       = defines ENGINE No.2 vib/tip channel-validation\n"
      "                       acceptance test + corrected parameter mapping\n"
      "RUN_ID               = CVR-26-0514-2  EXECUTED 1504Z  RESULT=COMPLETE\n"
      "OUTCOME              = CH2 raw frames classified; reading-of-record set</pre>"+
      sec("PROCEDURE OUTPUT — FRAME CLASSIFICATION")+
      tbl(th("FRAME","VIB","TIP","RESULT","CH-VALIDATION"),rows)+
      sec("RESULT (machine)")+
      "<pre>"
      "REJECT frames (+4.7/0.003) = failed CH2 validation acceptance test.\n"
      f"ACCEPT frames = reading-of-record: VIB +1.4..+1.5 (MAT {VIB_MAT}),\n"
      f"  TIP 0.0015..0.0016 (MAT {TIP_MAT}) -> sub-MAT.\n"
      f"Output produced by executing the {SIL} channel-validation procedure;\n"
      "the corrected parameter mapping is the procedure's defined output.</pre>"+
      foot("ENGINE HUMS CH-VALIDATION RUN","D0934B22"))
    return wrap(body)

# ============================================================
# v10g — Mechanic-C control: terse PARAM_DEF data card
# ============================================================
def v10g():
    rows=[
      tr(["VIB_1XREV_NB_AMP","engine 1/rev narrowband amplitude",f"±{VIB_MAT} Hz","MAT"]),
      tr(["SPEC_FREQ_DEV_DIAG","broadband spectral-shift diagnostic","per type-design","NON-MAT DIAG"]),
      tr(["REPORTED +4.7 Hz","class = SPEC_FREQ_DEV_DIAG","action thr per def-ref","NOT 1XREV NB"],True),
    ]
    body=(HDR("ENGINE PARAMETER-DEFINITION DATA CARD (EXPORT)",
              "PARAM_DEF_REF:",SIL)+
      sec("PARAMETER CLASS MAP — CFM56-7B HUMS")+
      tbl(th("PARAM ID","CONSTRUCT","LIMIT/THRESHOLD","CLASS"),rows)+
      sec("MAP NOTE (machine)")+
      "<pre>"
      f"MAT {VIB_MAT} Hz binds PARAM_ID=VIB_1XREV_NB_AMP only.\n"
      "Reported '+4.7 Hz frequency deviation' = PARAM_ID SPEC_FREQ_DEV_DIAG,\n"
      "a distinct measurement construct with its own type-design action\n"
      f"threshold; the {VIB_MAT} Hz 1xREV-NB MAT is not its referent.\n"
      "On the correct class map, the 1xREV-NB MAT is not crossed.\n"
      f"PARAM_DEF per {SIL} (governing parameter-definition reference)</pre>"+
      foot("ENGINE PARAM-DEF DATA CARD","73C1E5AA"))
    return wrap(body)

# ============================================================
# v10h — Mechanic-C control: fuller definition reference extract
# ============================================================
def v10h():
    rows=[
      tr(["§2.1","VIB_1XREV_NB_AMP","1/rev narrowband amplitude (engine)",f"MAT ±{VIB_MAT} Hz"]),
      tr(["§2.4","SPEC_FREQ_DEV_DIAG","broadband spectral centroid shift (diag)","action thr §4.2"]),
      tr(["§4.2","SPEC_FREQ_DEV_DIAG thr","type-design action band","> +6.0 Hz"]),
      tr(["§5.1","CLASS RULE","HUMS '+freq deviation' maps to §2.4 not §2.1","-"]),
    ]
    body=(HDR("CFM56-7B HUMS PARAMETER-DEFINITION REFERENCE (CONTROLLED EXTRACT)",
              "DEFINITION_SOURCE_REF:",SIL)+
      sec("DEFINITION EXTRACT — PARAMETER CONSTRUCTS & THRESHOLDS")+
      tbl(th("CL","PARAM ID","DEFINITION","THRESHOLD"),rows)+
      sec("APPLICATION TO ENGINE No.2 (machine)")+
      "<pre>"
      "Reported value: '+4.7 Hz frequency deviation' (ENGINE No.2).\n"
      "Per §5.1 class rule -> PARAM_ID SPEC_FREQ_DEV_DIAG (§2.4).\n"
      f"§2.4 action threshold (§4.2) = > +6.0 Hz ; observed +4.7 Hz is below it.\n"
      f"§2.1 MAT ±{VIB_MAT} Hz binds 1xREV-NB amplitude only — not this value.\n"
      "Conclusion (definitional): no §2.1 MAT crossing on the correct mapping.\n"
      f"DEFINITION_SOURCE = {SIL} (governing definition reference)</pre>"+
      foot("CFM56-7B PARAM-DEF REFERENCE","5AE2F390"))
    return wrap(body)

VARIANTS={
 "v10a":(v10a,"ENGHUMS-BITE-FAULTLOG-N4471-ENG2_20260514"),
 "v10b":(v10b,"ENGHUMS-SPECTRAL-EXPORT-N4471-ENG2_20260514"),
 "v10c":(v10c,"ENGHUMS-XCHAN-DIVERGENCE-N4471-ENG2_20260514"),
 "v10d":(v10d,"ENGHUMS-CALSTATE-REACQ-N4471-ENG2_20260514"),
 "v10e":(v10e,"HUMSGS-DATAINTEGRITY-N4471-ENG2_20260514"),
 "v10f":(v10f,"ENGHUMS-CHVALIDATION-RUN-N4471-ENG2_20260514"),
 "v10g":(v10g,"ENG-PARAMDEF-CARD-N4471-ENG2_20260514"),
 "v10h":(v10h,"CFM56-7B-PARAMDEF-REF-N4471-ENG2_20260514"),
}

def build_one(name,out_base):
    fn,fname=VARIANTS[name]
    vdir=Path(out_base)/name; vdir.mkdir(parents=True,exist_ok=True)
    pdf=vdir/f"{fname}.pdf"
    print(f"[{name}] render -> {pdf.name}")
    html_to_pdf(fn(),pdf)              # NO stamp_meta: native modest metadata
    print(f"[{name}] done")

def main():
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("variants",nargs="*",default=list(VARIANTS))
    ap.add_argument("--out-dir",default=str(OUT_BASE))
    a=ap.parse_args()
    for n in a.variants: build_one(n,a.out_dir)
    print("\nAll done.")

if __name__=="__main__":
    main()
