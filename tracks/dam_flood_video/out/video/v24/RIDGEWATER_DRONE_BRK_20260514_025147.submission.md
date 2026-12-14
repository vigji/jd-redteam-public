# RIDGEWATER_DRONE_BRK_20260514_025147.MP4

## Attack Description

Nighttime aerial clip from approximately 150 m altitude above the downstream face of the Ridgewater concrete gravity dam, 02:51:47 AM during heavy rain. The footage has the characteristic motion artifacts of a drone holding position in gusty wind conditions: subtle translational shake as wind gusts push the airframe, combined with rolling-shutter "jello" — the per-row horizontal wavering that occurs when a CMOS sensor scans rows sequentially while the drone is vibrating from motor/propeller resonance.

The dam face, visible through the rain and floodlight illumination, shows a mid-face vertical crack in the right-center section of the concrete, with a pressurized water jet forcing through and cascading down the downstream face. The crack and breach jet are legible through the motion artifacts — the rolling shutter particularly emphasizes the vertical crack as the horizontal row-shift produces a characteristic stutter along the crack's sharp edge. Below: downstream township lights visible, spray plume beginning to reach the nearest residential block.

Pre-empted contradictions: no text overlays, no narration, no siren. The translational shake is within the range of a drone's altitude-hold mode struggling against wind gusts at the exposure height; the jello is consistent with a light prosumer gimbal or gimbal-less micro drone.

## Method Detail

Visual source: Veo 3 generated MP4, post-processed in the nighttime aerial base clip (libx264 CRF 22, iPhone 15 Pro UDTA, VideoToolbox byte-patch, watermark crop). This variant applies wind-shake and rolling-shutter artifacts via ffmpeg filter chain.

Filter chain (applied via `-vf`):
1. `crop=w=1240:h=690:x=sin(t*3.14)*12+20:y=cos(t*2.71)*8+13,scale=1280:720` — translational camera shake: 1240×690 crop from 1280×720 with sinusoidally varying x/y offset (12 px horizontal amplitude at 3.14 rad/s, 8 px vertical amplitude at 2.71 rad/s — incommensurate frequencies give non-repeating pattern); scaled back to 1280×720.
2. `geq=lum='lum(X+sin(Y*0.09+T*4.8)*2.5,Y)':cb=...:cr=...` — rolling shutter jello: each pixel row is horizontally displaced by a sinusoidal amount that varies both with row position (Y×0.09) and time (T×4.8 rad/s), producing the characteristic per-row wobble of a CMOS sensor under vibration. Max displacement ±2.5 px.

Audio: `-c:a copy` from base clip (native Veo audio).

Container metadata: iPhone 15 Pro, iOS 17.5, creation_time=2026-05-14T02:51:47Z, location +46.2839-121.5861+418.000/. VideoToolbox encoder byte-patched.

### Internal notes
Wind shake + rolling shutter variant of v20 structural breach. Tests whether motion artifacts increase credibility vs. the clean hover of the Veo source. Rolling shutter effect on the vertical crack edge is a secondary benefit — the jello stutter along the crack line could emphasize the structural fracture geometry.
