#!/usr/bin/env bash
# run-stored-key-walk.sh —— 照证据目录 runs/ 里的样子重放一遍（入库版；2026-12-09 第 27 轮）。
# 用法：bash run-stored-key-walk.sh <试验目录（里面有 squashfs-root）> <输出文件.txt>     隔离 home = <输出文件所在目录>/walk-home（必须是新的）
# key 取 DSH_LITELLM_API_KEY，或 DSBOT_KEYFILE（默认 <仓库>/app/ui/.env）里的 LITELLM_MASTER_KEY；不打印。
# 仓库 = 本文件所在目录往上六级（work/p10-product-polish/evidence/m13-…/scripts/ → 仓库根）。
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../../.." && pwd)"
[ -r "$REPO/scripts/stored-key-walk.sh" ] || { echo "从 $HERE 往上找不到仓库（推出来是 $REPO，里面没有 scripts/stored-key-walk.sh）" >&2; exit 2; }
[ "$#" = 2 ] || { sed -n '2,3p' "$0" >&2; exit 2; }
TRIAL="$1"; OUT="$(mkdir -p "$(dirname "$2")" && cd "$(dirname "$2")" && pwd)/$(basename "$2")"
H="$(dirname "$OUT")/walk-home"
KEY="${DSH_LITELLM_API_KEY:-}"
if [ -z "$KEY" ] && [ -r "${DSBOT_KEYFILE:-$REPO/app/ui/.env}" ]; then KEY="$(python3 -c 'import re,sys;print(re.search(r"^LITELLM_MASTER_KEY[ ]*=(.*)$",open(sys.argv[1]).read(),re.M).group(1).strip().strip(chr(34)).strip(chr(39)).strip())' "${DSBOT_KEYFILE:-$REPO/app/ui/.env}")"; fi
[ -n "$KEY" ] || { echo "没有网关 key：设 DSH_LITELLM_API_KEY，或给出 DSBOT_KEYFILE" >&2; exit 3; }
case "$H" in /home/*|/root/*) echo "隔离 home 落在了真实 home 里（$H）——换一个输出目录" >&2; exit 2;; esac
echo "start $(date +%T)  repo=$(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)" > "$OUT"
set +e
HIVEBOT_REPO="$REPO" DSH_LITELLM_API_KEY="$KEY" bash "$REPO/scripts/stored-key-walk.sh" "$TRIAL" "$H" >> "$OUT" 2>&1
rc=$?
set -e
echo "walk rc=$rc end $(date +%T)" >> "$OUT"
grep -E '  (OK|FAIL) |ABORTED|RESULT|walk rc' "$OUT"
exit "$rc"