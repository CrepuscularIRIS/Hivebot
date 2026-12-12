#!/usr/bin/env bash
# soak-20.sh <试验目录> [--fast] —— AC-5：连续 20 个主路径单元不卡死、不丢状态（无界面引擎，DS-Bot 0.4.7）。
# 试验目录里要有 squashfs-root（DS-Bot 的解包，或指向它的软链）。本脚本先用 fresh-boot.sh 建一个干净 home
# （已装插件、Chief 已选模型、有一个 worker），再跑 soak.mjs（引擎由它起停：1 次正常退出、2 次崩溃、3 次会话段轮转），
# 最后在还开着的引擎上跑 health-check（它认的 home 是 DSBOT_HOME，不是 DSH_HOME；第 35 轮之前这里传的是 DSH_HOME，
# 健康检查退回去读了真实 home 下的安装记录和更新偏好——只读，但 [0/5 版本]、[更新] 两行说的不是这个试验 home，K-065），
# 收掉引擎后读文件层证据（不回灌、Chief 原生、结果文件是谁写的）。
# 环境变量：HIVEBOT_REPO（仓库根）。--fast = 3 个单元的小跑，先把脚本本身调通。
# 退出码：0 = SOAK RESULT: PASS；1 = FAIL；2 = 前置条件没满足（fresh-boot 没过）。输出都在 <试验目录>/soak-out/。
# 收尾那一行的 engines 只数这一遍起的引擎（host.mjs 进程的 DSH_HOME 指向这个试验 home 的），不是全机器的；
# 收之前先数一次，应不少于 1——数不到说明按 home 认引擎没生效，收后的 0 就不能当「退干净了」看（第 38 轮，K-078）。
set -uo pipefail
T=$(readlink -f -- "${1:?用法: soak-20.sh <试验目录> [--fast]}")
FAST="${2:-}"
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export HIVEBOT_REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"  # soak-authorship.py 要用它找 scripts/fresh_boot_evidence.py
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"
[ -d "$T/squashfs-root/resources/app" ] || { echo "试验目录里没有 squashfs-root：$T"; exit 2; }
# 认引擎进程的函数（收引擎那一行要数引擎本身，不数启动器；第 37 轮，K-070）
. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; declare -F engine_pids >/dev/null || { echo "soak-20.sh：取不到 $REPO/scripts/lib/engine-pids.sh，或者里面没有 engine_pids 函数（文件是空的，或者不是这一份）" >&2; exit 2; }
OUT="$T/soak-out"; rm -rf "$OUT"; mkdir -p "$OUT"
HIDE='s/token=[A-Za-z0-9_-]{8,}/token=<hidden>/g'

# 模型网关的 key：引擎进程要从环境里读到 DSH_LITELLM_API_KEY（安装器只登记 provider 的 apiKeyEnv，不存 key）。
# 默认从仓库的 app/ui/.env 读；也可以用 DSBOT_KEYFILE 指向别的文件（一行以 LITELLM_MASTER_KEY 开头），或事先 export DSH_LITELLM_API_KEY。
if [ -z "${DSH_LITELLM_API_KEY:-}" ]; then
  KEY=$(grep -E '^LITELLM_MASTER_KEY[ ]*=' "${DSBOT_KEYFILE:-$REPO/app/ui/.env}" 2>/dev/null | tail -n 1 | cut -d= -f2- | tr -d '"\r ')
  [ -n "$KEY" ] || { echo "没有模型网关的 key：export DSH_LITELLM_API_KEY=… ，或用 DSBOT_KEYFILE 指一个文件"; exit 2; }
  export DSH_LITELLM_API_KEY="$KEY"
fi

echo "== 1/5 fresh-boot：建干净 home =="
DSBOT_TRIAL="$T" bash "$REPO/scripts/fresh-boot.sh" > "$OUT/fresh-boot.out" 2>&1; FB=$?
sed -i -E "$HIDE" "$OUT/fresh-boot.out"
grep -E '^(A[0-9.]+ (OK|FAIL)|evidence)' "$OUT/fresh-boot.out" | cut -c1-150
[ "$FB" -eq 0 ] || { echo "fresh-boot 没过（exit $FB），看 $OUT/fresh-boot.out"; exit 2; }

echo "== 2/5 soak.mjs：主路径单元 =="
APP="$T/squashfs-root/resources/app"
NODE="$T/squashfs-root/resources/primary-runtime/dependencies/node/bin/node"
SINCE=$(date +%s)
env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR node "$HERE/soak.mjs" --home "$T/home-fresh" --app "$APP" --node "$NODE" \
  --launcher "$REPO/scripts/engine-host.mjs" --url-file "$T/engine.url" --out "$OUT" --state-dir "$T/sa-state-fresh" ${FAST:+--fast} 2>&1 | tee "$OUT/soak.out"
