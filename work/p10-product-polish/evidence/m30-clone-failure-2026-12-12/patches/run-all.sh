#!/usr/bin/env bash
# 第 40 轮：在分支提交的干净检出上跑全量、model_check、入库的验收清单（清单的第 11、12 步从这个检出 clone，测到的才是被测的提交）。
# 用法：run-all.sh <检出> <输出目录>。key 只进环境变量（accept-run.sh 读 app/ui/.env），不打印。
set -u
W="$1"; O="$2"; mkdir -p "$O"
[ -z "$(git -C "$W" status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
cd "$W" || exit 2
echo "# $(git rev-parse --short=8 HEAD)（游离检出 $W，跑之前 git status --porcelain 为空）；$(date '+%F %T')；负载 $(cut -d' ' -f1-3 /proc/loadavg)" | tee "$O/driver.out"
{ echo "# $(git rev-parse --short=8 HEAD)；$(date '+%F %T')"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$O/pytest.txt" 2>&1
echo "全量：$(tail -n 2 "$O/pytest.txt" | tr '\n' ' ')  $(date +%T)" | tee -a "$O/driver.out"
{ echo "# $(git rev-parse --short=8 HEAD)；$(date '+%F %T')"; bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$O/model-check.txt" 2>&1
echo "model_check：$(tail -n 2 "$O/model-check.txt" | tr '\n' ' ')  $(date +%T)" | tee -a "$O/driver.out"
bash /tmp/r38-run/accept-run.sh "$W" "$O/accept" > "$O/accept.driver" 2>&1
echo "清单：accept-run rc=$?  $(date +%T)" | tee -a "$O/driver.out"
tail -n 3 "$O/accept.driver" | tee -a "$O/driver.out"
grep -E '和期望一致|不一致' "$O/accept/summary.txt" | tail -n 3 | tee -a "$O/driver.out"
echo "收 $(date +%T)" | tee -a "$O/driver.out"
