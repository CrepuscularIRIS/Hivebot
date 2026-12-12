#!/usr/bin/env python3
"""第 43 轮的第三个文档提交（PR #77 第五个提交）：只读审查（review-r43a，在 a695af73 上）7 条不阻塞的处置——work/LOG.md 加两段、幻觉日志 H-260 到 H-262、
KNOWN-ISSUES / PLAN / ACCEPTANCE / RELEASE-NOTES 里的 K-083 跟上（测试 13 → 16 条、红的 6 → 9 条、变异五 → 七个、全量 475 → 478 条）。
要改的行从 SA（a695af73，第四个提交）里取；m34 要先按第五个提交重出；数从 m34 的文件和测试文件里读。
用法：docs-r43c.py <检出> [--write] [--strict-first]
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
SA = "a695af73"      # 要改的行从它里面取
# ---------------- 这一笔自己的常量和读数
FOUR = "a695af73"      # 第四个提交（m34 的第一版和文档）；只读审查在它上面做
MC, MC1, TESTC, FIX, BASE = "80aeb909", "e010848e", "faa6dbdf", "ae0bedae", "80aeb909"      # 主线、第一个提交（实走时被测的脚本）、第二个、第三个
M2 = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/"
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
R34 = m34("README.md")
assert "## 7. 只读审查（review-r43a，在 " + T(FOUR) + " 上）" in R34 and T("mut/mut-6.txt") in R34 and T("reviews/review43-1.md") in R34, "m34 要先按第五个提交重出"
REDL = m34("mut/red.txt").rstrip(NL).split(NL)
REDN = sum(1 for l in REDL if l.startswith("FAILED")); REDS = [l for l in REDL if " passed" in l or " failed" in l][-1]
MUTN = {n: sum(1 for l in m34("mut/mut-" + str(n) + ".txt").rstrip(NL).split(NL) if l.startswith("FAILED")) for n in range(7)}
assert REDN == 9 and REDS.startswith("9 failed, 27 passed") and [MUTN[n] for n in range(7)] == [0, 5, 5, 3, 1, 4, 1], (REDN, REDS, MUTN)
M0 = [l for l in m34("mut/mut-0.txt").rstrip(NL).split(NL) if " passed" in l][-1]
assert M0.startswith("36 passed") and "36 passed" in m34("mut/mut-4-first.txt"), M0      # 对照和「第一遍没有红」的那一份都是 36 条全过
RL = m34("reviews/review43-1.md").count(NL); assert RL == 107 and m34("reviews/review43-1.md").startswith("通过；阻塞 0 条、不阻塞 7 条。"), RL
def cnt(ls): return sum(1 for l in ls if re.match(r"[ ]*def test_", l))      # 测试都是类里面的方法（行首有空格）；两个文件都没有参数化，def 的条数就是收集到的条数
def nth(p): return cnt(rd("scripts/tests/" + p).split(NL))
def nth_at(rev, p): return cnt(at(rev, "scripts/tests/" + p).split(NL))
G0, P0 = nth("ui_footprint_goto_team_test.py"), nth("page_wait_test.py")
GSA = nth_at(SA, "ui_footprint_goto_team_test.py")
assert (G0, P0) == (16, 20) and (GSA, nth_at(SA, "page_wait_test.py")) == (13, 20), (G0, P0, GSA)
TOT = 475 + (G0 + P0) - (GSA + 20); assert TOT == 478      # 第四个提交里这一行写的是 475
import hashlib
SCUR = hashlib.sha256(open(R + "/" + M2 + "scripts/gui-footprint-check.sh", "rb").read()).hexdigest()[:16]
assert SCUR == "3ca822c691636ca0", SCUR      # 第五个提交只改注释之后的那一份
def rep1(s, o, n, what):
    """一处替换：旧文本在就改（严跑时不许已经是改完的样子），不在就要求新文本在。"""
    if s.count(o) == 1:
        note("已改", what); return s.replace(o, n)
    assert s.count(o) == 0 and s.count(n) == 1, (what, s.count(o), s.count(n))
    note("已有", what); return s

def swapline(s, o, n, what):
    """整行换整行（旧那一行是新的前缀时用 swap 会再替换一次）：旧行在就换，不在就要求新行在。"""
    ls = s.split(NL)
    if ls.count(o) == 1 and n not in ls:
        note("已改", what); return NL.join(n if l == o else l for l in ls)
    assert n in ls and o not in ls, (what, ls.count(o), ls.count(n))
    note("已有", what); return s

# ---------------- work/LOG.md
log = out[LP]
log = rep1(log, "（12:00:55–12:02:33，第一遍走通的那一次；", "（12:00:55–12:02:33；", "work/LOG.md 里第二遍实走的叫法统一")
MUTTXT = "找钮退回整页找 " + str(MUTN[1]) + " 条、成功退回按标题判 " + str(MUTN[2]) + " 条、不认 aria-current " + str(MUTN[3]) + " 条、等左栏那一条退回整页找 " + str(MUTN[4]) + " 条、认成功拿掉可见过滤 " + str(MUTN[5]) + " 条、找钮的「取第一个」换成取最后一个 " + str(MUTN[6]) + " 条"
P1 = B("**只读审查（review-r43a，在 ¤" + FOUR + "¤ 上；12:52 派，13:19 收）。** 结论：通过，阻塞 0 条、不阻塞 7 条。(1) 判据脚本 goto_team 的注释和入库的改法记录里还留着 H-258 那句「设置窗三次都停在 Overview 上」；(2) 两处写法没有测试钉住——认成功那一条的可见过滤、找钮的「取第一个」，审查者自己的变异各活了一个；(3)「认成功」在 Bot 的详情页上也成立，是必要的、不是充分的，m34 的 README 没写；(4) m34 的 README 文件表把提交序号和文档数写错；(5) 入库脚本的头注释把目录数写错；(6) 幻觉日志的 H-257、H-258 有几处出入，第三个提交的说明里的「5 条红」没有对应条目；(7) PR 正文的两句和 PLAN 里主工作区快进那一行的提交号。它核过的：改法对着 0.4.7 的包、七张截图、两遍 6 条红、五个变异重跑、自己另做九个变异（七红两活）、十五组数回到原件和 git、两个核对脚本、改法重放；没核的：没起界面、没跑全量、没入库的第二遍和建 home 的时刻回查不了（全文和任务书入 m34 的 reviews/review43-1.md、review43-1-prompt.md）。")
P2 = B("**处置（第五个提交）。** 7 条都改掉。(1)、(3) 判据脚本里那句注释改准，并写明详情页那一层（¤" + M34 + "patches/patch-r43a.py¤）；m2 的 SHA256SUMS 跟着改（脚本 sha256 前 16 位现在是 " + SCUR + "）；goto_team 的代码没有变，只把它里面的一行注释改准、拆成两行（作者一度在会话里说「那一段没有变」——注释在函数里面，段也变了，是入库脚本里自己加的断言拦住的，README 按实际写）。(2) 假页面补三种情形（看不见的当前页钮、左栏里两个同名的钮、Bot 的详情页），补 3 条测试：¤ui_footprint_goto_team_test.py¤ 13 → " + str(G0) + " 条；对着没改的脚本 " + REDS + "（上一遍是 6 条，那一份在 " + T(FOUR) + " 的 m34 里）；变异从五个加到七个，都红（" + MUTTXT + "）。这两个测试文件现在是 " + str(G0 + P0) + " 条（" + M0 + "，对照那一份）；全量是 " + str(TOT) + " 条，整遍全过等合并提交上的回测。(4)、(5)、(7) m34 重出、入库脚本的头注释、PLAN 那一行改准。(6) 幻觉日志：H-257 统一叫「第二遍」，H-258 的纠正栏补上脚本注释那一处，另记 H-260 到 H-262，共 262；起跑全量前没有先看负载那一件只记在上面「全量和没做的」一段里，不进幻觉日志。")
for p in (P1, P2):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 43 轮新加的两段")
check_cited(P1, "m34", {"review43-1.md", "review43-1-prompt.md"}, "只读审查那一段引的文件")
if "**只读审查（review-r43a" in log:
    note("已有", "work/LOG.md 第 43 轮加只读审查、处置两段")
    assert NL + P1 + NL in log and NL + P2 + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [P1, P2], "work/LOG.md 第 43 轮加只读审查、处置两段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
hl = rep1(hl, "第二遍实走（12:00:55–12:02:33，第一遍走通的那一次）的输出", "第二遍实走（12:00:55–12:02:33）的输出", "H-257 里第二遍实走的叫法统一")
hl = rep1(hl, "（KNOWN-ISSUES 的留档行只记第二条：界面上真跑第 7 步走的就是它） | ae0bedae 的提交说明",
          "（KNOWN-ISSUES 的留档行只记第二条：界面上真跑第 7 步走的就是它）；只读审查指出判据脚本 goto_team 的注释和入库的改法记录里还写着这一句，第五个提交改准（H-261） | ae0bedae 的提交说明",
          "H-258 的纠正栏补上脚本注释那一处")
hl = rep1(hl, "「停在 Overview 上也成立」是第一遍（引导框挡着、没点到）的机制", "「停在 Overview 上也成立」是第二遍（12:00:55–12:02:33，引导框挡着、没点到；见 H-257）的机制", "H-258 里引导框那一遍的叫法统一成「第二遍」")
hl = rep1(hl, "点掉了引导框的那一遍里，回 0 是因为点到了 Overview 上的卡片", "第三遍（点掉了引导框、入库的那一遍）里，回 0 是因为点到了 Overview 上的卡片", "H-258 里入库的那一遍写成「第三遍」")
ROWS = [
B("| H-260 | 第 43 轮只读审查（review-r43a）之后、写第五个提交时自己补记 | 判据写错 | ¤page_wait_test.py¤ 为 K-083 新加的两种情形，第一版按「这一行里有没有 settings-nav 这几个字」认行；变异实跑（把 open_settings 里等左栏的那一条退回整页找）没有红。第三个提交（ae0bedae）的说明写「对着没改的脚本 5 条红」，那一遍的输出也没有单独留文件 | 判得太松：选择器一被改掉，那两种情形就整段跳过，等于没跑；先红的那一遍没有留文件，数字只在当时的会话里 | 自己跑变异时看出对照和坏脚本都是 33 条全过，才回去查认行的方式（¤work/p10-product-polish/evidence/m34-k083-2026-12-12/mut/mut-4-first.txt¤）；只读审查指出提交说明里的「5 条红」在这张表里没有对应条目 | 「五个变异都红」晚了一步才成立；提交说明里有一个数字对不上留下的文件。改成按「等的是哪个钮」认行之后才把结论写进证据；以后变异输出每一遍单独留文件名 | work/LOG.md 第 43 轮「改法和测试」一段；work/p10-product-polish/evidence/m34-k083-2026-12-12/README.md 第 4 节 |"),
B("| H-261 | 第 43 轮只读审查（review-r43a，在 a695af73 上）指出 | 事实记错 | 在 work/LOG.md 和 H-258 的纠正栏里写「m34 的 README 和 work/LOG.md 按两条路写准」的时候，判据脚本 goto_team 的注释和入库的改法记录（m34 的 ¤patches/patch-k083.py¤）里还写着同一句「三次调用都停在 Overview 上」 | 改准的时候只查了文档，没有回到脚本注释和改法记录里找原话 | 审查者读判据脚本和改法记录时发现（不阻塞 7 条的第 1 条） | 读注释的人会得到和读数相反的机制。第五个提交把两处改准（m34 的 ¤patches/patch-r43a.py¤），m34 重出时核对；以后改准一句话，先在入库的文件里找原话 | work/p10-product-polish/evidence/m34-k083-2026-12-12/README.md 第 7 节 |"),
B("| H-262 | 第 43 轮只读审查（review-r43a，在 a695af73 上）指出 | 事实记错 | 序数和数量没有跟上后来加的提交：m34 的 README 文件表把第四个提交写成「第三个提交」、六个文档写成「五个」；入库脚本 build-44.sh 的头注释写「十个目录」（实际十一个）；PLAN 里「主工作区快进到 80aeb909」那一行（第 42 轮写的）写「PR #75 合并之后」（80aeb909 是 PR #76 的合并提交） | 这些说明是加那个提交之前写的，加完没有回头逐处改 | 审查者对着提交列表和目录数出来（不阻塞 7 条的第 4、5、7 条） | 读者按序数去找提交会找错。第五个提交改准；序数和数量写在从文件和 git 里读数的脚本里，不手写 | work/p10-product-polish/evidence/m34-k083-2026-12-12/README.md 第 7 节；work/p10-product-polish/PLAN.md |"),
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:10]
hl = insert_after(hl, "| H-259 |", ROWS, "幻觉日志加 H-260 到 H-262")
hl = bump(hl, "事实记错", (57,), 59)
hl = bump(hl, "判据写错", (85,), 86)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "写证据页时三条；第 15 轮" in vl, vl[-40:]
hl = swap(hl, HP, VK, fix(vl, [("写证据页时三条；第 15 轮", "写证据页时三条，只读审查之后三条；第 15 轮")], "版本行里的枚举"), "幻觉日志版本行（枚举加三条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 263)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- KNOWN-ISSUES
ki = out[KI]
K3 = line_at(SA, KI, "| K-083 |")
assert "测试 13 条，对着没改的脚本 6 条红，五个变异都红。" in K3
KI3 = fix(K3, [("PR #77（" + T("faa6dbdf") + "、" + T("ae0bedae") + "）：", "PR #77（" + T("faa6dbdf") + "、" + T("ae0bedae") + "；只读审查之后的处置是第五个提交）："),
               ("测试 13 条，对着没改的脚本 6 条红，五个变异都红。", "测试 " + str(G0) + " 条，对着没改的脚本 " + str(REDN) + " 条红，七个变异都红。三条页面表达式认的是 0.4.7 设置窗的 " + T("bt-settings-nav") + " 和 " + T('aria-current="page"') + "，换基座版本时先核对这一处。")], "K-083 留档行")
assert KI3.count(" | ") == 2 == K3.count(" | "), KI3.count(" | ")      # 留档表三格：编号、缺陷、处置
ki = fwd(ki, [(K3, KI3)], "KNOWN-ISSUES K-083 留档行跟上第五个提交", KI)
out[KI] = ki

# ---------------- PLAN
plan = out[PP]
L120 = line_at(SA, PP, "- [ ] 主工作区快进到 " + T(MC) + "（PR #75 合并之后")
plan = fwd(plan, [(L120, fix(L120, [("（PR #75 合并之后，", "（PR #76 合并之后，")], "PLAN 快进那一行"))], "PLAN 快进那一行的提交号改准", PP)
L121 = line_at(SA, PP, "- [x] K-083 已修（PR #77")
plan = fwd(plan, [(L121, fix(L121, [("证据 m34；合并后的回测另记）。归我们。", "证据 m34；合并前的只读审查（review-r43a，在 " + T(FOUR) + " 上）通过，阻塞 0 条、不阻塞 7 条，处置在第五个提交；合并后的回测另记）。归我们。")], "PLAN K-083 已修那一行"))], "PLAN K-083 已修那一行加只读审查", PP)
L130 = line_at(SA, PP, "- [ ] 第 43 轮（进行中）：")
plan = fwd(plan, [(L130, fix(L130, [("K-083 修完（PR #77 的第二个、第三个提交 " + T("faa6dbdf") + "、" + T("ae0bedae") + "；证据 m34）。归我们。",
                                     "K-083 修完（PR #77 的第二个、第三个提交 " + T("faa6dbdf") + "、" + T("ae0bedae") + "；证据 m34）；只读审查（review-r43a，在 " + T(FOUR) + " 上）通过，7 条不阻塞的处置（第五个提交）；合并和合并后的回测另记。归我们。")], "PLAN 第 43 轮一行"))], "PLAN 第 43 轮一行加只读审查", PP)
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
KP = "| " + T("python3 -m pytest -q scripts/tests") + " |"
old = line_at(SA, AP, KP)
assert old.startswith("| " + T("python3 -m pytest -q scripts/tests") + " | 每次合并 | 475 条全过（最后一次整遍全过的是 " + T(MC) + "，那时还是 470 条，见下；收集到的条数也是 475；"), old[:120]
NEWP = fix(old, [
    ("475 条全过（最后一次整遍全过的是 " + T(MC) + "，那时还是 470 条，见下；收集到的条数也是 475；", str(TOT) + " 条全过（最后一次整遍全过的是 " + T(MC) + "，那时还是 470 条，见下；收集到的条数也是 " + str(TOT) + "；"),
    ("第 43 轮 K-083 又多 5 条、现在 13 条：找钮和认成功的两条页面表达式交给 node、配假页面求值 4 条，计数文件改放临时目录 1 条）",
     "第 43 轮 K-083 又多 " + str(G0 - 8) + " 条、现在 " + str(G0) + " 条：找钮和认成功的两条页面表达式交给 node、配假页面求值 4 条，计数文件改放临时目录 1 条，只读审查之后补 3 条（认成功只认看得见的当前页钮、同名的钮只取左栏里的第一个、Bot 的详情页上左栏仍把 Team 标成当前页）；补的 3 条只在它们自己那两个文件里跑过（" + M0.split(" in ")[0] + "，" + T(M34 + "mut/mut-0.txt") + "），" + str(TOT) + " 条的整遍全过等合并提交上的回测）"),
    (T("ui_footprint_goto_team_test.py") + " 13 条", T("ui_footprint_goto_team_test.py") + " " + str(G0) + " 条"),
], "ACCEPTANCE pytest 一行")
assert NEWP.count(" | ") == old.count(" | ") and NEWP.count(BT) % 2 == 0
acc = fwd(acc, [(old, NEWP)], "ACCEPTANCE pytest 一行跟上第五个提交", AP)
ROWK = "| " + T("m34-k083-2026-12-12") + " |"
old = line_at(SA, AP, ROWK)
assert "变异五个都红，全量 pytest（1 failed：ACCEPTANCE 的 pytest 行没跟上） | 0.4.7（repo " + FIX + "） |" in old
acc = fwd(acc, [(old, fix(old, [("变异五个都红，全量 pytest（1 failed：ACCEPTANCE 的 pytest 行没跟上）", "变异七个都红（只读审查之后补 3 条测试、2 个变异），全量 pytest（1 failed：ACCEPTANCE 的 pytest 行没跟上，第四个提交改掉）")], "m34 那一行"))],
           "ACCEPTANCE §4 m34 一行跟上第五个提交", AP)
out[AP] = acc

# ---------------- 更新说明
rn = out[RP]
rn = swap(rn, RP, "- **改了什么**：成员 Bot 的名字正好是「Team」时，goto_team 原来到整个页面上找",
          fix(line_at(SA, RP, "- **改了什么**：成员 Bot 的名字正好是「Team」时，goto_team 原来到整个页面上找"), [("测试 8 → 13 条，对着没改的脚本 6 条红，五个变异都红。", "测试 8 → " + str(G0) + " 条，对着没改的脚本 " + str(REDN) + " 条红，七个变异都红。")], "更新说明「改了什么」"),
          "更新说明 K-083 一节的「改了什么」跟上第五个提交")
HK = "- **怎么确认的**：在 DS-Bot 0.4.7 的真界面上真的建了一个叫「Team」的成员"
old = line_at(SA, RP, HK)
assert old.endswith("改后 R1、R2、R3 OK（" + T(M34) + "）。"), old[-70:]
rn = swapline(rn, old, old[:-len("）。")] + "）。合并前另请了一位只读审查者（review-r43a，在 " + T(FOUR) + " 上）：通过，阻塞 0 条；它指出的两处没有测试钉住的写法补了 3 条测试（" + T(M34 + "reviews/review43-1.md") + "）。", "更新说明 K-083 一节的「怎么确认的」加只读审查")
NK = "- **没做的**：入库的验收清单没有在改后的提交上整遍重跑，合并提交上的全量和清单重跑等合并之后；"
old = line_at(SA, RP, NK)
assert "第四个提交改掉）；主工作区还没有快进" in old
rn = swap(rn, RP, NK, fix(old, [("第四个提交改掉）；主工作区还没有快进", "第四个提交改掉；只读审查之后又多了 3 条测试，共 " + str(TOT) + " 条，整遍全过等合并提交上的回测）；主工作区还没有快进")], "更新说明「没做的」"), "更新说明 K-083 一节的「没做的」跟上第五个提交")
for l in rn.split(NL)[:9]:
    even_bold(l, "更新说明 K-083 一节")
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
