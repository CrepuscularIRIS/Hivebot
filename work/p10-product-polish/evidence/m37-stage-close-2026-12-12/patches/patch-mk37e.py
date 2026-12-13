#!/usr/bin/env python3
"""mk37.py 第三次改（第二个提交）：这一笔自己的脚本、说明进 OWN 和文件表；「复现」加第二个提交的核对脚本；「没做的」改一句。"""
import io
p = "/tmp/r45-run/mk37.py"; s = io.open(p, encoding="utf-8").read(); NL = chr(10)
def rep(o, n):
    global s
    assert s.count(o) == 1, (o[:60], s.count(o))
    s = s.replace(o, n)
rep('"patch-mk-exit.py", "patch-mk-exit-b.py")}', '"patch-mk-exit.py", "patch-mk-exit-b.py", "patch-mk37d.py", "patch-mk37e.py", "patch-manager.py", "docs-r45b.py", "build-54.sh", "verify-r44.sh", "msg-r45b.txt")}')
rep('"reviews/first_version_probe.py": "审查者复原第一版查法的脚本（B3 的证据）"}',
    '"reviews/first_version_probe.py": "审查者复原第一版查法的脚本（B3 的证据）",' + NL +
    '         "patch-mk37d.py": "给 mk37.py 加 3b 节和第二个提交的事实", "patch-mk37e.py": "给 mk37.py 加第二个提交的脚本和「复现」", "patch-manager.py": "经理的两份文件改准之后放进树",' + NL +
    '         "docs-r45b.py": "第二个提交的文档脚本", "build-54.sh": "第二个提交的入库脚本", "verify-r44.sh": "第二个提交的核对脚本（六个文档退回 ba8a23b7 重放）", "msg-r45b.txt": "第二个提交的提交说明"}')
rep('A("- 第二个、第三个提交各自的整遍读数不进这一页（并进合并之后的那一次文档更新）；这一页里只有第一个提交的那一份（第 2b 节）。")',
    'A("- 第二个提交合并之前的整遍读数不进这一页（它在这个提交之后才跑；并进合并之后的那一次文档更新）；这一页里只有第一个提交的那一份（第 2b 节）。")')
rep('A(FENCE)' + NL + 'A("")' + NL + 'A("m37 里的文件重出：',
    'A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r44.sh . /tmp/m37-verify   # 第二个提交的核对：六个文档退回 ba8a23b7，重放 docs-r45b.py（先严跑再干跑），要和提交里的逐字节相同；m37 重出一样；守卫 5 passed、k086-regen.sh、全部清单、阶段报告和交接在")' + NL + 'A(FENCE)' + NL + 'A("")' + NL + 'A("m37 里的文件重出：')
io.open(p, "w", encoding="utf-8").write(s)
print("patch-mk37e 写回", s.count(NL), "行")
