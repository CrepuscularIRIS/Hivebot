#!/usr/bin/env python3
"""第 42 轮的文档（PR #76 第五个提交）：入库的核对脚本 verify-r42.sh 期望参数改正的记录；入库脚本加「提交之前先核对」；H-241。
要改的行从 SA（PR #76 第四个提交 7576d57f）里取；m32 要先重出；幂等。先跑 docs-r42a.py、docs-r42b.py，最后跑这一个。
用法：docs-r42c.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "7576d57f"       # 要改的行从它里面取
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
M32 = "work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/"
def m32(p): return io.open(R + "/" + M32 + p, encoding="utf-8").read()
DIRS["m32"] = M32
V = m32("patches/verify-r42.sh")
assert V.index('grep -qF "$N：rc=0；$3" "$O/line.txt"') > 0 and '$N：rc=0；$2"' not in V     # 改正之后才写这一段
assert "提交之前先核对" in m32("patches/build-42.sh")
for p in (LP, HP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
KC = "**更正（第五个提交）。** "
FIX = (KC + "第四个提交（7576d57f）入库的 verify-r42.sh 第 17 行把期望写成了第 2 个参数（「严跑」「干跑」）而不是第 3 个（期望的那一行）：严跑的两步对不上，干跑的两步碰巧对得上（干跑那一行的开头正好是期望的前缀），整遍必然 FAIL——在那个提交的干净检出上跑出来的（四步的输出、五个文档逐字节相同、mk32 重出、还原都对，只有结论是 FAIL）。"
       "这是两天里第二次把坏的核对脚本提交进去（上一次是 b76d0504，第 41 轮）：两次都是提交之后才在干净检出上跑出来。改正之外加一道闸：入库脚本在暂存之后、提交之前，把暂存的树做成一个临时提交、开一个一次性的干净检出，在里面跑一遍入库的核对脚本，不过就不让提交。"
       "记成 H-241（判据写错 79 到 80），共 241。这个提交请了复查，结果记在 PR #76 正文里。")
even_bold(FIX, "FIX")
if any(l.startswith(KC) for l in log.split(NL)):
    log = reline(log, KC, FIX, "LOG 第 42 轮 更正（第五个提交）")
else:
    assert log.rstrip(NL).endswith(line_with(log, "**处置（第三个和第四个提交）。** "))     # 这一节最后一段
    log = add_paras(log, [FIX], "LOG 第 42 轮 更正一段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
H241 = ("| H-241 | 第 42 轮第一笔，第四个提交之后在干净检出上核对时查出（作者） | 判据写错 | 入库的 verify-r42.sh 第 17 行把期望写成了第 2 个参数（「严跑」「干跑」）而不是第 3 个：step 函数的参数从两个改成三个时只改了调用，没改函数体——严跑的两步对不上，干跑的两步碰巧对得上（干跑那一行的开头正好是期望的前缀），整遍必然 FAIL（四步本身的输出都对） "
        "| 改了函数签名没有回头改函数体；更根上：核对脚本没有在干净检出上先跑一遍就提交（和 b76d0504 同一种毛病，两天里第二次） | 自己：提交之后在干净检出上跑核对脚本，结论 FAIL | 第五个提交：改正；入库脚本加一道闸——暂存之后、提交之前，在一次性的干净检出里跑一遍核对脚本，不过就不让提交 | work/LOG.md 第 42 轮「更正（第五个提交）」；m32 的 patches/verify-r42.sh、build-42.sh |")
assert H241.count("|") == 9, H241.count("|")
if "| H-241 |" not in hl:
    hl = insert_after(hl, "| H-240 |", [H241], "H-241")
else:
    hl = reline(hl, "| H-241 |", H241, "H-241")
hl = bump(hl, "判据写错", (79,), 80)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("第 42 轮第一笔的只读审查之后五条；", "第 42 轮第一笔的只读审查之后五条，第四个提交之后自己又查出一条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 241, (len(rows), cats)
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
