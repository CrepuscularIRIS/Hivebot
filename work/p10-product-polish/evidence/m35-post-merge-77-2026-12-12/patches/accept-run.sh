#!/usr/bin/env bash
# 在干净的检出上跑入库的验收清单（m15-wait-window-2026-12-09/scripts/accept.sh）。用法：accept-run.sh <检出> <工作目录>
# key 只进环境变量，不打印、不落盘。跑完数 Xvfb（K-058 修好之后应该是 0）。
# 第 11、12 步从哪里 clone（第 38 轮，K-075）：不设 ACCEPT_CLONE_URL 就是这个检出——合并前跑，测到的才是被测的提交；
# 合并之后要按新人走的路测公开仓库：ACCEPT_CLONE_URL=https://github.com/CrepuscularIRIS/Hivebot bash accept-run.sh …
set -u
REPO="$1"; R="$2"
KEY="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'")"
[ -n "$KEY" ] || { echo "读不到网关 key（app/ui/.env 的 LITELLM_MASTER_KEY）" >&2; exit 3; }
cd "$REPO" || exit 2
[ -z "$(git status --porcelain)" ] || { echo "检出不干净：" >&2; git status --short | head >&2; exit 2; }
[ ! -e "$R/summary.txt" ] || { echo "$R 里已经有跑过的记录，换一个目录" >&2; exit 2; }
mkdir -p "$R"
[ -n "${ACCEPT_CLONE_URL:-}" ] && export ACCEPT_CLONE_URL
echo "起跑时 Xvfb=$(pgrep -c -x Xvfb) 负载 $(uptime | sed 's/.*load average: //') $(date +%T)" > "$R/driver.out"
{ echo "accept start $(date +%T)"
  env DSH_LITELLM_API_KEY="$KEY" HIVEBOT_REPO="$REPO" ACCEPT_APPIMAGE=/tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage \
    ACCEPT_SQUASHFS_ROOT=/tmp/bot-demo-047/squashfs-root ACCEPT_DIR="$R" \
    bash work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh
  echo "accept rc=$? $(date +%T)"
} > "$R/run.out" 2>&1
echo "跑完后 Xvfb=$(pgrep -c -x Xvfb) 负载 $(uptime | sed 's/.*load average: //') $(date +%T)" >> "$R/driver.out"
tail -n 4 "$R/run.out"
