#!/usr/bin/env bash
# 第 46 轮收尾（PR #83）合并之前的整遍：都在这个提交的干净检出上跑。照 m40 入库的 pre-merge-82.sh 改的，只换了基准提交、输出目录、核对脚本和清单的范围。
#   全量 pytest、model_check、四个文档守卫、入库的核对脚本 verify-r48.sh、全部带清单的证据目录。
#   这一笔只动证据和文档（外加交接）：入库的验收清单没有重跑（先核相对 1add7b5c 的改动只落在这些里——
#   验收清单、它调的脚本和演示脚本都不读这些；清单上一次整遍跑是 PR #77 合并之后，见 m35、m40 的第 3 节）。
#   起跑之后不要动这个文件。
# 用法：pre-merge-83.sh <提交>；输出在 /tmp/r48-run/premerge83/。哪一步失败不停，最后汇总裁决。
set -u
M="$1"; RUN=/tmp/r48-run/premerge83; mkdir -p "$RUN"
cd /home/lingxufeng/bot || exit 2
W=/tmp/bot-wt/r49pm83
git worktree remove --force "$W" 2>/dev/null
git worktree add --detach "$W" "$M" > /dev/null 2>&1 || { echo "开不出干净检出" >&2; exit 2; }
[ "$(git -C "$W" rev-parse --short=8 HEAD)" = "$M" ] || { echo "检出不在 $M 上" >&2; exit 2; }
[ -z "$(git -C "$W" status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
B=1add7b5c      # 这一笔之前的主线（PR #82 的合并提交）
echo "scripts/ app/ 相对 $B 的改动：[$(git diff --stat $B "$M" -- scripts app | tail -n 1)]"
echo "scripts/、app/ 里相对 $B 改了的文件：[$(git diff --name-only $B "$M" -- scripts app | tr '\n' ' ')]"
NCRIT=$(git diff --name-only $B "$M" | grep -v -E '^(work/p10-product-polish/evidence/|work/LOG\.md$|work/p10-product-polish/PLAN\.md$|docs/product/ACCEPTANCE\.md$|docs-public/RELEASE-NOTES\.md$|docs/product/AI-HALLUCINATION-LOG\.md$|docs/product/KNOWN-ISSUES\.md$|scripts/tests/evidence_readme_sources_test\.py$|work/LEARNINGS\.md$|work/HANDOFF\.md$|work/p10-product-polish/STAGE-REPORT-2026-12-12\.md$|work/tickets/receipts/T28b\.md$)' | wc -l)
echo "相对 $B 改了的文件里，不在证据目录、六个文档、阶段报告和交接里的个数：$NCRIT（0 就是清单不用重跑的依据；grep 的名单还放行了那一条测试、LEARNINGS.md 和 T28b.md 的回执——这一笔没动它们；相对 PR #82 的合并提交，scripts/、app/ 一个文件都没动）"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
cd "$W" || exit 2
L() { cut -d' ' -f1-3 /proc/loadavg; }
{ echo "# 提交 $M（PR #83，合并之前的整遍；游离检出 $W，跑之前 git status --porcelain 为空）；$(date '+%F %T')；负载 $(L)"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$RUN/pytest.txt" 2>&1
PRC=$(tail -n 1 "$RUN/pytest.txt")
{ echo "# 提交 $M；$(date '+%F %T')"; bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$RUN/model-check.txt" 2>&1
MRC=$(tail -n 1 "$RUN/model-check.txt")
{ echo "# 四个文档守卫，在提交 $M 的干净检出上；$(date '+%F %T')"
  python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py; echo "guards rc=$?"; } > "$RUN/doc-guards.txt" 2>&1
GRC=$(tail -n 1 "$RUN/doc-guards.txt")
E=work/p10-product-polish/evidence; M40=work/p10-product-polish/evidence/m40-merge-82-2026-12-12
{ echo "# 入库的核对脚本，在提交 $M 的干净检出上；$(date '+%F %T')"
  bash $M40/patches/verify-r48.sh . "$RUN/verify"; echo "verify-r48 rc=$?"; } > "$RUN/verify.txt" 2>&1
VRC=$(tail -n 1 "$RUN/verify.txt")
{ for f in $E/*/SHA256SUMS; do d=$(dirname "$f"); (cd "$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0" || echo "$d sha256sum -c rc=$?"; done; } > "$RUN/sums.txt" 2>&1
SRC=$(grep -c 'rc=0$' "$RUN/sums.txt")
echo "全量：$(tail -n 2 "$RUN/pytest.txt" | tr '\n' ' ')"
echo "model_check：$(tail -n 2 "$RUN/model-check.txt" | tr '\n' ' ')"
echo "文档守卫：$(tail -n 2 "$RUN/doc-guards.txt" | tr '\n' ' ')"
echo "核对脚本：$(tail -n 3 "$RUN/verify.txt" | tr '\n' ' ')"
echo "清单：$SRC 个目录 rc=0"
echo "检出是否干净：[$(git status --porcelain | head -n 3)] 负载 $(L) $(date +%T)"
OK=1
[ "$PRC" = "pytest rc=0" ] && [ "$MRC" = "model_check rc=0" ] && [ "$GRC" = "guards rc=0" ] && [ "$VRC" = "verify-r48 rc=0" ] && [ "$SRC" = 51 ] || OK=0
[ -z "$(git status --porcelain)" ] || OK=0
if [ "$OK" = 1 ]; then echo "PRE-MERGE RESULT: PASS"; else echo "PRE-MERGE RESULT: FAIL"; fi
[ "$OK" = 1 ]
