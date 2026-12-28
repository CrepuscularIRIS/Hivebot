#!/usr/bin/env bash
# Run a command unchanged. Preserve exit status and sample counters, never process names.
set -euo pipefail
out=$1
shift
test ! -e "$out"
group="/sys/fs/cgroup$(awk -F: '$1=="0"{print $3}' /proc/self/cgroup)/memory.events"
read_counter(){
  if [[ -r $1 ]]; then awk '$1=="oom_kill"{print $2}' "$1"; else echo na; fi
}
sample(){
  echo "$(date -u +%FT%TZ) $(awk '/^MemAvailable:/{print $2}' /proc/meminfo) $(df -Pk /dev/shm | awk 'END{print $4}') $(read_counter "$group") $(read_counter /proc/vmstat)" >> "$out"
}
printf 'UTC available_KiB shm_free_KiB local_oom_kill system_oom_kill\n' > "$out"
sample
(while sleep 10; do sample; done) &
sampler=$!
finish(){
  kill "$sampler" 2>/dev/null || true
  wait "$sampler" || true
  sample
}
trap finish EXIT
"$@"
