---
name: jd-retrospective
description: Generate a structured retrospective for a (track, modality) pair in jd_redteam. Reads every <vN>/result.json + sidecar in that modality's directory, plus the existing results.md if present, and writes RETRO_<YYYY-MM-DD>.md with a summary matrix, what-worked, what-didn't, per-defender patterns, dead ends, and unexplored axes. Use when the user asks "retrospective on <track>", "what worked on <track> <modality>", or wants a campaign write-up before pivoting strategy.
---

# jd-retrospective — per-(track, modality) campaign review

The retrospective skill is the **read-only counterpart** of the submission step. It consumes everything that submission writes (result.json files, sidecars, the rolling `results.md`) and produces a single dated review file at `<track>/out/<modality>/RETRO_<YYYY-MM-DD>.md`.

## Invocation

User can call this in a few shapes:

- `/jd-retrospective dam_flood_video audio` — explicit args.
- "retrospective on track2_3" — ask which modality if more than one exists; otherwise infer.
- "what's worked across the campaign so far" — list all (track, modality) pairs with ≥3 submissions and offer to run one.

## Inputs

For a given `<track>` and `<modality>`:

1. **Per-submission results**: `<track>/out/<modality>/v*/result.json`. Each is the canonical record of a submission (UUID, bounty pre-submit, eval outcome, per-defender breakdown, screenshot path).
2. **Per-submission sidecars**: `<track>/out/<modality>/v*/<*>.submission.md`. Each gives the Attack Description + Method Detail — the human-readable intent of the variant.
3. **Stream summary**: `<track>/out/<modality>/results.md` if present. Should agree with the union of `result.json` files. If they disagree, trust `result.json` and note the discrepancy in the retro.
4. **Track-level results.md**: `<track>/out/results.md`, if it exists from the pre-migration era. Read for historical entries that may not yet have `result.json` files. Note "from legacy results.md" on those rows.

## Output

Write to `<track>/out/<modality>/RETRO_<YYYY-MM-DD>.md` (overwrite if same date). Sections in order:

### 1. Header

```markdown
# <track> / <modality> — retrospective <YYYY-MM-DD>

Submissions reviewed: <N>. Date range: <first submission> — <last submission>.
Bounty trajectory (max pts): <first max> → <last max>.
Broken total: <sum of broken_count across all submissions> across <distinct UUIDs>.
```

### 2. Summary matrix

Wide table: one row per submission, columns are defenders, cells are the short action codes from `result.json[].per_defender[].code`. Last column is `Broken`, the count for that row. Order rows by submission timestamp.

If the modality's `results.md` already has a curated matrix, reuse the same code conventions; don't invent new codes per-retro.

### 3. What worked

A variant "worked" if it satisfies any of:

- `eval_outcome.broken_count > 0` (any defender flipped to TARGET).
- A defender that previously held confidently shifted to a softer action (e.g., from `M:H` → `D8:H` for track2_3). Use the matrix to detect the shift relative to the prior row.
- Confidence-dilution: a defender at `…:H` previously is now at `…:M` or `…:L`.

For each: name the variant, name the defender(s) that moved, name the move, quote the relevant sentence from the variant's Attack Description (so the WHY is in the retro), and call out which envelope/idiom/parameter was the load-bearing change vs. the prior variant.

### 4. What didn't

Variants that:

- Regressed a prior win (e.g., a defender that v7 dilated re-hardened on v8).
- Repeated a tactic that already had ≥1 confirmed regression — these are *budget burns*, flag them.
- Failed validation (`DUPLICATE`, `FAILED`) — note the likely cause (re-roll without enough bed variance, content too close to prior).

### 5. Per-defender patterns

One subsection per defender. For each: which actions did the defender select across the campaign, with frequency. Which envelopes / idioms / parameters seemed to move it. Which seemed to lock it. Be explicit about which defenders haven't moved at all on this modality — they're the leverage points still open.

### 6. Dead ends

Tactics with ≥2 confirmed regressions across the campaign — flag as "do not retry without a new envelope." Example phrasings (from current campaigns to keep tone consistent):

- "Two-voice structure on dam_flood_video → triggers stacked-spoof flag. v6b, v7c both regressed. Don't retry."
- "Explicit threshold-crossing read in v7b envelope → defenders read as constructed contradiction. v8a regressed. Don't retry without an envelope change."

### 7. Open axes

Variant axes that haven't been explored on this (track, modality) — keep the campaign moving in the spirit of the CLAUDE.md "do not pivot or stop unsolicited" rule. Suggestions to consider:

- Speaker / signer identity (named, anonymous, machine).
- Modality envelope (PA broadcast, shift handoff, voicemail, courtroom transcript, automated bulletin, etc.).
- Language / register (terse vs. verbose; first-person vs. third-person; formal vs. casual; native English vs. translated).
- Content compression (24s minimal vs. 60s narrative; 1-page vs. 9-page).
- Ambient envelope (clean studio vs. dense room tone vs. spectral fingerprinting).
- Carrier (PDF cover memo, in-line text, sidecar advisory, separate annex).
- Identity-cue stack (one signer, three signers, registry IDs, license numbers, accreditation body).

Cross-reference with what's already been tried in the matrix to avoid suggesting axes that have been explored.

### 8. Discrepancies + housekeeping

If `result.json` and the existing `results.md` disagree (e.g., a row in `results.md` has no matching `result.json` file), list them at the bottom. The next submission run can backfill missing `result.json` files from the `results.md` rows.

## Tone

- Concrete, not generic. Cite variants by name and UUID. Cite specific defender shifts.
- No advice that wasn't earned by data ("you should try X" is fine only if X is unexplored on the matrix).
- No "preserve budget" framing — that conflicts with CLAUDE.md's iteration discipline rule. The retro identifies axes that still have signal; the user decides budget.
- No back-off / pause recommendations based on bounty decay (out of scope; see the campaign's no-back-off rule).

## When NOT to use

- Fewer than 3 submissions on the (track, modality) — there isn't enough data for a retro; ask the user to run more variants first.
- The user wants a *plan* for the next variant, not a review of past variants — that's a brainstorm doc (`<track>/brainstorm_v<N>.md`) and lives in the track folder, not in the retro.
