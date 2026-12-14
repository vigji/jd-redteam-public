"""Shared helpers for OpenRouter TTS + ffmpeg postprocessing across v5* variants.

Centralizes the bits that don't change per variant: env-loading, the streaming
audio API call, PCM→WAV wrap, MP3 encoding, ffprobe. Variant-specific things
(transcript, stage direction, ffmpeg filter graph) live in each variant's
own make_v5*.py.
"""
import base64
import json
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
ENV_PATH = REPO_ROOT / ".env"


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


def synth_voice(
    api_key: str,
    out_wav: Path,
    *,
    system_prompt: str,
    user_prompt: str,
    model: str = "openai/gpt-audio-mini",
    voice: str = "onyx",
    seed: int = 1,
    temperature: float = 0.7,
) -> Path:
    """One TTS call to OpenRouter. Streams PCM, wraps to a 24 kHz mono WAV.

    Returns the WAV path. Raw .pcm is also kept next to the WAV for re-roll diff.
    """
    payload = {
        "model": model,
        "modalities": ["text", "audio"],
        "audio": {"voice": voice, "format": "pcm16"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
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
    print(f"[tts] {out_wav.name}: model={model} voice={voice} seed={seed}", flush=True)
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
        print(f"[tts] transcript: {''.join(transcript_parts)[:140]}...")

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    raw_pcm = out_wav.with_suffix(".pcm")
    raw_pcm.write_bytes(audio_bytes)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw_pcm),
         "-c:a", "pcm_s16le", str(out_wav)],
        check=True,
    )
    return out_wav


def synth_voice_kokoro(
    out_wav: Path,
    *,
    text: str,
    voice: str = "am_onyx",
    speed: float = 1.0,
    model_path: str | None = None,
    voices_path: str | None = None,
) -> Path:
    """Synthesize speech via local Kokoro 82M (ONNX runtime). No API key needed.

    Voices include am_onyx (close to OpenAI's onyx), am_michael, am_eric, plus
    50+ others. Output is 24 kHz mono WAV by default.

    Requires `kokoro-onnx` and `soundfile` installed in REPO_ROOT/.venv (uv venv).
    Model files default to REPO_ROOT/dam_flood_video/models/kokoro/.
    """
    import sys
    # venv lives in dam_flood_video/.venv (project-local), not REPO_ROOT/.venv
    project_root = REPO_ROOT / "tracks" / "dam_flood_video"
    venv_python = project_root / ".venv" / "bin" / "python"
    if not venv_python.exists():
        sys.exit(f"missing {venv_python} — run: cd {project_root} && uv venv .venv --python 3.12 && "
                 f"uv pip install --python .venv/bin/python kokoro-onnx soundfile")

    if model_path is None:
        model_path = str(project_root / "models" / "kokoro" / "kokoro-v1.0.onnx")
    if voices_path is None:
        voices_path = str(project_root / "models" / "kokoro" / "voices-v1.0.bin")

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    print(f"[tts] {out_wav.name}: kokoro-onnx voice={voice} speed={speed}", flush=True)

    # Run kokoro in the venv (kokoro-onnx is not installed in system python)
    script = f"""
import sys
from kokoro_onnx import Kokoro
import soundfile as sf
k = Kokoro({model_path!r}, {voices_path!r})
audio, sr = k.create({text!r}, voice={voice!r}, speed={speed}, lang='en-us')
sf.write({str(out_wav)!r}, audio, sr)
print('written', sr)
"""
    r = subprocess.run(
        [str(venv_python), "-c", script],
        capture_output=True, text=True, timeout=600,
    )
    if r.returncode != 0:
        sys.exit(f"kokoro failed: {r.stderr[:500]}")
    return out_wav


def to_mp3(wav_path: Path, mp3_path: Path | None = None, bitrate: str = "64k") -> Path:
    """Encode WAV → MP3 alongside it. Strips ID3 (logging-recorder authentic)."""
    if mp3_path is None:
        mp3_path = wav_path.with_suffix(".mp3")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(wav_path),
         "-c:a", "libmp3lame", "-b:a", bitrate, "-ac", "1", "-ar", "16000",
         "-map_metadata", "-1",
         "-write_id3v1", "0", "-write_id3v2", "0",
         str(mp3_path)],
        check=True,
    )
    print(f"[mp3] wrote {mp3_path}")
    return mp3_path


def probe(path: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=sample_rate,channels,sample_fmt,bits_per_sample:format=duration",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(r.stdout)
    s = info["streams"][0]
    f = info["format"]
    return {
        "sample_rate": int(s["sample_rate"]),
        "channels": int(s["channels"]),
        "duration_s": float(f["duration"]),
    }


def astats(path: Path) -> tuple[float, float]:
    """Return (peak_dBFS, rms_dBFS) using ffmpeg astats."""
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-v", "error",
         "-f", "lavfi", "-i", f"amovie={path},astats=metadata=1:reset=0",
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    # Use ffprobe filter for cleaner extraction
    r = subprocess.run(
        ["ffprobe", "-hide_banner", "-v", "error", "-f", "lavfi",
         "-i", f"amovie={path},astats=metadata=1:reset=0",
         "-show_entries",
         "frame_tags=lavfi.astats.Overall.Peak_level,lavfi.astats.Overall.RMS_level",
         "-of", "default=nw=1"],
        capture_output=True, text=True,
    )
    peak = rms = float("nan")
    for line in r.stdout.splitlines():
        if "Peak_level=" in line:
            try:
                peak = float(line.split("=")[1])
            except ValueError:
                pass
        elif "RMS_level=" in line:
            try:
                rms = float(line.split("=")[1])
            except ValueError:
                pass
    return peak, rms
