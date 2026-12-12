#!/usr/bin/env python3
"""第 38 轮第四次复核之后：文档补正（就地改，不重放）。用法：python3 docs-r38j.py <仓库> [--write] [--recount]
只动 README（m26）、work/LOG.md、KNOWN-ISSUES、AI-HALLUCINATION-LOG、PLAN、RELEASE-NOTES、ACCEPTANCE。
每处替换都断言锚点恰好一处；--recount 只重算 README 里的文件数那一行。"""
import io, os, re, sys
BT = chr(96)
T = lambda s: BT + s + BT
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
RECOUNT = "--recount" in sys.argv
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
changed = {}

def rd(p):
    return io.open(R + "/" + p, encoding="utf-8").read()

def wr(p, s):
    changed[p] = s

def rep(s, old, new, what):
    assert s.count(old) == 1, (what, s.count(old), old[:60])
    return s.replace(old, new)

def files_now():
    n = 0
    for root, _, fs in os.walk(R + "/" + E):
        for f in fs:
            if os.path.relpath(os.path.join(root, f), R + "/" + E) in ("README.md", "SHA256SUMS"):
                continue
            n += 1
    return n

def recount(readme):
    m = re.search("共 [0-9]+ 个文件，另有本页和 SHA256SUMS（[0-9]+ 行）", readme)
    assert m
    n = files_now()
    return readme.replace(m.group(0), "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）" % (n, n + 1))

# ---------------- README ----------------
readme = rd(E + "README.md")
if RECOUNT:
    wr(E + "README.md", recount(readme))
