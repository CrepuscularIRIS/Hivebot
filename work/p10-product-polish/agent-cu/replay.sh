#!/usr/bin/env bash
# CDP drives an isolated DS-Bot window. Only DSH drives the nested GTK app.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
app=$(realpath "$1")
out=$(realpath -m "$2")
mkdir "$out"
bash "$here/../quiet-replay/run.sh" python -uB "$here/agent.py" "$app" "$out" 2>&1 | tee "$out/run.txt"
