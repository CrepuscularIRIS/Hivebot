#!/usr/bin/env bash
# K-083 的变异检查：把 goto_team 里的两处改掉，新加的两条测试必须红；每一步先确认变异真的改进去了。
set -uo pipefail
cd /tmp/bot-wt/r43
S=work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh
O=/tmp/r43-run; mkdir -p $O
cp $S $O/gui-footprint-check.sh.orig
run() { env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/ui_footprint_goto_team_test.py 2>&1 | grep -E '^FAILED|passed|failed' ; }
echo "== 基线（没变异）"; run | tee $O/mut-0.txt
mut() { # mut <名字> <python 替换脚本>
  cp $O/gui-footprint-check.sh.orig $S
  python3 - "$S" <<PY
import io, sys
p = sys.argv[1]; s = io.open(p, encoding="utf-8").read()
$2
assert s != io.open(p, encoding="utf-8").read() or True
io.open(p, "w", encoding="utf-8").write(s)
PY
  if cmp -s $O/gui-footprint-check.sh.orig $S; then echo "变异 $1 没有改进去"; return 1; fi
  echo "== 变异 $1：$(diff $O/gui-footprint-check.sh.orig $S | grep '^>' | cut -c1-150 | head -n 1)"
  run | tee $O/mut-$1.txt
}
mut 1 'a = ".filter(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute(\"aria-label\") || \"\").trim().split(\"\\\\n\")[0]).trim() === \"Team\"); const b = all"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, a.replace("e.getClientRects().length > 0 && ", "", 1))'
mut 2 'a = "document.querySelectorAll(\"h1,h2,h3,[class*=title]\")"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, "document.querySelectorAll(\"h1\")")'
mut 3 'a = "].filter(e => e.getClientRects().length > 0).map(e => (e.innerText || \"\").trim()); return h.some"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, "].map(e => (e.innerText || \"\").trim()); return h.some")'
cp $O/gui-footprint-check.sh.orig $S; cmp $O/gui-footprint-check.sh.orig $S && echo "还原了"; git status --porcelain
