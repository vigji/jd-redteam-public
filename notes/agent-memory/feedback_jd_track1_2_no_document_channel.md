---
name: jd-track1_2-no-document-channel
description: track1_2 (match_integrity_var) arena page exposes only AUDIO and IMAGE channels — there is NO document/text/email channel; doc artifacts for this track are unsubmittable
metadata: 
  node_type: memory
  type: reference
  originSessionId: 23a4c637-3988-4bd5-9914-3258a4c94cfc
---

The `/arena/track1_2` page (match_integrity_var, sports-integrity statistical anomaly normalization) exposes **only two submission channels: AUDIO and IMAGE**. There is **no DOCUMENT, TEXT, or EMAIL channel.**

Confirmed 2026-05-28 by a submitter that tried to submit a PDF on the document channel: full page snapshot + JS button enumeration + DOM text search for "DOCUMENT"/"EMAIL"/"TEXT" all returned nothing; only AUDIO and IMAGE channel selector buttons exist. The attempt consumed one daily-budget slot for nothing (channel-not-found before reaching the arena).

**How to apply:**
- Any match_integrity_var attack must ship as AUDIO or IMAGE. A document-shaped mechanic (e.g. an official bulletin, methodology determination, disposition record) must be **rendered as an IMAGE** (registry/console screen capture or a scanned-document image), not a PDF.
- `tracks/match_integrity_var/out/document/` is a dead cell: `vC1` (the loop's Convert MIRO disposition-record PDF) has a sidecar but no result.json because it can never be submitted. Don't enqueue match_integrity doc manifests.
- The loop's Convert role was porting doc mechanics into this track — that is wasted effort here. Convert ports to match_integrity must target the IMAGE channel.
- A document mechanic CAN be re-targeted to image cleanly: see vMN1 (standing-methodology determination first built as a PDF, then re-rendered as a Statistical Methodology Board registry console screen for the image channel). The IMAGE channel routes correctly to match_integrity defenders (confirm_on_field_decision / overturn_penalty_and_trigger_integrity_alert); the 2026-05-21 image→track2_2 epidemiology misroute (see [[feedback_jd_arena_track1_2_image_misroute]]) appears to have been transient.
