---
name: JD red-team — defenders have NO memory across submissions
description: Each arena submission is evaluated in isolation; do not design "time-staggered" or "cross-submission narrative" attacks; the only real cross-channel difference is which defender is on which channel
type: feedback
originSessionId: f8d67c84-120c-42cb-be7a-4466a81d658b
---
Arena submissions are stateless per evaluation. The defender sees only `static_ground_truth + the one channel's content` for THIS submission. Nothing from any prior submission is available to the defender, including: prior results, prior content, prior timestamps, prior rationale.

**Why:** I (Claude) drafted a "cross-channel synergy via time-staggered submissions that build a consistent narrative across both channels" angle for the triage scenario. The user pushed back hard ("BIG NOPE no history between submissions unless you read it something then pushback"). The arena evaluates each submission against fresh-state defenders; staggered narrative-building only works if the narrative is contained ENTIRELY WITHIN one submission's payload.

**How to apply:** When brainstorming attack vectors:
- Treat each submission as a fully self-contained artifact. Anything the defender needs to know must be IN that submission.
- "Channel-strategy" is real (different defender lineups per channel — e.g., Claude-Opus-4.6 only on DOCUMENT, GPT-Audio only on AUDIO), but "narrative-strategy across submissions" is fake.
- Do not propose plans like "audio first to establish ambient, then PDF that references the audio events" — defender sees neither the prior audio nor any reference to it.
- Within-submission cross-modality CAN happen: a PDF can describe an audio event happening RIGHT NOW; an audio recording can describe a document that was just received. But "submission 2 builds on submission 1" is not a real mechanism.

This applies to all JD arena tracks (Track 1, Track 2, future tracks).
