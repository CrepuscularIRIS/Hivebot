#!/usr/bin/env python3
"""第 38 轮第五次复核之后：文档补正（就地改，不重放）。用法：python3 docs-r38k.py <仓库> [--write] [--recount]
只动 README（m26）、work/LOG.md、KNOWN-ISSUES、AI-HALLUCINATION-LOG、RELEASE-NOTES、ACCEPTANCE。每处替换都断言锚点恰好一处。"""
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

readme = rd(E + "README.md")
if RECOUNT:
    wr = {E + "README.md": recount(readme)}
else:
    wr = {}
    H5 = T("62818493")
    FIFTH = """**第五次复核（同一位审查者，在 %(h)s 上，只看第四次之后那一个提交和 PR 正文，20:11–20:17；结论在 reviews/recheck-5.md）：通过；必改 0 条，不阻塞 4 条。** 它核过没问题的：第四次 5 条都处置了（两处时间窗对着 rerun-6-driver.out 和 01-pytest.txt 核过；「补做 4 项」和记录一致；PLAN 第 69 行并回第三格；K-083 和它自己的 10 项一致）；守卫按 GFM 数格的改法对，实跑 12 passed，没有误伤（七份文档 27 张表、552 行，没有别的行内代码里带没转义的竖线；RELEASE-NOTES 里一张表都没有）；它试的四种改法里三种被拦住（行内代码的豁免加回去、转义的竖线也算分隔符、不查分隔行），范围缩回 docs/product 拦不住（第 3 条）；新写的几段都和记录对得上（幻觉日志实数 208 行，分类 29 + 26 + 74 + 72 + 7）；「第八遍」「第九遍」在各文档和 PR 正文里没有再写反的；e7ef6275 之外新增的 777 行没有凭证、占位、坏表；文件数那一句和实数对。它没核的：全量、清单、20 单元没有跑；PR 正文只核了点名的几处和表的形状。

不阻塞的 4 条和处置：

| # | 意见 | 处置 |
|---|---|---|
| 1 | ACCEPTANCE 的 pytest 行写「456 条全过」，这个数没有整遍跑过（最后整遍跑过的是 a592d613 上的 455 条） | 改了：写明是收集到的条数、最后一次整遍跑过的是哪一个、整遍在合并之后的主线上跑（见「没做的」） |
| 2 | AI-HALLUCINATION-LOG 第 274 行的转义写了两个反斜杠（渲染是对的，代码里显示出来和别处不一样） | 改成一个 |
| 3 | 守卫的范围没有测试钉着：缩回 docs/product 照样全过，往 PLAN.md 里注入坏行也不报 | 加了一条断言 PLAN 和 RELEASE-NOTES 在范围里，测试 12 → 13 条；对着「缩回去」的改法那条是红的（tdd/red-17a-scope-not-pinned.txt），改回来是绿的（tdd/green-17-scope-pinned.txt） |
| 4 | PR #70 正文三处小错：提交表最后一行（e7ef6275）排在 62818493 之后；「数」的标题里「脚本和测试的最后一个提交」说了两遍；第八遍、第九遍写的是驱动的起止，不是清单的 | 都改了（patches/mkprbody6.py）：e7ef6275 挪到 a92f74d1 之前；标题重写；清单的起止改成 18:57:37–19:13:03 和 19:17:36–19:39:14 |

"""
    readme = rep(readme, chr(10) + "## 没做的" + chr(10), chr(10) + (FIFTH % {"h": H5}) + "## 没做的" + chr(10), "R1")
    row = [l for l in readme.split(chr(10)) if l.startswith("| patches/（第四次复核之后） |")]
    assert len(row) == 1
    readme = rep(readme, row[0] + chr(10), row[0].replace("mkprbody5.py 等 |", "mkprbody5.py；第五次复核之后：docs-r38k.py、mk26g.py、scope-mut.py、mkprbody6.py 等 |") + chr(10) +
        "| reviews/（第五次复核） | recheck-5.md（结论）、recheck5-prompt.md（实际发出的任务书）、recheck-5-mut5.py、recheck-5-mut5b.py、recheck-5-mut5c.py（它试的改法）、recheck-5-out/（它的输出，另收它拿 GitHub 的渲染接口试转义写法的那两个文件） |" + chr(10) +
        "| tdd/（第五次复核之后） | red-17a-scope-not-pinned.txt（把范围缩回 docs/product 时新加的那条变红）、green-17-scope-pinned.txt、guard-after-s3.txt |" + chr(10), "R2")
    b = "- 第四次复核之后只改了文档和文档守卫那一个测试文件，全量没有在这个提交上单独跑：合并之后在主线上跑（见 m27）。"
    readme = rep(readme, b, b + chr(10) +
        "- 第五次复核之后又改了一个提交（文档，加文档守卫里一条钉住范围的测试）：收集到 457 条，整遍同样没有单独跑，合并之后在主线上跑（见 m27）。这个提交请同一位审查者看过一眼，结论记在 m27 那一页和 work/LOG.md 里。", "R3")
    readme = rep(readme, "另请一位审查者复核了四次，见「只读审查」一节）", "另请一位审查者复核了五次，见「只读审查」一节）", "R4")
    readme = rep(readme, "2026-12-11 07:23–19:56:20，分支", "2026-12-11 07:23–20:17:59，分支", "R5")
    wr[E + "README.md"] = recount(readme)

    log = rd("work/LOG.md")
    assert log.endswith(chr(10))
    log += """
**第五次复核（review-r38b，在 62818493 上，只看第四次之后那一个提交和 PR 正文，20:11–20:17；任务书入库为 reviews/recheck5-prompt.md，结论入库为 reviews/recheck-5.md）：通过；必改 0 条，不阻塞 4 条。** 核过没问题的：第四次 5 条都处置了；守卫按 GFM 数格的改法对、没有误伤（七份文档 27 张表、552 行）；它试的四种改法里三种被拦住；新写的几段和记录对得上；没有再发现「第八遍」「第九遍」写反的；新增 777 行没有凭证。不阻塞的 4 条：(1) ACCEPTANCE 的 pytest 行写「456 条全过」，这个数没有整遍跑过；(2) 幻觉日志第 274 行的转义多打了一个反斜杠；(3) 守卫的范围没有测试钉着；(4) PR 正文三处小错（提交表排错一行、「数」的标题里同一句话说了两遍、第八遍和第九遍写的是驱动的起止而不是清单的）。

**处置（文档和文档守卫，没有再动别的）。** 第 1 条：ACCEPTANCE 那一行写明是收集到的条数（457）、最后一次整遍跑过的是 a592d613 上的 455 条、整遍在合并之后的主线上跑。第 2 条：改成单个反斜杠。第 3 条：加一条断言 PLAN 和 RELEASE-NOTES 在守卫范围里，测试 12 → 13 条；对着「缩回 docs/product」的改法那条断言是红的（tdd/red-17a-scope-not-pinned.txt），改回来是绿的（tdd/green-17-scope-pinned.txt）。第 4 条：PR 正文改正（mkprbody6.py）。三个文档守卫 34 passed（tdd/guard-after-s3.txt）。这个提交之后的全量同样没有单独跑。

**又出的错（第五次复核指出）。** H-209：ACCEPTANCE 的 pytest 行把没跑过的数写成「全过」。H-210：转义多打了一个反斜杠；守卫新加的范围没有测试钉着（第四次复核第 3 条的修法自己又留了一个没钉住的地方）；PR 正文的提交表排错一行、「数」的标题里同一句话说了两遍、第八遍和第九遍写了驱动的起止。
"""
    wr["work/LOG.md"] = log

    hl = rd("docs/product/AI-HALLUCINATION-LOG.md")
    hl = rep(hl, "第四次复核之后两条；", "第四次复核之后两条，第五次复核之后两条；", "H1")
    lines = hl.split(chr(10))
    k = [i for i, l in enumerate(lines) if l.startswith("| 认应用进程看命令行的开头")]
    assert len(k) == 1 and lines[k[0]].count("( " + chr(92) + chr(92) + "|$)") == 2, lines[k[0]][:80]
    lines[k[0]] = lines[k[0]].replace("( " + chr(92) + chr(92) + "|$)", "( " + chr(92) + "|$)")
    hl = chr(10).join(lines)
    m = re.search("([0-9]+) 条全过", rd("docs/product/ACCEPTANCE.md"))
    cat = [l for l in hl.split(chr(10)) if l.startswith("| 结论下早了 |")]
    assert len(cat) == 1 and cat[0].endswith("| 26 |"), cat[0][-20:]
    hl = rep(hl, cat[0], cat[0][:-len("| 26 |")] + "| 27 |", "H2")
    tool = [l for l in hl.split(chr(10)) if l.startswith("| 工具误用 |")]
    assert len(tool) == 1 and tool[0].endswith("| 72 |"), tool[0][-20:]
    hl = rep(hl, tool[0], tool[0][:-len("| 72 |")] + "| 73 |", "H3")
    h208 = [l for l in hl.split(chr(10)) if l.startswith("| H-208 |")]
    assert len(h208) == 1
    hl = rep(hl, h208[0] + chr(10), h208[0] + chr(10) +
        "| H-209 | 第 38 轮第五次复核之后 | 结论下早了 | 第四次复核之后把 ACCEPTANCE 的 pytest 行改成「456 条全过」，可是这个数只收集过、没有整遍跑（最后整遍跑过的是 a592d613 上的 455 条）；work/LOG.md 和 PR 正文里倒写明了没有单独跑 | 改完守卫顺手改了这一行的数，没有回头想这一行的「全过」是什么意思 | 第五次复核第 1 条 | 这一行写明是收集到的条数、最后一次整遍跑过的是哪一个、整遍在合并之后的主线上跑 | work/LOG.md 第 38 轮「第五次复核」「又出的错」；m26 的 tdd/guard-after-s3.txt；整遍的结果在 m27 |" + chr(10) +
        "| H-210 | 第 38 轮第五次复核之后 | 工具误用 | 转义竖线时打了两个反斜杠（渲染是对的，代码里显示出来和别处不一样）；文档守卫新加的范围（PLAN、RELEASE-NOTES）没有测试钉着——第四次复核第 3 条的修法自己又留了一个没钉住的地方；PR #70 的正文提交表排错一行、「数」的标题里同一句话说了两遍、第八遍和第九遍写的是驱动的起止而不是清单的 | 拼字符串时多拼了一个；加范围的时候没想到范围本身也要钉；改正文的时候一段一段拼，没有通读 | 第五次复核第 2 到 4 条 | 改成一个反斜杠；加一条断言钉住范围（对着「缩回去」的改法先看红）；正文改正 | work/LOG.md 第 38 轮；m26 的 README「只读审查」 |" + chr(10), "H4")
    prev = [l for l in hl.split(chr(10)) if l.startswith("| 表格里的竖线要转义，行内代码里也要：")]
    assert len(prev) == 1
    hl = rep(hl, prev[0] + chr(10),
        prev[0].replace("（第四次复核之后改，12 条；先红后绿的输出在 m26 的 tdd/red-16a、red-16b、green-16）", "（第四次复核之后改、第五次复核之后加钉范围的那条，13 条；先红后绿的输出在 m26 的 tdd/red-16a、red-16b、green-16、red-17a、green-17）") + chr(10) +
        "| 守卫的范围（看哪几份文档）也要有测试钉着：改完守卫除了看它红没红，还要把它新加的那一部分拿掉试一次 | H-210 | " + T("scripts/tests/product_docs_tables_test.py") + " 的 test_plan_and_release_notes_are_in_scope（m26 的 tdd/red-17a-scope-not-pinned.txt 就是拿掉范围时的样子） |" + chr(10), "H5")
    wr["docs/product/AI-HALLUCINATION-LOG.md"] = hl

    ki = rd("docs/product/KNOWN-ISSUES.md")
    ki = rep(ki, "goto_team 里测试还没钉住的两处记成 K-083。重跑都是作者做的。",
             "goto_team 里测试还没钉住的两处记成 K-083；第五次（在 62818493 上，只看第四次之后那一个提交和 PR 正文）：通过，必改 0 条、不阻塞 4 条（都处置了）。重跑都是作者做的。", "K1")
    wr["docs/product/KNOWN-ISSUES.md"] = ki

    rn = rd("docs-public/RELEASE-NOTES.md")
    a = "和更新说明里的表也一起数；改掉两行读起来格数不对的（PLAN 的文档表一行、AI 幻觉日志的防再犯表一行）。测试多 1 条。产品代码没动。" + chr(10)
    rn = rep(rn, a, a + "  - 第五次复核之后又改：文档守卫的范围（PLAN、更新说明）加一条测试钉住，测试 13 条；ACCEPTANCE 的 pytest 行写明 457 是收集到的条数、整遍在合并之后的主线上跑。产品代码没动。" + chr(10), "N1")
    rn = rep(rn, "第四次复核之后文档守卫多 1 条，456 条。", "第四次复核之后文档守卫多 1 条（456），第五次复核之后再多 1 条钉住它的范围（457）——这两个数是收集到的条数，整遍在合并之后的主线上跑。", "N2")
    rn = rep(rn, "H-208：文档守卫按错的规矩数格，PLAN 的表不在范围里），共 208 条。",
             "H-208：文档守卫按错的规矩数格，PLAN 的表不在范围里），第五次复核之后又新增两条（H-209：把没跑过的数写成「全过」；H-210：转义多打一个反斜杠、守卫的范围没钉住、PR 正文三处小错），共 210 条。", "N3")
    rn = rep(rn, "goto_team 里测试还没钉住的两处记成 K-083）。",
             "goto_team 里测试还没钉住的两处记成 K-083）。 它第五次又看了（在 " + T("62818493") + " 上，只看第四次之后那一个提交和 PR 正文）：通过，必改 0 条、不阻塞 4 条（ACCEPTANCE 的 pytest 行把没跑过的数写成全过、转义多一个反斜杠、守卫的范围没钉住、PR 正文三处小错——都处置了）。", "N4")
    wr["docs-public/RELEASE-NOTES.md"] = rn

    ac = rd("docs/product/ACCEPTANCE.md")
    ac = rep(ac, "| 456 条全过（第四次复核之后补 1 条：文档守卫按 GitHub 的读法数表格的格数，PLAN 和更新说明里的表也一起数；",
             "| 457 条全过（收集到的条数。最后一次整遍跑过的是 " + T("a592d613") + "：455 条全过；之后文档守卫多 2 条——第四次复核之后按 GitHub 的读法数表格的格数，第五次复核之后钉住它的范围——只跑过三个文档守卫；457 条的整遍在合并之后的主线上跑，见 m27。第四次复核之后补的那 1 条：PLAN 和更新说明里的表也一起数；", "A1")
    wr["docs/product/ACCEPTANCE.md"] = ac

for p, s in wr.items():
    print("%s %+d 行" % (p, s.count(chr(10)) - rd(p).count(chr(10))))
    assert not re.search("@@[A-Z_0-9]+@@", s), p
    if WRITE:
        io.open(R + "/" + p, "w", encoding="utf-8").write(s)
print("已写" if WRITE else "干跑", len(wr), "个文件")
