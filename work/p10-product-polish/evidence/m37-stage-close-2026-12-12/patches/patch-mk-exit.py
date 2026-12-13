#!/usr/bin/env python3
"""review46-1 的 B9 第 3 条：mk30.py、mk32.py、mk33.py、mk34.py 只比对而不一致的时候退出码是 0（还打印「这一页写了」）。
改成 mk29.py 那样：不带 --write 而不一致就打印「和重出来的不一样」、sys.exit(1)。树里的和 /tmp 下重出用的原件一起改。"""
import io, subprocess
R = "/tmp/bot-wt/r46/"; E = "work/p10-product-polish/evidence/"; NL = chr(10)
OLD = ('else:' + NL + '    print("这一页写了（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")' + NL +
       '    if WRITE:' + NL + '        io.open(D + "README.md", "w", encoding="utf-8").write(text)' + NL)
NEW = ('else:' + NL + '    print("这一页%s（%d 行，%d 个文件）" % ("写了" if WRITE else "和重出来的不一样", len(text.splitlines()), n))' + NL +
       '    if not WRITE:' + NL + '        sys.exit(1)      # 只比对而不一致：退出码不能是 0（第 45 轮只读审查的 B9）' + NL +
       '    io.open(D + "README.md", "w", encoding="utf-8").write(text)' + NL)
JOBS = [(E + "m30-clone-failure-2026-12-12/patches/mk30.py", "/tmp/r39-run/mk30.py"),
        (E + "m32-post-merge-75-2026-12-12/patches/mk32.py", "/tmp/r42-run/mk32.py"),
        (E + "m33-post-merge-76-2026-12-12/patches/mk33.py", "/tmp/r43-run/mk33.py"),
        (E + "m34-k083-2026-12-12/patches/mk34.py", "/tmp/r43-run/mk34.py")]
for rel, orig in JOBS:
    s = io.open(R + rel, encoding="utf-8").read()
    head = subprocess.run(["git", "-C", R, "show", "HEAD:" + rel], capture_output=True, check=True).stdout.decode("utf-8")
    if s == head.replace(OLD, NEW):
        print("已经改过", rel); continue
    assert s == head, rel
    assert s == io.open(orig, encoding="utf-8").read(), ("原件和树里的不一样", orig)
    assert s.count(OLD) == 1, (rel, s.count(OLD))
    assert "sys.argv" in s and ("import sys" in s or "import io, os, sys" in s or ", sys" in s), ("脚本没有 import sys", rel)
    n = s.replace(OLD, NEW)
    io.open(R + rel, "w", encoding="utf-8").write(n); io.open(orig, "w", encoding="utf-8").write(n); print("改了", rel, "和", orig)
