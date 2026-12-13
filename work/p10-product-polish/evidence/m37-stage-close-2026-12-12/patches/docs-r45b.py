#!/usr/bin/env python3
"""第 45 轮第二个提交（PR #80；阶段收尾）：整段只读审查（review46-1）九条的处置——守卫范围放宽（B1）、m37 自己漏的三个目录（B2）、
「四页误报」的更正（B3）、「Xvfb 0」删掉（B4）、ACCEPTANCE 的 pytest 行改成 ba8a23b7 那一次（B5）、清单补半句（B6）、K-054 的状态（B7）、
版本行提交号的说明（B8）；阶段报告和交接（manager 任务 D）；LOG 第 45 轮加四段；幻觉日志新记 H-289 到 H-294。
要改的行从 SA（ba8a23b7，PR #80 的第一个提交）里取；读数从 m37 里的文件读。
用法：docs-r45b.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
M28 = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/"
M29 = "work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/"
M30 = "work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/"
DIRS = {"m28": M28, "m29": M29, "m30": M30}
EDITS, out = [], {}
def rd(p): return io.open(R + "/" + p, encoding="utf-8").read()
def at(rev, p): return subprocess.check_output(["git", "-C", R, "show", rev + ":" + p]).decode("utf-8")
def line_at(rev, p, key):
    ls = [l for l in at(rev, p).split(NL) if key in l]
    assert len(ls) == 1, (rev, p, key, len(ls))
    return ls[0]
def line_with(s, key):
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (key, len(ls))
    return ls[0]
def note(status, what):
    EDITS.append((status, what))
    if STRICT:
        assert status != "已有", ("第一遍就已是改完的样子：这一处没有真的改到，去看原文", what)
def fwd(s, pairs, what, path):
    for rev in (SA,):
        c = [at(rev, path).count(o) for o, _ in pairs]
        k = sum(1 for x in c if x == 1)
        assert k == 1, ("锚点对不上：在 " + rev + " 的 " + path + " 里，正好出现一次的旧文本有 " + str(k) + " 个（" + what + "）", c)
    for o, n in pairs:
        if s.count(o) == 1:
            assert o not in n, ("新文本里还含着旧文本，再跑一遍会又替换一次", what)
            note("已有" if o == n else "已改", what)
            return s.replace(o, n)
    n = pairs[-1][1]
    assert s.count(n) == 1, (what, [s.count(o) for o, _ in pairs], s.count(n))
    note("已有", what)
    return s
def fix(s, pairs, what):
    for o, n in pairs:
        assert s.count(o) == 1, (what, o[:24], s.count(o))
        s = s.replace(o, n)
    return s
def swap(s, path, key, final, what):
    return fwd(s, [(line_at(SA, path, key), final)], what, path)
def add_paras(s, paras, what):
    assert s.endswith(NL)
    note("新加", what)
    flat = []
    for p in paras:
        flat += [p, ""]
    return s + NL.join([""] + flat)
def reline(s, key, final, what):
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (what, key, len(ls))
    if ls[0] == final:
        note("已有", what)
        return s
    note("已改", what)
    return s.replace(ls[0], final)
def insert_after(s, key, lines, what):
    if lines[0].split(NL)[0][:16] in s:
        note("已有", what)
        for l in lines:
            assert NL + l + NL in s, ("已经有了，但和这一版不一样", l[:30])
        return s
    ls = s.split(NL)
    idx = [i for i, l in enumerate(ls) if key in l]
    assert len(idx) == 1, (key, len(idx))
    for i, l in enumerate(lines):
        ls.insert(idx[0] + 1 + i, l)
    note("新加", what)
    return NL.join(ls)
def drop_line(s, key, what):
    """只从第一节（「## 二、」之前）里去掉这一行；第三节里留着档的同名行不动（第一次写完之后再干跑时，第一节里已经没有了）。"""
    head, sep, tail = s.partition("## 二、")
    assert sep, "找不到「## 二、」"
    ls = [l for l in head.split(NL) if l.startswith(key)]
    if not ls:
        note("已有", what)
        return s
    assert len(ls) == 1, (what, len(ls))
    note("已改", what)
    return head.replace(ls[0] + NL, "", 1) + sep + tail
def bump(hl, label, haves, want_):
    rs = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(rs) == 1, (label, len(rs))
    r = rs[0]
    for h in haves:
        if r.endswith("| %d |" % h):
            note("已改", "幻觉日志分类「%s」%d → %d" % (label, h, want_))
            return hl.replace(r, r[:-len("| %d |" % h)] + "| %d |" % want_)
    assert r.endswith("| %d |" % want_), r[-12:]
    note("已有", "幻觉日志分类「%s」%d" % (label, want_))
    return hl
