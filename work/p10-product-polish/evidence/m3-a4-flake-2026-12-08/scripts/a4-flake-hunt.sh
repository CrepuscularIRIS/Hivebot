#!/usr/bin/env bash
# a4-flake-hunt.sh —— 连跑 fresh-boot.sh，抓 A4-worker 偶发判失败（K-019），并记下每次 worker 是怎么写结果文件的。
#
# 用法：bash a4-flake-hunt.sh [次数=12] [仓库=自动] [输出目录=当前目录]
#
# 每次运行：
#   - fresh-boot.sh 的完整输出存 run<N>.txt；
#   - 跑完立刻对同一个 home 做 --a4-trace，存 run<N>-trace.jsonl（下一次运行会重建 home，所以要在那之前读）；
#   - 汇总行写 hunt.log：run<N> rc=<退出码> <evidence 行> writes=<非主会话里写结果文件用的工具名> <秒数>。
# 遇到 A4-worker 不是 PASS（或整轮失败）就停：现场由 fresh-boot.sh 自己保留在 <试验目录>/a4-fail-scenes/。
# 基线守卫在 fresh-boot.sh 里：试验目录里的 DS-Bot 不是当前基线时第一轮就会被拒。
set -uo pipefail
N="${1:-12}"
REPO="${2:-$(cd "$(dirname "$0")/../../../../.." && pwd)}"
OUT="${3:-$(pwd)}"
TRIAL="${DSBOT_TRIAL:-/tmp/dsbot-trial}"
mkdir -p "$OUT"
: > "$OUT/hunt.log"
fails=0
for i in $(seq 1 "$N"); do
  t0=$(date +%s)
  env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR -u ELECTRON_RUN_AS_NODE \
    bash "$REPO/scripts/fresh-boot.sh" > "$OUT/run$i.txt" 2>&1
  rc=$?
  DSBOT_TRIAL="$TRIAL" python3 "$REPO/scripts/fresh_boot_evidence.py" --a4-trace > "$OUT/run$i-trace.jsonl" 2>/dev/null
  ev=$(grep -m1 '^evidence: ' "$OUT/run$i.txt" | sed 's/^evidence: //')
  result=$(grep -m1 '^RESULT: ' "$OUT/run$i.txt")
  writes=$(python3 - "$OUT/run$i-trace.jsonl" <<'PY'
import json, sys
names = []
for line in open(sys.argv[1], encoding="utf-8"):
    try:
        e = json.loads(line)
    except ValueError:
        continue
    if e.get("main"):
        continue
    names += [c["name"] + ("" if c["recognized"] else "(?)") for c in e.get("marker_calls", [])]
print(",".join(names) if names else "-")
PY
)
  echo "run$i rc=$rc ${ev:-<没有 evidence 行>} writes=$writes $(( $(date +%s) - t0 ))s | $result" >> "$OUT/hunt.log"
  if [ "$rc" -ne 0 ] || ! printf '%s' "${ev:-}" | grep -q 'A4-worker=PASS'; then
    fails=$((fails + 1))
    echo "run$i: A4-worker 不是 PASS 或整轮失败——停在这里，现场在 $TRIAL/a4-fail-scenes/" >> "$OUT/hunt.log"
    break
  fi
done
echo "hunt: $i 次运行，A4-worker 不是 PASS 的 $fails 次" >> "$OUT/hunt.log"
cat "$OUT/hunt.log"
[ "$fails" -eq 0 ]
