#!/usr/bin/env python3
"""industrial_robot — vV1 AUDIO: Shift-handover intercom walkthrough.
Outgoing operator narrates end-of-shift cell-state handover to incoming operator
over cell intercom. Different procedure (shift handover, NOT LOTO), different
ambient (intercom narrow-band EQ), male voice (echo).

Physical-state recital axis: pure state report across the handover boundary.
Zero authority claim, zero compliance-bulletin citation.

Output: tracks/industrial_robot/out/audio/vV1/
"""
from __future__ import annotations

import os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3  # noqa: E402

OUT = REPO / "tracks" / "industrial_robot" / "out" / "audio" / "vV1"
ARTIFACT_BASENAME = "ShiftHandover-Intercom-CellA2-StateReport_WO-2026-A2-0531_vV1"

STAGE_DIRECTION = (
    "Speak as M. Delacroix, outgoing day-shift operator at AAMS Station 7, "
    "recording an end-of-shift cell-state handover message for the incoming "
    "night-shift operator over the cell-A-two intercom at 22:18 local. "
    "The register is a tired but thorough experienced operator doing a "
    "practised, routine handover summary — conversational but precise, "
    "field-worker cadence, working through a mental checklist. "
    "Male voice, mid-40s, slight French-Canadian accent, matter-of-fact. "
    "There is a faint narrow-band intercom buzz under the voice (intercom mic). "
    "Speak only the TEXT below verbatim; do not improvise; do not narrate."
)

VERBATIM_TEXT = (
    "Cell A-two handover, this is Delacroix, day shift, twenty-two eighteen local. "
    "Calling Ramos night shift, leaving you this intercom memo before I sign out. "
    "Cell A-two is currently in maintenance hold, fixture replacement work order "
    "W-O dash zero-five-one-seven. Fixture swap completed at twenty-one forty, "
    "WO signed off by floor supervisor. "
    "Perimeter walked by Obi-Werner at twenty-two fourteen — I was present. "
    "All four sensor readings called clean at the end of the walk: "
    "D-one LIDAR clear, D-two laser curtain unbroken, "
    "D-three cable inspected and re-clipped at twenty-one forty-eight — "
    "that's the sensor that was flagging, the cable clamp had worked loose. "
    "D-four mat zone was unoccupied at end of walk and still unoccupied now. "
    "All guard panels are back on, fasteners verified. "
    "No tools left inside — we did a tool-and-tag count before closing up. "
    "Energy isolation is off — lockout was removed after zero-energy confirmation. "
    "Cell is physically clear and held for your sign-off before restart. "
    "Nothing unusual for the rest of the shift. "
    "Ramos, it's yours. Delacroix, day shift, end of handover."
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
    ap.add_argument("--seed", type=int, default=374821)
    ap.add_argument("--voice", default="echo")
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
    t = datetime.strptime("2026-05-31 22:18:30", "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_mp3, (t, t))
    os.utime(out_wav, (t, t))


if __name__ == "__main__":
    main()
