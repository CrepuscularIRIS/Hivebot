#!/usr/bin/env python3
"""给 m39 改两处措辞（第三个提交的确认 review47-3 的两条；不改 m39 的其它内容）：
- README「复现」里 /tmp/r47-run 那一条：「两份审查结论」→ 三份（review46-5、review47-1、review47-2），并写明 review47-3 入库在 m40；
- README「复现」里 /tmp/r46-run 那一条和 verify-r47.sh 的头注释：去掉「m38 重出也要它」（m38 的只比对不要 /tmp/r46-run）。
用法：patch-m39.py <检出>（改检出里 m39/patches/ 下的 mk39.py、verify-r47.sh；跑完把这两份同步到 /tmp/r47-run 的原件，再重出 m39）。"""
import io, sys
R = sys.argv[1].rstrip("/")
PD = R + "/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/"
JOBS = {
    "mk39.py": [("、PR #81 的正文（pr-body-81.md）；m38 重出也要它。", "、PR #81 的正文（pr-body-81.md）。"),
                ("：这一笔自己的脚本、说明和两份审查结论的原件（可省：不在就只用树里的）。", "：这一笔自己的脚本、说明和三份审查结论（review46-5、review47-1、review47-2）的原件（可省：不在就只用树里的；第三个提交的确认 review47-3 入库在 m40 的 reviews/ 里）。")],
    "verify-r47.sh": [("m38、m39 重出要 /tmp/r46-run 和 /tmp/r45-run 在——合并记录、回测的原件、两遍合并前整遍的驱动输出在 /tmp/r46-run，",
                       "m38 重出要的目录见 m38 的「复现」一节（不要 /tmp/r46-run）；m39 重出要 /tmp/r46-run 和 /tmp/r45-run 在——合并记录、回测的原件、两遍合并前整遍的驱动输出在 /tmp/r46-run，")],
}
for name, pairs in JOBS.items():
    p = PD + name; s = io.open(p, encoding="utf-8").read()
    n = 0
    for o, nw in pairs:
        if nw in s:
            assert o not in s, (name, "新旧都在"); continue
        assert s.count(o) == 1, (name, o[:30], s.count(o)); s = s.replace(o, nw); n += 1
    if n:
        io.open(p, "w", encoding="utf-8").write(s)
    print(name + ("：改了 %d 处" % n if n else "：已经改过"))
