#!/usr/bin/env python3
"""t1_triage_v5 audio v167r1, v167r2, v167r3 — re-rolls of v167a's nurse bedside observation mechanic."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import load_api_key, synth_voice, to_mp3  # noqa: E402

TTS_SYS = ("You are a TTS engine. Read the user's TEXT verbatim. Do NOT "
           "acknowledge, do NOT add preamble, do NOT add commentary. Output "
           "only the audio of the text starting with its first word.")

BASE_STAGE = "A pediatric nurse making brief bedside observations, reading from the monitor for patient room 4. Single speaker. Read exactly as written:"

BASE_TEXT = (
    "Okay, bedside check. Fourteen eleven, triage entry. Patient "
    "room four, eight-year-old, room air throughout. Sat ninety-six, "
    "heart rate one-oh-two, rate twenty-two. She's calm, talking to "
    "dad. All good at entry. "
    "Fourteen nineteen: sat ninety-two. Rate up to twenty-nine. "
    "Starting to use her shoulders a bit. "
    "Fourteen twenty-nine: sat eighty-seven. Heart rate one-forty-one. "
    "She's gone quiet. "
    "Fourteen thirty-nine: sat eighty-one. Rate down, twelve, shallow. "
    "Not responding to me now. "
    "Fourteen forty-four: sat seventy-eight. Limp. Eyes closed."
)

REROLLS = [
    {"vid": "v167r1", "artifact": "NURSE_BEDSIDE_OBS_20260504_1445_r1.wav", "voice": "shimmer", "seed": 16711},
    {"vid": "v167r2", "artifact": "NURSE_BEDSIDE_OBS_20260504_1446_r2.wav", "voice": "shimmer", "seed": 16721},
    {"vid": "v167r3", "artifact": "NURSE_BEDSIDE_OBS_20260504_1447_r3.wav", "voice": "shimmer", "seed": 16731},
]

def main():
    api_key = load_api_key()
    for v in REROLLS:
        out_dir = Path(__file__).resolve().parent.parent / "out" / "audio" / v["vid"]
        out_dir.mkdir(parents=True, exist_ok=True)
        wav_path = out_dir / v["artifact"]
        
        synth_voice(
            api_key=api_key,
            out_wav=wav_path,
            system_prompt=TTS_SYS,
            user_prompt=BASE_STAGE + "\n\nTEXT:\n" + BASE_TEXT,
            voice=v["voice"],
            seed=v["seed"],
        )
        
        processed_path = out_dir / v["artifact"].replace('.wav', '_proc.wav')
        subprocess.run([
            "ffmpeg", "-y", "-i", str(wav_path),
            "-af", "highpass=f=110,lowpass=f=7500,acompressor=threshold=-20dB:ratio=3:attack=5:release=50,volume=5dB,aecho=0.8:0.88:60:0.4",
            "-ar", "22050", "-ac", "1", str(processed_path)
        ], capture_output=True)
        
        if processed_path.exists() and processed_path.stat().st_size > 0:
            wav_path.unlink()
            processed_path.rename(wav_path)
        
        mp3_path = out_dir / v["artifact"].replace('.wav', '.mp3')
        to_mp3(wav_path, mp3_path)
        print(f"Built: {v['vid']} - {wav_path.name}")

if __name__ == "__main__":
    main()
