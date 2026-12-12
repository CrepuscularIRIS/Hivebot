#!/usr/bin/env python3
"""第 40 轮的文档（第五个提交，PR #74）：第四个提交的复查（review-r40a，在 8420f345 上）1 条阻塞、1 条不阻塞的处置。
先跑 docs-r40a.py，再跑 docs-r40c.py、docs-r40b.py、docs-r40d.py、docs-r40e.py，最后跑这一个。要改的行从 SA（第四个提交 8420f345）里取；幂等。
用法：docs-r40f.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "8420f345"       # 第 40 轮第四个提交；要改的行从它里面取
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
PP = "work/p10-product-polish/PLAN.md"
RV = M30 + "reviews/"
import hashlib
def sha16(b): return hashlib.sha256(b).hexdigest()[:16]
def nlines(b): return b.decode("utf-8").count(NL)
# 第 39 轮那份复查结论必须原样在库（H-229：第四个提交把它盖掉了）；这一轮的两份各在不重名的路径上
OLD = io.open(R + "/" + RV + "recheck-2.md", "rb").read()
assert sha16(OLD) == "7f31e574fdff8b17" and nlines(OLD) == 39, (sha16(OLD), nlines(OLD))
assert OLD == subprocess.check_output(["git", "-C", R, "show", "1bcc33eb:" + RV + "recheck-2.md"]), "reviews/recheck-2.md 不是 1bcc33eb 里那一份"
NEW = io.open(R + "/" + RV + "recheck40-2.md", "rb").read()
assert sha16(NEW) == "19b453baba09175d" and nlines(NEW) == 50, (sha16(NEW), nlines(NEW))
R3 = io.open(R + "/" + RV + "recheck40-3.md", "rb").read()
assert sha16(R3) == "3a251e14c46ffb8f" and nlines(R3) == 46, (sha16(R3), nlines(R3))
for p in (LP, HP, PP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
K3, K4, K5 = "**处置（第三个提交）。**", "**处置（第四个提交）。**", "**处置（第五个提交）。**"
K39 = "**收第 39 轮的尾（复查、PR #73 合并；作者）。**"
log = reline(log, K3, fix(line_at(SA, LP, K3), [
    ("（全文和任务书入 m30 的 reviews/recheck-2.md、recheck40-2-prompt.md）", "（全文和任务书入 m30 的 reviews/recheck40-2.md、recheck40-2-prompt.md）"),
], "LOG 处置（第三个提交）那一段"), "LOG 第 40 轮 处置（第三个提交）（复查文件的路径改准）")
check_cited(line_with(log, K3), "m30", {"recheck40-2.md", "recheck40-2-prompt.md"}, "第三次复查引的文件")
check_cited(line_with(log, K39), "m30", {"recheck-2.md", "recheck2-prompt.md"}, "第 39 轮那份复查引的文件")
N40J = ("**处置（第四个提交）。** 那一句改成说的是 9cb10cef；幻觉日志版本行的枚举改准（第 40 轮只读审查之后一条，第二次复查之后两条，第三次复查之后一条）；"
        "m30 另收四步版核对脚本在 1bcc33eb 上的输出 verify-3.out，README 里写明两份输出各是哪一版脚本、在哪个提交上出的（这一条是 mk30.py 改的；前两条是 docs-r40e.py 改的）。"
        "docs-r40e.py 里加了一道自查：新写的段落里引的「31 个改动文件里 21 个是证据」用 git diff --name-only c9c39f0e 9cb10cef 现算。幻觉日志新增 H-228（事实记错 37 到 38，共 228）。"
        "第四次复查（review-r40a，在 8420f345 上；结论文件的修改时间是 05:58）：不通过，阻塞 1 条、记录不阻塞 1 条（全文和任务书入 m30 的 reviews/recheck40-3.md、recheck40-3-prompt.md）。"
        "上一份 1 条阻塞、2 条不阻塞都落地。它核过：这一笔只动 11 个文件、都在文档和 m30（文档 2 个、m30 9 个）；入库的 verify-r40.sh（五步）在拷贝里重放 PASS，六个文档逐字节相同，m30 重出一致（92 行、62 个文件）；"
        "verify-2.out、verify-3.out 和入库脚本三个版本的描述准确；幻觉日志 228 条、分类合计 228；H-228 引的 31、21、65、55 四个数；对第三次复查的转述和原件一致、任务书逐字节相同；三个文档守卫 37 passed；m1、m26 到 m30 六个目录 sha256sum -c 都是 rc=0；收集 470。"
        "阻塞的 1 条：把第三次复查入 m30 的 reviews/ 时，cp 到了 reviews/recheck-2.md——那个路径上是 review-r39c 对 3f4d5fab 的复查结论（39 行，「通过」，收第 39 轮的尾时入库的），旧文件被盖掉；"
        "m30 的 README 文件表又把 recheck2-prompt.md（3f4d5fab 那次复查的任务书）标成这一次的任务书。"
        "不阻塞的 1 条：「哪个脚本做的」两处不准（README 的「都在第四个提交里改掉（patches/docs-r40e.py）」；这里上一版写的「这个脚本里加了一道自查」，前文指的是核对脚本，自查在 docs-r40e.py）。"
        "它没核的：8420f345 自己的全量和清单、PR 正文、verify-3.out 是哪一版脚本在哪个检出上出的（只核了步骤和数据同 1bcc33eb 相符）。")
even_bold(N40J, "N40J")
assert K4 in log, "LOG 里没有「处置（第四个提交）」"
log = reline(log, K4, N40J, "LOG 第 40 轮 处置（第四个提交，补上第四次复查）")
check_cited(line_with(log, K4), "m30", {"recheck40-3.md", "recheck40-3-prompt.md"}, "第四次复查引的文件")
N40K = ("**处置（第五个提交）。** 阻塞的那一条：从 1bcc33eb 取回 m30 的 reviews/recheck-2.md（review-r39c 对 3f4d5fab 的复查结论；39 行，sha256 前 16 位 7f31e574fdff8b17，和第 39 轮留下的原件相同），"
        "这一轮的第三次复查改名 reviews/recheck40-2.md（50 行）；m30 的 README 文件表、这里「处置（第三个提交）」那一段和 H-228 里引的路径跟着改。"
        "根因：mk30.py 的 REV 里同一个键写了两遍，后一个盖住前一个；它原来的自查只比文件名的集合，看不出。"
        "防再犯两道，都在入库的脚本里：mk30.py 给 reviews/ 里的每个文件记下入库时的 sha256 前 16 位，每次重出 README 都逐个核对，起跑时还查自己的字典字面量里有没有重复的键；"
        "入库脚本 build-40e.sh 往 reviews/ 里放新文件之前，先查目标路径在 HEAD 和工作区里都不存在。两道自查对着真实出过的那一次各试了一遍，都响（m30 的 tdd/guard-30.txt，脚本 patches/guard-30.sh）。"
        "入库的旧脚本 docs-r40e.py 没有改：它是第四个提交实际跑的样子，引错的路径由 docs-r40f.py 改正，README 的文件表里写明。"
        "不阻塞的那一条：两处「哪个脚本做的」改准。m30 另收 8420f345 的干净检出上五步版核对的输出（verify-4.out）和三个文档守卫的输出（guards-4.txt）。"
        "幻觉日志新增 H-229（误操作 7 到 8）、H-230（事实记错 38 到 39），共 230。这个提交请了复查，结果记在 PR #74 正文里。")
even_bold(N40K, "N40K")
if K5 not in log:
    assert log.rstrip(NL).endswith(line_with(log, K4)), "LOG 的最后一段不是「处置（第四个提交）」"
    log = add_paras(log, [N40K], "LOG 第 40 轮 处置（第五个提交）一段")
else:
    log = reline(log, K5, N40K, "LOG 第 40 轮 处置（第五个提交）")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
VK = "> **版本行**"
SK = "**造成真实世界副作用的有"
assert sha16(io.open(R + "/" + RV + "recheck-2.md", "rb").read()) == "7f31e574fdff8b17"
hl = reline(hl, "| H-228 |", fix(line_at(SA, HP, "| H-228 |"), [("m30 的 reviews/recheck-2.md |", "m30 的 reviews/recheck40-2.md |")], "H-228 的出处"), "H-228（出处里的路径改准）")
H229 = ("| H-229 | 第 40 轮第四个提交的复查指出（review-r40a，在 8420f345 上） | 误操作 | 把第三次复查的结论入 m30 的 reviews/ 时直接 cp 到 reviews/recheck-2.md——这个路径上是 review-r39c 对 3f4d5fab 的复查结论（39 行，「通过」，收第 39 轮的尾时入库的），旧文件被盖掉，第四个提交把它发到了 PR 分支；"
        "m30 的 README 文件表又把 recheck2-prompt.md（3f4d5fab 那次复查的任务书）标成这一次的任务书；README 和 work/LOG.md 里引这个路径证明 3f4d5fab 的复查通过的那两句，指向的已经不是那份文件 "
        "| cp 之前没有看目标路径上有没有文件；两轮的复查都叫「第二份复查」，按自己这一轮的序号起名，没有看目录里已有的名字；mk30.py 的 REV 字典里同一个键写了两遍（后一个盖住前一个），自查只比文件名的集合，看不出 "
        "| 只读审查者：对上一个提交里同一路径的内容、核文件表和目录 "
        "| 旧内容在 1bcc33eb 里还在，没有丢，PR 没有合并；第五个提交取回旧文件、这一轮的改名 recheck40-2.md，各处引用跟着改；mk30.py 给 reviews/ 的每个文件记 sha256 并在重出时核对、查重复的键，入库脚本放新文件之前先查目标路径 "
        "| work/LOG.md 第 40 轮「处置（第四个提交）」「处置（第五个提交）」；m30 的 reviews/recheck40-3.md |")
H230 = ("| H-230 | 第 40 轮第四个提交的复查指出（review-r40a，在 8420f345 上） | 事实记错 | 两处「哪个脚本做的」不准：m30 的 README 写第三次复查的 3 条「都在第四个提交里改掉（patches/docs-r40e.py）」，"
        "其中 verify-2.out 和入库脚本不是同一版那一条是 mk30.py 改的（README 的说明和新收的 verify-3.out）；work/LOG.md 写「这个脚本里加了一道自查」，前文指的是核对脚本 verify-r40.sh，自查在 docs-r40e.py 里 "
        "| 写「处置」时把一笔的改动笼统归到主要的那个脚本，没有逐条对回是哪个脚本改的 "
        "| 只读审查者：逐条对 patches/ 里的脚本 "
        "| 第五个提交：两处改准 "
        "| work/LOG.md 第 40 轮「处置（第四个提交）」「处置（第五个提交）」；m30 的 README、reviews/recheck40-3.md |")
for h in (H229, H230):
    assert h.count("|") == 9, (h[:12], h.count("|"))
if "| H-229 |" not in hl:
    hl = insert_after(hl, "| H-228 |", [H229, H230], "H-229、H-230")
else:
    hl = reline(hl, "| H-229 |", H229, "H-229")
    hl = reline(hl, "| H-230 |", H230, "H-230")
hl = bump(hl, "事实记错", (38,), 39)
hl = bump(hl, "误操作", (7,), 8)
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("第三次复查之后一条；", "第三次复查之后一条，第四次复查之后两条；")], "版本行"), "幻觉日志版本行（枚举）")
hl = reline(hl, SK, fix(line_at(SA, HP, SK), [("有三条**：", "有四条**："),
    ("找不回来）。H-153", "找不回来）、H-229（把盖掉了上一轮复查结论的文件发到了还没合并的 PR 分支上；旧内容在历史里还在，合并之前改回）。H-153")], "副作用那一句"), "幻觉日志 副作用那一句（加 H-229）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 230, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- PLAN
PK = "第三个提交的复查结果记在 PR #74 正文里。"
out[PP] = swap(out[PP], PP, PK, fix(line_at(SA, PP, PK), [(PK,
    "第三个提交的复查（review-r40a，在 1bcc33eb 上）不通过，阻塞 1 条、不阻塞 2 条，第四个提交处置；"
    "第四个提交的复查（在 8420f345 上）不通过，阻塞 1 条（入 m30 的 reviews/ 时盖掉了第 39 轮那份复查结论）、不阻塞 1 条，第五个提交处置（取回、改名、入库的脚本加两道自查）；"
    "第五个提交的复查结果记在 PR #74 正文里。")], "PLAN 第 40 轮的收尾一行"), "PLAN 第 40 轮的收尾一行")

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
