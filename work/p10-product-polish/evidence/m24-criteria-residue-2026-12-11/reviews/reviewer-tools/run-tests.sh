#!/usr/bin/env bash
# 审查用：在只读检出 /tmp/bot-wt/r37-review 上跑指定的几个测试文件（隔离 HOME / TMPDIR），每个文件单独记退出码和用时。
WT=/tmp/bot-wt/r37-review
OUT=/tmp/r37-review/tests
mkdir -p "$OUT" /tmp/r37-review/home /tmp/r37-review/tmp
cd "$WT" || exit 2
export HOME=/tmp/r37-review/home TMPDIR=/tmp/r37-review/tmp DBUS_SESSION_BUS_ADDRESS=unix:path=/tmp/r37-review/no-bus
git -C "$WT" rev-parse --short HEAD > "$OUT/head.txt"
for f in "$@"; do
  s=$(date +%s.%N)
  timeout 900 python3 -m pytest -q -p no:cacheprovider "scripts/tests/$f.py" > "$OUT/$f.out" 2>&1
  rc=$?
  e=$(date +%s.%N)
  printf '%s rc=%s secs=%s last=%s\n' "$f" "$rc" "$(echo "$e - $s" | bc | cut -c1-6)" "$(tail -n 1 "$OUT/$f.out")" >> "$OUT/summary.txt"
done
echo ALLDONE >> "$OUT/summary.txt"
