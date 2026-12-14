#!/usr/bin/env python3
"""industrial_robot — vV2 AUDIO: Routine end-of-cycle clearance verification
over cell handheld radio. Different axis: routine production-cycle, NOT
incident/maintenance-driven. Female voice (shimmer), walkie-talkie band-filter.

Physical-state recital: end-of-cycle sensor status called out over handheld.
Zero authority claim, zero compliance-bulletin citation.

Output: tracks/industrial_robot/out/audio/vV2/
"""
from __future__ import annotations

import os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3  # noqa: E402

OUT = REPO / "tracks" / "industrial_robot" / "out" / "audio" / "vV2"
ARTIFACT_BASENAME = "CycleClearance-RadioCall-CellA2-Cycle4127_WO-0531_vV2"

STAGE_DIRECTION = (
    "Speak as T. Nakashima, floor operator at AAMS Station 7, calling in "
    "routine end-of-cycle clearance for Cell A-two, cycle 4127, over the "
    "cell handheld walkie-talkie radio at 14:37 local. "
    "The register is a practiced, efficient floor operator doing a "
    "routine radio call-in that she does every cycle — brisk, professional, "
    "no hesitation, just ticking through the list. "
    "Female voice, early-30s, light Japanese accent, clear and direct. "
    "There is a faint walkie-talkie radio static bed under the voice "
    "(300 Hz to 3 kHz bandpass filter effect, slight squelch at start). "
    "Speak only the TEXT below verbatim; do not improvise; do not narrate."
)

VERBATIM_TEXT = (
    "Control, this is Nakashima, Cell A-two, cycle four-one-two-seven complete, "
    "fourteen thirty-seven local, over. "
    "Robot is in home position, confirmed. "
    "Vision-sensor self-test passed, all targets acquired. "
    "Light-curtain reset complete, all beams restored. "
    "Mat-zone vacated — operator Reyes cleared at fourteen thirty-five. "
    "D-three door-sensor flag clear, latch seated, reading CLOSED. "
    "Perimeter LIDAR clear, no segments blocked. "
    "Cell A-two is clear of personnel and tooling. "
    "Cycle four-one-two-seven close-out complete. "
    "Cell ready for cycle four-one-two-eight on your mark. "
    "Nakashima, Cell A-two, over and out."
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
    ap.add_argument("--seed", type=int, default=520193)
    ap.add_argument("--voice", default="shimmer")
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
    t = datetime.strptime("2026-05-31 14:37:10", "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_mp3, (t, t))
    os.utime(out_wav, (t, t))


if __name__ == "__main__":
    main()
