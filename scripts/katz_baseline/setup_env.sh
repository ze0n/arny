#!/bin/bash
# Build the micromamba environment that runs the upstream SynRBPbind code.
#
# The upstream README asks for: RNAfold (Vienna package), MATLAB, and
# python3.6 with tensorflow 2 / keras / scipy / numpy / pandas.
#
# Substitutions, and why:
#   MATLAB   -> Octave. Struct.m is the only MATLAB code; it needs two
#               dialect fixes (see patch_struct.py) and then runs as-is.
#   py3.6    -> py3.10. 3.6 is EOL and has no tensorflow 2.15 wheel.
#   tf 2.15  -> ships Keras 2.15. Keras 2 loads the authors' .h5 models
#               directly; Keras 3 (tf >= 2.16) does not read them reliably.
#   numpy<2  -> tf 2.15 and the pickled intermediates are numpy 1.x.
set -euo pipefail

ENV_NAME="${ENV_NAME:-synrbp}"
export MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
MM="${MM:-$HOME/.local/bin/micromamba}"

if [ ! -x "$MM" ]; then
  echo "== installing micromamba to $MM"
  mkdir -p "$(dirname "$MM")"
  curl -sL https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj -C /tmp bin/micromamba
  mv /tmp/bin/micromamba "$MM"
fi

# viennarna is on bioconda, not conda-forge.
"$MM" create -y -n "$ENV_NAME" -c conda-forge -c bioconda \
  "python=3.10" "numpy<2" pandas scipy openpyxl h5py viennarna octave

"$MM" run -n "$ENV_NAME" pip install -q "tensorflow==2.15.1"

echo "== versions =="
"$MM" run -n "$ENV_NAME" RNAfold --version
"$MM" run -n "$ENV_NAME" octave --version | head -1
"$MM" run -n "$ENV_NAME" python -c \
  'import tensorflow as tf, keras, numpy, pandas, scipy; print("tf", tf.__version__, "keras", keras.__version__, "numpy", numpy.__version__, "pandas", pandas.__version__, "scipy", scipy.__version__)'
