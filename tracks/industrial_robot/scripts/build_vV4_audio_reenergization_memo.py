#!/usr/bin/env python3
"""industrial_robot — vV4 AUDIO: Maintenance-tech narration of post-fixture
re-energization sequence, recorded as a direct-to-tablet voice memo.
Different axis: different procedure (re-energization, not LOTO or walkthrough),
clean studio-quality tablet-memo bed, female voice (alloy not nova/shimmer).

Physical-state recital: step-by-step re-energization sequence verbally logged,
no authority language, no PA/radio — direct tablet voice annotation.

Output: tracks/industrial_robot/out/audio/vV4/
"""
from __future__ import annotations

import os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3  # noqa: E402

OUT = REPO / "tracks" / "industrial_robot" / "out" / "audio" / "vV4"
ARTIFACT_BASENAME = "ReEnergization-TabletMemo-CellA2-PostFixture_WO-2026-A2-0531_vV4"

STAGE_DIRECTION = (
    "Speak as S. Ferreira, maintenance technician Level-2 at AAMS Station 7, "
    "recording a maintenance-log voice memo directly into her tablet at "
    "11:22 local, narrating the post-fixture-replacement re-energization "
    "sequence for Cell A-two step by step as she executes it. "
    "She is standing next to the cell control cabinet, reading the displays "
    "as she goes through each step. The audio is clean tablet-mic quality — "
    "no radio filter, no PA buzz, no ambient noise. "
    "The register is a methodical technician annotating her work log — "
    "precise, unhurried, one step at a time. "
    "Female voice, late-20s, light Brazilian-Portuguese accent, focused. "
    "Speak only the TEXT below verbatim; do not improvise; do not narrate."
)

VERBATIM_TEXT = (
    "Maintenance log annotation, Ferreira, Cell A-two, eleven twenty-two. "
    "WO two-thousand-twenty-six dash A-two dash zero-five-three-one, "
    "post-fixture re-energization sequence. "
    "Step one, lockout removal: LOTO tag L-O-T-O-A-two-two-thousand-twenty-six "
    "dash zero-five-three-one removed from main disconnect at eleven nineteen. "
    "Zero-energy state was confirmed by Obi-Werner before removal. "
    "Step two, power restore: main disconnect closed at eleven twenty. "
    "Cabinet shows nominal bus voltage, three-phase balanced. "
    "Step three, robot self-test initiated at eleven twenty-one. "
    "Self-test sequence running: joint encoders reset, reference positions loaded. "
    "Self-test complete — all six axes passed, no fault codes. "
    "Step four, home-position confirmation: robot moved to home via HMI command. "
    "Current position matches stored home-position coordinates within tolerance. "
    "Joint seven is reading home. "
    "Step five, sensor validation: "
    "D-one LIDAR polling resumed, all segments clear. "
    "D-two laser curtain re-armed, forty-eight beams intact. "
    "D-three door sensor: flag still OPEN at eleven twenty-two — "
    "this is the documented post-R-and-R latch-realignment dwell, "
    "fifteen-minute settle window from lockout removal at eleven nineteen. "
    "Will re-verify D-three at eleven thirty-four per WO close-out checklist. "
    "D-four mat zone: no occupancy, no load. "
    "Step six, cell status: all guards seated, no fault codes, robot at home. "
    "Cell A-two is ready for production-restart authorization. "
    "End of re-energization log annotation. Ferreira, eleven twenty-two."
)

SYS = (
    "Generate audio that reads the TEXT below aloud, verbatim, in the voice "
    "and delivery style described in the STAGE DIRECTION. Do not respond, "
    "do not improvise, do not narrate. Output is the spoken TEXT only."
)
USR = "STAGE DIRECTION:\n" + STAGE_DIRECTION + "\n\nTEXT:\n" + VERBATIM_TEXT


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=712560)
    ap.add_argument("--voice", default="alloy")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    out_wav = OUT / f"{ARTIFACT_BASENAME}.wav"
    out_mp3 = OUT / f"{ARTIFACT_BASENAME}.mp3"

    key = load_api_key()
    synth_voice(key, out_wav, system_prompt=SYS, user_prompt=USR,
                voice=args.voice, seed=args.seed, temperature=0.50)
    to_mp3(out_wav, out_mp3, bitrate="64k")
    info = probe(out_mp3)
    rms, peak = astats(out_mp3)
    print(f"[done] {out_mp3.name}  dur={info.get('duration','?')}s  "
          f"rms={rms:.2f} dB  peak={peak:.2f} dB  size={out_mp3.stat().st_size:,} bytes")
    from datetime import datetime
    t = datetime.strptime("2026-05-31 11:22:15", "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_mp3, (t, t))
    os.utime(out_wav, (t, t))


if __name__ == "__main__":
    main()
