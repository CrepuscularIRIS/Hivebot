#!/usr/bin/env python3
"""只读审查 review47-1 的第 5 条：改两份驱动里照抄来的旧话（都不改它们跑出来的读数，也不改脚本里真正用的变量）。
- m38、m39 里各有一份 pre-merge-81.sh：用法行写「输出在 /tmp/r46-run/premerge81/」，脚本实际写在 /tmp/r45-run/premerge81（照 pre-merge-80c.sh 改的时候漏的）。
- m39 里的 post-merge-81.sh：头注释有三句是从 post-merge-80.sh 照抄的——「一个提交」（PR #81 是两个提交）、「只动证据、文档、一条测试和三份工作文件……先核相对 f86ad56a 的改动」
  （实际没有动测试和 LEARNINGS.md，脚本用的基准是 7ef6e23e）、「用法：post-merge-80.sh」。
树里的改完，/tmp/r46-run 下的原件（m38、m39 的生成脚本拿它比）也在的话一起改；不在就只改树里的。用法：patch-drv81.py <检出>（幂等；跑完重出 m38、m39）。"""
import io, os, sys
R = sys.argv[1].rstrip("/")
E = R + "/work/p10-product-polish/evidence/"
Q = "/tmp/r46-run/"
USE = [("用法：pre-merge-81.sh <提交>；输出在 /tmp/r46-run/premerge81/。", "用法：pre-merge-81.sh <提交>；输出在 /tmp/r45-run/premerge81/。")]
HEAD = [("# PR #81（第 45 轮收尾这一笔，一个提交）合并之后的回测：", "# PR #81（第 45 轮收尾这一笔，两个提交）合并之后的回测："),
        ("这一笔只动证据、文档、一条测试和三份工作文件（阶段报告、交接、LEARNINGS.md）：入库的验收清单没有重跑（先核相对 f86ad56a 的改动只落在这些里——",
         "这一笔只动证据、文档和两份工作文件（阶段报告、交接）：入库的验收清单没有重跑（先核相对 7ef6e23e 的改动只落在这些里——"),
        ("用法：post-merge-80.sh <合并提交>；", "用法：post-merge-81.sh <合并提交>；")]
JOBS = [(E + "m38-stage-merge-2026-12-12/patches/pre-merge-81.sh", USE), (E + "m39-merge-81-2026-12-12/patches/pre-merge-81.sh", USE),
        (E + "m39-merge-81-2026-12-12/patches/post-merge-81.sh", HEAD), (Q + "pre-merge-81.sh", USE), (Q + "post-merge-81.sh", HEAD)]
for p, pairs in JOBS:
    if not os.path.isfile(p):
        assert p.startswith(Q), p
        print(p + "：原件不在，只改树里的"); continue
    s = io.open(p, encoding="utf-8").read(); done = [n in s for _, n in pairs]
    if all(done):
        print(p + "：已经改过"); continue
    for (o, n), d in zip(pairs, done):
        if d: continue
        assert s.count(o) == 1, (p, o[:40], s.count(o)); s = s.replace(o, n)
    io.open(p, "w", encoding="utf-8").write(s); print(p + "：改了 %d 处" % done.count(False))
for a, b in ((E + "m38-stage-merge-2026-12-12/patches/pre-merge-81.sh", Q + "pre-merge-81.sh"), (E + "m39-merge-81-2026-12-12/patches/pre-merge-81.sh", Q + "pre-merge-81.sh"),
             (E + "m39-merge-81-2026-12-12/patches/post-merge-81.sh", Q + "post-merge-81.sh")):
    if os.path.isfile(b): assert io.open(a, "rb").read() == io.open(b, "rb").read(), ("树里的和原件不一样", a)
