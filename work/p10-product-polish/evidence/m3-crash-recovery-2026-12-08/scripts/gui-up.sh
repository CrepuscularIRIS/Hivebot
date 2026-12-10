#!/usr/bin/env bash
# 无泄漏地起 DS-Bot 0.4.7 的图形界面（隔离 home、Xvfb、带 CDP 端口）。
# 用法：gui-up.sh <试验目录（里面有 squashfs-root）> <隔离 home 绝对路径> <显示号，如 :96> <CDP 端口> <日志文件>
# 不带 DSH_HOME / DSH_PROFILE（否则引擎会写进真实的 ~/.dsh——2026-12-08 事故）；key 只进进程环境，不落文件、不打印。
# 数据目录用 DS_BOT_HOME 明确指定：DS-Bot 平时记的是 <userData>/locations.json 里的绝对路径，只改 HOME 的话，
# 一个复制出来的 home 会照着这份记录写回原来那个 home（2026-12-08 实测踩到）。
set -u
TRIAL="$1"; H="$2"; DISP="$3"; PORT="$4"; LOG="$5"
REPO="${HIVEBOT_REPO:-/home/lingxufeng/bot}"
KEYFILE="${DSBOT_KEYFILE:-$REPO/app/ui/.env}"
mkdir -p "$H/tmp" "$H/run"
K="${DSH_LITELLM_API_KEY:-}"   # 环境里已经带了 key 就用它（调用方 crash-recovery-check.sh 本来就要求有）；没带才去读开发机的 app/ui/.env
[ -n "$K" ] || K="$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY[ ]*=(.*)$',open('$KEYFILE').read(),re.M).group(1).strip().strip(chr(34)+chr(39)))" 2>/dev/null || true)"
[ -n "$K" ] || { echo "gui-up.sh：读不到网关 key（环境里没有 DSH_LITELLM_API_KEY；$KEYFILE 不存在，或里面没有 LITELLM_MASTER_KEY）。不带 key 起界面，Chief 会报「没有 API key」，判据要等很久才失败——所以这里直接停。" >&2; exit 3; }
if pgrep -f "^Xvfb $DISP( |$)" >/dev/null; then :; else   # 这个显示号上还没有 Xvfb 才起；起了的话把进程号记下来，调用方收尾时清（第 21 轮：判据跑完 Xvfb 留在了那里）
  setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 > /dev/null 2>&1 &
  if [ -n "${XVFB_PIDFILE:-}" ]; then sleep 1; pgrep -f "^Xvfb $DISP( |$)" | head -n 1 > "$XVFB_PIDFILE"; fi
fi
sleep 1
. "$REPO/scripts/lib/wait-window.sh"
cd "$TRIAL"
env -u ELECTRON_RUN_AS_NODE -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DS_BOT_HOME="$H/.ds-bot" DS_BOT_WORKSPACE="$H/DS Bot" HOME="$H" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" DBUS_SESSION_BUS_ADDRESS=unix:path="$H/run/no-bus" DISPLAY="$DISP" DSH_LITELLM_API_KEY="$K" setsid nohup ./squashfs-root/AppRun --remote-debugging-port="$PORT" --no-sandbox > "$LOG" 2>&1 < /dev/null &
# 只等「团队窗口页」（type 是 page、地址以 http://127.0.0.1 开头），等到了才往下走（K-053，第 29 轮）。
# 以前是 grep '"page"'（启动窗口一出现就往下）+ grep '127.0.0.1'（列表里每一项的 webSocketDebuggerUrl 里都有，条件永远成立）+ 固定 sleep 3。
if wait_window "$PORT" 60; then :; else echo "gui-up.sh：60 秒内没等到团队窗口页（调试口 $PORT）。调试口里现在有：" >&2
  curl -s --max-time 2 "http://127.0.0.1:$PORT/json/list" | python3 -c 'import json,sys
try:
    for p in json.load(sys.stdin): print("  ", p.get("type"), "|", str(p.get("title"))[:40], "|", str(p.get("url"))[:60], file=sys.stderr)
except Exception as e: print("   调试口没应答或不是 JSON：", e, file=sys.stderr)'; exit 4
fi
curl -s "http://127.0.0.1:$PORT/json/list" | python3 -c 'import json,sys; [print("page:", p["title"][:40], p["url"][:44]) for p in json.load(sys.stdin) if p["type"]=="page"]'
