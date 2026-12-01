#!/usr/bin/env bash
# JupyterLab, reachable over Tailscale only.
#
#   bash scripts/jupyter_server.sh start|stop|status|url|token
#
# Same shape as scripts/mlflow_server.sh, with one difference that matters:
#
#   MLflow serves a read-mostly dashboard and runs with no auth at all. A Jupyter server is
#   REMOTE ARBITRARY CODE EXECUTION as this user -- it can read every key on the box and push to
#   every repo this account can reach. So two controls, and neither is optional:
#
#     1. it binds to the Tailscale IP, never 0.0.0.0, so the venue LAN and hotel wifi cannot see
#        the port at all;
#     2. token auth stays ON. Do not add --IdentityProvider.token='' to "make it easier" -- on a
#        conference network that is a root shell with a URL.
#
# The token is generated once into ~/.config/arny/jupyter-token (0600, outside the repo so it can
# never be committed) and reused, so the URL stays stable across restarts and reboots.
set -euo pipefail

cd "$(dirname "$0")/.."
REPO="$PWD"
PORT="${JUPYTER_PORT:-8888}"
PIDFILE="$REPO/runs/logs/jupyter.pid"
LOGFILE="$REPO/runs/logs/jupyter-server.log"
JUPYTER="${JUPYTER_BIN:-$HOME/micromamba/envs/arny/bin/jupyter}"
PYBIN="${PYTHON_BIN:-$HOME/micromamba/envs/arny/bin/python}"
TOKEN_FILE="${JUPYTER_TOKEN_FILE:-$HOME/.config/arny/jupyter-token}"
mkdir -p "$REPO/runs/logs" "$(dirname "$TOKEN_FILE")"

ts_ip() { tailscale ip -4 2>/dev/null | head -1; }
ts_name() {
  tailscale status --json 2>/dev/null \
    | grep -m1 '"DNSName"' | sed 's/.*: *"//; s/\.",*$//; s/",*$//'
}

# Generate the token to a temp file FIRST and only move it into place once it is known good.
# Writing straight to $TOKEN_FILE means a failing generator leaves an EMPTY file behind, and an
# empty JUPYTER_TOKEN does not mean "no token" to Jupyter -- it means AUTH DISABLED. That happened
# on the first run of this script: `python` was not on PATH (the env is not sourced here), the
# redirect had already truncated the file, and the server came up wide open on the tailnet.
ensure_token() {
  if [ ! -s "$TOKEN_FILE" ]; then
    local tmp
    tmp="$(mktemp "${TOKEN_FILE}.XXXXXX")"
    chmod 600 "$tmp"
    if   [ -x "$PYBIN" ]; then "$PYBIN" -c 'import secrets; print(secrets.token_urlsafe(32))' > "$tmp"
    elif command -v openssl >/dev/null 2>&1; then openssl rand -base64 32 | tr -d '/+=' > "$tmp"
    else head -c 32 /dev/urandom | base64 | tr -d '/+=' > "$tmp"
    fi
    if [ "$(wc -c < "$tmp")" -lt 24 ]; then
      rm -f "$tmp"
      echo "FATAL: could not generate a token (tried $PYBIN, openssl, /dev/urandom)." >&2
      echo "       Refusing to start: an empty token means Jupyter runs with NO AUTH." >&2
      return 1
    fi
    mv "$tmp" "$TOKEN_FILE"
    chmod 600 "$TOKEN_FILE"
    echo "generated a new token in $TOKEN_FILE" >&2
  fi
  cat "$TOKEN_FILE"
}

