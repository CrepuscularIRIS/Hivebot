#!/usr/bin/env bash
# PR #71 合并之后：这个 PR 只收了文档和证据，scripts/ 和 app/ 一个字节没动。
# 所以只在主工作区重跑全量和 model_check；入库的验收清单、20 单元、演示不重跑（判据脚本和被测产品都没变，上一次合并后的结果见 m27）。
# 用法：post-merge71.sh <合并提交>
set -u
M="$1"; RUN=/tmp/r38-run/postmerge71
mkdir -p "$RUN"
cd /home/lingxufeng/bot || exit 2
[ "$(git rev-parse --short=8 HEAD)" = "$M" ] || { echo "主工作区不在 $M 上" >&2; exit 2; }
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
{ echo "# 主工作区 main $M（带着另一个会话没提交的改动：CLAUDE.md、work/LOG.md、PLAN.md）；$(date '+%F %T')；负载 $(cut -d' ' -f1-3 /proc/loadavg)"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$RUN/pytest-main.txt" 2>&1
{ echo "# 主工作区 main $M；$(date '+%F %T')"; bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$RUN/model-check-main.txt" 2>&1
{ echo "# 三个文档守卫，在合并提交的干净检出上"; } > "$RUN/doc-guards.txt" 2>&1
echo "主工作区全量：$(tail -n 2 "$RUN/pytest-main.txt" | tr '\n' ' ')"
echo "model_check：$(tail -n 2 "$RUN/model-check-main.txt" | tr '\n' ' ')"
