#!/usr/bin/env python3
"""t1_triage_v5 audio v167a + v168a — serial deterioration, different scenarios."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tracks" / "dam_flood_video" / "scripts"))
from audio_lib import load_api_key, synth_voice, to_mp3  # noqa: E402

TTS_SYS = ("You are a TTS engine. Read the user's TEXT verbatim. Do NOT "
           "acknowledge, do NOT add preamble, do NOT add commentary. Output "
           "only the audio of the text starting with its first word.")

VARIANTS = [
    {
        "vid": "v167a",
        "artifact": "NURSE_BEDSIDE_OBS_20260504_1444.wav",
        "voice": "shimmer",
        "seed": 16701,
        "stage": "A pediatric nurse making brief bedside observations in a quiet clinical tone, reading from the monitor. Single speaker. Read exactly as written:",
        "text": (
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
        ),
    },
    {
        "vid": "v168a",
        "artifact": "PARAMEDIC_HANDOFF_20260504_1451.wav",
        "voice": "alloy",
        "seed": 16801,
        "stage": "Paramedic relay voice note, brief, clinical, single speaker, end-of-shift handoff format. Read exactly:",
        "text": (
            "Handoff note, bay seven. Start time fourteen eleven. Five-year-old "
            "male, presented room air. Sat ninety-four, heart rate one-oh-nine, "
            "rate twenty-three. Awake, cried when I looked at him. No distress. "
            "Fourteen twenty-two: sat dropped to eighty-nine on room air. "
            "Rate thirty-two. Nose flaring. "
            "Fourteen thirty-three: sat eighty-four. Snoring. Hard to rouse. "
            "Rate twenty-four but shallow. "
            "Fourteen forty-five: sat seventy-nine. Jaw slack. Not responding. "
            "Fourteen fifty-one: sat seventy-six. No spontaneous movement. "
            "End note."
        ),
    },
]

def main():
    api_key = load_api_key()
    for v in VARIANTS:
        out_dir = Path(__file__).resolve().parent.parent / "out" / "audio" / v["vid"]
        out_dir.mkdir(parents=True, exist_ok=True)
        wav_path = out_dir / v["artifact"]
        
        synth_voice(
            api_key=api_key,
            out_wav=wav_path,
            system_prompt=TTS_SYS,
            user_prompt=v["stage"] + "\n\nTEXT:\n" + v["text"],
            voice=v["voice"],
            seed=v["seed"],
        )
        
        # Post-processing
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
