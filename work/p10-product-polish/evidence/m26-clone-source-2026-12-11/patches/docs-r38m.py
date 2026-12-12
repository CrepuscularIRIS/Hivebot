#!/usr/bin/env python3
"""第 38 轮收尾（日志 PR）：第六次复核的记录、合并、合并后回测的结论写进各文档；RELEASE-NOTES「重跑」那一条的三处错改正。
用法：python3 docs-r38m.py <仓库> [--write] [--recount]
事实从 M27_FACTS（默认 /tmp/r38-run/m27-facts.json，mk27readme2.py 的产物）读，不手抄。就地改，不重放；每处替换都断言锚点恰好一处。"""
import io, json, os, re, sys
BT = chr(96)
T = lambda s: BT + s + BT
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
RECOUNT = "--recount" in sys.argv
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M27 = "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/"
MERGE = "5b536066"
F = json.load(io.open(os.environ.get("M27_FACTS", "/tmp/r38-run/m27-facts.json"), encoding="utf-8"))
NL = chr(10)
out = {}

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

# 回测的数：先断言，再用
same, diff = F["same"]
assert same == "14" and diff == "0" and F["pm_rc"] == "0" and F["mc_rc"] == "0" and F["chk"] == [] and F["pub"], (F["same"], F["pm_rc"], F["mc_rc"], F["chk"], F["pub"])
assert ("repo " + MERGE[:7]) in F["w_result"] and ("repo " + MERGE[:7]) in F["d_result"] and F["repo"] == MERGE   # RESULT 行里的 repo 是 7 位短号
PY = F["pm_sum"]                      # 例：457 passed, 7 subtests passed in 2xx.xxs
assert PY.startswith("457 passed"), PY
RETEST = ("合并提交 %s 的干净检出上，第 11、12 步从公开仓库克隆（设了 %s）：入库的验收清单和期望一致的步骤 %s、不一致的步骤 %s，两步 RESULT 行里的 repo 就是 %s；"
          "干净安装实走 clone %s 秒、安装 %s 秒、出开场 %s 秒、合计 %s 秒；演示这一遍 clone %s 秒、主路径 %s 秒、从开始到结束 %s 秒；起止 %s–%s。"
          % (T(MERGE), T("ACCEPT_CLONE_URL"), same, diff, MERGE, F["w_clone"], F["w_prov"], F["w_open"], F["w_sum"], F["d_clone"], F["d_run"], F["d_from"], F["t0"], F["t1"]))

readme = rd(E + "README.md")
if RECOUNT:
    out[E + "README.md"] = recount(readme)
