#!/bin/bash
# Fresh temporary homes in each act. Keep every failed attempt, never retry a slide.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
app=$(realpath -e "$1")
out=$(realpath -m "$2")
mkdir "$out"
exec > >(tee "$out/timing.txt") 2>&1
python -IB "$here/../../../integrations/rakazo/runtime_check.py" "$app" --windows
python -IB "$here/../../../integrations/windows/navigation.py" "$app"
printf 'Linux Xvfb · loopback responses · no hosted model or human approvals\n'
for i in 1 2 3; do
  start=$SECONDS
  echo "Round $i · Chief and delivery"
  if ! timeout -k 8s 150s bash "$here/../soak/run.sh" "$app" "$out/chief-$i" 1 > "$out/chief-$i.log"; then
    echo "FAIL round $i Chief, inspect chief-$i.log"
    exit 1
  fi
  grep -F 'PASS relaunch, checked all 1 rooms and documents, 0 part changes, 4 tool calls, no replay' "$out/chief-$i/run.txt"
  grep -F 'PASS Host replaced at round 1' "$out/chief-$i/run.txt"
  first=$((SECONDS-start))
  echo "Round $i · mentions, consent and desktop handoff"
  if ! timeout -k 8s 180s bash "$here/../group-cu/replay.sh" "$app" "$out/desk-$i" > "$out/desk-$i.log"; then
    echo "FAIL round $i Hive Desk, inspect desk-$i.log"
    exit 1
  fi
  grep -F 'PASS no file in sibling chat' "$out/desk-$i/run.txt"
  grep -F 'PASS 13 tool calls, no duplicate work on restart' "$out/desk-$i/run.txt"
  for f in chief-$i/{chief,created,delivery-01,returned,document} desk-$i/{mentions,consent,delivery,reopened}; do
    [[ -s "$out/$f.png" ]]
  done
  echo "PASS round $i chief=${first}s desk=$((SECONDS-start-first))s total=$((SECONDS-start))s"
done
(cd "$out";sha256sum {chief,desk}-*/{*.png,run.txt} > SHA256SUMS;sha256sum -c --quiet SHA256SUMS)
echo 'PASS three consecutive runs'
