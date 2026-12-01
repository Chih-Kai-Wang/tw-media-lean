#!/bin/sh
# Pull the historical backfill from the cloud VM into this machine's data/.
# The VM runs `twmedia history --wayback skip` as a systemd service. Its name, zone, project and gcloud
# configuration come from .env (TWM_VM_NAME, TWM_VM_ZONE, TWM_GCP_PROJECT, TWM_GCLOUD_CONFIG).
# Its hist_* files and history tables are merged into ours: records are united by id, file by file, and table
# rows are added or raised, never deleted, so samples taken only on this machine (e.g. hist_ctinews, or a
# month re-sampled here) survive a sync.
# Parts that run here instead are left untouched: Wayback (hist_*_wb) and outlets that refuse cloud IPs
# (LOCAL; Liberty Times answers 403 to data-centre addresses).
#   scripts/vm_sync.sh
set -e
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
G="gcloud --configuration=$TWM_GCLOUD_CONFIG"
VM="$TWM_VM_NAME --zone=$TWM_VM_ZONE --project=$TWM_GCP_PROJECT --quiet"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
LOCAL="'hist_ltn'"
SSH_FLAGS="--ssh-flag=-oServerAliveInterval=30 --ssh-flag=-oServerAliveCountMax=3 --ssh-flag=-oConnectTimeout=20"
SCP_FLAGS="--scp-flag=-oServerAliveInterval=30 --scp-flag=-oServerAliveCountMax=3 --scp-flag=-oConnectTimeout=20"

$G compute ssh $VM $SSH_FLAGS --command='cd tw-media-lean && rm -f /tmp/hist.tgz /tmp/hist.sqlite /tmp/hist.files &&
  for i in 1 2 3 4 5; do sqlite3 -cmd ".timeout 60000" data/state.sqlite ".backup /tmp/hist.sqlite" && break; sleep 30; done &&
  [ -s /tmp/hist.sqlite ] &&
  touch /tmp/last_sync.pending &&
  { echo /tmp/hist.sqlite > /tmp/hist.files;
    if [ -f /tmp/last_sync.ts ]; then
      find data/raw/hist_* data/cache -type f -newer /tmp/last_sync.ts >> /tmp/hist.files 2>/dev/null || true;
    else
      find data/raw/hist_* data/cache -type f >> /tmp/hist.files 2>/dev/null || true;
    fi;
  } &&
  tar -czf /tmp/hist.tgz -T /tmp/hist.files 2>/dev/null && ls -lh /tmp/hist.tgz'
$G compute scp $SCP_FLAGS "$TWM_VM_NAME:/tmp/hist.tgz" "$TMP/" --zone="$TWM_VM_ZONE" --project="$TWM_GCP_PROJECT" --quiet
$G compute ssh $VM $SSH_FLAGS --command='mv -f /tmp/last_sync.pending /tmp/last_sync.ts 2>/dev/null || true'
tar -xzf "$TMP/hist.tgz" -C "$TMP"
mkdir -p data/raw data/cache
for d in "$TMP"/data/raw/hist_*; do [ -d "$d" ] || continue; case "$d" in *_wb|*/hist_ltn) ;; *)
  python3 - "$d" "data/raw/$(basename "$d")" <<'PY'
import json, os, sys
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for name in os.listdir(src):
    a, b = os.path.join(src, name), os.path.join(dst, name)
    vm = open(a, encoding="utf-8").read().splitlines(keepends=True)
    if not os.path.exists(b):
        open(b, "w", encoding="utf-8").writelines(vm)
        continue
    have = {json.loads(l).get("id") for l in open(b, encoding="utf-8") if l.strip()}
    new = [l for l in vm if l.strip() and json.loads(l).get("id") not in have]
    if new:
        with open(b, "a", encoding="utf-8") as f:
            f.writelines(l if l.endswith("\n") else l + "\n" for l in new)
PY
  ;; esac; done
cp -R "$TMP"/data/cache/. data/cache/ 2>/dev/null || true
sqlite3 -cmd ".timeout 300000" data/state.sqlite "
  ATTACH '$TMP/tmp/hist.sqlite' AS vm;
  CREATE TABLE IF NOT EXISTS history_progress (source TEXT, month TEXT, political INT, attempts INT, PRIMARY KEY (source, month));
  CREATE TABLE IF NOT EXISTS history_anchor (source TEXT, stream INT, day TEXT, id INT);
  -- without this index the NOT EXISTS below scans the whole table per row: at 600k anchors a merge ran for hours
  -- and held the write lock, so every collector writing to state.sqlite failed (2026-11-29)
  CREATE INDEX IF NOT EXISTS history_anchor_key ON history_anchor (source, stream, day, id);
  BEGIN;
  INSERT OR IGNORE INTO seen SELECT * FROM vm.seen WHERE source LIKE 'hist_%' AND source NOT LIKE '%\_wb' ESCAPE '\' AND source NOT IN ($LOCAL);
  INSERT INTO history_progress SELECT * FROM vm.history_progress WHERE source NOT LIKE '%\_wb' ESCAPE '\' AND source NOT IN ($LOCAL) AND true
    ON CONFLICT(source, month) DO UPDATE SET political = max(political, excluded.political), attempts = max(attempts, excluded.attempts);
  INSERT INTO history_anchor SELECT * FROM vm.history_anchor v WHERE source NOT LIKE '%\_wb' ESCAPE '\' AND source NOT IN ($LOCAL)
    AND NOT EXISTS (SELECT 1 FROM history_anchor a WHERE a.source = v.source AND a.stream = v.stream AND a.day = v.day AND a.id = v.id);
  COMMIT;
  SELECT 'political articles so far: ' || SUM(political) FROM history_progress;"
rm -rf "$TMP"
