#!/usr/bin/env python3
"""第 43 轮的第四个文档提交（PR #77 第六个提交）：第五个提交的复查（review43-2，在 a8f2b8ca 上）6 条不阻塞的处置——mut-5 改对（第一版是语法错）、
改法记录可以重跑、几句说明改准；work/LOG.md 加两段，幻觉日志 H-263、H-264（共 264），PLAN 两行跟上。
要改的行从 SA（a8f2b8ca，第五个提交）里取；m34 要先按第六个提交重出；数从 m34 的文件里读。
用法：docs-r43d.py <检出> [--write] [--strict-first]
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
SA = "a8f2b8ca"      # 要改的行从它里面取
# ---------------- 这一笔自己的常量和读数
SIXD = "a8f2b8ca"      # 第五个提交（复查对象）；要改的行从它里面取（SA）
FOUR = "a695af73"
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
R34 = m34("README.md")
assert "### 7.1 复查（review43-2，在 " + T(SIXD) + " 上；只核第五个提交）" in R34 and T("mut/mut-5-first.txt") in R34 and T("reviews/review43-2.md") in R34 and T("patches/patch-r43a.py") in R34, "m34 要先按第六个提交重出"
REDL = m34("mut/red.txt").rstrip(NL).split(NL)
REDN = sum(1 for l in REDL if l.startswith("FAILED"))
MUTN = {n: sum(1 for l in m34("mut/mut-" + str(n) + ".txt").rstrip(NL).split(NL) if l.startswith("FAILED")) for n in range(7)}
assert REDN == 9 and [MUTN[n] for n in range(7)] == [0, 5, 5, 3, 1, 1, 1], (REDN, MUTN)
MUTS = {n: [l for l in m34("mut/mut-" + str(n) + ".txt").rstrip(NL).split(NL) if l.startswith("语法检查：")][0] for n in range(7)}
assert all(v.endswith("输出里没有 SyntaxError") for v in MUTS.values()), MUTS
M5L = m34("mut/mut-5-first.txt").rstrip(NL).split(NL)
M5 = dict(red=sum(1 for l in M5L if l.startswith("FAILED")), syn=[l for l in M5L if l.startswith("语法检查：")][0], summ=[l for l in M5L if " passed" in l or " failed" in l][-1])
assert M5["red"] == 4 and "Unexpected token" in M5["syn"] and M5["summ"].startswith("4 failed"), M5
M0 = [l for l in m34("mut/mut-0.txt").rstrip(NL).split(NL) if " passed" in l][-1]; assert M0.startswith("36 passed"), M0
RL2 = m34("reviews/review43-2.md").count(NL)
assert RL2 == 79 and m34("reviews/review43-2.md").startswith("通过；阻塞 0 条、不阻塞 6 条。"), RL2
def rep1(s, o, n, what):
    """一处替换：旧文本在就改（严跑时不许已经是改完的样子），不在就要求新文本在。"""
    if s.count(o) == 1:
        note("已改", what); return s.replace(o, n)
    assert s.count(o) == 0 and s.count(n) == 1, (what, s.count(o), s.count(n))
    note("已有", what); return s

# ---------------- work/LOG.md
log = out[LP]
log = rep1(log, "7 条都改掉。(1)、(3) 判据脚本里那句注释改准", "7 条都处置了（第 (6) 条第一次没改干净，见下面「复查」一段）。(1)、(3) 判据脚本里那句注释改准", "work/LOG.md「处置（第五个提交）」一段：7 条的说法改准")
log = rep1(log, "认成功拿掉可见过滤 " + str(4) + " 条、找钮的「取第一个」换成取最后一个 " + str(1) + " 条）。这两个测试文件现在是",
          "认成功拿掉可见过滤 4 条——这一条当时改成了语法错，复查指出后改成只换那一个谓词，重跑是 1 条，见下面「复查」一段；找钮的「取第一个」换成取最后一个 1 条）。这两个测试文件现在是",
          "work/LOG.md「处置（第五个提交）」一段：mut-5 的 4 条红改准")
MUTTXT = "找钮退回整页找 " + str(MUTN[1]) + " 条、成功退回按标题判 " + str(MUTN[2]) + " 条、不认 aria-current " + str(MUTN[3]) + " 条、等左栏那一条退回整页找 " + str(MUTN[4]) + " 条、认成功拿掉可见过滤 " + str(MUTN[5]) + " 条、找钮的「取第一个」换成取最后一个 " + str(MUTN[6]) + " 条"
P3 = B("**复查（review43-2，在 ¤" + SIXD + "¤ 上；13:51 派，14:08 收；只核第五个提交）。** 结论：通过，阻塞 0 条、不阻塞 6 条。(1) 入库的 mut-5 不是审查者的 mA——锚点多换了数组的右括号和空值判断，改出来的页面表达式是语法错，4 条红里 3 条和可见过滤无关；(2) ¤patch-r43a.py¤ 重跑不是「都是已有」；(3) H-257 的叫法漏了一处；(4) H-262 的纠正栏说过头、归因差一点；(5) m34 的 README 把重跑的 ¤mut-4-first.txt¤ 当成「第一遍」；(6) ¤mk34.py¤ 一行注释没跟上。它核过的：上一次 7 条逐条（含它自己把脚本改坏跑 mA、mB、mB2、mF），第五个提交带进的数，¤verify-r35.sh¤，三个文档守卫，十一个目录的清单，两份改法记录的重放；没核的：没起界面、没跑全量、入库脚本没有重跑（全文和任务书入 m34 的 reviews/review43-2.md、review43-2-prompt.md）。")
P4 = B("**处置（第六个提交）。** 6 条都处置了。(1) mut-5 的锚点改成只换那一个谓词，重跑 1 条红（¤test_a_hidden_button_marked_as_the_current_page_does_not_count¤）；七个变异现在是 " + "、".join(str(MUTN[n]) for n in range(1, 7)) + " 条红；变异驱动每个变异加一道语法检查（pytest 的输出里有 node 报的 SyntaxError 就不算数）；第一版照原样再做了一遍留证（¤" + M34 + "mut/mut-5-first.txt¤：" + M5["summ"] + "，" + M5["syn"].split("——")[0] + "）。(2) ¤patch-r43a.py¤ 的「已有」改成认新文本；入库脚本里在 " + T(FOUR) + " 的四个文件上跑两遍核对。(3) H-257「怎么发现的」一栏改准。(4) H-262 的纠正栏和归因改准。(5) m34 的 README 对 ¤mut-4-first.txt¤ 补半句。(6) ¤mk34.py¤ 的注释改准。另把幻觉日志版本行的「中午」改成「下午」。记 H-263（mut-5 是语法错却当成 mA 入库）、H-264（三句说明不实），共 264。")
for p in (P3, P4):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 43 轮新加的两段")
check_cited(P3, "m34", {"review43-2.md", "review43-2-prompt.md"}, "复查那一段引的文件")
if "**复查（review43-2" in log:
    note("已有", "work/LOG.md 第 43 轮加复查、处置两段")
    assert NL + P3 + NL in log and NL + P4 + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [P3, P4], "work/LOG.md 第 43 轮加复查、处置两段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
hl = rep1(hl, "写 m34 的 README 要引第一遍的读数时去找文件，找不到", "写 m34 的 README 要引第二遍的读数时去找文件，找不到", "H-257「怎么发现的」一栏的叫法改准")
hl = rep1(hl, "才回去查认行的方式（" + T(M34 + "mut/mut-4-first.txt") + "）；只读审查指出",
          "才回去查认行的方式（那一遍的原件是 " + T(FOUR) + " 里的 m34/mut/mut-4-first.txt，33 passed；现在入库的这一份是第五个提交之后重跑的，36 passed）；只读审查指出",
          "H-260 的出处改准（入库的那一份是重跑的）")
hl = rep1(hl, "那一行（第 42 轮写的）写「PR #75 合并之后」", "那一行（第 43 轮第一笔换提交号时留下的）写「PR #75 合并之后」", "H-262 的归因改准")
hl = rep1(hl, "第五个提交改准；序数和数量写在从文件和 git 里读数的脚本里，不手写 | ",
          "第五个提交改准；提交短号是脚本从 git 里读出来的，序数和文档数在说明文字里还是手写的——复查 review43-2 指出这一句说过头，第六个提交改准；改这类数的时候回到脚本里改 | ",
          "H-262 的纠正栏改准")
ROWS = [
B("| H-263 | 第 43 轮第五个提交的复查（review43-2，在 a8f2b8ca 上）指出 | 判据写错 | 第五个提交入库的变异 mut-5：锚点把数组的右括号、分号和空值判断连同可见过滤的谓词一起换掉，改出来的页面表达式是语法错（node 报 SyntaxError: Unexpected token 'return'），4 条红里 3 条和可见过滤无关；m34 的 README、work/LOG.md、提交说明都把它当成审查者的变异 mA、「4 条红」 | 只数红的条数，不看红的是哪些，也没有看 node 报什么；变异驱动没有语法检查，语法错和「被测试拦住」分不出来 | 复查者自己把脚本改坏只红了 1 条，和入库的 4 条对不上；照第一版再做的一遍在 m34 的 ¤work/p10-product-polish/evidence/m34-k083-2026-12-12/mut/mut-5-first.txt¤ | 「拿掉可见过滤有 4 条测试拦着」不是事实，实际只有 1 条。第六个提交把锚点改成只换那一个谓词、重跑（1 条红），变异驱动每个变异加一道语法检查；README、日志里的 4 条改准 | work/LOG.md 第 43 轮「复查」「处置（第六个提交）」两段；work/p10-product-polish/evidence/m34-k083-2026-12-12/README.md 第 4 节、第 7.1 节 |"),
B("| H-264 | 第 43 轮第五个提交的复查（review43-2，在 a8f2b8ca 上）指出 | 事实记错 | 第五个提交里三句说明不实：patch-r43a.py 的说明写「再跑一次都是已有」（其实每重跑一遍就多一个分支和三条重复定义的测试，照样 16 passed）；m34 的 README 把重跑的 mut-4-first.txt（36 passed）说成「第一遍」（第一遍的原件 33 passed 只在 a695af73 里）；mk34.py 一行注释还写着「得到的就是 ae0bedae 的那一份」 | 说明是凭印象写的，写完没有重跑一遍、没有在入库的文件里找旧话 | 复查者把 patch-r43a.py 重放了两遍、对了文件的时刻和注释 | 照说明重跑会得到和提交不一样的文件；「第一遍」的出处对不上数字。第六个提交改准：patch-r43a.py 的「已有」改成认新文本（入库脚本里重放两遍核对），README 和注释改准 | work/p10-product-polish/evidence/m34-k083-2026-12-12/README.md 第 4 节、第 7.1 节 |"),
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:10]
hl = insert_after(hl, "| H-262 |", ROWS, "幻觉日志加 H-263、H-264")
hl = bump(hl, "事实记错", (59,), 60)
hl = bump(hl, "判据写错", (86,), 87)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "本表覆盖到 2026-12-12 中午（" in vl and "只读审查之后三条；第 15 轮" in vl, vl[-40:]
hl = swap(hl, HP, VK, fix(vl, [("本表覆盖到 2026-12-12 中午（", "本表覆盖到 2026-12-12 下午（"), ("只读审查之后三条；第 15 轮", "只读审查之后三条，复查之后两条；第 15 轮")], "版本行里的两处"), "幻觉日志版本行（时段改成下午，枚举加两条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 265)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
L121 = line_at(SA, PP, "- [x] K-083 已修（PR #77")
plan = fwd(plan, [(L121, fix(L121, [("处置在第五个提交；合并后的回测另记）。归我们。", "处置在第五个提交；复查（review43-2，在 " + T(SIXD) + " 上）通过，6 条不阻塞的处置在第六个提交；合并后的回测另记）。归我们。")], "PLAN K-083 已修那一行"))], "PLAN K-083 已修那一行加复查", PP)
L130 = line_at(SA, PP, "- [ ] 第 43 轮（进行中）：")
plan = fwd(plan, [(L130, fix(L130, [("7 条不阻塞的处置（第五个提交）；合并和合并后的回测另记。归我们。", "7 条不阻塞的处置（第五个提交）；复查通过，6 条不阻塞的处置（第六个提交）；合并和合并后的回测另记。归我们。")], "PLAN 第 43 轮一行"))], "PLAN 第 43 轮一行加复查", PP)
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
