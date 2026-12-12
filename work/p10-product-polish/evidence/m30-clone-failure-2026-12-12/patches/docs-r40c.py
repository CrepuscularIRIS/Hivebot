#!/usr/bin/env python3
"""第 40 轮的文档（第二个提交，PR #74）：只读审查（review-r40a，在 9cb10cef 上）4 条阻塞、6 条不阻塞的处置里，改文档的那一部分。
先跑 docs-r40a.py（第一笔），再跑这一个，最后跑 docs-r40b.py（全量、清单、只读审查两段）。要改的行从 SA（第一笔 9cb10cef）里取；幂等。
用法：docs-r40c.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "9cb10cef"       # 第 40 轮第一笔；要改的行从它里面取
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

def amend(s, key, pairs, what):
    """把带着 key 的那一行按 pairs 改（每个旧文本在那一行里正好一个）。已经是改完的样子（旧文本都不在、新文本都在）就算「已有」。
    这一行后面 docs-r40b.py 还要接着改，所以不从 SA 取整行（那个脚本跑过之后整行就不一样了，再干跑这一遍要能认出「已有」）。"""
    cur = line_with(s, key)
    olds = [cur.count(o) for o, _ in pairs]
    if all(c == 1 for c in olds):
        final = cur
        for o, n in pairs:
            final = final.replace(o, n)
        note("已改", what)
        return s.replace(cur, final)
    assert all(c == 0 for c in olds), (what, "有的旧文本在、有的不在", olds)
    for o, n in pairs:
        assert cur.count(n) == 1, (what, "新文本不在这一行里", n[:30])
    note("已有", what)
    return s
LP = "work/LOG.md"
HP = "docs/product/AI-HALLUCINATION-LOG.md"
AP = "docs/product/ACCEPTANCE.md"
PP = "work/p10-product-polish/PLAN.md"
RP = "docs-public/RELEASE-NOTES.md"
KP = "docs/product/KNOWN-ISSUES.md"

for p in (LP, HP, AP, PP, RP, KP):
    out[p] = rd(p)

# ---------------- work/LOG.md：第一笔里说错的几处
log = out[LP]
log = reline(log, "**K-085 修掉（作者；", fix(line_at(SA, LP, "**K-085 修掉（作者；"), [
    ("测试：" + T("clone_source_test.py") + " 从 29 条到 38 条，新加的 9 条对着没改的代码全红（red-20.txt：库函数不存在、两份脚本不问），改完 38 passed、7 subtests（green-20.txt）。",
     "测试：" + T("clone_source_test.py") + " 从 29 条到 39 条。第一笔对着没改的代码跑是 9 failed、33 passed、3 subtests（red-20.txt）：红的是 6 条新测试（按失败数计 8，含两处子测试）和 1 条改过的旧测试，"
     "另 3 条新测试本来就是绿的；改完 38 passed、7 subtests（green-20.txt）。第二个提交又多 1 条（目录也不安全；red-21.txt 那一遍 1 failed、38 passed），39 passed、7 subtests（green-21.txt）。"),
    ("报错文本用的是第 39 轮 K-079 实测留下的 git 原样输出（m28 的 k079/http-redirect/stderr.txt 等），「服务器重定向到带令牌的地址」这一种在测试里是真的 git 报错；仓库不存在、口令不对两种报错照样收。",
     "报错文本用的是第 39 轮 K-079 实测留下的 git 原样输出（m28 的 k079/http-redirect/stderr.txt 等）——那一份的原地址自己带着令牌，是近亲；"
     "原地址不带令牌、服务器把它重定向过去之后又失败的那一种，只读审查者用真 git 补造了 301、302 两种，令牌同样不进输出（m30 的 reviews/review-1.md）。仓库不存在、口令不对两种报错照样收。"),
    ("路径段里带令牌的地址看不出来，没有防护（KNOWN-ISSUES 的 K-085 留档里写明）。",
     "规则只看报错里地址的样子，收不住的照实记着（KNOWN-ISSUES 的 K-085 留档里写明）：路径段里带令牌的地址看不出来；服务器在报错正文里回显令牌（不是地址的一部分）的收不住；"
     "报错里只要有一处像带令牌的地址，整段报错都不收（git 的「unable to update url base from redirection」现在一律不收）。clone 成功时 git 的「warning: redirecting to …」留在 steps/00-clone.txt 里，不进日志。"),
], "LOG K-085 那一段"), "LOG 第 40 轮 K-085 修掉（审查之后改准）")
log = reline(log, "**K-084 钉住（作者；", fix(line_at(SA, LP, "**K-084 钉住（作者；"), [
    ("在一份拷贝里做的变异：让那条只查 docs/product，或者让 problems() 对这两个文件不读表，这条守卫都红；还原之后过。三个文档守卫 37 passed（guard-21.txt）。",
     "只读审查指出「钉住那一条用的就是这一份范围」只在源代码里找字样不够（切成空列表、加 skip 都能骗过）：第二个提交改成直接调那一条测试——读的时候塞了坏表，它必须抛 AssertionError、话里提到这两个文件；"
     "它要是被 skip 了，直接调会抛 SkipTest、整条会被记成「跳过」，所以接住它判不过。在一份拷贝里做的变异（m30 的 patches/mut-20.sh）四种：只查 docs/product；对这两个文件不读表；把查出来的问题切成空列表；给那一条加 skip——"
     "这条守卫都红，还原之后过（tdd/mut-21.txt；第一笔只有前两种，mut-20.txt）。三个文档守卫 37 passed（guard-21.txt）。"),
], "LOG K-084 那一段"), "LOG 第 40 轮 K-084 钉住（审查之后改准）")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
H225 = ("| H-225 | 第 40 轮只读审查指出（review-r40a，在 9cb10cef 上） | 事实记错 | 第一笔的文档里有四处和事实对不上：(1) work/LOG.md、m30 的 README 和提交说明写「新加的 9 条对着没改的代码全红」，"
        "red-20.txt 实际是 9 failed、33 passed（红的是 6 条新测试加 1 条改过的旧测试，另 3 条新测试本来就是绿的）；(2) ACCEPTANCE 写那 9 条「在三个文档守卫里跑过」，它们不在那三个文件里；"
        "(3) PLAN 里 K-084 一行开着、一行勾了；(4) ac1-lib.sh 的判断加了要认 clone_stderr_safe，报错话没改 "
        "| 写「全红」时没有回读 red-20.txt 的失败名单，把「9 failed」当成「9 条新测试都红」；写守卫那句时把「跟着全量跑过」和「在三个文档守卫里跑过」混了；改 PLAN 时只加了新行、没回去勾旧行；改判断时没顺手改报错话 "
        "| 只读审查者：对着输出文件、测试名单和 PLAN 逐处核 "
        "| 第二个提交：四处都改掉；引「几条红」的话改成照失败名单数 | work/LOG.md 第 40 轮「K-085 修掉」「只读审查」「处置」；" + T(M30 + "reviews/review-1.md") + " |")
assert H225.count("|") == 9, H225.count("|")
if "| H-225 |" not in hl:
    hl = insert_after(hl, "| H-224 |", [H225], "H-225")
else:
    hl = reline(hl, "| H-225 |", H225, "H-225")
hl = bump(hl, "事实记错", (35,), 36)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("写第 40 轮的变异驱动时一条；", "写第 40 轮的变异驱动时一条，第 40 轮只读审查之后四条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 225, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- ACCEPTANCE
ac = out[AP]
PYROW = "| " + T("python3 -m pytest -q scripts/tests")
ac = amend(ac, PYROW, [
    ("第 40 轮多了 10 条：clone 失败时报错里的令牌 9 条", "第 40 轮多了 11 条：clone 失败时报错里的令牌 10 条"),
    ("；第 40 轮又多 1 条（PLAN 和更新说明真的被查，K-084），和 " + T("clone_source_test.py") + " 多的 9 条一起在三个文档守卫里跑过（37 passed，" + T(M30 + "tdd/guard-21.txt") + "）；",
     "；第 40 轮又多 1 条（PLAN 和更新说明真的被查，K-084），在三个文档守卫里跑过（37 passed，" + T(M30 + "tdd/guard-21.txt") + "）；" +
     T("clone_source_test.py") + " 多的那几条是在它自己那一遍里跑过的（39 passed，" + T(M30 + "tdd/green-21.txt") + "）；"),
], "ACCEPTANCE pytest 行（审查之后改准）")
out[AP] = ac

# ---------------- KNOWN-ISSUES
ki = out[KP]
ki = swap(ki, KP, "| K-085 |", fix(line_at(SA, KP, "| K-085 |"), [
    ("。路径段里带令牌的地址看不出来，没有防护 |",
     "。规则只看报错里地址的样子，收不住的照实记着：路径段里带令牌的地址看不出来；服务器在报错正文里回显令牌（不是地址的一部分）的收不住；报错里只要有一处像带令牌的地址，整段报错都不收"
     "（git 的「unable to update url base from redirection」现在一律不收）。clone 成功时 git 的「warning: redirecting to …」留在 steps/00-clone.txt 里，不进日志 |"),
], "KNOWN-ISSUES K-085"), "KNOWN-ISSUES 第三节 K-085 那一行（收不住的几种）")
ki = swap(ki, KP, "| K-084 |", fix(line_at(SA, KP, "| K-084 |"), [
    ("两种改法在拷贝里试过，都红（" + T(M30 + "tdd/mut-20.txt") + "）", "只读审查之后改成直接调那一条测试（切成空列表、加 skip 都过不了）；四种改法在拷贝里试过，都红（" + T(M30 + "tdd/mut-21.txt") + "）"),
], "KNOWN-ISSUES K-084"), "KNOWN-ISSUES 第三节 K-084 那一行")
out[KP] = ki

# ---------------- PLAN
pl = out[PP]
pl = swap(pl, PP, "- [ ] K-084（第 38 轮第六次复核之后记，没修）",
          fix(line_at(SA, PP, "- [ ] K-084（第 38 轮第六次复核之后记，没修）"), [("- [ ] K-084（第 38 轮第六次复核之后记，没修）", "- [x] K-084（第 38 轮第六次复核之后记，没修；第 40 轮钉住，见下面那一条）")], "PLAN 旧的 K-084 那一行"),
          "PLAN 旧的 K-084 那一行（勾上）")
pl = swap(pl, PP, "- [x] K-085（第 38 轮记，第 40 轮修掉，PR #74）",
          fix(line_at(SA, PP, "- [x] K-085（第 38 轮记，第 40 轮修掉，PR #74）"), [
              ("先红后绿（" + T(M30 + "tdd/") + "：red-20 9 failed、green-20 38 passed）；用的报错是 K-079 留下的原样输出。路径段里带令牌的地址看不出来，没有防护。",
               "先红后绿（" + T(M30 + "tdd/") + "：red-20 9 failed——红的是 6 条新测试加 1 条改过的旧测试；green-21 39 passed）；用的报错是 K-079 留下的原样输出（近亲），"
               "原地址不带令牌、服务器重定向过去的那一种只读审查者用真 git 补造过。收不住的几种见 KNOWN-ISSUES 的 K-085 留档。"),
          ], "PLAN K-085 那一行"), "PLAN K-085 那一行（审查之后改准）")
pl = swap(pl, PP, "- [x] K-084（第 38 轮记，第 40 轮钉住，PR #74）",
          fix(line_at(SA, PP, "- [x] K-084（第 38 轮记，第 40 轮钉住，PR #74）"), [
              ("让那条只查 docs/product、或者让 problems() 对这两个文件不读表，都红（" + T(M30 + "tdd/mut-20.txt") + "）。",
               "只读审查之后改成直接调那一条测试（它被 skip 也判不过）；四种变异都红（" + T(M30 + "tdd/mut-21.txt") + "）。"),
          ], "PLAN K-084 那一行"), "PLAN K-084 那一行（审查之后改准）")
out[PP] = pl

# ---------------- RELEASE-NOTES
rn = out[RP]
rn = swap(rn, RP, "- **改了什么**：" + T("scripts/lib/clone-source.sh") + " 多一个函数",
          fix(line_at(SA, RP, "- **改了什么**：" + T("scripts/lib/clone-source.sh") + " 多一个函数"), [
              ("多一个函数 " + T("clone_stderr_safe") + "；", "多一个函数 " + T("clone_stderr_safe") + "（不是普通文件、读不到、grep 自己出错都算不安全）；"),
              (" 从 29 条到 38 条，新加的用的是第 39 轮 K-079 实测留下的 git 原样报错。",
               " 从 29 条到 39 条，新加的 10 条用的是第 39 轮 K-079 实测留下的 git 原样报错（近亲）；原地址不带令牌、服务器重定向过去的那一种，只读审查者用真 git 补造了 301、302 两种。"),
          ], "更新说明「改了什么」"), "更新说明「改了什么」（审查之后改准）")
rn = swap(rn, RP, "- **对你的影响**：装了 SuperAgent 增强包的用户看不到变化",
          fix(line_at(SA, RP, "- **对你的影响**：装了 SuperAgent 增强包的用户看不到变化"), [
              ("动的是我们自己的判据脚本和测试。只有一种情况的结果变了",
               "动的是我们自己的判据脚本和测试。规则只看报错里地址的样子：服务器在报错正文里回显令牌（不是地址的一部分）的收不住；报错里只要有一处像带令牌的地址，整段报错都换成那一句。"
               "只有一种情况的结果变了"),
          ], "更新说明「对你的影响」"), "更新说明「对你的影响」（收不住的两种）")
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
