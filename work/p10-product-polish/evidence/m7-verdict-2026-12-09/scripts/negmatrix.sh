#!/usr/bin/env bash
# 负向矩阵（第 21 轮）：前提不成立时，各判据脚本的退出码和最后一行是什么。
# 用法：bash negmatrix.sh <仓库根目录> <输出目录>
# 预期：前提不成立必须是非零退出码，且不能出现「RESULT: PASS」。每一行跑之前和之后核对进程数，变了就标 !!。
# 第 5 节（判定库找不到）只对接入了判定库的脚本有意义；对接入之前的脚本不要跑它——那次就是这样把界面真起来了。
set -u
REPO="${1:?用法：bash negmatrix.sh <仓库根目录> <输出目录>}"; OUT="${2:?输出目录}"
REPO="$(cd "$REPO" && pwd)"; mkdir -p "$OUT"
E="$REPO/work/p10-product-polish/evidence"
MP="$E/m1-main-path-2026-12-09/scripts/main-path-walk.sh"
IL="$E/m2-idle-look-2026-12-08/scripts/idle-look-check.sh"
CR="$E/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh"
UR="$E/m6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh"
VG="$E/m1-version-gate-2026-12-08/scripts/version-gate-check.sh"
AC="$E/m1-clean-install-2026-12-09/scripts/ac1-walk.sh"
DM="$REPO/scripts/demo/demo-run.sh"
N=/tmp/negmatrix-nope; rm -rf "$N"; mkdir -p "$N"
unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR ELECTRON_RUN_AS_NODE DSH_LITELLM_API_KEY
export HIVEBOT_REPO="$REPO"
echo "repo: $(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo 不是仓库)（$REPO）；$(date +%F' '%T)"
procs() { ps -u "$(id -u)" -o cmd= | grep -cE '[s]quashfs-root/dsbot|resources/app/src/host[.]mjs|^Xvfb :9'; }   # 模式里的 [s] 是为了不把这条 grep 自己数进去
run() { # run <名字> [--key] <脚本> [参数…]
  local name=$1; shift; local key=0
  if [ "${1:-}" = --key ]; then key=1; shift; fi
  local before; before="$(procs)"
  if [ "$key" = 1 ]; then env DSH_LITELLM_API_KEY=not-a-real-key timeout 150 bash "$@" > "$OUT/$name.txt" 2>&1; else env -u DSH_LITELLM_API_KEY timeout 150 bash "$@" > "$OUT/$name.txt" 2>&1; fi
  local rc=$?
  local verdict; verdict="$(grep -c 'RESULT: PASS' "$OUT/$name.txt")"
  local last; last="$(tail -n 1 "$OUT/$name.txt")"   # 按字符截断：cut -c 按字节切，会把多字节字符切成半个，grep 就把整份输出当成二进制
  printf '%-16s rc=%-3s PASS行=%s last: %s\n' "$name" "$rc" "$verdict" "${last:0:120}"
  local after; after="$(procs)"
  [ "$before" = "$after" ] || echo "   !! 进程数变了：$before -> $after"
  rm -rf "$N"; mkdir -p "$N"
}
echo '--- 1) 不带参数（用法）'
run mp-noargs "$MP"; run il-noargs "$IL"; run cr-noargs "$CR"; run ur-noargs "$UR"; run vg-noargs "$VG"; run ac-noargs "$AC"; run dm-noargs "$DM"
echo '--- 2) 参数个数对、但缺 DSH_LITELLM_API_KEY'
run mp-nokey "$MP" "$N/trial" "$N/home" :95 9335 "$N/out"
run ac-nokey "$AC" "$N/run" "$N/x.AppImage"
run dm-nokey "$DM" "$N/run" "$N/x.AppImage" 1
echo '--- 3) 参数个数对、带一个假 key，但试验目录 / AppImage 不存在（守卫应当拒绝）'
run mp-badtrial --key "$MP" "$N/trial" "$N/home" :95 9335 "$N/out"
run il-badtrial --key "$IL" "$N/trial" "$N/home" :95 9335 "$N/out"
run cr-badtrial --key "$CR" "$N/trial" "$N/home" :95 9335 "$N/out"
run ur-badtrial --key "$UR" "$N/trial" "$N/out"
run vg-badtrial --key "$VG" "$N/trial" "$REPO"
run ac-badapp --key "$AC" "$N/run" "$N/x.AppImage"
run dm-badapp --key "$DM" "$N/run" "$N/x.AppImage" 1
echo '--- 4) 多一个参数'
run mp-6args "$MP" a b c d e f
if [ "${NEGMATRIX_LIB:-0}" = 1 ]; then
  echo '--- 5) 判定库所在的仓库是空的（只对接入了判定库的脚本）'
  mkdir -p "$N/empty-repo"
  HIVEBOT_REPO="$N/empty-repo" run mp-nolib --key "$MP" "$N/trial" "$N/home" :95 9335 "$N/out"
  HIVEBOT_REPO="$N/empty-repo" run cr-nolib --key "$CR" "$N/trial" "$N/home" :95 9335 "$N/out"
fi
rm -rf "$N"
echo "--- 进程核对：leftover=$(procs)  真实 ~/.ds-bot=$(ls -d "$HOME/.ds-bot" 2>/dev/null | wc -l)"
