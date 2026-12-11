#!/usr/bin/env bash
WT=/tmp/bot-wt/r37-recheck
OUT=/tmp/r37-review/tests2
rm -rf "$OUT"; mkdir -p "$OUT" /tmp/r37-review/home /tmp/r37-review/tmp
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
s=$(date +%s.%N); bash scripts/tests/model_check_test.sh > "$OUT/model_check.out" 2>&1; rc=$?; e=$(date +%s.%N)
printf 'model_check_test.sh rc=%s secs=%s last=%s\n' "$rc" "$(echo "$e - $s" | bc | cut -c1-6)" "$(tail -n 2 "$OUT/model_check.out" | tr '\n' ' ')" >> "$OUT/summary.txt"
echo ALLDONE >> "$OUT/summary.txt"
