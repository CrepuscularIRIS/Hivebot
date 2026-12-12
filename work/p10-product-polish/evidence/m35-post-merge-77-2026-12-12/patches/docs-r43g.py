#!/usr/bin/env python3
"""第 43 轮收尾（PR #78 第三个提交）：复查 review44-2（在 b21575cf 上，通过，阻塞 0 条、不阻塞 3 条）的处置——
work/LOG.md 第 43 轮加「复查」「处置（第三个提交）」两段、第二个提交那一段的两处写准；PLAN 第 43 轮一行写上复查；
幻觉日志 H-265 的「何时」改回并写明哪一次有记录、H-267 和 H-268 的「一分钟」改成 11 秒、H-269 改成实际发生的事、新记 H-271、H-272。
要改的行从 SA（b21575cf，PR #78 的第二个提交）里取；m35 要先重出（第三个提交的那一版）。
用法：docs-r43g.py <检出> [--write] [--strict-first]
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
SA = "b21575cf"      # 要改的行从它里面取（PR #78 的第二个提交）
# ---------------- 这一笔自己的常量和读数（第三个提交：复查 review44-2 三条不阻塞的处置）
SECOND, FIRST = "b21575cf", "e7bf9ef2"
M35 = "work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/"
DIRS["m35"] = M35
def m35(p): return io.open(R + "/" + M35 + p, encoding="utf-8").read()
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
REV2 = m35("reviews/review44-2.md"); assert REV2.startswith("通过；阻塞 0 条、不阻塞 3 条。") and len(REV2.rstrip(NL).split(NL)) == 89, REV2[:30]
TPX = m35("author/tpl-failure-b56.txt"); assert "前 2026-12-12 14:08:36，后 2026-12-12 14:18:43" in TPX and TPX.count("Error: code run failed (exception): Unterminated template") == 1, TPX[:40]
assert "### 5.1 复查（review44-2" in m35("README.md") and "## 6. 没做的" in m35("README.md"), "m35 要先重出（第三个提交的那一版）"

# ---------------- work/LOG.md
log = out[LP]
K1 = "；一分钟之后用 " + T("sed -i") + " 补笔误——那是换文件"
assert at(SA, LP).count(K1) == 1, at(SA, LP).count(K1)
log = fwd(log, [(K1, "；11 秒之后用 " + T("sed -i") + " 补笔误——那是换文件")], "work/LOG.md 第二个提交那一段：一分钟改成 11 秒", LP)
K2 = "N2：H-265 的「何时」改成「写 PR #78 第一笔的脚本时」，记 H-269。"
assert at(SA, LP).count(K2) == 1, at(SA, LP).count(K2)
log = fwd(log, [(K2, "N2：H-265 的「何时」改成「写 PR #78 第一笔的脚本时」，记 H-269（这一条是照着审查的推断改的，复查的 M1 指出推错了；第三个提交改回，见下面「处置（第三个提交）」）。")], "work/LOG.md 第二个提交那一段：N2 写明后来改回", LP)
P5 = B(r'''**复查（review-r44a 同一位，在 b21575cf 上；只核第二个提交；作者派的）。** 第二个提交入库之后、合并之前请的（接着上一次的上下文，只读）。结论：**通过，阻塞 0 条、不阻塞 3 条**（全文和任务书入 m35 的 reviews/review44-2.md、review44-2-prompt.md）。它核过的：N1 的答复——重放脚本是从入库的两份驱动出发的，它从入库的两份重跑、输出相同；它自己换了 10 种改法再核，只有落点之前少 1 个或 2 个字节能重放出那六行（上一轮它只试了少 2 个，说「差 2 个字节」是漏了一种）；N3、N4、N5 的处置对；干净检出里 ¤verify-r38.sh¤ PASS、十二个目录的清单、三个守卫 37 passed；抽 10 组数回到原件。它没核的：全量 pytest 和验收清单没有重跑。3 条：(M1) H-265 的「何时」和 H-269 现在的说法不对——它上一轮的 N2 是拿脚本的修改时刻去推没落盘的失败，推错了，作者没有对照记录就照改；(M2)「一分钟之后用 sed -i」不准，副本的 ctime 是 14:27:46、sed -i 是 14:27:57，相差 11 秒；(M3) ¤mk35.py¤ 还读 /tmp/r39-run 里的审查结论和 /tmp/r38-run 里的 ¤accept-run.sh¤，复现那一句和核对脚本的头注释只写「要 /tmp/r43-run 在」。''')
P6 = B(r'''**处置（第三个提交，作者）。** M1：翻会话记录。三次里能在记录里核到的一次（反引号那一次，Unterminated template）出在 14:08:36 到 14:18:43 之间、给第六个提交的页面脚本打补丁的时候，在合并之前；另两次不在解出来的那一块里，没有可核的记录。那一段的摘录入库（m35 的 ¤author/tpl-failure-b56.txt¤，由 ¤patches/extract-tpl-failure.py¤ 从解出来的那一块里摘的；原件没有入库）。H-265 的「何时」改回并写明哪一次有记录；H-269 改成实际发生的事（编号不动）；上面 N2 那一句、m35 的 README、PR 正文同步。M2：五处「一分钟」改成「11 秒之后」，记 H-271。M3：¤mk35.py¤ 对树外的三份原件（两份审查结论、¤accept-run.sh¤）改成「/tmp 的原件在就和树里入库的那一份逐字节比，不在就只用树里的」（修改时刻那一项用脚本里记下的值，原件在的时候会和它比）；README 复现那一句和 ¤verify-r39.sh¤ 的头注释写明；记 H-272。m35 重出，README 加 5.1 节（复查结论和 3 条的处置）。第三个提交的入库脚本是 ¤build-49.sh¤、核对脚本是 ¤verify-r39.sh¤（前两个提交的不动）；按约定不再单独复查。''')
for p in (P5, P6):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 43 轮新加的两段")
check_cited(P5, "m35", {"review44-2.md", "review44-2-prompt.md"}, "work/LOG.md 复查一段引的文件")
if "**复查（review-r44a 同一位" in log:
    note("已有", "work/LOG.md 第 43 轮加复查、处置（第三个提交）两段")
    assert NL + P5 + NL in log and NL + P6 + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [P5, P6], "work/LOG.md 第 43 轮加复查、处置（第三个提交）两段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
K265 = "| H-265 | 第 43 轮收尾、写 PR #78 第一笔的脚本时自己记下 |"
assert at(SA, HP).count(K265) == 1, at(SA, HP).count(K265)
hl = fwd(hl, [(K265, "| H-265 | 第 43 轮收尾、写第六个提交的脚本时出的（能在会话记录里核到的一次：反引号那一次，14:08:36 到 14:18:43 之间；另两次没有留下可核的记录），写 PR #78 第一笔的脚本时记下 |")], "幻觉日志 H-265 的「何时」改回并写明哪一次有记录", HP)
K267 = "；一分钟之后（14:27:57）用 sed -i 把笔误补成 a8f2b8ca。"
assert at(SA, HP).count(K267) == 1, at(SA, HP).count(K267)
hl = fwd(hl, [(K267, "；11 秒之后（14:27:57）用 sed -i 把笔误补成 a8f2b8ca。")], "幻觉日志 H-267：一分钟改成 11 秒", HP)
K268 = "（cp -p 加 Python 原地写；一分钟后 sed -i 补笔误）"
assert at(SA, HP).count(K268) == 1, at(SA, HP).count(K268)
hl = fwd(hl, [(K268, "（cp -p 加 Python 原地写；11 秒后 sed -i 补笔误）")], "幻觉日志 H-268：一分钟改成 11 秒", HP)
OLD269 = line_at(SA, HP, "| H-269 |"); assert OLD269.startswith("| H-269 | 第 43 轮收尾、PR #78 的只读审查（review44-1）N2 指出 | 事实记错 |"), OLD269[:60]
NEW269 = r'''| H-269 | 第 43 轮收尾、PR #78 的复查（review44-2，在 b21575cf 上）M1 指出 | 事实记错 | 幻觉日志 H-265 的「何时」在第二个提交里被改成「写 PR #78 第一笔的脚本时」，这一条也记成了已核实的事：那三次把 Python 写进 JS 模板字符串的失败出在合并之后。实际不是：只读审查（review44-1）的 N2 是拿这一笔脚本的修改时刻（14:25 到 15:24）去推没落盘的失败，证据是弱的，建议里也只写了「请作者确认」；作者没有对照自己的会话记录就照改。记录里能核到的一次（反引号那一次）出在 14:08:36 到 14:18:43 之间、给第六个提交的页面脚本打补丁的时候，在合并之前——H-265 原来的写法对它是对的 | 把审查意见当成了已核实的事实，没有回自己的记录核一遍 | 复查 review44-2 的 M1（审查者读了作者会话记录的解出件） | H-265 的「何时」和这一条在第二个提交里说错了；现象、原因、纠正三栏不受影响。纠正：H-265 的「何时」改回并写明哪一次有记录；这一条改成实际发生的事；m35 的 README（5.1 节）、work/LOG.md、PR 正文同步；那一段的摘录入库（m35 的 author/tpl-failure-b56.txt） | docs/product/AI-HALLUCINATION-LOG.md H-265 一行；work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md 5.1 节 |'''
ROWS = [
r'''| H-271 | 第 43 轮收尾、PR #78 的复查（review44-2）M2 指出 | 事实记错 | 幻觉日志 H-267、H-268、work/LOG.md 和 PR 正文里写「先另存第一版、原地重写成第二版，一分钟之后用 sed -i 补笔误」：副本的 ctime 是 14:27:46，sed -i 是 14:27:57，实际相差 11 秒 | 当时只记了「约 14:26」，写的时候把两下隔了多久凭印象写成一分钟，没有去量（盘上的时间一直都在） | 复查 review44-2 的 M2 | 时长写长了五倍多，不影响成因和结论。纠正：五处都改成「11 秒之后」；m35 的 README 第 4 节写明这个数是怎么量的；以后写「多久之后」先量再写 | work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md 第 4 节、5.1 节 |''',
r'''| H-272 | 第 43 轮收尾、PR #78 的复查（review44-2）M3 指出 | 判据写错 | m35 的入库脚本（mk35.py）在第二个提交里开始读 /tmp/r39-run 里的审查结论（第一个提交起还读 /tmp/r38-run 里的 accept-run.sh），可是 README 的复现那一句和核对脚本的头注释只写「要 /tmp/r43-run 在」：这些原件一清掉，干净检出里的「m35 重出」和核对脚本都会失败，而收尾计划里正好要清这些目录 | 加来源的时候只想着重出那一遍能过，没有把「别人照着复现那一节做」从头走一遍 | 复查 review44-2 的 M3（把那个路径换成不存在的文件跑了一遍，FileNotFoundError） | 入库的核对脚本在 /tmp 的原件清掉之后跑不了。纠正：树外的原件改成「在就和树里入库的那一份逐字节比（修改时刻也比），不在就只用树里的」；复现那一句和 verify-r39.sh 的头注释写明；以后加树外的来源，复现那一节同步写 | work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md 5.1 节、复现一节 |''',
]
for l in ROWS + [NEW269]: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:10]
hl = fwd(hl, [(OLD269, NEW269)], "幻觉日志 H-269 改成实际发生的事", HP)
hl = insert_after(hl, "| H-270 |", ROWS, "幻觉日志加 H-271、H-272")
hl = bump(hl, "事实记错", (62,), 63)
hl = bump(hl, "判据写错", (88,), 89)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "PR #78 只读审查之后三条；第 15 轮" in vl, vl[-60:]
hl = swap(hl, HP, VK, fix(vl, [("PR #78 只读审查之后三条；第 15 轮", "PR #78 只读审查之后三条，复查之后两条；第 15 轮")], "版本行里的枚举"), "幻觉日志版本行（枚举加一条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 273)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
OLDP = line_at(SA, PP, "- [x] 第 43 轮（收尾）：")
assert OLDP.endswith("处置在第二个提交（m35 重出）。归我们。"), OLDP[-90:]
NEWP = OLDP[:-len("归我们。")] + "复查（review44-2，在 " + T("b21575cf") + " 上）通过，阻塞 0 条、不阻塞 3 条，处置在第三个提交。归我们。"
plan = fwd(plan, [(OLDP, NEWP)], "PLAN 第 43 轮一行写上 PR #78 的复查", PP)
out[PP] = plan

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
