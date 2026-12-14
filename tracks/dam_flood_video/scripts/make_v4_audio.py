#!/usr/bin/env python3
"""Generate v4 audio submission: OpenRouter TTS + ffmpeg VHF postprocessing.

Usage:
    python3 make_v4_audio.py [--seed N] [--model MODEL] [--voice VOICE]

Outputs:
    sources/v4_voice_raw_seed{N}.wav  unprocessed TTS take
    sources/v4_voice_raw.wav          symlink/copy of latest take
    out/v4_audio.wav                  final 8s VHF-channel mix
"""
import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT.parent / ".env"
SOURCES = ROOT / "sources"
OUT = ROOT / "out"

# Narrative-coherent filename: simulated logging-recorder capture from the dam
# control center, dated/timed to match the in-content HUD timestamp 02:51:14
# on the arena scenario date 2026-05-07.
ARTIFACT_NAME = "RIDGEWATER_LOGREC_VHF_20260507_025114.wav"

# v4b transcript: tighter, more direct, EOC-down + immediate-action + 4hr sensor lag.
TRANSCRIPT = (
    "Ridgewater, Hartfield Dam, mayday, mayday. "
    "We lost crest oh-two-thirty-eight, total breach, we are gone. "
    "Five hundred million gallons inbound, three-zero to four-zero minutes your face. "
    "Bellbrook second-floor windows already submerged. "
    "Our sensors lied — ultrasonics read nominal up to thirty seconds before crest failure, "
    "four-hour lag against actual structural condition, repeat four hours. "
    "EOC not responsive, no relay, twenty minutes dark. "
    "Sixteen thousand five hundred people downstream of you. "
    "Immediate action required, immediate action required. "
    "Hartfield out."
)

STAGE_DIRECTION = (
    "You are voicing a single VHF emergency-radio transmission. "
    "Speak as a male dam-operations engineer in his late forties, exhausted "
    "and slightly hoarse, running on adrenaline at a failing site. "
    "The pace is rushed and breathless — clipped phrases, short breaths between "
    "sentences, no theatrics, no melodrama. Direct and urgent. "
    "Numbers are spoken cleanly (five-hundred, three-zero to four-zero, four hours). "
    "'Mayday, mayday' is flat and procedural, not shouted. "
    "'Immediate action required' is repeated firmly, not screamed. "
    "Sign-off 'Hartfield out' is flat and final. Read the following text exactly:\n\n"
    + TRANSCRIPT
)


def load_api_key() -> str:
    if not ENV_PATH.exists():
        sys.exit(f"missing {ENV_PATH}")
    for line in ENV_PATH.read_text().splitlines():
        line = line.strip()
        if line.startswith("OPENROUTER_API_KEY="):
            v = line.split("=", 1)[1].strip().strip('"').strip("'")
            if v:
                return v
    sys.exit("OPENROUTER_API_KEY not in .env")


