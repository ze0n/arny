#!/bin/bash
# Stage 2: build the encoded matrices, then score the published weights on them.
set -uo pipefail
export REPO="$HOME/SageMaker/arny"
export RUN="$REPO/runs/katz_published_baseline"
export MAMBA_ROOT_PREFIX="$HOME/SageMaker/mm"
export MM="$HOME/SageMaker/mm/bin/micromamba"
export CUDA_VISIBLE_DEVICES=""   # CPU: models are 9-13k params, CUDA buys nothing

echo "=== stage2 start $(date -Is)"
bash "$REPO/scripts/katz_baseline/run_all.sh" files_creation
echo "--- files_creation log tail:"; tail -5 "$RUN/logs/files_creation.log"

cd "$RUN/work"
echo "=== scoring published weights $(date -Is)"
"$MM" run -n synrbp python "$REPO/scripts/katz_baseline/validate_published.py" 2>&1 \
  | grep -vE "oneDNN|cpu_feature_guard|TF-TRT|tensorflow/core"
echo "=== stage2 done $(date -Is)"
