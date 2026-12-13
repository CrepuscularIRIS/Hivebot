#!/usr/bin/env python3
"""收尾这一笔的第二个提交要改的（第四次核对 review46-4 的十条不阻塞）：mk38.py（清单所在的提交、2b 节点出原件抬头的错、加第四次核对的事实和文件）、
pre-merge-81.sh 的旧话、docs-r46a 的正文（两个数对调、快进行不打勾、LOG 两处指错、ACCEPTANCE 多的括号、交接的待办、阶段报告两处、第四次核对一段、幻觉日志 H-303 到 H-305）。"""
import io
BT = chr(96); T = lambda x: BT + x + BT
def patch(p, pairs):
    s = io.open(p, encoding="utf-8").read()
    for o, n in pairs:
        assert s.count(o) == 1, (p, o[:50], s.count(o)); s = s.replace(o, n)
    io.open(p, "w", encoding="utf-8").write(s); print("改了", p)
W = "/tmp/r46-run/"
# ---- mk38.py
patch(W + "mk38.py", [
    ('清单在 " + T("f095e31f") + " 上跑过两遍，都是 14 步一致（m35）。")', '清单在 " + T("4eedec91") + " 上跑过两遍，都是 14 步一致（m35）。")'),
    ('清单上一次整遍跑是 PR #77 合并之后在 " + T("f095e31f") + " 上的两遍', '清单上一次整遍跑是 PR #77 合并之后在 " + T("4eedec91") + " 上的两遍'),
    ('合并提交的树和 " + T(SH) + " 相同，这一遍的读数和第 2 节是同一个树上的两遍。")',
     '合并提交的树和 " + T(SH) + " 相同，这一遍的读数和第 2 节是同一个树上的两遍。原件的抬头（" + T("premerge/pytest.txt") + " 第 1 行和驱动里对应的那一行）把 " + T(SH) + " 写成「PR #80 的第二个提交」——那一份驱动是照第二个提交那一遍改的，抬头没有跟着改；实际是第三个提交（第四次核对 review46-4 指出）。原件不改。")'),
    ('"patches/msg-r46a.txt": W + "msg-r46a.txt",', '"patches/msg-r46a.txt": W + "msg-r46a.txt", "patches/build-57.sh": W + "build-57.sh", "patches/msg-r46b.txt": W + "msg-r46b.txt", "patches/patch-2.py": W + "patch-2.py",'),
    ('"reviews/review46-3-prompt.md": W + "review46-3-prompt.md"}', '"reviews/review46-3-prompt.md": W + "review46-3-prompt.md", "reviews/review46-4.md": W + "review46-4.md", "reviews/review46-4-prompt.md": W + "review46-4-prompt.md"}'),
    ('RPL3 = len(RPD3.rstrip(NL).split(NL)); RPS3 = sha16(D + "reviews/review46-3-prompt.md"); assert SH in RPD3',
     'RPL3 = len(RPD3.rstrip(NL).split(NL)); RPS3 = sha16(D + "reviews/review46-3-prompt.md"); assert SH in RPD3\n'
     'REV4 = own_rd("reviews/review46-4.md").rstrip(NL).split(NL); RVS4 = sha16(D + "reviews/review46-4.md")      # 第四次核对（在这一笔的第一个提交 C1P 上；新请的一位）\n'
     'assert REV4[0] == "通过；阻塞 0 条、不阻塞 10 条。" and len(REV4) == 74 and RVS4 == "79d5418b4c52c4fe" and C1P in NL.join(REV4), (REV4[0], len(REV4), RVS4)\n'
     'RPD4 = own_rd("reviews/review46-4-prompt.md"); RPL4 = len(RPD4.rstrip(NL).split(NL)); assert C1P in RPD4'),
    ('SH, C2, C1 = "f86ad56a", "7ef6e23e", "8ddf36e5", "0a080610", "ba8a23b7"      #', 'SH, C2, C1 = "f86ad56a", "7ef6e23e", "8ddf36e5", "0a080610", "ba8a23b7"      #'),
    ('EVD = "work/p10-product-polish/evidence/"\nWORK4 =', 'EVD = "work/p10-product-polish/evidence/"\nC1P = "e1f4c624"      # 这一笔的第一个提交（PR #81；第四次核对在它上面做）\nWORK4 ='),
    ('A("## 5. 没做的")\nA("")\nA("- 入库的验收清单、演示 3 遍、20 单元没有重跑（PR #80 没动代码、判据脚本和清单）。")',
     'A("### 4b. 第四次核对（review46-4，在这一笔的第一个提交 " + T(C1P) + " 上；新请的一位）")\nA("")\n'
     'A("这一笔的第一个提交推上去之后请的核对（上一位审查者这次上下文用满了、没有看完，换了一位新请的；任务书 " + T("reviews/review46-4-prompt.md") + "，" + str(RPL4) + " 行，sha16 " + T(sha16f4()) + "；结论 " + T("reviews/review46-4.md") + "，" + str(len(REV4)) + " 行，sha16 " + T(RVS4) + "）：通过；阻塞 0 条、不阻塞 10 条（新错 7、残留 3）。"\n'
     '  "它核过：N1 到 N4 的处置；" + T("merge.txt") + " 和 git 一致，这一页 26 个文件和原件 sha256 相同；m37 三个脚本的改法没有改变以前的文档——在干净克隆里用改过的 " + T("docs-r45b.py") + "、" + T("docs-r45c.py") + " 重放，九个文件和 " + T(SH) + " 逐字节相同；" + T("verify-r46.sh") + " PASS；幻觉日志 302 条的分类对；" + T("scripts/") + "、" + T("app/") + " 一个文件没动，新增行的凭证扫描 0 命中。"\n'
     '  "十条的处置（第二个提交）：" + T("work/LOG.md") + " 里 PR #80 改动分类的两个数抄反（六个文档、work/ 下四份）；PLAN 的「主工作区快进」那一行没做的事打了勾；这一页把验收清单上一遍所在的提交写成 PR #78 的合并提交（实为 PR #77 的 " + T("4eedec91") + "）；" + T("work/LOG.md") + " 两处指错（「同 m37 第 3 节」、「读数记在 PLAN 那一行里」）；ACCEPTANCE 表头多一个右括号；这一页没有点出原件抬头的错（2b 节末尾）；交接的待办第 1 条和阶段报告里两处没跟上 PR #80 合并；" + T("patches/pre-merge-81.sh") + " 里照抄来的旧话。记 H-303 到 H-305。")\nA("")\n'
     'A("## 5. 没做的")\nA("")\nA("- 入库的验收清单、演示 3 遍、20 单元没有重跑（PR #80 和这一笔都没动代码、判据脚本和清单）。")'),
    ('("patches/patch-mk37g.py", None), ("patches/pre-merge-81.sh", None)]', '("patches/patch-mk37g.py", None), ("patches/pre-merge-81.sh", None),\n       ("patches/build-57.sh", None), ("patches/msg-r46b.txt", None), ("patches/patch-2.py", None),\n       ("reviews/review46-4.md", None), ("reviews/review46-4-prompt.md", None)]'),
    ('"review46-3.md": "第三次复查的结论（在 8ddf36e5 上；第 4 节；原件在 /tmp/r46-run，不在时只用树里的这一份）", "review46-3-prompt.md": "第三次复查的任务书",',
     '"review46-3.md": "第三次复查的结论（在 8ddf36e5 上；第 4 节；原件在 /tmp/r46-run，不在时只用树里的这一份）", "review46-3-prompt.md": "第三次复查的任务书",\n'
     '         "build-57.sh": "这一笔第二个提交的入库脚本（在 e1f4c624 上跑；其余同 build-56.sh）", "msg-r46b.txt": "这一笔第二个提交的提交说明", "patch-2.py": "第二次提交要改的那几处（改 mk38.py、pre-merge-81.sh、docs-r46a 的正文）",\n'
     '         "review46-4.md": "第四次核对的结论（在这一笔的第一个提交上，新请的一位；4b 节；原件在 /tmp/r46-run，不在时只用树里的这一份）", "review46-4-prompt.md": "第四次核对的任务书",'),
])
s = io.open(W + "mk38.py", encoding="utf-8").read()
assert s.count("def NFILES():") == 1
s = s.replace("def NFILES():", "def sha16f4(): return sha16(D + \"reviews/review46-4-prompt.md\")\ndef NFILES():", 1)
io.open(W + "mk38.py", "w", encoding="utf-8").write(s); print("mk38.py 加了 sha16f4")
# ---- pre-merge-81.sh 的旧话
ls = io.open(W + "pre-merge-81.sh", encoding="utf-8").read().split(chr(10))
assert ls[3].startswith("#   这一笔只动证据、文档、经理的两份文件、一份旧回执和一条测试：入库的验收清单没有重跑（先核相对 0a080610 的改动只落在这些里")
ls[3] = "#   这一笔只动证据和文档（外加顺手改的阶段报告、交接）：入库的验收清单没有重跑（先核相对 7ef6e23e 的改动只落在这些里——"
o = "不在证据目录、六个文档、六个文档和这一笔顺手改的阶段报告、交接里的个数"; assert ls[19].count(o) == 1
ls[19] = ls[19].replace(o, "不在证据目录、六个文档和这一笔顺手改的阶段报告、交接里的个数")
io.open(W + "pre-merge-81.sh", "w", encoding="utf-8").write(chr(10).join(ls)); print("改了 pre-merge-81.sh")
# ---- docs-r46a 的正文
patch(W + "docs-r46a-body.py", [
    ("NALL, NEV, NW, ND, NT = (int(m5.group(k)) for k in range(1, 6))", "NALL, NEV, ND, NW, NT = (int(m5.group(k)) for k in range(1, 6)); assert (ND, NW, NT) == (6, 4, 1) and NEV + ND + NW + NT == NALL, (NEV, ND, NW, NT, NALL)      # 第二个提交：原来 NW、ND 对调了（第四次核对的第 1 条）"),
    ("入库的验收清单没有重跑，依据同 m37 第 3 节的说法、换成了这一回的改动范围：清单第 2 到 12 步、它调的脚本和演示脚本都不读这些（m38 第 3 节）。''')",
     "入库的验收清单没有重跑，依据是这一回的改动范围：清单第 2 到 12 步、它调的脚本和演示脚本都不读这些（m38 第 3 节）。''')"),
    ("这一笔（PR #81）自己的合并前整遍写在它的正文里，不进文档；它合并之后不再为它单开证据页——那一遍的读数记在 PLAN「主工作区快进」那一行的说明里。''')",
     "这一笔（PR #81）自己的合并前整遍写在它的正文里，不进文档；它合并之后也不再为它单开证据页，那一遍的读数只写进 PR 正文和给用户的状态。''')"),
    ('add = [q for q in (Q6, Q7, Q8, Q9) if q not in log]; assert len(add) in (0, 4), len(add)\nif add: log = add_paras(log, add, "work/LOG.md 第 45 轮加合并、合并前后的两遍、第三次复查四段")\nelse: note("已有", "work/LOG.md 第 45 轮加合并、合并前后的两遍、第三次复查四段")',
     'Q10 = B(r\'\'\'**第四次核对（review46-4，在这一笔的第一个提交 e1f4c624 上，新请的一位）。** 结论 \'\'\' + T(M38 + "reviews/review46-4.md") + r\'\'\'（74 行，sha256 前 16 位 79d5418b4c52c4fe）：通过；阻塞 0 条、不阻塞 10 条（新错 7、残留 3）。它核过：N1 到 N4 的处置；m38 的 merge.txt 和 git 一致，26 个文件和原件 sha256 相同；m37 三个脚本的改法没有改变以前的文档（干净克隆里用改过的 docs-r45b.py、docs-r45c.py 重放，九个文件和 8ddf36e5 逐字节相同）；verify-r46.sh PASS；幻觉日志 302 条的分类对；scripts/、app/ 一个文件没动，凭证扫描 0 命中。十条的处置（这一笔的第二个提交）：这一段上面「合并」那一段里两个数抄反（六个文档、work/ 下四份——取数的变量名对调了）；PLAN 的「主工作区快进」那一行没做的事打了勾；m38 把验收清单上一遍所在的提交写成 PR #78 的合并提交（实为 PR #77 的 4eedec91）；这里两处指错；ACCEPTANCE 表头多一个右括号；m38 没有点出原件抬头把第三个提交写成「第二个提交」；交接的待办第 1 条和阶段报告里两处没跟上 PR #80 合并；pre-merge-81.sh 里照抄来的旧话。记 H-303 到 H-305。\'\'\')\n'
     'even_bold(Q10, "work/LOG.md 第 45 轮第四次核对")\n'
     'add = [q for q in (Q6, Q7, Q8, Q9, Q10) if q not in log]; assert len(add) in (0, 5), len(add)\n'
     'if add: log = add_paras(log, add, "work/LOG.md 第 45 轮加合并、合并前后的两遍、第三次复查、第四次核对五段")\n'
     'else: note("已有", "work/LOG.md 第 45 轮加合并、合并前后的两遍、第三次复查、第四次核对五段")'),
    ('    row("302", WR3 + "（N3、N4）", "事实记错",', '    row("303", "第 45 轮第四次核对 review46-4 指出（第 1、3 条）", "事实记错", "work/LOG.md 里 PR #80 改动分类的两个数抄反（写成「六个文档 4 个、work/ 下四份 6 个」，实际是 6 和 4）；m38 的 README 把验收清单上一遍所在的提交写成 f095e31f（PR #78 的合并提交），实际是 4eedec91（PR #77 的）", "取数的变量名和正则的组对调了，断言只核了其中两个值；清单那一句是照上一页的句子改的，没有回 m35 核", "核对的人对着 merge.txt 和 m35 的 README", "改准；断言改成五个值全核、加和也对；清单那一句两个地方都改", "work/LOG.md 第 45 轮；m38 的 README 第 1、3 节"),\n'
     '    row("304", "第 45 轮第四次核对 review46-4 指出（第 2、6、8、9、10 条）", "工具误用", "PLAN「主工作区快进」那一行还没做的事打了勾（改那一行文字的时候把勾选框一起换了，同一个提交里另外四处都写着「还没快进」）；ACCEPTANCE 表头多一个右括号；交接的待办第 1 条、阶段报告里两处没跟上 PR #80 合并；驱动的说明里留着照抄来的旧话", "改文字的时候顺手改了不该改的字符，改完没有逐行回读；几份文件里同一件事的状态没有一起改", "核对的人逐处对了括号和状态", "不打勾；括号补平；待办和阶段报告跟上；驱动说明改准", "work/p10-product-polish/PLAN.md 的快进行；docs/product/ACCEPTANCE.md 表头；work/HANDOFF.md；阶段报告 §2.1、§3.2；m38 的 patches/pre-merge-81.sh"),\n'
     '    row("305", "第 45 轮第四次核对 review46-4 指出（第 4、5、7 条）", "事实记错", "work/LOG.md 里两处指错：说验收清单的依据「同 m37 第 3 节」（那一段在 m37 第 2 节，而且这一回的范围不同）、说这一笔合并后的读数「记在 PLAN 那一行的说明里」（那一行里没有读数）；m38 的 README 没有点出原件的抬头把第三个提交写成「第二个提交」", "写指代的时候凭印象，没有回到被指的那一处看", "核对的人逐处翻了", "改准；2b 节点出原件抬头的错", "work/LOG.md 第 45 轮；m38 的 README 2b 节"),\n'
     '    row("302", WR3 + "（N3、N4）", "事实记错",'),
    ('hl = insert_after(hl, "| H-299 |", ROWS, "幻觉日志加 H-300 到 H-302")\nhl = bump(hl, "事实记错", (72,), 75)',
     'assert [int(re.search(r"[|] H-(\\d+) [|]", l).group(1)) for l in ROWS] == [303, 304, 305, 300, 301, 302]\nhl = insert_after(hl, "| H-299 |", sorted(ROWS, key=lambda l: int(re.search(r"[|] H-(\\d+) [|]", l).group(1))), "幻觉日志加 H-300 到 H-305")\nhl = bump(hl, "事实记错", (72, 75), 77)\nhl = bump(hl, "工具误用", (99, 100), 100)'),
    ('hl = swap(hl, HP, VK, fix(vl, [("复查 review46-2 之后五条；", "复查 review46-2 之后五条，第三次复查 review46-3 之后三条；")], "版本行里的枚举"), "幻觉日志版本行（枚举再加一条）")',
     'hl = swap(hl, HP, VK, fix(vl, [("复查 review46-2 之后五条；", "复查 review46-2 之后五条，第三次复查 review46-3 之后三条，第四次核对 review46-4 之后三条；")], "版本行里的枚举"), "幻觉日志版本行（枚举再加一条）")'),
    ("assert nums == list(range(1, 303)), (len(nums), nums[-3:])", "assert nums == list(range(1, 306)), (len(nums), nums[-3:])"),
    ('    nl = ls[0].replace("- [ ] ", "- [x] ").replace("主工作区快进到 PR #80 的合并提交", "主工作区快进到 PR #81 的合并提交")', '    nl = ls[0].replace("主工作区快进到 PR #80 的合并提交", "主工作区快进到 PR #81 的合并提交")'),
    ('if not ls[0].startswith("- [x] "): assert ls[0].startswith("- [ ] ") and "PR #80 的合并提交" in ls[0], ls[0][:60]', 'assert ls[0].startswith("- [ ] ") and "PR #81 的合并提交" in ls[0], ls[0][:60]      # 还没快进：不打勾（第四次核对的第 2 条）'),
    ("最近一次整遍全过的提交见第 3 节 pytest 那一行）。\")], \"ACCEPTANCE 表头：提交号换成合并提交、那一句改准\", AP)", "最近一次整遍全过的提交见第 3 节 pytest 那一行。\")], \"ACCEPTANCE 表头：提交号换成合并提交、那一句改准\", AP)"),
    ('out[HP2] = ho\n\nfor p, s in out.items():',
     'ho = fwd(ho, [("1. **收完 PR #80**：合并 → 合并后回测 → 把读数并进 " + T("work/LOG.md") + " 和这一份，PLAN 第 45 轮那一行打勾（" + T("PLAN.md:133") + "）。", "1. **收完 PR #80：已做完**（20:47 合并，合并提交 " + T(MC) + "，合并后的回测通过，读数在 " + T("evidence/m38-stage-merge-2026-12-12/") + "）；接着是收完收尾那一笔 PR #81（同一页证据；PLAN 第 45 轮那一行已打勾，" + T("PLAN.md:133") + "）。")], "交接 §6：待办第 1 条跟上", HP2)\n'
     'out[HP2] = ho\nsr = out[SRP]\n'
     'sr = fwd(sr, [("PR #74 到 #79 六次合并后的回测都通过，最近一次 " + T("f86ad56a") + " 上 " + T("POST-MERGE RESULT: PASS") + "（" + T("PLAN.md:126-133") + "；" + T("evidence/m37-stage-close-2026-12-12/driver.out") + "）", "PR #74 到 #80 七次合并后的回测都通过，最近一次 " + T(MC) + " 上 " + T("POST-MERGE RESULT: PASS") + "（" + T("PLAN.md:126-133") + "；" + T("evidence/m38-stage-merge-2026-12-12/driver.out") + "）")], "阶段报告 §2.1：合并次数跟上 PR #80", SRP)\n'
     'sr = fwd(sr, [("入库的 14 步验收清单在最近两次合并后没有重跑", "入库的 14 步验收清单在最近三次合并后没有重跑")], "阶段报告 §2.1：清单没重跑的次数", SRP)\n'
     'sr = fwd(sr, [("之后两次合并没有重跑 |", "之后三次合并没有重跑 |")], "阶段报告 §3.2：清单没重跑的次数", SRP)\n'
     'sr = fwd(sr, [("合并后的回测通过（证据 m38）；再往前，复查 review46-2 之后改过：", "合并后的回测通过（证据 m38）；第四次核对之后又改了 §2.1、§3.2 里的合并次数；再往前，复查 review46-2 之后改过：")], "阶段报告：作者的更正那一段再补半句", SRP)\n'
     'out[SRP] = sr\n\nfor p, s in out.items():'),
])
print("patch-2 做完")
