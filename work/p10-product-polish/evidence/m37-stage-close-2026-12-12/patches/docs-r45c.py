#!/usr/bin/env python3
"""第 45 轮第三个提交（PR #80）：复查 review46-2 十条不阻塞的处置——C1 没有清单的三个目录、C2 m37 的算式、C3 测试说明里的占位、
C4 ACCEPTANCE 表头、C5 PLAN 的 K-086 行、C6 K-055 的数、C7 裸名字点到的脚本、C8 m37 的拼错、C9「三条」、C10 行号引用；T28b 回执的冲突标记；
LOG 第 45 轮加复查一段；幻觉日志新记 H-295 到 H-299。
要改的行从 SA（0a080610，PR #80 的第二个提交）里取；读数从 m37 里的文件读。
用法：docs-r45c.py <检出> [--write] [--strict-first]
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
SA = "0a080610"      # 要改的行从它里面取（PR #80 的第二个提交）
# ---------------- 这一笔自己的常量和读数（第 45 轮第三个提交：复查 review46-2 的处置）
def sh(*a): return subprocess.check_output(["git", "-C", R] + list(a)).decode("utf-8").strip()
M37 = "work/p10-product-polish/evidence/m37-stage-close-2026-12-12/"
DIRS["m37"] = M37
TESTF = "scripts/tests/evidence_readme_sources_test.py"
SRP, HP2, T28 = "work/p10-product-polish/STAGE-REPORT-2026-12-12.md", "work/HANDOFF.md", "work/tickets/receipts/T28b.md"
def m37f(rel): return rd(M37 + rel)
for p in (LP, PP, AP, RP, HP, KI, SRP, HP2, T28):
    out[p] = rd(p)
import hashlib, importlib.util
RV2 = m37f("reviews/review46-2.md").rstrip(NL).split(NL); assert len(RV2) == 86 and RV2[0] == "通过；阻塞 0 条、不阻塞 10 条。" and "## 二、不阻塞（10 条）" in NL.join(RV2) and all(("C%d" % i) in NL.join(RV2) for i in range(1, 11)), (len(RV2), RV2[0])
RS2 = hashlib.sha256(open(R + "/" + M37 + "reviews/review46-2.md", "rb").read()).hexdigest()[:16]; assert RS2 == "929c7e07449a7199", RS2
S3R = m37f("tdd/scope3-red-on-0a080610.out").rstrip(NL).split(NL)[-1]; assert S3R == "1 failed, 4 passed in 0.29s" and "'m37-stage-close-2026-12-12'" in m37f("tdd/scope3-red-on-0a080610.out"), S3R
S3G = m37f("tdd/scope3-green.out").rstrip(NL).split(NL)[-1]; assert S3G.startswith("5 passed in "), S3G
spec = importlib.util.spec_from_file_location("k086t", R + "/" + TESTF); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
NKD = sum(len(v["dirs"]) for v in mod.KNOWN_GAPS.values()); NPAGES = len([p for p in mod.pages_with_scripts(mod.EVIDENCE) if int(p.name[1:p.name.index("-")]) <= 37])
assert (len(mod.KNOWN_GAPS), NKD, NPAGES) == (6, 53, 34) and "BARE = re.compile" in rd(TESTF) and "__SCOPE2__" not in rd(TESTF), (len(mod.KNOWN_GAPS), NKD, NPAGES)
NOM = sorted(d for d in os.listdir(R + "/work/p10-product-polish/evidence") if os.path.isdir(R + "/work/p10-product-polish/evidence/" + d) and not os.path.isfile(R + "/work/p10-product-polish/evidence/" + d + "/SHA256SUMS"))
assert NOM == ["base-eval-2026-12-08", "m1-permissions-2026-12-08", "product-audit-2026-12-08"], NOM      # 没有清单的三个（复查的 C1）
assert "40 个文件 = m36 32 + m35 2 + 六个文档 6" in m37f("README.md"), "m37 的 README 里那一个算式还没有改回来"

def once(s, key, old, new, what):      # 改一段里的一处；已经有了就只核对
    ls = [l for l in s.split(NL) if key in l]; assert len(ls) == 1, (what, len(ls))
    if new in ls[0]:
        assert old not in ls[0], (what, "新旧都在"); note("已有", what); return s
    assert ls[0].count(old) == 1, (what, ls[0].count(old)); note("已改", what); return s.replace(ls[0], ls[0].replace(old, new, 1))

# ---------------- work/LOG.md
log = out[LP]
log = once(log, "**阶段报告和交接（manager 任务 D，manager-r46d）。**", "3 个是清点报告", "3 个没有清单：base-eval、product-audit 两个清点报告和 m1-permissions——第二次写的时候把 product-audit-047 点成了没有清单的，复查 review46-2 的 C1 更正，H-295", "LOG 第 45 轮：没有清单的三个目录点名改准")
Q5 = B(r'''**复查（第二个提交，同一位审查者；review46-2）。** 结论 ¤work/p10-product-polish/evidence/m37-stage-close-2026-12-12/reviews/review46-2.md¤（86 行，sha256 前 16 位 ''' + RS2 + r'''）：通过；阻塞 0 条、不阻塞 10 条。九条的处置里属实八条，B1、B8、B9 第 2 条部分属实。它重做了四份生成脚本的退出码实验（干净 rc=0、README 加一行 rc=1、还原 rc=0），新守卫的 ¤gaps()¤ 是 6 页 53 处、和表逐项一样，48 个带清单的目录 rc=0，LEARNINGS 的冲突解决没有丢内容。十条不阻塞的处置（第三个提交）：**C1** 没有清单的三个目录点错了——product-audit-047 有清单，没有的是 m1-permissions；阶段报告里两处、这里一处改准（H-295）。**C2** m37 的 README 里「40 = m36 32 + m35 0 + 6」：¤mk37.py¤ 里留了一行死代码把算好的数盖成 0（H-296），删掉、重出。**C3** 测试的说明里留着占位 ¤__SCOPE2__¤（H-297），填上。**C4** ACCEPTANCE 表头「每一行各自的提交号写在证据列里」说满了，AC-3、AC-4、AC-5、AC-7、AC-9 五行没有写（H-298），改准。**C5** PLAN 的 K-086 行还留着「或者脚本对它有回退」，落成的守卫没有这一支，改准。**C6** K-055 的数：按登记的数法（带 /bot、只算脚本）重数是 70 行、67 个文件，审查者第一份报告里的 64 行、61 个文件是它数错的、作废（H-299；PLAN 照抄过那个数）。**C7** 守卫只认带 ¤patches/¤、¤scripts/¤ 前缀的写法，裸名字点到的脚本不在范围：补上（¤BARE¤ 正则，文件要在这一页的这两个目录下），要查的页 34 页、表没变；第三版的测试放到第二个提交的树上跑是 ''' + S3R + r'''（红在 m37 自己的 ¤docs-r45b.py¤——它生成的幻觉日志那一行写着那个目录的全名），把那一行文字改掉之后 ''' + S3G + r'''（¤tdd/scope3-red-on-0a080610.out¤、¤tdd/scope3-green.out¤）；¤docs-r45b.py¤ 改了这一处文字，六个文档重放了一遍。**C8** m37 的 README 文本里 ¤mkm30.py¤ 的拼错（事实段里改了、文本里没改）。**C9**「和这一页有关的三条」实为四条。**C10** 阶段报告里两处行号引用被上一个提交自己的改动指歪，改成按节引用。顺带看到的：¤work/tickets/receipts/T28b.md¤ 里一段没合并干净的冲突块（第 27 到 43 行，HEAD 一侧 14 行、feat/T28b 一侧是空的；2026-11 的回执）——保留 HEAD 一侧，删三行标记（复查只看到末尾的两行，其实上面还有一行）。''')
even_bold(Q5, "work/LOG.md 第 45 轮第三笔")
if Q5 in log:
    note("已有", "work/LOG.md 第 45 轮加复查一段")
else:
    log = add_paras(log, [Q5], "work/LOG.md 第 45 轮加复查一段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
def row(n, when, kind, what, why, how, fixed, where): return "| H-%s | %s | %s | %s | %s | %s | %s | %s |" % (n, when, kind, what, why, how, fixed, where)
WR2 = "第 45 轮复查 review46-2 指出"
ROWS = [
    row("295", WR2 + "（C1）", "事实记错", "没有清单的三个证据目录点错：把 product-audit-047 写成没有清单，实际没有的是 m1-permissions-2026-12-08；阶段报告里两处、work/LOG.md 里一处", "凭印象写，没有回去数——自己前面刚数过「47 个带清单的 = 46 个 m 开头的加 product-audit-047」，那就是反证", "复查对着树里的清单数了一遍", "三处改准，点名列全；文档脚本里加一条断言（没有清单的目录就是这三个）", "work/p10-product-polish/STAGE-REPORT-2026-12-12.md §3.2；work/LOG.md 第 45 轮"),
    row("296", WR2 + "（C2）", "工具误用", "mk37.py 里留了一行死代码（算 m35 改动数的那一行写成了恒等于 0），把前面算好的数盖掉，README 里「40 = m36 32 + m35 0 + 6」这样一加就不对的算式提交了", "那一行是给另一段循环借变量名时临时写的，忘了删；README 生成之后没有回读", "复查对着 merge.txt 把数加了一遍", "删掉那一行；README 回读，算式对着 merge.txt 核；文档脚本里加一条断言", "work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/mk37.py、README.md 第 1 节"),
    row("297", WR2 + "（C3、C8、C9）", "工具误用", "测试的说明里留着占位 __SCOPE2__ 就提交了；m37 的 README 文本里把 mk30.py 拼成 mkm30.py（事实段里同一个错改了，文本里没改）；「和这一页有关的三条」实际是四条", "占位打算算完再填，漏了；同一个拼接错在两处只改了一处；数字凭印象写", "复查通读了三份文件", "填上、两处都改、数字回读；入库之前 grep 一遍占位和「拼出来的文件名」", "scripts/tests/evidence_readme_sources_test.py；m37 的 README 第 3b 节"),
    row("298", WR2 + "（C4、C5）", "事实记错", "B8、B1 第 4 点的处置说满了或没做完：ACCEPTANCE 表头写「每一行各自的提交号写在证据列里」（AC-3、AC-4、AC-5、AC-7、AC-9 五行没有写）；PLAN 的 K-086 行还留着「或者脚本对它有回退」，没改也没列进没改的", "写处置的时候按意图写，没有逐条对着树核一遍", "复查逐条对了 ACCEPTANCE 的表和 PLAN 的那一行", "两处改准", "docs/product/ACCEPTANCE.md 表头；work/p10-product-polish/PLAN.md 的 K-086 行"),
    row("299", WR2 + "（C6、C10）", "事实记错", "K-055 的数照抄审查者第一份报告的「64 行、61 个文件」，按登记的数法是 70 行、67 个文件；阶段报告里两处行号引用被那个提交自己的改动指歪", "引用别人给的数没有自己数；加了段落之后没有重新取行号", "审查者自己重数并作废了前一个数；对着改过之后的文件取行号", "数改准并写明是谁数的；指向 m37 的行号引用改成按节引用（那一页还在长）", "work/p10-product-polish/PLAN.md 的 K-055 行；阶段报告 §3.2、§7；交接 §1、§2.2、§5"),
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:12]
hl = insert_after(hl, "| H-294 |", ROWS, "幻觉日志加 H-295 到 H-299")
hl = bump(hl, "事实记错", (69,), 72)
hl = bump(hl, "工具误用", (97,), 99)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
hl = swap(hl, HP, VK, fix(vl, [("第二个提交里自己又查出两条；", "第二个提交里自己又查出两条，复查 review46-2 之后五条；")], "版本行里的枚举"), "幻觉日志版本行（枚举再加一条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 300)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
plan = fwd(plan, [("必须写到，或者脚本对它有回退（原件不在就只用树里入库的那一份）。先红后绿；", "必须写到——落成的守卫只查写没写到，脚本对原件有回退（原件不在就只用树里入库的那一份）的页也要写（复查 review46-2 的 C5）。先红后绿；")], "PLAN 的 K-086 行：和落成的守卫对上", PP)
plan = fwd(plan, [("把范围放宽——「复现」一节点到的脚本也查，表里六页 53 处。证据 m37。归我们。", "把范围放宽——「复现」里点到的脚本也查（第三个提交补上只写文件名的写法，复查 review46-2 的 C7），表里六页 53 处。证据 m37。归我们。")], "PLAN 的 K-086 行：裸名字那一条", PP)
plan = fwd(plan, [("（都在第二个提交里；证据 m37；只差合并和合并后的回测，PR #80）。归我们。", "（第二个、第三个提交里；证据 m37；只差合并和合并后的回测，PR #80）。归我们。")], "PLAN 的第 45 轮一行：第三个提交", PP)
plan = fwd(plan, [("（第 39 轮按同一数法 61 行、59 个文件；第 45 轮只读审查数的是 64 行、61 个文件，连 patches/ 一起）", "（第 39 轮在 8996cd52 上按同一数法 61 行、59 个文件；第 45 轮复查 review46-2 按同一数法重数是 70 行、67 个文件——它第一份报告里的 64 行、61 个文件数错了，作废）")], "PLAN 的 K-055 一行：数改准", PP)
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
acc = fwd(acc, [("表里每一行各自的提交号写在证据列里，", "表里多数行的提交号写在证据列里（AC-3、AC-4、AC-5、AC-7、AC-9 这五行没有写提交号，它们各引自己的证据页；复查 review46-2 的 C4），")], "ACCEPTANCE 表头：那一句说满了", AP)
out[AP] = acc

# ---------------- KNOWN-ISSUES
ki = out[KI]
ki = fwd(ki, [("把范围放宽——「复现」一节点到的脚本也查，表里六页 53 处——", "把范围放宽——「复现」里点到的脚本也查（第三个提交补上只写文件名的写法），表里六页 53 处——")], "KNOWN-ISSUES：K-086 留档行补一句", KI)
out[KI] = ki

# ---------------- RELEASE-NOTES
rn = out[RP]
rn = fwd(rn, [("README「复现」的命令行点到的脚本也查，十个旧证据页的「复现」补齐（见下一节的说法）；", "README「复现」里点到的脚本也查（带目录前缀的、只写文件名的都算），十个旧证据页的「复现」补齐（见下一节的说法）；")], "更新说明：守卫范围的说法（复查之后）", RP)
rn = fwd(rn, [("守卫 " + T("5 passed in 0.16s") + "；m35 重出之后只比对一样；", "守卫 " + T("5 passed in 0.16s") + "，复查之后补上只写文件名点到的脚本还是 " + T(S3G) + "；m35 重出之后只比对一样；")], "更新说明：第三个提交的绿", RP)
rn = fwd(rn, [("④ 文档里没跟上的几处改准（ACCEPTANCE 的 pytest 行、K-054 的状态、PLAN 的三行）。", "④ 文档里没跟上的几处改准（ACCEPTANCE 的 pytest 行、K-054 的状态、PLAN 的三行）；复查（review46-2，通过，十条不阻塞）之后第三个提交改了：没有清单的三个目录点名列全、两处行号引用、测试说明里的占位、m37 的 README 里两处错、ACCEPTANCE 表头和 PLAN 的 K-086 行里说满的两句。")], "更新说明：加复查之后的处置", RP)
out[RP] = rn

# ---------------- 阶段报告、交接、T28b 的回执
sr = out[SRP]
sr = fwd(sr, [("§3.2「其余 35 个由文档守卫管」是经理写错的（实为 51 个目录里 48 个带清单、3 个是清点报告）；", "§3.2「其余 35 个由文档守卫管」是经理写错的（实为 51 个目录里 48 个带清单、3 个没有清单）；复查 review46-2 之后又改了：没有清单的三个目录点名列全（第一次更正把 product-audit-047 点成没有清单，它有）、两处行号引用按改过之后的文件重新取；")], "阶段报告：作者的更正那一段补两句", SRP)
sr = fwd(sr, [("另 3 个（" + T("base-eval") + "、" + T("product-audit") + "、" + T("product-audit-047") + "）是清点报告、没有清单（经理原稿写「其余 35 个由文档守卫管」，作者更正）", "另 3 个没有清单：" + T("base-eval-2026-12-08") + "、" + T("product-audit-2026-12-08") + " 两个清点报告和 " + T("m1-permissions-2026-12-08") + "（经理原稿写「其余 35 个由文档守卫管」；作者更正——第一次把 product-audit-047 点成没有清单，它有，复查 review46-2 的 C1 再更正）")], "阶段报告 §3.2：没有清单的三个目录", SRP)
sr = fwd(sr, [("出处：" + T("docs-public/RELEASE-NOTES.md:6") + "、" + T(":13") + "；", "出处：" + T("docs-public/RELEASE-NOTES.md:13") + "、" + T(":20") + "；")], "阶段报告 §7：更新说明的行号", SRP)
sr = fwd(sr, [(T("tdd/green.out") + "、" + T("README.md:50-52") + " |", T("tdd/green.out") + "、" + T("README.md") + " 第 3 节「绿」那一段 |")], "阶段报告 §3.2：指向 m37 的行号改成按节", SRP)
sr = fwd(sr, [("m23 到 m28 六页的「复现」已经补不了（" + T("evidence/m37-stage-close-2026-12-12/README.md:35-48") + "）。", "m23 到 m28 六页的「复现」已经补不了（" + T("evidence/m37-stage-close-2026-12-12/README.md") + " 第 3 节「补不了的六页」的表）。")], "阶段报告 §6：指向 m37 的行号改成按节", SRP)
out[SRP] = sr
ho = out[HP2]
ho = fwd(ho, [(T("evidence/m37-stage-close-2026-12-12/README.md:7-9") + "；", T("evidence/m37-stage-close-2026-12-12/README.md") + " 第 1 节；")], "交接 §1：指向 m37 的行号改成按节", HP2)
ho = fwd(ho, [(T("patches/post-merge-79.sh:2-13") + "；" + T("evidence/m37-stage-close-2026-12-12/README.md:105") + "）。", T("patches/post-merge-79.sh:2-13") + "；" + T("evidence/m37-stage-close-2026-12-12/README.md") + " 的「复现」一节）。")], "交接 §2.2：指向 m37 的行号改成按节", HP2)
ho = fwd(ho, [("有守卫（K-086）。（" + T("PLAN.md:128") + "；" + T("evidence/m37-stage-close-2026-12-12/README.md:35-48") + "）", "有守卫（K-086）。（" + T("PLAN.md:128") + "；" + T("evidence/m37-stage-close-2026-12-12/README.md") + " 第 3 节「补不了的六页」的表）")], "交接 §5：指向 m37 的行号改成按节", HP2)
out[HP2] = ho
t28 = out[T28]; ls = t28.split(NL)
if ">>>>>>> feat/T28b" in ls:      # 第 27 到 43 行：<<<<<<< HEAD、14 行正文、=======、>>>>>>> feat/T28b——另一侧是空的，保留 HEAD 一侧
    i = ls.index(">>>>>>> feat/T28b"); h = ls.index("<<<<<<< HEAD")
    assert h == 26 and i == 42 and ls[i - 1] == "=======" and sum(1 for x in ls[h + 1:i - 1] if x.strip()) == 12 and all(not x.strip() for x in ls[i + 1:]) and sum(1 for x in ls if x.startswith(("<<<<<<< ", ">>>>>>> ")) or x == "=======") == 3, (h, i)
    out[T28] = NL.join(ls[:h] + ls[h + 1:i - 1] + ls[i + 1:]); note("已改", "T28b 的回执：冲突块保留 HEAD 一侧、删三行标记")
else:
    assert not any(x.startswith(("<<<<<<< ", ">>>>>>> ")) or x == "=======" for x in ls); note("已有", "T28b 的回执：冲突块保留 HEAD 一侧、删三行标记")
    assert sum(1 for x in ls if x.startswith("**遗留（不阻塞，已开 T28bb）**")) == 1 and len(ls) == 41, len(ls)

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
