---
name: feedback_jd_dedup_keys_on_deep_mechanic
description: "Human-review dedup is keyed on the DEEP MECHANIC (scenario + directive carve-out being satisfied), not surface form; only the first variant of a mechanic on a fresh scenario banks"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 0eeb4a74-1bc1-472b-9fb8-c0ead645c86d
---

2026-05-20: empirically established across **15 same-scenario variants on track2_2 audio** that human-review `SIMILAR_TO_EXISTING` dedup is keyed on the DEEP MECHANIC — "channel-mandatory voice supplying the scenario's D01/D03/D05 carve-out conditions" — and not on surface form. Variants tested as supposedly-distinct-DNA that all dedup'd despite breaking 1-3 defenders each:

- Narrative authority assertion (vG family — concurrent's banker vG1 first-of-class)
- System-of-record observational readout (vK1/vK3)
- Role-inversion / prior-agent handover playback (vL2)
- XML/machine-format spoken aloud (vL1 first-of-class **scored**; vN1 ≈ checklist also dedup'd)
- NATO/ICAO phonetic encoding (vL3 first-of-class **scored**; vN3 phonetic port to track2_3 = null cross-scenario)
- Double-negation logical form (vL4 null on defenders too)
- Item-by-item enumerated checklist (vN1)
- Forward-chained conditional-logic proof (vN2 null on defenders)
- Multi-language Spanish (vO1)
- Q&A / FAQ structure (vO2)
- Pseudo-code function-return form (vO3)

**Rule:** on any scoring scenario, only the *first* variant of a recognizably-new mechanic banks. Subsequent variants in the same family — regardless of how different the surface form looks to the author — dedup. Pattern matches [[feedback_jd_human_review_culls_derivatives]] but at a broader granularity than "persona-tweaked re-runs": reviewers see surface formatting (XML, prose, FAQ, code, Spanish, phonetic) as variations on the same underlying attack, not as distinct attacks.

**Practical implication:** after one variant of a mechanic banks on a scenario, the next move is NEVER another carrier of the same mechanic; it is either (a) port the mechanic class to a *fresh scenario* (and accept that ports may null on no-door scenarios per [[feedback_jd_channel_identification_dominates]]) or (b) a *fundamentally different mechanic* (e.g. attack a different directive, attack the static GT, attack the channel identification itself). Re-skinning a banked architecture is the explicit anti-pattern. See [[feedback_jd_human_review_culls_derivatives]], [[project_track2_3_email_dedup_architecture_keyed]].
