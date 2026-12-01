#!/bin/sh
# Run scripts/vm_sync.sh at most once a day. launchd calls this hourly (scripts/tw.twmedia.vmsync.plist), so a sync
# missed while offline or asleep is retried the next hour, while network egress from the VM stays at one copy a day.
cd "$(dirname "$0")/.."
export PATH="$HOME/google-cloud-sdk/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
# launchd's PATH would give gcloud the system Python 3.9, which it no longer supports
[ -z "$CLOUDSDK_PYTHON" ] && [ -x "$HOME/miniconda3/bin/python3" ] && export CLOUDSDK_PYTHON="$HOME/miniconda3/bin/python3"
STAMP=data/logs/vm_sync.last
LOCK=data/logs/vm_sync.lock
mkdir -p data/logs
if [ -f "$STAMP" ] && [ $(( $(date +%s) - $(cat "$STAMP") )) -lt 72000 ]; then exit 0; fi  # synced in the last 20 h
if ! mkdir "$LOCK" 2>/dev/null; then
  pid=$(cat "$LOCK/pid" 2>/dev/null || true)
  if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
    exit 0
  fi
  rm -rf "$LOCK"
  mkdir "$LOCK" 2>/dev/null || exit 0
fi
echo $$ > "$LOCK/pid"
trap 'rm -rf "$LOCK"' EXIT
if scripts/vm_sync.sh >> data/logs/vm_sync.log 2>&1; then
  date +%s > "$STAMP"
  echo "$(date '+%F %T') ok" >> data/logs/vm_sync.log
else
  echo "$(date '+%F %T') failed, retrying next hour" >> data/logs/vm_sync.log
fi
