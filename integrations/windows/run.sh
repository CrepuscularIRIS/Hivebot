#!/bin/bash
set -euo pipefail
umask 077
root="$HOME/.local/share/hivebot-win"
app=$(cd "$(dirname "$0")/.." && pwd -P)
profile="$root/team"
if [[ "$1" == preview ]]; then
  profile="$root/preview"
fi
# Keep the WSLg display. Never inherit a development key, shell profile or DSH home.
clean=(/usr/bin/env -i HOME="$profile" PATH=/usr/bin:/bin TMPDIR=/tmp LANG=zh_CN.UTF-8
  DISPLAY="${DISPLAY:?WSLg required}" XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}")
for var in XDG_RUNTIME_DIR DBUS_SESSION_BUS_ADDRESS USER LOGNAME; do
  if [[ -n ${!var:-} ]]; then clean+=("$var=${!var}"); fi
done
cd "$profile"
[[ -f .hive-ready ]] || { echo 'Run Install-Hivebot.cmd first.'; exit 1; }
if [[ "$1" == keys ]]; then
  "${clean[@]}" /usr/bin/python3 -IB "$app/resources/app/src/hive_spaces.py" keys
  exec "${clean[@]}" /usr/bin/python3 -I -B "$app/launch/keys.py"
fi
if [[ -n ${HIVE_OPEN_LINK:-} ]]; then
  exec "${clean[@]}" /bin/bash "$app/launch/start.sh" --open-link "$HIVE_OPEN_LINK"
fi
exec "${clean[@]}" /bin/bash "$app/launch/start.sh"
