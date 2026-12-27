#!/usr/bin/env bash
# Starts a separate sandboxed Electron profile. No model keys inherited from the shell.
set -euo pipefail
umask 077
app=${1:-"$HOME/.local/opt/hivebot-rakazo"}
root="$(cd "$(dirname "$0")/../.." && pwd)"
if [[ $# -eq 0 && -f "$root/../resources/app/package.json" ]]; then app="$root/.."; fi
/usr/bin/python3 -IB "$root/integrations/rakazo/runtime_check.py" "$app"
home="$HOME/.local/share/hivebot-rakazo"
if [[ -f "$app/resources/app/hive-engine.json" ]]; then home="$home-03"; fi
[[ -x "$app/dsbot" && -f "$app/resources/app/src/rakazo-host.mjs" ]] || {
  printf 'Provide a Hivebot Rakazo build directory as the first argument.\n' >&2
  exit 1
}
mkdir -p "$home"/{shell,workspace,.ds-bot/ui-plugins,tmp}
python3 - "$root/downloads/hivebot-sand.zip" "$home/.ds-bot/ui-plugins" <<'PY'
import sys
from pathlib import Path
from zipfile import ZipFile
with ZipFile(sys.argv[1]) as zipfile:
    for name in ('hivebot-sand/manifest.json','hivebot-motion/manifest.json','hivebot-motion/motion.mjs'):
        target=Path(sys.argv[2])/name
        if not target.exists():
            target.parent.mkdir(mode=0o700,exist_ok=True)
            with target.open('xb') as f:
                f.write(zipfile.read(name))
PY
keep=()
for var in LANG LC_ALL DISPLAY XDG_RUNTIME_DIR XDG_SESSION_TYPE WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS XDG_CURRENT_DESKTOP; do
  if [[ -n "${!var:-}" ]]; then keep+=("$var=${!var}"); fi
done
if [[ -r "${XAUTHORITY:-$HOME/.Xauthority}" ]]; then keep+=("XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}"); fi
if [[ -x /opt/google/chrome/chrome-sandbox ]]; then keep+=("CHROME_DEVEL_SANDBOX=/opt/google/chrome/chrome-sandbox"); fi
app="$(cd "$app" && pwd)"
cd "$home"
exec env -i "${keep[@]}" PATH=/usr/bin:/bin HOME="$home" TMPDIR="$home/tmp" \
  DS_BOT_HOME="$home/.ds-bot" DS_BOT_WORKSPACE="$home/workspace" DS_BOT_SHELL_DATA="$home/shell" \
  DSH_TELEMETRY_DISABLED=1 DS_BOT_TELEMETRY_DISABLED=1 "$app/dsbot"
