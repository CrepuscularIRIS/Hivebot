#!/usr/bin/env bash
# 复查 review45-2 的 M1 的实证：用 bwrap 的挂载名字空间把 /tmp 下那几个「清掉也不该影响」的运行目录挡成空目录（只对这一个进程有效，外面照旧），
# 原样跑两页入库的核对脚本，两个都要 PASS：
#   m36 的 verify-r42.sh：在 <检出>（要干净）上跑，挡掉 /tmp/r44-run；
#   m35 的 verify-r39.sh：只适用于它自己的那个提交（它比的是六个文档和提交里的逐字节相同），所以在 f095e31f 的干净检出上叠上这一笔改的那两个文件
#     （patches/ext-test.py、SHA256SUMS），做成一个不入库的临时提交，再挡掉 /tmp/r39-run、/tmp/r38-run 跑。
# 输出目录不要放在被挡的目录里。用法：bwrap-verify.sh <检出> <输出目录>（要 bwrap 在；要 /tmp/r43-run 在）
set -u
R="$1"; O="$2"; mkdir -p "$O"; E=work/p10-product-polish/evidence; ok=1
command -v bwrap > /dev/null || { echo "没有 bwrap" >&2; exit 2; }
[ -z "$(git -C "$R" status --porcelain)" ] || { echo "检出不干净" >&2; exit 2; }
BWRAP="bwrap --bind / / --dev /dev --proc /proc"
M35=$E/m35-post-merge-77-2026-12-12
OV=$(mktemp -d /tmp/bot-wt/bwrap-ov.XXXXXX); rmdir "$OV"
cleanup_ov() { git -C "$R" worktree remove --force "$OV" 2>/dev/null || git -C "$R" worktree prune; }
trap cleanup_ov EXIT
git -C "$R" worktree add -q --detach "$OV" f095e31f || { echo "开不出 f095e31f 的检出" >&2; exit 2; }
cp "$R/$M35/patches/ext-test.py" "$OV/$M35/patches/ext-test.py"; cp "$R/$M35/SHA256SUMS" "$OV/$M35/SHA256SUMS"
git -C "$OV" add -A && git -C "$OV" -c user.name=verify -c user.email=verify@localhost commit -q -m "tmp: f095e31f 加上 m35 的两个文件（bwrap 核对用的一次性提交，不入库）"
echo "外面数到的项数：/tmp/r39-run $(ls -A /tmp/r39-run | wc -l)、/tmp/r38-run $(ls -A /tmp/r38-run | wc -l)、/tmp/r44-run $(ls -A /tmp/r44-run | wc -l)"
echo "名字空间里数到的项数：/tmp/r39-run $($BWRAP --tmpfs /tmp/r39-run --tmpfs /tmp/r38-run -- sh -c 'ls -A /tmp/r39-run | wc -l')、/tmp/r38-run $($BWRAP --tmpfs /tmp/r39-run --tmpfs /tmp/r38-run -- sh -c 'ls -A /tmp/r38-run | wc -l')"
$BWRAP --tmpfs /tmp/r39-run --tmpfs /tmp/r38-run -- bash "$OV/$M35/patches/verify-r39.sh" "$OV" "$O/m35" > "$O/m35.out" 2>&1; rc=$?
echo "m35 的 verify-r39.sh（f095e31f 加这一笔改的两个文件；挡掉 /tmp/r39-run、/tmp/r38-run）：$(tail -n 2 "$O/m35.out" | tr '\n' ' ')；rc=$rc"
[ "$rc" = 0 ] && grep -q 'VERIFY RESULT: PASS' "$O/m35.out" || ok=0
cleanup_ov; trap - EXIT
echo "名字空间里数到的项数：/tmp/r44-run $($BWRAP --tmpfs /tmp/r44-run -- sh -c 'ls -A /tmp/r44-run | wc -l')"
$BWRAP --tmpfs /tmp/r44-run -- bash "$R/$E/m36-post-merge-78-2026-12-12/patches/verify-r42.sh" "$R" "$O/m36" > "$O/m36.out" 2>&1; rc=$?
echo "m36 的 verify-r42.sh（挡掉 /tmp/r44-run）：$(tail -n 2 "$O/m36.out" | tr '\n' ' ')；rc=$rc"
[ "$rc" = 0 ] && grep -q 'VERIFY RESULT: PASS' "$O/m36.out" || ok=0
if [ "$ok" = 1 ]; then echo "BWRAP VERIFY: PASS"; else echo "BWRAP VERIFY: FAIL"; fi
[ "$ok" = 1 ]
