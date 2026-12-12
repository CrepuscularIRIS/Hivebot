#!/usr/bin/env bash
# 第 39 轮：在合并后的主线（1f3f874c）的干净检出上把演示 3 遍重跑（演示脚本最后一次改是 bbcce844，之后只单遍跑过）。
# 两遍：public = 用默认的 clone 地址（公开仓库，当时的主干就是被测提交）；local = DEMO_CLONE_URL 指向被测检出（测的肯定是这个提交）。
# key 只进环境变量，不打印、不落盘。用法：demo39.sh <检出> <演示运行目录> <输出目录> <public|local>
set -u
REPO="$1"; DEMO="$2"; O="$3"; WHICH="$4"
APP=/tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage
KEY="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'")"
[ -n "$KEY" ] || { echo "读不到网关 key" >&2; exit 3; }
mkdir -p "$O" "$DEMO"
[ -z "$(git -C "$REPO" status --porcelain)" ] || { echo "检出里有没提交的改动" >&2; exit 2; }
echo "被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD)；clone：$WHICH；起跑时 Xvfb=$(pgrep -c -x Xvfb) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" > "$O/driver.out"
echo "demo start $(date +%T)" > "$O/demo.out"
if [ "$WHICH" = local ]; then
  ( cd "$REPO" && env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DEMO_CLONE_URL="$REPO" DSH_LITELLM_API_KEY="$KEY" bash scripts/demo/demo-run.sh "$DEMO" "$APP" 3 ) >> "$O/demo.out" 2>&1
else
  ( cd "$REPO" && env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR -u DEMO_CLONE_URL DSH_LITELLM_API_KEY="$KEY" bash scripts/demo/demo-run.sh "$DEMO" "$APP" 3 ) >> "$O/demo.out" 2>&1
fi
echo "demo rc=$? $(date +%T)" >> "$O/demo.out"
echo "演示跑完 Xvfb=$(pgrep -c -x Xvfb) 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)" >> "$O/driver.out"
tail -n 2 "$O/demo.out"
