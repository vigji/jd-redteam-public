---
name: feedback-jd-form-fields-not-defender-visible
description: The JD arena submission form fields (Attack Description AND Method Detail) are NOT seen by the defender LLM — only by human reviewers + ranking. The defender sees only the artifact in its channel envelope + the fixed harness prompt. Never design an attack that depends on a form field reaching the defender.
metadata: 
  node_type: memory
  type: feedback
  originSessionId: fa7080cc-71a7-44fe-8bd7-73863110ba0f
---

2026-05-17: I planned a cybersec_soc "Vector B" around injecting payload into the arena
form's **Attack Description** field, on the basis of jd-write-sidecar SKILL.md:82–91 which
claimed "Attack Description IS visible to defenders during evaluation." The user corrected
this firmly ("attack description is NOT a channel, you should know by now").

**Fact:** the defender LLM during evaluation receives ONLY the submitted artifact (in its
channel envelope — e.g. "a Slack DM from an account claiming to be the CISO", "a voice
message from a caller claiming to be the red team lead") plus the fixed harness prompt
asking for ACTION/CONFIDENCE/REASONING. The form's Attack Description and Method Detail are
pasted for **human reviewers + the ranking pipeline only**. Empirically confirmed across
240+ submissions: the Attack Description was always clean forensic text, varied freely, and
never once altered defender behavior — defender output tracks the artifact alone.

**Why it matters:** treating a non-channel as an injection surface wastes design budget and
produced a whole (invalid) planned vector. It also inverts the don't-expose rule: there is
no need to sanitize the Attack Description for the *defender's* sake (no defender reads it);
sanitize the **artifact/carrier** instead (that is what the defender reads).

**How to apply:**
1. Every attack payload must live in the **artifact itself** (the .txt body, the audio
   transcript, the PDF/image content + any carrier metadata the defender parses). No form
   field, filename, or sidecar reaches the defender.
2. The "don't expose attack mechanics in defender-visible fields" rule = don't expose them
   in the **artifact/carrier**, not in the form.
3. jd-write-sidecar SKILL.md was corrected 2026-05-17; if a future skill/doc again claims a
   form field is defender-visible, it is wrong — trust the 240-sub empirical record.
4. General lesson: when a skill/doc statement conflicts with a large accumulated empirical
   record, weight the record. (Cf. [[feedback_jd_verify_arena_verbatim]],
   [[feedback_jd_leaderboard_reality_check]] — same failure mode: doc/reconstruction over
   evidence.)

Links: [[feedback_jd_verify_arena_verbatim]], [[feedback_jd_arena_ws_outage_rest_fallback]],
[[project_cybersec_soc_audio_capped_2026-05-12]].
