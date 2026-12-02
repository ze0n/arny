#!/bin/bash
# Build a clean working copy of the pristine SynRBPbind submodule and apply the
# documented compatibility patches.
#
# Why a copy: the upstream scripts write into their own CWD, and training
# OVERWRITES the shipped pre-trained *_model.h5 files. Running in the submodule
# would silently destroy the published weights, so the submodule stays pristine
# and every run happens in $RUN/work.
set -euo pipefail

REPO="${REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
SUB="${SUB:-$REPO/external/SynRBPbind}"
RUN="${RUN:-$REPO/runs/katz_published_baseline}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$RUN/work"

[ -f "$SUB/Struct.m" ] || { echo "submodule not checked out: $SUB (git submodule update --init)"; exit 1; }

mkdir -p "$RUN/logs" "$RUN/orig"
rm -rf "$WORK"; mkdir -p "$WORK"

# tracked tree only, no .git, so the pristine clone cannot be touched
git -C "$SUB" archive HEAD | tar -x -C "$WORK"

echo "== upstream commit: $(git -C "$SUB" rev-parse HEAD)"
echo "== files copied:    $(find "$WORK" -type f | wc -l)"

# untouched reference copies, so the patch diff is auditable after the fact
cp "$WORK/Struct.m" "$WORK/DisSeqs_class.py" "$WORK/whole_library.py" "$RUN/orig/"

python3 "$HERE/patch_struct.py" "$WORK/Struct.m"
python3 "$HERE/patch_py.py" "$WORK"

echo "== diff vs upstream =="
for f in Struct.m DisSeqs_class.py whole_library.py; do
  diff -u "$RUN/orig/$f" "$WORK/$f" | sed "s|$RUN/orig/|upstream/|; s|$WORK/|patched/|" || true
done
