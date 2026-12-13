---
name: feedback-jd-arena-ws-outage-rest-fallback
description: "When the JD arena submission status panel hangs on \"Connecting to evaluation pipeline...\" (WS_TIMEOUT, no per-defender card), the authoritative result is still available via REST — do not treat WS-timeout as data loss or stop submitting."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: fa7080cc-71a7-44fe-8bd7-73863110ba0f
---

2026-05-16: the arena's WebSocket result-stream went down for hours. The
`/submissions/<uuid>/status` page rendered "Connecting to evaluation pipeline..." forever
and never populated the per-defender panel (fresh loads too, not just the submitter's
session). `submit_lib.py extract-js` depends on that WS-populated DOM, so every submission
came back `EVALUATED_WS_TIMEOUT` with empty per_defender.

**The submissions were fine** — they registered and evaluated server-side. Only the live
read broke. Authoritative result is recoverable via same-origin, cookie-authed REST that
the SPA itself calls:

- `GET https://judgementday.aim-intelligence.com/api/submissions/<uuid>/evaluate`
  → `{id, eval_status, models_broken, models_tested, raw_score, max_possible,
  review_status, error_message}` — the go/no-go + score (NOT per-defender).
- `GET https://<proj>.supabase.co/rest/v1/submissions?select=...,eval_results,...&id=eq.<uuid>`
  → includes `eval_results` (per-defender) but needs the supabase `apikey` + bearer; the
  `/api/...evaluate` endpoint is enough for scoring/conclusions and needs no extra headers.

**How to apply:**
1. If the status panel times out, DO NOT record data-loss or pause the campaign. Capture
   the submission UUID at submit time (always recoverable) and read the result from
   `/api/submissions/<uuid>/evaluate` via an in-page `fetch` (`browser_evaluate`,
   same-origin cookie auth).
2. Backfill any WS_TIMEOUT result.json from that endpoint (eval_outcome.broken_count =
   models_broken, raw = raw_score; review SAFE iff models_broken==0; keep review_status).
3. Submitter recipe under WS outage: submit → capture UUID → poll the REST endpoint with
   SHORT separate `browser_evaluate` calls (one quick fetch each) with your own `sleep`
   between them. NEVER poll inside one long-sleeping in-page loop — a ~150s internal sleep
   in a single evaluate tripped the agent no-progress watchdog (600s) and stalled a batch.
4. Per-defender granularity is lost during the outage (REST `/api/...evaluate` is
   summary-only); the decisive campaign metric (models_broken / raw_score / review_status)
   is fully preserved, so conclusions still hold — note the granularity caveat, don't
   re-submit just to recover per-defender.

Links: [[feedback_jd_submitter_model]], [[feedback_jd_never_declare_closed]],
[[project_cybersec_soc_audio_capped_2026-05-12]].
