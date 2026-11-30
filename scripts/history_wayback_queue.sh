#!/bin/sh
# Every Wayback backfill this machine does, one outlet at a time, so web.archive.org gets at most one request a
# second from us (web.archive.org refuses cloud IPs, so the VM does the outlets' own sites).
#   nohup scripts/history_wayback_queue.sh >/dev/null 2>&1 &
# Resumable: progress lives in data/state.sqlite. web.archive.org answers in about 5-6 seconds a page, so targets
# are 100 political articles a month (30 for 中天快點TV, where only about 7% of pages are political).
cd "$(dirname "$0")/.." || exit 1
mkdir -p data/logs
run() {  # outlet first last per-month
  for pass in 1 2 3; do
    uv run twmedia history "$1" --first "$2" --last "$3" --per-month "$4" --wayback only >> "data/logs/history-$1-wb.log" 2>&1
    sleep 300
  done
}
run ctinews 2024-07 2025-12 100   # CTi's own site, 2024-07 to 2025-12
run udn 2015-01 2026-09 100       # United Daily News (its robots.txt excludes the pre-2015 paths)
run ftv 2012-01 2018-12 100       # FTV before its own site's archive
run mirror 2016-10 2026-05 100    # Mirror Media
run ctinews 2013-12 2024-06 30    # 中天快點TV
echo "$(date '+%F %T') history_wayback_queue.sh finished" >> data/logs/history-ctinews-wb.log
