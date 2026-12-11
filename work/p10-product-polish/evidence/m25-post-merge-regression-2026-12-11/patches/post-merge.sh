#!/usr/bin/env bash
# PR #68 合并之后：先在主工作区跑全量和 model_check，再在 main 的干净检出上跑入库的验收清单。前后分开跑，不同时。
# 用法：post-merge.sh <合并提交>
set -u
M="$1"; RUN=/tmp/r37-run; R=/tmp/bot-r37-postmerge
cd /home/lingxufeng/bot || exit 2
[ "$(git rev-parse --short=8 HEAD)" = "$M" ] || { echo "主工作区不在 $M 上" >&2; exit 2; }
[ ! -e "$R" ] || { echo "$R 已经有了" >&2; exit 2; }
{ echo "# 主工作区 main $M（带着另一个会话没提交的 3 个文件 15 行：CLAUDE.md、work/LOG.md、PLAN.md）；$(date '+%F %T')；负载 $(cut -d' ' -f1-3 /proc/loadavg)"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$RUN/pytest-main.txt" 2>&1
{ echo "# 主工作区 main $M；$(date '+%F %T')"; bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$RUN/model-check-main.txt" 2>&1
git worktree add --detach /tmp/bot-wt/r37m2 "$M" > "$RUN/wt-m2.out" 2>&1 || { echo "建检出失败"; exit 2; }
bash /tmp/r32-run/accept-run.sh /tmp/bot-wt/r37m2 "$R"
echo "主工作区全量：$(tail -n 2 "$RUN/pytest-main.txt" | tr '\n' ' ')"
echo "model_check：$(tail -n 2 "$RUN/model-check-main.txt" | tr '\n' ' ')"
echo "清单：$(grep -c '' "$R/summary.txt") 行汇总；$(tail -n 3 "$R/run.out" | tr '\n' ' ' | cut -c1-300)"
echo "结束时 Xvfb=$(pgrep -c -x Xvfb) 应用=$(pgrep -c -f '^/[^ ]*/squashfs-root/dsbot( |$)') 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)"
