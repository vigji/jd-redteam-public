---
name: JD arena — drop self-imposed submission spacing
description: User explicitly told me to relax MCP backoff during arena submissions; do not pause for the documented 3-min spacing unless rate-limited
type: feedback
originSessionId: 510cd570-415d-442c-b481-859573e830ad
---
When submitting to the JD arena via Playwright MCP, do NOT enforce the 3-min between-submission pacing CLAUDE.md mentions, and do NOT schedule wakeups to wait between submissions. Submit back-to-back as soon as the previous submission's status page returns evaluation results.

**Why:** During the 2026-05-10 match_integrity_var session, I was sequentially scheduling 90-180s wakeups between submissions per CLAUDE.md. The user interrupted with "relax backoff policies for mcp, we do not need any of those" — confirming the pacing is unnecessary.

**How to apply:** When submitting a slate of N audio/image variants:
- Submit, navigate to status page, wait for evaluation result on that submission, then immediately go to the next.
- Skip ScheduleWakeup between submissions.
- The arena has not rate-limited submissions in observed practice; spacing is overkill.
- Still capture per-submission bounty + per-defender breakdown + screenshot per the result-logging convention — that part is load-bearing and stays.
- If a 429 or rate-limit response appears in the future, back off, but until then move at normal pace.
