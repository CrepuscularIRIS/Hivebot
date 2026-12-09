#!/usr/bin/env bash
# 第 26 轮跑故障注入判据的驱动脚本（入库时把开发机的路径换成了占位）。key 只进进程环境，不落文件、不打印。
# 用法：bash run-fault-injection.sh <输出文件> [传给判据的环境变量，如 F3=1]
#   DSBOT_TRIAL 里有 DS-Bot 0.4.7 的 squashfs-root；隔离 home 用 <输出文件所在目录>/fi-home。
set -u
REPO="$(cd "$(dirname "$0")/../../../../../.." && pwd)"
TRIAL="${DSBOT_TRIAL:-/tmp/dsbot-trial}"
OUT="$1"; shift
if [ -z "${DSH_LITELLM_API_KEY:-}" ] && [ -r "$REPO/app/ui/.env" ]; then
  DSH_LITELLM_API_KEY="$(python3 -c 'import re,sys;print(re.search(r"^LITELLM_MASTER_KEY=(.*)$",open(sys.argv[1]).read(),re.M).group(1).strip().strip(chr(34)).strip(chr(39)).strip())' "$REPO/app/ui/.env" 2>/dev/null)"
fi
[ -n "${DSH_LITELLM_API_KEY:-}" ] || { echo '没有网关 key（DSH_LITELLM_API_KEY 或 app/ui/.env 的 LITELLM_MASTER_KEY）' >&2; exit 3; }
echo "start $(date +%T) args=$*" > "$OUT"
env "$@" DSH_LITELLM_API_KEY="$DSH_LITELLM_API_KEY" HIVEBOT_REPO="$REPO" bash "$REPO/scripts/fault-injection.sh" "$TRIAL" "$(dirname "$OUT")/fi-home" >> "$OUT" 2>&1
echo "fi rc=$? end $(date +%T)" >> "$OUT"
tail -n 1 "$OUT"