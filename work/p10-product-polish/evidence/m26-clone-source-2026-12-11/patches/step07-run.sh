#!/usr/bin/env bash
# 第六遍的第 7 步（界面三处核对）不过之后，把这一步单独重跑几遍：同一个试验 home、同一份脚本（d5ed77e4），看它是偶发还是必现。
# 用法：step07-run.sh <检出> <清单输出目录> <重跑输出目录> <遍数>
set -u
REPO="$1"; ACC="$2"; O="$3"; N="${4:-3}"
T="$ACC/trial"
MEMBER="$(sed -n 's/.*worker=[^ ]*（\([^，]*\)，last turn.*/\1/p' "$ACC/out/05-crash-recovery.txt" | head -n 1)"
[ -n "$MEMBER" ] || MEMBER=TEAM_TOOLS
KEY=""
while IFS= read -r line; do case "$line" in LITELLM_MASTER_KEY=*) KEY="${line#*=}"; KEY="${KEY%\"}"; KEY="${KEY#\"}"; KEY="${KEY%\'}"; KEY="${KEY#\'}";; esac; done < /home/lingxufeng/bot/app/ui/.env
[ -n "$KEY" ] || { echo "读不到网关 key" >&2; exit 3; }
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
E="$REPO/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts"
cd "$REPO" || exit 2
for i in $(seq 1 "$N"); do
  mkdir -p "$O/foot$i"
  { echo "start $(date +%T)  被测提交 $(git rev-parse --short=8 HEAD)  MEMBER=$MEMBER"
    DSH_LITELLM_API_KEY="$KEY" HIVEBOT_REPO="$REPO" bash "$E/gui-footprint-check.sh" "$T" "$T/home-fresh" "$O/foot$i" "$MEMBER"
    echo "rc=$? $(date +%T)"; } > "$O/step07-rerun-$i.txt" 2>&1
  grep -E '^R[123]|^RESULT|^rc=' "$O/step07-rerun-$i.txt" | tr '\n' ' ' | cut -c1-400; echo
done
echo "结束时 Xvfb(:96)=$(pgrep -u "$(id -u)" -f "^Xvfb :96" | wc -l) 应用=$(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' | wc -l) 引擎=$(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' | wc -l)"