RC=${PIPESTATUS[0]}
echo "soak.mjs exit=$RC，耗时 $(( $(date +%s) - SINCE )) 秒"

echo "== 3/5 health-check（引擎还开着）=="
env -u DSH_HOME DSBOT_TRIAL="$T" DSBOT_HOME="$T/home-fresh" bash "$REPO/scripts/health-check.sh" > "$OUT/health-check.out" 2>&1; HC=$?
sed -i -E "$HIDE" "$OUT/health-check.out"
grep -E '^\[|RESULT' "$OUT/health-check.out" | cut -c1-150

echo "== 收引擎 =="
LP=$(cat "$OUT/launcher.pid" 2>/dev/null)
BEFORE="$(engine_pids "$T/home-fresh")"   # 收之前先数一次：最后一个引擎还开着（上一节的健康检查就是在它上面跑的）。只数这个试验 home 起的（K-078）
# 只动自己起的进程：先核对 pid 文件的进程确实是本 home 的 engine-host.mjs（cmdline 里参数以 NUL 分隔，先换成空格再匹配）
if [ -n "$LP" ] && [ "$(tr "\0" " " < "/proc/$LP/cmdline" 2>/dev/null)" != "" ] && tr "\0" " " < "/proc/$LP/cmdline" 2>/dev/null | grep -qE "engine-host\.mjs .*--home $T/home-fresh "; then
  kill -TERM -- "-$LP" 2>/dev/null
  for _ in $(seq 1 40); do [ -d "/proc/$LP" ] || break; sleep 1; done
  [ -d "/proc/$LP" ] && { kill -KILL -- "-$LP" 2>/dev/null; sleep 1; }
fi
ENGINES="$(engine_pids "$T/home-fresh")"   # 数的是引擎本身（host.mjs），不是启动器 engine-host.mjs（K-070）；只数这个试验 home 起的，
#                                           不数全机器的——以前别的判据、别的 home 的引擎也算进来（第 38 轮，K-078）。这里只读数
echo "launcher=$LP alive=$([ -d "/proc/$LP" ] && echo yes || echo no) state.lock=$([ -e "$T/home-fresh/.ds-bot/bot/state.lock" ] && echo 还在 || echo 已清) engines=$(echo $ENGINES | wc -w)（应为 no 已清 0；收之前数到 $(echo $BEFORE | wc -w) 个，应不少于 1）"
# 没数到时打一行「注意」，结论行后面也带上那句话（第 38 轮只读审查：只看 RESULT 行的人看不到上面那一行）。不进 PASS 条件（K-078 的口径不变）。
ENG_NOTE=''; [ "$(echo $BEFORE | wc -w)" -ge 1 ] || ENG_NOTE='（注意：收引擎之前没数到这一遍的引擎，engines=0 不能当「退干净了」看）'
[ -z "$ENG_NOTE" ] || echo "注意：收引擎之前就没数到这一遍的引擎——按 home 认引擎可能不对（看 scripts/lib/engine-pids.sh），上面的 engines=0 不能当「退干净了」看"

echo "== 4/5 文件层证据（引擎已收）=="
DSBOT_TRIAL="$T" DSBOT_STATE="$T/sa-state-fresh" python3 "$REPO/scripts/fresh_boot_evidence.py" --no-echo > "$OUT/no-echo.out" 2>&1; NE=$?; cut -c1-220 "$OUT/no-echo.out"
DSBOT_TRIAL="$T" python3 "$REPO/scripts/fresh_boot_evidence.py" --chief-native > "$OUT/chief-native.out" 2>&1; CN=$?; cut -c1-220 "$OUT/chief-native.out"
UNITS=20; [ "$FAST" = "--fast" ] && UNITS=3
python3 "$HERE/soak-authorship.py" "$T/home-fresh" "$UNITS" > "$OUT/authorship.out" 2>&1; AU=$?; cut -c1-220 "$OUT/authorship.out"
find "$T/home-fresh/.ds-bot/bot/workspace" -maxdepth 1 -name 'soak-*.txt' | sort -V | while read -r f; do printf '%s=%s ' "$(basename "$f")" "$(cat "$f")"; done; echo

echo "== 5/5 汇总 =="
echo "fresh-boot=$FB soak=$RC health-check=$HC no-echo=$NE chief-native=$CN authorship=$AU"
if [ "$RC" -eq 0 ] && [ "$HC" -eq 0 ] && [ "$NE" -eq 0 ] && [ "$CN" -eq 0 ] && [ "$AU" -eq 0 ]; then echo "SOAK RESULT: PASS$ENG_NOTE"; exit 0; fi
echo "SOAK RESULT: FAIL$ENG_NOTE"; exit 1
