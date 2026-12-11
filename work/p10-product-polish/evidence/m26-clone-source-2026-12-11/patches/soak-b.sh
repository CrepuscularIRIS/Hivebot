#!/usr/bin/env bash
# 第 38 轮（K-078 修了 soak-20.sh 的引擎计数，engine-pids.sh 加了按 home 认）：20 单元在提交 B 上重跑一遍。key 只进环境变量，不打印、不落盘。
# 用法：soak-b.sh <检出> <soak 试验目录> <输出目录>
set -u
REPO="$1"; SOAK="$2"; O="$3"
KEY="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'")"
[ -n "$KEY" ] || { echo "读不到网关 key" >&2; exit 3; }
[ -z "$(git -C "$REPO" status --porcelain)" ] || { echo "检出里有没提交的改动" >&2; exit 2; }
mkdir -p "$O" "$SOAK"
echo "被测提交 $(git -C "$REPO" rev-parse --short=8 HEAD)；起跑时 Xvfb=$(pgrep -c -x Xvfb) 负载 $(uptime | sed 's/.*load average: //') $(date +%T)" > "$O/driver.out"
ln -sfn /tmp/bot-demo-047/squashfs-root "$SOAK/squashfs-root"
{ echo "soak start $(date +%T)"
  env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DSH_LITELLM_API_KEY="$KEY" HIVEBOT_REPO="$REPO" \
    bash "$REPO/work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh" "$SOAK"
  echo "soak rc=$? $(date +%T)"
} > "$O/soak.out" 2>&1
echo "soak 跑完 Xvfb=$(pgrep -c -x Xvfb) 负载 $(uptime | sed 's/.*load average: //') $(date +%T)" >> "$O/driver.out"
cat "$O/driver.out"; tail -n 3 "$O/soak.out"
