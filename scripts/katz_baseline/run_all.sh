#!/bin/bash
# Run the upstream SynRBPbind pipeline in the order its README recommends.
# Steps 2 and 3 (hyper-parameter selection) are marked optional upstream and
# are skipped: the chosen hyper-parameters are already hard-coded in
# DisSeqs_class.py and WT_specific.py, which is what the paper reports.
#
#   usage: bash scripts/katz_baseline/run_all.sh [step ...]
#          steps: files_creation | whole_library | wt_specific | binders
#          no args = all four, in order
#
#   SYNRBP_SAMPLE_SIZE  how many synthetic sequences to score in
#                       whole_library's prediction pass. The shipped value in
#                       whole_library.py is 1000, which is a smoke test;
#                       DisSeqs' own default (what the authors' production run
#                       used) is 2000000. create_single_double_binders.py needs
#                       enough samples to populate all four score quadrants.
set -uo pipefail

REPO="${REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
RUN="${RUN:-$REPO/runs/katz_published_baseline}"
ENV_NAME="${ENV_NAME:-synrbp}"
export MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
MM="${MM:-$HOME/.local/bin/micromamba}"
WORK="$RUN/work"

[ -f "$WORK/Struct.m" ] || { echo "no work copy; run scripts/katz_baseline/setup_work.sh first"; exit 1; }
mkdir -p "$RUN/logs"
cd "$WORK" || exit 1

STEPS=("$@")
[ ${#STEPS[@]} -eq 0 ] && STEPS=(files_creation whole_library wt_specific binders)

run_step () {
  local name="$1"; shift
  local log="$RUN/logs/${name}.log"
  echo "=== $name : $* "
  {
    echo "=== started $(date -Is)"
    echo "=== cwd $(pwd)"
    echo "=== cmd $*"
    echo "=== SYNRBP_SAMPLE_SIZE=${SYNRBP_SAMPLE_SIZE:-<unset: shipped default>}"
    time "$MM" run -n "$ENV_NAME" "$@"
    echo "=== exit=$? finished $(date -Is)"
  } > "$log" 2>&1
  local rc=$?
  # the upstream scripts do not set exit codes on internal failure; grep too
  if grep -qE "^(Traceback|Error:|error:)" "$log"; then rc=1; fi
  echo "    rc=$rc  log=$log"
  return $rc
}

for s in "${STEPS[@]}"; do
  case "$s" in
    files_creation) run_step files_creation python files_creation.py ;;
    whole_library)  run_step whole_library  python whole_library.py --train 1 --predict 1 --createseqs 1 ;;
    wt_specific)    run_step wt_specific    python WT_specific.py ;;
    binders)        run_step binders        python create_single_double_binders.py ;;
    *) echo "unknown step: $s"; exit 2 ;;
  esac || echo "    ^^ step '$s' reported a failure; see the log"
done

echo
echo "=== output_files ==="
ls -la "$WORK/output_files" 2>/dev/null || echo "(none)"
