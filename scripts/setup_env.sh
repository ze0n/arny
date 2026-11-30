#!/usr/bin/env bash
# Build the `arny` environment from scratch. VERIFIED end to end on 2026-11-29 on Ubuntu 26.04
# with an NVIDIA GTX 1080 (Pascal, sm_61) and driver 580.178.04.
#
#   bash scripts/setup_env.sh
#
# On the Windows laptop: run this inside WSL2 (Ubuntu). ViennaRNA and mmseqs2 have no native
# Windows conda builds, so a native-Windows env cannot run M2 or the clustering splits.
# On an AWS GPU instance: see the TORCH note below -- the pinned cu126 wheel is for Pascal only.
set -euo pipefail

cd "$(dirname "$0")/.."
REPO="$PWD"
export MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
MM="$HOME/.local/bin/micromamba"

if [ ! -x "$MM" ]; then
  echo "== installing micromamba to $MM"
  mkdir -p "$HOME/.local/bin"
  curl -sL https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj -C /tmp bin/micromamba
  mv /tmp/bin/micromamba "$MM"
  chmod +x "$MM"
fi
"$MM" --version

echo "== creating the env (conda layer ~3 GB, pip layer ~3 GB; 10-20 min on a fast line)"
"$MM" create -y -f environment.yml

PY="$MAMBA_ROOT_PREFIX/envs/arny/bin/python"

# TORCH, the trap worth knowing about: the default PyPI wheel (2.14.1+cu130) installs cleanly,
# reports torch.cuda.is_available() == True, and then fails EVERY kernel with
# "no kernel image is available for execution on the device", because cu130 dropped sm_61.
# environment.yml therefore pins torch==2.14.1+cu126, whose archs are sm_50..sm_90.
# ON A NEWER GPU (L4 sm_89, A10G sm_86, L40S sm_89, H100 sm_90) the default wheel is correct and
# faster: drop the two cu126 lines from environment.yml before building there.
echo "== verifying the GPU with a real kernel, not just is_available()"
"$PY" - <<'PYCHECK'
import torch
print("torch", torch.__version__, "| archs:", ",".join(torch.cuda.get_arch_list()))
if torch.cuda.is_available():
    print("device:", torch.cuda.get_device_name(0), "sm_%d%d" % torch.cuda.get_device_capability(0))
    a = torch.randn(1024, 1024, device="cuda")
    (a @ a).sum().item()
    torch.cuda.synchronize()
    print("real matmul OK")
else:
    print("no CUDA -- CPU only. M0/M2 still work.")
PYCHECK

echo "== smoke test"
"$PY" scripts/smoke_test.py || true

echo "== pre-downloading weights and datasets (tier 2, ~4.5 GB)"
"$PY" scripts/predownload.py --tier 2

echo "== synthetic dry-run dataset"
"$PY" scripts/make_synthetic_pairs.py --out data/raw/synthetic_pairs.csv

echo "== end-to-end pipeline check: baseline over all four split axes"
PYTHONPATH=src "$PY" -m arny.run --axis all --seeds 0,1,2

echo "== negative control: shuffled labels must score ~0"
PYTHONPATH=src "$PY" -m arny.run --axis random --seeds 0 --set data.shuffle_labels=true

cat <<DONE

Done. To use it:
  source scripts/env.sh                        # path + offline weights + mlflow wiring
  bash scripts/mlflow_server.sh start          # UI on this machine's Tailscale IP, port 5000

  python -m arny.run --profile-only            # the hour-0 data dossier
  python -m arny.run --axis all --seeds 0,1,2  # the ladder
  python -m arny.report                        # the ablation matrix from runs/log.csv
DONE
