#!/usr/bin/env bash
# Run under a new outer Xvfb. The app starts a second, separate Xvfb for the desk.
set -eu
app=$(realpath "${1:?app}")
out=$(realpath -m "${2:?empty output directory}")
here=$(cd "$(dirname "$0")" && pwd)
if [[ "${3:-}" != 'inside' ]];then
  mkdir "$out"
  export HOME=$(mktemp -d /tmp/hive-cu.XXXXXXXX) TMPDIR=/tmp LANG=C.UTF-8
  trap 'rm -rf -- "$HOME"' EXIT
  unset XDG_CONFIG_HOME XDG_DATA_HOME XDG_CACHE_HOME XDG_STATE_HOME WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
  xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' bash "$here/replay.sh" "$app" "$out" inside > "$out/actions.log" 2>&1
  exit
fi
[[ "$HOME" = /tmp/hive-cu.* && "$XAUTHORITY" = /tmp/xvfb-run.*/* ]]
base="$HOME/.local/share/hivebot-local"
if [[ -f "$app/resources/app/hive-engine.json" ]]; then base="$base-03"; fi
export PATH="$app/resources/primary-runtime/dependencies/node/bin:$PATH"
wmcmd=$(command -v fluxbox || echo "$app/hive-deps/bin/fluxbox")
LD_LIBRARY_PATH="$app/hive-deps/lib/x86_64-linux-gnu" "$wmcmd" >"$HOME/wm.log" 2>&1 &
wm=$!
sleep .7
cu(){ timeout 25 node "$here/cu.mjs" "$app" "$@"; }
snap(){
  sleep .6
  /usr/bin/python3 -c 'from PIL import ImageGrab;import sys;ImageGrab.grab().save(sys.argv[1])' "$out/$1.png"
}
start(){
  : >"$HOME/live.log"
  "$app/hivebot/integrations/rakazo/local-start.sh" "$app" >"$HOME/live.log" 2>&1 &
  wrapper=$!
  for i in {1..90};do
    grep -q 'team window shown' "$HOME/live.log" && break
    if ! kill -0 "$wrapper";then tail "$HOME/live.log";exit 1;fi
    sleep .4
  done
  sleep 1.5
  pid=$(xdotool search --name 'Chief — DS Bot' getwindowpid |head -1)
  [[ -n "$pid" && "$(readlink /proc/$pid/exe)" = "$app/dsbot" ]]
  [[ "$(readlink /proc/$pid/cwd)" = "$base" ]]
  grep -E '^DS Bot: start window: (engine took|team took|team window shown)' "$HOME/live.log"
}
stop(){
  if [[ -n "${pid:-}" && "$(readlink /proc/$pid/exe)" = "$app/dsbot" && "$(readlink /proc/$pid/cwd)" = "$base" ]];then
    kill -TERM "$pid"
    wait "$wrapper" || true
  fi
  pid=''
}
trap 'stop; kill "$wm" || true' EXIT
start
ffmpeg -loglevel error -f x11grab -framerate 20 -draw_mouse 1 -video_size 1320x836 -i "$DISPLAY"+0,0 -an -c:v libx264 -threads 3 -crf 18 -pix_fmt yuv420p -movflags +faststart "$out/desktop.mp4" &
video=$!
trap 'kill -INT "$video" || true;stop; kill "$wm" || true' EXIT
sleep .8
cu 212,70 wait:550 105,176 wait:850 1061,89 wait:360 1053,176 wait:430 605,368 'text:Release check' key:Return
cu 426,389 wait:500 736,389 wait:480 1053,176 wait:430 605,368 'text:Prepare slides' key:Return
snap board
cu 420,172
snap calendar
cu 345,172 wait:380 'text:Verified via CU' wait:550 1026,695 wait:550 911,94
snap notes
cu 252,172 wait:440 940,174 wait:720 530,370 'text:cat board.json' key:Return
snap terminal
cu 'text:exit' key:Return wait:550 1049,89 wait:340 1122,92 wait:650 61,245 wait:670 905,148 wait:460 978,213
snap preview
sleep .6
kill -INT "$video"
wait "$video" || true
trap 'stop;kill "$wm" || true' EXIT
cu 190,245 wait:830 'text:ls -a' key:Return
snap files
cu 58,293
snap browser
cu 191,293 wait:470 1075,201
snap ready
cu 1175,96 wait:460 105,175 wait:750 1034,89
snap pause
cu 975,90
snap resume
cu 1122,92 wait:500 191,293 wait:450 1075,201 wait:420 1175,96
stop
start
cu 212,70 wait:500 105,176
snap restart
# Drive the inner app directly via the same CuaDriver DS ships with.
inner(){ tr '\0' '\n' <"/proc/$pid/environ" |sed -n "s/^HIVE_CU_$1=//p"; }
DISPLAY="$(inner DISPLAY)" XAUTHORITY="$(inner AUTH)" DESK=1 cu 870,48 wait:400 'text:After restart' key:Return
snap direct
/usr/bin/python3 "$here/verify.py" "$base/workspace/Hive Desk"
cu 1057,88 wait:420 345,172 wait:380 258,751
# The Linux CU type_text backend reports success for Unicode even when Chromium gets no input.
# Supply a test clipboard on the outer Xvfb only. CU focuses the field and submits it.
echo 'Chinese input via temporary Xvfb clipboard + xdotool paste'
/usr/bin/python3 -c 'import tkinter as tk;r=tk.Tk();r.withdraw();r.clipboard_clear();r.clipboard_append("中文输入");r.after(3000,r.destroy);r.mainloop()' &
clip=$!
sleep .45
xdotool key ctrl+v
cu key:Return wait:650
snap chinese
cu 1045,89 wait:360 784,93 410,319
snap ask
/usr/bin/python3 - "$base/workspace/Hive Desk" <<'PY'
from pathlib import Path
import sys,json
from PIL import Image
root=Path(sys.argv[1])
assert '中文输入' in json.loads((root/'board.json').read_text())['note']
assert len(list(root.glob('Screen-*.png')))==2
assert any((218,51,64) in Image.open(f).convert('RGB').getdata() for f in root.glob('Screen-*.png'))
print('PASS · Chinese text and marked local screenshot')
PY
cu 65,512 wait:350 95,575 'text:Show the team board' 34,619
snap clips
grep -q 'Show the team board' "$base/saved-excerpts.json"
echo 'PASS · saved excerpt persisted'