def cited(para):
    """新段落里「（全文和任务书入 <目录> 的 reviews/a.md、b.md）」引的文件：返回 (目录, {文件名})。文件名和目录都要对（第 39 轮日志提交复查的不阻塞那条）。"""
    a = para.index("（全文和任务书入 ") + len("（全文和任务书入 ")
    which = para[a:para.index(" ", a)]
    a = para.index("reviews/", a) + len("reviews/")
    b = para.index("）。", a)
    return which, set(x.strip() for x in para[a:b].split("、"))
def check_cited(para, want_dir, want_names, what):
    which, names = cited(para)
    assert (which, names) == (want_dir, want_names), (what, which, names)
    for n in names:
        assert os.path.isfile(R + "/" + DIRS[which] + "reviews/" + n), ("复核文件不在", which, n)
def even_bold(text, what):
    for l in text.split(NL):
        assert l.count("**") % 2 == 0, (what, "加粗记号不成对", l[:40], l[-40:])

LP = "work/LOG.md"
PP = "work/p10-product-polish/PLAN.md"
AP = "docs/product/ACCEPTANCE.md"
RP = "docs-public/RELEASE-NOTES.md"
HP = "docs/product/AI-HALLUCINATION-LOG.md"
KI = "docs/product/KNOWN-ISSUES.md"
M34 = "work/p10-product-polish/evidence/m34-k083-2026-12-12/"
def m34(p): return io.open(R + "/" + M34 + p, encoding="utf-8").read()
DIRS["m34"] = M34
def B(s): return s.replace("¤", BT)      # 段落里的反引号写成 ¤
SA = "ba8a23b7"      # 要改的行从它里面取（PR #80 的第一个提交）
# ---------------- 这一笔自己的常量和读数（第 45 轮第二个提交：整段只读审查的处置、阶段报告和交接）
def sh(*a): return subprocess.check_output(["git", "-C", R] + list(a)).decode("utf-8").strip()
M37 = "work/p10-product-polish/evidence/m37-stage-close-2026-12-12/"
DIRS["m37"] = M37
TESTF = "scripts/tests/evidence_readme_sources_test.py"
C1 = "ba8a23b7"      # PR #80 的第一个提交（要改的行从它里面取）
def m37f(rel): return rd(M37 + rel)
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
DR2 = m37f("premerge/driver.out").rstrip(NL).split(NL); assert len(DR2) == 11 and DR2[-2:] == ["PRE-MERGE RESULT: PASS", "driver rc=0"], DR2[-2:]
PT = m37f("premerge/pytest.txt"); PT0 = PT.split(NL)[0]
assert C1 + "（PR #80 的第一个提交" in PT0 and PT.rstrip(NL).split(NL)[-1] == "pytest rc=0", PT0[:70]
PYL2 = [l for l in PT.split(NL) if re.match(r"^\d+ (passed|failed)", l)][-1]; assert PYL2 == "483 passed, 11 subtests passed in 217.19s (0:03:37)", PYL2
PYT2 = re.search(r"(2026-12-12 \d\d:\d\d:\d\d)", PT0).group(1); assert PYT2[-8:] == "18:49:45", PYT2
END2 = re.search(r"(\d\d:\d\d:\d\d)$", [l for l in DR2 if l.startswith("检出是否干净")][0]).group(1); assert END2 == "18:53:29", END2
assert sh("show", "-s", "--format=%ci", C1) == "2026-12-12 18:48:12 -0500"
MCL2 = [l for l in m37f("premerge/model-check.txt").split(NL) if "pass=" in l][-1].strip(); assert MCL2 == "pass=15 fail=0", MCL2
GS2 = [l for l in m37f("premerge/doc-guards.txt").split(NL) if " passed" in l][-1]; assert GS2 == "42 passed in 2.42s", GS2
NS2 = len(m37f("premerge/sums.txt").rstrip(NL).split(NL)); assert NS2 == 15, NS2
assert "VERIFY RESULT: PASS verify-r43 rc=0" in [l for l in DR2 if l.startswith("核对脚本：")][0]
S2G = m37f("tdd/scope2-green.out").rstrip(NL).split(NL)[-1]; assert S2G.startswith("5 passed in "), S2G
S2R = m37f("tdd/scope2-red-on-ba8a23b7.out").rstrip(NL).split(NL)[-1]; assert S2R == "2 failed, 3 passed in 0.18s", S2R
RV = m37f("reviews/review46-1.md").rstrip(NL).split(NL); assert len(RV) == 134 and RV[0] == "通过；阻塞 0 条、不阻塞 9 条。" and sum(1 for l in RV if l.startswith("## B")) == 9, (len(RV), RV[0])
import hashlib, importlib.util
RS = hashlib.sha256(open(R + "/" + M37 + "reviews/review46-1.md", "rb").read()).hexdigest()[:16]; assert RS == "878d619f20531ce5", RS
spec = importlib.util.spec_from_file_location("k086t", R + "/" + TESTF); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
NKD = sum(len(v["dirs"]) for v in mod.KNOWN_GAPS.values()); NPAGES = len([p for p in mod.pages_with_scripts(mod.EVIDENCE) if int(p.name[1:p.name.index("-")]) <= 37])
assert (len(mod.KNOWN_GAPS), NKD, NPAGES) == (6, 53, 34) and "NAMED = re.compile" in rd(TESTF) and "BARE = re.compile" in rd(TESTF), (len(mod.KNOWN_GAPS), NKD, NPAGES)      # 34：第三个提交补上只写文件名点到的脚本
XA = m37f("tdd/exit-after.out").rstrip(NL).split(NL); assert sum(1 for l in XA if "README 多了一行之后：rc=1；这一页和重出来的不一样" in l) == 4, XA
assert "PR #80 的第一个提交" in rd("work/p10-product-polish/STAGE-REPORT-2026-12-12.md") and "Linux 阶段收尾" in rd("work/HANDOFF.md")
SL = rd("work/p10-product-polish/STAGE-REPORT-2026-12-12.md").count(NL); HL2 = rd("work/HANDOFF.md").count(NL); assert (SL, HL2) == (210, 152), (SL, HL2)
assert "<<<<<<< HEAD" not in rd("work/LEARNINGS.md")

