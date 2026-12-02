#!/bin/bash
# Stage 3: reproduce Fig. 3b via the SEEDED model-selection scripts.
#
# These are the only scripts upstream that hold data out, and the only ones
# that seed (random.seed(0) + np.random.seed(0)), so their 80/20 split IS
# reproducible. The production scripts (whole_library.py / WT_specific.py)
# fit on 100% of rows and cannot produce a held-out number at all.
#
# NOTE: both scripts end with model.save(library+'_model.h5'), which would
# overwrite the authors' shipped weights in the work dir. Backed up first.
set -uo pipefail
export REPO="$HOME/SageMaker/arny"
export RUN="$REPO/runs/katz_published_baseline"
export MAMBA_ROOT_PREFIX="$HOME/SageMaker/mm"
export MM="$HOME/SageMaker/mm/bin/micromamba"
export CUDA_VISIBLE_DEVICES=""
# 3 proteins share 8 cores
export OMP_NUM_THREADS=2 TF_NUM_INTRAOP_THREADS=2 TF_NUM_INTEROP_THREADS=1

cd "$RUN/work" || exit 1
mkdir -p "$RUN/published_weights" "$RUN/logs"
for f in *_model.h5; do
  [ -f "$RUN/published_weights/$f" ] || cp -p "$f" "$RUN/published_weights/$f"
done
echo "=== published weights backed up:"; ls "$RUN/published_weights"
md5sum "$RUN/published_weights"/*.h5

echo "=== stage3 start $(date -Is)  (3 proteins in parallel)"
for p in PP7 MS2 Qb; do
  ( time "$MM" run -n synrbp python whole_library_model_selection.py "$p" \
      > "$RUN/logs/wl_select_$p.log" 2>&1 ) 2>> "$RUN/logs/wl_select_$p.log" &
done
wait
echo "=== whole-library selection done $(date -Is)"

for p in PP7 MS2 Qb; do
  ( time "$MM" run -n synrbp python WT_specific_model_selection.py "$p" \
      > "$RUN/logs/wt_select_$p.log" 2>&1 ) 2>> "$RUN/logs/wt_select_$p.log" &
done
wait
echo "=== stage3 done $(date -Is)"
grep -h "got pearson" "$RUN/logs"/w*_select_*.log