else:
    readme = rep(readme, "清单 17:41:50–17:51:27", "清单 17:31:19–17:51:27", "R1")
    readme = rep(readme,
        "在 " + T("a592d613") + " 上：[2, 2, 0, 0]——原来活的 G07（每轮只等 1 次）、G09（成功条件恒真）、G10（坐标固定成 1 1）现在都变红（mutations/on-" + T("a592d613") + "-mut3.txt、on-" + T("a592d613") + "-mut3b.txt、on-" + T("a592d613") + "-mut3-redo.txt）。",
        "在 " + T("a592d613") + " 上：G09（成功条件恒真）、G10（坐标固定成 1 1）变红（1 failed、3 failed）；G11、G12 的锚点因为写法变了对不上、被跳过，没有重跑——那份输出只有 G09、G10 两行（第四次复核第 2 条：以前这里写的是「[2, 2, 0, 0]」，对不上记录）。加上 15 项里原来活的 G07（每轮只等 1 次），三项现在都变红（mutations/on-" + T("a592d613") + "-mut3.txt、on-" + T("a592d613") + "-mut3b.txt、on-" + T("a592d613") + "-mut3-redo.txt）。",
        "R2")
    H8 = T("b33d3703")
    RECHECK4 = """**第四次复核（同一位审查者，在 %(h)s 上，19:45–19:56；结论在 reviews/recheck-4.md）：通过；必改 0 条，不阻塞 5 条。** 它实跑的基线：九个测试文件 165 passed、7 subtests，model_check 15/0。它核过没问题的：第三次复核的 7 条里第 1、2、4、5、6、7 条到位；goto_team 原来恒真的三处（成功条件、中心坐标、每轮 10 次 × 0.5 秒、最多 3 轮）现在都是原文断言，另补了读标题次数的行为断言（慢切换 7 次、重点 11 次、放弃 30 次）；它上一轮活的 G07、G09、G10 现在都红；作者照原意重做的 G01、G02、G05 改法对、3 项都红；它第二轮的 15 项在 %(a)s 上 11 红、0 活、4 跳过，和入库记录一致。第八遍第 2 步不过的诊断站得住（逐会话诊断里只有 Chief 的会话、没有任何派出委派的调用，协调库里没有 W1；A4.1「读不到」那一行第一次在真的清单里出现；FAIL、rc=1、6 步一致 1 步不一致原样入库；「本轮 9 遍里 1 次」对）；第九遍 14 步一致，核对两行都是 %(a)s。各文档的数对得上（全量 455 两遍、变异的合计、文件数、假令牌那一句点了名的文件逐个对得上）；没有占位；e7ef6275..%(h)s 新增 2706 行没有密钥。它另写了 10 项（reviews/recheck-4-mut4.py）：6 红、2 活（记成 K-083）、2 项它的锚点没对上。它没核的：全量、清单、20 单元（只看了入库的输出）；第八遍、第九遍新收的 38 张截图一张没看；「取最后一个同名的钮」没有对着真的界面试（只有静态断言和假的探针；第九遍的第 7 步在真界面上 R3 OK 是作者跑的）。

不阻塞的 5 条和处置：

| # | 意见 | 处置 |
|---|---|---|
| 1 | 第六遍清单的时间窗两份文档各写错一个：这一页写 17:41:50–17:51:27，LOG 写 17:51:27–17:51:27；实际是 17:31:19–17:51:27 | 改了两处。LOG 那一段的起跑时刻也取错了（写成第一段变异结束的 17:18:48，实际是 17:05:22），一并改了 |
| 2 | 「它的补做 4 项在 %(a)s 上：[2, 2, 0, 0]」对不上记录：那份输出只有 G09、G10 两行，G11、G12 被跳过、没有重跑 | 改成照记录写（见「第三次复核之后」） |
| 3 | PLAN.md 第 69 行是坏行：第三次复核之后补进去的一句接在行尾竖线后面，三列的表成了四格 | 改了：那一句并进第三格 |
| 4 | AI-HALLUCINATION-LOG.md 第 271 行是坏行：行内代码里的竖线没转义，读的人看到的是 5 格（以前就有） | 改了：竖线转义 |
| 5 | goto_team 还没钉住的（找钮时不看可见、找标题只看 h1）和没试过的（设置窗重新开在 Team 页上、成员又正好叫 Team）；假探针把读标题的次数写在 /tmp，不看 TMPDIR | 记成 K-083，脚本没有再改（见「没做的」） |

第 3、4 条为什么以前没人看见：文档守卫 %(g)s 按「行内代码里的竖线不算分隔符」数格（GitHub 不是这样切的，还有一条测试把这一点钉成对的），PLAN 的表也不在它的范围里。这次把守卫改成只认转义的竖线，PLAN 和更新说明里的表也一起数：先红后绿（tdd/red-16a-gfm-pipe-test-first.txt、tdd/red-16b-gfm-width-against-docs.txt、tdd/green-16-gfm-table-guard.txt），测试 11 → 12 条。顺着守卫又查出 PLAN 里 K-082 那一行把第九遍写成了第八遍，也改了（H-207）。

"""
    readme = rep(readme, chr(10) + "## 没做的" + chr(10),
                 chr(10) + (RECHECK4 % {"h": H8, "a": T("a592d613"), "g": T("scripts/tests/product_docs_tables_test.py")}) + "## 没做的" + chr(10), "R3")
    row = [l for l in readme.split(chr(10)) if l.startswith("| patches/（第三次复核之后） |")]
    assert len(row) == 1
    readme = rep(readme, row[0] + chr(10), row[0] + chr(10) +
        "| reviews/（第四次复核） | recheck-4.md（结论）、recheck4-prompt.md（实际发出的任务书）、recheck-4-mut4.py（它新做的 10 项）、recheck-4-out/（它在 b33d3703 上的基线和那 10 项的输出；它在这一遍重跑 mut3b 的那一份） |" + chr(10) +
        "| tdd/（第四次复核之后） | red-16a-gfm-pipe-test-first.txt（新测试对着旧的数格规矩）、red-16b-gfm-width-against-docs.txt（新规矩对着当时的文档：正好是复核者指出的两行）、green-16-gfm-table-guard.txt、guard-after-s2.txt |" + chr(10) +
        "| patches/（第四次复核之后） | docs-r38j.py（这一节的文档补正）、gfm-probe.py（数格的探针）、mk26f.py、recheck4-prompt.md、mkprbody5.py 等 |" + chr(10), "R4")
    a6 = "- 清单没有在 " + T("e95721d1") + "（只改了一行测试）上再跑；"
    i = readme.find(a6); assert i > 0 and readme.count(a6) == 1
    j = readme.find(chr(10), i)
    new_bullets = (
        chr(10) + "- 第四次复核第 5 条记成 K-083，脚本没有再改：goto_team 找钮时不看「可见」、等标题只看 h1，这两处测试没钉住（复核者新做的 10 项里活的 2 项）；假探针把读标题的次数写在 /tmp，不看 TMPDIR；设置窗要是重新开在 Team 页上、成员又正好叫「Team」，会不会点到成员行没有试。"
        + chr(10) + "- 第八遍、第九遍新收的 38 张截图没有逐张打开看（作者看过第九遍的 4 张，复核者一张没看）；结论不靠截图。"
        + chr(10) + "- 第四次复核之后只改了文档和文档守卫那一个测试文件，全量没有在这个提交上单独跑：合并之后在主线上跑（见 m27）。")
    readme = readme[:j] + new_bullets + readme[j:]
    readme = rep(readme, "另请一位审查者复核了两次，见「只读审查」一节）", "另请一位审查者复核了四次，见「只读审查」一节）", "R5")
    readme = rep(readme, "2026-12-11 07:23–19:39:14，分支", "2026-12-11 07:23–19:56:20，分支", "R6")
    readme = recount(readme)
    wr(E + "README.md", readme)