case "${1:-start}" in
  start)
    IP="$(ts_ip)"
    if [ -z "$IP" ]; then
      echo "tailscale has no IPv4 address (is it up?). Binding to 127.0.0.1 instead:" >&2
      echo "  the server will be reachable ONLY from this machine." >&2
      IP=127.0.0.1
    fi
    NAME="$(ts_name)"
    TOKEN="$(ensure_token)" || exit 1
    if [ "${#TOKEN}" -lt 24 ]; then
      echo "FATAL: token is ${#TOKEN} chars. Refusing to start without real auth." >&2
      echo "       Delete $TOKEN_FILE and try again." >&2
      exit 1
    fi

    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      echo "already running (pid $(cat "$PIDFILE"))"
      echo "  http://$IP:$PORT/lab?token=$TOKEN"
      exit 0
    fi

    # Hand the kernels the project environment. Without this the server inherits a bare login
    # env: no PYTHONPATH, so `import arny` fails in any cell that did not add src/ to sys.path
    # itself; no MLFLOW_TRACKING_URI, so notebook runs log to a second sqlite file instead of the
    # server and quietly do not appear in the dashboard; no HF_HUB_OFFLINE, so an embedding block
    # tries the network. Kernels and Lab terminals inherit this process's environment, so sourcing
    # it here is what makes the notebooks work the same way the CLI does.
    # shellcheck source=scripts/env.sh
    source "$REPO/scripts/env.sh" >/dev/null 2>&1 || true

    # root_dir is the repo, so notebooks/, src/ and runs/ are all browsable in one tree.
    # allow_remote_access is required once the bind address is not loopback.
    nohup setsid env JUPYTER_TOKEN="$TOKEN" "$JUPYTER" lab \
      --no-browser \
      --ServerApp.ip="$IP" \
      --ServerApp.port="$PORT" \
      --ServerApp.port_retries=0 \
      --ServerApp.root_dir="$REPO" \
      --ServerApp.open_browser=False \
      --ServerApp.allow_remote_access=True \
      --ServerApp.terminals_enabled=True \
      > "$LOGFILE" 2>&1 < /dev/null &
    echo $! > "$PIDFILE"

    for _ in $(seq 1 40); do
      if curl -fs --max-time 2 -o /dev/null "http://$IP:$PORT/api?token=$TOKEN"; then
        echo "up:  http://$IP:$PORT/lab?token=$TOKEN"
        [ -n "$NAME" ] && echo "     http://$NAME:$PORT/lab?token=$TOKEN   (Tailscale MagicDNS)"
        echo
        echo "Open notebooks/01-explore.ipynb and pick the 'python3' kernel -- it is the arny env,"
        echo "so arny, torch, catboost and ViennaRNA are all already importable."
        exit 0
      fi
      sleep 1
    done
    echo "did not come up in 40s; see $LOGFILE" >&2
    tail -25 "$LOGFILE" >&2
    exit 1
    ;;
  stop)
    # kill by pidfile and process GROUP, never pkill -f jupyter: that pattern matches the
    # invoking shell's own command line too, and has killed this session before.
    if [ -f "$PIDFILE" ]; then
      PGID="$(ps -o pgid= -p "$(cat "$PIDFILE")" 2>/dev/null | tr -d ' ' || true)"
      [ -n "$PGID" ] && kill -TERM "-$PGID" 2>/dev/null || true
      rm -f "$PIDFILE"
      echo "stopped"
    else
      echo "no pidfile; nothing to stop"
    fi
    ;;
  status)
    IP="$(ts_ip)"; [ -z "$IP" ] && IP=127.0.0.1
    TOKEN="$(cat "$TOKEN_FILE" 2>/dev/null || true)"
    if [ -n "$TOKEN" ] && curl -fs --max-time 2 -o /dev/null "http://$IP:$PORT/api?token=$TOKEN"; then
      echo "healthy at http://$IP:$PORT/lab?token=$TOKEN"
    else
      echo "not responding at http://$IP:$PORT"
    fi
    ;;
  url)
    IP="$(ts_ip)"; [ -z "$IP" ] && IP=127.0.0.1
    echo "http://$IP:$PORT/lab?token=$(cat "$TOKEN_FILE" 2>/dev/null || echo NO_TOKEN_YET)"
    ;;
  token)
    ensure_token
    ;;
  *)
    echo "usage: $0 start|stop|status|url|token" >&2
    exit 2
    ;;
esac
