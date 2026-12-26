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
expect_view first 'Explore Hive Desk'
cu 508,242
expect_view opened 'Dedicated Linux desktop'
cu 1050,173
expect_view locked 'view only'
cu key:Escape
expect_view back 'Explore Hive Desk'
cu 505,199
expect_view settings 'Providers|Add a provider'
echo 'PASS Chief → view-only desktop → back → original provider settings'
