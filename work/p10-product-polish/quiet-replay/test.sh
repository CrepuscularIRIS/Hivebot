#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
if [[ $# == 0 ]]; then
  export DISPLAY=:0 WAYLAND_DISPLAY=fake AT_SPI_BUS_ADDRESS=fixture
  export DBUS_SESSION_BUS_ADDRESS=fixture PULSE_SERVER=fixture SESSION_MANAGER=fixture
  export XDG_RUNTIME_DIR=/nonexistent DSH_LITELLM_API_KEY=fixture
  exec bash "$here/run.sh" bash "$0" inside
fi
[[ -z ${DSH_LITELLM_API_KEY+x} && -z ${WAYLAND_DISPLAY+x} ]]
reject(){
  if env "$@" python -B "$here/guard.py" >/dev/null 2>&1; then
    echo "Unexpectedly allowed $1" >&2
    exit 1
  fi
}
reject DISPLAY=:0
reject DISPLAY="$INNER"
reject INNER_AUTH="$XAUTHORITY"
reject XAUTHORITY="$INNER_AUTH" INNER_AUTH="$XAUTHORITY"
reject DBUS_SESSION_BUS_ADDRESS=fixture
reject XDG_RUNTIME_DIR=/nonexistent
reject AT_SPI_BUS_ADDRESS=fixture
reject WAYLAND_DISPLAY=fixture
reject PULSE_SERVER=fixture
reject GSETTINGS_BACKEND=dconf
reject NO_AT_BRIDGE=0
echo 'PASS 11 invalid configurations rejected without sending input'
