#!/usr/bin/env bash
# PR #72 合并之后的回测（第二版）：主工作区的暂存区里有另一个会话的改动（10 个文件），ff-main.py 按规矩停下，
# 所以这一遍全在合并提交的干净检出上跑：全量、model_check、三个文档守卫。主工作区快进之后不必再跑（树相同）。
# 入库的验收清单、20 单元、演示不重跑：scripts/lib、scripts/demo、app 一个字节没动（git diff --stat 1f3f874c..ed3b560e -- scripts/lib scripts/demo app 为空）；
# 演示 3 遍这一轮已经在合并前的 1f3f874c 的干净检出上跑过（m28）。
# 用法：post-merge72b.sh <合并提交>
set -u
M="$1"; RUN=/tmp/r39-run/postmerge72; mkdir -p "$RUN"
cd /home/lingxufeng/bot || exit 2
W=/tmp/bot-wt/r39m
git worktree remove --force "$W" 2>/dev/null
git worktree add --detach "$W" "$M" > /dev/null 2>&1 || { echo "开不出干净检出" >&2; exit 2; }
[ "$(git -C "$W" rev-parse --short=8 HEAD)" = "$M" ] || { echo "检出不在 $M 上" >&2; exit 2; }
[ -z "$(git -C "$W" status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
echo "scripts/lib scripts/demo app 相对 1f3f874c 的改动：[$(git diff --stat 1f3f874c "$M" -- scripts/lib scripts/demo app | tail -n 1)]"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
cd "$W" || exit 2
{ echo "# 合并提交 $M（PR #72；游离检出 $W，跑之前 git status --porcelain 为空）；$(date '+%F %T')；负载 $(cut -d' ' -f1-3 /proc/loadavg)"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$RUN/pytest.txt" 2>&1
PRC=$(tail -n 1 "$RUN/pytest.txt")
{ echo "# 合并提交 $M；$(date '+%F %T')"; bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$RUN/model-check.txt" 2>&1
MRC=$(tail -n 1 "$RUN/model-check.txt")
{ echo "# 三个文档守卫，在合并提交 $M 的干净检出上；$(date '+%F %T')"
  python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py; echo "guards rc=$?"; } > "$RUN/doc-guards.txt" 2>&1
GRC=$(tail -n 1 "$RUN/doc-guards.txt")
echo "全量：$(tail -n 2 "$RUN/pytest.txt" | tr '\n' ' ')"
echo "model_check：$(tail -n 2 "$RUN/model-check.txt" | tr '\n' ' ')"
echo "文档守卫：$(tail -n 2 "$RUN/doc-guards.txt" | tr '\n' ' ')"
echo "检出是否干净：[$(git status --porcelain | head -n 3)] 负载 $(cut -d' ' -f1-3 /proc/loadavg) $(date +%T)
[ "$PRC" = "pytest rc=0" ] && [ "$MRC" = "model_check rc=0" ] && [ "$GRC" = "guards rc=0" ]