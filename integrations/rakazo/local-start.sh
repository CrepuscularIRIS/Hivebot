#!/usr/bin/env bash
# Dedicated Linux edition. The ordinary desktop and the standard Rakazo launcher stay intact.
set -euo pipefail
umask 077
app="$(cd "${1:-$HOME/.local/opt/hivebot-local}" && pwd)"
root="$(cd "$(dirname "$0")/../.." && pwd)"
home="$HOME/.local/share/hivebot-local"
for cmd in bwrap xvfb-run Xvfb xauth xdotool xprop; do
  command -v "$cmd" >/dev/null || { echo "Missing $cmd" >&2; exit 1; }
done
/usr/bin/python3 -c 'import tkinter,PIL.ImageGrab,gi; gi.require_version("Gtk","3.0"); from gi.repository import Gtk'
test -f "$app/resources/app/src/hive-local.mjs"
mkdir -p "$home"/{shell,workspace,.ds-bot/ui-plugins,tmp}
export HIVE_LOCAL_ROOT="$home" HIVE_LAUNCH_APP="$app" HIVE_LAUNCH_SOURCE="$root"
export HIVE_OUTER_DISPLAY="${DISPLAY:?Run from a graphical Linux session}"
export HIVE_OUTER_AUTH="${XAUTHORITY:-$HOME/.Xauthority}"
export TMPDIR=/tmp
exec xvfb-run -a -s '-screen 0 960x600x24 -nolisten tcp -noreset' /usr/bin/python3 "$app/resources/app/src/workspace.py"
