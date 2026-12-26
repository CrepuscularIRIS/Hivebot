#!/usr/bin/env bash
# Test-only. The temporary network has only lo and no route to other machines.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
unshare -Un --map-current-user --keep-caps bash -euc '
  ip link set lo up
  ip addr add 203.0.113.10/32 dev lo
  test -z "$(ip route show default)"
  test "$(readlink /proc/self/ns/net)" != "$(readlink /proc/1/ns/net)"
  # The port range is scoped to the new namespace. Shed setup capabilities
  # before Xvfb, the desktop, or the temporary HTTPS server start.
  echo 443 > /proc/sys/net/ipv4/ip_unprivileged_port_start
  exec setpriv --ambient-caps=-all --inh-caps=-all bash "$1/../inbox/replay.sh" "$2" "$3" web-watch "${@:4}"
' replay "$here" "$@"
