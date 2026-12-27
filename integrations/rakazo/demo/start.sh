#!/usr/bin/env bash
# A dedicated remote desktop. Never export the caller's DISPLAY, bus or profile.
set -euo pipefail
umask 077
dir=$(cd "$(dirname "$0")" && pwd)
app=$(realpath -e "${1:?pass the installed Hivebot Local directory}")
test -x "$app/dsbot" && test -f "$app/resources/app/hive-engine.json" || exit 2
test -f "$dir/node_modules/@novnc/novnc/core/rfb.js" || { echo "Run npm ci --prefix $dir --ignore-scripts"; exit 2; }
py=$(command -v python3)
"$py" -c 'import aiohttp'
for cmd in x11vnc xvfb-run Xvfb xauth flock; do command -v "$cmd" >/dev/null; done
profile="$HOME/.local/share/hivebot-demo"
mkdir -p "$profile/.local/share" "$profile/data"
# Chromium needs short Unix socket paths. workspace.py resolves this link.
link="$profile/.local/share/hivebot-local-03"
if [[ ! -e "$link" ]]; then ln -s "$profile/data" "$link"; fi
[[ "$(realpath "$link")" == "$profile/data" ]] || exit 2
chmod 700 "$profile"
cd "$profile"
exec flock --nonblock --close "$profile/service.lock" /usr/bin/env -i HOME="$profile" PATH=/usr/bin:/bin LANG=zh_CN.UTF-8 \
  DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent PULSE_SERVER=unix:/nonexistent \
  /usr/bin/xvfb-run -a -s '-screen 0 1366x820x24 -nolisten tcp -noreset' \
  "$py" "$dir/server.py" "$app"
