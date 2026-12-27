#!/usr/bin/env bash
# Create a private network before starting either X server. No uplink, route or bridge.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
[[ "$3" == lan || "$3" == https ]]
exec unshare --user --map-current-user --net --keep-caps bash -ceu '
  ip link set lo up
  ip link add wifi-test type dummy
  ip addr add 192.168.77.1/24 dev wifi-test
  ip link set wifi-test up
  test -z "$(ip route show default)"
  exec setpriv --bounding-set=-all --inh-caps=-all --ambient-caps=-all bash "$1/../inbox/replay.sh" "$2" "$3" phone-pairing "$4" "${5:-}"
' -- "$here" "$@"
