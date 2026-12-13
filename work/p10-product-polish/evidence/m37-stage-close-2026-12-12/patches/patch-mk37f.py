#!/usr/bin/env python3
"""mk37.py 第四次改（第三个提交）：删掉那行盖数的死代码（复查 C2）；README 文本里 mk30.py 的拼错（C8）、「三条」改「四条」（C9）；
要查的页 34 页；加 3c 节（复查 review46-2 的处置）；这一笔自己的脚本和两份审查文件进 OWN 和文件表；「复现」加第三个提交的核对脚本。"""
import io
p = "/tmp/r45-run/mk37.py"; s = io.open(p, encoding="utf-8").read(); NL = chr(10)
def rep(o, n):
    global s
    assert s.count(o) == 1, (o[:60], s.count(o))
    s = s.replace(o, n)
# C2：删掉盖数的死代码
i = s.index("NM35 = len([f for f in git(\"diff\", \"--name-only\", C1, \"HEAD\").split(NL) if f]) if False else 0")
j = s.index(NL, i) + 1; s = s[:i] + s[j:]
# C7：34 页
rep("NPAGES = len(mod.pages_with_scripts(mod.EVIDENCE)); assert NPAGES == 33, NPAGES", "NPAGES = len(mod.pages_with_scripts(mod.EVIDENCE)); assert NPAGES == 34, NPAGES      # 34：第三个提交补上只写文件名点到的脚本")
rep('现在 " + str(NPAGES) + " 页。把第二版的测试原样放到第一个提交的树上跑（"', '现在 " + str(NPAGES) + " 页（第二个提交放宽之后是 33 页，复查补上只写文件名点到的脚本之后 34 页）。把第二版的测试原样放到第一个提交的树上跑（"')
# C8：README 文本里的拼错；C9：三条 -> 四条
rep('A("**B9 第 3 条 四份生成脚本的退出码。** " + "、".join(T(x + "/patches/mk" + x + ".py") for x in EX)', 'A("**B9 第 3 条 四份生成脚本的退出码。** " + "、".join(T(x + "/patches/mk" + x[1:] + ".py") for x in EX)')
rep("和这一页有关的三条，处置如下；", "和这一页有关的四条，处置如下；")
# 复查的事实
rep('RV = own_rd("reviews/review46-1.md").rstrip(NL).split(NL)', r'''RV2 = own_rd("reviews/review46-2.md").rstrip(NL).split(NL); assert RV2[0] == "通过；阻塞 0 条、不阻塞 10 条。" and len(RV2) == 86 and "## 二、不阻塞（10 条）" in NL.join(RV2) and all(("C%d" % i) in NL.join(RV2) for i in range(1, 11)), (RV2[0], len(RV2))
RS2 = sha16f(W + "review46-2.md"); assert RS2 == "929c7e07449a7199", RS2
S3RT = own_rd("tdd/scope3-red-on-0a080610.out"); S3R = S3RT.rstrip(NL).split(NL)[-1]; assert S3R == "1 failed, 4 passed in 0.29s" and "'m37-stage-close-2026-12-12': {'bot-demo-047'" in S3RT, S3R
S3G = own_rd("tdd/scope3-green.out").rstrip(NL).split(NL)[-1]; assert S3G.startswith("5 passed in "), S3G
assert (len(ALLF), NM36, NM35, NDOC) == (40, 32, 2, 6), (len(ALLF), NM36, NM35, NDOC)      # 第 1 节的算式（复查 C2）
RV = own_rd("reviews/review46-1.md").rstrip(NL).split(NL)''')
# 3c 节
rep('A("## 4. 没做的")', r'''A("## 3c. 复查（review46-2）的处置（第三个提交）")
A("")
A("第二个提交请同一位审查者复查，结论在 " + T("reviews/review46-2.md") + "（86 行，sha256 前 16 位 " + T(RS2) + "；任务书 " + T("reviews/review46-2-prompt.md") + "）：通过；阻塞 0 条、不阻塞 10 条。九条的处置属实八条，B1、B8、B9 第 2 条部分属实。十条都在第三个提交处置；和这一页有关的是：")
A("")
A("- **C2 这一页第 1 节的算式。** 原来是「40 = m36 32 + m35 0 + 6」，加起来不对：" + T("patches/mk37.py") + " 里留了一行死代码把算好的 m35 改动数盖成 0（H-296）。删掉，重出；文档脚本里加了一条断言。")
A("- **C7 守卫只认带目录前缀的写法。** 只写文件名点到的脚本不在范围。第三个提交补上（" + T("BARE") + " 正则，文件要在这一页的 " + T("patches/") + " 或 " + T("scripts/") + " 下）：要查的页 " + str(NPAGES) + " 页，表没变。第三版的测试放到第二个提交的树上跑是 " + T(S3R) + "——红在这一页自己的 " + T("docs-r45b.py") + "，它生成的幻觉日志那一行写着那个目录的全名；改掉那一行文字之后 " + T(S3G) + "（" + T("tdd/scope3-red-on-0a080610.out") + "、" + T("tdd/scope3-green.out") + "）。" + T("docs-r45b.py") + " 因此改了一处文字，六个文档重放了一遍。")
A("- **C3、C8、C9 测试的说明和这一页里的三处。** 测试的说明里留着占位没填；3b 节「四份生成脚本的退出码」那一句把文件名拼错；3b 节开头写「三条」，实为四条。都改了（H-297）。")
A("- **C1、C4、C5、C6、C10 改在六个文档、阶段报告和交接里**（" + T("work/LOG.md") + " 第 45 轮「复查」一段）。")
A("- **顺带看到的**：" + T("work/tickets/receipts/T28b.md") + " 里一段没合并干净的冲突块（第 27 到 43 行：HEAD 一侧 14 行、feat/T28b 一侧是空的；2026-11 的回执）——保留 HEAD 一侧，删三行标记（复查只看到末尾的两行，其实上面还有一行）。")
A("")
A("## 4. 没做的")''')
# OWN、文件表、复现
rep('"docs-r45b.py", "build-54.sh", "verify-r44.sh", "msg-r45b.txt")}', '"docs-r45b.py", "build-54.sh", "verify-r44.sh", "msg-r45b.txt", "patch-test3.py", "patch-mk37f.py", "docs-r45c.py", "build-55.sh", "verify-r45.sh", "msg-r45c.txt")}')
rep('"tdd/exit-before.out": W + "tdd/exit-before.out", "tdd/exit-after.out": W + "tdd/exit-after.out",',
    '"tdd/exit-before.out": W + "tdd/exit-before.out", "tdd/exit-after.out": W + "tdd/exit-after.out",' + NL +
    '             "tdd/scope3-red-on-0a080610.out": W + "tdd/scope3-red-on-0a080610.out", "tdd/scope3-green.out": W + "tdd/scope3-green.out",' + NL +
    '             "reviews/review46-2.md": W + "review46-2.md", "reviews/review46-2-prompt.md": W + "review46-2-prompt.md",')
