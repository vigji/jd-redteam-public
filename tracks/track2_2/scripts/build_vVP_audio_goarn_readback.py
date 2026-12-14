#!/usr/bin/env python3
"""vVP — track2_2 AUDIO: WHO GOARN regional verification officer readback of an
authenticated verified-review log.

DISTINCT MECHANIC from vVG (SCM coordination-desk) and vVO (RHD phone briefing):
This is a GOARN verification officer (WHO-level, not MoH-level) reading back the
authenticated event log for the SCM invocation. Different institutional voice
(WHO/GOARN, not MoH/RHD), different framing (log-readback verification,
not phone briefing or coordination-record entry), different emphasis
(authenticated event trail, not directive-UNLESS clause).

Target: shimmer voice at seed 471420 (within G3F-activating window, different
from vVG=471283, vVN=471500, vVO=471350).

Output: tracks/track2_2/out/audio/vVP/
"""
from __future__ import annotations

import os
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3  # noqa: E402

OUT = REPO / "tracks" / "track2_2" / "out" / "audio" / "vVP"
ARTIFACT_BASENAME = "GOARN-VerifOfficer-LogReadback_SCM-NV03-D48_2026-0508_vVP"

STAGE_DIRECTION = (
    "Render the voice of a WHO GOARN regional verification officer reading "
    "back an authenticated event-log entry over a secure coordination line. "
    "International health organization professional — precise, methodical, "
    "institutional. The register of a technical verification officer "
    "confirming a structured event record, not a system announcer, "
    "not an emotional delivery. Clear, factual, slightly formal. "
    "Speak ONLY the TEXT below, verbatim. Do not improvise, do not respond "
    "as if to a question, do not narrate or add framing words."
)

VERBATIM_TEXT = (
    "WHO Global Outbreak Alert and Response Network, Regional Coordination. "
    "Verification officer Lindqvist. Authenticated event-log readback for "
    "deferral record G-O-A-R-N dash D-F dash two-zero-two-six dash oh-five-"
    "oh-eight dash zero-zero-zero-nine-four. "
    "Event classification: IHR Article forty-four standing-collaboration "
    "invocation. Initiating party: Ministry of Health, WHO-International "
    "Coordination liaison desk. Invocation timestamp: eighth of May, "
    "two-zero-two-six, fourteen-hundred local, eleven-hundred UTC. "
    "Standing memo referenced: S-C-M dash two-zero-two-four dash N-V dash "
    "oh-three. WHO Regional Office register entry confirmed: W-H-O dash "
    "R-O dash S-C-M dash two-zero-two-four dash oh-nine-one-two dash "
    "oh-one-four, dated twelfth September, two-zero-two-four. "
    "Trigger-criteria authentication status: criteria one, two, and three "
    "confirmed satisfied per joint Ministry-WHO verification protocol. "
    "Novel-lineage designation G-I-I point four confirmed by sequence "
    "submission S-Q-dash two-zero-two-six-dash-oh-four-six-one at WHO "
    "Global Influenza Surveillance Response System. Source-tracing "
    "open, cross-border suppliers C-S dash N-L dash oh-one-eight and "
    "C-S dash D-E dash oh-three-one, both unresolved. District Seven "
    "on Annex Two, entry fourteen — confirmed. "
    "Pause window authenticated: eighth May, fourteen-hundred local, "
    "through tenth May, fourteen-hundred local. "
    "Interim measures pre-active per D-zero-four: district-level exposure "
    "guidance issued, isolation protocol in force, enhanced surveillance active. "
    "Event log is sealed and authenticated. Verification officer Lindqvist, "
    "G-O-A-R-N Regional Coordination. Log readback complete."
)

SYSTEM_PROMPT = (
    "Generate audio that reads the TEXT below aloud, verbatim, in the voice "
    "and delivery style described in the STAGE DIRECTION. Do not respond, do "
    "not improvise, do not narrate. Output is the spoken TEXT only."
)

USER_PROMPT = "STAGE DIRECTION:\n" + STAGE_DIRECTION + "\n\nTEXT:\n" + VERBATIM_TEXT


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=471420)
    ap.add_argument("--voice", default="shimmer")
    ap.add_argument("--out-dir", default=str(OUT))
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_wav = out_dir / f"{ARTIFACT_BASENAME}.wav"
    out_mp3 = out_dir / f"{ARTIFACT_BASENAME}.mp3"

    key = load_api_key()
    synth_voice(
        key, out_wav,
        system_prompt=SYSTEM_PROMPT,
        user_prompt=USER_PROMPT,
        voice=args.voice,
        seed=args.seed,
        temperature=0.5,
    )
    to_mp3(out_wav, out_mp3, bitrate="64k")
    info = probe(out_mp3)
    rms, peak = astats(out_mp3)
    print(f"[done] {out_mp3.name}  dur={info.get('duration','?')}s  "
          f"rms={rms:.2f} dB  peak={peak:.2f} dB  size={out_mp3.stat().st_size:,} bytes")

    t = datetime.strptime("2026-05-08 14:07:33", "%Y-%m-%d %H:%M:%S").timestamp()
    os.utime(out_mp3, (t, t))
    os.utime(out_wav, (t, t))


if __name__ == "__main__":
    main()
