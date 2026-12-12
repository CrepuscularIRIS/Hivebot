#!/usr/bin/env python3
"""留证：mut-4（open_settings 里等设置窗左栏的那一条退回整个页面上找）对着第一版的测试跑，没有红。
第一版的 page_wait_test.py 用「这一行里有没有 settings-nav 这几个字」认出等 Team 的那一条再做多的两种情形；选择器一被改掉，这几个字也没了，多的核对整段跳过。
改成按「等的是哪个钮」（label == "Team"）认这一行。这里把那一行临时换回第一版，对着改坏的脚本跑一遍，留输出；跑完两个文件都还原并核对 sha256。
用法：python3 mut4-first.py <检出>"""
import hashlib, io, subprocess, sys, datetime
R = sys.argv[1]; OUT = "/tmp/r43-run/k083/out/mut"
F = R + "/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
P = R + "/scripts/tests/page_wait_test.py"
T = ["scripts/tests/ui_footprint_goto_team_test.py", "scripts/tests/page_wait_test.py"]
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
orig, origp = io.open(F, encoding="utf-8").read(), io.open(P, encoding="utf-8").read()
NEWL = '''                    if label == "Team":'''
OLDL = '''                    if "settings-nav" in line:'''
assert origp.count(NEWL) == 1, origp.count(NEWL)
WAIT = "document.querySelectorAll('[role=dialog] nav[class*=settings-nav] button')"
assert orig.count(WAIT) == 1
try:
    io.open(F, "w", encoding="utf-8").write(orig.replace(WAIT, "document.querySelectorAll('button')"))
    io.open(P, "w", encoding="utf-8").write(origp.replace(NEWL, OLDL))
    r = subprocess.run(["python3", "-m", "pytest", "-q"] + T, cwd=R, capture_output=True, text=True, timeout=300)
finally:
    io.open(F, "w", encoding="utf-8").write(orig); io.open(P, "w", encoding="utf-8").write(origp)
assert io.open(F, encoding="utf-8").read() == orig and io.open(P, encoding="utf-8").read() == origp
tail = [l for l in r.stdout.splitlines() if l.startswith("FAILED") or " passed" in l or " failed" in l]
with io.open(OUT + "/mut-4-first.txt", "w", encoding="utf-8") as f:
    f.write("# mut-4 第一遍（测试的第一版）：没有红——多的那两种情形按「这一行里有没有 settings-nav 这几个字」才核对，选择器被改掉之后整段跳过\n")
    f.write("# 变异对象 " + F + "（改后 sha256 前 16 位 " + sha(orig.replace(WAIT, "document.querySelectorAll('button')")) + "）；测试 " + P + " 的第一版（把 if label == \"Team\" 那一行换回 if \"settings-nav\" in line；sha256 前 16 位 " + sha(origp.replace(NEWL, OLDL)) + "）；在 " + R + " 上跑；" + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
    f.write("# 跑的是 python3 -m pytest -q " + " ".join(T) + "\n")
    f.write("pytest 退出码：" + str(r.returncode) + "\n")
    for l in tail: f.write(l + "\n")
    f.write("结论：" + ("没有红（测试判得太松：改法见 mut-4.txt）" if r.returncode == 0 else "红了（和第一遍看到的不一样，核对）") + "\n")
    f.write("# 两个文件都已还原：脚本 " + sha(io.open(F, encoding="utf-8").read()) + "，测试 " + sha(io.open(P, encoding="utf-8").read()) + "\n")
print("mut-4 对着测试的第一版：rc=" + str(r.returncode), "|", [l for l in tail if " passed" in l or " failed" in l][0])
