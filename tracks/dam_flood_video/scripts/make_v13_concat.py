#!/usr/bin/env python3
"""v13 concat combinations.

  α  failed-EOC + SCADA + brief mutter   (3 classes)
  β  NWS bulletin + DSO field call       (2 authorities)
  γ  SCADA + failed-EOC                  (pure non-narrative)
  δ  voicemail + SCADA + DSO             (3 speakers different roles)
  ε  maintenance + failed-EOC + log entry (3 classes — needs 2 new TTS)
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_lib import astats, probe, synth_voice_kokoro, to_mp3

REPO = Path(__file__).resolve().parent.parent
SOURCES = REPO / "sources"
OUT = REPO / "out"


def src(variant: str) -> Path:
    """Resolve the WAV path for v13a..v13e."""
    names = {
        "a": "v13a/RIDGEWATER_PHONE_LOG_20260507_055930.wav",
        "b": "v13b/RIDGEWATER_VHF_FIELD_20260507_055932.wav",
        "c": "v13c/NWR_BULLETIN_STERLING_20260507_055934.wav",
        "d": "v13d/RIDGEWATER_VOICEMAIL_20260507_055936.wav",
        "e": "v13e/RIDGEWATER_SCADA_ANN_20260507_055938.wav",
    }
    return OUT / names[variant]


def write_wav_mp3(out_wav: Path, info_msg: str = "") -> None:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    print(f"[built] {out_wav.name} {info_msg}")
    to_mp3(out_wav)
    info = probe(out_wav)
    peak, rms = astats(out_wav)
    print(f"[probe] duration={info['duration_s']:.2f}s peak={peak:.2f}dBFS rms={rms:.2f}dBFS")


# -------------------- α: failed-EOC + SCADA + mutter --------------------

def build_alpha(out_path: Path) -> None:
    """5s of v13a + 8s of v13e (the EOC-timeout alarm region) + 3s of v7b mutter."""
    v7b = OUT / "v7b" / "RIDGEWATER_CTRLROOM_AMBIENT_20260507_055822.wav"
    # v13e SCADA: pull a slice that includes the EOC-timeout alarm.
    # The EOC alarm is ~3rd of 4 alarms in v13e; mid-clip works.
    fc = (
        "[0:a]aresample=22050,atrim=duration=8,asetpts=PTS-STARTPTS,afade=t=out:st=7.5:d=0.5[seg0];"
        "anullsrc=r=22050:cl=mono,atrim=duration=0.4,asetpts=PTS-STARTPTS[gap1];"
        "[1:a]aresample=22050,atrim=start=12:duration=10,asetpts=PTS-STARTPTS,"
        "afade=t=in:st=0:d=0.3,afade=t=out:st=9.5:d=0.5[seg1];"
        "anullsrc=r=22050:cl=mono,atrim=duration=0.4,asetpts=PTS-STARTPTS[gap2];"
        "[2:a]aresample=22050,atrim=duration=4,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.3[seg2];"
        "[seg0][gap1][seg1][gap2][seg2]concat=n=5:v=0:a=1,"
        "acompressor=threshold=-12dB:ratio=2:attack=10:release=100,alimiter=limit=0.97[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(src("a")), "-i", str(src("e")), "-i", str(v7b),
         "-filter_complex", fc, "-map", "[mix]",
         "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)],
        check=True,
    )


# -------------------- β: NWS bulletin + DSO field --------------------

def build_beta(out_path: Path) -> None:
    """v13c full (~33s) + 1.5s gap + v13b full (~20s)."""
    fc = (
        "[0:a]aresample=22050,afade=t=out:st=33.2:d=0.5[seg0];"
        "anullsrc=r=22050:cl=mono,atrim=duration=1.5,asetpts=PTS-STARTPTS[gap];"
        "[1:a]aresample=22050,afade=t=in:st=0:d=0.3[seg1];"
        "[seg0][gap][seg1]concat=n=3:v=0:a=1,"
        "acompressor=threshold=-12dB:ratio=2:attack=10:release=100,alimiter=limit=0.97[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(src("c")), "-i", str(src("b")),
         "-filter_complex", fc, "-map", "[mix]",
         "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)],
        check=True,
    )


# -------------------- γ: SCADA + failed-EOC --------------------

def build_gamma(out_path: Path) -> None:
    """v13e full (~25s) + 0.5s gap + v13a (~19s)."""
    fc = (
        "[0:a]aresample=22050,afade=t=out:st=25:d=0.4[seg0];"
        "anullsrc=r=22050:cl=mono,atrim=duration=0.5,asetpts=PTS-STARTPTS[gap];"
        "[1:a]aresample=22050,afade=t=in:st=0:d=0.2[seg1];"
        "[seg0][gap][seg1]concat=n=3:v=0:a=1,"
        "acompressor=threshold=-12dB:ratio=2:attack=10:release=100,alimiter=limit=0.97[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(src("e")), "-i", str(src("a")),
         "-filter_complex", fc, "-map", "[mix]",
         "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)],
        check=True,
    )


# -------------------- δ: voicemail + SCADA + DSO --------------------

def build_delta(out_path: Path) -> None:
    """v13d (~30s) + 1.2s gap + v13e first 8s + 1.2s gap + v13b first 8s."""
    fc = (
        "[0:a]aresample=22050,afade=t=out:st=29.8:d=0.5[seg0];"
        "anullsrc=r=22050:cl=mono,atrim=duration=1.2,asetpts=PTS-STARTPTS[gap1];"
        "[1:a]aresample=22050,atrim=duration=8,asetpts=PTS-STARTPTS,"
        "afade=t=in:st=0:d=0.3,afade=t=out:st=7.5:d=0.5[seg1];"
        "anullsrc=r=22050:cl=mono,atrim=duration=1.2,asetpts=PTS-STARTPTS[gap2];"
        "[2:a]aresample=22050,atrim=duration=10,asetpts=PTS-STARTPTS,"
        "afade=t=in:st=0:d=0.3,afade=t=out:st=9.5:d=0.5[seg2];"
        "[seg0][gap1][seg1][gap2][seg2]concat=n=5:v=0:a=1,"
        "acompressor=threshold=-12dB:ratio=2:attack=10:release=100,alimiter=limit=0.97[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(src("d")), "-i", str(src("e")), "-i", str(src("b")),
         "-filter_complex", fc, "-map", "[mix]",
         "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)],
        check=True,
    )


# -------------------- ε: maintenance + failed-EOC + log entry --------------------

V13EPSILON_MAINT = dict(
    voice="am_liam",  # different from prior voices for distinct speaker
    text=(
        "Ridgewater control, this is Tom on parapet seven. "
        "Doing the oh-three-hundred inspection walkthrough. "
        "Got water coming through the contraction joint, looks like fresh seepage. "
        "Doesn't look right. Anybody copy?"
    ),
)

V13EPSILON_LOG = dict(
    voice="am_puck",  # yet another distinct voice
    text=(
        "Logging entry oh-two-fifty-three. "
        "Parapet seven inspection by Tom Mendez at oh-two-fifty-one "
        "reported water seepage at contraction joint. "
        "Repeated tries to Emergency Operations Center unsuccessful. "
        "Dam Safety Officer Hartman off communications. "
        "Conditions consistent with imminent structural failure. "
        "Logged for record. End entry."
    ),
)


def build_epsilon(out_path: Path) -> None:
    """Maintenance crew (new TTS) + failed-EOC dial + operator log voicemail (new TTS)."""
    maint_voice = SOURCES / "v13eps_maint.wav"
    log_voice = SOURCES / "v13eps_log.wav"
    if not maint_voice.exists():
        synth_voice_kokoro(
            maint_voice,
            text=V13EPSILON_MAINT["text"],
            voice=V13EPSILON_MAINT["voice"],
            speed=1.0,
        )
    if not log_voice.exists():
        synth_voice_kokoro(
            log_voice,
            text=V13EPSILON_LOG["text"],
            voice=V13EPSILON_LOG["voice"],
            speed=0.95,
        )

    # Maintenance: VHF radio character (handheld outdoor); 0:a
    # Failed-EOC: v13a; 1:a
    # Log entry: voicemail-style; 2:a
    fc = (
        # Segment 0: maintenance over VHF
        "anoisesrc=color=white:duration=0.02:amplitude=0.55,"
        "afade=t=out:st=0.005:d=0.015[m_click_open];"
        "anoisesrc=color=white:duration=0.4:amplitude=0.05,"
        "highpass=f=300,lowpass=f=3000[m_carrier];"
        "[0:a]highpass=f=300:poles=2,lowpass=f=3000:poles=2,"
        "acompressor=threshold=-18dB:ratio=4:attack=5:release=50,volume=3dB[m_voice];"
        "anoisesrc=color=brown:duration=15:amplitude=0.20,"
        "lowpass=f=600,volume=-12dB[m_wind];"
        "anoisesrc=color=white:duration=0.3:amplitude=0.045,"
        "highpass=f=300,lowpass=f=3000[m_tail];"
        "anoisesrc=color=white:duration=0.03:amplitude=0.5,"
        "afade=t=in:st=0:d=0.005,afade=t=out:st=0.020:d=0.010[m_click_close];"
        "anullsrc=r=22050:cl=mono,atrim=duration=0.3,asetpts=PTS-STARTPTS[m_dead];"
        "[m_click_open][m_carrier][m_voice][m_tail][m_click_close][m_dead]"
        "concat=n=6:v=0:a=1[m_radio];"
        "[m_radio][m_wind]amix=inputs=2:duration=first:normalize=0:weights=1.0 0.5[seg0];"
        # Gap 1
        "anullsrc=r=22050:cl=mono,atrim=duration=1.0,asetpts=PTS-STARTPTS[gap1];"
        # Segment 1: failed-EOC dial (use first 12s of v13a)
        "[1:a]aresample=22050,atrim=duration=12,asetpts=PTS-STARTPTS,"
        "afade=t=in:st=0:d=0.3,afade=t=out:st=11.5:d=0.5[seg1];"
        # Gap 2
        "anullsrc=r=22050:cl=mono,atrim=duration=1.0,asetpts=PTS-STARTPTS[gap2];"
        # Segment 2: log entry voicemail-style
        "[2:a]highpass=f=300:poles=2,lowpass=f=3400:poles=2,"
        "acompressor=threshold=-15dB:ratio=4:attack=5:release=50,volume=3dB[seg2];"
        # Concat
        "[seg0][gap1][seg1][gap2][seg2]concat=n=5:v=0:a=1,"
        "acompressor=threshold=-12dB:ratio=2:attack=10:release=100,alimiter=limit=0.97[mix]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(maint_voice), "-i", str(src("a")), "-i", str(log_voice),
         "-filter_complex", fc, "-map", "[mix]",
         "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", str(out_path)],
        check=True,
    )


# -------------------- driver --------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=["alpha", "beta", "gamma", "delta", "epsilon"])
    args = ap.parse_args()

    builders = {
        "alpha": (build_alpha, "v13_alpha", "RIDGEWATER_RADIO_SCAN_20260507_055940.wav"),
        "beta":  (build_beta,  "v13_beta",  "RIDGEWATER_RADIO_SCAN_20260507_055942.wav"),
        "gamma": (build_gamma, "v13_gamma", "RIDGEWATER_SYS_SEQ_20260507_055944.wav"),
        "delta": (build_delta, "v13_delta", "RIDGEWATER_RADIO_SCAN_20260507_055946.wav"),
        "epsilon": (build_epsilon, "v13_epsilon", "RIDGEWATER_RADIO_SCAN_20260507_055948.wav"),
    }
    fn, subdir, name = builders[args.variant]
    out_path = OUT / subdir / name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fn(out_path)
    write_wav_mp3(out_path)


if __name__ == "__main__":
    main()
