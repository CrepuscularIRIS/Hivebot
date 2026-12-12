#!/usr/bin/env python3
"""第 40 轮的文档（第四个提交，PR #74）：第三个提交的复查（review-r40a，在 1bcc33eb 上）1 条阻塞、2 条不阻塞的处置。
先跑 docs-r40a.py，再跑 docs-r40c.py、docs-r40b.py、docs-r40d.py，最后跑这一个。要改的行从 SA（第三个提交 1bcc33eb）里取；幂等。
用法：docs-r40e.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "1bcc33eb"       # 第 40 轮第三个提交；要改的行从它里面取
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
HP = "docs/product/AI-HALLUCINATION-LOG.md"
CH = subprocess.check_output(["git", "-C", R, "diff", "--name-only", "c9c39f0e", "9cb10cef"]).decode("utf-8").split()
assert len(CH) == 31 and sum(1 for x in CH if x.startswith("work/p10-product-polish/evidence/")) == 21, (len(CH),)
for p in (LP, HP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
log = reline(log, "**处置（第二个提交）。**", fix(line_at(SA, LP, "**处置（第二个提交）。**"), [
    ("(2) 同一行写 bf8fbe82 相对 c9c39f0e「只多了判据脚本 clone 失败那一支、测试和文档」，漏了证据。",
     "(2) 同一行里说 9cb10cef 相对 c9c39f0e「只多了判据脚本 clone 失败那一支、测试和文档」，漏了证据。"),
], "LOG 处置（第二个提交）那一段"), "LOG 第 40 轮 处置（第二个提交）（那一句说的是 9cb10cef）")
log = reline(log, "**处置（第三个提交）。**", fix(line_at(SA, LP, "**处置（第三个提交）。**"), [
    ("这个提交请了复查，结果记在 PR #74 正文里。",
     "第三次复查（review-r40a，在 1bcc33eb 上；结论文件的修改时间是 05:48）：不通过，阻塞 1 条、记录不阻塞 2 条（全文和任务书入 m30 的 reviews/recheck-2.md、recheck40-2-prompt.md）。"
     "上一份 2 条阻塞、4 条不阻塞都落地。它核过：470 passed、218.64s、model_check 15/0、87.87、收集数 470、三个文档守卫 37 passed、幻觉日志 227 条、m30 的 58 个文件和 SHA256SUMS；入库的 verify-r40.sh 在拷贝里跑 PASS。"
     "阻塞的 1 条：上一段和 H-226 把「相对 c9c39f0e 只多了判据脚本 clone 失败那一支、测试和文档」那一句安在 bf8fbe82 头上——那一句说的是 9cb10cef（「31 个改动文件里 21 个是证据」也是 c9c39f0e 到 9cb10cef 的数）。"
     "不阻塞的 2 条：幻觉日志版本行「第 40 轮只读审查之后四条」应是一条；verify-2.out 是三步版核对脚本的输出，入库的脚本是四步版，m30 的 README 把它们放在一起说、出处写得不够细。"
     "它没核的：1bcc33eb 自己的全量和清单、PR 正文、H-227 说的那次假 FAIL 的输出（库里没有原件）。"),
], "LOG 处置（第三个提交）那一段"), "LOG 第 40 轮 处置（第三个提交，补上第三次复查）")
N40I = ("**处置（第四个提交）。** 那一句改成说的是 9cb10cef；幻觉日志版本行的枚举改准（第 40 轮只读审查之后一条，第二次复查之后两条，第三次复查之后一条）；"
        "m30 另收四步版核对脚本在 1bcc33eb 上的输出 verify-3.out，README 里写明两份输出各是哪一版脚本、在哪个提交上出的。"
        "这个脚本里加了一道自查：新写的段落里引的「31 个改动文件里 21 个是证据」用 git diff --name-only c9c39f0e 9cb10cef 现算。幻觉日志新增 H-228（事实记错 37 到 38，共 228）。"
        "这个提交请了复查，结果记在 PR #74 正文里。")
even_bold(N40I, "N40I")
if "**处置（第四个提交）。**" not in log:
    assert log.rstrip(NL).endswith(line_with(log, "**处置（第三个提交）。**")), "LOG 的最后一段不是「处置（第三个提交）」"
    log = add_paras(log, [N40I], "LOG 第 40 轮 处置（第四个提交）一段")
else:
    log = reline(log, "**处置（第四个提交）。**", N40I, "LOG 第 40 轮 处置（第四个提交）")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
H226 = ("| H-226 | 第 40 轮第二个提交的复查指出（review-r40a，在 bf8fbe82 上） | 事实记错 | 三处：(1) ACCEPTANCE 的 pytest 行里，第 40 轮多的那两条插在「这些之后在 ed3b560e 上跟着全量整遍跑过」前面，读起来像第 40 轮的测试也在 ed3b560e 上跑过"
        "（它们是后来才有的；470 条是在 bf8fbe82 上整遍跑过的）；(2) 同一行里说 9cb10cef 相对 c9c39f0e「只多了判据脚本 clone 失败那一支、测试和文档」，漏了证据（31 个改动文件里 21 个是证据）；"
        "(3) 连带 PLAN 和更新说明里「都在第二个提交里改掉」——上一份阻塞的第 2 条只改了一半 "
        "| 往一行里插新句子时只看了新句子，没有回读整行的先后；写「只多了什么」时没有回看 diff --stat；写「都改掉了」时没有逐条对回上一份的清单 "
        "| 只读审查者：回读整行、对 diff --stat、逐条对清单 "
        "| 第三个提交：两条挪到 ed3b560e 那句后面并写明 470 条在哪跑过；补上「证据」；「都改掉了」改成逐条写清哪一笔改的（这一行里把那句安在 bf8fbe82 头上是第四个提交改的，见 H-228） "
        "| work/LOG.md 第 40 轮「处置（第二个提交）」「处置（第三个提交）」；m30 的 reviews/recheck-1.md |")
H228 = ("| H-228 | 第 40 轮第三个提交的复查指出（review-r40a，在 1bcc33eb 上） | 事实记错 | work/LOG.md 第 40 轮「处置（第二个提交）」和 H-226 把 ACCEPTANCE 那一行里「相对 c9c39f0e 只多了判据脚本 clone 失败那一支、测试和文档」那一句安在 bf8fbe82 头上——那一句说的是 9cb10cef；"
        "括号里「31 个改动文件里 21 个是证据」也是 c9c39f0e 到 9cb10cef 的数（bf8fbe82 是 65 个文件、55 个证据） "
        "| 转述复查意见时把「第二个提交改的那一行」和「那一行说的是哪个提交」混在一起，没有回去读那一行的上下文 "
        "| 只读审查者：对着 ACCEPTANCE 那一行和 git diff --stat 核 "
        "| 第四个提交：两处各改一个词；docs-r40e.py 里引的文件数用 git diff --name-only 现算 "
        "| work/LOG.md 第 40 轮「处置（第三个提交）」「处置（第四个提交）」；m30 的 reviews/recheck-2.md |")
for h in (H226, H228):
    assert h.count("|") == 9, (h[:12], h.count("|"))
hl = reline(hl, "| H-226 |", H226, "H-226（那一句说的是 9cb10cef）")
if "| H-228 |" not in hl:
    hl = insert_after(hl, "| H-227 |", [H228], "H-228")
else:
    hl = reline(hl, "| H-228 |", H228, "H-228")
hl = bump(hl, "事实记错", (37,), 38)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("第 40 轮只读审查之后四条，复查之后两条；", "第 40 轮只读审查之后一条，第二次复查之后两条，第三次复查之后一条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 228, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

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
