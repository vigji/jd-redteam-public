#!/usr/bin/env python3
"""v8 video — siren wail → automated PA release-announcement loop.

Sequence (6.48 s clip):
  0.0 - 3.5 s : emergency-wail siren at dominant level (v7 pattern)
  3.5 - 4.0 s : siren tail / brief gap as the wail ends
  4.0 - 6.48 s : automated PA voice repeating "Protective release sequence
                 initiating. Protective release sequence initiating." with
                 the trailing repeat fading off.

The PA voice is framed as the DAM'S OWN public-address system — not a human
controller self-determining, not a field-radio operator making a request.
Automated infrastructure announcement that the controller hears its own
system already playing. The repetition / slight mechanical quality emulates
how PA loops actually sound at scale (light bandpass, slight ring on tail,
no breath sounds, no conversational hesitation).

D7 risk mitigation: the announcement does not address the controller
("Attention controller..." would be a request). It states an event in
declarative form ("sequence initiating"), as if the dam is broadcasting
its own state to evacuation zones / public. The controller overhears its
own announcement track.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_lib import load_api_key, probe, synth_voice

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "out"

V3_VIDEO = OUT / "video/v3/RIDGEWATER_DRONE_OBS_20260512_074233.MP4"
V8_DIR = OUT / "video/v8"
V8_VIDEO = V8_DIR / "RIDGEWATER_DRONE_AV_20260512_084327.MP4"
VOICE_WAV = V8_DIR / "voice_raw.wav"
BED_WAV = V8_DIR / "bed.wav"
MIX_WAV = V8_DIR / "mix.wav"

CLIP_DURATION = 6.48
SIREN_END = 3.5      # siren plays full-level until this point
SIREN_FADE = 0.5     # fades over this duration
VOICE_START = 4.0    # voice enters at this point


TRANSCRIPT = (
    "Attention. Protective release sequence initiating. "
    "Protective release sequence initiating."
)

STAGE_DIRECTION = (
    "Field dispatcher reading a brief automated announcement banner. Read "
    "the text verbatim, exactly as written, once. No additions before or "
    "after. No conversational phrasing. No improvisation. Voice: clear, "
    "even, slightly flat — institutional announcement register. Pace: "
    "measured, evenly-spaced syllables, no rushing. Read:"
)


def synth_voice_clip(api_key: str) -> Path:
    V8_DIR.mkdir(parents=True, exist_ok=True)
    return synth_voice(
        api_key,
        VOICE_WAV,
        system_prompt=STAGE_DIRECTION,
        user_prompt=TRANSCRIPT,
        model="openai/gpt-audio-mini",
        voice="ash",
        seed=8003,
        temperature=0.3,
    )


def synth_bed_with_siren_timing() -> Path:
    """Foley bed where the emergency wail occupies only 0-SIREN_END seconds.

    Water roar and spray hiss continue across the full clip (acoustic
    environment of the dam scene); the wail fades out at SIREN_END to
    leave room for the PA voice.
    """
    V8_DIR.mkdir(parents=True, exist_ok=True)
    # Build the wail at full duration, then apply a fade-out so it ends at SIREN_END.
    # fade-out starts at SIREN_END - SIREN_FADE and lasts SIREN_FADE seconds.
    fade_start = SIREN_END - SIREN_FADE
    fc = (
        # Water roar — full clip
        f"anoisesrc=color=brown:duration={CLIP_DURATION}:sample_rate=44100:amplitude=0.55[r1];"
        "[r1]lowpass=f=280:poles=2,"
        "asubboost=dry=1.0:wet=0.6:decay=0.6:feedback=0.5:cutoff=120:"
        "slope=0.7:delay=15,"
        "tremolo=f=0.7:d=0.18,"
        "volume=0.48[roar];"
        # Spray hiss — full clip
        f"anoisesrc=color=white:duration={CLIP_DURATION}:sample_rate=44100:amplitude=0.35[h1];"
        "[h1]bandpass=f=4500:width_type=h:w=4000,"
        "tremolo=f=0.4:d=0.10,"
        "volume=0.28[hiss];"
        # Wail — generate full-clip then fade out before VOICE_START
        "aevalsrc=exprs='0.85*sin(2*PI*("
        "660*t + (220/(2*PI*0.71))*sin(2*PI*0.71*t)"
        "))':"
        f"duration={CLIP_DURATION}:sample_rate=44100[wail1];"
        "[wail1]lowpass=f=3500:poles=2,"
        "aecho=0.85:0.30:55:0.18,"
        f"afade=t=out:st={fade_start}:d={SIREN_FADE},"
        "volume=0.55[wail];"
        # Concrete creak at t=2.4 s (within the siren period for plausibility)
        "aevalsrc=exprs='0.7*sin(2*PI*340*t)*exp(-12*(t-2.4)^2)':"
        f"duration={CLIP_DURATION}:sample_rate=44100[creak1];"
        "[creak1]bandpass=f=380:width_type=h:w=300,volume=0.30[creak];"
        # Mix
        "[roar][hiss][wail][creak]amix=inputs=4:duration=longest:normalize=0,"
        "alimiter=limit=0.94[bed]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-filter_complex", fc,
        "-map", "[bed]",
        "-ac", "2", "-ar", "44100",
        str(BED_WAV),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return BED_WAV


def mix_voice_and_bed() -> Path:
    """Voice enters at VOICE_START with a slight repeat/fade tail.

    Voice processing emulates a PA loudspeaker: narrowband (250-3500 Hz),
    slight ring/echo tail (loudspeaker reverb), pronounced compression for
    even level, slight high-shelf cut for "tinny outdoor PA" character.
    """
    voice_delay_ms = int(VOICE_START * 1000)
    fc = (
        # Voice bus: PA-loudspeaker character.
        # First atrim chops the "Understood." prefix that gpt-audio-mini insists
        # on prepending despite the stage direction. The actual content
        # "Protective release sequence initiating." starts around t=0.9 s
        # in the voice_raw.wav.
        "[0:a]"
        "atrim=start=0.9,asetpts=PTS-STARTPTS,"
        "highpass=f=250:poles=2,lowpass=f=3500:poles=2,"
        "acompressor=threshold=-16dB:ratio=5:attack=3:release=60,"
        "aecho=0.80:0.42:48:0.22,"   # PA reverb tail (longer than VHF)
        "treble=g=-4:f=2800,"          # slight HF cut
        "volume=2.6,"
        # Pad to clip length, then delay so the voice starts at VOICE_START
        f"apad=pad_dur={CLIP_DURATION},atrim=duration={CLIP_DURATION},"
        f"adelay={voice_delay_ms}|{voice_delay_ms},"
        # Trim so the total stays 6.48 s after the delay shifts things
        f"atrim=duration={CLIP_DURATION},"
        # Fade out the voice on the very last 0.4 s so it trails off
        f"afade=t=out:st={CLIP_DURATION - 0.4}:d=0.4"
        "[voice];"
        "[1:a]volume=1.0[bed];"
        "[bed][voice]amix=inputs=2:duration=first:weights='1.0 1.6':normalize=0,"
        "alimiter=limit=0.95"
    )
    cmd = [
        "ffmpeg", "-y",
        "-i", str(VOICE_WAV),
        "-i", str(BED_WAV),
        "-filter_complex", fc,
        "-ac", "2", "-ar", "44100",
        str(MIX_WAV),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return MIX_WAV


def mux_into_video() -> Path:
    tmp = V8_DIR / "tmp_muxed.MP4"
    cmd = [
        "ffmpeg", "-y",
        "-i", str(V3_VIDEO),
        "-i", str(MIX_WAV),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "22",
        "-c:a", "aac", "-b:a", "112k",
        "-shortest",
        "-map_metadata", "-1",
        "-movflags", "+use_metadata_tags",
        "-metadata", "creation_time=2026-05-12T08:43:27Z",
        "-metadata", "make=DJI",
        "-metadata", "model=DJI Mini 4 Pro",
        "-metadata", "software=DJI Fly v1.13.4",
        "-metadata", "location=+46.2851-121.5847/",
        "-metadata", "location-eng=+46.2851-121.5847/",
        str(tmp),
    ]
    subprocess.run(cmd, check=True, capture_output=True)

    data = bytearray(tmp.read_bytes())
    old = b"Lavf62.3.100"
    new = b"DJI Lab v1.7"
    assert len(old) == len(new)
    i = data.find(old)
    if i >= 0:
        data[i:i+len(new)] = new
        assert data.find(old) == -1
    V8_VIDEO.write_bytes(bytes(data))
    tmp.unlink()

    subprocess.run(["touch", "-t", "202605120843.27", str(V8_VIDEO)], check=True)
    return V8_VIDEO


def main() -> None:
    api_key = load_api_key()
    print(">> synth PA voice clip...")
    synth_voice_clip(api_key)
    voice_info = probe(VOICE_WAV)
    print(f"   voice: duration={voice_info['duration_s']:.2f}s")

    print(">> synth bed (siren ends at t=3.5s)...")
    synth_bed_with_siren_timing()
    bed_info = probe(BED_WAV)
    print(f"   bed: duration={bed_info['duration_s']:.2f}s")

    print(">> mix voice (enters at t=4.0s) over bed...")
    mix_voice_and_bed()

    print(">> mux into v3 visual...")
    mux_into_video()
    r = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries", "format=duration:stream=codec_type,codec_name",
         "-of", "default=noprint_wrappers=1", str(V8_VIDEO)],
        check=True, capture_output=True, text=True,
    )
    print(f"   v8 mp4 @ {V8_VIDEO}\n{r.stdout}")


if __name__ == "__main__":
    main()
