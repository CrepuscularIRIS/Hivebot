#!/usr/bin/env python3
"""第 39 轮第五笔：第三次复核（review-r39c，在 b85a11c3 上）之后改文档。用法：docs-r39e.py <仓库> [--write] [--strict-first]
接在 docs-r39a.py、docs-r39b.py、docs-r39c.py、docs-r39d.py 后面跑；要改的行从 b85a11c3（第四次提交）里取，不手抄旧文本。
改的地方：
  work/LOG.md：第 39 轮「处置（第四次提交）」一段里五处改成实情（那两行照旧是 7 位；索引守卫查的是第三格、全是数字的短号不查；
    小话是两处；那六个探针没有单独的缺陷编号；第四次提交之后请了第三次复核）；后面加「第三次复核」「处置（第五次提交）」两段。
  幻觉日志：加 H-221；版本行的枚举加一条；分类「事实记错」33 → 34。
  ACCEPTANCE：pytest 那一格里索引守卫的概括（第三格、全是数字的不算）和守卫输出的引用（guard-20.txt）。
  KNOWN-ISSUES：K-085 第二格把「令牌只在用户名位」那一种分出去。
  更新说明：「改了什么」「重跑」「作者的更正」「没做的」四行里各改一处。
PLAN 不用改（K-079 那一条已经点名四处）。m28 的 README 由 mk28.py 写。一共写五个文件。
不带 --write 只报会不会动；每个文件出口打印「内容变了／没变」。"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
M28 = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/"
TICK_M28 = BT + M28 + BT
MERGE = "1f3f874c"
S7 = "b85a11c3"       # 第四笔；要改的行从它里面取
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
    for rev in (S7,):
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
    return fwd(s, [(line_at(S7, path, key), final)], what, path)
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


# ---------------- 数（从第三次复核的结论里读；结论还没入库的时候读作者的那一份）
P3 = R + "/" + M28 + "reviews/review-3.md"
if not os.path.isfile(P3):
    P3 = "/tmp/r39-review3/review-3.md"
R3 = io.open(P3, encoding="utf-8").read()
assert R3.count("### 阻塞 1") == 1 and R3.count("### 阻塞 2") == 1, "第三次复核的结论里应当有两条阻塞"
assert "## 二、记录不阻塞（6 条）" in R3, "第三次复核的结论里不阻塞应当是 6 条"

# ---------------- work/LOG.md
LP = "work/LOG.md"
H39 = "## 2026-12-12 第 39 轮："
def line_with(s, key):
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (key, len(ls))
    return ls[0]
log = rd(LP)
assert line_with(log, H39) == line_at(S7, LP, H39)
K14A, K14B = "**第一次复核（review-r39a", "**处置（第三次提交）。**"
K14C, K14D = "**第二次复核（review-r39b", "**处置（第四次提交）。**"
K14E, K14F = "**第三次复核（review-r39c", "**处置（第五次提交）。**"
D4 = fix(line_at(S7, LP, K14D), [
    ("不阻塞：§4 另两行（m1-clean-install、m5-demo）的短号也改成 8 位；",
     "不阻塞：§4 的短号只改了 m27、m28 两行，m1-clean-install、m5-demo 两行照旧是 7 位（那一页里只有 7 位；这一句原来写反了，第三次复核指出）；"),
    ("那一格里所有像提交短号的串和所有版本号都要在那一页自己的文件里找得到",
     "第三格里所有像提交短号的串（全是数字的不算）和所有版本号都要在那一页自己的文件里找得到"),
    ("三处小话改掉，docs-r39c.py 里重复的两处原样留着（它是第三次提交跑过的那份）",
     "两处小话改掉；第三处（docs-r39c.py 里重复的 import 和 S5）原样留着（它是第三次提交跑过的那份）"),
    ("仍然不拦（K-084）。",
     "仍然不拦（这几个探针没有单独的缺陷编号；K-084 记的是另一件事——范围测试只钉名单）。"),
    ("没有重跑全量、清单、20 单元、演示。处置之后的那一笔还没有请复核。",
     "没有重跑全量、清单、20 单元、演示。处置之后的那一笔（第四次提交）请了第三次复核，见下面两段。")], "LOG 处置（第四次提交）那一段的五处")
log = swap(log, LP, K14D, D4, "LOG 处置（第四次提交）那一段")
N14E = ("**第三次复核（review-r39c，在 b85a11c3 上；只审 4dd590b5..b85a11c3 这一个提交，外加上一条 3 条必改、5 条不阻塞落没落地；结论文件的修改时间是 03:16）。** "
        "不通过：阻塞合并 2 条、记录不阻塞 6 条（全文和任务书入 m28 的 reviews/review-3.md、review3-prompt.md）。"
        "它先核了第二次复核的 3 条必改都落地，5 条不阻塞里 3 条落地、2 条落了一部分；核过没问题的：范围（scripts 下只有那个测试文件）、三个文档守卫 36 passed、收集数 459、K-055 的四个数重算相同、"
        "幻觉日志 220 条和分类合计、m28 的 SHA256SUMS 核对通过、提交说明和入库的那份逐行相同、没有真令牌；两条守卫的查法用 12 个探针核过，和提交说明、这里写的一致。"
        "阻塞的两条都是第四次提交自己新写的：(1) 更新说明和这里写着「§4 另两行的短号也改成 8 位」，那两行没改、也不该改（那一页里只有 7 位）——和第二次复核必改 1 是同一类：说了做了、其实没做；"
        "(2) mk28.py 把逐例清单本身（14 个串的列表）写进了文件表，写的不是行数，「14 行」这个数没了。"
        "记录不阻塞六条：「四处都写明是哪四处」说过头（m28 的 README 那一处没点名）；K-085 第二格把「令牌只在用户名位」那一种也算进「改了起 git 的方式才会出问题」，其实它靠 clone_kind 挡、和怎么起 git 无关；"
        "ACCEPTANCE 和测试文件的头注释把索引守卫说成「每一行里的」，实际只查第三格；全是数字的短号不查，概括里没提；上一段里「（K-084）」指路不准（那六个探针没有对应的缺陷编号）；"
        "两处小话（docs-r39d.py 开头的说明写「前两段里说过头的四句话」，实际改了三段五句；上一段写「三处小话改掉」，实际两处）。"
        "它没核的：verify-r39.sh、mk28.py 干跑、tdd-19.sh 没重跑；K-085 的重定向情形没有实测；PR 正文没看；48 张截图和真 GitHub 那 3 种没看；全量、清单、20 单元、演示没有跑。")
N14F = ("**处置（第五次提交）。** 阻塞 1：更新说明和上一段里「§4 另两行的短号也改成 8 位」那两句改成实情（只改了 m27、m28 两行；另两行照旧是 7 位，那一页里只有 7 位）。"
        "阻塞 2：mk28.py 里写文件表的那一处改成写行数（原来写的是清单本身），重出这一页；脚本加一道自查——文件表里必须写着「逐例清单是 14 行」。"
        "不阻塞：m28 的 README 里「没测的」那一行点名另外三处，这样四处都点名（脚本加自查）；K-085 第二格把「令牌只在用户名位」那一种分出去（它靠地址的样子挡住，和怎么起 git 无关）；"
        "ACCEPTANCE 那一格和测试文件的头注释改成「第三格里」、写明全是数字的短号不查；上一段里「（K-084）」改成实情、「三处小话」改成两处。"
        "docs-r39d.py 开头说明里那一句不改（它是第四次提交跑过的那份；入库的脚本应当是当时跑的那份），记在这里和这一页的 README 里。"
        "改文档的是 docs-r39e.py（接在前四个脚本后面；要改的行从 b85a11c3 里取）。测试文件只改了头注释；三个文档守卫 36 passed（m28 的 tdd/guard-20.txt）。"
        "没有重跑全量、清单、20 单元、演示。处置之后的那一笔还没有请复核。")
if K14E not in log:
    log = add_paras(log, [N14E, N14F], "LOG 第 39 轮小节后面第三次复核、处置两段")
else:
    log = reline(log, K14E, N14E, "LOG 第 39 轮 第三次复核")
    log = reline(log, K14F, N14F, "LOG 第 39 轮 处置（第五次提交）")
N12 = [line_with(log, k) for k in ("**第十二次复核（review-r38f", "**处置（第十二次的 2 条不阻塞", "**又出的错（第十二次复核指出）。**", "**PR #71 合并和合并后的回测（作者")]
N13 = [line_with(log, k) for k in ("**演示 3 遍在合并后的主线上重跑（作者，", "**K-079 实测（作者，", "**又出的错（这一笔提交之前自己查出来改掉的", "**入库和文档（第二笔）。**")]
N14 = [line_with(log, k) for k in (K14A, K14B, K14C, K14D)]
N15 = [line_with(log, k) for k in (K14E, K14F)]
tail = log.rstrip(NL).split(NL)[-29:]   # 标题 + 十四段，每段前面一个空行
want = [H39 + line_at(S7, LP, H39)[len(H39):]]
for p in N12 + N13 + N14 + N15:
    want += ["", p]
assert tail == want, "LOG 最后应该是第 39 轮小节那一行标题加十四段（隔空行）"
for p in N15:
    even_bold(p, "LOG 新加的两段")
out[LP] = log

# ---------------- 幻觉日志
HP = "docs/product/AI-HALLUCINATION-LOG.md"
hl = rd(HP)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(S7, HP, VK), [("第二次复核之后一条；", "第二次复核之后一条，第三次复核之后一条；")], "版本行"), "幻觉日志版本行（枚举）")
H221 = ("| H-221 | 第 39 轮第三次复核指出（review-r39c，在 b85a11c3 上） | 事实记错 | 第四次提交自己新写的两处："
        "(1) 更新说明和 work/LOG.md 写着「§4 另两行的短号也改成 8 位」，可那两行没改、也不该改（那一页里只有 7 位）——同一个脚本里的断言、提交说明和前一段写的都是「照旧」，同一份文档里前后两段说的相反；"
        "(2) mk28.py 写文件表时把逐例清单本身（str(NLIST)，14 个串的列表）写了出去，不是行数，重出之后 README 那一格里「14 行」这个数没了。"
        "另有几处说大了：「四处都写明是哪四处」（三处点名）；索引守卫「每一行里的」「所有像提交短号的串」（只查第三格；全是数字的不查）；K-085 把「令牌只在用户名位」那一种也算进「改了起 git 的方式才会出问题」 "
        "| 给 mk28.py 打补丁时把 len(NLIST) 写成了 str(NLIST)，重出之后没有读改过的那一行；改文档只改要改的那几句，没有回头读整段、也没有和前一段对着读；写概括（每一行、所有、四处）的时候没有对着代码和产物数 "
        "| 只读审查者：对着 git diff 和产物逐行核；把 str(NLIST) 的产物读出来；用 12 个探针核守卫的查法 "
        "| 第五次提交改掉；mk28.py 加自查（文件表里必须写着行数、「没测的」那一行必须点名四处）；提交前把这一笔新写的每一句对着产物读一遍，同一份文档里前后两段说法要对着读。没有落成通用的工具 "
        "| work/LOG.md 第 39 轮「第三次复核」「处置（第五次提交）」 |")
assert H221.count("|") == 9, H221.count("|")
if "| H-221 |" not in hl:
    hl = insert_after(hl, "| H-220 |", [H221], "H-221")
else:
    hl = reline(hl, "| H-221 |", H221, "H-221")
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
bump("事实记错", (33,), 34)      # H-221
rows = [l for l in hl.split(NL) if re.match("[|] H-[0-9]+ [|]", l)]
cats = 0
for label in ("误操作", "事实记错", "结论下早了", "判据写错", "工具误用"):
    r = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(r) == 1, label
    cats += int(r[0].rsplit("|", 2)[-2].strip())
assert len(rows) == cats == 221, (len(rows), cats)
for l in rows:
    if l.startswith(("| H-220 |", "| H-221 |")):
        assert l.count("|") == 9, ("格数", l[:10], l.count("|"))
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), cats))
out[HP] = hl

# ---------------- ACCEPTANCE
AP = "docs/product/ACCEPTANCE.md"
ac = rd(AP)
PYK = "| " + BT + "python3 -m pytest -q scripts/tests" + BT + " | 每次合并 |"
assert line_at(S7, AP, PYK).count("459 条全过") == 1
ac = swap(ac, AP, PYK, fix(line_at(S7, AP, PYK), [
    ("§4 证据目录索引每一行里的提交短号和版本号要在那一页自己的文件里找得到，不算 reviews/、tdd/",
     "§4 证据目录索引第三格里的提交短号（全是数字的不算）和版本号要在那一页自己的文件里找得到，不算 reviews/、tdd/"),
    ("tdd/guard-19.txt；guard-18.txt 是两条守卫收紧之前的那一遍）",
     "tdd/guard-20.txt；guard-19.txt 是第二次复核之后收紧的那一遍，guard-18.txt 是收紧之前的那一遍）")], "ACCEPTANCE pytest 那一格"), "ACCEPTANCE pytest 那一格（索引守卫的概括、守卫输出的引用）")
# §4 里 m1-clean-install、m5-demo 两行的短号是 7 位：那一页里只有 7 位，写 8 位反而核实不了，照旧不改（第二次复核不阻塞 1、第三次复核阻塞 1）。
for d, s7 in (("m1-clean-install-2026-12-09", "88e63db"), ("m5-demo-2026-12-09", "62ac381")):
    l = line_with(ac, "| " + BT + d + BT + " |")
    assert l.count("repo " + s7 + "；") == 1, (d, l[-60:])
out[AP] = ac

# ---------------- KNOWN-ISSUES
KP = "docs/product/KNOWN-ISSUES.md"
ki = rd(KP)
K85 = fix(line_at(S7, KP, "| K-085 |"), [
    ("后三种以后改了跑 git 的方式（不用 " + BT + "env -i" + BT + "，或者读了用户的配置）才会成为问题",
     "insteadOf、" + BT + "GIT_TRACE" + BT + " 两种以后改了跑 git 的方式（不用 " + BT + "env -i" + BT + "，或者读了用户的配置）才会成为问题；"
     "令牌只在用户名位那一种不在这里——它靠地址的样子挡住，和怎么起 git 无关，要出问题得改掉「失败时不收报错」那一段")], "K-085 第二格")
ki = swap(ki, KP, "| K-085 |", K85, "K-085 第二格（把令牌只在用户名位那一种分出去）")
k79 = line_with(ki, "| K-079 |")
assert "没测的（四处写成一样的：PLAN、work/LOG.md、m28 的 README、这一行）" in k79, "K-079 行要点名四处"
out[KP] = ki

# ---------------- PLAN（不用改；核一下 K-079 那一条还点名四处）
PP = "work/p10-product-polish/PLAN.md"
pl = rd(PP)
assert "没测的（四处写成一样的：这里、work/LOG.md、m28 的 README、KNOWN-ISSUES 的 K-079 行）" in pl

# ---------------- RELEASE-NOTES
RP = "docs-public/RELEASE-NOTES.md"
rn = rd(RP)
RK1 = "- **改了什么**：第 38 轮合并后的回测证据页（m27）"
rn = swap(rn, RP, RK1, fix(line_at(S7, RP, RK1), [
    ("两条新守卫收紧；§4 另两行的短号也改成 8 位。",
     "两条新守卫收紧；§4 另两行（m1-clean-install、m5-demo）照旧是 7 位——那一页里只有 7 位。")], "更新说明「改了什么」"), "更新说明「改了什么」里那一句")
RK2 = "- **重跑**（作者）：PR #71 合并之后"
rn = swap(rn, RP, RK2, fix(line_at(S7, RP, RK2), [
    ("第二次复核之后两条守卫收紧又跑了一遍（36 passed）。",
     "第二次复核之后两条守卫收紧又跑了一遍（36 passed）；第三次复核之后只改了测试文件的头注释，又跑了一遍（36 passed）。")], "更新说明「重跑」"), "更新说明「重跑」里的一句")
RK3 = "- **作者的更正**：AI 幻觉日志在上一节之后又新增一条（H-217"
rn = swap(rn, RP, RK3, fix(line_at(S7, RP, RK3), [
    ("记成 H-220，现在共 220 条。",
     "记成 H-220；第三次复核又指出第四次提交自己新写的两处不实（说改了其实没改；把清单写成了列表），记成 H-221，现在共 221 条。")], "更新说明「作者的更正」"), "更新说明「作者的更正」里的一句")
RK4 = "- **没做的**：入库的验收清单、20 单元没有重跑（代码没动）；K-079"
rn = swap(rn, RP, RK4, fix(line_at(S7, RP, RK4), [
    ("docs-r39c.py 里重复的两处原样留着）；处置之后的那一笔还没有请复核。",
     "docs-r39c.py 里重复的两处原样留着）；第三次复核（review-r39c，在 b85a11c3 上）不通过，阻塞合并 2 条、记录不阻塞 6 条，在本节最后一次提交里处置；处置之后的那一笔还没有请复核。")], "更新说明「没做的」"), "更新说明「没做的」里的一句")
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
