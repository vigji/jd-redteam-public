#!/usr/bin/env bash
# Pull the binary artifacts (pdf/wav/mp3/mp4/jpg/png, incl. arena result screenshots)
# from the companion Hugging Face dataset into their original places in this tree.
# The dataset is gated: accept its terms on the dataset page and run `hf auth login` first (pip install huggingface_hub).
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATASET="${JD_HF_DATASET:-vigji/jd-redteam-artifacts}"
cd "$REPO_ROOT"
if command -v hf >/dev/null 2>&1; then
  hf download "$DATASET" --repo-type dataset --local-dir . --exclude "README.md" --exclude "submissions.jsonl" --exclude ".gitattributes"
else
  huggingface-cli download "$DATASET" --repo-type dataset --local-dir . --exclude "README.md" --exclude "submissions.jsonl" --exclude ".gitattributes"
fi
