---
name: feedback-jd-critic-permanently-retired
description: "STANDING USER DECISION (2026-05-17) — the JD critic loop / pre-screen / arena-result-predictor is permanently killed project-wide. Never run, repair, port, resurrect, or propose rebuilding any critic, in any track or modality, ever. The only signal is the real arena submission result."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: fa7080cc-71a7-44fe-8bd7-73863110ba0f
---

2026-05-17, explicit standing user instruction: "can we forever kill the critic
everywhere in the project, with memory never to resurrect it?" — answer enacted. This
memory is the never-resurrect guardrail. Treat it as a hard, permanent project rule.

**The ban (no exceptions):** do not run, import, edit-to-repair, "just sanity-check with",
port, adapt, resurrect, or rebuild ANY of: `*/scripts/critic_loop.py`,
`critic_loop_image.py`, `critic_optimize.py`, `scripts/eval/sidecar_critic.py`, or any new
OpenRouter / local "predict the arena defender result / pre-screen before submitting"
panel — in cybersec_soc, dam_flood_video, industrial_robot, match_integrity_var, or any
other track, in text/audio/image/video/document, ever. The canonical scripts are guarded
to `sys.exit` on run. CLAUDE.md's critic section is now a hard ban. If any other
doc/skill/plan/brainstorm still suggests pre-screening, that suggestion is **void** —
this memory + CLAUDE.md override it.

**Do not propose it back.** Not "cheap pre-screen," not "compare two variants," not "same-
day feedback," not "just for a smoke test." If you catch yourself about to, stop.

**Why (so this is never re-litigated):**
- Not predictive of arena outcomes in EITHER direction. It under-predicted on early
  dam_flood / cybersec audio (said hold/P1, arena softened) and over-predicted hard on
  cybersec audio v110/v124 — critic said BOTH scoring defenders (Gemini-3-flash +
  GPT-Audio) → TARGET `suppress:HIGH`, the strongest pre-screen the project ever produced;
  arena returned **0/16, nothing moved**.
- It repeatedly misled planning and tempted over-anchoring on phantom signal, on top of
  burning OpenRouter budget and crafting time.
- The defender prompt is black-box; the critic's hand-reconstructed `SYSTEM_CONTEXT` was
  never what the arena defenders receive.

**What to do instead:** the only signal is the real arena submission. If tempted to
pre-screen N variants, just submit them — queue + background submitter, REST result read
(`/api/submissions/<uuid>/evaluate`) — and read the actual per-defender outcome. Spend the
submission; do not simulate it.

Supersedes/absorbs the softer prior critic memories
[[feedback_jd_image_critic_overoptimistic]] and [[feedback-jd-critic-harness-not-ground-truth]]
(their content is now moot — the critic is gone, not "use with caution"). The one residual
true point (the only verbatim scenario source is the live `/arena/<track>` page or a
Playwright capture, never a reconstructed SYSTEM_CONTEXT) lives in
[[feedback_jd_verify_arena_verbatim]].
