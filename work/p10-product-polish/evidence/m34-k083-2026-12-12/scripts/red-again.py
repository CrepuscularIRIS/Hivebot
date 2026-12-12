#!/usr/bin/env python3
"""留证：改好的测试对着没改的脚本跑，该红的红（先红后绿的那一遍「红」当时没有单独留输出文件，这里重做一遍）。
把 gui-footprint-check.sh 临时换成 80aeb909 的那一份（K-083 改之前的样子），跑 ui_footprint_goto_team_test.py 和 page_wait_test.py；跑完还原并核对 sha256。
用法：python3 red-again.py <检出> <输出文件>"""
import datetime, hashlib, io, subprocess, sys
R, OUT = sys.argv[1], sys.argv[2]
F = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
T = ["scripts/tests/ui_footprint_goto_team_test.py", "scripts/tests/page_wait_test.py"]
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]
orig = io.open(R + "/" + F, "rb").read()
old = subprocess.check_output(["git", "-C", R, "show", "80aeb909:" + F])
assert orig != old
head = subprocess.check_output(["git", "-C", R, "rev-parse", "--short", "HEAD"]).decode().strip()
try:
    io.open(R + "/" + F, "wb").write(old)
    r = subprocess.run(["python3", "-m", "pytest", "-q"] + T, cwd=R, capture_output=True, text=True, timeout=300)
finally:
    io.open(R + "/" + F, "wb").write(orig)
assert io.open(R + "/" + F, "rb").read() == orig
tail = [l for l in r.stdout.splitlines() if l.startswith("FAILED") or " passed" in l or " failed" in l]
with io.open(OUT, "w", encoding="utf-8") as f:
    f.write("# 改好的测试（工作区里的那两个测试文件；跑的时候 HEAD 是 " + head + "）对着没改的脚本（80aeb909 的 " + F + "，sha256 前 16 位 " + sha(old) + "）跑；跑完还原成 " + sha(orig) + "。\n")
    f.write("# 在 " + R + " 上跑；" + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "。跑的是 python3 -m pytest -q " + " ".join(T) + "\n")
    f.write("pytest 退出码：" + str(r.returncode) + "\n")
    for l in tail: f.write(l + "\n")
    f.write("结论：" + ("红了（该红的都红了）" if r.returncode != 0 and any(l.startswith("FAILED") for l in tail) else "没有红：不对") + "\n")
    f.write("# 脚本已还原（sha256 前 16 位 " + sha(io.open(R + "/" + F, "rb").read()) + "）\n")
print("rc=" + str(r.returncode), "|", [l for l in tail if " passed" in l or " failed" in l][0], "| 红的", sum(1 for l in tail if l.startswith("FAILED")), "条")
