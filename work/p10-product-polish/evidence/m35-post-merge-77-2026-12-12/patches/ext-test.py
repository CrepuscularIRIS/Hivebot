#!/usr/bin/env python3
"""M3 的核对：树外的三份原件（两份审查结论、accept-run.sh）不在 /tmp 的时候，入库的 mk35.py 改读树里入库的那一份，重出来的一样；
在、可是和树里的那一份不一样的时候要被拦下；审查结论的修改时刻变了也要被拦下。
做法：把入库的 mk35.py 拷到临时目录，只把 EXT 里那三个路径换成指定的，对着同一个检出跑一遍（不带 --write），看结果。不动检出里的任何文件。
被改过的「原件」是从树里入库的那一份拷到临时目录再改的——这个脚本自己不读 /tmp/r39-run、/tmp/r38-run（PR #79 复查 review45-2 的 M1：
原来的写法在这两个目录清掉之后会 FileNotFoundError，核对脚本整体是 FAIL；改在 PR #79 的第三个提交里）。
用法：ext-test.py <检出>（要 /tmp/r43-run 在）"""
import io, os, re, shutil, subprocess, sys, tempfile
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/"); NL = chr(10)
E = "work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/"
src = io.open(R + "/" + E + "patches/mk35.py", encoding="utf-8").read()
K1, K2, K3 = "/tmp/r39-run/keep/review44-1.md", "/tmp/r39-run/keep/review44-2.md", "/tmp/r38-run/accept-run.sh"
assert [src.count(k) for k in (K1, K2, K3)] == [1, 1, 1], [src.count(k) for k in (K1, K2, K3)]
assert not os.path.exists("/tmp/r43-run/nonexistent"), "/tmp/r43-run/nonexistent 不该在"
def tree(rel): return open(R + "/" + E + rel, "rb").read()      # 树里入库的那一份
TD = tempfile.mkdtemp(prefix="ext-test-"); OK = 1
def run(pairs):      # pairs：[(旧路径, 新路径)]；跑拷出来的那一份 mk35.py，返回 (退出码, 最后一行)
    s = src
    for o, n in pairs:
        assert s.count(o) == 1, (o, s.count(o)); s = s.replace(o, n)
    io.open(TD + "/mk35.py", "w", encoding="utf-8").write(s)
    p = subprocess.run([sys.executable, TD + "/mk35.py", R], capture_output=True, text=True)
    return p.returncode, ((p.stdout + p.stderr).rstrip(NL).split(NL) or [""])[-1]
def line(name, rc, last, want_rc, wants):
    global OK
    good = rc == want_rc and all(w in last for w in wants)
    if not good: OK = 0
    print("%s：rc=%d；%s%s" % (name, rc, "拦下了——" if (good and rc == 1) else "", last))
r, l = run([(k, k.replace("/tmp/r39-run/keep/", "/tmp/r43-run/nonexistent/keep/").replace("/tmp/r38-run/", "/tmp/r43-run/nonexistent/")) for k in (K1, K2, K3)])
line("A（三份原件都不在）", r, l, 0, ["这一页和重出来的一样"])
io.open(TD + "/review44-2.md", "wb").write(tree("reviews/review44-2.md") + NL.encode())      # 比树里入库的那一份多一行
r, l = run([(K2, TD + "/review44-2.md")])
line("B（第二份审查结论多了一行）", r, l, 1, ["树里入库的和 /tmp 的原件不一样", "reviews/review44-2.md"])
c = tree("patches/accept-run.sh"); io.open(TD + "/accept-run.sh", "wb").write(b"?" + c[1:])      # 改了一个字节
r, l = run([(K3, TD + "/accept-run.sh")])
line("C（accept-run.sh 改了一个字节）", r, l, 1, ["树里入库的和 /tmp 的原件不一样", "patches/accept-run.sh"])
shutil.copyfile(R + "/" + E + "reviews/review44-1.md", TD + "/review44-1.md")          # 字节相同、修改时刻是现在
r, l = run([(K1, TD + "/review44-1.md")])
line("D（第一份审查结论字节相同、修改时刻变了）", r, l, 1, ["reviews/review44-1.md", "15:53:39"])
shutil.rmtree(TD)
print("EXT TEST: " + ("PASS" if OK == 1 else "FAIL")); sys.exit(0 if OK == 1 else 1)