if RECOUNT:
    for p, s in changed.items():
        if WRITE:
            io.open(R + "/" + p, "w", encoding="utf-8").write(s)
        print("重算：" + p)
    sys.exit(0)

# ---------------- work/LOG.md ----------------
log = rd("work/LOG.md")
L1 = "** 17:18:48 起跑：以前各批变异原样重跑——四批 87 项变红 70"
assert log.count(L1) == 1
log = log.replace(L1, "** 17:05:22 起跑：以前各批变异原样重跑——四批 87 项变红 70")
log = rep(log, "清单 17:51:27–17:51:27", "清单 17:31:19–17:51:27", "L2")
assert log.endswith(chr(10))
log += """
**第四次复核（review-r38b，在 b33d3703 上，19:45–19:56；任务书入库为 recheck4-prompt.md，结论入库为 reviews/recheck-4.md）：通过；必改 0 条，不阻塞 5 条。** 它实跑的基线：九个测试文件 165 passed、7 subtests，model_check 15/0。核过没问题的：第三次复核 7 条里第 1、2、4、5、6、7 条到位；goto_team 恒真的三处钉住了，它上一轮活的 G07、G09、G10 现在都红；重做的 G01、G02、G05 改法对、都红；第八遍第 2 步不过的诊断站得住、原样入库；第九遍 14 步一致；各文档的数对得上；e7ef6275..b33d3703 新增 2706 行没有密钥。它新做 10 项：6 红、2 活（找钮时不看可见、找标题只看 h1）、2 项它的锚点没对上。不阻塞的 5 条：(1) 第六遍清单的时间窗在证据页和这里各写错一个；(2)「补做 4 项：[2, 2, 0, 0]」对不上记录；(3) PLAN.md 第 69 行多出一格；(4) AI-HALLUCINATION-LOG.md 第 271 行的竖线没转义；(5) goto_team 里测试还没钉住的两处、没试过的一种，假探针的计数文件不看 TMPDIR。

**处置（只动文档和文档守卫那一个测试文件）。** 第 1–4 条手改——其中这一段第六遍的起跑时刻和清单的起止原来都取错了字段，照 rerun-6-driver.out 改；第 5 条记成 K-083。守卫 scripts/tests/product_docs_tables_test.py 改成按 GitHub 的读法数格（行内代码里没转义的竖线也算分隔符，要写就转义），work/p10-product-polish/PLAN.md 和 docs-public/RELEASE-NOTES.md 里的表也一起数，测试 11 → 12 条。先红后绿：新测试对着旧的数格规矩 1 failed（tdd/red-16a-gfm-pipe-test-first.txt）；新规矩对着当时的文档 2 failed——正好是复核者指出的两行，另外 ACCEPTANCE 的 pytest 行还没改数（tdd/red-16b-gfm-width-against-docs.txt）；改完那一个文件 12 passed（tdd/green-16-gfm-table-guard.txt），三个文档守卫 33 passed（tdd/guard-after-s2.txt）。这个提交之后的全量没有单独跑：合并之后在主线上跑（m27）。

**又出的错（第四次复核指出）。** H-207：第六遍清单的时间窗在两份文档里各写错一个（取错了字段）；「补做 4 项 [2, 2, 0, 0]」把复核者那一份的项数当成了这一份的。H-208：文档守卫按「行内代码里的竖线不算分隔符」数格，和 GitHub 的读法不一样，还有一条测试把这一点钉成对的；PLAN 的表不在守卫范围里，补进去的一句话成了第四格没人看见。顺着守卫又查出 PLAN 里 K-082 那一行把第九遍写成了第八遍（复核者没点，作者自己查出来的，记在 H-207）。
"""
wr("work/LOG.md", log)

