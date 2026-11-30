#!/usr/bin/env bash
# Suspend (or power off) this machine and have it wake ITSELF at a given local time.
#
#   sudo scripts/sleep_until.sh "2026-12-02 07:00"            # S3 suspend, wake at 07:00
#   sudo scripts/sleep_until.sh "2026-12-02 07:00" off        # full power off, firmware wake
#   sudo scripts/sleep_until.sh --test                        # 60-second suspend, proves it works
#   sudo scripts/sleep_until.sh --status                      # is an alarm armed?
#   sudo scripts/sleep_until.sh --cancel                      # disarm
#
# Why a script and not just `rtcwake`: the two ways this silently fails at 07:00 are a wake time
# accidentally in the past (rtcwake happily suspends forever) and an RTC the kernel armed but the
# firmware ignored. This verifies both BEFORE it lets the machine go down.
set -euo pipefail

RTC=/sys/class/rtc/rtc0/wakealarm
MODE_DEFAULT=mem

die() { echo "ERROR: $*" >&2; exit 1; }

[[ $EUID -eq 0 ]] || die "run with sudo -- arming the RTC and suspending both need root"
[[ -e $RTC ]] || die "no $RTC: this kernel/board exposes no RTC wake alarm"
command -v rtcwake >/dev/null || die "rtcwake missing: apt install util-linux"

# --at <time>: do not suspend now, suspend THEN. Handed to a transient systemd timer so closing
# the terminal (or losing the ssh session) does not cancel the test.
if [[ ${1:-} == --at ]]; then
  [[ $# -ge 3 ]] || die 'usage: --at "<down time>" "<wake time>" [mode]'
  at=$(date -d "$2" +%s) || die "cannot parse down time '$2'"
  wake=$(date -d "$3" +%s) || die "cannot parse wake time '$3'"
  (( at > $(date +%s) + 30 )) || die "down time must be at least 30s from now"
  (( wake > at + 120 ))       || die "wake time must be >2min after the down time"
  shift 2
  unit="sleeptest-$(date -d "@$at" +%H%M)"
  echo "scheduling: suspend at $(date -d "@$at" '+%H:%M:%S'), wake at $(date -d "@$wake" '+%H:%M:%S')"
  systemd-run --unit="$unit" --collect \
    --on-calendar="$(date -d "@$at" '+%Y-%m-%d %H:%M:%S')" \
    --setenv=PATH=/usr/sbin:/usr/bin:/sbin:/bin \
    "$(readlink -f "$0")" "$@" >/dev/null
  echo "armed as $unit.timer"
  systemctl list-timers "$unit.timer" --no-pager | sed -n '1,2p'
  echo
  echo "watch it:   journalctl -fu $unit"
  echo "cancel it:  sudo systemctl stop $unit.timer"
  exit 0
fi

case "${1:-}" in
  --status)
    a=$(cat "$RTC")
    if [[ -z $a || $a == 0 ]]; then echo "no wake alarm armed"; else
      echo "armed for: $(date -d "@$a")   (in $(( (a - $(date +%s)) / 60 )) min)"; fi
    grep -E 'alrm_(time|date)|alarm_IRQ' /proc/driver/rtc
    exit 0 ;;
  --cancel)
    rtcwake -m disable >/dev/null 2>&1 || true
    echo 0 > "$RTC" 2>/dev/null || true
    echo "alarm disarmed"; exit 0 ;;
  --test)
    echo "Suspending for 60 seconds. If the machine does NOT come back on its own,"
    echo "S3+RTC does not work here -- hold the power button and use the BIOS route instead."
    echo "Reconnect with: ssh ubu-r7   (Tailscale reattaches by itself)"
    sleep 2
    t0=$(date +%s)
    rtcwake -m mem -u -s 60 || die "rtcwake refused to suspend"
    echo "RESUMED after $(( $(date +%s) - t0 ))s  -- S3 + RTC wake WORKS on this box."
    nvidia-smi --query-gpu=name,memory.used --format=csv,noheader || echo "!! GPU did not come back"
    exit 0 ;;
  "" ) die "give a wake time, e.g. \"2026-12-02 07:00\"  (or --test / --status / --cancel)" ;;
esac

WHEN="$1"; MODE="${2:-$MODE_DEFAULT}"
[[ $MODE == mem || $MODE == off ]] || die "mode must be mem|off, got '$MODE'"
# disk/hibernate is out twice over on this machine: 8G swap vs 45G RAM, and Secure Boot lockdown
# is in 'integrity' mode, which blocks hibernation outright ("Lockdown: hibernation is restricted").

