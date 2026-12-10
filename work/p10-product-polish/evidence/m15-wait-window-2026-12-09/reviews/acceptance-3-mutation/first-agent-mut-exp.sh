#!/usr/bin/env bash
# 第三轮复验：pytest + 六项变异检查（在副本 /tmp/r29-accept-3/mut 上；检出 /tmp/r29-accept-3/src 不动）
set -u
SRC=/tmp/r29-accept-3/src
M=/tmp/r29-accept-3/mut
OUT=/tmp/r29-accept-3/mutation
mkdir -p "$OUT"
cd "$SRC" || exit 9
echo "== pytest in checkout ($(date +%T))"
python3 -m pytest scripts/tests -q > "$OUT/pytest.txt" 2>&1; echo "pytest rc=$? $(date +%T)"; tail -n 2 "$OUT/pytest.txt"
[ -d "$M" ] || rsync -a --exclude=.git "$SRC/" "$M/"
cd "$M" || exit 9
E=work/p10-product-polish/evidence
UP=$E/m3-crash-recovery-2026-12-08/scripts/gui-up.sh
SET=$E/m15-wait-window-2026-12-09/scripts/settle-home.sh
TIM=$E/m15-wait-window-2026-12-09/scripts/startup-timing.sh
CRH=$E/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh
standins() { pgrep -u "$(id -u)" -f 'do sleep 1; don[e]' | wc -l; }
t() { python3 -m pytest -q scripts/tests/wait_window_test.py -k "$1" 2>&1 | tail -n 3 | cut -c1-190; }
restore() { for f in "$UP" "$SET" "$TIM" "$CRH"; do cp -p "$SRC/$f" "$f"; cmp -s "$f" "$SRC/$f" || echo "RESTORE FAILED $f"; done; echo "   还原后与检出逐字节相同：$(for f in "$UP" "$SET" "$TIM" "$CRH"; do cmp -s "$f" "$SRC/$f" && echo -n ok || echo -n DIFF; done)"; }
mut() { python3 - "$@"; }
echo "== 基线：六条目标测试（没改）"
echo "   [M1 目标] $(t 'never_sees_the_team_window and sigkill' | tail -n 1)"
echo "   [M2 目标] $(t 'has_no_wait_window' | tail -n 1)"
echo "   [M3 目标] $(t 'prints_its_address_without_the_token' | tail -n 1)"
echo "   [MA 目标] $(t 'settle_script_fails' | tail -n 1)"
echo "   [MB 目标] $(t 'cleans_up_when_the_app_never_starts' | tail -n 1)"
echo "   [MC 目标] $(t 'busy_worker_messages' | tail -n 1)"
echo "== M1 去掉 gui-up.sh 收尾里的 kill -9 那一行"
mut "$UP" <<'PY'
import sys
p=sys.argv[1]; L=open(p,encoding='utf-8').read().split('\n'); n=len(L)
L=[l for l in L if 'kill -9 $pids' not in l]; assert len(L)==n-1
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
t 'never_sees_the_team_window and sigkill' | sed 's/^/   /'; restore; echo "   替身残留: $(standins)"
echo "== M2 去掉 source 之后的 declare -F wait_window 检查"
mut "$UP" <<'PY'
import sys
p=sys.argv[1]; L=open(p,encoding='utf-8').read().split('\n'); n=len(L)
L=[l for l in L if 'declare -F wait_window' not in l]; assert len(L)==n-1
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
t 'has_no_wait_window' | sed 's/^/   /'; restore
echo "== M3 等到了窗口打印地址时不去掉问号后面的部分"
mut "$UP" <<'PY'
import sys
p=sys.argv[1]; L=open(p,encoding='utf-8').read().split('\n')
idx=[i for i,l in enumerate(L) if 'p.get("type") == "page": print("page:"' in l]; assert len(idx)==1, idx
assert '.split("?")[0]' in L[idx[0]]; L[idx[0]]=L[idx[0]].replace('.split("?")[0]','')
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
t 'prints_its_address_without_the_token' | sed 's/^/   /'; restore
echo "== MA 去掉 settle-home.sh 里退出码 5 那一行"
grep -n 'exit 5' "$SET" | cut -c1-100 | sed 's/^/   原行: /'
mut "$SET" <<'PY'
import sys
p=sys.argv[1]; L=open(p,encoding='utf-8').read().split('\n'); n=len(L)
L=[l for l in L if 'exit 5; }' not in l]; assert len(L)==n-1
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
t 'settle_script_fails' | sed 's/^/   /'; restore; echo "   替身残留: $(standins)"
echo "== MB startup-timing.sh 应用没启动的早退不走 cleanup"
mut "$TIM" <<'PY'
import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
old='  cleanup; exit "${RC0:-4}"'; assert s.count(old)==1, s.count(old)
open(p,'w',encoding='utf-8').write(s.replace(old,'  exit "${RC0:-4}"'))
PY
t 'cleans_up_when_the_app_never_starts' | sed 's/^/   /'; restore
echo "== MC crash-recovery-check.sh 的报错语去掉 settle-home.sh"
mut "$CRH" <<'PY'
import sys,re
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
L=s.split('\n'); idx=[i for i,l in enumerate(L) if 'worker 现在不是空闲的' in l]; assert len(idx)==1, idx
L[idx[0]]=L[idx[0]].replace('work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/settle-home.sh','fresh-boot.sh')
assert 'settle-home.sh' not in L[idx[0]]
open(p,'w',encoding='utf-8').write('\n'.join(L))
PY
t 'busy_worker_messages' | sed 's/^/   /'; restore
echo "== 结束：替身残留 $(standins) 个；副本四个文件与检出相同：$(for f in "$UP" "$SET" "$TIM" "$CRH"; do cmp -s "$f" "$SRC/$f" && echo -n ok || echo -n DIFF; done)"
echo "检出改动: $(git -C "$SRC" status --porcelain | wc -l) 个"
