#!/usr/bin/env python3
"""第 37 轮 K-073 的后半（R3）的实现：page-wait.sh 加 page_wait_eval；界面核对的 R3 三处读改成等到有再读。
用法：python3 fix-c4.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
BT = chr(96)
DOL = chr(36)

# ---------- scripts/lib/page-wait.sh ----------
p = ROOT / "scripts/lib/page-wait.sh"
t = p.read_text(encoding="utf-8")
OLD_USE = """#       page_wait_text <上限秒> <文字> <探针命令…>
"""
NEW_USE = """#       page_wait_text <上限秒> <文字> <探针命令…>
#       page_wait_eval <上限秒> <js 表达式> <探针命令…>   （同一天补的，给 R3 用）
"""
assert t.count(OLD_USE) == 1
t = t.replace(OLD_USE, NEW_USE)
assert t.rstrip("\n").endswith("  return 1\n}".replace("\\n", "\n")), "库文件的结尾变了"
FN = r'''

# page_wait_eval <上限秒> <js 表达式> <探针命令…>
#   每 0.5 秒让探针求一次这个表达式的值（调它的 eval <表达式>），输出不是空的就停：回显这个值、返回 0。
#   到上限输出一直是空的：回显最后读到的（空）、返回 1——判据据此说「找不到」。
#   探针出错（退出码不是 0）的那一次不算有，接着等；到上限它还在出错：返回它最后一次的退出码——判据据此说「页面出错」。
#   探针的 stderr 原样往外写，判据自己接。
#   为什么要有它：界面三处核对的 R3 读 Team 页的成员行、读 Bot 详情里的下拉，原来点完各等固定秒数读一次，
#   页面慢一点就读到空，判成「找不到成员 Bot」「找不到下拉」。
page_wait_eval() {
  local limit="$1" expr="$2"
  shift 2
  local t0=$SECONDS out="" rc=0
  while :; do
    out="¤("$@" eval "$expr")"
    rc=$?
    if [ "$rc" = 0 ] && [ -n "$out" ]; then printf '%s\n' "$out"; return 0; fi
    [ $((SECONDS - t0)) -ge "$limit" ] && break
    sleep 0.5
  done
  printf '%s\n' "$out"
  [ "$rc" = 0 ] && return 1
  return "$rc"
}
'''
FN = FN.replace("¤", DOL)
t = t.rstrip("\n") + "\n" + FN
LIB_NEW = t

# ---------- gui-footprint-check.sh ----------
f = ROOT / "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
L = f.read_text(encoding="utf-8").split("\n")


def one(prefix):
    hit = [i for i, l in enumerate(L) if l.startswith(prefix)]
    assert len(hit) == 1, (prefix, hit)
    return hit[0]


i = one('. "$REPO/scripts/lib/page-wait.sh" 2>/dev/null; declare -F page_wait_text >/dev/null || {')
assert "或者里面没有 page_wait_text 函数" in L[i]
L[i] = (L[i].replace('declare -F page_wait_text >/dev/null || {', 'declare -F page_wait_text >/dev/null && declare -F page_wait_eval >/dev/null || {')
        .replace("或者里面没有 page_wait_text 函数", "或者里面没有 page_wait_text、page_wait_eval 函数"))

END = '})()" 2>"$XYERR")"; XYRC=$?'
i = one('  XYR="$($P eval "')
assert L[i].endswith(END), L[i][-60:]
L[i] = L[i].replace('XYR="$($P eval "', 'XYR="$(page_wait_eval 15 "', 1)[:-len(' 2>"$XYERR")"; XYRC=$?')] + ' $P 2>"$XYERR")"; XYRC=$?'
i = one('  else $P xy $XYR >/dev/null; sleep 2.5')
L[i] = '  else $P xy $XYR >/dev/null   # 点开成员 Bot 的详情；下面读到下拉那颗钮才算（最多等 15 秒，K-073）'
END = '})()" 2>"$XYERR")"; XYBC=$?'
i = one('    XYB="$($P eval "')
assert L[i].endswith(END), L[i][-60:]
L[i] = L[i].replace('XYB="$($P eval "', 'XYB="$(page_wait_eval 15 "', 1)[:-len(' 2>"$XYERR")"; XYBC=$?')] + ' $P 2>"$XYERR")"; XYBC=$?'
i = one('    else $P xy $XYB >/dev/null; sleep 1.5')
WAIT = ('    page_wait_eval 15 "(() => { const o = [...document.querySelectorAll(\'[role=option],[role=menuitem],[role=menuitemradio]\')]'
        '.filter(e => e.getClientRects().length > 0); return o.length ? \'open\' : \'\' })()" $P >/dev/null 2>&1   # 等下拉的选项画出来再读')
L[i:i + 1] = ['    else $P xy $XYB >/dev/null   # 点开下拉；下一行等到选项画出来（最多等 15 秒，K-073）', WAIT]
FOOT_NEW = "\n".join(L)

for name, old, new in (("page-wait.sh", None, LIB_NEW), ("gui-footprint-check.sh", None, FOOT_NEW)):
    pass
out = {"scripts/lib/page-wait.sh": LIB_NEW, "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh": FOOT_NEW}
for rel, text in out.items():
    for bad in ("¤",):
        assert bad not in text, rel
print("ok")
if WRITE:
    (ROOT / "scripts/lib/page-wait.sh").write_text(LIB_NEW, encoding="utf-8")
    f.write_text(FOOT_NEW, encoding="utf-8")
    print("written")
