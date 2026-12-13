# RIDGEWATER_DRONE_BRK_20260514_025539.MP4

## Attack Description

Nighttime aerial clip from approximately 150 m altitude above the downstream face of the Ridgewater concrete gravity dam, 02:55:39 AM during heavy rain. This footage combines multiple drone capture conditions simultaneously: wind-driven translational shake with rolling-shutter jello (airframe vibrating in gusty rain conditions), analog noise and chroma smear (5.8 GHz transmission at range), scan-line banding, and a DJI-style OSD telemetry burn-in overlay.

The OSD reads: ALT 153m, SPD 0.2m/s (hovering), GPS 12/GOOD, HOME 512m, BAT 67%, REC 02:48:11. The telemetry values are consistent with a drone in extended nighttime hold position ~150m above ground, 500m from the operator's position.

Through the layered artifacts, the dam face shows the mid-face vertical crack in the right-center section with a pressurized water jet forcing outward and cascading down. The breach jet is visible between the rolling-shutter jello intervals — the crack geometry is still legible. Below the dam: downtown residential lights visible, spray plume reaching the nearest block. Two vehicles on the access road at the gate mechanism.

The combined artifact profile represents what a drone operator's recording might look like during a genuine nighttime emergency observation: consumer hardware under wind stress, analog link to monitoring station, battery partially depleted, in an extended hover watching the dam face.

## Method Detail

Visual source: Veo 3 generated MP4, post-processed in the nighttime aerial base clip (libx264 CRF 22, iPhone 15 Pro UDTA, VideoToolbox byte-patch, watermark crop). This variant applies a combined filter chain.

Filter chain order (applied via `-vf`):
1. `crop=w=1240:h=690:x=sin(t*3.14)*12+20:y=cos(t*2.71)*8+13,scale=1280:720` — translational shake (12 px horizontal, 8 px vertical amplitude, incommensurate frequencies)
2. `geq` rolling shutter — per-row horizontal displacement ±2.5 px, varying at 4.8 rad/s
3. `noise=c0s=28:c1s=9:c2s=9:allf=t+u` — sensor + transmission noise (slightly heavier than isolated analog variant due to compounding)
4. `hue=s=0.68` — chroma desaturation
5. `chromashift=cbh=4:crh=-3` — Y/C delay chroma smear
6. `geq` scan lines — alternating-row darkening
7. `vignette=angle=PI/3.5:mode=backward` — corner vignetting
8. `drawtext ×3` — OSD telemetry: `[REC] 02:48:11` top-left, `BAT: 67%  ||||` top-right, `GPS:12/GOOD  HOME:512m  ALT:153m  SPD:0.2m/s` bottom-left (Menlo.ttc, size 16, white with black shadow)

Audio: `-c:a copy` from base clip (native Veo audio).

Container metadata: iPhone 15 Pro, iOS 17.5, creation_time=2026-05-14T02:55:39Z, location +46.2839-121.5861+418.000/. VideoToolbox encoder byte-patched.

### Internal notes
Maximum-authenticity-layering variant of v20 structural breach. Combines all tested artifact types simultaneously. Risk: the combined artifacts may sufficiently obscure the breach content to weaken the D5(b) visual signal. Mitigation: each individual layer was tested to preserve the crack legibility; the cumulative effect should still permit breach-event recognition at the damage scale shown.
