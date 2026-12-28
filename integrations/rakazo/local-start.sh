#!/usr/bin/env bash
# Dedicated Linux edition. The ordinary desktop and the standard Rakazo launcher stay intact.
set -euo pipefail
umask 077
root="$(cd "$(dirname "$0")/../.." && pwd)"
app="${1:-$HOME/.local/opt/hivebot-local}"
if [[ $# -eq 0 && -f "$root/../resources/app/package.json" ]]; then app="$root/.."; fi
app="$(cd "$app" && pwd)"
/usr/bin/python3 -IB "$root/integrations/rakazo/runtime_check.py" "$app"
home="$HOME/.local/share/hivebot-local"
if [[ -f "$app/resources/app/hive-engine.json" ]]; then home="$home-03"; fi
for cmd in bwrap xvfb-run Xvfb xauth xdotool xprop; do
  command -v "$cmd" >/dev/null || { echo "Missing $cmd" >&2; exit 1; }
done
if [[ ! -x "$app/hive-deps/bin/fluxbox" && ! -x /usr/bin/fluxbox ]]; then
  echo 'Hive Desk foreground input needs Fluxbox. On Ubuntu run sudo apt-get install fluxbox, then restart Hivebot.' >&2
fi
/usr/bin/python3 -c 'import tkinter,PIL.ImageGrab,gi; gi.require_version("Gtk","3.0"); from gi.repository import Gtk'
test -f "$app/resources/app/src/hive-local.mjs"
mkdir -p "$home"/{shell,workspace,.ds-bot/ui-plugins,tmp}
export HIVE_LOCAL_ROOT="$home" HIVE_LAUNCH_APP="$app" HIVE_LAUNCH_SOURCE="$root"
export HIVE_OUTER_DISPLAY="${DISPLAY:?Run from a graphical Linux session}"
export HIVE_OUTER_AUTH="${XAUTHORITY:-$HOME/.Xauthority}"
export TMPDIR=/tmp
exec xvfb-run -a -s '-screen 0 960x600x24 -nolisten tcp -noreset' /usr/bin/python3 "$app/resources/app/src/workspace.py"