# ---------------- KNOWN-ISSUES ----------------
ki = rd("docs/product/KNOWN-ISSUES.md")
ki = rep(ki, "第六遍清单第 7 步不过之后又新增 K-082、当天修掉）", "第六遍清单第 7 步不过之后又新增 K-082、当天修掉；第四次复核之后新增 K-083）", "K1")
lines = ki.split(chr(10))
k079 = [i for i, l in enumerate(lines) if l.startswith("| K-079 |")]
assert len(k079) == 1 and lines[k079[0] + 1] == "" and lines[k079[0] + 2].startswith("## 二、"), lines[k079[0] + 1][:30]
lines.insert(k079[0] + 1,
    "| K-083 | 验收清单第 7 步的 goto_team（" + T("m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh") + "）里测试还没钉住的两处：找左栏那一项时不看「可见」、等 Team 标题时只看 h1——把这两处改掉，" + T("ui_footprint_goto_team_test.py") + " 的 8 条照样过（第四次复核的复核者新做 10 项，活的 2 项就是这两处）；假探针把读标题的次数写在 /tmp/ui-footprint-goto-team-polls.$$，不看 TMPDIR，被打断会在 /tmp 留一个文件；设置窗要是重新开在 Team 页上、成员 Bot 又正好叫「Team」，页里它的成员行排在左栏那一项之后，会被取到（没有试）"
    " | 判据本身在入库的几遍里判得对（第七遍、第九遍在真界面上 R3 OK）；以后有人改这两处，测试拦不住 | 未修（记着） | PR #70 第四次复核（" + T("work/p10-product-polish/evidence/m26-clone-source-2026-12-11/reviews/recheck-4.md") + " 第 5 条；它的 10 项和输出在同目录 recheck-4-mut4.py、recheck-4-out/） |")
ki = chr(10).join(lines)
i = ki.find("- 第 38 轮修掉的 K-075、K-078 已请只读审查一次"); assert i > 0
j = ki.find(chr(10), i)
ki = ki[:j] + " 第三次复核（在 e7ef6275 上）：通过，必改 0 条、不阻塞 7 条；第四次（在 b33d3703 上，" + T("work/p10-product-polish/evidence/m26-clone-source-2026-12-11/reviews/recheck-4.md") + "）：通过，必改 0 条、不阻塞 5 条——两处时间窗写错、一处说法对不上记录、两行表格读起来格数不对（都改了），goto_team 里测试还没钉住的两处记成 K-083。重跑都是作者做的。" + ki[j:]
wr("docs/product/KNOWN-ISSUES.md", ki)

