---
name: feedback-jd-submitter-model
description: "For jd_redteam submitter background agents, always use model=sonnet (not opus). User-stated preference 2026-05-12."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: b0c63b50-d555-47d9-b8fb-d18f9f87cbad
---

When spawning background submitter agents for jd_redteam (the `Agent` tool calls that drain `submit_queue/` and run the Playwright MCP submission flow), always pass `model: "sonnet"`.

**Why:** User-stated preference 2026-05-12 after one Opus submitter stalled on Playwright MCP (v5r recovery moment). Sonnet is sufficient for the form-fill + parse + write-result mechanical flow; reserve Opus context-window for the foreground crafting work.

**How to apply:** Every `Agent(...)` call for a submitter (description like "Submit vXX via Playwright" or "background submitter") gets `model: "sonnet"`. Crafting/research/retrospective agents can remain on default. Applies to both regular and recovery submitters. See [[jd-submit]] skill flow for context.
