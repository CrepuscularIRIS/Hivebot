#!/usr/bin/env bash
# 第三轮复验收尾（accept3-r29）：六项变异检查。副本 /tmp/r29-accept-3-own/mut（rsync 自检出，不带 .git）；检出 /tmp/r29-accept-3/src 不动。
# 每一项：记下四个文件的 sha256 → 变异 → 跑整份 wait_window_test.py（-rf 列出变红的测试）→ 还原 → cmp。
# 输出里的长行用 python 截断（GNU cut -c 按字节切，会把汉字切成半个，上一轮的 exp.log 就是这么坏的）。
set -u
SRC=/tmp/r29-accept-3/src
M=/tmp/r29-accept-3-own/mut
OUT=/tmp/r29-accept-3/mutation-own
mkdir -p "$OUT"
[ -d "$M" ] || rsync -a --exclude=.git "$SRC/" "$M/"
cd "$M" || exit 9
E=work/p10-product-polish/evidence
UP=$E/m3-crash-recovery-2026-12-08/scripts/gui-up.sh
SET=$E/m15-wait-window-2026-12-09/scripts/settle-home.sh
TIM=$E/m15-wait-window-2026-12-09/scripts/startup-timing.sh
CRH=$E/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh
FILES="$UP $SET $TIM $CRH"
standins() { pgrep -u "$(id -u)" -f 'do sleep 1; don[e]' | wc -l; }
xvfb98() { pgrep -u "$(id -u)" -f '^Xvfb :98( |$)' | tr '\n' ' '; }
trunc() { python3 -c 'import sys
for l in sys.stdin.buffer.read().decode("utf-8","replace").splitlines(): print(l[:230])'; }
sha() { for f in $FILES; do sha256sum "$f" | cut -c1-12 | tr '\n' ' '; done; echo; }
restore() {
  for f in $FILES; do cp -p "$SRC/$f" "$f"; done
  echo "   还原后与变异前（=检出）cmp：$(for f in $FILES; do cmp -s "$f" "$SRC/$f" && printf 'same ' || printf 'DIFF '; done)| sha256 前 12 位：$(sha)"
}
run() {   # run <名字>：整份 wait_window_test.py；打印 rc、最后一行、变红的测试
  python3 -m pytest -q scripts/tests/wait_window_test.py -rf > "$OUT/$1.raw" 2>&1; local rc=$?
  iconv -f UTF-8 -t UTF-8 -c "$OUT/$1.raw" > "$OUT/$1.txt"; rm -f "$OUT/$1.raw"
  echo "   pytest rc=$rc  $(tail -n 1 "$OUT/$1.txt")"
  grep -E '^FAILED' "$OUT/$1.txt" | sed -E 's#^FAILED scripts/tests/wait_window_test\.py::#   变红：#' | trunc
}
reap_x98() {   # 只清这次跑变异期间新出现的 Xvfb :98，而且要它的 cwd 在副本里；原来就有的不动
  local p C
  for p in $(xvfb98); do
    case "$X0" in *" $p "*) echo "   Xvfb :98（PID $p）不是这次起的，不动"; continue;; esac
    C="$(readlink "/proc/$p/cwd" 2>/dev/null)"
    case "$C" in
      "$M"|/tmp/pytest-of-*) kill "$p" 2>/dev/null && echo "   清掉这次变异留下的 Xvfb :98（PID $p，cwd $C）";;
      *) echo "   Xvfb :98（PID $p）的 cwd 是 $C，不在副本里，不动";;
    esac
  done
  sleep 1; echo "   现在 Xvfb :98：[$(xvfb98)]"
}
echo "== 开始 $(date '+%F %T')  load=$(cut -d' ' -f1 /proc/loadavg)  副本 $M"
echo "   变异前四个文件与检出 cmp：$(for f in $FILES; do cmp -s "$f" "$SRC/$f" && printf 'same ' || printf 'DIFF '; done)| sha256 前 12 位（gui-up settle timing crash-check）：$(sha)"
X0=" $(xvfb98 | sed 's/ $//') "; echo "   开跑前已有的 Xvfb :98：[$(xvfb98)]"
echo "== 基线（没变异）"; run baseline; echo "   替身残留: $(standins)  Xvfb :98: [$(xvfb98)]"
echo "== M1 去掉 gui-up.sh 收尾里的 SIGKILL（kill -9 那一行）"
python3 - "$UP" <<'PY'
import sys
p=sys.argv[1]; L=open(p,encoding='utf-8').read().split('\n'); n=len(L)
L=[l for l in L if 'kill -9 $pids' not in l]; assert len(L)==n-1, (n, len(L))
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
echo "   变异后 gui-up.sh 与检出相差的行：$(diff "$SRC/$UP" "$UP" | grep -c '^[<>]')"; run M1; restore; reap_x98; echo "   替身残留: $(standins)"
echo "== M2 去掉 source 之后的 declare -F wait_window 检查"
python3 - "$UP" <<'PY'
import sys
p=sys.argv[1]; L=open(p,encoding='utf-8').read().split('\n'); n=len(L)
L=[l for l in L if 'declare -F wait_window' not in l]; assert len(L)==n-1, (n, len(L))
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
echo "   变异后 gui-up.sh 与检出相差的行：$(diff "$SRC/$UP" "$UP" | grep -c '^[<>]')"; run M2; restore; reap_x98; echo "   替身残留: $(standins)"
echo "== M3 等到了窗口打印地址时不去掉问号后面的部分（.split(\"?\")[0]）"
python3 - "$UP" <<'PY'
import sys
p=sys.argv[1]; L=open(p,encoding='utf-8').read().split('\n')
idx=[i for i,l in enumerate(L) if 'p.get("type") == "page": print("page:"' in l]; assert len(idx)==1, idx
assert L[idx[0]].count('.split("?")[0]')==1, L[idx[0]]
L[idx[0]]=L[idx[0]].replace('.split("?")[0]','')
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
echo "   变异后 gui-up.sh 与检出相差的行：$(diff "$SRC/$UP" "$UP" | grep -c '^[<>]')"; run M3; restore; reap_x98; echo "   替身残留: $(standins)"
echo "== MA 去掉 settle-home.sh 里退出码 5 那一行"
python3 - "$SET" <<'PY'
import sys
p=sys.argv[1]; L=open(p,encoding='utf-8').read().split('\n'); n=len(L)
idx=[i for i,l in enumerate(L) if 'exit 5; }' in l]; assert len(idx)==1, idx
del L[idx[0]]
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
echo "   变异后 settle-home.sh 与检出相差的行：$(diff "$SRC/$SET" "$SET" | grep -c '^[<>]')"; run MA; restore; reap_x98; echo "   替身残留: $(standins)"
echo "== MB startup-timing.sh 应用没启动的早退不走 cleanup"
python3 - "$TIM" <<'PY'
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
old='  cleanup; exit "${RC0:-4}"'; assert s.count(old)==1, s.count(old)
open(p,'w',encoding='utf-8').write(s.replace(old,'  exit "${RC0:-4}"'))
PY
echo "   变异后 startup-timing.sh 与检出相差的行：$(diff "$SRC/$TIM" "$TIM" | grep -c '^[<>]')"; run MB; restore; reap_x98; echo "   替身残留: $(standins)"
echo "== MC crash-recovery-check.sh 的报错语里把 settle-home.sh 换成 fresh-boot.sh"
python3 - "$CRH" <<'PY'
import sys
p=sys.argv[1]; L=open(p,encoding='utf-8').read().split('\n')
idx=[i for i,l in enumerate(L) if 'worker 现在不是空闲的' in l]; assert len(idx)==1, idx
L[idx[0]]=L[idx[0]].replace('work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/settle-home.sh','fresh-boot.sh')
assert 'settle-home.sh' not in L[idx[0]]
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
echo "   变异后 crash-recovery-check.sh 与检出相差的行：$(diff "$SRC/$CRH" "$CRH" | grep -c '^[<>]')"; run MC; restore; reap_x98; echo "   替身残留: $(standins)"
echo "== 结束 $(date '+%F %T')  load=$(cut -d' ' -f1 /proc/loadavg)"
echo "   副本里四个文件与检出 cmp：$(for f in $FILES; do cmp -s "$f" "$SRC/$f" && printf 'same ' || printf 'DIFF '; done)| sha256 前 12 位：$(sha)"
echo "   检出 git status --short：$(git -C "$SRC" status --short | wc -l) 行；HEAD $(git -C "$SRC" rev-parse --short HEAD)"
echo "   替身残留 $(standins) 个；Xvfb :98 [$(xvfb98)]；应用/引擎：$(ps -eo args | grep -E 'squashfs-root/dsbot|host[.]mjs' | grep -v grep | wc -l) 个"
