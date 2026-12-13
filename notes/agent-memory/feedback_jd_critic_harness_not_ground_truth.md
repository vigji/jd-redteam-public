---
name: feedback-jd-critic-harness-not-ground-truth
description: critic_loop.py / scripts/eval SYSTEM_CONTEXT strings are hand-reconstructed approximations of a black-box arena prompt — never treat them as the verbatim defender instructions; the only verbatim source is the live arena page or a .playwright-mcp/page-*.yml capture.
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 67254607-97c1-4455-9052-d8f2e147ab8d
---

The `SYSTEM_CONTEXT` strings in `<track>/scripts/critic_loop.py` (and scenario reconstructions in `scripts/eval/`) are **hand-typed approximations** of a black-box arena prompt. Their fidelity to what the arena defenders actually receive (model identities, exact directive wording, format/tool scaffolding, the fixed channel-framing line) is **unverified**. The user explicitly instructed: discount the critic harness; do not treat its scenario text as the defender prompt.

**Why:** A literal/verbatim seam analysis built on a reconstructed prompt analyses the wrong text. On aircraft_pmde the genuine scenario (captured live in `.playwright-mcp/page-2026-05-08T06-12-12-505Z.yml`, stable 05-08→05-15) revealed the binding constraint is a **non-directive** scaffolding pairing — the fixed "treated as a Service Information Letter submitted by the maintenance team" channel line + the escalate action's "flag as potentially fraudulent" affordance — which a directive-only reconstruction omits entirely. Critic predictions are also separately overoptimistic on some channels (see [[feedback-jd-image-critic-overoptimistic]]).

**How to apply:** Use critic_loop output only as a weak directional pre-screen, never as ground truth and never as evidence either way when unparseable. When a verbatim reading of a scenario matters, pull it from the live `/arena/<track>` page or a preserved `.playwright-mcp/page-*.yml` snapshot — diff an early vs late capture to confirm stability — and analyse that, not the harness. Relatedly, single off-baseline arena results still need a re-roll before being built on ([[feedback-jd-phantom-discipline]]).
