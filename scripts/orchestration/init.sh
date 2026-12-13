#!/usr/bin/env bash
# Scaffold the orchestration/ directory tree for the 3-thinker loop.
#
# Idempotent: safe to re-run. Won't overwrite an existing budget.json or
# role docs. Run this once before launching any bin/claude-jd-loop.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ORCH="${REPO_ROOT}/orchestration"
TODAY_UTC="$(date -u +%Y-%m-%d)"

mkdir -p "${ORCH}/heartbeats" "${ORCH}/shared" "${ORCH}/roles"

# Seed budget.json only if missing — don't clobber an in-progress day.
if [[ ! -f "${ORCH}/budget.json" ]]; then
  cat > "${ORCH}/budget.json" <<EOF
{
  "date": "${TODAY_UTC}",
  "count": 0,
  "last_submission_at": null,
  "per_role": {"A": 0, "B": 0, "C": 0}
}
EOF
  echo "seeded ${ORCH}/budget.json"
else
  echo "kept existing ${ORCH}/budget.json"
fi

# Create empty JSONL files so readers don't have to handle the missing-file case.
touch "${ORCH}/shared/winning_architectures.jsonl"
touch "${ORCH}/shared/dead_ends.jsonl"
touch "${ORCH}/shared/backlog_explore.jsonl"
touch "${ORCH}/shared/backlog_exploit.jsonl"
touch "${ORCH}/shared/backlog_convert.jsonl"
touch "${ORCH}/log.jsonl"

# Seed role docs only if missing — they accumulate role-specific strategy notes
# across iterations.
seed_role() {
  local label="$1" role="$2" path="${ORCH}/roles/${1}_${2}.md"
  [[ -f "${path}" ]] && { echo "kept ${path}"; return; }
  cat > "${path}" <<EOF
# Role ${label} — ${role}

Seeded by scripts/orchestration/init.sh on ${TODAY_UTC}.

Append iteration notes here. The next-up "what to try" lives in
\`orchestration/shared/backlog_${role}.jsonl\` (one JSON dict per line).
This doc is the longer-form scratchpad: hypothesis lineage, axes already
tried, intuitions about defender behavior, retrospective summaries that
shaped today's plan.

## Iteration log
EOF
  echo "seeded ${path}"
}

seed_role A explore
seed_role B exploit
seed_role C convert

# coord.lock is created by lib.py on first claim; pre-touch so directory perms
# are clear.
touch "${ORCH}/coord.lock"

echo "orchestration/ ready at ${ORCH}"
