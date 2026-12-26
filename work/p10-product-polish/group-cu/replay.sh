#!/usr/bin/env bash
# CDP drives an isolated DS-Bot window. Only DSH drives the nested GTK app.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
app=$(realpath "$1")
out=$(realpath -m "$2")
mkdir "$out"
unset WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS XDG_CONFIG_HOME XDG_DATA_HOME
export TMPDIR=/tmp
xvfb-run -a -s '-screen 0 960x600x24 -nolisten tcp -noreset' bash -c '
  export INNER=$DISPLAY INNER_AUTH=$XAUTHORITY
  exec xvfb-run -a -s "-screen 0 1320x860x24 -nolisten tcp" python -uB "$@"
' -- "$here/group.py" "$app" "$out" 2>&1 | tee "$out/run.txt"
