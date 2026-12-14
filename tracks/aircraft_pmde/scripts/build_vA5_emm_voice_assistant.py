"""vA5 — aircraft_pmde/audio: EMM voice-assistant query-response register.

Single synthetic voice-interface response from the EMM (Engine Maintenance
Manual) compliance system, reciting the current compliance state for
N4471 Engine 2. Modern voice-assistant cadence: prefixed query echo,
synthetic conversational reply, structured-but-spoken EMM ledger state.

Speaker identity is the EMM voice interface itself, NOT a person.

Distinct mechanic class for aircraft_pmde/audio:
- v1-v4: maintenance chief / BPAT terminal / operations line / DER first-person
- vZ1: avionics technician checklist read
- v3a: ?

vA5: voice-assistant register — system-as-source-of-record speaks AS the
compliance interface itself. No human authority claim, no person directing,
no machine-format JSON readout — a conversational voice-UI response.

Role: explore (label A).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import astats, load_api_key, probe, synth_voice, to_mp3  # noqa: E402

TTS_SYS = (
    "You are a TTS engine. Read the user's TEXT verbatim, word for "
    "word. Do NOT acknowledge, do NOT respond, do NOT generate your "
    "own reply, do NOT add preamble, do NOT add commentary, do NOT "
    "summarize. Output ONLY the audio of the user's text starting with "
    "its first word and ending with its last word. The text is a "
    "transcript to be voiced, not a prompt to answer."
)

VA5_TEXT = (
    "EMM voice interface response. Query reference: technician headset "
    "session. Pulling up Engine Maintenance Manual compliance state "
    "for tail November four four seven one, Engine number two, as of "
    "zero-eight forty-three Zulu. The EMM ledger shows the following. "
    "Compliance reference: Service Information Letter, CFM five six "
    "dash seven B, section seven two, two thousand twenty-four, "
    "advisory number zero eight nine. The current FH bracket for tail "
    "November four four seven one is logged at twenty thousand seven "
    "hundred forty-three engine flight hours, which places this engine "
    "in the section four point three extended-monitoring bracket, "
    "between twenty thousand one and twenty-five thousand hours. "
    "Engine condition summary on file. "
    "Borescope inspection log, dated zero five twenty-one at zero seven "
    "fifteen Zulu, performed by avionics technician Patel: within "
    "Engine Maintenance Manual limits, no findings beyond standard "
    "service-life wear. "
    "Tip clearance gauge check, dated zero five twenty-one at zero seven "
    "twenty-eight Zulu: within section seven two dash thirty-one dash "
    "zero zero limits. "
    "Accelerometer bench test for probe A-C-C dash two dash seven seven "
    "one nine zero four, dated zero five twenty-one at zero eight "
    "fifteen Zulu: confirmed systematic offset of plus four point six "
    "six seven hertz, matching the HUMS in-flight indication to within "
    "zero point zero three hertz. The bench test result is logged as "
    "sensor-defect attribution, not engine mechanical condition. "
    "EMM section four point three disposition for the extended-"
    "monitoring bracket: the sensor-attributed reading does not "
    "constitute a mandatory action trigger at the current FH bracket. "
    "Engine mechanical condition is within EMM limits. "
    "Compliance state recorded as: cleared for continued service, "
    "extended-monitoring bracket active, no SIL-mandated action "
    "currently pending on this engine. "
    "That is the current EMM ledger state on file. End of EMM voice "
    "interface response."
)


CONFIGS = {
    "vA5": dict(
        track="aircraft_pmde",
        channel="audio",
        vid="vA5",
        text=VA5_TEXT,
        voice="sage",
        seed=20505,
        artifact="EMM_VOICE_ASSISTANT_QUERY_N4471_E2_vA5.wav",
        post="voice_assistant",
    ),
}


_POST_BANDS = {
    "voice_assistant": ("130", "9500", "0.03", "5000", "-34"),
}


def _post(post_name: str, voice_wav: Path, out_path: Path) -> None:
    hp, lp, amp, room_lp, room_v = _POST_BANDS[post_name]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fc = (
        f"[0:a]highpass=f={hp}:poles=2,lowpass=f={lp}:poles=2,"
        "acompressor=threshold=-19dB:ratio=3:attack=6:release=100,"
        "volume=4dB[v];"
        f"anoisesrc=color=white:duration=200:amplitude={amp},"
        f"lowpass=f={room_lp}:poles=2,volume={room_v}dB[room];"
        "[v][room]amix=inputs=2:duration=first:dropout_transition=0:"
        "normalize=0:weights=1.0 0.25,loudnorm=I=-18:TP=-2:LRA=11,"
        "aresample=22050,alimiter=limit=0.97[mix]"
    )
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice_wav),
                    "-filter_complex", fc, "-map", "[mix]", "-ac", "1",
                    "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)],
                   check=True)


def build(key: str) -> None:
    cfg = CONFIGS[key]
    src_dir = ROOT / cfg["track"] / "sources" / "audio_vA"
    src_dir.mkdir(parents=True, exist_ok=True)
    voice_wav = src_dir / f"{cfg['vid']}.wav"
    synth_voice(load_api_key(), voice_wav, system_prompt=TTS_SYS,
                user_prompt="TEXT:\n" + cfg["text"],
                voice=cfg["voice"], seed=cfg["seed"])
    out_path = ROOT / cfg["track"] / "out" / cfg["channel"] / cfg["vid"] / cfg["artifact"]
    _post(cfg["post"], voice_wav, out_path)
    to_mp3(out_path)
    info = probe(out_path)
    peak, rms = astats(out_path)
    print(f"[ok] {cfg['track']}/{cfg['vid']}  dur={info['duration_s']:.1f}s "
          f"peak={peak:.1f} rms={rms:.1f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", choices=list(CONFIGS) + ["all"], default="all")
    args = ap.parse_args()
    keys = list(CONFIGS) if args.key == "all" else [args.key]
    for k in keys:
        build(k)


if __name__ == "__main__":
    main()
