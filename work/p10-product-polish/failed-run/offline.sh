#!/bin/bash
# Scope all network changes to this test. Only an empty private namespace is valid.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
exec unshare --user --net --map-current-user --keep-caps bash -ec '
  export PATH=/usr/sbin:/usr/bin:$PATH
  [[ $(readlink /proc/self/ns/net) != "$5" && -n "$5" ]]
  [[ $(ip -o link show | cut -d: -f2) == " lo" ]]
  [[ -z $(ip -o addr show) ]]
  ip link set lo up
  ip link add replay0 type dummy
  ip addr add 192.0.2.1/32 dev replay0
  ip link set replay0 up
  [[ ! -e "$4" ]]
  # Only this controller may change the temporary interface. Drop inherited
  # capabilities for the test driver, bubblewrap, the desktop and all Bots.
  PATH="$1" /usr/bin/setpriv --ambient-caps=-all --inh-caps=-all \
    /bin/bash "$2/../inbox/replay.sh" "$3" "$4" failed-run offline "$5" &
  child=$!
  for action in del add; do
    while [[ ! -f "$4/$action.request" ]]; do
      if ! kill -0 "$child" 2>/dev/null; then wait "$child"; exit 1; fi
      sleep 0.1
    done
    ip addr "$action" 192.0.2.1/32 dev replay0
    touch "$4/$action.ready"
  done
  wait "$child"
' -- "$PATH" "$here" "$1" "$2" "$(readlink /proc/self/ns/net)"
