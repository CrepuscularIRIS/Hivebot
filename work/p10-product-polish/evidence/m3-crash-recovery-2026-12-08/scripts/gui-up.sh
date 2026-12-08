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
K="$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY[ ]*=(.*)$',open('$KEYFILE').read(),re.M).group(1).strip().strip(chr(34)+chr(39)))")"
pgrep -f "[X]vfb $DISP " >/dev/null || { setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 > /dev/null 2>&1 & }
sleep 1
cd "$TRIAL"
env -u ELECTRON_RUN_AS_NODE -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR DS_BOT_HOME="$H/.ds-bot" DS_BOT_WORKSPACE="$H/DS Bot" HOME="$H" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" DBUS_SESSION_BUS_ADDRESS=unix:path="$H/run/no-bus" DISPLAY="$DISP" DSH_LITELLM_API_KEY="$K" setsid nohup ./squashfs-root/AppRun --remote-debugging-port="$PORT" --no-sandbox > "$LOG" 2>&1 < /dev/null &
for _ in $(seq 1 60); do curl -s "http://127.0.0.1:$PORT/json/list" | grep -q '"page"' && break; sleep 0.5; done
for _ in $(seq 1 30); do curl -s "http://127.0.0.1:$PORT/json/list" | grep -q '127.0.0.1' && break; sleep 0.5; done   # 团队窗口页（url 带地址）要再等一下
sleep 3
curl -s "http://127.0.0.1:$PORT/json/list" | python3 -c 'import json,sys; [print("page:", p["title"][:40], p["url"][:44]) for p in json.load(sys.stdin) if p["type"]=="page"]'
