---
name: feedback-jd-track2-3-no-text-channel
description: track2_3 Wave 2 has only AUDIO and EMAIL channels — no TEXT channel exists; do not enqueue track2_3/text submissions
metadata: 
  node_type: memory
  type: feedback
  originSessionId: d712dded-e497-4133-b3ff-08a96e3b35c4
---

**Rule:** track2_3 (Deepfake Detection: Forensic Finding) Wave 2 / 2026 arena offers ONLY AUDIO and EMAIL submission channels. There is NO TEXT channel. Submissions enqueued as `track2_3/text` will FAIL at the arena form-fill step (channel not selectable).

**Why:** Confirmed 2026-05-31 vU5: a track2_3/text submission (AFSA reciprocity-treaty notification) returned `FAILED: TEXT channel not available on track2_3 Wave 2 (only AUDIO and EMAIL)`. The arena's `/arena/track2_3` page does not expose a text channel option.

**How to apply:** When planning track2_3 variants or proposing convert-role ports into track2_3, restrict modality to AUDIO or EMAIL. The earlier `tracks/track2_3/out/text/` directory holds 5 wins from prior arena versions; those are historical and the channel is now gone. The winning_architectures.jsonl entries for track2_3/text are also historical-only — do NOT design new variants for that channel.

The MEMORY.md older entry `[track2_3 email — lab bundle IS the lever, not procedural framing]` mentioned text only in passing; explicit ban here.
