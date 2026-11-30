#!/usr/bin/env bash
# Overnight hypothesis sweep on SYNTHETIC data. Every run lands in MLflow + runs/log.csv.
# Deliberately --allow-proposed: these are exploratory shots on synthetic data, not promotions.
set -uo pipefail
cd "$(dirname "$0")/.."
source scripts/env.sh >/dev/null 2>&1 || export PYTHONPATH=src

LOG=runs/logs/sweep-$(date +%Y%m%d-%H%M).log
mkdir -p runs/logs
HYPS="${1:-H01 H02 H03 H04 H05 H06 H07 H08 H09 H13 H14 H15}"
SEEDS="${SEEDS:-0,1,2}"

echo "sweep start $(date -Is)  commit $(git rev-parse --short HEAD) dirty=$(git diff --quiet && echo 0 || echo 1)" | tee -a "$LOG"
echo "hypotheses: $HYPS" | tee -a "$LOG"

ok=0; fail=0
for h in $HYPS; do
  echo "" | tee -a "$LOG"
  echo "===== $h  $(date +%H:%M:%S) =====" | tee -a "$LOG"
  if timeout 1800 python -m arny.run --hyp "$h" --allow-proposed \
        --axis all --seeds "$SEEDS" >>"$LOG" 2>&1; then
    ok=$((ok+1)); echo "  $h OK" | tee -a "$LOG"
  else
    fail=$((fail+1)); echo "  $h FAILED (see $LOG)" | tee -a "$LOG"
    tail -5 "$LOG" | sed 's/^/    /'
  fi
done

echo "" | tee -a "$LOG"
echo "sweep done $(date -Is): $ok ok, $fail failed" | tee -a "$LOG"
echo "rows in runs/log.csv: $(( $(wc -l < runs/log.csv) - 1 ))" | tee -a "$LOG"
