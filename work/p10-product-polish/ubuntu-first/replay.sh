#!/usr/bin/env bash
# Use a disposable Linux build of the Native suite. Never pass an installed user profile.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
native="$here/../../../integrations/windows-native"
exe=$(realpath "$1")
out=$(realpath -m "$2")
test -x "$exe"
mkdir -m 700 "$out"
bash "$here/../quiet-replay/test.sh" | tee "$out/guard.log"
run_case() {
    local name=$1 script=$2
    shift 2
    if ! bash "$here/../quiet-replay/run.sh" python -IB "$script" "$out/$name" "$exe" "$@" > "$out/$name.log" 2>&1; then
        echo "Failed $name. See $out/$name.log" >&2
        return 1
    fi
    grep '^PASS' "$out/$name.log"
}
run_case click "$native/crew_smoke.py" --x11-click
run_case team "$here/team_desk.py"
