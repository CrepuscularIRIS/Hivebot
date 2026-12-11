#!/usr/bin/env bash
WT=/tmp/bot-wt/r37-recheck
OUT=/tmp/r37-review/author-mut2
rm -rf "$OUT"; mkdir -p "$OUT" /tmp/r37-review/home /tmp/r37-review/tmp
cd "$WT" || exit 2
export HOME=/tmp/r37-review/home TMPDIR=/tmp/r37-review/tmp DBUS_SESSION_BUS_ADDRESS=unix:path=/tmp/r37-review/no-bus PYTHONDONTWRITEBYTECODE=1
P=work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/patches
for s in mutate-r37f mutate-r37 mutate-r37b mutate-r37c; do
  echo "=== $s start $(date +%H:%M:%S) ===" >> "$OUT/log.txt"
  python3 "$P/$s.py" "$WT" "$OUT/$s.txt" >> "$OUT/log.txt" 2>&1
  echo "=== $s rc=$? end $(date +%H:%M:%S) ===" >> "$OUT/log.txt"
done
echo AUTHORDONE >> "$OUT/log.txt"
