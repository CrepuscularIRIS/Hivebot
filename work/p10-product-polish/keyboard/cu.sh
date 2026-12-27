#!/usr/bin/env bash
# Launch with a fresh HOME and two X displays. Reuse the local CU driver's PID guard.
set -eu
app=$(realpath "$1")
out=$(realpath -m "$2")
here=$(cd "$(dirname "$0")" && pwd)
if [[ $# == 2 ]];then
  mkdir "$out"
  export HOME=$(mktemp -d /tmp/hive-cu.XXXXXXXX) TMPDIR=/tmp LANG=C.UTF-8
  trap 'rm -rf -- "$HOME"' EXIT
  unset XDG_CONFIG_HOME XDG_DATA_HOME XDG_CACHE_HOME XDG_STATE_HOME WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS
  xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' bash "$here/cu.sh" "$app" "$out" inside > "$out/actions.txt" 2>&1
  exit
fi
[[ "$HOME" = /tmp/hive-cu.* && "$XAUTHORITY" = /tmp/xvfb-run.*/* ]]
base="$HOME/.local/share/hivebot-local-03"
export PATH="$app/resources/primary-runtime/dependencies/node/bin:$PATH"
wmcmd=$(command -v fluxbox || echo "$app/hive-deps/bin/fluxbox")
LD_LIBRARY_PATH="$app/hive-deps/lib/x86_64-linux-gnu" "$wmcmd" >"$HOME/wm.log" 2>&1 &
wm=$!
stop(){
  if [[ -n "$pid" && "$(readlink /proc/$pid/exe)" = "$app/dsbot" && "$(readlink /proc/$pid/cwd)" = "$base" ]];then
    kill -TERM "$pid"
    wait "$wrapper" || true
  fi
  kill "$wm" || true
}
pid=''
trap stop EXIT
cu(){ timeout 25 node "$here/../local/cu.mjs" "$app" "$@"; }
chord(){ timeout 25 node "$here/chord.mjs" "$app" "$pid" "$1" "$2"; sleep .45; }
snap(){
  sleep .65
  /usr/bin/python3 -c 'from PIL import ImageGrab;import sys;ImageGrab.grab().save(sys.argv[1])' "$out/$1.png"
}
sleep .6
: >"$HOME/live.log"
"$app/hivebot/integrations/rakazo/local-start.sh" "$app" >"$HOME/live.log" 2>&1 &
wrapper=$!
for i in {1..120};do
  grep -q 'team window shown' "$HOME/live.log" && break
  kill -0 "$wrapper"
  sleep .4
done
sleep 1.5
pid=$(xdotool search --name 'Chief — DS Bot' getwindowpid |head -1)
[[ -n "$pid" && "$(readlink /proc/$pid/exe)" = "$app/dsbot" ]]
[[ "$(readlink /proc/$pid/cwd)" = "$base" ]]
grep -E '^DS Bot: start window: (engine took|team took|team window shown)' "$HOME/live.log"
expect_view(){
  for i in {1..5}; do
    snap "$1"
    text=$(tesseract "$out/$1.png" stdout --psm 11 2>/dev/null)
    if grep -Eiq "$2" <<<"$text"; then echo "PASS $1 ($2)"; return; fi
  done
  echo "Missing $2 in $1" >&2
  exit 1
}
cu 212,70 wait:500 105,176
expect_view ready 'Dedicated Linux desktop'
cu 1043,94 wait:660 1050,173 wait:540 650,370 key:d key:r key:a key:f key:t
snap draft
cu key:Tab
snap tab
if [[ "${BEFORE:-}" == 1 ]];then
  cu key:Escape
  snap escape
  exit 0
fi
chord shift Tab
cu key:End key:s
snap reverse
cu key:Escape
snap warning
cu key:Escape
snap cancel
chord ctrl n
snap new
cu key:c key:h key:e key:c key:k key:Tab key:2 key:0 key:2 key:7 key:minus key:0 key:1 key:minus key:0 key:5
snap due
cu key:Tab
snap save
cu key:Return
snap saved
chord shift Escape
snap released
cu 1050,173
snap locked
cu key:Escape
snap closed
/usr/bin/python3 - "$base/workspace/Hive Desk/board.json" <<'PY'
import json,sys
tasks=json.load(open(sys.argv[1]))['tasks']
assert tasks==[dict(title='check',date='2027-01-05',state=0)],tasks
print('PASS only the dated task persisted',tasks)
PY
/usr/bin/python3 "$here/views.py" "$out"
