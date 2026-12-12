#!/usr/bin/env python3
"""把第五个提交入库的 mut-5 第一版原样再做一遍，留一份能看的证据：它的替换把数组的右括号、分号和空值判断一起换掉了，
改出来的页面表达式是语法错，4 条红里 3 条和「可见过滤」无关（复查 review43-2 的不阻塞 1）。用法：python3 mut5-first.py <检出>
只写 /tmp/r43-run/k083/out/mut/mut-5-first.txt；跑完把脚本还原并核对 sha256。"""
import hashlib, io, subprocess, sys, datetime
R = sys.argv[1]; OUT = "/tmp/r43-run/k083/out/mut"
F = R + "/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
T = ["scripts/tests/ui_footprint_goto_team_test.py", "scripts/tests/page_wait_test.py"]
orig = io.open(F, encoding="utf-8").read()
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
VIS_FIRST = '].find(e => e.getClientRects().length > 0); if (!cur) return "no";'      # 第一版的锚点：多换了右括号、分号和空值判断
s = orig
assert s.count(VIS_FIRST) == 1, s.count(VIS_FIRST)
s = s.replace(VIS_FIRST, ".find(() => true)")
io.open(F, "w", encoding="utf-8").write(s)
try:
    r = subprocess.run(["python3", "-m", "pytest", "-q"] + T, cwd=R, capture_output=True, text=True, timeout=300)
finally:
    io.open(F, "w", encoding="utf-8").write(orig)
out = r.stdout
tail = [l for l in out.splitlines() if l.startswith("FAILED") or " passed" in l or " failed" in l]
red = [l.split("::")[-1].split(" ")[0] for l in tail if l.startswith("FAILED")]
nodeerr = [l.strip() for l in out.splitlines() if "SyntaxError" in l][:1]
assert io.open(F, encoding="utf-8").read() == orig
with io.open(OUT + "/mut-5-first.txt", "w", encoding="utf-8") as f:
    f.write("# mut-5 第一版（a8f2b8ca 里入库的那一份）：认成功那一条拿掉可见过滤——锚点多换了数组的右括号、分号和空值判断，改出来的是语法错\n")
    f.write("# 变异对象 " + F + "（改后 sha256 前 16 位 " + sha(s) + "；改好的那一份 " + sha(orig) + "）；在 " + R + " 上跑；" + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
    f.write("# 跑的是 python3 -m pytest -q " + " ".join(T) + "\n")
    f.write("pytest 退出码：" + str(r.returncode) + "\n")
    f.write("语法检查：" + ("pytest 的输出里有 node 报的 " + nodeerr[0][:120] if nodeerr else "输出里没有 SyntaxError") + "——红的不算数\n")
    for l in tail: f.write(l + "\n")
    f.write("结论：不对：变异把表达式改成了语法错；" + str(len(red)) + " 条红里只有 test_a_hidden_button_marked_as_the_current_page_does_not_count 一条和可见过滤有关\n")
print("mut-5-first：rc=" + str(r.returncode), "|", "；".join(x[:120] for x in tail[-2:]), "|", nodeerr[:1])
