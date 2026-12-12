#!/usr/bin/env bash
# 「提交之前先核对」那道闸在四条路上的收尾：通过、核对脚本在建 verify.out 之前退出、核对脚本不存在、跑到一半被 SIGTERM（按进程组杀，同 Ctrl-C）。
# 把入库脚本里那一段原样拿出来（改前的取自 2c286ca7，改后的取自工作区里已经暂存的那一份），在一个临时小仓里各跑一遍；核对脚本换成四种桩。
# 用法：gate-test.sh <施工工作区> <对照提交>（输出 /tmp/r42-run/gate-test/gate-test.txt；要 /tmp/bot-wt 下没有别的 verify-tmp.*）
set -u
R="$1"; OLD="$2"; Q=/tmp/r42-run; OUT=$Q/gate-test; P=work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches
rm -rf $OUT; mkdir -p $OUT
[ "$(ls -d /tmp/bot-wt/verify-tmp.* 2>/dev/null | wc -l)" = 0 ] || { echo "/tmp/bot-wt 下已经有 verify-tmp.*，先看是谁的"; exit 2; }
git -C "$R" show "$OLD:$P/build-42.sh" | sed -n '/^TMPD=\$(mktemp/,/^git worktree remove --force "\$TMPD"$/p' > $OUT/gate-block-old.sh
sed -n '/^TMPD=\$(mktemp/,/^cleanup_verify_wt; trap - EXIT$/p' "$R/$P/build-42.sh" > $OUT/gate-block-new.sh
[ "$(wc -l < $OUT/gate-block-old.sh)" = 7 ] && [ "$(wc -l < $OUT/gate-block-new.sh)" = 9 ] || { echo "没截到那一段：old $(wc -l < $OUT/gate-block-old.sh) 行，new $(wc -l < $OUT/gate-block-new.sh) 行"; exit 2; }
grep -q 'trap cleanup_verify_wt EXIT' $OUT/gate-block-new.sh && ! grep -q 'trap' $OUT/gate-block-old.sh || { echo "两段的 trap 不符合预期"; exit 2; }
{
echo "对照提交 $OLD（改前，没有 trap）；改后取自 $R 工作区里暂存的那一份（$(grep -c . $OUT/gate-block-new.sh) 行）。$(date '+%Y-%m-%d %H:%M:%S') 跑的；每一条都是新开的临时小仓。"
echo "rc 是那一段的退出码；worktree 条数是临时小仓里 git worktree list 的行数（起跑前 → 收尾后）；暂存的树看 git write-tree 前后。"
} > $OUT/gate-test.txt
for ver in old new; do
 for v in pass early-exit missing sigterm; do
  T=$(mktemp -d /tmp/bot-wt/gate-tmp.XXXXXX); rmdir "$T"
  git init -q --bare $T/git.git; git clone -q $T/git.git $T/wt 2>/dev/null
  cd $T/wt; git config user.email t@t; git config user.name t
  echo a > f; git add f; git commit -qm init
  E=work/p10-product-polish/evidence; M32=$E/m32-post-merge-75-2026-12-12
  mkdir -p $M32/patches; echo x > $M32/patches/k; git add -A; git commit -qm m32
  case $v in
    pass) printf '#!/usr/bin/env bash\nO="$2"; mkdir -p "$O"; : > "$O/verify.out"; echo VERIFY RESULT: PASS\n' > $M32/patches/verify-r42.sh;;
    early-exit) printf '#!/usr/bin/env bash\necho 检出不干净 >&2; exit 2\n' > $M32/patches/verify-r42.sh;;
    missing) rm -f $M32/patches/verify-r42.sh;;
    sigterm) printf '#!/usr/bin/env bash\nO="$2"; mkdir -p "$O"; : > "$O/verify.out"\necho go >&2\nsleep 60\n' > $M32/patches/verify-r42.sh;;
  esac
  git add -A; git commit -qm v >/dev/null 2>&1 || true
  base=$(git worktree list | wc -l); before=$(git write-tree); W=$OUT/wt-$ver-$v; mkdir -p $W
  setsid bash -c "set -euo pipefail; M32=$M32; Q=$W; source $OUT/gate-block-$ver.sh; echo BLOCK-DONE" > $W/run.log 2>&1 &
  pid=$!
  if [ $v = sigterm ]; then
    for i in $(seq 100); do grep -q '^go$' $W/run.log 2>/dev/null && break; sleep 0.1; done
    kill -TERM -- -$pid 2>/dev/null; wait $pid; rc=$?
  else wait $pid; rc=$?; fi
  after=$(git worktree list | wc -l); tree=$(git write-tree)
  left=$(ls -d /tmp/bot-wt/verify-tmp.* 2>/dev/null | wc -l)
  [ "$rc" = 0 ] && verdict=通过 || verdict="不过（rc=$rc）"
  [ "$after" = "$base" ] && wt="回到 $after" || wt="留下（$base → $after）"
  [ "$left" = 0 ] && d=0 || d="$left"
  [ "$before" = "$tree" ] && tr=相同 || tr=不同
  echo "$ver $v：$verdict；worktree $wt；留下的 verify-tmp.* 目录 $d；暂存的树前后$tr；最后一步 $(tail -n 1 $W/run.log | cut -c1-40)" >> $OUT/gate-test.txt
  cp $W/run.log $OUT/run-$ver-$v.log
  for x in /tmp/bot-wt/verify-tmp.*; do [ -d "$x" ] && git worktree remove --force "$x" 2>/dev/null; rm -rf "$x"; done; git worktree prune
  cd /; rm -rf "$T"
 done
done
echo "收尾：/tmp/bot-wt 下 verify-tmp.* $(ls -d /tmp/bot-wt/verify-tmp.* 2>/dev/null | wc -l) 个、gate-tmp.* $(ls -d /tmp/bot-wt/gate-tmp.* 2>/dev/null | wc -l) 个" >> $OUT/gate-test.txt
cp $OUT/gate-test.txt $Q/gate-test.txt      # 入库的那一份
cat $OUT/gate-test.txt