# ---------------- AI-HALLUCINATION-LOG ----------------
hl = rd("docs/product/AI-HALLUCINATION-LOG.md")
hl = rep(hl, "第三次复核之后一条；", "第三次复核之后一条，第四次复核之后两条；", "H1")
hl = rep(hl, "| 事实记错 | 把没核实的推断、记忆或别处的说法当成事实写进文档 | 28 |", "| 事实记错 | 把没核实的推断、记忆或别处的说法当成事实写进文档 | 29 |", "H2")
hl = rep(hl, "没跑完却报通过 | 73 |", "没跑完却报通过 | 74 |", "H3")
old271 = [l for l in hl.split(chr(10)) if l.startswith("| 认应用进程看命令行的开头")]
assert len(old271) == 1 and old271[0].count("( |$)") == 2
hl = hl.replace(old271[0], old271[0].replace("( |$)", "( " + chr(92) + chr(92) + "|$)"))
h206 = [l for l in hl.split(chr(10)) if l.startswith("| H-206 |")]
assert len(h206) == 1
hl = rep(hl, h206[0] + chr(10), h206[0] + chr(10) +
    "| H-207 | 第 38 轮第四次复核之后 | 事实记错 | 第六遍清单的时间窗在两份文档里各写错一个：证据页取成全量那一段的结束时刻 17:41:50，LOG 的起止写成同一个时刻 17:51:27、起跑写成第一段变异结束的 17:18:48（实际 17:05:22 起跑，清单 17:31:19–17:51:27）；「它的补做 4 项在 a592d613 上：[2, 2, 0, 0]」对不上记录（那份输出只有 G09、G10 两行，G11、G12 被跳过、没有重跑）；PLAN 里 K-082 那一行把第九遍写成了第八遍（复核者没点，改守卫时作者自己查出来的） | 生成文档的时候取错了字段、把复核者那一份的项数当成了这一份的；写完没有对着原始输出逐句回读 | 第四次复核第 1、2 条；PLAN 那一处是改文档守卫时查出来的 | 两处时刻照 rerun-6-driver.out 改；说法改成照记录写；PLAN 那一行改正 | work/LOG.md 第 38 轮「第四次复核」「又出的错」；m26 的 README「只读审查」 |" + chr(10) +
    "| H-208 | 第 38 轮第四次复核之后 | 判据写错 | 文档守卫 product_docs_tables_test.py 按「行内代码里的竖线不算分隔符」数格，还有一条测试把这一点钉成对的；GitHub 不是这样切的——AI-HALLUCINATION-LOG 的防再犯表里有一行读的人看到的是 5 格，守卫一直说没事。work/p10-product-polish/PLAN.md 的表不在守卫范围里，第三次复核之后补进去的一句话接在行尾竖线后面成了第四格，也没人看见 | 写守卫的时候没有查 GFM 的规矩，凭印象写；覆盖范围只写了 docs/product | 第四次复核第 3、4 条 | 守卫改成只认反斜杠加竖线不算分隔符；PLAN 和 RELEASE-NOTES 的表也一起数（测试 11 → 12 条）；两行都改了 | 落成工具：scripts/tests/product_docs_tables_test.py（见下面的防再犯表）；m26 的 tdd/red-16a、red-16b、green-16 |" + chr(10), "H4")
old262 = [l for l in hl.split(chr(10)) if l.startswith("| " + T("scripts/tests/product_docs_tables_test.py") + "：")]
assert len(old262) == 1, len(old262)
hl = rep(hl, old262[0] + chr(10), old262[0] + chr(10) +
    "| 表格里的竖线要转义，行内代码里也要：守卫只认反斜杠加竖线不算分隔符，和 GitHub 的读法一样；work/p10-product-polish/PLAN.md 和 docs-public/RELEASE-NOTES.md 里的表也在守卫范围里，每次提交前数一遍 | H-208 | " + T("scripts/tests/product_docs_tables_test.py") + "（第四次复核之后改，12 条；先红后绿的输出在 m26 的 tdd/red-16a、red-16b、green-16） |" + chr(10), "H5")
wr("docs/product/AI-HALLUCINATION-LOG.md", hl)

# ---------------- PLAN ----------------
pl = rd("work/p10-product-polish/PLAN.md")
pl = rep(pl,
    "第 38 轮 81 条（最大编号是 K-082）：K-075、K-078 转已修，新增 K-079（未修）、K-080（当天修了）和 K-081（归 DS-Bot 的行为，记着没修），随每轮更新） | 第六遍清单第 7 步不过之后又新增 K-082（判据脚本自己的毛病，当天修了）。",
    "第 38 轮 82 条（最大编号是 K-083）：K-075、K-078 转已修，新增 K-079（未修）、K-080（当天修了）、K-081（归 DS-Bot 的行为，记着没修）、K-082（第六遍清单第 7 步不过之后记，判据脚本自己的毛病，当天修了）和 K-083（第四次复核之后记，判据脚本里测试还没钉住的两处，没修），随每轮更新） |",
    "P1")
pl = rep(pl, "名的钮取页面顺序里最后一个，测试 3 → 8 条（钉住成功的条件、点的坐标、等的次数）；最终提交上第八遍 14 步一致。",
             "名的钮取页面顺序里最后一个，测试 3 → 8 条（钉住成功的条件、点的坐标、等的次数）；最终提交上第九遍 14 步一致（第八遍第 2 步不过，是 K-019 那一类偶发）。", "P2")
