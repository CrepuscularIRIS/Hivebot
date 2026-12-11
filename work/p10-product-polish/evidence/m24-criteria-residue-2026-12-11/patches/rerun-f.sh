#!/usr/bin/env bash
# 第 37 轮返修（3a851ca0）上的重跑：新一批变异（16 项）→ 清单第 07 步 3 遍 → 20 单元
export PYTHONDONTWRITEBYTECODE=1
R=/tmp/bot-wt/r37f; O=/tmp/r37-run/mut-f; A=/tmp/bot-r37-accept
cd "$R" || exit 2
[ -z "$(git status --porcelain)" ] || { echo "检出不干净"; exit 3; }
python3 /tmp/r37-run/mutate-r37f.py "$R" "$O/mut-r37f.txt" > "$O/mut-r37f.log" 2>&1
echo "r37f(16) rc=$? $(tail -n 1 "$O/mut-r37f.log" | cut -c1-100) $(date +%T)"
bash /tmp/r37-run/rerun07-f.sh "$R" "$A/trial" "$A/rerun-f" 2>&1 | tail -n 5
bash /tmp/r37-run/soak-f.sh "$R" /tmp/bot-r37-soak-f /tmp/r37-run/soak-f 2>&1 | tail -n 6

