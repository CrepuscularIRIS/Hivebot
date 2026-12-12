#!/usr/bin/env bash
# AC-1 实走的公共部分：一台「干净 Linux x64 机器」的模拟 + 计时。被 ac1-walk.sh source。
# 模拟办法：全新的 HOME、只带系统目录的 PATH（没有 node / pnpm）、不继承任何 DSH_* 变量、没有 DBus、自己的 Xvfb。
# 「用户」= 用 env -i 起一个不读配置文件的 bash，工作目录是 clone 下来的仓库，只跑 README 里写的命令。
# 「测试员的手」= cdp.mjs（看窗口里的文字、点按钮）和 xwd 截图；node / ffmpeg 用开发机上的，不属于模拟机。
set -u
AC1="${AC1:-/tmp/ac1}"
SIM_HOME="$AC1/home"
DISP="${DISP:-:95}"
CDP_PORT="${CDP_PORT:-9333}"
NODE="${NODE:-$(command -v node)}"
FFMPEG="${FFMPEG:-$(command -v ffmpeg)}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"   # 跑这份脚本的那份仓库（测试员的仪器所在；不是模拟机里 clone 下来的那份）
T0_FILE="$AC1/t0"
LOG="$AC1/walk.log"
STEPS="$AC1/steps"
mkdir -p "$STEPS" "$AC1/shots"
FAILS=0
BAD=0
now() { date +%s.%N; }
since() { echo "$(now) - $1" | bc -l | cut -c1-5; }
mark() {   # mark <步骤名>：把 T+ 秒写进 walk.log
  printf '%s\tT+%s\t%s\n' "$(date +%T)" "$(since "$(cat "$T0_FILE")" 2>/dev/null || echo 0)" "$*" | tee -a "$LOG"
}
pass() { mark "  OK   $*"; }
bad() {  FAILS=$((FAILS + 1)); BAD=1; mark "  FAIL $*"; }
note() { mark "  NOTE $*"; }
user() {   # user <命令…>：以「用户终端」的身份执行（干净环境；带着第 2 步导出的 key，不打印）。第 1 个参数后面还有参数的话，
  #            原样交给那条命令当它的 $1、$2…（比如 clone 的地址：路径带空格也不会被切碎，也不会进模拟机的环境变量）
  env -i HOME="$SIM_HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 DISPLAY="$DISP" TMPDIR="$SIM_HOME/tmp" \
      XDG_RUNTIME_DIR="$SIM_HOME/run" DBUS_SESSION_BUS_ADDRESS="unix:path=$SIM_HOME/run/no-bus" \
      ${DSH_LITELLM_API_KEY+DSH_LITELLM_API_KEY="$DSH_LITELLM_API_KEY"} bash --noprofile --norc -c "$@"
}
hands() { "$NODE" "$HERE/cdp.mjs" "$CDP_PORT" "$@" 2>/dev/null; }
shot() {   # shot <文件名>
  xwd -root -silent -display "$DISP" | "$FFMPEG" -loglevel error -y -i - -frames:v 1 "$AC1/shots/$1"
}
# 等调试口上出现「团队窗口页」（type 是 page、地址是 http://127.0.0.1 加可选的端口再加 /）——不是启动窗口（K-053，第 29 轮）。
# 等待函数在这份脚本所在的仓库里（和它同版本的测试员仪器），不取模拟机里 clone 下来的被测仓库；没有它就明确报错，不退回宽条件。
# shellcheck source=scripts/lib/wait-window.sh
. "$REPO/scripts/lib/wait-window.sh" || { printf 'ac1-lib.sh：取不到 %s/scripts/lib/wait-window.sh——这份检出里没有等窗口的函数，判据没法往下走，什么都没起（退出码 2）。HIVEBOT_REPO 指对了吗？\n' "$REPO" >&2; exit 2; }
wait_pages() { wait_window "$CDP_PORT" 60; }
# 认应用进程看命令行的开头（/…/squashfs-root/dsbot）。以前按「命令行里含有这几个字」找：跑测试的外壳、计时器的命令行里带着这段字时，会被数成没退干净的应用（第 21 轮收尾时查到）
app_pids() { pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null | tr '\n' ' '; }
. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; declare -F engine_pids >/dev/null || { echo "ac1-lib.sh：取不到 scripts/lib/engine-pids.sh，或者里面没有 engine_pids 函数。HIVEBOT_REPO 指对了吗？" >&2; exit 2; }
. "$REPO/scripts/lib/clone-source.sh" 2>/dev/null; declare -F clone_kind >/dev/null && declare -F clone_failed_note >/dev/null && declare -F clone_stderr_safe >/dev/null || { echo "ac1-lib.sh：取不到 scripts/lib/clone-source.sh，或者里面没有 clone_kind / clone_failed_note / clone_stderr_safe 函数（输出里怎么称呼 clone 的地址；clone 失败时报错收不收）。HIVEBOT_REPO 指对了吗？" >&2; exit 2; }
wait_gone() {   # 等应用和引擎都没了
  local i; for i in $(seq 1 60); do [ -z "$(app_pids)" ] && [ -z "$(engine_pids)" ] && return 0; sleep 0.5; done; return 1
}
# AppImage 的文件名跟着传进来的那份走（ac1-walk.sh、demo-run.sh 的第 2 个参数），不写死版本；sha256 按文件名里的版本取，
# 和教程「准备」一节里的值一致（verified-versions.txt 里的每个版本各一条）。不认识的文件名：APP_SHA 留空，调用方据此拒绝。
APP="$(basename "${SRC:-$APPIMAGE}")"
case "$APP" in
  DS-Bot-0.4.9-linux-x86_64.AppImage) APP_SHA='13f010e7f8bab6d3c88f749f00a0305e8f5fddc5d662b6a0bec21116aff4fc63' ;;
  DS-Bot-0.4.7-linux-x86_64.AppImage) APP_SHA='9b6162a6e42b150586f9bb9537b7c0f0032bf5f5a753b024ce98cbf4f343cef0' ;;
  *) APP_SHA='' ;;
esac