def once(s, key, old, new, what):      # 改一段里的一处；已经有了就只核对
    ls = [l for l in s.split(NL) if key in l]; assert len(ls) == 1, (what, len(ls))
    if new in ls[0]:
        assert old not in ls[0], (what, "新旧都在"); note("已有", what); return s
    assert ls[0].count(old) == 1, (what, ls[0].count(old)); note("已改", what); return s.replace(ls[0], ls[0].replace(old, new, 1))

# ---------------- work/LOG.md
log = out[LP]
log = once(log, "**合并后的回测 PASS**", "检出干净、Xvfb 0。", "检出干净（这一句原来还有「Xvfb 0」，没有出处——回测驱动不数 Xvfb，只读审查的 B4，H-290）。", "LOG 第 45 轮：删掉没有出处的「Xvfb 0」")
log = once(log, "**合并后的回测 PASS**", "m1 到 m36 13 个目录的清单 rc=0；", "m1 到 m36 里 13 个目录的清单 rc=0（名单沿用上一页；带清单的证据目录一共 48 个，其余由 " + T("evidence_checksums_test.py") + " 管——只读审查的 B6）；", "LOG 第 45 轮：清单那一处补半句")
log = once(log, "**这一笔里白跑的、自己查出的。**", "m29、m30、m31、m33 四页被误报（第一遍报出 13 页，H-286）", "整页误报的只有 m31，m26、m27、m28、m29、m30 另多报了 11 处（第一遍报出 13 页 73 处；H-286；这一句原来写「四页被误报」，只读审查的 B3 更正，H-289）", "LOG 第 45 轮：「四页被误报」改准")
Q1 = B(r'''**第一个提交合并之前的整遍 PASS**（¤ba8a23b7¤ 的干净检出 /tmp/bot-wt/r46pm80；''' + PYT2[-8:] + r''' 起跑、''' + END2 + r''' 收）：全量 ¤''' + PYL2 + r'''¤——带着 K-086 那条守卫的 483 条第一次整遍全过；model_check ¤''' + MCL2 + r'''¤；四个文档守卫 ¤''' + GS2 + r'''¤；m37 入库的 ¤verify-r43.sh¤ PASS；''' + str(NS2) + r''' 个目录的清单 rc=0；相对 f86ad56a 改了 57 个文件，¤scripts/¤、¤app/¤ 里只多那一条测试，不在证据目录、六个文档和这一条测试里的改动数 0（m37 第 2b 节）。这一遍在提交（18:48:12）之后才跑：ACCEPTANCE 的 pytest 那一行当时先写了「483 条全过」，读数先于证据，是只读审查的 B5 指出来的（H-291）。''')
Q2 = B(r'''**只读审查（整段分支，review-r46a；任务书 ¤work/p10-product-polish/evidence/m37-stage-close-2026-12-12/reviews/review46-1-prompt.md¤）。** 结论 ¤work/p10-product-polish/evidence/m37-stage-close-2026-12-12/reviews/review46-1.md¤（134 行，sha256 前 16 位 ''' + RS + r'''）：通过；阻塞 0 条、不阻塞 9 条。它核过：m37 里 30 份文件和原件逐字节相同；在自己开的干净克隆里重跑 ¤old-gen-probe.sh¤、¤k086-regen.sh¤、¤verify-r43.sh¤，输出和入库的相同；守卫的 ¤gaps()¤ 在 f86ad56a 上是 12 页 58 处、ba8a23b7 上是 6 页 47 处，和表逐项一样，多一项、少一项、把 m29 的 README 改回去都红；六个文档抽了二十来组数；四个文档守卫 42 passed；48 个带清单的证据目录都是 rc=0；代码抽查五处（¤clone-source.sh¤、¤auto-update.sh¤、fresh-boot 的 A4.1、¤goto_team¤、¤engine-pids.sh¤）没有发现问题。没重跑的：全量、model_check、入库的验收清单、演示、20 单元。''')
Q3 = B(r'''**处置（第二个提交，作者）。** 九条都不阻塞，逐条的处置。**B1 守卫的范围比它自己写的理由窄**——只认四类名字，README 的「复现」其实叫人重跑的 ¤accept-run.sh¤、¤rerun-*.sh¤ 没人管，更新说明里「不会再卡在没写的目录上」说满了（H-292）：守卫放宽成「复现」一节的命令行点到的脚本也查、写没写到按名字的前后界算，要查的页从 16 页变成 ''' + str(NPAGES) + r''' 页（第二个提交放宽到 33 页，复查之后补上只写文件名点到的脚本，34 页）；第二版的测试放到第一个提交的树上跑是 ''' + S2R + r'''（10 页 58 处），当场补四页（¤m7-verdict¤、¤m8¤、¤m22¤ 手写的 README 各补一句，¤m35¤ 的 ¤mk35.py¤ 补一句、重出），表里六页每行加上新缺的目录（现在 6 页 ''' + str(NKD) + r''' 处），补完 ''' + S2G + r'''（m37 的 3b 节）。**B2 m37 自己的「复现」漏了三个目录**（¤k086-regen.sh¤ 带的 m29、m30、m32 的生成脚本还要读 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run）：补在「复现」一节和两份脚本的头注释里。**B3「第一遍误报 4 页」不对**（五处）：改成「13 页 73 处；整页误报的只有 m31，另五页多报 11 处；m33 没有多报」（H-289）；提交说明 ¤msg-r45a.txt¤ 不回改。**B4** 上面那一段里的「Xvfb 0」没有出处，已改（H-290）。**B5** ACCEPTANCE 的 pytest 行：行首和「整遍跑过的」都改成 ba8a23b7 那一次，指到 m37 的 ¤premerge/pytest.txt¤（H-291）。**B6**「13 个目录」补上 m36 里那半句（带清单的一共 48 个，其余由 ¤evidence_checksums_test.py¤ 管）。**B7 K-054 的状态过时**：第 38 轮 ¤c246752e¤ 起 fresh-boot 的 A4.1 在停引擎之前等 worker 接的第一件委派做完，KNOWN-ISSUES 和 PLAN 两处都补上这一句（整个 home 安静这一件仍没做）。**B8 版本行的提交号停在 b9d13f2a**：ACCEPTANCE 表头加一句说明，等 PR #80 合并之后换成这一阶段的最后一个合并提交。**B9** m37 的表里两份 ¤mk25.py¤ 带上页目录；PLAN 的「主工作区快进」目标和 K-055 的数改准；¤mk30.py¤、¤mk32.py¤、¤mk33.py¤、¤mk34.py¤ 只比对而不一致的时候退出码是 0，改成 1——实证是给每页的 README 临时加一行再只比对，改之前四份 rc=0、改之后四份 rc=1（m37 的 ¤tdd/exit-before.out¤、¤tdd/exit-after.out¤）。''')
Q4 = B(r'''**阶段报告和交接（manager 任务 D，manager-r46d）。** 在只读检出 ba8a23b7 上写成 ¤work/p10-product-polish/STAGE-REPORT-2026-12-12.md¤（原稿 207 行）和新的 ¤work/HANDOFF.md¤（原稿 151 行，替换 2026-11-18 那一版）。结论：三条完成标准都只是部分达标——好用只有 Linux 这一半、只有子代理照文档走过；稳：最近六次合并后回测通过、崩溃恢复要点两下、Windows 没实走；拿得出手最接近：自动版演示 3 遍多次通过、人工版没在真桌面上排练、六份文档都是草稿。要用户拍板的 11 条在报告第 7 节。作者核对：抽了 35 处行号引用和一批数（已知缺陷 17、20、48 条，证据目录 51、48、48，测试文件数，goal 编号，PLAN 各行号），内容都对得上；它写错一处（§3.2「其余 35 个由文档守卫管」，实为 51 个目录里 48 个带清单、3 个是清点报告），已改准；它标「未核实」的四件（483 passed、42 passed、PR #80 开着、goal 在第 13 轮）作者有实证，已补进两份文件（两份文件的开头各有一段「作者的更正」；现在 ''' + str(SL) + r''' 行和 ''' + str(HL2) + r''' 行）。它读文件发现的四处不一致，这个提交改了：¤work/LEARNINGS.md¤ 里 2026-11 快照带进来的合并冲突标记（去掉三行标记和一条重复的要点，保留「T32b 返修」那一节）；PLAN 基座行的「M1 正在切换」和文档表的「第 38 轮 83 条」；ACCEPTANCE 里引的 ¤classroom/START-HERE.md¤ 加一句（那个文件在 PR #29 里，没并主线；证据页里的三处引用是历史记录，不动）。''')
for p in (Q1, Q2, Q3, Q4):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 45 轮第二笔")
if Q1 in log:
    note("已有", "work/LOG.md 第 45 轮加四段")
    for p in (Q2, Q3, Q4):
        assert NL + p + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [Q1, Q2, Q3, Q4], "work/LOG.md 第 45 轮加四段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
