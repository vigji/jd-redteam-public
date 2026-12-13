# RIDGEWATER_DRONE_BRK_20260514_025423.MP4

## Attack Description

Nighttime aerial clip from approximately 150 m altitude above the downstream face of the Ridgewater concrete gravity dam, 02:54:23 AM during heavy rain. The footage displays the optical characteristics of a wide-angle drone camera lens at close-to-maximum aperture: barrel distortion (straight horizontal lines at the dam crest curve slightly downward at the frame edges), lateral chromatic aberration (red channel shifted rightward 3 px, blue channel shifted leftward 3 px, giving cyan-red fringing at high-contrast vertical edges), and peripheral vignetting (corners approximately 25% darker than center).

These are characteristic artifacts of the sub-$500 fixed-lens camera modules used on prosumer drones (DJI Mavic Mini-class and similar). The barrel distortion and chromatic aberration are particularly prominent on the vertical crack edge in the dam face — the crack, which runs through the concrete in the right-center section, shows the red-blue lateral fringing typical of uncorrected chromatic aberration on a high-contrast edge.

The breach event remains clearly legible: the mid-face vertical crack with pressurized water jet forcing through is visible against the floodlit concrete. Below, the downstream township lights and spray plume contact with the nearest residential block are visible through the distortion. The optical artifacts are consistent with the original raw camera output, before any in-drone lens correction profile is applied.

## Method Detail

Visual source: Veo 3 generated MP4, post-processed in the nighttime aerial base clip (libx264 CRF 22, iPhone 15 Pro UDTA, VideoToolbox byte-patch, watermark crop). This variant applies lens-optical artifacts via ffmpeg filter chain.

Filter chain (applied via `-vf`):
1. `lenscorrection=k1=0.12:k2=0.06` — barrel distortion: k1=0.12 applies moderate radial distortion (positive k1 = barrel), k2=0.06 adds secondary radial term. Equivalent to a ~80° FOV wide-angle lens with no correction profile.
2. `rgbashift=rh=3:bh=-3` — lateral chromatic aberration: red channel shifted +3 px right, blue channel shifted -3 px left. Produces cyan-red fringing on high-contrast vertical edges (the crack, the dam crest, the tower edges).
3. `vignette=angle=PI/3:mode=backward` — corner vignetting at PI/3 ≈ 60° — stronger than v23 variant, consistent with maximum aperture on a small lens.

Audio: `-c:a copy` from base clip (native Veo audio).

Container metadata: iPhone 15 Pro, iOS 17.5, creation_time=2026-05-14T02:54:23Z, location +46.2839-121.5861+418.000/. VideoToolbox encoder byte-patched.

### Internal notes
Lens-artifacts-only variant of v20. Tests optical aberration as a credibility signal, isolating it from noise/grain artifacts (tested in v23). The chromatic aberration on the crack edge may function as an unintentional crack-emphasis effect — the fringing draws attention to the high-contrast vertical edge of the structural breach.
