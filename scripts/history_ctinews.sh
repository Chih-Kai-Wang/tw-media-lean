#!/bin/sh
# CTi (中天) history before 2026, from the Wayback Machine, on this machine (web.archive.org refuses cloud IPs).
#   nohup scripts/history_ctinews.sh >/dev/null 2>&1 &
# Resumable: progress lives in data/state.sqlite. One process at a time, so web.archive.org gets at most one
# request a second from us. Phase 1 is ctinews.com (2024-07 to 2025-12, 100 articles a month); phase 2 is
# 中天快點TV (gotv.ctitv.com.tw, 2013-12 to 2024-06), where only about 7% of archived articles are political,
# so it is sampled at 30 a month (at most 240 pages a month). web.archive.org answers in about 5-6 seconds a
# page, so larger samples would take days.
cd "$(dirname "$0")/.." || exit 1
mkdir -p data/logs
LOG=data/logs/history-ctinews-wb.log
for pass in 1 2 3 4; do
  uv run twmedia history ctinews --first 2024-07 --last 2025-12 --per-month 100 --wayback only >> "$LOG" 2>&1
  sleep 600
done
for pass in 1 2 3 4; do
  uv run twmedia history ctinews --first 2013-12 --last 2024-06 --per-month 30 --wayback only >> "$LOG" 2>&1
  sleep 600
done
echo "$(date '+%F %T') history_ctinews.sh finished" >> "$LOG"
