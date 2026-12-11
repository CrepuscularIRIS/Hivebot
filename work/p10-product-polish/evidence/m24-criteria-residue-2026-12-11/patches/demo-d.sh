#!/usr/bin/env bash
# 第 37 轮：只在最后的提交（61844b06，含 K-074 对走查脚本收尾的改动）上重跑演示 3 遍。key 只进环境变量，不打印、不落盘。
# 用法：demo-d.sh <检出> <演示运行目录> <输出目录>
set -u
REPO="$1"; DEMO="$2"; O="$3"
KEY="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'")"
[ -n "$KEY" ] || { echo "读不到网关 key" >&2; exit 3; }
mkdir -p "$O" "$DEMO"
DIRTY="$(git -C "$REPO" status --porcelain -- scripts work/p10-product-polish/evidence/m1-main-path-2026-12-09 docs/product/DEMO-SCRIPT.md)"
[ -z "$DIRTY" ] || { echo "检出里判据脚本有没提交的改动" >&2; exit 2; }
echo "被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD)；起跑时 Xvfb=$(pgrep -c -x Xvfb) 负载 $(uptime | sed 's/.*load average: //') $(date +%T)" > "$O/driver.out"
{ echo "demo start $(date +%T)"
  cd "$REPO" && env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DSH_LITELLM_API_KEY="$KEY" DEMO_CLONE_URL="$REPO" \
    bash scripts/demo/demo-run.sh "$DEMO" /tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage 3
  echo "demo rc=$? $(date +%T)"
} > "$O/demo.out" 2>&1
echo "演示跑完 Xvfb=$(pgrep -c -x Xvfb) 负载 $(uptime | sed 's/.*load average: //') $(date +%T)" >> "$O/driver.out"
tail -n 2 "$O/demo.out"
