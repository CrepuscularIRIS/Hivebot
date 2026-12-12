#!/usr/bin/env bash
# PR #79 合并之后的回测：都在合并提交的干净检出上跑（主工作区的暂存区里还有另一个会话的文件，不能快进）。
#   全量 pytest、model_check、三个文档守卫、入库的核对脚本 verify-r42.sh、m1 到 m36 的清单。
#   这一笔只动证据和文档：入库的验收清单没有重跑（先核相对 f095e31f 的改动只落在证据目录和六个文档里——验收清单、它调的脚本和演示脚本都不读这些；
#   清单在 4eedec91 上跑过两遍，见 m35）。要跑的话另起 accept-run.sh。
#   起跑之后不要动这个文件（m35 的 README 第 4 节：跑着的时候原地重写，bash 会从错的位置读）。
# 用法：post-merge-79.sh <合并提交>；输出在 /tmp/r44-run/postmerge79/。哪一步失败不停，最后汇总裁决。
set -u
M="$1"; RUN=/tmp/r44-run/postmerge79; mkdir -p "$RUN"
cd /home/lingxufeng/bot || exit 2
W=/tmp/bot-wt/r45pm79
git worktree remove --force "$W" 2>/dev/null
git worktree add --detach "$W" "$M" > /dev/null 2>&1 || { echo "开不出干净检出" >&2; exit 2; }
[ "$(git -C "$W" rev-parse --short=8 HEAD)" = "$M" ] || { echo "检出不在 $M 上" >&2; exit 2; }
[ -z "$(git -C "$W" status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
B=f095e31f      # 这一次合并之前的主线（PR #78 的合并提交）
echo "scripts/ app/ 相对 $B 的改动：[$(git diff --stat $B "$M" -- scripts app | tail -n 1)]"
NCRIT=$(git diff --name-only $B "$M" | grep -v -E '^(work/p10-product-polish/evidence/|work/LOG\.md$|work/p10-product-polish/PLAN\.md$|docs/product/ACCEPTANCE\.md$|docs-public/RELEASE-NOTES\.md$|docs/product/AI-HALLUCINATION-LOG\.md$|docs/product/KNOWN-ISSUES\.md$)' | wc -l)      # 不在证据目录和六个文档里的改动数（m36 的 README 第 3 节）
echo "相对 $B 改了的文件里，不在证据目录和六个文档里的个数：$NCRIT（0 就是清单不用重跑的依据）"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
cd "$W" || exit 2
L() { cut -d' ' -f1-3 /proc/loadavg; }
{ echo "# 合并提交 $M（PR #79；游离检出 $W，跑之前 git status --porcelain 为空）；$(date '+%F %T')；负载 $(L)"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$RUN/pytest.txt" 2>&1
PRC=$(tail -n 1 "$RUN/pytest.txt")
{ echo "# 合并提交 $M；$(date '+%F %T')"; bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$RUN/model-check.txt" 2>&1
MRC=$(tail -n 1 "$RUN/model-check.txt")
{ echo "# 三个文档守卫，在合并提交 $M 的干净检出上；$(date '+%F %T')"
  python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py; echo "guards rc=$?"; } > "$RUN/doc-guards.txt" 2>&1
GRC=$(tail -n 1 "$RUN/doc-guards.txt")
E=work/p10-product-polish/evidence; M36=$E/m36-post-merge-78-2026-12-12
{ echo "# 入库的核对脚本，在合并提交 $M 的干净检出上；$(date '+%F %T')"
  bash $M36/patches/verify-r42.sh . "$RUN/verify"; echo "verify-r42 rc=$?"; } > "$RUN/verify.txt" 2>&1
VRC=$(tail -n 1 "$RUN/verify.txt")
{ for d in m1-clean-install-2026-12-09 m2-ui-footprint-2026-12-08 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12 m33-post-merge-76-2026-12-12 m34-k083-2026-12-12 m35-post-merge-77-2026-12-12 m36-post-merge-78-2026-12-12; do
    (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0" || echo "$d sha256sum -c rc=$?"; done; } > "$RUN/sums.txt" 2>&1
SRC=$(grep -c 'rc=0$' "$RUN/sums.txt")
echo "全量：$(tail -n 2 "$RUN/pytest.txt" | tr '\n' ' ')"
echo "model_check：$(tail -n 2 "$RUN/model-check.txt" | tr '\n' ' ')"
echo "文档守卫：$(tail -n 2 "$RUN/doc-guards.txt" | tr '\n' ' ')"
echo "核对脚本：$(tail -n 3 "$RUN/verify.txt" | tr '\n' ' ')"
echo "清单：$SRC 个目录 rc=0"
echo "检出是否干净：[$(git status --porcelain | head -n 3)] 负载 $(L) $(date +%T)"
OK=1
[ "$PRC" = "pytest rc=0" ] && [ "$MRC" = "model_check rc=0" ] && [ "$GRC" = "guards rc=0" ] && [ "$VRC" = "verify-r42 rc=0" ] && [ "$SRC" = 13 ] || OK=0
[ -z "$(git status --porcelain)" ] || OK=0
if [ "$OK" = 1 ]; then echo "POST-MERGE RESULT: PASS"; else echo "POST-MERGE RESULT: FAIL"; fi
[ "$OK" = 1 ]
