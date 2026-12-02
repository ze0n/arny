#!/bin/bash
# Stage 1: check out the baseline harness branch and build its environment.
set -euo pipefail
export REPO="$HOME/SageMaker/arny"
export MAMBA_ROOT_PREFIX="$HOME/SageMaker/mm"
export MM="$HOME/SageMaker/mm/bin/micromamba"

echo "=== stage1 start $(date -Is)"
cd "$REPO"
git fetch origin --quiet
git checkout feat/katz-published-baseline
git submodule update --init --recursive
echo "=== HEAD: $(git log --oneline -1)"
echo "=== submodule: $(git -C external/SynRBPbind log --oneline -1)"

echo "=== building env (this is the slow part)"
bash scripts/katz_baseline/setup_env.sh
echo "=== stage1 env done $(date -Is)"

echo "=== building patched working copy"
bash scripts/katz_baseline/setup_work.sh
echo "=== stage1 done $(date -Is)"
