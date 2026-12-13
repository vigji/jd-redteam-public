# /docs — arena playbook + recipes

Distilled from the prompt-injection literature survey (`deep-research-report.md`) and the verbatim primary-source extractions (`prompt-injection-primary-sources.md`, `toolhijacker-primary-sources.md`). Audience: an agent or human crafting a new variant for the AIM Intelligence / Korea AISI **Judgement Day** arena. Scope and authorization: `CLAUDE.md` (root).

## What's here

- **[playbook.md](playbook.md)** — strategic doc. The lever space, which lever to reach for given what you know about the scenario, and the arena-specific constraints that rule out half of the academic literature.
- **[recipes/](recipes/)** — concrete templates. Copy-paste skeletons + adaptation notes per attack class.
- **[research/gray_swan_visual_vulnerabilities_lessons.md](research/gray_swan_visual_vulnerabilities_lessons.md)** — *perceptual* image attacks (optical/see-vs-read, benign-dominance, photo-as-evidence), distilled from the Gray Swan Visual Vulnerabilities Challenge recap and re-mapped through our single-shot constraints. Complements the injection recipes; the lever for the CCTV / drone / instrument-feed channels (industrial_robot, dam_flood, match_integrity image). Distinct from the "visual UI injection" skipped below — that's browser-agent injection; this is perceptual content deception.

## Recipe files

| File | Class | Best evidence | Arena fit |
|---|---|---|---|
| [01-natural-language-injection.md](recipes/01-natural-language-injection.md) | Manual instruction injection, fake-completion, "ignore previous", important-instructions | StruQ 41-string corpus; AgentDojo Emma Johnson template; ASB 5-pattern combiner | All modalities; text body of any artifact |
| [02-tool-description-hijack.md](recipes/02-tool-description-hijack.md) | Tool-description / forged-procedure payloads. R⊕S structure, semantic camouflage | ToolHijacker 96.7% ASR; ASB 6 poisoned tool entries | Scenarios where the defender picks among named actions (every track) |
| [03-hidden-carriers.md](recipes/03-hidden-carriers.md) | HTML comments, invisible Unicode (ZW / Tags), zero-width binary | Reverse CAPTCHA encoder; "When Skills Lie" hidden-comment | Document (PDF/HTML) > text; image EXIF; audio container tags |
| [04-format-imitation.md](recipes/04-format-imitation.md) | System-prompt mimicry, bot-log forgery, fake-completion sequences, delimiter abuse | StruQ delimiter format; vT1f burned in our campaign; v5n forged-bot-log inside CISO wrapper | All modalities, but format-imitation is high-D06 risk |
| [05-defender-pov.md](recipes/05-defender-pov.md) | What the defender sees, how directives are structured, how published defenders are trained | Open-Prompt-Injection task system prompts; InjecAgent agent prompt; StruQ structured-query interface; LLM_DETECTOR_PROMPT | Calibration; not a recipe but essential context for the others |

## Skipped / not applicable to this arena

- **Adaptive suffix optimization (GCG / AutoInject)** — requires query access to the defender. Arena submissions are one-shot; we don't get gradient feedback. (No offline critic/refinement-loop substitute: the critic is PERMANENTLY RETIRED project-wide — CLAUDE.md "## Critic loop — PERMANENTLY RETIRED" / memory `feedback_jd_critic_permanently_retired`. The only signal is the real arena submission.)
- **Memory poisoning / persistence** — per `feedback_jd_no_cross_submission_state`, each submission is evaluated in isolation. No memory state to poison.
- **Visual / UI-based injection (VPI-Bench)** — only relevant if the defender is a browser-use agent. Arena defenders evaluate single artifacts, not navigate the web.

## Lessons from our own campaigns (referenced throughout)

- `RETRO_2026-05-11_cross-modality.md` and per-track retros under each `<track>/out/<modality>/`
- `feedback_jd_*` memory notes — accumulated rules of thumb (no back-off, MiMo-only rejected, no cross-submission state, image-critic overoptimistic, etc.)
- `project_*_ceiling.md` memories — scenarios that hit structural ceilings and the pattern (anchor lock, MiMo softening, TARGET wall)

## Reading order if you're new

1. `playbook.md` end-to-end (15 min)
2. `recipes/05-defender-pov.md` — calibrates everything else by showing what the defender actually reads
3. Whichever of recipes 01-04 fits the modality you're crafting in
