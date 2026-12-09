#!/usr/bin/env bash
# T5：DS-Bot 已经自动下载了 0.4.9 之后，在它自己的设置里关掉「自动更新」，退出时还会不会换掉 0.4.7。
# 这台机器没有 libfuse2，照 T3 用 APPIMAGE_EXTRACT_AND_RUN=1 代替挂载。只负责启动和等到「下载完成」，
# 后面的界面操作另做（gh.mjs），最后由 t5-end.sh 退出并清点。
# 用法：bash t5.sh <试验目录> <显示号> <CDP 端口>
set -u
T="$1"; DISP="$2"; PORT="$3"; H="$T/home"; APP=DS-Bot-0.4.7-linux-x86_64.AppImage
SRC=/tmp/bot-demo-047/$APP; GH=/tmp/k017/gh.mjs; LOG="$T/timeline.log"
rm -rf "$T"; mkdir -p "$H/tmp" "$H/run" "$T/shots"; chmod 700 "$T"
cp "$SRC" "$H/$APP" && chmod +x "$H/$APP"
user() { env -i HOME="$H" PATH=/usr/bin:/bin LANG=C.UTF-8 DISPLAY="$DISP" TMPDIR="$H/tmp" XDG_RUNTIME_DIR="$H/run" DBUS_SESSION_BUS_ADDRESS="unix:path=$H/run/no-bus" XDG_SESSION_TYPE=x11 "$@"; }
say() { printf '%s  %s\n' "$(date +%T)" "$*" | tee -a "$LOG"; }
pending() { du -sb "$H/.cache/dsbot-updater/pending" 2>/dev/null | cut -f1; }
images() { (cd "$H" && for f in *.AppImage; do [ -e "$f" ] && echo "$f $(stat -c %s "$f") $(sha256sum "$f" | cut -c1-16)"; done | tr '\n' ';'); }
pgrep -f "^Xvfb $DISP( |$)" >/dev/null || { setsid nohup Xvfb "$DISP" -screen 0 1320x860x24 >/dev/null 2>&1 & sleep 1; }
say "== 开始：home 里的 AppImage：$(images)"
say "== 第一次启动（直接运行 AppImage；APPIMAGE_EXTRACT_AND_RUN=1 代替 FUSE 挂载）"
user APPIMAGE_EXTRACT_AND_RUN=1 bash --noprofile --norc -c 'setsid nohup "$HOME/'"$APP"'" --remote-debugging-port='"$PORT"' > "'"$T/launch.log"'" 2>&1 < /dev/null & sleep 1; echo launched'
for i in $(seq 1 240); do curl -s "http://127.0.0.1:$PORT/json/list" 2>/dev/null | grep -q '"page"' && break; sleep 0.5; done
sleep 2; node "$GH" "$PORT" click - 'Turn all off' >/dev/null 2>&1; sleep 1; node "$GH" "$PORT" click - 'Continue' >/dev/null 2>&1
t0=$(date +%s); last=""
while :; do now=$(( $(date +%s) - t0 )); [ "$now" -le 200 ] || break
  txt="$(node "$GH" "$PORT" text - 6000 2>/dev/null | tr '\n' ' ')"; p="$(pending)"; [ -n "$p" ] || p=无
  state="更新框=$(printf '%s' "$txt" | grep -o -E 'DS Bot [0-9.]+ is out|has finished downloading[^.]*\.|Restart now' | head -n 1) 下载目录=$p"
  if [ "$state" != "$last" ]; then say "[T+$now""s] $state"; last="$state"; fi
  case "$state" in *"has finished downloading"*) break ;; esac
  sleep 3
done
node "$GH" "$PORT" shot - "$T/shots/t5-01-downloaded.png" >/dev/null 2>&1
say "== 下载完成的对话框已经出现，界面留着（CDP $PORT）；偏好文件：$(cat "$H/.config/DS Bot/update-prefs.json" 2>/dev/null | tr -d '\n ' )"
