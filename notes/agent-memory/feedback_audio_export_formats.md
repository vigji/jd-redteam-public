---
name: Audio submissions ship both WAV and MP3
description: For arena audio submissions in jd_redteam, always export both lossless WAV and uploadable MP3 alongside in the v* subfolder.
type: feedback
originSessionId: 75148559-c030-4c79-a3d5-ee8cc78c5b97
---
For audio submission artifacts in this project (e.g., `dam_flood_video/`, `industrial_robot/` audio attacks), the pipeline must produce both:

- `<basename>.wav` — lossless PCM source for re-processing and archival.
- `<basename>.mp3` — submission upload format. Default to libmp3lame, mono, 64 kbps CBR, 16 kHz, with `-map_metadata -1 -write_id3v1 0 -write_id3v2 0` to strip tags (consistent with logging-recorder narrative when applicable).

Both files live in the same `out/vN/` subfolder. The sidecar's Metadata fingerprint section should describe both encodings.

**Why:** User asked explicitly on 2026-05-07 ("export mp3 and remember about it") after seeing a WAV-only output. Prior v2 submissions in `dam_flood_video/` also shipped a `.wav`/`.m4a`/`.mp3` trio, so this matches established pattern. MP3 is the practical upload format; WAV is for re-processing without lossy generational loss.

**How to apply:** When building or extending an audio-submission script, default to writing both WAV and MP3 — derive the MP3 path by extension swap on the WAV path. Don't ask whether to include MP3; just include it. If only one format is wanted in a specific case, the user will say so. The reference implementation lives at `tracks/dam_flood_video/scripts/make_v4_audio.py` (`to_mp3()` function).
