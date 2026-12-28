#!/bin/bash
# Source-checkout launcher. Extract tracked bytes, not the CRLF-converted working tree.
set -euo pipefail
umask 077
export PATH=/usr/bin:/bin
repo=$(cd "$(dirname "$0")/../.." && pwd)
kit=$(mktemp -d /tmp/hivebot-kit.XXXXXXXX)
trap 'rm -rf -- "$kit"' EXIT
cp -- "$repo/downloads/Hivebot-Windows-Local.zip" "$kit/source.zip"
manifest="$repo/work/p10-product-polish/windows-local/SHA256SUMS"
expected=$(awk '$2=="Hivebot-Windows-Local.zip" {print $1}' "$manifest")
if ! [[ "$expected" =~ ^[a-f0-9]{64}$ ]] ||
    ! (cd "$kit" && printf '%s  source.zip\n' "$expected" | sha256sum -c --status -); then
  echo 'Hivebot: Windows ZIP missing or inconsistent. Fetch the complete checkout and retry.' >&2
  exit 1
fi
python3 -IB -m zipfile -e "$kit/source.zip" "$kit"
rm -- "$kit/source.zip"
file=DS-Bot-0.4.15-linux-amd64.deb
if [[ -f "$repo/$file" ]]; then ln -s "$repo/$file" "$kit/$file"; fi
/bin/bash "$kit/integrations/windows/setup.sh" "${1:-install}"
