#!/usr/bin/env bash
# Use separate, trusted source trees. NODE_PATH should contain TypeScript.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
prev=${PREV:-6e903f56568364c10c73b846440f2476b17683dc}
next=${NEXT:-fcdef2835cbf3aa2481590c3e8e07edf5df28f21}
out=$(mktemp -d)
trap 'rm -r -- "$out"' EXIT
cp "$here/../../rakazo/contracts.cjs" "$out/"
check_tree(){
  local tree="$1" rev="$2"
  test "$(git -C "$tree" rev-parse HEAD)" = "$rev"
  test -z "$(git -C "$tree" status --porcelain --untracked-files=no)"
  (cd "$tree"; node scripts/feature-map/parity.mjs --json) > "$out/$rev.json"
  (cd "$tree"; node "$out/contracts.cjs" .)
  cut -f1 "$out/rpc.tsv" > "$out/$rev.names"
  echo "$rev"
}
check_tree "$1" "$prev"
check_tree "$2" "$next"
cmp "$out/$prev.json" "$out/$next.json"
cmp "$out/$prev.names" "$out/$next.names"
cmp "$1/apps/exact/src/share/share.contract" "$2/apps/exact/src/share/share.contract"
cmp "$1/apps/mobile/app/share.tsx" "$2/apps/mobile/app/share.tsx"
node -e 'const {areas,drift}=require(process.argv[1]);console.log("Same inventory", areas.flatMap(a=>a.features).length, "features", drift.length, "route findings. Same share contract and mobile entry.")' "$out/$next.json"
echo "Additional operation names since ed5775f"
LC_ALL=C comm -13 <(cut -f1 "$here/../../rakazo/rpc.tsv" | LC_ALL=C sort) <(LC_ALL=C sort "$out/$next.names")