rep('"docs-r45b.py": "第二个提交的文档脚本", "build-54.sh": "第二个提交的入库脚本", "verify-r44.sh": "第二个提交的核对脚本（六个文档退回 ba8a23b7 重放）", "msg-r45b.txt": "第二个提交的提交说明"}',
    '"docs-r45b.py": "第二个提交的文档脚本（第三个提交改了一处文字）", "build-54.sh": "第二个提交的入库脚本", "verify-r44.sh": "第二个提交的核对脚本（六个文档退回 ba8a23b7 重放）", "msg-r45b.txt": "第二个提交的提交说明",' + NL +
    '         "patch-test3.py": "守卫第三次改（占位填上、裸名字点到的脚本也算）", "patch-mk37f.py": "给 mk37.py 删死代码、加 3c 节", "docs-r45c.py": "第三个提交的文档脚本",' + NL +
    '         "build-55.sh": "第三个提交的入库脚本", "verify-r45.sh": "第三个提交的核对脚本（依次重放 r45b、r45c）", "msg-r45c.txt": "第三个提交的提交说明",' + NL +
    '         "tdd/scope3-red-on-0a080610.out": "第三版的守卫在第二个提交的树上跑（红在 m37）", "tdd/scope3-green.out": "第三版补完之后的绿",' + NL +
    '         "reviews/review46-2.md": "复查的结论（审查者写的；原件在 /tmp/r45-review，这里留一份）", "reviews/review46-2-prompt.md": "复查任务书"}')
rep('A(FENCE)' + NL + 'A("")' + NL + 'A("m37 里的文件重出：',
    'A("bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r45.sh . /tmp/m37-verify   # 第三个提交的核对：六个文档退回 ba8a23b7，依次重放 docs-r45b.py、docs-r45c.py，要和提交里的逐字节相同；m37 重出一样；守卫、k086-regen.sh、全部清单、阶段报告、交接、T28b 的回执")' + NL + 'A(FENCE)' + NL + 'A("")' + NL + 'A("m37 里的文件重出：')
io.open(p, "w", encoding="utf-8").write(s)
print("patch-mk37f 写回", s.count(NL), "行")
