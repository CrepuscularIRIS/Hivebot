#!/usr/bin/env bash
# 第 12 步（演示）单独重跑：和 accept.sh 第 12 步同一条命令、同样的环境（key 只进环境变量，不打印、不落盘）。
# 用法：rerun12.sh <干净的检出> <工作目录>
set -u
REPO="$1"; R="$2"
KEY="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'")"
[ -n "$KEY" ] || { echo "读不到网关 key（app/ui/.env 的 LITELLM_MASTER_KEY）" >&2; exit 3; }
cd "$REPO" || exit 2
[ -z "$(git status --porcelain)" ] || { echo "检出不干净：" >&2; git status --short | head >&2; exit 2; }
mkdir -p "$R/out"
cnt() { echo "Xvfb=$(pgrep -c -x Xvfb) app=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) engines=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l)"; }
echo "起跑时 $(cnt) 负载 $(uptime | sed 's/.*load average: //') $(date +%T)" > "$R/driver.out"
t0=$(date +%s)
{ echo "start $(date +%T)"; env DSH_LITELLM_API_KEY="$KEY" HIVEBOT_REPO="$REPO" bash scripts/demo/demo-run.sh "$R/demo-run" /tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage 1; echo "rc=$? $(date +%T)"; } > "$R/out/12-demo.txt" 2>&1
rc=$(sed -n 's/^rc=\([0-9]*\).*/\1/p' "$R/out/12-demo.txt" | tail -n 1)
printf '12-demo              rc=%s（期望 0）%s  用时 %s 秒  %s\n' "$rc" "$([ "$rc" = 0 ] && echo 一致 || echo 不一致)" "$(( $(date +%s) - t0 ))" "$(grep -aE 'RESULT|PASS|FAIL' "$R/out/12-demo.txt" | tail -n 1 | cut -c1-150)" | tee -a "$R/driver.out"
echo "跑完后 $(cnt) 负载 $(uptime | sed 's/.*load average: //') $(date +%T)" | tee -a "$R/driver.out"
[ "$rc" = 0 ]
