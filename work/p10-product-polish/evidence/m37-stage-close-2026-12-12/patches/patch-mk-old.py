#!/usr/bin/env python3
"""K-086：给 m29、m30、m32、m33、m34 五页的入库脚本（原件在 /tmp 的运行目录里）的「复现」一节补上脚本读的 /tmp 目录。
第 45 轮。改的是原件；树里入库的那一份由各页的 mk 脚本带 --write 重出（它们把自己从原件拷进来）。
用法：patch-mk-old.py <检出>"""
import io, sys
CO = sys.argv[1]
E = CO + "/work/p10-product-polish/evidence/"
# (原件, 树里入库的那一份, 旧文本, 新文本, 说明)
JOBS = [
    ("/tmp/r39-run/mk29.py", "m29-post-merge-72-2026-12-12/patches/mk29.py",
     'A("# 入库并重写这一页（不带 --write 只核对：这一页能逐字节重出）")',
     'A("# 重出这一页要 /tmp/r39-run（回测的原件、驱动、提交说明）和 /tmp/r39-review3（复查的结论）在；回测当时用的检出是 /tmp/bot-wt/r39m")\n'
     'A("# 入库并重写这一页（不带 --write 只核对：这一页能逐字节重出）")', "m29"),
    ("/tmp/r39-run/mk30.py", "m30-clone-failure-2026-12-12/patches/mk30.py",
     'A("在这个提交的干净检出里：")',
     'A("在这个提交的干净检出里（重出这一页要 /tmp/r39-run、/tmp/r38-run 在）：")', "m30"),
    ("/tmp/r42-run/mk32.py", "m32-post-merge-75-2026-12-12/patches/mk32.py",
     'A("在这个提交的干净检出里：")',
     'A("在这个提交的干净检出里（重出这一页要 /tmp/r39-run、/tmp/r41-run、/tmp/r42-run 在；文字里提到的 /tmp/r38-run 是当时验收驱动的目录、/tmp/r42-review 是审查原件的目录，这一页不读它们）：")', "m32"),
    ("/tmp/r43-run/mk33.py", "m33-post-merge-76-2026-12-12/patches/mk33.py",
     'A("在这个提交的干净检出里：")',
     'A("在这个提交的干净检出里（第 43 轮回测用的是 /tmp/bot-wt/r42pm，核对脚本用的是 /tmp/bot-wt/r42p）：")', "m33"),
    ("/tmp/r43-run/mk34.py", "m34-k083-2026-12-12/patches/mk34.py",
     'W("在这个提交的干净检出里（要 /tmp/r43-run 在）：")',
     'W("在这个提交的干净检出里（要 /tmp/r43-run 和 /tmp/r39-run/keep 在：实走的输出、任务书在前者，审查结论的原件在后者；当时的检出是 /tmp/bot-wt/r42p）：")', "m34"),
]
for src, rel, old, new, tag in JOBS:
    a = io.open(src, encoding="utf-8").read()
    b = io.open(E + rel, encoding="utf-8").read()
    assert a == b, (tag, "原件和树里入库的那一份不一样，先查清再改")
    assert a.count(old) == 1, (tag, a.count(old))
    assert a.count(new.split("\n")[0]) == 0, (tag, "已经打过补丁")
    io.open(src, "w", encoding="utf-8").write(a.replace(old, new))
    print("改了", tag, "：", src)