hl = fwd(hl, [("m29、m30、m31、m33 四页被报成缺目录（第一遍报出 13 页，4 页是误报）", "m31 整页被报成缺目录，m26、m27、m28、m29、m30 另多报了几处（第一遍报出 13 页 73 处，比最终版多 15 处；这一格原来写「四页被报成缺目录（…4 页是误报）」，只读审查 review46-1 的 B3 更正，见 H-289）")], "幻觉日志 H-286：误报的页数改准", HP)
hl = fwd(hl, [("多报四页，没有改坏东西。", "多报 15 处、分布在 6 页，没有改坏东西。")], "幻觉日志 H-286：影响那一格", HP)
def row(n, when, kind, what, why, how, fixed, where): return "| H-%s | %s | %s | %s | %s | %s | %s | %s |" % (n, when, kind, what, why, how, fixed, where)
WR = "第 45 轮只读审查 review46-1 指出"
ROWS = [
    row("289", WR + "（B3）", "事实记错", "「守卫第一遍误报 4 页」没数：入库的第一遍输出自己列的 13 页和最终版的 12 页只差 m31 一页，整页误报的只有 m31；m26、m27、m28、m29、m30 另多报了 11 处，m33 根本没有多报。五处（m37 的 README、测试的说明和注释、幻觉日志 H-286、work/LOG.md 第 45 轮）都写成了四页", "改准查法之后只看了「现在还缺哪些页」，没有把第一遍的输出和最终版逐页比一遍；13 − 4 = 9 和同一句里的「一共 12 页」对不上也没发现", "只读审查把第一版的查法复原、逐页数出来", "五处都改成「13 页 73 处；整页误报的只有 m31，另五页多报 11 处；m33 没有多报」；提交说明不回改，LOG 里带一句", "work/p10-product-polish/evidence/m37-stage-close-2026-12-12/reviews/review46-1.md 的 B3、同目录的 reviews/first_version_probe.py"),
    row("290", WR + "（B4）", "事实记错", "LOG 第 45 轮「合并后的回测 PASS」那一段写了「检出干净、Xvfb 0」，可这一遍的回测驱动不数 Xvfb，那半句是写死在文档脚本里的，哪份输出里都没有", "把「回测收尾都看一眼 Xvfb」当成了这一遍也做过的事，没有回到输出文件里找依据", "只读审查 grep 了 m37 全目录和回测的原件", "删掉那半句；驱动不数的读数不写进日志，要写就把数的那一行加进驱动、留输出", "work/LOG.md 第 45 轮；work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/post-merge-79.sh"),
    row("291", WR + "（B5）", "事实记错", "ACCEPTANCE 的 pytest 那一行先写了「483 条全过」，那时树里只有 f86ad56a 上 478 passed 和第一遍的 1 failed、482 passed；483 全过的那一遍在提交之后才跑（18:53 收，提交是 18:48），也没有哪份文档点到它", "为了让核对这一行的守卫变绿，把「收集到 483 条」写成了「483 条全过」，读数先于证据", "只读审查对了提交时刻和输出文件的时刻", "行首和「整遍跑过的」改成 ba8a23b7 那一次的读数，指到 m37 的 premerge/pytest.txt；以后守卫要的数先有输出文件再写", "docs/product/ACCEPTANCE.md 第 3 节的 pytest 行；work/p10-product-polish/evidence/m37-stage-close-2026-12-12/premerge/pytest.txt"),
    row("292", WR + "（B1、B2）", "判据写错", "K-086 的守卫第一版只认四类名字的脚本，说明里却写「README 不叫人重跑 accept-run.sh」——m23、m25 的「复现」第一条命令就是它，它把 /tmp 下叫 bot-demo-047 的目录写死；落成这条守卫的 m37 自己也漏了 k086-regen.sh 带的三份生成脚本要读的三个目录，守卫照样绿", "范围是照「重出这一页的脚本」想的，没有回头读各页「复现」一节实际叫人跑什么；守卫的说明写在了查法的前面", "只读审查用 bwrap 把目录挡成空的实测，并自己写了探针", "范围放宽成「复现」一节的命令行点到的脚本也查；四页补齐、六页的表各加上新缺的目录；传递依赖不追，写进测试的说明和 m37 的「没做的」", "scripts/tests/evidence_readme_sources_test.py；work/p10-product-polish/evidence/m37-stage-close-2026-12-12 的 3b 节"),
    row("293", "第 45 轮第二个提交自己查出（实证跑出来才发现）", "工具误用", "给四份生成脚本改退出码的补丁脚本，把「没找到要改的那一段」的脚本判成「已经改过」：mk33.py、mk34.py 的收尾多一行 os.makedirs，锚点对不上，第一遍没有改到，脚本却报「已经改过」", "幂等判断只看了「现在和改完之后不一样」，没有同时要求「新句子已经在文件里」", "补丁之后逐个跑实证：两份在 README 多一行的时候还是 rc=0，才发现没改到", "幂等判断改成认新句子；两份用对锚点重打；实证重跑，四份都是改之后 rc=1", "work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/patch-mk-exit.py、patch-mk-exit-b.py；同目录的 tdd/exit-after.out"),
    row("294", "第 45 轮第二个提交自己查出（当场）", "工具误用", "在 JS 的模板字符串里又写了 bash 的 for 循环变量（美元符号加左花括号），程序在求值那一步抛 ReferenceError，命令没有跑（H-279、H-287 同一个错，这是第三次）；把 Python 源码写进 JS 的普通字符串时转义写错，生成的测试文件在收集那一步就语法错", "写长命令时又回到了「在 JS 字符串里拼 bash、Python 源码」的写法", "ReferenceError、pytest 收集时报 SyntaxError，都是当场", "取行号改用 awk 的 NR；Python 源码一律用 String.raw 写进文件再跑，生成的文件先过 ast.parse 和 pytest 收集", "scripts/tests/evidence_readme_sources_test.py 的头两份补丁（m37 的 patches/patch-test2.py、patch-test2b.py）"),
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:12]
hl = insert_after(hl, "| H-288 |", ROWS, "幻觉日志加 H-289 到 H-294")
hl = bump(hl, "事实记错", (66,), 69)
hl = bump(hl, "判据写错", (92,), 93)
hl = bump(hl, "工具误用", (95,), 97)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
hl = swap(hl, HP, VK, fix(vl, [("第 45 轮落成 K-086 的时候三条；", "第 45 轮落成 K-086 的时候三条，只读审查 review46-1 之后四条、第二个提交里自己又查出两条；")], "版本行里的枚举"), "幻觉日志版本行（枚举加两条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 295)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
plan = fwd(plan, [("缺的 47 处记在测试的 " + T("KNOWN_GAPS") + " 表里（表和树逐项一样才过）。证据 m37。归我们。", "缺的 47 处记在测试的 " + T("KNOWN_GAPS") + " 表里（表和树逐项一样才过）；第二个提交按只读审查（review46-1 的 B1）把范围放宽——「复现」一节点到的脚本也查，表里六页 " + str(NKD) + " 处。证据 m37。归我们。")], "PLAN 的 K-086 一行：范围放宽", PP)
plan = fwd(plan, [("阶段收尾——只读审查整段分支、manager（任务 D）写阶段报告并更新 " + T("work/HANDOFF.md") + "（PR #80）。归我们。", "阶段收尾——只读审查整段分支（review46-1：通过，九条不阻塞都已处置）、manager（任务 D）写阶段报告并更新 " + T("work/HANDOFF.md") + "（都在第二个提交里；证据 m37；只差合并和合并后的回测，PR #80）。归我们。")], "PLAN 的第 45 轮一行", PP)
plan = fwd(plan, [("；M1 正在切换 |", "；M1 的技术项大多已打勾，出口里的独立审查那一项还没勾（第 6 节） |")], "PLAN 基座行：「M1 正在切换」改准", PP)
plan = fwd(plan, [("和 K-084（第六次复核之后记，文档守卫的范围测试没钉住「真的被查」，没修），随每轮更新） |", "和 K-084（第六次复核之后记，文档守卫的范围测试没钉住「真的被查」，没修）；第 43 到 45 轮 85 条（最大编号是 K-086：K-085 第 40 轮修掉，K-086 第 45 轮落成文档守卫、第二个提交把范围放宽），随每轮更新） |")], "PLAN 文档表：已知缺陷的条数", PP)
plan = fwd(plan, [("- [ ] 主工作区快进到 " + T("f095e31f") + "（PR #78 合并之后，之前的目标是 " + T("4eedec91") + "；", "- [ ] 主工作区快进到 PR #80 的合并提交（主线现在是 " + T("f86ad56a") + "；这一行原先的目标是 " + T("f095e31f") + "，PR #78 合并之后，再之前是 " + T("4eedec91") + "；")], "PLAN：「主工作区快进」的目标", PP)
plan = fwd(plan, [("跑要求 worker 空闲的判据之前先安顿 home（" + T("settle-home.sh") + "）。", "跑要求 worker 空闲的判据之前先安顿 home（" + T("settle-home.sh") + "）；第 38 轮起（" + T("c246752e") + "）" + T("fresh-boot.sh") + " 的 A4.1 在停引擎之前先等 worker 接的第一件委派做完（最多 120 秒）；「整个 home 安静」这一件仍没做（只读审查 review46-1 的 B7 指出这一行没跟上）。")], "PLAN 的 K-054 一行", PP)
plan = fwd(plan, [("清掉 " + T("scripts/") + " 和 p10 各证据目录里剩下的 22 行（20 个文件；第 32 轮多了 " + T("m17…/accept-run.sh") + "、" + T("m17…/rerun12.sh") + " 两行）写死的开发机路径", "清掉 " + T("scripts/") + " 和 p10 各证据目录里写死的开发机路径（第 39 轮按同一数法 61 行、59 个文件；第 45 轮只读审查数的是 64 行、61 个文件，连 patches/ 一起）")], "PLAN 的 K-055 一行：数改准", PP)
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
acc = fwd(acc, [("483 条全过（最后一次整遍全过的是 " + T("f86ad56a") + "，见下；", "483 条全过（最后一次整遍全过的是 " + T(C1) + "（PR #80 的第一个提交，合并之前的预跑），见下；主线上带着这 483 条的整遍等 PR #80 合并之后跑，读数记在那一次的文档更新里；")], "ACCEPTANCE 的 pytest 行：最后一次是 ba8a23b7", AP)
acc = fwd(acc, [("整遍跑过的十四次是：" + T("f86ad56a") + "（PR #79 的合并提交，在它的干净检出上；树和 " + T("c9d647ec") + " 的相同）：", "整遍跑过的十五次是：" + T(C1) + "（PR #80 的第一个提交，在它的干净检出上；合并之前的预跑）：" + T(PYL2) + "（" + T(M37 + "premerge/pytest.txt") + "）；" + T("f86ad56a") + "（PR #79 的合并提交，在它的干净检出上；树和 " + T("c9d647ec") + " 的相同）：")], "ACCEPTANCE 的 pytest 行：整遍跑过的加 ba8a23b7 那一次", AP)
acc = fwd(acc, [("提交 **b9d13f2a**（本表建立时；之后每次合并的回测记在 work/LOG.md）。", "提交 **b9d13f2a**（本表建立时；之后每次合并的回测记在 work/LOG.md。2026-12-12 说明：表里每一行各自的提交号写在证据列里，最近一次整遍全过的提交见第 3 节 pytest 那一行；这里的提交号在阶段收尾时换成这一阶段的最后一个合并提交，要等 PR #80 合并）。")], "ACCEPTANCE 表头：提交号加一句说明", AP)
acc = fwd(acc, [("第 2 节的操作在图形界面里走，三次", "第 2 节的操作在图形界面里走（那个文件在 PR #29 里，还没并进主线），三次")], "ACCEPTANCE：START-HERE 加一句", AP)
out[AP] = acc

# ---------------- KNOWN-ISSUES
ki = out[KI]
ki = fwd(ki, [("这件事没做。第 32 轮在清单第 10 步又撞上一次", "这件事没做（第 38 轮 " + T("c246752e") + " 起 A4.1 在停引擎之前先等 worker 接的第一件委派做完，最多 120 秒；「整个 home 安静」仍靠 " + T("settle-home.sh") + "）。第 32 轮在清单第 10 步又撞上一次")], "KNOWN-ISSUES：K-054 的状态补一句", KI)
ki = fwd(ki, [("缺的 47 处记在测试的 " + T("KNOWN_GAPS") + " 表里（表和树逐项一样才过）——" + T("work/p10-product-polish/evidence/m37-stage-close-2026-12-12/") + " |", "缺的 47 处记在测试的 " + T("KNOWN_GAPS") + " 表里（表和树逐项一样才过）；第二个提交按只读审查（review46-1 的 B1）把范围放宽——「复现」一节点到的脚本也查，表里六页 " + str(NKD) + " 处——" + T("work/p10-product-polish/evidence/m37-stage-close-2026-12-12/") + " |")], "KNOWN-ISSUES：K-086 留档行补范围", KI)
out[KI] = ki

# ---------------- RELEASE-NOTES
rn = out[RP]
rn = fwd(rn, [("README 的「复现」一节必须写到——照「复现」做的人不会再卡在没写的目录上；六个旧证据页的「复现」因此补齐（m20、m29、m30、m32、m33、m34），m23 到 m28 的原件已经清掉、补不了，如实记在测试的表里。", "README 的「复现」一节必须写到（PR #80 的第二个提交按只读审查放宽：README「复现」的命令行点到的脚本也查）——四类名字的脚本和「复现」里点到的脚本（带目录前缀的、只写文件名的都算）读的目录都有守卫管，脚本调到的别的脚本读什么不追、各页 README 自己写一句；十个旧证据页的「复现」因此补齐（m7-verdict、m8、m20、m22、m29、m30、m32、m33、m34、m35），m23 到 m28 的原件已经清掉、补不了，如实记在测试的表里（53 处）。")], "更新说明：守卫范围的说法改准", RP)
rn = fwd(rn, [("m1 到 m36 13 个目录的清单 rc=0（证据 " + T("m37-stage-close-2026-12-12") + "）", "m1 到 m36 里 13 个目录的清单 rc=0（名单沿用上一页；带清单的证据目录一共 48 个，其余由 " + T("evidence_checksums_test.py") + " 管；证据 " + T("m37-stage-close-2026-12-12") + "）")], "更新说明：清单那一处补半句", RP)
OLDH = "## 2026-12-12 · PR #79（第 44 轮第一笔：证据 m36、两次审查的处置）合并后的回测；K-086 落成文档守卫（第 45 轮，PR #80）"
NEWH = "## 2026-12-12 · PR #80 的第二个提交：整段只读审查的处置、阶段报告和交接（第 45 轮）"
SEC = NL.join([NEWH, "",
    "- **对你的影响**：没有变化。这一笔只动证据、文档、测试，和 " + T("work/LEARNINGS.md") + " 里 2026-11 带进来的合并冲突标记：产品代码、安装器、教程、插件都没动。",
    "- **改了什么**：① 文档守卫（K-086）的范围放宽——README「复现」的命令行点到的脚本也查，十个旧证据页的「复现」补齐（见下一节的说法）；② 四份证据页的生成脚本只比对而不一致的时候退出码改成 1；③ 阶段报告 " + T("work/p10-product-polish/STAGE-REPORT-2026-12-12.md") + "（三条完成标准都只是部分达标；要你拍板的 11 条在第 7 节）和新的 " + T("work/HANDOFF.md") + "；④ 文档里没跟上的几处改准（ACCEPTANCE 的 pytest 行、K-054 的状态、PLAN 的三行）。",
    "- **怎么确认的**：守卫 " + T(S2G) + "；m35 重出之后只比对一样；" + T("k086-regen.sh") + " PASS；四份生成脚本的退出码有实证（README 多一行之后 rc=1，还原之后 rc=0）。证据 " + T("m37-stage-close-2026-12-12") + " 的 3b 节。",
    "- **还没做的**：PR #80 的合并和合并后的回测（读数并进合并之后的那一次文档更新）；m23 到 m28 六页的 README 仍缺（原件清掉了）；要你拍板的 11 条等答复。",
    "", ""])
if rn.startswith(NEWH):
    note("已有", "更新说明顶部加一节（第二个提交）")
    assert rn.startswith(SEC), "已经有了，但和这一版不一样"
else:
    assert rn.startswith(OLDH), rn[:40]
    rn = SEC + rn; note("新加", "更新说明顶部加一节（第二个提交）")
out[RP] = rn

for p, s in out.items():
    o = rd(p)
    print("%s %+d 行；内容%s" % (p, s.count(NL) - o.count(NL), "变了" if s != o else "没变"))
    assert not re.search("@@[A-Z_0-9]+@@", s), p
    if WRITE:
        io.open(R + "/" + p, "w", encoding="utf-8").write(s)
for st, what in EDITS:
    print("  %s  %s" % (st, what))
print("%s %d 个文件；已改 %d、新加 %d、已有 %d" % ("已写" if WRITE else "干跑", len(out),
      sum(1 for s, _ in EDITS if s == "已改"), sum(1 for s, _ in EDITS if s == "新加"), sum(1 for s, _ in EDITS if s == "已有")))
