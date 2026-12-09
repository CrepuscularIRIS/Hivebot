#!/usr/bin/env bash
# T4：先关掉 DS-Bot 自己的「自动更新」，再第一次启动——装了 FUSE、直接运行 AppImage 的人还会不会被换成 0.4.9。
# 关的办法用 DS-Bot 自己的偏好文件 ~/.config/DS Bot/update-prefs.json（它的 update-prefs.mjs：缺失或读不出来 = 开）。
# 这台机器没有 libfuse2，照 T3 用 APPIMAGE_EXTRACT_AND_RUN=1 代替挂载。
# 用法：bash t4.sh <试验目录> <显示号> <CDP 端口>   输出：<试验目录>/timeline.log
set -u
T="$1"; DISP="$2"; PORT="$3"; H="$T/home"; APP=DS-Bot-0.4.7-linux-x86_64.AppImage
SRC=/tmp/bot-demo-047/$APP; GH=/tmp/k017/gh.mjs; LOG="$T/timeline.log"
rm -rf "$T"; mkdir -p "$H/tmp" "$H/run" "$T/shots" "$H/.config/DS Bot"; chmod 700 "$T"
cp "$SRC" "$H/$APP" && chmod +x "$H/$APP"
user() { env -i HOME="$H" PATH=/usr/bin:/bin LANG=C.UTF-8 DISPLAY="$DISP" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" DBUS_SESSION_BUS_ADDRESS="unix:path=$H/run/no-bus" XDG_SESSION_TYPE=x11 "$@"; }
say() { printf '%s  %s\n' "$(date +%T)" "$*" | tee -a "$LOG"; }
apps() { pgrep -u "$(id -u)" -f "^$H/.*(squashfs-root|appimage_extracted_[0-9a-f]+)/dsbot( |$)" | wc -l; }
engines() { pgrep -u "$(id -u)" -f "^$H/.*resources/app/src/host[.]mjs" | wc -l; }
pending() { du -sb "$H/.cache/dsbot-updater/pending" 2>/dev/null | cut -f1; }
ulog() { cat "$H/.config/DS Bot/logs/"*.log 2>/dev/null | grep -i 'update' | tr -d '\r' | cut -c1-200; }
images() { (cd "$H" && for f in *.AppImage; do [ -e "$f" ] && echo "$f $(stat -c %s "$f") $(sha256sum "$f" | cut -c1-16)"; done | tr '\n' ';'); }
launch() { user APPIMAGE_EXTRACT_AND_RUN=1 bash --noprofile --norc -c 'setsid nohup "$HOME/'"$APP"'" --remote-debugging-port='"$PORT"' > "'"$T/launch-$1.log"'" 2>&1 < /dev/null & sleep 1; echo launched'; local i; for i in $(seq 1 240); do curl -s "http://127.0.0.1:$PORT/json/list" 2>/dev/null | grep -q '"page"' && return 0; sleep 0.5; done; return 1; }
gone() { local i; for i in $(seq 1 120); do [ "$(apps)" = 0 ] && [ "$(engines)" = 0 ] && return 0; sleep 0.5; done; return 1; }
pgrep -f "^Xvfb $DISP( |$)" >/dev/null || { setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 >/dev/null 2>&1 & sleep 1; }
printf '{\n  "autoUpdate": false\n}\n' > "$H/.config/DS Bot/update-prefs.json"
say "== 开始：先写好偏好文件：$(tr -d '\n ' < "$H/.config/DS Bot/update-prefs.json")；home 里的 AppImage：$(images)"
say "== 第一次启动（直接运行 AppImage；APPIMAGE_EXTRACT_AND_RUN=1 代替 FUSE 挂载）"; T0=$(date +%s)
launch 1 && say "窗口页出现 $(( $(date +%s) - T0 )) 秒" || { say "ABORTED：窗口没出来"; exit 4; }
sleep 2; node "$GH" "$PORT" click - 'Turn all off' >/dev/null 2>&1; sleep 1; node "$GH" "$PORT" click - 'Continue' >/dev/null 2>&1
last=""; t0=$(date +%s)
while :; do now=$(( $(date +%s) - t0 )); [ "$now" -le 180 ] || break
  txt="$(node "$GH" "$PORT" text - 6000 2>/dev/null | tr '\n' ' ')"; p="$(pending)"; [ -n "$p" ] || p=无
  state="更新框=$(printf '%s' "$txt" | grep -o -E 'DS Bot [0-9.]+ is out|has finished downloading[^.]*\.|Restart now' | head -n 1) 下载目录=$p"
  if [ "$state" != "$last" ]; then say "[T+$now""s] $state"; last="$state"; fi
  sleep 3
done
node "$GH" "$PORT" shot - "$T/shots/t4-01-after-180s.png" >/dev/null 2>&1
say "== 退出"; node "$GH" "$PORT" close >/dev/null 2>&1; gone && say "进程退净" || say "没退净 app=$(apps) engines=$(engines)"; sleep 6
say "退出后 home 里的 AppImage：$(images)；下载目录=$(pending)"
say "日志里和更新有关的行（$(ulog | wc -l) 行）："; ulog | head -n 8 | tee -a "$LOG"
say "偏好文件还在吗：$(cat "$H/.config/DS Bot/update-prefs.json" 2>/dev/null | tr -d '\n ' )"
say "RESULT: T4 走完"
