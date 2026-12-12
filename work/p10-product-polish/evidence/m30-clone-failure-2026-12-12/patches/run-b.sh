#!/usr/bin/env bash
# 第 40 轮第二个提交（bf8fbe82）的核对：干净检出上全量、model_check，再跑文档脚本的核对。用法：run-b.sh <检出> <输出目录>
set -u
W="$1"; O="$2"; mkdir -p "$O"
cd "$W" || exit 2
[ -z "$(git status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
echo "# $(git rev-parse --short=8 HEAD)（游离检出 $W，跑之前 git status --porcelain 为空）；$(date '+%F %T')；负载 $(cut -d' ' -f1-3 /proc/loadavg)" | tee "$O/driver.out"
{ echo "# $(git rev-parse --short=8 HEAD)；$(date '+%F %T')"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$O/pytest.txt" 2>&1
echo "全量：$(tail -n 2 "$O/pytest.txt" | tr '\n' ' ')  $(date +%T)" | tee -a "$O/driver.out"
{ echo "# $(git rev-parse --short=8 HEAD)；$(date '+%F %T')"; bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$O/model-check.txt" 2>&1
echo "model_check：$(tail -n 2 "$O/model-check.txt" | tr '\n' ' ')  $(date +%T)" | tee -a "$O/driver.out"
bash /tmp/r39-run/r40-run/verify-r40.sh "$W" "$O/verify" 2>&1 | tail -n 4 | tee -a "$O/driver.out"
