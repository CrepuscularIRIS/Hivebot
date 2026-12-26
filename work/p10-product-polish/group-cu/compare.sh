#!/usr/bin/env bash
# Use clean, trusted local checkouts. Do not publish or vendor the upstream bundle.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
rakazo=$(realpath "$1")
ds=$(realpath "$2")
[[ $(git -C "$rakazo" rev-parse HEAD) == ed5775f18219387c9f31d97cae4e241a1c96ea2e ]]
[[ -z $(git -C "$rakazo" status --porcelain) ]]
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact \
  esbuild@0.28.2 croner@10.0.1 zod@4.6.7 @orpc/contract@1.17.4
NODE_PATH="$scratch/node_modules" "$scratch/node_modules/.bin/esbuild" \
  "$rakazo/packages/core/src/composer/composer-mentions.ts" --bundle --format=esm \
  --platform=node --alias:@rakazo/contracts="$rakazo/packages/contracts/src/index.ts" \
  --outfile="$scratch/mentions.mjs"
node "$here/compare.mjs" "$scratch/mentions.mjs" "$ds"
