# Source this, don't run it:   source scripts/env.sh
# Puts the repo's code on the path and points runs at the MLflow server if one is up.
_arny_repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
export PYTHONPATH="$_arny_repo/src${PYTHONPATH:+:$PYTHONPATH}"
export PATH="$MAMBA_ROOT_PREFIX/envs/arny/bin:$PATH"

# Weights are snapshotted under data/models, so nothing needs the network. Comment this out if
# you deliberately want to pull a new model.
export HF_HUB_OFFLINE=1

# If the tracking server is running, log through it: the UI then updates live and only one
# process writes the SQLite file. Otherwise runs fall back to the local DB, which still works.
_arny_ts_ip="$(tailscale ip -4 2>/dev/null | head -1)"
for _arny_host in "${_arny_ts_ip:-}" 127.0.0.1; do
  [ -z "$_arny_host" ] && continue
  if curl -fs --max-time 1 "http://$_arny_host:5000/health" >/dev/null 2>&1; then
    export MLFLOW_TRACKING_URI="http://$_arny_host:5000"
    break
  fi
done

if [ -n "${MLFLOW_TRACKING_URI:-}" ]; then
  echo "arny env ready | mlflow -> $MLFLOW_TRACKING_URI"
else
  echo "arny env ready | mlflow server not running (bash scripts/mlflow_server.sh start)"
fi
unset _arny_repo _arny_ts_ip _arny_host
