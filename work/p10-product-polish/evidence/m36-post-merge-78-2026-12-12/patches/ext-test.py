#!/usr/bin/env python3
"""N1 的核对（m36）：/tmp/r44-run 不在的时候，入库的 mk36.py 改读树里入库的那一份（这一笔自己的脚本、说明和审查结论），重出来的一样；
/tmp/r44-run 里的脚本被改过的时候、回测的原件（/tmp/r43-run）不在的时候，都要被拦下。
做法：把入库的 mk36.py 拷到临时目录，只把 W 或 Q 换成指定的，对着同一个检出跑一遍（不带 --write），看结果。不动检出里的任何文件。
三种情形都不读 /tmp/r44-run：被改过的那一份「原件」是从树里入库的那一份拷到临时目录再改的（PR #79 复查 review45-2 的 M1：
原来的写法在这里硬读 /tmp/r44-run/docs-r44a.py，那个目录清掉之后核对脚本整体是 FAIL）。
用法：ext-test.py <检出>（要 /tmp/r43-run 在）"""
import io, os, shutil, subprocess, sys, tempfile
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/"); NL = chr(10)
E = "work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/"
src = io.open(R + "/" + E + "patches/mk36.py", encoding="utf-8").read()
KW, KQ = 'W = "/tmp/r44-run/"', 'Q = "/tmp/r43-run/"'
assert src.count(KW) == 1 and src.count(KQ) == 1, (src.count(KW), src.count(KQ))
assert not os.path.exists("/tmp/r44-run/nonexistent") and not os.path.exists("/tmp/r43-run/nonexistent"), "nonexistent 目录不该在"
TD = tempfile.mkdtemp(prefix="ext-test-"); OK = 1
def run(pairs):      # pairs：[(旧的那一段, 新的那一段)]；跑拷出来的那一份 mk36.py，返回 (退出码, 最后一行)
    s = src
    for o, n in pairs:
        assert s.count(o) == 1, (o, s.count(o)); s = s.replace(o, n)
    io.open(TD + "/mk36.py", "w", encoding="utf-8").write(s)
    p = subprocess.run([sys.executable, TD + "/mk36.py", R], capture_output=True, text=True)
    return p.returncode, ((p.stdout + p.stderr).rstrip(NL).split(NL) or [""])[-1]
def line(name, rc, last, want_rc, wants):
    global OK
    good = rc == want_rc and all(w in last for w in wants)
    if not good: OK = 0
    print("%s：rc=%d；%s%s" % (name, rc, "拦下了——" if (good and rc == 1) else "", last))
r, l = run([(KW, 'W = "/tmp/r44-run/nonexistent/"')])
line("A（/tmp/r44-run 不在）", r, l, 0, ["这一页和重出来的一样"])
os.mkdir(TD + "/w"); shutil.copyfile(R + "/" + E + "patches/docs-r44a.py", TD + "/w/docs-r44a.py")      # 从树里入库的那一份拷出来再改；只放这一份，其余的落到树里入库的那一份
io.open(TD + "/w/docs-r44a.py", "a", encoding="utf-8").write(NL + "# 被改过" + NL)
r, l = run([(KW, 'W = "' + TD + '/w/"')])
line("B（原件里的 docs-r44a.py 被改过）", r, l, 1, ["树里入库的和 /tmp/r44-run 里的不一样", "patches/docs-r44a.py"])
r, l = run([(KQ, 'Q = "/tmp/r43-run/nonexistent/"')])
line("C（回测的原件不在）", r, l, 1, ["FileNotFoundError"])
shutil.rmtree(TD)
print("EXT TEST: " + ("PASS" if OK == 1 else "FAIL")); sys.exit(0 if OK == 1 else 1)
