#!/usr/bin/env bash
# Two nested X servers, with a WM for real foreground input on the outer desktop.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
app=$(realpath "$1")
out=$(realpath -m "$2")
if [[ ${3:-} == inside ]]; then
  [[ "$DISPLAY" != "$INNER" && "$XAUTHORITY" == /tmp/xvfb-run.*/* && "$INNER_AUTH" == /tmp/xvfb-run.*/* ]]
  wmcmd=$(command -v fluxbox || echo "$app/hive-deps/bin/fluxbox")
  tmp=$(mktemp -d)
  HOME="$tmp" LD_LIBRARY_PATH="$app/hive-deps/lib/x86_64-linux-gnu" "$wmcmd" >"$tmp/wm.log" 2>&1 &
  wm=$!
  trap 'kill "$wm" 2>/dev/null || true; wait "$wm" || true; rm -r -- "$tmp"' EXIT
  sleep .7
  kill -0 "$wm"
  if [[ ${4:-} == chat-pages ]]; then
    python -uB "$here/../chat-pages/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == pages ]]; then
    python -uB "$here/../reply-pages/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == unread ]]; then
    python -uB "$here/../unread-from/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == speech ]]; then
    python -uB "$here/../message-speech/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == pins ]]; then
    python -uB "$here/../message-pins/replay.py" "$app" "$out"
  elif [[ ${4:-} == roster ]]; then
    python -uB "$here/../roster/replay.py" "$app" "$out" "${@:5}"
  elif [[ ${4:-} == sidebar ]]; then
    python -uB "$here/../sidebar/replay.py" "$app" "$out"
  else
    python -uB "$here/inbox.py" "$app" "$out" "${@:4}"
  fi
  exit
fi
mkdir "$out"
unset WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS XDG_CONFIG_HOME XDG_DATA_HOME
export TMPDIR=/tmp
xvfb-run -a -s '-screen 0 960x600x24 -nolisten tcp -noreset' bash -c '
  export INNER=$DISPLAY INNER_AUTH=$XAUTHORITY
  exec xvfb-run -a -s "-screen 0 1320x860x24 -nolisten tcp" bash "$@"
' -- "$here/replay.sh" "$app" "$out" inside "${@:3}" 2>&1 | tee "$out/run.txt"
