#!/usr/bin/env bash
# 无泄漏地起 DS-Bot 0.4.7 的图形界面（隔离 home、Xvfb、带 CDP 端口）。
# 用法：gui-up.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> <显示号，如 :96> <CDP 端口> <日志文件>
# 不带 DSH_HOME / DSH_PROFILE（否则引擎会写进真实的 ~/.dsh——2026-12-08 事故）；key 只进进程环境，不落文件、不打印。
# 数据目录用 DS_BOT_HOME 明确指定：DS-Bot 平时记的是 <userData>/locations.json 里的绝对路径，只改 HOME 的话，
# 一个复制出来的 home 会照着这份记录写回原来那个 home（2026-12-08 实测踩到）。
# 退出码：0 = 团队窗口页出来了；2 = 这份检出里没有等窗口的函数（scripts/lib/wait-window.sh），什么都没起；
#         3 = 读不到网关 key，什么都没起；4 = 起了应用，60 秒内没等到团队窗口页（退出前把它起的应用和引擎关掉，调试口上现有的页打在 stderr 上）。
# 仓库默认取这份脚本所在的检出（HIVEBOT_REPO 可以覆盖）：等窗口的函数、app/ui/.env 都从那里拿——以前默认写死开发机的主工作区，
# 在别的检出里跑会悄悄用上主工作区的那一份（第 29 轮独立审查指出）。
# key 的来源：环境变量 DSH_LITELLM_API_KEY > 调用方指定的文件（DSBOT_KEYFILE）> 本检出的 app/ui/.env（和 scripts/fault-injection.sh 的顺序一致）。
# 要换一个错的 key 做故障注入，改环境变量——只改 DSBOT_KEYFILE 会被环境里已有的 key 盖住。
# 它起的 Xvfb 留着不关（别的判据接着用这个显示号）；起了的话进程号写进 XVFB_PIDFILE（设了才写），调用方收尾时清。
set -u
TRIAL="$1"; H="$2"; DISP="$3"; PORT="$4"; LOG="$5"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="${HIVEBOT_REPO:-$(cd "$HERE/../../../../.." && pwd)}"
. "$REPO/scripts/lib/wait-window.sh" || { echo "gui-up.sh：取不到 $REPO/scripts/lib/wait-window.sh——这份检出里没有等窗口的函数，什么都没起（退出码 2）。HIVEBOT_REPO 指对了吗？" >&2; exit 2; }
read_key() { python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY[ ]*=(.*)$',open('$1').read(),re.M).group(1).strip().strip(chr(34)+chr(39)))" 2>/dev/null || true; }
if [ -n "${DSH_LITELLM_API_KEY:-}" ]; then K="$DSH_LITELLM_API_KEY"
elif [ -n "${DSBOT_KEYFILE:-}" ]; then K="$(read_key "$DSBOT_KEYFILE")"
else K="$(read_key "$REPO/app/ui/.env")"; fi
# 三处都没有时把查过的地方都写出来
[ -n "$K" ] || { echo "gui-up.sh：读不到网关 key，所以什么都没起（退出码 3）。查过的地方：环境变量 DSH_LITELLM_API_KEY（没设或是空的）；调用方指定的文件：${DSBOT_KEYFILE:-无}；本检出的 $REPO/app/ui/.env。不带 key 起界面，Chief 会报「没有 API key」，判据要等很久才失败。可以先 export DSH_LITELLM_API_KEY。" >&2; exit 3; }
# 这个脚本起的应用和它的引擎：进程环境里 DS_BOT_HOME 或 DSH_HOME 指向这个 home 的那些（别的一律不碰）。
my_pids() {
  local p
  for p in $(pgrep -u "$(id -u)" -f '^/[^ ]*/squashfs-root/dsbot( |$)' 2>/dev/null) $(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' 2>/dev/null); do
    tr '\0' '\n' < "/proc/$p/environ" 2>/dev/null | grep -qxF -e "DS_BOT_HOME=$H/.ds-bot" -e "DSH_HOME=$H/.ds-bot" && printf '%s ' "$p"
  done
}
# 等不到窗口时把这个脚本起的应用关掉，不给调用方留一个连不上的界面。先礼后兵：Browser.close；15 秒后还在就 SIGTERM，再 5 秒还在就 SIGKILL。
close_my_app() {
  local CB="$HERE/close-browser.mjs" pids i
  [ -f "$CB" ] || CB="$HERE/../../m3-crash-recovery-2026-12-08/scripts/close-browser.mjs"
  [ -f "$CB" ] && timeout 20 node "$CB" "$PORT" >/dev/null 2>&1
  for i in $(seq 1 15); do [ -z "$(my_pids)" ] && return 0; sleep 1; done
  pids="$(my_pids)"; [ -n "$pids" ] && kill $pids 2>/dev/null
  for i in $(seq 1 5); do [ -z "$(my_pids)" ] && return 0; sleep 1; done
  pids="$(my_pids)"; [ -n "$pids" ] && kill -9 $pids 2>/dev/null
  sleep 1; [ -z "$(my_pids)" ] || echo "gui-up.sh：没能关掉它起的应用和引擎（进程号：$(my_pids)）。" >&2
}

mkdir -p "$H/tmp" "$H/run"
if pgrep -f "^Xvfb $DISP( |$)" >/dev/null; then :; else   # 这个显示号上还没有 Xvfb 才起；起了的话把进程号记下来，调用方收尾时清（第 21 轮：判据跑完 Xvfb 留在了那里）
  setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 > /dev/null 2>&1 &
  if [ -n "${XVFB_PIDFILE:-}" ]; then sleep 1; pgrep -f "^Xvfb $DISP( |$)" | head -n 1 > "$XVFB_PIDFILE"; fi
fi
sleep 1
cd "$TRIAL"
[ -n "${GUI_UP_T0:-}" ] && date +%s%N > "$GUI_UP_T0"   # 采样脚本用：记下启动应用的时刻
env -u ELECTRON_RUN_AS_NODE -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DS_BOT_HOME="$H/.ds-bot" DS_BOT_WORKSPACE="$H/DS Bot" HOME="$H" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" DBUS_SESSION_BUS_ADDRESS=unix:path="$H/run/no-bus" DISPLAY="$DISP" DSH_LITELLM_API_KEY="$K" setsid nohup ./squashfs-root/AppRun --remote-debugging-port="$PORT" --no-sandbox > "$LOG" 2>&1 < /dev/null &
# 只等「团队窗口页」（type 是 page、主机是 127.0.0.1），等到了才往下走（K-053，第 29 轮）。
# 以前是 grep '"page"'（启动窗口一出现就往下）+ grep '127.0.0.1'（列表里每一项的 webSocketDebuggerUrl 里都有，条件永远成立）+ 固定 sleep 3。
if wait_window "$PORT" 60; then :; else
  echo "gui-up.sh：60 秒内没等到团队窗口页（调试口 $PORT）。调试口上现在有：" >&2
  curl -s --max-time 2 "http://127.0.0.1:$PORT/json/list" | python3 -c 'import json,sys
try:
    for p in json.load(sys.stdin): print("  ", p.get("type"), "|", str(p.get("title"))[:40], "|", str(p.get("url"))[:60], file=sys.stderr)
except Exception as e: print("   调试口没应答或不是 JSON：", e, file=sys.stderr)'
  close_my_app
  exit 4
fi
curl -s "http://127.0.0.1:$PORT/json/list" | python3 -c 'import json,sys; [print("page:", p["title"][:40], p["url"][:44]) for p in json.load(sys.stdin) if p["type"]=="page"]'