target=$(date -d "$WHEN" +%s) || die "cannot parse time '$WHEN'"
now=$(date +%s); delta=$(( target - now ))

(( delta > 120 )) || die "target is $(( delta ))s away -- in the past or too soon. Nothing done."
(( delta < 7 * 86400 )) || die "target is $(( delta / 86400 )) days away; refusing. Nothing done."

if [[ $MODE == disk ]]; then
  swap=$(awk '/SwapTotal/{print $2}' /proc/meminfo); ram=$(awk '/MemTotal/{print $2}' /proc/meminfo)
  (( swap >= ram )) || die "hibernate needs swap >= RAM (have $((swap/1048576))G swap vs $((ram/1048576))G RAM)"
fi

echo "now:    $(date)"
echo "wake:   $(date -d "@$target")"
echo "sleep:  $(( delta / 3600 ))h $(( delta % 3600 / 60 ))m   mode=$MODE"

# Arm without sleeping first, and read it back off the hardware. If the firmware silently drops
# the alarm, this is where we find out -- while the machine is still awake and reachable.
rtcwake -m no -u -t "$target" >/dev/null
armed=$(cat "$RTC")
[[ -n $armed && $armed != 0 ]] || die "firmware did not accept the alarm. Nothing suspended."
drift=$(( armed > target ? armed - target : target - armed ))
(( drift <= 60 )) || die "hardware armed $(date -d "@$armed") -- $drift s off target. Clock mismatch; aborting."
echo "verified: RTC holds $(date -d "@$armed")"
grep -E 'alrm_(time|date)|alarm_IRQ' /proc/driver/rtc | sed 's/^/  /'

if [[ $MODE == off ]]; then
  echo
  echo "NOTE: waking from a full power-off depends on this board's firmware."
  echo "      On an Alienware Aurora R7, BIOS -> Power Management must have"
  echo "      'Deep Sleep Control' DISABLED, or S5 drops the RTC alarm and it never wakes."
  echo "      Untested here. If you have not tested it, use mode 'mem' instead."
fi

echo
echo "going down in 10s -- Ctrl-C to abort (the alarm stays armed; run --cancel to clear it)"
sleep 10
t0=$(date +%s)
# The alarm is armed and verified above; hand the SUSPEND ITSELF to systemd rather than letting
# rtcwake write /sys/power/state. This box runs the NVIDIA driver with
# NVreg_PreserveVideoMemoryAllocations=1, and nv_pmops_suspend then returns -EIO unless
# nvidia-suspend.service has first written "suspend" to /proc/driver/nvidia/suspend. That service
# is WantedBy=systemd-suspend.service, so systemd is the only thing that triggers it --
# `rtcwake -m mem` bypasses it and fails 100% of the time. Verified failing 2026-11-30 12:15:30:
#   NVRM: ... System Power Management attempted without driver procfs suspend interface
#   nvidia 0000:01:00.0: PM: pci_pm_suspend(): nv_pmops_suspend [nvidia] returns -5
case "$MODE" in
  mem)
    systemctl suspend
    # systemctl suspend returns immediately. Give the kernel 20s to either go down or complain;
    # if a device refuses, say so NOW rather than idling until the wake time.
    sleep 20
    if journalctl -k --since "@$t0" --no-pager | grep -q 'Some devices failed to suspend'; then
      journalctl -k --since "@$t0" --no-pager | grep -iE 'failed to suspend|returns -5' | head -6
      rtcwake -m disable >/dev/null 2>&1 || true
      die "a device refused to suspend (above). Machine is still up; alarm disarmed."
    fi
    ;;
  off)
    echo "powering off; firmware must honour the RTC alarm to come back"
    systemctl poweroff
    exit 0
    ;;
  *) die "mode $MODE unsupported on this box" ;;
esac
# Wall clock, not `sleep $delta`: nanosleep is monotonic and monotonic time stops in S3.
while (( $(date +%s) < target + 5 )); do sleep 5; done
slept=$(( $(date +%s) - t0 ))
echo "RESUMED at $(date) after ${slept}s asleep (asked for $delta s)"
if (( slept < delta - 120 )); then
  echo "!! woke EARLY -- something other than the RTC alarm resumed it (USB/network/power button?)"
fi
nvidia-smi --query-gpu=name,memory.used,temperature.gpu --format=csv,noheader \
  || echo "!! GPU did NOT come back after resume -- do not rely on suspend before the hackathon"
curl -s -o /dev/null -w "mlflow /health -> %{http_code}\n" --max-time 10 \
  "http://$(tailscale ip -4 2>/dev/null | head -1):5000/health" || true
