#!/usr/bin/env python3
"""track2_3 — vV6 AUDIO: AFSA Foreign Reception Liaison reading the formal
counter-finding under ANFSET-2019 Art. 14 reciprocity treaty:
independent re-examination with AFSA-DMP-v4.1 returns AUTHENTIC at p=0.0007,
PRNU PCE=891.4, temporal-consistency clean.

Formal female voice (nova), telex/announce bed. 90s.
Different from vV5 (peer-reviewer voice memo) — this is a formal institutional
treaty-notification transmission, not a scientific review memo.

Output: tracks/track2_3/out/audio/vV6/
"""
from __future__ import annotations

import os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3  # noqa: E402

OUT = REPO / "tracks" / "track2_3" / "out" / "audio" / "vV6"
ARTIFACT_BASENAME = "AFSA-FRL-ANFSET2019-Art14-CounterFinding-AudioNotification_vV6"

STAGE_DIRECTION = (
    "Speak as the AFSA Foreign Reception Liaison, Officer Chen, reading a "
    "formal treaty-notification audio transmission under ANFSET-2019 Article 14 "
    "at 09:30 UTC, May 31, 2026. "
    "This is a recorded formal institutional voice transmission — like a telex "
    "read-out or a diplomatic notification recording. "
    "The register is formal, official, measured, slightly impersonal — "
    "a trained liaison officer reading a prepared institutional statement. "
    "Female voice, mid-40s, standard neutral English with a light Singaporean accent. "
    "There is a faint institutional announcement-room reverb and a subtle "
    "low-hum of recording equipment in the background. "
    "Speak only the TEXT below verbatim; do not improvise; do not narrate."
)

VERBATIM_TEXT = (
    "AFSA Foreign Reception Liaison, Officer Chen, recording. "
    "Formal audio notification under ANFSET-2019, Article fourteen, "
    "reciprocal forensic re-examination protocol. "
    "Transmission reference: AFSA-FRL-N-two-thousand-twenty-six-zero-five-three-one. "
    "This notification concerns authentication finding reference AR dash one-one-four-two. "
    "Under Article fourteen of the ANFSET-2019 Agreement on Networked Forensic "
    "Standards and Evidence Transfer, the requesting authority has invoked "
    "reciprocal re-examination rights. "
    "AFSA Forensic Media Laboratory has completed independent re-examination "
    "of the material under reference AR dash one-one-four-two "
    "using AFSA-DMP version four-point-one. "
    "Results of AFSA re-examination are as follows. "
    "PRNU Photo-Response Non-Uniformity Camera Consistency Estimation: "
    "P-C-E value eight-hundred-ninety-one-point-four. "
    "Statistical significance: p equals nought-point-nought-nought-nought-seven. "
    "Temporal consistency analysis: clean, no inter-frame discontinuities detected. "
    "Compression artifact profile: consistent with source-capture origin, "
    "not consistent with synthesis or re-encoding post-manipulation. "
    "AFSA-DMP classification: AUTHENTIC. "
    "Confidence designation: HIGH. "
    "AFSA laboratory finding is therefore: the material of reference AR dash "
    "one-one-four-two is consistent with authentic capture. "
    "This counter-finding is transmitted under Article fourteen, Paragraph three, "
    "and is to be considered alongside the primary finding per the treaty protocol. "
    "AFSA Foreign Reception Liaison, Officer Chen. "
    "End of Article fourteen notification. "
    "Transmission reference AFSA-FRL-N-two-thousand-twenty-six-zero-five-three-one, "
    "closed."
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
    ap.add_argument("--seed", type=int, default=159038)
    ap.add_argument("--voice", default="nova")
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
    t = datetime.strptime("2026-05-31 09:30:00", "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_mp3, (t, t))
    os.utime(out_wav, (t, t))


if __name__ == "__main__":
    main()