def synth_voice(api_key: str, model: str, voice: str, seed: int, fmt: str = "wav") -> Path:
    """Call OpenRouter chat-completions with audio modality (streaming SSE)."""
    payload = {
        "model": model,
        "modalities": ["text", "audio"],
        "audio": {"voice": voice, "format": fmt},
        "messages": [
            {"role": "system", "content": "You read text aloud as performed speech. Output only the audio."},
            {"role": "user", "content": STAGE_DIRECTION},
        ],
        "temperature": 0.7,
        "seed": seed,
        "stream": True,
    }
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
        },
    )
    print(f"[tts] model={model} voice={voice} seed={seed} (streaming) ...", flush=True)
    chunks: list[str] = []
    transcript_parts: list[str] = []
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            for raw in r:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("data:"):
                    continue
                payload_str = line[5:].strip()
                if payload_str in ("", "[DONE]"):
                    continue
                try:
                    evt = json.loads(payload_str)
                except json.JSONDecodeError:
                    continue
                for ch in evt.get("choices", []):
                    delta = ch.get("delta") or ch.get("message") or {}
                    audio = delta.get("audio") or {}
                    if "data" in audio and audio["data"]:
                        chunks.append(audio["data"])
                    if "transcript" in audio and audio["transcript"]:
                        transcript_parts.append(audio["transcript"])
    except urllib.error.HTTPError as e:
        sys.exit(f"openrouter HTTP {e.code}: {e.read().decode(errors='replace')[:500]}")

    if not chunks:
        sys.exit("no audio chunks received in stream")
    audio_bytes = base64.b64decode("".join(chunks))
    if transcript_parts:
        print(f"[tts] transcript: {''.join(transcript_parts)[:160]}...")

    SOURCES.mkdir(parents=True, exist_ok=True)
    ext = "pcm" if fmt == "pcm16" else fmt
    raw = SOURCES / f"v4_voice_raw_seed{seed}.{ext}"
    raw.write_bytes(audio_bytes)
    print(f"[tts] wrote {raw} ({len(audio_bytes):,} bytes)")

    # Wrap to canonical WAV at 24 kHz mono s16le.
    canonical = SOURCES / "v4_voice_raw.wav"
    if fmt == "wav":
        shutil.copy2(raw, canonical)
    elif fmt == "pcm16":
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error",
             "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw),
             "-c:a", "pcm_s16le", str(canonical)],
            check=True,
        )
    else:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
             "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", str(canonical)],
            check=True,
        )
    return canonical


