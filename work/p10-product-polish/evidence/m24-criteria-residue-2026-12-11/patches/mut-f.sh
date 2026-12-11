#!/usr/bin/env bash
# 第 37 轮返修（3a851ca0）上的变异和全量：六份变异脚本前后分开跑，然后跑全量 pytest
export PYTHONDONTWRITEBYTECODE=1
R=/tmp/bot-wt/r37f; O=/tmp/r37-run/mut-f; mkdir -p "$O"
cd "$R" || exit 2
[ -z "$(git status --porcelain)" ] || { echo "检出不干净"; exit 3; }
echo "被测 $(git rev-parse --short=8 HEAD)；起跑 $(date +%T) 负载 $(cut -d' ' -f1 /proc/loadavg)"
for s in r37f r37c r37b r37 reviewer-r37 mine-r37; do
  python3 /tmp/r37-run/mutate-$s.py "$R" "$O/mut-$s.txt" > "$O/mut-$s.log" 2>&1
  echo "$s rc=$? $(tail -n 1 "$O/mut-$s.log" | cut -c1-120) $(date +%T)"
done
python3 -m pytest -q -p no:cacheprovider scripts/tests > /tmp/r37-run/pytest-f.txt 2>&1
echo "pytest rc=$?" >> /tmp/r37-run/pytest-f.txt
tail -n 2 /tmp/r37-run/pytest-f.txt
git status --porcelain | wc -l

