#!/bin/bash
# Installed beside live.py in a private application tree. Keep native Shell data.
set -euo pipefail
umask 077
here="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
export DS_BOT_SHELL_DATA="${DS_BOT_SHELL_DATA:-$HOME/.config/DS Bot}"
export DS_BOT_TELEMETRY_DISABLED=1 DSH_TELEMETRY_DISABLED=1
export HIVE_OUTER_DISPLAY="${DISPLAY:?Desktop login required}"
export HIVE_OUTER_AUTH="${XAUTHORITY:-$HOME/.Xauthority}"
if [[ -f /opt/google/chrome/chrome-sandbox ]]; then
  export CHROME_DEVEL_SANDBOX=/opt/google/chrome/chrome-sandbox
fi
cd "$HOME"
spaces="$here/../resources/app/src/hive_spaces.py"
if [[ -f "$spaces" && -f "$HOME/.hive-ready" && ( "${HOME##*/}" == preview || "${HOME##*/}" == team ) ]]; then
  exec /usr/bin/python3 -IB "$spaces" run "$@"
fi
exec /usr/bin/xvfb-run -a -s '-screen 0 960x600x24 -nolisten tcp -noreset' /usr/bin/python3 -I -B "$here/live.py" "$@"