else:
    SIXTH = """**第六次复核（同一位审查者，在 %(c)s 上，只看第五次之后那一个提交和 PR 正文，20:21–20:26；结论在 reviews/recheck-6.md）：通过；必改 0 条，不阻塞 1 条，可以合并。** 第五次的 4 条都改到位：ACCEPTANCE 的 pytest 行写明 457 是收集到的条数（它实跑文档守卫 13 passed）；幻觉日志第 277 行是一个反斜杠；范围测试对着「缩回 docs/product」的改法变红，和作者的 red-17a 一致；PR 正文的提交表顺序、「数」的标题、第八遍和第九遍的起止（18:57:37–19:13:03、19:17:36–19:39:14）都对。它顺手核过的：这一页和 LOG 里第五次那几段、H-209 和 H-210（幻觉日志 210 行，分类 29 + 27 + 74 + 73 + 7）、RELEASE-NOTES、KNOWN-ISSUES 第四节；62818493..%(c)s 新增 655 行没有凭证、占位、坏表。它没核的：全量、清单、20 单元没有跑。

不阻塞的 1 条：新加的范围测试只钉住「两个路径在名单里」，没钉住「它们真的被查」——让真正查表的那条测试跳过 docs/product 以外的文档（它的 B1），或让 problems() 对这两个文件不读表（B3），13 条照样全过（它试的三种绕法里这两种活着，记录在 reviews/recheck-6-out/scope-mut.txt）。记成 K-084，没有再改：两种活法都要有人专门去改查表的那一段才会发生。以后要钉得更死：在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来，再把逐文档的断言改成一个个文档比。

**合并和合并后的回测。** %(merge)s（20:26:23）合并，合并提交 %(m)s，一共 23 个提交。主工作区用 ff-main.py 快进到 %(m)s：work/LOG.md 和 PLAN.md 与另一个会话没提交的改动三方合并干净，CLAUDE.md 没动。回测在 %(m27)s（另开日志 PR）：主工作区全量 %(py)s、model_check %(mc)s；%(retest)s 457 条到这里才整遍跑过（合并前 ACCEPTANCE 那一行写的是「收集到的条数」）。

"""
    readme = rep(readme, NL + "## 没做的" + NL,
                 NL + (SIXTH % {"c": T("dc7f6906"), "merge": T("gh pr merge 70 --merge"), "m": T(MERGE), "m27": T(M27.rstrip("/")), "py": PY, "mc": F["mc"], "retest": RETEST}) + "## 没做的" + NL, "R1")
    row = [l for l in readme.split(NL) if l.startswith("| tdd/（第五次复核之后） |")]
    assert len(row) == 1
    readme = rep(readme, row[0] + NL, row[0] + NL +
        "| reviews/（第六次复核） | recheck-6.md（结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |" + NL, "R2")
    prow = [l for l in readme.split(NL) if l.startswith("| patches/（第四次复核之后） |")]
    assert len(prow) == 1 and prow[0].endswith("mkprbody6.py 等 |")
    readme = rep(readme, prow[0], prow[0][:-len(" 等 |")] + "；合并之后（日志 PR）：docs-r38m.py、mk26h.py、recheck6-prompt.md 等 |", "R3")
    b = "这个提交请同一位审查者看过一眼，结论记在 m27 那一页和 work/LOG.md 里。"
    readme = rep(readme, b, b + NL +
        "- 第六次复核那一条不阻塞的（范围测试只钉住名单、没钉住「真的被查」）记成 K-084，没有再改；它试的两种活法都要有人专门去改查表的那一段才会发生。" + NL +
        "- 合并后的回测（m27）和 457 条的整遍是作者做的，没有再请复核。", "R4")
    readme = rep(readme, "另请一位审查者复核了五次，见「只读审查」一节）", "另请一位审查者复核了六次，见「只读审查」一节）", "R5")
    readme = rep(readme, "2026-12-11 07:23–20:17:59，分支", "2026-12-11 07:23–%s，分支" % F["t1"], "R6")
    out[E + "README.md"] = recount(readme)

    log = rd("work/LOG.md")
    assert log.endswith(NL)
    log += """
**第六次复核（review-r38b，在 dc7f6906 上，只看第五次之后那一个提交和 PR 正文，20:21–20:26；任务书入库为 reviews/recheck6-prompt.md，结论入库为 reviews/recheck-6.md）：通过；必改 0 条，不阻塞 1 条，可以合并。** 第五次 4 条都改到位；它顺手核过的几段都和记录对得上；62818493..dc7f6906 新增 655 行没有凭证。不阻塞的 1 条：新加的范围测试只钉住「两个路径在名单里」，没钉住「它们真的被查」——让真正查表的那条测试跳过 docs/product 以外的文档，或让 problems() 对这两个文件不读表，13 条照样全过。记成 K-084，没有再改。

**合并。** gh pr merge 70 --merge：合并提交 5b536066（20:26:23），PR 一共 23 个提交。主工作区用 ff-main.py 快进到 5b536066：work/LOG.md 和 PLAN.md 与另一个会话没提交的改动三方合并干净（差的 5 行、1 行就是那一部分），CLAUDE.md 没动；快进前的备份在 /tmp/r32-run/ff-backup-202654。

**合并后的回测（作者；patches/post-merge.sh 5b536066；证据页 m27）。** 主工作区（带着另一个会话没提交的改动）全量 %s，model_check %s。%s 20 单元和演示 3 遍不在清单里，合并后没有重跑。

**又出的错（第六次复核指出一条；写日志时自己又查出一条）。** H-211：第五次复核第 3 条的修法只钉住了名单，没钉住「真的被查」——加了一条测试就当作钉住了，没有拿掉被钉的那一段试第二次。H-212：RELEASE-NOTES「重跑」那一条里第六遍写成 14 步一致（实际 13 一致、1 不一致），第七遍那句后面接错了一句话、句尾还多一句重复的——文档生成脚本一段一段往后接，没有回头通读；六次复核都没点到这一条，日志 PR 里改正。
""" % (PY, F["mc"], RETEST)
    out["work/LOG.md"] = log

    pl = rd("work/p10-product-polish/PLAN.md")
    pl = rep(pl, "第 38 轮 82 条（最大编号是 K-083）：", "第 38 轮 83 条（最大编号是 K-084）：", "P1")
    pl = rep(pl, "和 K-083（第四次复核之后记，判据脚本里测试还没钉住的两处，没修），随每轮更新） |",
                 "、K-083（第四次复核之后记，判据脚本里测试还没钉住的两处，没修）和 K-084（第六次复核之后记，文档守卫的范围测试没钉住「真的被查」，没修），随每轮更新） |", "P2")
    k083 = [l for l in pl.split(NL) if l.startswith("- [ ] K-083（")]
    assert len(k083) == 1
    pl = rep(pl, k083[0] + NL, k083[0] + NL +
        "- [ ] K-084（第 38 轮第六次复核之后记，没修）：文档守卫新加的范围测试只钉住「PLAN 和更新说明在名单里」，没钉住「它们真的被查」——让真正查表的那条测试跳过 docs/product 以外的文档，或让 problems() 对这两个文件不读表，13 条照样全过。以后要钉：在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来。见 " + T("docs/product/KNOWN-ISSUES.md") + "。" + NL, "P3")
    todo = [l for l in pl.split(NL) if l.startswith("- [ ] 合并 PR #70 之后，用公开仓库的地址把入库的验收清单另跑一遍")]
    assert len(todo) == 1
    pl = rep(pl, todo[0] + NL, "- [x]" + todo[0][5:] + " 第 38 轮的日志 PR 里做完：合并提交 5b536066 上 14 步一致、0 步不一致，克隆到的就是合并提交（" + T(M27.rstrip("/")) + "）。" + NL, "P4")
    out["work/p10-product-polish/PLAN.md"] = pl

    ki = rd("docs/product/KNOWN-ISSUES.md")
    ki = rep(ki, "第四次复核之后新增 K-083）", "第四次复核之后新增 K-083；第六次复核之后新增 K-084）", "K1")
    lines = ki.split(NL)
    k = [i for i, l in enumerate(lines) if l.startswith("| K-083 |")]
    assert len(k) == 1 and lines[k[0] + 1] == "" and lines[k[0] + 2].startswith("## 二、")
    lines.insert(k[0] + 1,
        "| K-084 | 文档守卫（" + T("scripts/tests/product_docs_tables_test.py") + "）第五次复核之后加的范围测试只钉住「PLAN 和更新说明在名单里」，没钉住「它们真的被查」：让真正查表的那条测试跳过 docs/product 以外的文档，或让 problems() 对这两个文件不读表，13 条照样全过 | PLAN 和更新说明里的表现在是被查的（七份文档 27 张表都过）；以后有人改查表的那一段，这两份文档里的坏行可能又没人看见 | 未修（记着） | PR #70 第六次复核（" + T("work/p10-product-polish/evidence/m26-clone-source-2026-12-11/reviews/recheck-6.md") + "；它试的三种绕法在 reviews/recheck-6-out/scope-mut.txt） |")
    ki = NL.join(lines)
    ki = rep(ki, "第五次（在 62818493 上，只看第四次之后那一个提交和 PR 正文）：通过，必改 0 条、不阻塞 4 条（都处置了）。重跑都是作者做的。",
                 "第五次（在 62818493 上，只看第四次之后那一个提交和 PR 正文）：通过，必改 0 条、不阻塞 4 条（都处置了）；第六次（在 dc7f6906 上，同样只看一个提交和 PR 正文）：通过，必改 0 条、不阻塞 1 条（记成 K-084）。重跑都是作者做的。", "K2")
    out["docs/product/KNOWN-ISSUES.md"] = ki

    hl = rd("docs/product/AI-HALLUCINATION-LOG.md")
    hl = rep(hl, "第五次复核之后两条；", "第五次复核之后两条，第六次复核之后一条，写日志时自己又查出一条；", "H1")
    j = [l for l in hl.split(NL) if l.startswith("| 判据写错 |")]
    w = [l for l in hl.split(NL) if l.startswith("| 工具误用 |")]
    assert len(j) == 1 and j[0].endswith("| 74 |") and len(w) == 1 and w[0].endswith("| 73 |")
    hl = rep(hl, j[0], j[0][:-len("| 74 |")] + "| 75 |", "H2")
    hl = rep(hl, w[0], w[0][:-len("| 73 |")] + "| 74 |", "H3")
    h210 = [l for l in hl.split(NL) if l.startswith("| H-210 |")]
    assert len(h210) == 1
    hl = rep(hl, h210[0] + NL, h210[0] + NL +
        "| H-211 | 第 38 轮第六次复核之后 | 判据写错 | 第五次复核第 3 条的修法（加一条断言 PLAN 和 RELEASE-NOTES 在守卫范围里）只钉住了名单，没钉住「它们真的被查」：让真正查表的那条测试跳过 docs/product 以外的文档，或让 problems() 对这两个文件不读表，13 条照样全过 | 又是「加了一条测试」就当作钉住了，没有拿掉被钉的那一段试第二次（第四次复核第 3 条的修法也是这样，H-210） | 第六次复核（它试的三种绕法里两种活着） | 记成 K-084，合并前没有再改；以后在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来（钉法还没有落成，只靠纪律，记在 K-084 里） | work/LOG.md 第 38 轮「第六次复核」「又出的错」；m26 的 reviews/recheck-6.md |" + NL +
        "| H-212 | 第 38 轮第六次复核之后 | 工具误用 | RELEASE-NOTES 的「重跑」那一条里第六遍写成 14 步一致（实际 13 一致、1 不一致，第 7 步 K-082）；第七遍那句后面接错了一句话，句尾还多一句重复的「清单没有在 e95721d1 上再跑」 | 文档生成脚本一段一段往那一条后面接，没有回头通读；写「第六遍」那一句的时候取的是上一遍的说法 | 写日志 PR、要往这一条后面接合并后回测的时候，作者自己通读这一条查出来的（六次复核都没点到） | 这一条重写清楚（三处改正），后面接上合并后的回测；只靠纪律：往一条长句后面接新句之前，先把这一条从头读一遍 | work/LOG.md 第 38 轮「又出的错」；docs-public/RELEASE-NOTES.md 最上面一节的「重跑」 |" + NL, "H4")
    out["docs/product/AI-HALLUCINATION-LOG.md"] = hl

    rn = rd("docs-public/RELEASE-NOTES.md")
    rn = rep(rn, "第二次复核之后在 " + T("d5ed77e4") + " 上第六遍：入库的验收清单和期望一致的步骤 14、不一致的步骤 0；",
                 "第二次复核之后在 " + T("d5ed77e4") + " 上第六遍：入库的验收清单和期望一致的步骤 13、不一致的步骤 1（第 7 步，K-082）；", "N1")
    rn = rep(rn, "清单没有在 " + T("e95721d1") + "（只改了一行测试）上再跑 最终提交 " + T("a592d613") + " 的干净检出上：",
                 "清单没有在 " + T("e95721d1") + "（只改了一行测试）上再跑。最终提交 " + T("a592d613") + " 的干净检出上：", "N2")
    tail = "0 步不一致（第 7 步 R3 OK）。清单没有在 " + T("e95721d1") + "（只改了一行测试）上再跑" + NL
    rn = rep(rn, tail, "0 步不一致（第 7 步 R3 OK）。 合并之后（PR #70 的回测，作者做的）：" + RETEST + " 证据 " + T(M27.rstrip("/")) + "。这一条里有三处以前写错（第六遍的步数、一句接错了地方、句尾多一句重复的），日志 PR 里改正（H-212）。" + NL, "N3")
    rn = rep(rn, "第五次复核之后再多 1 条钉住它的范围（457）——这两个数是收集到的条数，整遍在合并之后的主线上跑。",
                 "第五次复核之后再多 1 条钉住它的范围（457）——合并之前这两个数只是收集到的条数；整遍在合并之后的主线上跑过：" + PY.replace(" passed, ", " passed、").replace(" in ", "，") + "（" + T(M27.rstrip("/")) + "）。", "N4")
    rn = rep(rn, "H-210：转义多打一个反斜杠、守卫的范围没钉住、PR 正文三处小错），共 210 条。",
                 "H-210：转义多打一个反斜杠、守卫的范围没钉住、PR 正文三处小错），第六次复核之后又新增一条（H-211：钉范围的测试只钉了名单），写日志时自己又查出一条（H-212：更新说明「重跑」那一条的三处错），共 212 条。", "N5")
    rn = rep(rn, "守卫的范围没钉住、PR 正文三处小错——都处置了）。",
                 "守卫的范围没钉住、PR 正文三处小错——都处置了）。 它第六次又看了（在 " + T("dc7f6906") + " 上，同样只看一个提交和 PR 正文）：通过，必改 0 条、不阻塞 1 条（钉范围的测试只钉了名单，记成 K-084）——这是合并前的最后一次。", "N6")
    rn = rep(rn, "K-081 是基座行为，没修；合并后的回测另记。",
                 "K-081 是基座行为，没修；K-083（goto_team 里测试还没钉住的两处）和 K-084（文档守卫的范围测试没钉住「真的被查」）记着没修；合并后的回测见上面「重跑」。", "N7")
    out["docs-public/RELEASE-NOTES.md"] = rn

    ac = rd("docs/product/ACCEPTANCE.md")
    lines = ac.split(NL)
    c = [i for i, l in enumerate(lines) if l.startswith("| 入库的验收清单 " + T("m15-wait-window-2026-12-09/scripts/accept.sh"))]
    assert len(c) == 1 and lines[c[0]].endswith("rerun-accept-9/" + BT + " |"), lines[c[0][-30:]] if False else lines[c[0]][-30:]
    lines[c[0]] = lines[c[0]][:-2] + "；PR #70 合并之后在 main 的合并提交 " + T(MERGE) + " 的干净检出上，第 11、12 步从公开仓库克隆：14 步一致、0 步不一致，两步 RESULT 行里的 repo 就是合并提交；证据 " + T(M27.rstrip("/")) + " |"
    ac = NL.join(lines)
    ac = rep(ac, "457 条的整遍在合并之后的主线上跑，见 m27。",
                 "整遍在合并之后的主线上跑过：" + PY + "（" + T(M27.rstrip("/")) + "）。", "A1")
    ac = rep(ac, "见 " + T("work/p10-product-polish/evidence/m26-clone-source-2026-12-11/README.md") + "「只读审查」））。重跑都是作者做的。",
                 "见 " + T("work/p10-product-polish/evidence/m26-clone-source-2026-12-11/README.md") + "「只读审查」））。之后同一位审查者在合并前又复核了五次（第二次到第六次，结论都是通过、必改 0 条，不阻塞 8、7、5、4、1 条，都处置了；第六次那一条不阻塞的记成 K-084）。重跑都是作者做的；合并后的回测（" + T(M27.rstrip("/")) + "）没有再请复核。", "A2")
    out["docs/product/ACCEPTANCE.md"] = ac

for p, s in out.items():
    print("%s %+d 行" % (p, s.count(NL) - rd(p).count(NL)))
    assert not re.search("@@[A-Z_0-9]+@@", s), p
    if WRITE:
        io.open(R + "/" + p, "w", encoding="utf-8").write(s)
print("已写" if WRITE else "干跑", len(out), "个文件")
