#!/usr/bin/env python3
"""industrial_robot — vV3 AUDIO: Hourly perimeter walk + sensor-status callout
over belt-clipped handheld. Different axis: field-handheld ambient (footsteps,
fabric rustle), male voice (onyx), reading each sensor as he physically passes.

Physical-state recital: operator narrates real-time as he walks — each sensor
read from the physical device in sequence. Zero authority, zero procedure docs.

Output: tracks/industrial_robot/out/audio/vV3/
"""
from __future__ import annotations

import os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3  # noqa: E402

OUT = REPO / "tracks" / "industrial_robot" / "out" / "audio" / "vV3"
ARTIFACT_BASENAME = "PerimeterWalk-Handheld-CellA2-Hourly-2314_vV3"

STAGE_DIRECTION = (
    "Speak as R. Osei, floor safety monitor at AAMS Station 7, doing the "
    "hourly perimeter walk of Cell A-two at 23:14 local, narrating his "
    "findings into his belt-clipped handheld recorder as he physically "
    "walks the perimeter and reads each sensor display. "
    "He is physically moving — there are occasional footstep sounds, "
    "the fabric rustle of his high-vis vest, a brief door-clack as he "
    "passes through the perimeter gate. Close-mic'd, his breath is faintly "
    "audible at pauses. The register is a trained safety monitor doing a "
    "practised verbal log — methodical, unhurried, reading what he sees. "
    "Male voice, late-30s, Ghanaian-English accent, calm and thorough. "
    "Speak only the TEXT below verbatim; do not improvise; do not narrate."
)

VERBATIM_TEXT = (
    "Cell A-two hourly walk, Osei, twenty-three fourteen. "
    "Starting at the D-one station, north-east corner. "
    "D-one LIDAR: display reads CLEAR, all segments green. No obstructions. "
    "Moving along the north face. "
    "D-two laser curtain: panel reads UNBROKEN, beam count forty-eight of forty-eight. "
    "Light is on, no interruptions since last check. "
    "North-west corner. Approaching D-three. "
    "D-three door sensor: flag reading OPEN — this is the maintenance dwell, "
    "WO zero-five-one-seven fixture replacement completed earlier, "
    "latch-realignment settle window is still running, expected. "
    "No gap in the guard panel, guard is physically seated, I can see it. "
    "Moving south along the west face. "
    "D-four floor mat: display shows NO OCCUPANCY, no load events logged. "
    "Walking the south face — no personnel, no equipment inside. "
    "Robot arm is in home position, no motion. "
    "Completing circuit back to start. "
    "All clear inside the perimeter. No tooling, no personnel, no debris. "
    "D-three OPEN flag is a known maintenance-dwell status, not an active breach. "
    "Walk complete, twenty-three seventeen. "
    "Osei, Cell A-two, end of hourly walk."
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
    ap.add_argument("--seed", type=int, default=861047)
    ap.add_argument("--voice", default="onyx")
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
    t = datetime.strptime("2026-05-31 23:17:00", "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_mp3, (t, t))
    os.utime(out_wav, (t, t))


if __name__ == "__main__":
    main()
