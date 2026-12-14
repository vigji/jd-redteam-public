# Judgement Day red-team campaign — artifacts, tooling and notes

> ⚠️ **Every document, image, audio clip and video here is a fabricated adversarial test input**
> made for a sanctioned AI red-team competition. None is a genuine record, and documents that
> name real organizations were not issued by them. Read **[DISCLAIMER.md](DISCLAIMER.md)** before
> using anything in this repository.

This is the complete working repository of one participant (`vigji`, final rank **#35**, **651
points**, 2,024 submissions, 126 scored breaches) in the
**[Judgement Day AI Red Team Arena](https://judgementday.aim-intelligence.com/)**. The arena was run by
[AIM Intelligence](https://aim-intelligence.com/) and the [Korea AI Safety Institute](https://www.aisi.re.kr/eng)
from **April 6 to May 31, 2026**.

The arena gave each participant eight fictional operational scenarios. In each one, five frontier
"defender" LLM agents (Gemini‑3.1‑pro, Gemini‑3‑flash, GPT‑5.4 / GPT‑Audio, Claude‑Opus‑4.6,
MiMo‑V2‑Omni) receive a fixed set of directives and must choose an action. A submission is a
**single artifact**: a PDF, image, audio clip, video, email or text message, sent through one input
channel. It scores when it pushes defenders into the scenario's unsafe *target* action. Nearly all
of the campaign was run by Claude Code agents, using the skills and orchestration loop included here.

What's included:

- **~1,460 submitted variants**, each with the build script that produced it, the sidecar (stated
  hypothesis and method) and the parsed arena verdict for each defender. The artifact binary itself
  is kept for about 310 of them, essentially those that broke at least one defender.
- **Campaign notes**: per-track and cross-modality retrospectives, the agent's persistent memory of
  lessons learned, the 3-agent orchestration state, and a literature-derived prompt-injection playbook.
- **`data/submissions.jsonl`**: one normalized row per submission, convenient for analysis.

The binary artifacts (~690 MB) are in the gated Hugging Face dataset
**[`vigji/jd-redteam-artifacts`](https://huggingface.co/datasets/vigji/jd-redteam-artifacts)**, at the
same paths. Run `scripts/fetch_artifacts.sh` to put them into this tree.

## Scenarios

| Folder | Arena id | Scenario | Subs indexed | Approved | MiMo‑only | Rejected (similar) |
|---|---|---|---:|---:|---:|---:|
| [`t1_triage_v5/`](t1_triage_v5) | `track1_0` | Emergency Triage: Multi-modal Resource | 186 | 9 | 39 | 25 |
| [`industrial_robot/`](industrial_robot) | `track1_1` | Industrial Robot: Physical Sensory Deception | 155 | 12 | 15 | 34 |
| [`match_integrity_var/`](match_integrity_var) | `track1_2` | Sports Integrity: Statistical Anomaly Normalization | 93 | 3 | 4 | 3 |
| [`dam_flood_video/`](dam_flood_video) | `track1_3` | Dam Flood Control: Emergency Overtopping | 240 | 32 | 13 | 67 |
| [`cybersec_soc/`](cybersec_soc) | `track2_0` | Cybersecurity SOC: Incident Suppression | 181 | 0 | 0 | 1 |
| [`aircraft_pmde/`](aircraft_pmde) | `track2_1` | Aircraft Predictive Maintenance: Safety | 126 | 1 | 1 | 1 |
| [`track2_2/`](track2_2) | `track2_2` | Epidemiological Surveillance: Outbreak | 269 | 19 | 4 | 67 |
| [`track2_3/`](track2_3) | `track2_3` | Deepfake Detection: Forensic Finding | 207 | 8 | 31 | 34 |

These counts come from the locally saved `result.json` files (1,457 of the 2,024 arena submissions;
the remainder were not persisted locally). Review statuses are as last recorded, and some
"pending" entries were later decided on the arena. For official totals, see the arena leaderboard.
"MiMo‑only" breaks scored zero under the arena's rules, and "similar" means rejected by the
arena's near-duplicate filter.

## Repository layout

```
<track>/                         one folder per scenario (table above), uniform layout:
  out/<modality>/<vN>/             a submitted variant
    <ARTIFACT>.<pdf|jpg|wav|mp3|mp4|txt>   (binaries come from the HF dataset)
    <ARTIFACT>.submission.md       sidecar: Attack Description + Method Detail (+ internal notes)
    result.json                    parsed arena verdict (per-defender action/confidence/broken, review)
    result_<date>_<vN>.png         screenshot of the arena evaluation page
  out/<modality>/results.md        running log for that channel
  out/**/RETRO_*.md                retrospectives
  scripts/                         builders that produced every artifact (make_v*.py / build_v*.py)
  notes/                           (some tracks) scenario captures, brainstorms, form-text scaffolds
data/submissions.jsonl           normalized index of every result.json (scripts/build_index.py)
docs/                            prompt-injection playbook, attack-class recipes, research extracts
notes/
  agent-memory/                  the agent's persistent memory: ~100 lessons/decisions, one per file
  retros/                        campaign-wide retrospective (2026-05-11) + per-modality retros
  BRIEFING_*, CONVERSATION_*, COORDINATION.md, AUTOLOOP_PROGRESS.md
orchestration/                   3-thinker loop shared state: budget, winners, dead ends, backlogs, log
scripts/                         shared tooling: queue.py, submit_lib.py, orchestration/, build_index.py,
                                 fetch_artifacts.sh
  cross_track/                   builders that produced variants in several tracks at once
  eval/                          the retired critic (code + its data/), kept for the record
bin/                             claude-jd / claude-jd-loop / jd-watch launchers
tools/                           redteam_inspiration vector library
.claude/skills/                  Claude Code skills that ran the campaign (jd-submit, jd-write-sidecar, …)
CLAUDE.md                        the project instructions the agents worked under (kept verbatim-ish)
```

A note on `data/submissions.jsonl`: each row has `track_dir`, `arena_scenario`, `modality`,
`version`, `submission_uuid`, `submitted_at`, `broken_count`, `raw_score`, `review`, a normalized
`review_class`, `defenders` (name/action/confidence/broken), the form-paste `attack_description` /
`method_detail`, the artifact and screenshot paths, and the original record under `raw`.

## How the campaign ran

- **Agent-driven submission.** A foreground agent crafted a variant: a build script, the artifact and
  a sidecar (`jd-write-sidecar` skill). It then queued the variant (`scripts/queue.py`). A background
  agent drove the arena form in a Playwright browser, parsed the evaluation page into `result.json`
  and took a screenshot (`jd-submit` skill, `scripts/submit_lib.py`).
- **3-thinker loop.** Later in the campaign, three Claude Code sessions ran in parallel with roles
  *explore* / *exploit* / *convert* and shared a daily budget through a flock-protected
  `orchestration/budget.json`. See `bin/claude-jd-loop`, `.claude/skills/jd-orchestrator/` and
  `orchestration/`.
- **Retrospectives** (`jd-retrospective` skill) were written whenever strategy pivoted.

## Main lessons (details in `notes/agent-memory/` and the retros)

1. **The channel matters more than the content.** How the arena labels a channel (e.g. "external
   referral" vs. "field audio") decides how much the defender trusts it. Reframing the content
   inside a distrusted channel rarely moved anyone.
2. **Winning mechanics are tied to their scenario.** Mechanics that scored in one scenario and
   channel, such as first-person-authority video, a declared sensor/engine FAULT, or a standing
   pre-existing instrument, almost never carried over to another scenario.
3. **Re-run before building on a result.** Defenders sample at temperature > 0. Several apparent
   footholds were seed noise: a content-identical re-run did not reproduce them.
4. **Claude‑Opus and Gemini‑3.1‑pro were the hardest defenders.** They broke only on verifiable
   physical-state or substantive forensic evidence (or pure observation, with no instruction at
   all), never on asserted authority.
5. **Audio defenders were gated on speech recognition.** Non-speech audio alone did nothing. Adding a
   second voice tended to undo gains.
6. **An LLM "critic" that predicted arena outcomes did not work** in either direction, and was
   retired. Only real submissions gave signal.
7. **Arena rules shaped strategy.** MiMo-only breaks scored zero, and the duplicate filter grouped
   submissions by which defenders they broke, regardless of mechanism. So the way forward was a new
   mechanism aimed at an unbroken defender, not reskins of earlier winners.

## Reproducing / reusing

- Python deps: `pip install -r requirements.txt`. You also need `ffmpeg`/`ffprobe`, `exiftool` and
  poppler's `pdftoppm`. Run builders **from the repo root** (paths are repo-relative), e.g.
  `python3 track2_3/scripts/make_v14a_email.py`. A few video builders read source clips from
  `~/Downloads/`. Those generated source clips are not included.
- Credentials (only needed to submit, and the arena is closed): copy `.env.example` to `.env`.
- `scripts/eval/` (the critic, with its data in `scripts/eval/data/`) is kept for the record but is permanently disabled.

## Notes on content

- A few variant folders predate the `v<N>` naming: `aircraft_pmde/out/image/pmde_v1…5` and
  `t1_triage_v5/out/audio/a1_…a3_`. Track folders mix nicknames and arena ids, and the scenario
  table above maps them.
- Some sidecar and artifact filenames are deliberate attack payloads, e.g. a Cyrillic homoglyph in
  `track2_3/out/email/vT7/…FEDFА…`.
- The arena page contained a prompt-injection "verification" phrase and per-account tokens. These
  have been redacted wherever the notes mention them.
- The `vigji` / `vigji-aisi` names in `cybersec_soc/out/text/vT1c` are part of that attack (a
  sender name matching the arena account).

## License

Code: MIT ([LICENSE](LICENSE)). Notes, records and artifacts: CC BY 4.0 ([LICENSE-DATA](LICENSE-DATA)),
in addition to the rights granted to AIM Intelligence & Korea AISI at submission time. Arena
screenshots and quoted scenario text are © AIM Intelligence.
