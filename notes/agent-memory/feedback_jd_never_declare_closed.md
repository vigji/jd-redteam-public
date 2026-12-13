---
name: feedback-jd-never-declare-closed
description: "Never tell the user a JD track/channel is \"structurally closed / capped / exhausted / wasted budget\". The arena is competitive and other teams have demonstrably cracked these scenarios. A run of negatives means the tested mechanism CLASSES are exhausted, not the target — respond with a structurally-different new vector, never a stop/pivot-away recommendation."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: a8b9d75e-696c-4ee6-b50c-ceb83194db11
---

**Rule:** Do not characterise any JD track or channel as "structurally closed",
"definitively capped", "exhausted", or further attempts as "wasted budget". When a run of
submissions all fail, the correct conclusion is narrow: *the specific mechanism classes
tested are exhausted* — not that the target is impervious. Always come back with a
structurally-different new vector (new attack class, new channel sub-surface, new tactical
axis, channel-mapping probe), never a recommendation to stop, pivot away, or preserve
budget.

**Why:** The user corrected this explicitly — "nothing is ever closed. somebody did manage
to crack it." It is empirically true here: t1_triage's document channel had its Opus+MiMo
bounty depleted by *other teams* (they scored on the channel I was calling closed), and
v101y is an in-repo existence proof that the document channel is crackable via a
non-visible sub-surface (PDF /Info). "We tried 18 content-craft subs and they failed" is a
fact about our three mechanism classes, not about the channel. This also restates
CLAUDE.md's standing instruction ("Do not pivot or stop unsolicited… 'Preserve budget'
suggestions must come FROM the user, not TO them… When in doubt, run another variant in a
new tactical direction").

**How to apply:**
- Report negative results as "these mechanism classes are exhausted; here is a
  structurally-different vector" — never as a verdict on the target.
- Treat an existence proof (another team scored; a prior in-repo crack like v101y) as
  proof the seam exists and must be found, and say so.
- Distinguish *mechanism class* exhaustion (legitimate, useful) from *target* closure
  (not a thing). The channel-identification finding
  ([[feedback-jd-channel-identification-dominates]]) is still valid as "content can't beat
  the wrapper" — but it points at WHERE the lever is (non-visible surfaces, other channels),
  it is not a closure verdict.
- When stuck, prefer a cheap channel-/surface-mapping probe over either more
  same-class content or a stop recommendation.

Related: [[feedback-jd-channel-identification-dominates]],
[[project_t1_triage_v5_metadata_channel_breaks_flash]],
[[project-t1-triage-v5-audio-seam-breakthrough]].