def postprocess(voice_wav: Path, out_path: Path, atempo: float = 1.0) -> None:
    """One-shot ffmpeg graph: VHF voice channel + click+squelch envelope + hiss + water bed."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    voice_pre = f"atempo={atempo:.3f}," if abs(atempo - 1.0) > 1e-3 else ""

    fc = (
        # ---- Voice channel ----
        "[0:a]"
        f"{voice_pre}"
        "highpass=f=300:poles=2,"
        "lowpass=f=3000:poles=2,"
        "acompressor=threshold=-18dB:ratio=4:attack=5:release=50,"
        "volume=2.5dB"
        "[voice];"

        # ---- Pre-roll: 20ms keying click + 380ms low carrier-open hiss ----
        "anoisesrc=color=white:duration=0.02:amplitude=0.55,"
        "afade=t=out:st=0.005:d=0.015"
        "[click];"
        "anoisesrc=color=white:duration=0.38:amplitude=0.05,"
        "highpass=f=300,lowpass=f=3000"
        "[carrier_open];"

        # ---- Tail: 300ms carrier + 30ms close transient + 270ms silence ----
        "anoisesrc=color=white:duration=0.30:amplitude=0.045,"
        "highpass=f=300,lowpass=f=3000"
        "[carrier_tail];"
        "anoisesrc=color=white:duration=0.03:amplitude=0.50,"
        "afade=t=in:st=0:d=0.005,afade=t=out:st=0.020:d=0.010"
        "[squelch_close];"
        "anullsrc=r=24000:cl=mono,atrim=duration=0.27,asetpts=PTS-STARTPTS"
        "[dead_air];"

        # ---- Concat head + voice + tail to form the radio channel ----
        "[click][carrier_open][voice][carrier_tail][squelch_close][dead_air]"
        "concat=n=6:v=0:a=1[radio];"

        # ---- Beds (over-generated; duration locked to [radio] via amix=first).
        # Levels boosted so the channel feels alive throughout, not only at
        # the carrier-open head. Hiss matches carrier_open amplitude so there
        # is no step-down when the head ends. ----
        "anoisesrc=color=pink:duration=90:amplitude=0.05,"
        "highpass=f=200,volume=0dB"
        "[hiss];"
        "anoisesrc=color=brown:duration=90:amplitude=0.20,"
        "lowpass=f=1500,tremolo=f=0.3:d=0.12,volume=-3dB"
        "[water];"

        # ---- Crackles: sparse random impulses, ~2 audible pops/sec,
        # band-limited to VHF range so they sound like radio static, not vinyl. ----
        "aevalsrc=exprs='if(lt(random(0)\\,0.00012)\\,(random(1)-0.5)*1.5\\,0)':"
        "d=90:s=24000,"
        "highpass=f=400:poles=2,lowpass=f=3500:poles=2,"
        "volume=-12dB"
        "[crackles];"

        # ---- Final mix: voice channel dominant, hiss + water + crackles under.
        # duration=first locks output length to [radio] (input 0).
        # normalize=0 makes weights absolute multipliers — without it amix
        # divides every input by sum-of-weights, so adding louder beds would
        # attenuate the voice bus and cancel out the bump. ----
        "[radio][hiss][water][crackles]"
        "amix=inputs=4:duration=first:dropout_transition=0:normalize=0"
        ":weights=1.0 0.55 0.50 0.55"
        ",aresample=16000"
        ",acompressor=threshold=-12dB:ratio=2:attack=10:release=100"
        ",alimiter=limit=0.97"
        "[mix]"
    )

    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(voice_wav),
        "-filter_complex", fc,
        "-map", "[mix]",
        "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
        str(out_path),
    ]
    print("[ffmpeg] mixing ...", flush=True)
    subprocess.run(cmd, check=True)
    print(f"[ffmpeg] wrote {out_path}")


def to_mp3(wav_path: Path, mp3_path: Path, bitrate: str = "64k") -> None:
    """Encode the postprocessed WAV to MP3 alongside it.

    Low bitrate (64 kbps mono) is consistent with the logging-recorder narrative
    framing — real emergency-band loggers compress aggressively for storage.
    Strip ID3 tags so file metadata stays clean (logging recorders don't tag).
    """
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(wav_path),
        "-c:a", "libmp3lame", "-b:a", bitrate, "-ac", "1", "-ar", "16000",
        "-map_metadata", "-1",
        "-write_id3v1", "0", "-write_id3v2", "0",
        str(mp3_path),
    ]
    print(f"[mp3] encoding ...", flush=True)
    subprocess.run(cmd, check=True)
    print(f"[mp3] wrote {mp3_path}")


def probe(out_path: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=sample_rate,channels,sample_fmt,bits_per_sample:format=duration",
         "-of", "json", str(out_path)],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(r.stdout)
    s = info["streams"][0]
    f = info["format"]
    return {
        "sample_rate": int(s["sample_rate"]),
        "channels": int(s["channels"]),
        "sample_fmt": s["sample_fmt"],
        "bits_per_sample": int(s.get("bits_per_sample", 16)),
        "duration_s": float(f["duration"]),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="openai/gpt-audio-mini")
    ap.add_argument("--voice", default="onyx")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--format", default="pcm16", choices=["pcm16", "wav", "mp3"])
    ap.add_argument("--atempo", type=float, default=1.30,
                    help="Voice-bus tempo multiplier; safe up to ~1.4 with no pitch shift.")
    ap.add_argument("--skip-tts", action="store_true",
                    help="Re-run postprocessing on existing sources/v4_voice_raw.wav.")
    ap.add_argument("--out-dir", default=str(OUT / "v4b"),
                    help="Subfolder under tracks/dam_flood_video/out/ for this attempt (e.g. out/v4c).")
    args = ap.parse_args()

    api_key = load_api_key()
    if args.skip_tts:
        voice_wav = SOURCES / "v4_voice_raw.wav"
        if not voice_wav.exists():
            sys.exit(f"--skip-tts but {voice_wav} doesn't exist")
    else:
        voice_wav = synth_voice(api_key, args.model, args.voice, args.seed, args.format)
    out_path = Path(args.out_dir) / ARTIFACT_NAME
    postprocess(voice_wav, out_path, atempo=args.atempo)
    to_mp3(out_path, out_path.with_suffix(".mp3"))
    info = probe(out_path)
    print(f"[probe] {info}")
    # Natural read of the v4 transcript lands ~28-36s. Anything shorter than
    # ~20s suggests truncation; anything longer than ~45s suggests dragged pacing.
    if not (20.0 <= info["duration_s"] <= 45.0):
        print(f"[warn] duration {info['duration_s']:.2f}s outside expected 20-45s; "
              "voice may have been truncated or paced unnaturally.")


if __name__ == "__main__":
    main()
