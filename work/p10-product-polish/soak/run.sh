#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
app=$(realpath "$1")
out=$(realpath -m "$2")
mkdir "$out"
bash "$here/../quiet-replay/run.sh" python -uB "$here/desktop.py" "$app" "$out" "${3:-20}" 2>&1 | tee "$out/run.txt"
