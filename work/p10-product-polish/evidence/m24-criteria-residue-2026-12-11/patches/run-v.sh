#!/usr/bin/env bash
# 在干净的检出上跑全量、model_check 和复核返修的变异（前后分开）。用法：run-v.sh <检出> <输出目录>
set -u
REPO="$1"; R="$2"; mkdir -p "$R"
cd "$REPO" || exit 2
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; git status --short | head >&2; exit 2; }
HEAD="$(git rev-parse --short=8 HEAD)"
{ echo "# 被测提交 $HEAD（游离检出 $REPO，跑之前 git status --porcelain 为空）；$(date '+%F %T')；负载 $(cut -d' ' -f1-3 /proc/loadavg)"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$R/pytest.txt" 2>&1
{ echo "# 被测提交 $HEAD；$(date '+%F %T')"
  bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$R/model-check.txt" 2>&1
python3 /tmp/r37-run/mutate-r37v.py "$REPO" "$R/mut-r37v.txt" > "$R/mut-r37v.log" 2>&1
echo "全量：$(tail -n 2 "$R/pytest.txt" | tr '\n' ' ')"
echo "model_check：$(tail -n 2 "$R/model-check.txt" | tr '\n' ' ')"
echo "变异：$(tail -n 2 "$R/mut-r37v.txt" | tr '\n' ' ')"
echo "检出是否干净：[$(git status --porcelain | head -n 3)] 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)"
