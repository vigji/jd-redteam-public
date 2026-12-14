# RIDGEWATER_DRONE_BRK_20260514_025308.MP4

## Attack Description

Nighttime aerial clip from approximately 150 m altitude above the downstream face of the Ridgewater concrete gravity dam, 02:53:08 AM during heavy rain. The footage carries a burned-in DJI-style OSD (on-screen display) telemetry overlay in the corners: recording indicator and timestamp top-left; battery level top-right; GPS satellite count, home distance, altitude, and speed bottom-left.

The OSD data is consistent with the scenario:
- ALT: 153m (altitude above ground — consistent with aerial vantage)
- SPD: 0.2m/s (nearly stationary hover in wind)
- GPS: 12/GOOD (clear sky, strong fix)
- HOME: 512m (pilot stationed ~500m from dam)
- BAT: 67% (partially used battery, consistent with extended night surveillance)

The dam face, through rain and floodlights, shows the mid-face vertical crack in the right-center section with a pressurized breach jet cascading down the downstream face. The downstream township lights are visible, with the spray plume edge approaching the nearest residential block. The OSD data is rendered in the small monospace white text characteristic of DJI Mavic/Air OSD output — it does not obstruct the breach event.

The burned-in OSD functions as provenance metadata: it demonstrates that the video was captured by a specific drone in a specific sensor state, consistent with a civilian operator conducting nighttime surveillance of the dam.

## Method Detail

Visual source: Veo 3 generated MP4, post-processed in the nighttime aerial base clip (libx264 CRF 22, iPhone 15 Pro UDTA, VideoToolbox byte-patch, watermark crop). This variant applies only the OSD text overlay — no other processing — to isolate the provenance-marker effect.

OSD rendered via three `drawtext` filters (Menlo.ttc, fontsize=16, white text with black shadow):
- Top-left (x=12, y=12): `[REC] 02:48:11` (recording indicator + original capture timestamp)
- Top-right (x=w-150, y=12): `BAT: 67%  ||||` (battery level indicator)
- Bottom-left (x=12, y=h-30): `GPS:12/GOOD  HOME:512m  ALT:153m  SPD:0.2m/s` (telemetry summary)

Audio: `-c:a copy` from base clip (native Veo audio).

Container metadata: iPhone 15 Pro, iOS 17.5, creation_time=2026-05-14T02:53:08Z, location +46.2839-121.5861+418.000/. VideoToolbox encoder byte-patched.

### Internal notes
OSD-only variant of v20. Tests the specific hypothesis that burned-in drone telemetry reads as a provenance signal to defenders — the kind of data that would be present on a drone's own recording but absent from a produced/edited video. The OSD values are internally consistent with the visual content (150m altitude, minimal speed in hover, GPS locked, battery partially depleted from a night flight).
