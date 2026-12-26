#!/usr/bin/env bash
# Test processes only. Never use the login display, speech service or user preferences.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
home=$(mktemp -d /tmp/hive-replay.XXXXXXXX)
trap 'rm -rf -- "$home"' EXIT
mkdir -m 700 "$home/run"
env -i PATH="$PATH" LANG=C.UTF-8 TMPDIR=/tmp HOME="$home" \
  XDG_RUNTIME_DIR="$home/run" GSETTINGS_BACKEND=memory NO_AT_BRIDGE=1 \
  DBUS_SESSION_BUS_ADDRESS="unix:path=$home/run/no-bus" \
  PULSE_SERVER="unix:$home/run/no-audio" \
  xvfb-run -a -s '-screen 0 960x600x24 -nolisten tcp -noreset' bash -c '
    export INNER=$DISPLAY INNER_AUTH=$XAUTHORITY
    exec xvfb-run -a -s "-screen 0 1320x860x24 -nolisten tcp" python -B "$@"
  ' -- "$here/guard.py" "$@"
