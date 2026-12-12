#!/usr/bin/env bash
# PR #77 合并之后的回测：都在合并提交的干净检出上跑（主工作区的暂存区里还有另一个会话的文件，不能快进）。
#   全量 pytest、model_check、三个文档守卫、入库的核对脚本 verify-r36.sh、m1 到 m34 的清单；最后按新人走的路把入库的验收清单整遍重跑一遍（m2 的判据脚本在这一笔里改了）。
#   第一版（post-merge-77-first.sh，14:21 起跑的那一遍用的）调的是 verify-r35.sh——那是第五个提交的核对脚本，只适用于 a8f2b8ca；在合并提交上它比的是 133 行 51 个文件，对不上，整遍的裁决是 FAIL。
#   第五、六个提交把核对脚本换成 verify-r36.sh 之后驱动没有跟着改，是作者的错（幻觉日志 H-266）；这一版只改了这一处。
# 用法：post-merge-77.sh <合并提交>；输出在 /tmp/r43-run/postmerge77/（验收清单在其中的 accept/）。哪一步失败不停，最后汇总裁决。
set -u
M="$1"; RUN=/tmp/r43-run/postmerge77; mkdir -p "$RUN"
cd /home/lingxufeng/bot || exit 2
W=/tmp/bot-wt/r42pm77
git worktree remove --force "$W" 2>/dev/null
git worktree add --detach "$W" "$M" > /dev/null 2>&1 || { echo "开不出干净检出" >&2; exit 2; }
[ "$(git -C "$W" rev-parse --short=8 HEAD)" = "$M" ] || { echo "检出不在 $M 上" >&2; exit 2; }
[ -z "$(git -C "$W" status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
echo "scripts/ app/ 相对 80aeb909 的改动：[$(git diff --stat 80aeb909 "$M" -- scripts app | tail -n 1)]"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR
cd "$W" || exit 2
L() { cut -d' ' -f1-3 /proc/loadavg; }
{ echo "# 合并提交 $M（PR #77；游离检出 $W，跑之前 git status --porcelain 为空）；$(date '+%F %T')；负载 $(L)"
  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests; echo "pytest rc=$?"; } > "$RUN/pytest.txt" 2>&1
PRC=$(tail -n 1 "$RUN/pytest.txt")
{ echo "# 合并提交 $M；$(date '+%F %T')"; bash scripts/tests/model_check_test.sh; echo "model_check rc=$?"; } > "$RUN/model-check.txt" 2>&1
MRC=$(tail -n 1 "$RUN/model-check.txt")
{ echo "# 三个文档守卫，在合并提交 $M 的干净检出上；$(date '+%F %T')"
  python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py; echo "guards rc=$?"; } > "$RUN/doc-guards.txt" 2>&1
GRC=$(tail -n 1 "$RUN/doc-guards.txt")
E=work/p10-product-polish/evidence; M34=$E/m34-k083-2026-12-12
{ echo "# 入库的核对脚本，在合并提交 $M 的干净检出上；$(date '+%F %T')"
  bash $M34/patches/verify-r36.sh . "$RUN/verify"; echo "verify-r36 rc=$?"; } > "$RUN/verify.txt" 2>&1
VRC=$(tail -n 1 "$RUN/verify.txt")
{ for d in m1-clean-install-2026-12-09 m2-ui-footprint-2026-12-08 m26-clone-source-2026-12-11 m27-post-merge-regression-2026-12-11 m28-post-merge-71-2026-12-12 m29-post-merge-72-2026-12-12 m30-clone-failure-2026-12-12 m31-post-merge-74-2026-12-12 m32-post-merge-75-2026-12-12 m33-post-merge-76-2026-12-12 m34-k083-2026-12-12; do
    (cd "$E/$d" && sha256sum -c --quiet SHA256SUMS) && echo "$d sha256sum -c rc=0" || echo "$d sha256sum -c rc=$?"; done; } > "$RUN/sums.txt" 2>&1
SRC=$(grep -c 'rc=0$' "$RUN/sums.txt")
echo "全量：$(tail -n 2 "$RUN/pytest.txt" | tr '\n' ' ')"
echo "model_check：$(tail -n 2 "$RUN/model-check.txt" | tr '\n' ' ')"
echo "文档守卫：$(tail -n 2 "$RUN/doc-guards.txt" | tr '\n' ' ')"
echo "核对脚本：$(tail -n 3 "$RUN/verify.txt" | tr '\n' ' ')"
echo "清单：$SRC 个目录 rc=0"
echo "检出是否干净：[$(git status --porcelain | head -n 3)] 负载 $(L) $(date +%T)"
OK=1
[ "$PRC" = "pytest rc=0" ] && [ "$MRC" = "model_check rc=0" ] && [ "$GRC" = "guards rc=0" ] && [ "$VRC" = "verify-r36 rc=0" ] && [ "$SRC" = 11 ] || OK=0
[ -z "$(git status --porcelain)" ] || OK=0
# 验收清单整遍重跑：按新人走的路（第 11、12 步 clone 公开仓库当时的主干，应当就是 $M）
echo "验收清单起跑 $(date +%T) 负载 $(L)"
ACCEPT_CLONE_URL=https://github.com/CrepuscularIRIS/Hivebot bash /tmp/r38-run/accept-run.sh "$W" "$RUN/accept" > "$RUN/accept-driver.out" 2>&1; ARC=$?
echo "验收清单：rc=$ARC $(grep -o 'RESULT: [A-Z]* on DS-Bot [0-9.]* × [0-9]*（repo [0-9a-f]*' "$RUN/accept/run.out" | tail -n 1) $(grep -o '和期望一致的步骤：[0-9]*；不一致的步骤：[0-9]*' "$RUN/accept/run.out" | tail -n 1) $(grep -o '结束时：[^ ]* [^ ]* [^ ]*（起跑时 [0-9]*）' "$RUN/accept/run.out" | tail -n 1) $(tail -n 1 "$RUN/accept/run.out")"
[ "$ARC" = 0 ] && [ -z "$(git status --porcelain)" ] || OK=0
echo "检出是否干净：[$(git status --porcelain | head -n 3)] 负载 $(L) $(date +%T)"
if [ "$OK" = 1 ]; then echo "POST-MERGE RESULT: PASS"; else echo "POST-MERGE RESULT: FAIL"; fi
[ "$OK" = 1 ]
