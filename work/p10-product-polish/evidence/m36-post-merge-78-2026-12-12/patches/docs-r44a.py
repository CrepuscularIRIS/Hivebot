#!/usr/bin/env python3
"""第 44 轮第一笔：PR #78 的合并记录和合并后的回测（证据 m36）——
work/LOG.md 加第 44 轮一节（入库、合并和回测、这一笔里作者白跑的四次）；PLAN 加第 44 轮一行、「主工作区快进」的目标改成 f095e31f；
ACCEPTANCE 的 pytest 一行加上合并提交上的 478 passed、§4 加 m36 一行；更新说明加 PR #78 一节；
幻觉日志新记 H-273 到 H-276（都是工具误用）。
要改的行从 SA（f095e31f，PR #78 的合并提交）里取；m36 要先重出。
用法：docs-r44a.py <检出> [--write] [--strict-first]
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
SA = "f095e31f"      # 要改的行从它里面取（PR #78 的合并提交）
# ---------------- 这一笔自己的常量和读数（第 44 轮第一笔：PR #78 的合并记录和合并后的回测）
MC, SH, PM = "f095e31f", "f04799d8", "4eedec91"
M36 = "work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/"
DIRS["m36"] = M36
def m36(p): return io.open(R + "/" + M36 + p, encoding="utf-8").read()
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
PYS = [l for l in m36("pytest.txt").split(NL) if re.match(r"^\d+ (passed|failed)", l)][-1]
MCS = [l for l in m36("model-check.txt").split(NL) if "pass=" in l][-1]
GSUM = [l for l in m36("doc-guards.txt").split(NL) if " passed" in l][-1]
assert PYS.startswith("478 passed, 11 subtests passed in ") and MCS.replace(" ", "") == "pass=15fail=0" and GSUM.startswith("37 passed"), (PYS, MCS, GSUM)
DRV = m36("driver.out"); assert DRV.rstrip(NL).endswith(NL + "POST-MERGE RESULT: PASS" + NL + "driver rc=0") and "12 个目录 rc=0" in DRV and "改了的文件数：0" in DRV, DRV[-80:]
T0 = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载", m36("pytest.txt")).group(1)[-8:]
T1 = re.search(r"检出是否干净：\[\] 负载 [\d. ]+ (\d\d:\d\d:\d\d)", DRV).group(1)
assert T0 < T1 and T1 == "16:47:34", (T0, T1)
assert "## 3. 验收清单没有重跑的依据" in m36("README.md") and T("patches/mk36.py") in m36("README.md"), "m36 要先重出"

# ---------------- work/LOG.md
log = out[LP]
H44 = "## 2026-12-12 第 44 轮：PR #78 的合并记录和合并后的回测（PR #79；证据 m36）"
P1 = B(r'''**入库（作者，第 44 轮第一笔）。** m36 收三样：PR #78 的合并记录（¤merge.txt¤，¤mk36.py¤ 用 git 和 gh pr view 的输出生成；合并那一下的输出这一次留了文件，¤pr-merge.txt¤）；合并后回测的输出（¤pytest.txt¤、¤model-check.txt¤、¤doc-guards.txt¤、¤verify.txt¤、¤sums.txt¤；驱动 ¤post-merge-78.sh¤ 是 m35 收尾之后写的，原样入库）；这一笔自己的四个脚本（¤build-50.sh¤、¤docs-r44a.py¤、¤verify-r40.sh¤、¤msg-r44a.txt¤）。''')
P2 = (B(r'''**合并和回测。** PR #78（第 43 轮收尾：证据 m35、只读审查 review44-1 和复查 review44-2 的处置；三个提交 ¤e7bf9ef2¤、¤b21575cf¤、¤f04799d8¤）16:43:28 合并，合并提交 ¤f095e31f¤（父提交 ¤4eedec91¤ 和 ¤f04799d8¤，树和 ¤f04799d8¤ 的相同）。合并之后在它的干净检出上（游离检出 /tmp/bot-wt/r42pm78，''') + T0 + B(r''' 起跑、''') + T1 + B(r''' 收）：全量 ¤''') + PYS + B(r'''¤，rc=0；model_check pass=15 fail=0；三个文档守卫 ¤''') + GSUM + B(r'''¤；m35 入库的核对脚本 ¤verify-r39.sh¤ PASS（docs-r43e、r43f、r43g 三个文档脚本重放之后六个文档逐字节相同；m35 重出 197 行 54 个文件一样；树外原件的核对 PASS）；m1 到 m35 十二个证据目录的清单都是 rc=0；POST-MERGE RESULT: PASS。入库的验收清单没有重跑：¤scripts/¤、¤app/¤ 相对 ¤4eedec91¤ 没有改动，清单和判据脚本所在的目录改了的文件数是 0（驱动自己算的）；清单在 ¤4eedec91¤ 上跑过两遍，都是 14 步一致（m35）。'''))
P3 = B(r'''**这一笔里作者白跑的四次（都没有改坏东西；幻觉日志 H-273 到 H-276）。** (1) 16:35 调 edit 工具时把参数名 new_string 写成了 newString，工具报 invalid arguments，那一段程序第一句就失败、后面的三个写文件都没执行，重发。(2) 16:42 把一条带双引号的 bash 命令放在 JS 的双引号字符串里，整段程序没有解析（Expected ',', got 'ident'），什么都没执行；这是 H-265 那一类第四次，改成 String.raw 模板重发。(3) docs-r43g.py 的正文漏了收尾的输出那一段，build-49 第一遍在 docs-r43g 那一步之后停了：那个脚本什么都不打印、退出码却是 0，文档也没有写；入库脚本走过两行才在复制 strict-g.txt 那里停（留下一个 0 字节的文件）；补上那一段、删掉空文件之后重跑通过。(4) 第一次在干净检出上跑 verify-r39.sh 时输出目录还没建就重定向，bash 报 No such file or directory，核对脚本根本没起跑（rc=1 是重定向失败的）；建了目录重跑 rc=0。''')
for p in (P1, P2, P3):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 44 轮新加的三段")
if H44 in log:
    note("已有", "work/LOG.md 加第 44 轮一节")
    for p in (H44, P1, P2, P3): assert NL + p + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [H44, P1, P2, P3], "work/LOG.md 加第 44 轮一节")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
ROWS = [
r'''| H-273 | 第 43 轮收尾、写 PR #78 第三个提交的文档脚本时自己记下 | 工具误用 | 调 edit 工具时把参数名 new_string 写成了 newString（那一段程序里后面还有三个写文件的调用），工具报 ToolCallError: invalid arguments: missing required property "new_string" | 凭印象写参数名，没有对照工具的说明 | 当场报错 | 那一段程序第一句就失败，后面的写文件都没执行，没有改坏任何东西，白跑一次。纠正：重发时改成 new_string；以后工具报 invalid arguments 就对着说明核参数名 | work/LOG.md 第 44 轮「白跑的四次」 |''',
r'''| H-274 | 第 44 轮第一笔、合并 PR #78 时自己记下 | 工具误用 | 把一条带双引号的 bash 命令直接放在 JS 的双引号字符串里送出去（gh pr merge 那一段），整段程序没有解析：Expected ',', got 'ident' | 和 H-265 是同一类（这是第四次）：带引号、带反斜杠的命令没有先放进 String.raw 模板 | 当场报错 | 什么都没执行，没有合并、没有改坏东西，白跑一次。纠正：改成 String.raw 模板重发；之后 bash 命令一律这样送 | work/LOG.md 第 44 轮「白跑的四次」 |''',
r'''| H-275 | 第 44 轮第一笔、写 docs-r43g.py 时入库脚本拦下 | 工具误用 | 照上一笔的文档脚本抄的时候漏了收尾的输出那一段：脚本跑到最后什么都不打印、退出码却是 0，文档也没有写；入库脚本在它之后的两行没发现，走到复制 strict-g.txt 才停（留下一个 0 字节的文件） | 抄模板只抄了改文档的部分，没有整份对着上一笔核一遍 | build-49 第一遍 rc=1 | 白跑一遍入库脚本的前半段，没有提交、没有改坏东西。纠正：补上那一段、删掉空的 strict-g.txt 之后重跑；入库的核对脚本里严跑、干跑各有一行期望，汇总行不对就过不了 | work/LOG.md 第 44 轮「白跑的四次」 |''',
r'''| H-276 | 第 44 轮第一笔、提交 f04799d8 之后自己记下 | 工具误用 | 在干净检出上跑 verify-r39.sh 时，输出目录还没建就把驱动的输出重定向进去：bash 报 No such file or directory，核对脚本根本没起跑，rc=1 是重定向失败的 | 命令一行里把「建目录」放在了重定向之后 | 当场看到 bash 的报错 | 白跑一次，没有改坏东西。纠正：先建目录再跑，rc=0；以后带输出目录的命令先建目录 | work/LOG.md 第 44 轮「白跑的四次」 |''',
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:10]
hl = insert_after(hl, "| H-272 |", ROWS, "幻觉日志加 H-273 到 H-276")
hl = bump(hl, "工具误用", (85,), 89)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "PR #78 只读审查之后三条，复查之后两条；第 15 轮" in vl, vl[-60:]
hl = swap(hl, HP, VK, fix(vl, [("复查之后两条；第 15 轮", "复查之后两条，PR #78 第三个提交前后自己又查出四条；第 15 轮")], "版本行里的枚举"), "幻觉日志版本行（枚举加一条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 277)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
OLDM = line_at(SA, PP, "- [ ] 主工作区快进到 ")
assert OLDM.startswith("- [ ] 主工作区快进到 " + T(PM) + "（PR #77 合并之后，之前的目标是 " + T("80aeb909") + "；") and OLDM.endswith("不动它们）。归我们。"), OLDM[:80]
NEWM = fix(OLDM, [("- [ ] 主工作区快进到 " + T(PM) + "（PR #77 合并之后，之前的目标是 " + T("80aeb909") + "；", "- [ ] 主工作区快进到 " + T(MC) + "（PR #78 合并之后，之前的目标是 " + T(PM) + "；")], "PLAN「主工作区快进」的目标")
plan = fwd(plan, [(OLDM, NEWM)], "PLAN「主工作区快进」的目标改成 f095e31f", PP)
ROW44 = "- [ ] 第 44 轮：PR #78 的合并记录、合并后的回测（证据 m36）。归我们。"
plan = insert_after(plan, "- [x] 第 43 轮（收尾）：", [ROW44], "PLAN 加第 44 轮一行")
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
KP = "| " + T("python3 -m pytest -q scripts/tests") + " |"
old = line_at(SA, AP, KP)
o1 = "478 条全过（最后一次整遍全过的是 " + T(PM) + "，见下；"
o2 = "整遍跑过的十二次是：" + T(PM) + "（PR #77 的合并提交，在它的干净检出上；树和 " + T("63eea6ba") + " 的相同）："
n1 = "478 条全过（最后一次整遍全过的是 " + T(MC) + "，见下；"
n2 = "整遍跑过的十三次是：" + T(MC) + "（PR #78 的合并提交，在它的干净检出上；树和 " + T(SH) + " 的相同）：" + T(PYS) + "（" + T(M36 + "pytest.txt") + "）；" + T(PM) + "（PR #77 的合并提交，在它的干净检出上；树和 " + T("63eea6ba") + " 的相同）："
NEWP = fix(old, [(o1, n1), (o2, n2)], "ACCEPTANCE pytest 一行")
assert NEWP.count(" | ") == old.count(" | ") and NEWP.count(BT) % 2 == 0
acc = fwd(acc, [(old, NEWP)], "ACCEPTANCE pytest 一行加上合并提交上的 478 passed", AP)
ROW36 = "| " + T("m36-post-merge-78-2026-12-12") + " | PR #78 合并后的回测（在合并提交的干净检出上；全量、model_check、三个文档守卫、m35 的核对脚本、m1 到 m35 的清单）；入库的验收清单没有重跑（代码、判据脚本相对 4eedec91 零改动） | 0.4.7（repo " + MC + "） |"
assert ROW36.count(" | ") == 2 and ROW36.endswith(" |")
acc = insert_after(acc, "| " + T("m35-post-merge-77-2026-12-12") + " |", [ROW36], "ACCEPTANCE §4 加 m36 一行")
out[AP] = acc

# ---------------- 更新说明
rn = out[RP]
TITLE = "## 2026-12-12 · PR #78（第 43 轮收尾：证据 m35、只读审查和复查的处置）合并后的回测"
if TITLE in rn:
    note("已有", "更新说明 PR #78 一节")
else:
    ls = rn.split(NL)
    i = [k for k, l in enumerate(ls) if l.startswith("## ")]
    assert i, "更新说明里没有二级标题"
    block = [TITLE, "",
             "- **对你的影响**：没有变化。产品代码、安装器、教程、插件都没动；这一笔只动证据和文档。",
             B("- **改了什么**：PR #78 合并进主线（合并提交 ¤" + MC + "¤）：证据页 m35（PR #77 合并后的回测和验收清单在合并提交上的整遍重跑）、只读审查 review44-1 和复查 review44-2 的结论与处置、幻觉日志 H-265 到 H-272 的更正和新增。"),
             B("- **怎么确认的**：在合并提交的干净检出上全量 ¤" + PYS + "¤、model_check pass=15 fail=0、三个文档守卫 ¤" + GSUM + "¤、m35 入库的核对脚本 PASS、m1 到 m35 十二个证据目录的清单都是 rc=0（¤" + M36 + "¤）。"),
             B("- **没做的**：入库的验收清单没有在合并提交上重跑（PR #78 没动代码、判据脚本和清单；上一次整遍跑是 PR #77 合并之后在 ¤4eedec91¤ 上的两遍，见 m35）；演示 3 遍、20 单元这一轮也没有重跑（见下面 PR #77 那一节）；主工作区还没有快进；PR #29（Windows 11 真机实测的交付）要不要并主线，等用户答复。"), ""]
    for l in block: even_bold(l, "更新说明 PR #78 一节")
    ls[i[0]:i[0]] = block
    rn = NL.join(ls)
    note("新加", "更新说明 PR #78 一节")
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
