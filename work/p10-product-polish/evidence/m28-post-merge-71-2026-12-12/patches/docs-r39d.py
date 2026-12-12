#!/usr/bin/env python3
"""第二次复核（review-r39b，在 4dd590b5 上）之后，把它的三条必改、五条不阻塞的处置写进各份文档（第 39 轮第四笔）。接在 docs-r39c.py 后面跑。
用法：python3 docs-r39d.py <仓库> [--write] [--strict-first]
改什么：work/LOG.md 第 39 轮小节后面加「第二次复核」「处置（第四次提交）」两段，前两段里说过头的四句话当场改掉；幻觉日志版本行的枚举、H-220（共 220）；
ACCEPTANCE 的 pytest 那一格对两条守卫的概括、§4 索引 m1-clean-install、m5-demo 两行的短号改成 8 位；KNOWN-ISSUES 的 K-079 行「没测的」补齐、K-055 的两种数法、K-085 的说法；
PLAN 的 K-079 那一条的结尾；更新说明最上面一节的五条。
要改的整行先从 4dd590b5（第三笔）里取出来（line_at），要换掉的旧句子用起止短语从那一行里切（cut），整句不手抄。
K-055 的四个数、两条 8 位短号由脚本从 git 里算；m28 里先红后绿的输出（tdd/）已经在的时候核一遍内容，还没有（第一次 --write）的时候只引用——两种情况写出来的字相同。
跑几遍结果都一样；出口逐个文件打印「内容变了／没变」。核对它的是 verify-r39.sh（四个脚本串起来，四个旧状态起跑，八个文件逐字节相同）。"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
M28 = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/"
TICK_M28 = BT + M28 + BT
MERGE = "1f3f874c"
S6 = "4dd590b5"       # 第三笔；要改的行从它里面取
EDITS, out = [], {}
def rd(p): return io.open(R + "/" + p, encoding="utf-8").read()
def at(rev, p): return subprocess.check_output(["git", "-C", R, "show", rev + ":" + p]).decode("utf-8")
def line_at(rev, p, key):
    ls = [l for l in at(rev, p).split(NL) if key in l]
    assert len(ls) == 1, (rev, p, key, len(ls))
    return ls[0]
def note(status, what):
    EDITS.append((status, what))
    if STRICT:
        assert status != "已有", ("第一遍就已是改完的样子：这一处没有真的改到，去看原文", what)
def fwd(s, pairs, what, path):
    for rev in (S6,):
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
def cut(s, start, end, what):
    assert s.count(start) == 1, (what, "起", s.count(start), start[:20])
    a = s.index(start)
    assert s.count(end) == 1, (what, "止", s.count(end), end[:20])
    b = s.index(end, a)
    assert b > a, (what, "止在起的前面")
    return s[a:b + len(end)]
def swap(s, path, key, final, what):
    return fwd(s, [(line_at(S6, path, key), final)], what, path)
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
def even_bold(text, what):
    for l in text.split(NL):
        assert l.count("**") % 2 == 0, (what, "加粗记号不成对", l[:40], l[-40:])

# ---------------- 数（从两次复核的结论、证据文件、git 里读）----------------
rv2 = rd(M28 + "reviews/review-2.md").split(NL)
assert rv2[6] == "## 结论：**不通过**" and rv2[8] == "必改 3 条，不阻塞 5 条。", (rv2[6], rv2[8])
def tdd(name, want, n=1):       # 先红后绿的输出已经在 m28 里的时候核一遍；还没有（第一次 --write）的时候只引用
    p = R + "/" + M28 + "tdd/" + name
    if os.path.exists(p):
        t = rd(M28 + "tdd/" + name)
        assert t.count(want) == n, (name, want, t.count(want))
def count(rev, pattern, scripts_only):      # K-055 的两种数法（第二次复核指出的）
    out = subprocess.check_output(["git", "-C", R, "grep", "-I", "-n", "-F", pattern, rev, "--", "scripts", "work/p10-product-polish/evidence"]).decode("utf-8", "replace")
    lines, files = 0, set()
    for l in out.split(NL):
        if not l:
            continue
        path = l.split(":", 2)[1]
        base = path.rsplit("/", 1)[-1]
        if scripts_only and not (re.search("[.](sh|py|mjs)$", base) or "." not in base):
            continue
        lines += 1
        files.add(path)
    return lines, len(files)
K55A = count("8996cd52", "/home/lingxufeng/bot", True)      # 登记的数法：带 /bot、只算脚本
K55B = count("8996cd52", "/home/lingxufeng", False)         # 第一次复核的命令：不带 /bot、什么文本文件都算
assert K55A == (61, 59) and K55B == (313, 195), (K55A, K55B)
assert count("411f5e83", "/home/lingxufeng/bot", True) == (23, 21)      # 登记时写下「23 行（21 个文件）」的那个提交
NOT_TESTED_HEAD = "没测的（四处写成一样的：PLAN、work/LOG.md、m28 的 README、这一行）"
FOUR_KINDS = "服务器把不带令牌的地址重定向到带令牌的地址之后失败、令牌只在用户名位、用户级 gitconfig 的 insteadOf 改写、GIT_TRACE 一类环境变量开着"

N14C = ("**第二次复核（review-r39b，在 4dd590b5 上；只审 8996cd52..4dd590b5 这一个提交；结论 02:37 送到）。** 不通过：必改 3 条、不阻塞 5 条（全文和任务书入 m28 的 reviews/review-2.md、review2-prompt.md）。"
        "它先核了第一次复核的两条必改都改干净了、第一次复核核过没问题的没有被弄坏。必改的三条都是上一笔自己新写的话和事实对不上："
        "(1) 写着「没测的」四处统一了、更新说明写着「都处置了」，可 KNOWN-ISSUES 的 K-079 行一个字没动；"
        "(2) K-055 新加的那句把两条数法说成「同一条命令」——313 行、195 个文件是第一次复核那条命令的数（不带 /bot、什么文本文件都算），按登记的数法（带 /bot、只算脚本）在 8996cd52 上是 61 行、59 个文件；"
        "(3) K-085 把两种到不了 git 的情形写成「没有防护」——两份跑 clone 的脚本都经 env -i、全新的 HOME、bash --noprofile --norc 跑 git，用户级 gitconfig 的 insteadOf 和外面的 GIT_TRACE 传不进去（它用假的 git 试过），真正没有防护的只有服务器重定向那一种。"
        "不阻塞五条：「§4 的短号统一成 8 位」说大了（还有两行 7 位）；mk28.py 的自查只管反引号里的三个路径、文件表里的文件名不管，README 里「文件表里三个」不准（正文一个、文件表两个）；"
        "索引守卫比概括的松（reviews/、tdd/ 里引到的短号也算，只查「repo」后面第一个短号、开头那个版本号——它有 7 个探针穿过）；日期守卫只认一种标题写法、只比到日；三处小话（更新说明还写「只动文档和证据」；上一段写「12 个探针」，它的表里是 13 个；docs-r39c.py 有一行重复的 import、一处重复的 S5）。")
N14D = ("**处置（第四次提交）。** 必改 1：K-079 行的「没测的」补成和 PLAN、work/LOG.md、m28 的 README 一样（四处都写明是哪四处），更新说明那一行改成指向 K-079、K-085；上一段「处置（第三次提交）」里三句说过头的话当场改掉。"
        "必改 2：K-055 那一句把两种数法分开写（61 行、59 个文件；313 行、195 个文件），四个数都由改文档的脚本重算。"
        "必改 3：K-085 只留服务器重定向那一种当「没有防护」，另外两种写成「现在的脚本里到不了 git」，修法一栏相应改；PLAN 和 m28 的 README 里「几种没有防护」改成「只有服务器重定向那一种」。"
        "不阻塞：§4 另两行（m1-clean-install、m5-demo）的短号也改成 8 位；mk28.py 的自查扩到文件表三行（k079/、reviews/、tdd/）里点名的文件，逐例清单的行数改成从 summary.txt 里数；"
        "索引守卫收紧——那一格里所有像提交短号的串和所有版本号都要在那一页自己的文件里找得到，不进 reviews/、tdd/；日期守卫改成取所有以日期开头的二级标题里最大的日期（仍只比到日）；三处小话改掉，docs-r39c.py 里重复的两处原样留着（它是第三次提交跑过的那份）。"
        "先红后绿（m28 的 tdd/）：tdd-19.txt——第二次复核的七个探针（I5、I6、I7、I9、I10、I14、D4）在旧守卫上都穿过、在收紧之后的守卫上都红，基线两条都过；green-19.txt——改完文档两条都过；guard-19.txt——三个文档守卫 36 passed。"
        "守卫还没钉住的范围如实记着：索引守卫不查那一格里的文件名；日期守卫只比到日；第一次复核列的其余探针（正文里的数、版本行的枚举、抬头日期、PLAN 的勾选、加粗、没跟踪的多余文件）仍然不拦（K-084）。"
        "没有重跑全量、清单、20 单元、演示。处置之后的那一笔还没有请复核。")
even_bold(N14C + NL + N14D, "LOG 第 39 轮第四拨")

# ---------------- work/LOG.md
LP = "work/LOG.md"
log = rd(LP)
H39 = "## 2026-12-12 第 39 轮："
H39LINE = ("## 2026-12-12 第 39 轮：收第 38 轮的尾——第十二次复核入库、PR #71 合并和合并后的回测；演示 3 遍在合并后的主线上重跑；"
           "K-079 实测清楚（PR #72；证据 m28）")
K13B, K14A, K14B = "**K-079 实测（作者，", "**第一次复核（review-r39a，在 8996cd52 上；", "**处置（第三次提交）。**"
K14C, K14D = "**第二次复核（review-r39b，在 4dd590b5 上；", "**处置（第四次提交）。**"
def line_with(s, key):
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (key, len(ls))
    return ls[0]
assert line_with(log, H39) == H39LINE
if K14C not in log:
    log = add_paras(log, [N14C, N14D], "LOG 第 39 轮小节后面第二次复核、处置两段")
else:
    log = reline(log, K14C, N14C, "LOG 第 39 轮 第二次复核")
    log = reline(log, K14D, N14D, "LOG 第 39 轮 处置（第四次提交）")
def rep_in_para(s, key, pairs_, what):
    l0 = line_with(s, key)
    for o, n in pairs_:
        if l0.count(o) == 1:
            l0 = l0.replace(o, n)
        else:
            assert l0.count(n) == 1, (what, o[:30], l0.count(o), l0.count(n))
    return s.replace(line_with(s, key), l0)
log = rep_in_para(log, K13B, [("没测的（第一次复核之后四处写成一样的）：", "没测的（四处写成一样的：这里、PLAN、m28 的 README、KNOWN-ISSUES 的 K-079 行——最后一处第二次复核之后才补上）：")], "LOG K-079 那一段「没测的」的括号")
log = rep_in_para(log, K14A, [("三个文档守卫范围之外有 12 个探针不拦", "三个文档守卫范围之外有 13 个探针不拦（其中 1 个是它注明有意的）")], "LOG 第一次复核那一段的探针数")
log = rep_in_para(log, K14B, [
    ("两处带上范围、四处「没测的」统一，想到而没测的四种记成 K-085", "两处带上范围，「没测的」在这里、m28 的 README、PLAN 三处写成一样的（KNOWN-ISSUES 的 K-079 行和更新说明当时漏了，第二次复核之后才补齐），想到而没测的四种记成 K-085"),
    ("§4 的短号统一成 8 位", "§4 索引 m27、m28 两行的短号改成 8 位（表里 m1-clean-install、m5-demo 两行是 7 位，那一页里只有 7 位，第二次复核之后也没改）"),
    ("K-055 的数注明口径、不再逐轮数", "K-055 的数加了一句口径（那一句把两条数法说成一条，第二次复核指出、第四笔改掉）、不再逐轮数")], "LOG 处置（第三次提交）那一段的三句")
N12 = [line_with(log, k) for k in ("**第十二次复核（review-r38f", "**处置（第十二次的 2 条不阻塞", "**又出的错（第十二次复核指出）。**", "**PR #71 合并和合并后的回测（作者")]
N13 = [line_with(log, k) for k in ("**演示 3 遍在合并后的主线上重跑（作者，", K13B, "**又出的错（这一笔提交之前自己查出来改掉的", "**入库和文档（第二笔）。**")]
N14 = [line_with(log, k) for k in (K14A, K14B, K14C, K14D)]
tail = log.rstrip(NL).split(NL)[-25:]   # 标题 + 十二段，每段前面一个空行
want = [H39LINE]
for p in N12 + N13 + N14:
    want += ["", p]
assert tail == want, "LOG 最后应该是第 39 轮小节那一行标题加十二段（隔空行）"
out[LP] = log

# ---------------- 幻觉日志
HP = "docs/product/AI-HALLUCINATION-LOG.md"
hl = rd(HP)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(S6, HP, VK), [("第 39 轮第一次复核之后一条；", "第 39 轮第一次复核之后一条，第二次复核之后一条；")], "版本行"), "幻觉日志版本行（枚举）")
H220 = ("| H-220 | 第 39 轮第二次复核指出（review-r39b，在 4dd590b5 上） | 事实记错 | 第三次提交自己新写的三处话和事实对不上：(1) PLAN、work/LOG.md 写着「没测的」四处写成一样的，更新说明写着「第一次复核指出的都处置了」，可 KNOWN-ISSUES 的 K-079 行一个字没动（第一次复核专门点名要补的就是这一行）；"
        "(2) K-055 加的一句写「按同一条命令……313 行、195 个文件」，可那是第一次复核那条命令的数（不带 /bot、什么文本文件都算），按登记的数法（带 /bot、只算脚本）在 8996cd52 上是 61 行、59 个文件；"
        "(3) K-085 把「用户级 gitconfig 的 insteadOf 改写」「外面开着 GIT_TRACE」写成没有防护，可两份跑 clone 的脚本都经 env -i、全新的 HOME、bash --noprofile --norc 跑 git，这两种到不了 git。"
        "另有几处说大了：「§4 的短号统一成 8 位」（只改了两行）、「文件表里三个写错的文件名」（正文一个、文件表两个）、「12 个探针」（复核者的表里是 13 个） "
        "| 改完一处没有回头看同一句话在别处是不是也成立；数是从复核报告里抄的，没有自己重数；候选情形没有对着代码核就写成了确定的缺陷；概括词（统一、都、几种）用得比做的大 "
        "| 只读审查者：逐条对原文和命令；按登记的数法重数；读两份脚本里跑 git 的那几行，并用假的 git 试 "
        "| (1) 漏的那一处补上，四处都写明是哪四处；(2) 两种数法分开写，数由脚本重算、不手写；(3) 只留真正没有防护的那一种，其余写成「到不了 git」；说大了的几处改成实际做的范围。没有落成通用的工具，只是这一笔逐处改 "
        "| work/LOG.md 第 39 轮「第二次复核」「处置（第四次提交）」 |")
assert H220.count("|") == 9, H220.count("|")
if "| H-220 |" not in hl:
    hl = insert_after(hl, "| H-219 |", [H220], "H-220")
else:
    hl = reline(hl, "| H-220 |", H220, "H-220")
def bump(label, haves, want_):
    global hl
    rs = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(rs) == 1, (label, len(rs))
    r = rs[0]
    for h in haves:
        if r.endswith("| %d |" % h):
            hl = hl.replace(r, r[:-len("| %d |" % h)] + "| %d |" % want_)
            note("已改", "幻觉日志分类「%s」%d → %d" % (label, h, want_))
            return
    assert r.endswith("| %d |" % want_), r[-12:]
    note("已有", "幻觉日志分类「%s」%d" % (label, want_))
bump("事实记错", (32,), 33)      # H-220
rows = [l for l in hl.split(NL) if re.match("[|] H-[0-9]+ [|]", l)]
cats = 0
for label in ("误操作", "事实记错", "结论下早了", "判据写错", "工具误用"):
    r = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(r) == 1, label
    cats += int(r[0].rsplit("|", 2)[-2].strip())
assert len(rows) == cats == 220, (len(rows), cats)
for l in rows:
    if l.startswith(("| H-219 |", "| H-220 |")):
        assert l.count("|") == 9, ("格数", l[:10], l.count("|"))
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), cats))
out[HP] = hl

# ---------------- ACCEPTANCE
AP = "docs/product/ACCEPTANCE.md"
ac = rd(AP)
PYK = "| " + BT + "python3 -m pytest -q scripts/tests" + BT + " | 每次合并 |"
assert line_at(S6, AP, PYK).count("459 条全过") == 1
ac = swap(ac, AP, PYK, fix(line_at(S6, AP, PYK), [
    ("§4 证据目录索引的每一行要在那一页里找得到依据", "§4 证据目录索引每一行里的提交短号和版本号要在那一页自己的文件里找得到，不算 reviews/、tdd/"),
    ("不许早于 work/LOG.md 最后一个轮次小节），只跑过三个文档守卫（36 passed，", "不许早于 work/LOG.md 里最晚的带日期小节；两条守卫第二次复核之后又收紧过），只跑过三个文档守卫（36 passed，"),
    ("tdd/guard-18.txt）。", "tdd/guard-19.txt；guard-18.txt 是两条守卫收紧之前的那一遍）。")], "ACCEPTANCE pytest 那一格"), "ACCEPTANCE pytest 那一格（两条守卫的概括、守卫输出的引用）")
# §4 里 m1-clean-install、m5-demo 两行的短号是 7 位：那一页里只有 7 位，写 8 位反而核实不了，照旧不改（第二次复核不阻塞 1）。
for d, s7 in (("m1-clean-install-2026-12-09", "88e63db"), ("m5-demo-2026-12-09", "62ac381")):
    l = line_with(ac, "| " + BT + d + BT + " |")
    assert l.count("repo " + s7 + "；") == 1, (d, l[-60:])
out[AP] = ac

# ---------------- KNOWN-ISSUES
KP = "docs/product/KNOWN-ISSUES.md"
ki = rd(KP)
k79 = line_at(S6, KP, "| K-079 |")
assert k79.count("|") == 4
K79NEW = fix(k79, [("没测的：SSH 的地址、git 2.43.0 以外的版本 |", NOT_TESTED_HEAD + "：SSH 的地址；真 HTTPS 上认查询串令牌的网关；git 2.43.0 以外的版本；submodule；另有想到但没测、记在 K-085 的四种（" + FOUR_KINDS + "） |")], "K-079 行")
ki = swap(ki, KP, "| K-079 |", K79NEW, "KNOWN-ISSUES K-079 行的「没测的」")
K055NEW = fix(line_at(S6, KP, "| K-055 |"), [("（这个数登记时是 2026-12-10 的口径；第 39 轮第一次复核按同一条命令在 8996cd52 上数是 313 行、195 个文件，之后每轮都收证据和复核材料，不再逐轮跟着数，对外分发前整体重审时再数）",
        "（这个数是 2026-12-10 按登记的数法数的——带 /bot、只算脚本；第 39 轮按同一数法在 8996cd52 上是 %d 行、%d 个文件。第一次复核用的是另一条命令——不带 /bot、不限于脚本——数出 %d 行、%d 个文件，两个数不能对比。之后每轮都收证据和复核材料，不再逐轮跟着数，对外分发前整体重审时再数）" % (K55A + K55B))], "K-055 行")
ki = swap(ki, KP, "| K-055 |", K055NEW, "KNOWN-ISSUES K-055 行的数法")
K085 = ("| K-085 | 判据脚本挡令牌靠的是「地址长什么样」（" + BT + "scripts/lib/clone-source.sh" + BT + " 的 " + BT + "clone_kind" + BT + "）：地址本身带着用户名、令牌、查询串或片段的，clone 失败时不收 git 的报错。"
        "现在没有防护的是这一种（第 39 轮第一次复核提出候选、第二次复核对着代码核过；都没有实测）：服务器把不带令牌的地址重定向到带令牌的地址之后又失败。这种地址归「地址原样」，clone 失败时脚本照收 git 的报错，而报错里那行「redirect:」会带着重定向后的地址——这一句是照着 K-079 里实测过的近亲推的（那一种地址本身就带着令牌，服务器又 301 到另一个带令牌的地址，git 的报错两行都带着令牌；见同一目录 k079/http-redirect/stderr.txt），那一种因为地址本身带着令牌而被挡住了。"
        "第一次复核列的另外三种不是现在的问题：用户级 gitconfig 的 " + BT + "url.…insteadOf" + BT + " 改写、外面开着的 " + BT + "GIT_TRACE" + BT + " 一类变量，都到不了 git——两份跑 clone 又把输出收进 " + BT + "00-clone.txt" + BT + " 的脚本（" + BT + "scripts/demo/demo-run.sh" + BT + "、干净安装实走的 " + BT + "ac1-walk.sh" + BT + "）都是经 " + BT + "env -i" + BT + "、全新的 HOME、" + BT + "bash --noprofile --norc" + BT + " 跑 git 的（第二次复核用假的 git 试过）；令牌只在用户名位（" + BT + "https://令牌@主机/路径" + BT + "）按 " + BT + "clone_kind" + BT + " 归「带着用户名或令牌」，失败时不收，但没实测 "
        "| 重定向那一种（按上面推的情形）：clone 失败时令牌会进 " + BT + "00-clone.txt" + BT + "，再随证据进公开仓库；前提是服务器那边先把令牌放进了重定向后的地址，是小概率的配置问题。后三种以后改了跑 git 的方式（不用 " + BT + "env -i" + BT + "，或者读了用户的配置）才会成为问题 "
        "| 未修（修法：clone 失败时一律不收 git 的报错，只收一句；或者先在报错里找令牌再决定） "
        "| " + TICK_M28 + "reviews/review-1.md 不阻塞第 3 条（候选）、reviews/review-2.md 必改 3（对着代码和实验核过）；同目录 " + BT + "k079/" + BT + " |")
assert K085.count("|") == 6, K085.count("|")
if "| K-085 |" not in ki:
    ki = insert_after(ki, "| K-084 |", [K085], "K-085")
else:
    ki = reline(ki, "| K-085 |", K085, "K-085")
out[KP] = ki

# ---------------- PLAN
PP = "work/p10-product-polish/PLAN.md"
pl = rd(PP)
P79 = "- [x] K-079（第 38 轮返修时记，第 39 轮实测清楚、关掉，没改脚本）"
pl = swap(pl, PP, P79, fix(line_at(S6, PP, P79), [
    ("地址本身不带令牌、令牌从别处来的几种没有防护，记成 K-085。", "地址本身不带令牌、令牌从别处来的情形里，现在没有防护的只有服务器重定向那一种，记成 K-085。"),
    ("没测的（第一次复核之后四处写成一样的）：", "没测的（四处写成一样的：这里、work/LOG.md、m28 的 README、KNOWN-ISSUES 的 K-079 行）：")], "PLAN K-079 那一条"), "PLAN K-079 那一条的结尾（范围、四处点名）")
out[PP] = pl

# ---------------- RELEASE-NOTES
RP = "docs-public/RELEASE-NOTES.md"
rn = rd(RP)
rn = swap(rn, RP, "- **对你的影响**：没有。产品代码、安装器、教程都没动：PR #71 只收证据和文档", fix(line_at(S6, RP, "- **对你的影响**：没有。产品代码、安装器、教程都没动：PR #71 只收证据和文档"), [("之后这一笔也只动文档和证据。", "之后第 39 轮的几笔只动文档、证据和两条文档守卫的测试。")], "更新说明「对你的影响」"), "更新说明「对你的影响」")
rn = swap(rn, RP, "- **改了什么**：第 38 轮合并后的回测证据页（m27）", fix(line_at(S6, RP, "- **改了什么**：第 38 轮合并后的回测证据页（m27）"),
          [("§4 索引的短号统一成 8 位，新记 K-085。", "§4 索引 m27、m28 两行的短号改成 8 位，新记 K-085。第二次复核（review-r39b，在 4dd590b5 上；只审第三次提交；不通过，必改 3 条、不阻塞 5 条）之后又改了：K-079 行和这里「没测的」补齐；K-055 的两种数法分开写；K-085 只留真正没有防护的那一种；两条新守卫收紧；§4 另两行的短号也改成 8 位。")], "更新说明「改了什么」"), "更新说明「改了什么」")
rn = swap(rn, RP, "- **重跑**（作者）：PR #71 合并之后", fix(line_at(S6, RP, "- **重跑**（作者）：PR #71 合并之后"),
          [("只跟着三个文档守卫跑过（36 passed）。", "只跟着三个文档守卫跑过（36 passed），第二次复核之后两条守卫收紧又跑了一遍（36 passed）。")], "更新说明「重跑」"), "更新说明「重跑」")
rn = swap(rn, RP, "- **作者的更正**：AI 幻觉日志在上一节之后又新增一条", fix(line_at(S6, RP, "- **作者的更正**：AI 幻觉日志在上一节之后又新增一条"),
          [("现在共 219 条。", "第二次复核又指出第三次提交自己新写的三处不实和几处说大了的话，记成 H-220，现在共 220 条。")], "更新说明「作者的更正」"), "更新说明「作者的更正」")
rn = swap(rn, RP, "- **没做的**：入库的验收清单、20 单元没有重跑", fix(line_at(S6, RP, "- **没做的**：入库的验收清单、20 单元没有重跑"),
          [("带令牌的地址只测了 HTTP/HTTPS，SSH 的地址没有测（K-079 那一页里写明）；第一次复核指出的都处置了，处置之后的那一笔还没有请复核。",
            "K-079 没测的几样见 KNOWN-ISSUES 的 K-079、K-085 两条；第一次、第二次复核指出的必改都改了，不阻塞里没做的照实记着（索引守卫不查那一格里的文件名；日期守卫只比到日；docs-r39c.py 里重复的两处原样留着）；处置之后的那一笔还没有请复核。")], "更新说明「没做的」"), "更新说明「没做的」")
even_bold(NL.join([l for l in rn.split(NL) if l.startswith("- **")][:9]), "更新说明最上面一节")
out[RP] = rn

tdd("tdd-19.txt", "新守卫 1 failed", 7)
tdd("tdd-19.txt", "基线（两条都应当过）：旧守卫 2 passed")
tdd("green-19.txt", "2 passed")
tdd("guard-19.txt", "36 passed")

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
