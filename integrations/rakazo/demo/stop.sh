#!/usr/bin/env bash
set -eu
base="$HOME/.local/share/hivebot-demo"
[[ -e "$base/server.pid" ]] || exit 0
pid=$(cat "$base/server.pid")
[[ "$pid" =~ ^[1-9][0-9]*$ ]] || exit 2
dir=$(cd "$(dirname "$0")" && pwd)
[[ "$(readlink "/proc/$pid/cwd")" == "$base" ]] || exit 2
grep -Fzxq "$dir/server.py" "/proc/$pid/cmdline" || exit 2
kill -TERM "$pid"
flock -w 15 "$base/service.lock" true
