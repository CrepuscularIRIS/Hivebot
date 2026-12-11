#!/usr/bin/env bash
# 验收子代理的包装：只负责记起止时刻、负载、退出码；不改动判据脚本本身。
# 用法：run-step.sh <名字> <是否要key: key|nokey> <命令原文...>
set -u
NAME="$1"; NEEDKEY="$2"; shift 2
OUTDIR=/tmp/bot-r35-accept/out
cd "${STEP_CWD:-/tmp/bot-r35-accept}" || exit 99
mkdir -p "$OUTDIR"
{
  echo "START $(date '+%F %T %Z') (UTC $(date -u '+%F %T'))"
  uptime
  vmstat 1 3 | tail -2
} > "$OUTDIR/$NAME.meta"
if [ "$NEEDKEY" = "key" ]; then
  export DSH_LITELLM_API_KEY="$(sed -n 's/^LITELLM_MASTER_KEY=//p' /home/lingxufeng/bot/app/ui/.env | tr -d '"\r' | tr -d "'" )"
fi
"$@" > "$OUTDIR/$NAME.log" 2>&1
RC=$?
unset DSH_LITELLM_API_KEY
{
  echo "EXIT $RC"
  echo "END $(date '+%F %T %Z') (UTC $(date -u '+%F %T'))"
  uptime
} >> "$OUTDIR/$NAME.meta"
exit $RC
