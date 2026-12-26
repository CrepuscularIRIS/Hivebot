#!/usr/bin/env bash
# CDP drives an isolated DS-Bot window. The model responds over loopback.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
app=$(realpath "$1")
out=$(realpath -m "$2")
mkdir "$out"
bash "$here/../quiet-replay/run.sh" python -uB "$here/stop.py" "$app" "$out" 2>&1 | tee "$out/run.txt"