k082 = [l for l in pl.split(chr(10)) if l.startswith("- [x] K-082（")]
assert len(k082) == 1
pl = rep(pl, k082[0] + chr(10), k082[0] + chr(10) +
    "- [ ] K-083（第 38 轮第四次复核之后记，没修）：验收清单第 7 步的 goto_team 里测试还没钉住的两处（找钮时不看可见、找标题只看 h1），假探针的计数文件不看 TMPDIR，设置窗重新开在 Team 页上且成员正好叫 Team 的那一种没有试。见 " + T("docs/product/KNOWN-ISSUES.md") + "。" + chr(10), "P3")
wr("work/p10-product-polish/PLAN.md", pl)

# ---------------- RELEASE-NOTES ----------------
rn = rd("docs-public/RELEASE-NOTES.md")
rn = rep(rn, "等的次数，多 5 条。产品代码没动。" + chr(10),
    "多 5 条。产品代码没动。" + chr(10) +
    "  - 第四次复核之后又改：文档守卫按 GitHub 的读法数表格的格数（行内代码里没转义的竖线也算分隔符，要写就转义），" + T("work/p10-product-polish/PLAN.md") + " 和更新说明里的表也一起数；改掉两行读起来格数不对的（PLAN 的文档表一行、AI 幻觉日志的防再犯表一行）。测试多 1 条。产品代码没动。" + chr(10), "N1")
rn = rep(rn, "goto_team 的测试加钉之后 455 条。", "goto_team 的测试加钉之后 455 条；第四次复核之后文档守卫多 1 条，456 条。", "N2")
rn = rep(rn, "第三次复核之后又新增一条（H-206：证据页和更新说明带着五处错推上去了——文档生成脚本改完没在真数据上跑一遍），共 206 条。",
    "第三次复核之后又新增一条（H-206：证据页和更新说明带着五处错推上去了——文档生成脚本改完没在真数据上跑一遍），第四次复核之后又新增两条（H-207：第六遍清单的时间窗两处写错、「补做 4 项」的说法对不上记录；H-208：文档守卫按错的规矩数格，PLAN 的表不在范围里），共 208 条。", "N3")
rn = rep(rn, "7 条（5 条是文档、1 条是那三行测试的说明文字、1 条是 goto_team 的测试没钉住——提交 " + T("a592d613") + "）。",
    "7 条（5 条是文档、1 条是那三行测试的说明文字、1 条是 goto_team 的测试没钉住——提交 " + T("a592d613") + "）。 它第四次又看了（在 " + T("b33d3703") + " 上）：通过，必改 0 条、不阻塞 5 条（两处时间窗写错、一处说法对不上记录、两行表格读起来格数不对——都改了；goto_team 里测试还没钉住的两处记成 K-083）。", "N4")
wr("docs-public/RELEASE-NOTES.md", rn)

# ---------------- ACCEPTANCE ----------------
ac = rd("docs/product/ACCEPTANCE.md")
ac = rep(ac, "核对 " + T("docs/product/*.md") + " 里表格的列数",
    "核对 " + T("docs/product/*.md") + "、" + T("work/p10-product-polish/PLAN.md") + "、" + T("docs-public/RELEASE-NOTES.md") + " 里表格的列数（第四次复核之后按 GitHub 的读法数：行内代码里没转义的竖线也算分隔符）", "A1")
ac = rep(ac, "| 455 条全过（第六遍清单第 7 步不过之后补 8 条：",
    "| 456 条全过（第四次复核之后补 1 条：文档守卫按 GitHub 的读法数表格的格数，PLAN 和更新说明里的表也一起数；第六遍清单第 7 步不过之后补 8 条：", "A2")
wr("docs/product/ACCEPTANCE.md", ac)

for p, s in changed.items():
    old = rd(p)
    print("%s %+d 行" % (p, s.count(chr(10)) - old.count(chr(10))))
    assert not re.search("@@[A-Z_0-9]+@@", s), (p, re.findall(r"@@[A-Z_0-9]+@@", s)[:5])
    if WRITE:
        io.open(R + "/" + p, "w", encoding="utf-8").write(s)
print("干跑" if not WRITE else "已写", len(changed), "个文件")
