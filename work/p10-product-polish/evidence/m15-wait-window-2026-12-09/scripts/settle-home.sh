#!/usr/bin/env bash
# 把一个 home「安顿好」：起图形界面，等 worker 把上一轮没收完的活收完（应用刚起来时 DS-Bot 会给它补发「DeepSeek Harness
# restarted while you were working on this…」），有暂停等人决定的委派就点 Continue；直到 worker 空闲、没有暂停的委派，再优雅退出。
# 给后面要求「worker 空闲」的判据（崩溃恢复、空闲观感）当前置步骤。
# 为什么需要它（2026-12-10 验收时实测）：fresh-boot.sh 是无界面跑的，收尾时直接停引擎，worker 报完结果的那一轮可能还没结束；
# 之后判据在同一个 home 上起了界面又很快退出（比如启动时序采样、退出码 4 实走），DS-Bot 的日志里出现
#   ds-bot: stopped auto-resuming Chief … after repeated restart interruption on turn N
# 它不再自动续跑，把那件活停下等人确认（协调库里 W1 的 pause_reason 是 repeated_restart_interruption）。这是 DS-Bot 自己的恢复逻辑，
# 不是插件的毛病；但要求 worker 空闲的判据在这时会拒绝往下跑。
# 用法：settle-home.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> [显示号=:96] [CDP 端口=9443] [最多秒=300]
#       key 同 gui-up.sh。同一个 home 上一次只能跑一份判据。
#       收尾时顺手清掉启动器替它起的那个 Xvfb（scripts/lib/xvfb.sh；显示号上原来就有的不动）。第 32 轮补：以前留着不关，清单跑完机器上多一个（K-058）。
# 退出码：0 = 安顿好了，退出之后这个 home 上没有留下应用和引擎；1 = 到时限还没安顿好（或者这个 home 里没有 worker Bot）；2 = 用法不对，或者取不到 scripts/lib/xvfb.sh；
#         3、4 = 启动器的退出码原样带出（读不到 key、没等到团队窗口页），这时什么都没安顿；
#         5 = 活已经收完，但退出之后这个 home 上还有应用或引擎没退（个数在「收尾」那一行；按进程号处理，不要按名字杀）。
#         143 = 被打断（Ctrl-C、kill、终端关掉）：它起的应用和 Xvfb 已经关掉，这个 home 什么都没安顿。
#       SETTLE_CLOSE_WAIT=<秒>：收尾时等应用和引擎退出的最长时间，默认 20（测试里调短）。
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
LONG="$HERE/../../m3-crash-recovery-2026-12-08/scripts"
TRIAL="${1:?用法: settle-home.sh <试验目录> <隔离 home> [显示号=:96] [CDP 端口=9443] [最多秒=300]}"
H="${2:?用法: settle-home.sh <试验目录> <隔离 home> [显示号=:96] [CDP 端口=9443] [最多秒=300]}"
DISP="${3:-:96}"; PORT="${4:-9443}"; LIMIT="${5:-300}"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"
. "$REPO/scripts/lib/xvfb.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null || { echo "settle-home.sh：取不到 $REPO/scripts/lib/xvfb.sh，或者里面没有 xvfb_reap_pidfile 函数（文件是空的，或者不是这一份），什么都没起（退出码 2）。HIVEBOT_REPO 指对了吗？" >&2; exit 2; }
[ -d "$H" ] || { echo "settle-home.sh：隔离 home 目录不存在：$H" >&2; exit 2; }
XVF="$(mktemp "${TMPDIR:-/tmp}/settle-xvfb.XXXXXX")"   # 启动器起了 Xvfb 才会往里写进程号
PROBE() { timeout 90 node "$LONG/crash-probe.mjs" "$PORT" "$@" 2>/dev/null; }
# 这个 home 上的应用和引擎：进程环境里 DS_BOT_HOME 或 DSH_HOME 指向这个 home 的那些（别的一律不碰）
my_pids() {
  local p
  for p in $(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null) $(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' 2>/dev/null); do
    tr '\0' '\n' < "/proc/$p/environ" 2>/dev/null | grep -qxF -e "DS_BOT_HOME=$H/.ds-bot" -e "DSH_HOME=$H/.ds-bot" && printf '%s ' "$p"
  done
}
CLOSED=0   # close_app 关过一次之后置 1：退出时的收尾（on_exit）据此知道还要不要再关
LEFT=0; CLOSE_WAIT="${SETTLE_CLOSE_WAIT:-20}"
close_app() {   # 只关不报：优雅退出（finish）和退出时的收尾（on_exit）都用它。这个 home 上没有应用和引擎时什么都不发——
  # 启动器什么都没起就退出时（比如读不到 key），端口上可能是别的 home 的应用（close-browser.mjs 不认 home；第 32 轮整改复查 N2）
  if [ -z "$(my_pids)" ]; then CLOSED=1; return 0; fi
  timeout 20 node "$LONG/close-browser.mjs" "$PORT" >/dev/null 2>&1

  local i; for i in $(seq 1 "$CLOSE_WAIT"); do [ -z "$(my_pids)" ] && break; sleep 1; done
  CLOSED=1
}
finish() {   # 优雅退出；最后报一句这个 home 上还剩什么。LEFT = 退出之后还在的应用和引擎个数（调用方据此决定退出码）
  close_app
  LEFT="$(my_pids | wc -w)"
  echo "收尾：这个 home 上的应用和引擎=$LEFT 个，state.lock=$(ls "$H/.ds-bot/bot/state.lock" 2>/dev/null | wc -l) 个"
}
on_exit() {   # 哪条路退出都走这里：应用还没关就先关（被打断、启动器没起来就退出时 finish 没来得及跑），再清自己起的那个 Xvfb
  [ "$CLOSED" = 1 ] || close_app
  xvfb_reap_pidfile "$XVF" "$DISP" "$REPO"
}
trap on_exit EXIT
trap 'exit 143' INT TERM HUP   # 被打断也走 on_exit：应用是 setsid 起的、收不到这些信号，不在这里关就留下来了（第 32 轮只读审查 A2）

T0=$(date +%s)
# 不要写成 "> "${SETTLE_OUT:-/dev/stdout}"：调用方的输出是普通文件时（验收清单就是这样），> /dev/stdout 会把这个文件截掉，那一步的记录丢头一行
if [ -n "${SETTLE_OUT:-}" ]; then
  XVFB_PIDFILE="$XVF" bash "$LONG/gui-up.sh" "$TRIAL" "$H" "$DISP" "$PORT" "${SETTLE_APP_LOG:-/dev/null}" > "$SETTLE_OUT" 2>&1; RC=$?
else
  XVFB_PIDFILE="$XVF" bash "$LONG/gui-up.sh" "$TRIAL" "$H" "$DISP" "$PORT" "${SETTLE_APP_LOG:-/dev/null}" 2>&1; RC=$?
fi
[ "$RC" = 0 ] || { echo "settle-home.sh：图形界面没起来（启动器的退出码 $RC，原因在它自己的输出里）；这个 home 没有安顿" >&2; exit "$RC"; }
PROBE dismiss >/dev/null 2>&1
R="$(PROBE ready 60000)"
case "$R" in '{"chief"'*) ;; *) echo "settle-home.sh：团队窗口里读不到 state：$R" >&2; finish; exit 1;; esac
WK="$(printf '%s' "$R" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("worker") or "")' 2>/dev/null)"
[ -n "$WK" ] || { echo "settle-home.sh：这个 home 里没有 worker Bot，没什么可安顿的" >&2; finish; exit 1; }
CLICKED=0; LASTCLICK=0; N=?; B=?
while :; do
  N="$(PROBE paused-count)"; B="$(PROBE busy "$WK")"
  if [ "$N" = 0 ] && [ "$B" = false ]; then
    echo "settle-home.sh：安顿好了（worker 空闲、没有暂停的委派；用了 $(( $(date +%s) - T0 )) 秒；点过 $CLICKED 次 Continue）"
    break
  fi
  if [ $(( $(date +%s) - T0 )) -ge "$LIMIT" ]; then
    echo "settle-home.sh：$LIMIT 秒内没安顿好（侧栏在干活=$B，暂停的委派 $N 条）" >&2; finish; exit 1
  fi
  if [ "$N" != 0 ] && [ $(( $(date +%s) - LASTCLICK )) -ge 20 ]; then PROBE continue >/dev/null 2>&1; CLICKED=$((CLICKED + 1)); LASTCLICK=$(date +%s); fi
  sleep 3
done
finish
# 第一版走到这里一律退出 0：应用没退干净时只报个数。验收复验指出后改成退出 5——后面还要在同一个 home 上跑别的判据，留着的应用会搅局
[ "$LEFT" = 0 ] || { echo "settle-home.sh：活已经收完，但退出之后这个 home 上还有 $LEFT 个应用或引擎没退（见上一行）；按进程号处理，不要按名字杀" >&2; exit 5; }
exit 0
