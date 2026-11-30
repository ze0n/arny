#!/usr/bin/env bash
# MLflow tracking server, reachable over Tailscale only.
#
#   bash scripts/mlflow_server.sh start|stop|status|url
#
# Binds to this machine's Tailscale IP, so nothing on the venue LAN or hotel wifi can reach it;
# only devices on your tailnet can. MLflow 3.x also blocks unknown Host headers as a DNS-rebinding
# defence, and Tailscale's 100.64/10 CGNAT range is NOT in its default private-IP allowlist --
# hence the explicit --allowed-hosts. Without it the UI loads and every API call 403s.
set -euo pipefail

cd "$(dirname "$0")/.."
REPO="$PWD"
PORT="${MLFLOW_PORT:-5000}"
PIDFILE="$REPO/runs/logs/mlflow.pid"
LOGFILE="$REPO/runs/logs/mlflow-server.log"
MLFLOW="${MLFLOW_BIN:-$HOME/micromamba/envs/arny/bin/mlflow}"
mkdir -p "$REPO/runs/logs"

ts_ip() { tailscale ip -4 2>/dev/null | head -1; }
ts_name() {
  tailscale status --json 2>/dev/null \
    | grep -m1 '"DNSName"' | sed 's/.*: *"//; s/\.",*$//; s/",*$//'
}

case "${1:-start}" in
  start)
    IP="$(ts_ip)"
    if [ -z "$IP" ]; then
      echo "tailscale has no IPv4 address (is it up?). Falling back to 127.0.0.1" >&2
      IP=127.0.0.1
    fi
    NAME="$(ts_name)"
    SHORT="${NAME%%.*}"
    ALLOWED="$IP:$PORT,$IP,localhost:$PORT,127.0.0.1:$PORT"
    [ -n "$NAME" ] && ALLOWED="$ALLOWED,$NAME:$PORT,$NAME,$SHORT:$PORT,$SHORT"
    ORIGINS="http://$IP:$PORT"
    [ -n "$NAME" ] && ORIGINS="$ORIGINS,http://$NAME:$PORT"

    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      echo "already running (pid $(cat "$PIDFILE")) -> http://$IP:$PORT"
      exit 0
    fi

    nohup setsid "$MLFLOW" server \
      --backend-store-uri "sqlite:///$REPO/runs/mlflow.db" \
      --default-artifact-root "$REPO/runs/mlartifacts" \
      --host "$IP" --port "$PORT" \
      --allowed-hosts "$ALLOWED" \
      --cors-allowed-origins "$ORIGINS" \
      > "$LOGFILE" 2>&1 < /dev/null &
    echo $! > "$PIDFILE"

    for _ in $(seq 1 40); do
      if curl -fs --max-time 2 "http://$IP:$PORT/health" >/dev/null 2>&1; then
        echo "up: http://$IP:$PORT"
        [ -n "$NAME" ] && echo "     http://$NAME:$PORT   (Tailscale MagicDNS)"
        exit 0
      fi
      sleep 1
    done
    echo "did not become healthy in 40s; see $LOGFILE" >&2
    tail -20 "$LOGFILE" >&2
    exit 1
    ;;
  stop)
    # kill by pidfile, never by pkill -f mlflow: that pattern matches the invoking shell too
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
    IP="$(ts_ip)"
    if curl -fs --max-time 2 "http://$IP:$PORT/health" >/dev/null 2>&1; then
      echo "healthy at http://$IP:$PORT"
    else
      echo "not responding at http://$IP:$PORT"
    fi
    ;;
  url)
    echo "http://$(ts_ip):$PORT"
    ;;
  *)
    echo "usage: $0 start|stop|status|url" >&2
    exit 2
    ;;
esac
