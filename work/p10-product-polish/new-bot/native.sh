#!/usr/bin/env bash
# Check the installed picker and download service with DS-Bot's pinned tests.
set -euo pipefail
app=$(realpath "$1")
repo=$(realpath "$2")
staged=$(mktemp -d)
trap 'rm -r -- "$staged"' EXIT
mkdir "$staged/test"
ln -s "$app/resources/app/src" "$staged/src"
for name in picker downloads; do
  git -C "$repo" show "e818174f1d48b06150989ee21239c2ed5bf05e66:app/test/$name.test.mjs" > "$staged/test/$name.test.mjs"
done
node --test "$staged/test/"*.test.mjs
