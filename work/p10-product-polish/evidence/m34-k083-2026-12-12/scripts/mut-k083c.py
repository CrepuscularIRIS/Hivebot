#!/usr/bin/env python3
"""K-083 第 3 处的变异实跑：把 gui-footprint-check.sh 改坏七种样子，各跑一遍 goto_team 和 page_wait 两个测试文件，看该红的红不红。
每个变异另外看一眼 pytest 的输出里有没有 node 报的 SyntaxError：把表达式改成了语法错的，红得再多也不算数（第五个提交入库的 mut-5 第一版就是这样，复查 review43-2 指出；见 mut-5-first.txt）。
只写 /tmp/r43-run/k083/out/mut-*.txt；跑完把脚本还原，核对 sha256 和改好的那一份相同。用法：python3 mut-k083c.py <检出>"""
import hashlib, io, subprocess, sys, datetime
R = sys.argv[1]; OUT = "/tmp/r43-run/k083/out/mut"      # 和 red.txt、mut-4-first.txt 放在一起
F = R + "/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
T = ["scripts/tests/ui_footprint_goto_team_test.py", "scripts/tests/page_wait_test.py"]
orig = io.open(F, encoding="utf-8").read()
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
XY = 'document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button")'
TNEW = '''(() => { const cur = [...document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button[aria-current=page]")].find(e => e.getClientRects().length > 0); if (!cur) return "no"; return ((cur.innerText || cur.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team" ? "team" : "no" })()'''
TOLD = '''(() => { const h = [...document.querySelectorAll("h1,h2,h3,[class*=title]")].filter(e => e.getClientRects().length > 0).map(e => (e.innerText || "").trim()); return h.some(t => t === "Team") ? "team" : "no" })()'''
WAIT = "document.querySelectorAll('[role=dialog] nav[class*=settings-nav] button')"
VIS = '.find(e => e.getClientRects().length > 0)'      # 只换这一个谓词；第一版连数组的右括号和空值判断一起换掉了，改出来的是语法错（复查 review43-2 的不阻塞 1）
FIRST = 'const b = all[0]; if (!b) return "";'
muts = [
    ("mut-0", "对照：不改", {}),
    ("mut-1", "找钮的那一条退回整个页面上找（document.querySelectorAll(\"button\")）", {XY: 'document.querySelectorAll("button")'}),
    ("mut-2", "成功的条件退回「整页里可见的标题正好有一个是 Team」", {TNEW: TOLD}),
    ("mut-3", "成功的条件不认 aria-current：左栏里有一项叫 Team 就算", {TNEW: '''(() => { const cur = [...document.querySelectorAll("[role=dialog] nav[class*=settings-nav] button")].find(e => e.getClientRects().length > 0 && ((e.innerText || e.getAttribute("aria-label") || "").trim().split("\\n")[0]).trim() === "Team"); if (!cur) return "no"; return "team" })()'''}),
    ("mut-4", "open_settings 里等设置窗左栏的那一条退回整个页面上找", {WAIT: "document.querySelectorAll('button')"}),
    ("mut-5", "认成功那一条拿掉可见过滤：.find(e => e.getClientRects().length > 0) 换成 .find(() => true)（review-r43a 的变异 mA；补测试之前活着）", {VIS: ".find(() => true)"}),
    ("mut-6", "找钮那一条 all[0] 改成 all.at(-1)（另一种取最后一个的写法；review-r43a 的变异 mB，补测试之前活着）", {FIRST: 'const b = all.at(-1); if (!b) return "";'}),
]
ok_all = True
for name, what, subs in muts:
    s = orig
    for old, new in subs.items():
        assert s.count(old) == 1, (name, old[:50], s.count(old))
        s = s.replace(old, new)
    io.open(F, "w", encoding="utf-8").write(s)
    try:
        r = subprocess.run(["python3", "-m", "pytest", "-q"] + T, cwd=R, capture_output=True, text=True, timeout=300)
    finally:
        io.open(F, "w", encoding="utf-8").write(orig)
    tail = [l for l in r.stdout.splitlines() if l.startswith("FAILED") or " passed" in l or " failed" in l]
    red = [l.split("::")[-1].split(" ")[0] for l in tail if l.startswith("FAILED")]
    want_red = name != "mut-0"
    good = (r.returncode != 0 and red) if want_red else (r.returncode == 0)
    syn = "SyntaxError" in r.stdout      # 变异把页面表达式改成了语法错：红得再多也不能算数（第一版的 mut-5 就是这样的，见 mut-5-first.txt）
    good = good and not syn
    ok_all = ok_all and good
    with io.open(OUT + "/" + name + ".txt", "w", encoding="utf-8") as f:
        f.write("# " + name + "：" + what + "\n")
        f.write("# 变异对象 " + F + "（改后 sha256 前 16 位 " + sha(s) + "；改好的那一份 " + sha(orig) + "）；在 " + R + " 上跑；" + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
        f.write("# 跑的是 python3 -m pytest -q " + " ".join(T) + "\n")
        f.write("pytest 退出码：" + str(r.returncode) + "\n")
        f.write("语法检查：" + ("pytest 的输出里有 node 报的 SyntaxError——这个变异把表达式改坏了，红的不算数" if syn else "输出里没有 SyntaxError") + "\n")
        for l in tail: f.write(l + "\n")
        f.write("结论：" + (("全绿（对照）" if not want_red else "该红的都红了") if good else ("不对：变异把表达式改成了语法错" if syn else "不对：和预期不符")) + "\n")
    print(name, "rc=" + str(r.returncode), "|", "；".join(x[:150] for x in tail[-3:]), "|", "红的有：" + ",".join(red) if red else "")
assert io.open(F, encoding="utf-8").read() == orig
print("脚本已还原（sha256 前 16 位 " + sha(io.open(F, encoding="utf-8").read()) + "）；" + ("七个变异的结论都和预期相符" if ok_all else "有和预期不符的"))
