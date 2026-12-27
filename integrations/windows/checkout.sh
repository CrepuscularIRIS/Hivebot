#!/bin/bash
# Source-checkout launcher. Extract tracked bytes, not the CRLF-converted working tree.
set -euo pipefail
umask 077
export PATH=/usr/bin:/bin
repo=$(cd "$(dirname "$0")/../.." && pwd)
kit=$(mktemp -d /tmp/hivebot-kit.XXXXXXXX)
trap 'rm -rf -- "$kit"' EXIT
python3 -IB -m zipfile -e "$repo/downloads/Hivebot-Windows-Local.zip" "$kit"
file=DS-Bot-0.4.15-linux-amd64.deb
if [[ -f "$repo/$file" ]]; then ln -s "$repo/$file" "$kit/$file"; fi
/bin/bash "$kit/integrations/windows/setup.sh" "${1:-install}"
