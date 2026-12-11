#!/usr/bin/env bash
# 第 37 轮返修（3a851ca0）：入库清单第 07 步（界面三处核对）单独重跑 3 遍，用清单那一遍的同一个 home。key 只进环境变量，不打印、不落盘。
# 用法：rerun07-f.sh <检出> <试验目录> <输出目录>
set -u
REPO="$1"; TRIAL="$2"; O="$3"
KEY="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'")"
[ -n "$KEY" ] || { echo "读不到网关 key" >&2; exit 3; }
[ -z "$(git -C "$REPO" status --porcelain)" ] || { echo "检出里有没提交的改动" >&2; exit 2; }
mkdir -p "$O"
echo "rerun start $(date +%T) repo $(git -C "$REPO" rev-parse --short=8 HEAD) Xvfb=$(pgrep -c -x Xvfb) load $(uptime | sed 's/.*load average: //')" > "$O/rerun-07.driver"
for n in 1 2 3; do
  d="$O/rerun-07-$n"; mkdir -p "$d"
  ( cd "$REPO" && env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DSH_LITELLM_API_KEY="$KEY" HIVEBOT_REPO="$REPO" \
    bash work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh "$TRIAL" "$TRIAL/home-fresh" "$d/shots" TEAM_TOOLS ) > "$d/07-ui-footprint.txt" 2>&1
  rc=$?
  echo "run $n: rc=$rc $(date +%T) $(grep -c '^注意' "$d/07-ui-footprint.txt") notes; $(grep -c ' OK: ' "$d/07-ui-footprint.txt") OK lines" >> "$O/rerun-07.driver"
done
echo "rerun end $(date +%T) Xvfb=$(pgrep -c -x Xvfb) load $(uptime | sed 's/.*load average: //')" >> "$O/rerun-07.driver"
cat "$O/rerun-07.driver"

