#!/usr/bin/env bash
# 「提交之前先核对」那道闸在六条路上的收尾：通过、核对脚本在建 verify.out 之前退出、核对脚本不存在、跑到一半被 SIGTERM、SIGINT（Ctrl-C）、SIGKILL（三种信号都按进程组杀）。
# 把入库脚本里那一段原样拿出来（改前的取自对照提交 2c286ca7 的 build-42.sh，改后的取自工作区里这一笔的入库脚本），在一个临时小仓里各跑一遍；核对脚本换成几种桩。
# 只写自己的输出目录（默认 /tmp/r43-run/gate-test-run/，不碰入库的那一份）；只清这个临时小仓自己登记的那个 worktree（按 git worktree list 认，不按「比跑之前多出来的」算）。
# 带 --freeze 才把结果拷到 /tmp/r43-run/gate-test/gate-test.txt。
# 用法：gate-test.sh <工作区> <对照提交> [改后那一段所在的脚本；默认是工作区里 m33 的 patches/build-43.sh] [--freeze]
set -u
TS=$(date +%s.%N)
R="$1"; OLD="$2"; NEWSCRIPT=""; FREEZE=""
[ "$#" -ge 3 ] && { [ "$3" = "--freeze" ] && FREEZE=1 || NEWSCRIPT="$3"; }
[ "$#" -ge 4 ] && [ "$4" = "--freeze" ] && FREEZE=1
Q=/tmp/r43-run; OUT=$Q/gate-test-run; FROZEN=$Q/gate-test/gate-test.txt; P=work/p10-product-polish/evidence
[ -n "$NEWSCRIPT" ] || NEWSCRIPT=$R/$P/m33-post-merge-76-2026-12-12/patches/build-43.sh
rm -rf $OUT; mkdir -p $OUT
git -C "$R" show "$OLD:$P/m32-post-merge-75-2026-12-12/patches/build-42.sh" | sed -n '/^TMPD=\$(mktemp/,/^git worktree remove --force "\$TMPD"$/p' > $OUT/gate-block-old.sh
sed -n '/^TMPD=\$(mktemp/,/^cleanup_verify_wt; trap - EXIT$/p' "$NEWSCRIPT" > $OUT/gate-block-new.sh
[ "$(wc -l < $OUT/gate-block-old.sh)" = 7 ] && [ "$(wc -l < $OUT/gate-block-new.sh)" = 9 ] || { echo "没截到那一段：old $(wc -l < $OUT/gate-block-old.sh) 行，new $(wc -l < $OUT/gate-block-new.sh) 行"; exit 2; }
grep -q 'trap cleanup_verify_wt EXIT' $OUT/gate-block-new.sh && ! grep -q 'trap' $OUT/gate-block-old.sh || { echo "两段的 trap 不符合预期"; exit 2; }
norm() { grep -E '^(old|new) ' "$1" | sed -E 's/verify-tmp\.[A-Za-z0-9]+/verify-tmp.*/g; s/用时 [0-9.]+s/用时 Ns/'; }
{
echo "对照提交 $OLD（改前，没有 trap；取自它的 m32 入库脚本）；改后取自 $NEWSCRIPT（$(grep -c . $OUT/gate-block-new.sh) 行）。$(date '+%Y-%m-%d %H:%M:%S') 跑的；每一条都是新开的临时小仓。"
echo "rc 是那一段的退出码；worktree 条数是临时小仓里 git worktree list --porcelain 的条数（起跑前 → 收尾后）；「留下的」是这个临时小仓自己登记、收尾后还在的那个；暂存的树看 git write-tree 前后。"
} > $OUT/gate-test.txt
wtlist() { git worktree list --porcelain | grep -c '^worktree '; }
for ver in old new; do
 for v in pass early-exit missing sigterm sigint sigkill; do
  T=$(mktemp -d /tmp/bot-wt/gate-tmp.XXXXXX); rmdir "$T"
  git init -q --bare $T/git.git; git clone -q $T/git.git $T/wt 2>/dev/null
  cd $T/wt; git config user.email t@t; git config user.name t
  echo a > f; git add f; git commit -qm init
  E=work/p10-product-polish/evidence; M32=$E/m32-post-merge-75-2026-12-12; M33=$E/m33-post-merge-76-2026-12-12
  mkdir -p $M32/patches; echo x > $M32/patches/k; git add -A; git commit -qm m32
  case $v in      # 桩：改前的那一段跑 m32 里的 verify-r42.sh，改后的跑 m33 里的 verify-r43.sh——两处放同一份
    pass) C='#!/usr/bin/env bash\nO="$2"; mkdir -p "$O"; : > "$O/verify.out"; echo VERIFY RESULT: PASS\n';;
    early-exit) C='#!/usr/bin/env bash\necho 检出不干净 >&2; exit 2\n';;
    missing) C="";;
    *) C='#!/usr/bin/env bash\nO="$2"; mkdir -p "$O"; : > "$O/verify.out"\necho go >&2\nsleep 60\n';;
  esac
  if [ -n "$C" ]; then mkdir -p $M33/patches; printf "$C" > $M32/patches/verify-r42.sh; printf "$C" > $M33/patches/verify-r43.sh
  else rm -f $M32/patches/verify-r42.sh $M33/patches/verify-r43.sh; fi
  git add -A; git commit -qm v >/dev/null 2>&1 || true
  base=$(wtlist); before=$(git write-tree); W=$OUT/wt-$ver-$v; mkdir -p $W
  MAINWT=$(pwd -P); t0=$(date +%s.%N)
  # 后台起的 shell 自己会忽略 SIGINT（它的子进程也跟着忽略），所以先经 python3 把 SIGINT 的处置恢复成默认再 exec bash；setsid 让它自成进程组，kill -- -<pid> 就是按进程组杀
  setsid python3 -c 'import signal,sys,os; signal.signal(signal.SIGINT, signal.SIG_DFL); os.execvp(sys.argv[1], sys.argv[1:])' bash -c "set -euo pipefail; M32=$M32; M33=$M33; Q=$W; source $OUT/gate-block-$ver.sh; echo BLOCK-DONE" > $W/run.log 2>&1 &
  pid=$!
  if [ $v = sigterm ] || [ $v = sigint ] || [ $v = sigkill ]; then
    for i in $(seq 200); do grep -q '^go$' $W/verify-precommit.out 2>/dev/null && break; sleep 0.05; done      # go 是核对脚本打到它自己的输出里的（那一段把它重定向到 $Q/verify-precommit.out）
    case $v in sigterm) sig=TERM;; sigint) sig=INT;; sigkill) sig=KILL;; esac
    kill -$sig -- -$pid 2>/dev/null; wait $pid; rc=$?
  else wait $pid; rc=$?; fi
  after=$(wtlist); tree=$(git write-tree)
  mine=$(git worktree list --porcelain | grep '^worktree ' | cut -d' ' -f2- | grep -v "^$MAINWT$")
  left=$(echo "$mine" | grep -c .)
  took=$(python3 -c "print('%.1fs' % ($(date +%s.%N) - $t0))")
  [ "$rc" = 0 ] && verdict=通过 || verdict="不过（rc=$rc）"
  [ "$after" = "$base" ] && wt="回到 $after" || wt="留下（$base → $after）"
  [ "$before" = "$tree" ] && tr=相同 || tr=不同
  echo "$ver $v：$verdict；worktree $wt；自己登记的、收尾后还在的 worktree $left；暂存的树前后$tr；用时 $took；最后一步 $(tail -n 1 $W/run.log | cut -c1-40)" >> $OUT/gate-test.txt
  cp $W/run.log $OUT/run-$ver-$v.log
  for x in $mine; do [ -d "$x" ] && git worktree remove --force "$x" 2>/dev/null; rm -rf "$x"; done; git worktree prune
  cd /; rm -rf "$T"
 done
done
echo "收尾：十二个临时小仓都删了；别的会话的 verify-tmp.*、gate-tmp.* 没碰；整遍用时 $(python3 -c "print('%.1fs' % ($(date +%s.%N) - $TS))")" >> $OUT/gate-test.txt
if [ -n "$FREEZE" ]; then      # 先冻结：入库的那一份里不带比较那一行
  mkdir -p $Q/gate-test && cp $OUT/gate-test.txt "$FROZEN" && echo "已拷到入库的那一份：$FROZEN"
fi
if [ -f "$FROZEN" ]; then      # 入库的那一份在了：只比 old / new 那些行（时刻、路径、用时、随机目录名抹掉）；比较结果只写进这一次的输出
  if diff -q <(norm $OUT/gate-test.txt) <(norm "$FROZEN") > /dev/null; then echo "和入库的那一份（gate-test/gate-test.txt）规范化后相同" | tee -a $OUT/gate-test.txt
  else echo "和入库的那一份（gate-test/gate-test.txt）规范化后不同" | tee -a $OUT/gate-test.txt; fi
fi
cat $OUT/gate-test.txt
