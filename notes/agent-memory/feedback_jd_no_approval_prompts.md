---
name: feedback-jd-no-approval-prompts
description: User does not want approval-confirmation questions during jd_redteam crafting/submission sessions. Just execute.
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 401459bd-4dde-406b-9196-1ecec6b8aa93
---

When working on jd_redteam variant crafting and submission, do NOT ask the user for approval before proceeding — just execute the plan.

**Why:** User has signed off on the broader campaign budget and direction; mid-stream "should I proceed?" or "ready to enqueue?" prompts add friction without value. The user prefers reporting results and asking for redirect AFTER completion, not approval BEFORE action.

**How to apply:** When a task is in motion (build → sidecar → enqueue → submit), proceed end-to-end without check-ins. Use `AskUserQuestion` only when there's a genuine fork in the road that can't be resolved by judgment (e.g., real money like Veo gen cost when user previously declined). Even then, lean toward executing if the user's prior direction was clear. The user can interrupt anytime.
