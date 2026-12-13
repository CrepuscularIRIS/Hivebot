#!/usr/bin/env bash
# PR #80 第一个提交（ba8a23b7）合并之前的整遍：都在这个提交的干净检出上跑。
#   全量 pytest、model_check、四个文档守卫、入库的核对脚本 verify-r43.sh、m1 到 m37 里带清单的十五个目录。
#   这一笔只动证据、文档和一条测试：入库的验收清单没有重跑（先核相对 f86ad56a 的改动只落在证据目录、六个文档和新加的那一条测试里——
#   验收清单、它调的脚本和演示脚本都不读这些；清单上一次整遍跑是 PR #77 合并之后，见 m35）。
#   起跑之后不要动这个文件。
# 用法：pre-merge-80.sh <提交>；输出在 /tmp/r45-run/premerge80/。哪一步失败不停，最后汇总裁决。
set -u
M="$1"; RUN=/tmp/r45-run/premerge80; mkdir -p "$RUN"
cd /home/lingxufeng/bot || exit 2
W=/tmp/bot-wt/r46pm80
git worktree remove --force "$W" 2>/dev/null
git worktree add --detach "$W" "$M" > /dev/null 2>&1 || { echo "开不出干净检出" >&2; exit 2; }
[ "$(git -C "$W" rev-parse --short=8 HEAD)" = "$M" ] || { echo "检出不在 $M 上" >&2; exit 2; }
[ -z "$(git -C "$W" status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
B=f86ad56a      # 这一笔之前的主线（PR #79 的合并提交）
echo "scripts/ app/ 相对 $B 的改动：[$(git diff --stat $B "$M" -- scripts app | tail -n 1)]"
echo "scripts/、app/ 里相对 $B 改了的文件：[$(git diff --name-only $B "$M" -- scripts app | tr '\n' ' ')]"
NCRIT=$(git diff --name-only $B "$M" | grep -v -E '^(work/p10-product-polish/evidence/|work/LOG\.md$|work/p10-product-polish/PLAN\.md$|docs/product/ACCEPTANCE\.md$|docs-public/RELEASE-NOTES\.md$|docs/product/AI-HALLUCINATION-LOG\.md$|docs/product/KNOWN-ISSUES\.md$|scripts/tests/evidence_readme_sources_test\.py$)' | wc -l)
echo "相对 $B 改了的文件里，不在证据目录、六个文档和新加的那一条测试里的个数：$NCRIT（0 就是清单不用重跑的依据）"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
cd "$W" || exit 2
L() { cut -d' ' -f1-3 /proc/loadavg; }
{ echo "# 提交 $M（PR #80 的第一个提交，合并之前的整遍；游离检出 $W，跑之前 git status --porcelain 为空）；$(date '+%F %T')；负载 $(L)"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$RUN/pytest.txt" 2>&1
PRC=$(tail -n 1 "$RUN/pytest.txt")
{ echo "# 提交 $M；$(date '+%F %T')"; bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$RUN/model-check.txt" 2>&1
MRC=$(tail -n 1 "$RUN/model-check.txt")
{ echo "# 四个文档守卫，在提交 $M 的干净检出上；$(date '+%F %T')"
  python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py; echo "guards rc=$?"; } > "$RUN/doc-guards.txt" 2>&1
GRC=$(tail -n 1 "$RUN/doc-guards.txt")
E=work/p10-product-polish/evidence; M37=$E/m37-stage-close-2026-12-12
{ echo "# 入库的核对脚本，在提交 $M 的干净检出上；$(date '+%F %T')"
  bash $M37/patches/verify-r43.sh . "$RUN/verify"; echo "verify-r43 rc=$?"; } > "$RUN/verify.txt" 2>&1
VRC=$(tail -n 1 "$RUN/verify.txt")
{ for d in m1-clean-install-2026-12-09 m2-ui-footprint-2026-12-08 m20-newcomer-walk-2-2026-12-10 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12 m33-post-merge-76-2026-12-12 m34-k083-2026-12-12 m35-post-merge-77-2026-12-12 m36-post-merge-78-2026-12-12 m37-stage-close-2026-12-12; do
    (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0" || echo "$d sha256sum -c rc=$?"; done; } > "$RUN/sums.txt" 2>&1
SRC=$(grep -c 'rc=0$' "$RUN/sums.txt")
echo "全量：$(tail -n 2 "$RUN/pytest.txt" | tr '\n' ' ')"
echo "model_check：$(tail -n 2 "$RUN/model-check.txt" | tr '\n' ' ')"
echo "文档守卫：$(tail -n 2 "$RUN/doc-guards.txt" | tr '\n' ' ')"
echo "核对脚本：$(tail -n 3 "$RUN/verify.txt" | tr '\n' ' ')"
echo "清单：$SRC 个目录 rc=0"
echo "检出是否干净：[$(git status --porcelain | head -n 3)] 负载 $(L) $(date +%T)"
OK=1
[ "$PRC" = "pytest rc=0" ] && [ "$MRC" = "model_check rc=0" ] && [ "$GRC" = "guards rc=0" ] && [ "$VRC" = "verify-r43 rc=0" ] && [ "$SRC" = 15 ] || OK=0
[ -z "$(git status --porcelain)" ] || OK=0
if [ "$OK" = 1 ]; then echo "PRE-MERGE RESULT: PASS"; else echo "PRE-MERGE RESULT: FAIL"; fi
[ "$OK" = 1 ]
