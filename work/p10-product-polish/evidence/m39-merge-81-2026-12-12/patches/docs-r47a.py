#!/usr/bin/env python3
"""第 46 轮（PR #82）：补记 PR #81 的合并和合并后的回测（证据 m39）；第二次确认（review46-5）五条小处的处置。
要改的行从 SA（52ac7fd5，PR #81 的合并提交）里取；读数从 m39 里的文件读。
用法：docs-r47a.py <检出> [--write] [--strict-first]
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
SA = "52ac7fd5"      # 要改的行从它里面取（PR #81 的合并提交）
# ---------------- 这一笔自己的常量和读数（第 46 轮，PR #82：补记 PR #81 的合并和合并后的回测；第二次确认的五条小处）
def sh(*a): return subprocess.check_output(["git", "-C", R] + list(a)).decode("utf-8").strip()
def lines(p): return rd(p).rstrip(NL).split(NL)
def m(l, key):
    x = [v for v in l if v.startswith(key)]; assert len(x) == 1, (key, len(x))
    return x[0][len(key):].strip()
import hashlib, json, re as _re
M39 = "work/p10-product-polish/evidence/m39-merge-81-2026-12-12/"
SRP, HP2 = "work/p10-product-polish/STAGE-REPORT-2026-12-12.md", "work/HANDOFF.md"
for p in (LP, PP, AP, RP, HP, SRP, HP2):
    out[p] = rd(p)
def m39f(rel): return rd(M39 + rel)
def once(s, key, old, new, what):      # 改一段里的一处；已经有了就只核对
    ls = [l for l in s.split(NL) if key in l]; assert len(ls) == 1, (what, len(ls))
    if new in ls[0]:
        assert old not in ls[0], (what, "新旧都在"); note("已有", what); return s
    assert ls[0].count(old) == 1, (what, ls[0].count(old)); note("已改", what); return s.replace(ls[0], ls[0].replace(old, new, 1))
ML = m39f("merge.txt").rstrip(NL).split(NL)
MC = "52ac7fd5"; SH = "eca93cbc"; C1 = "e1f4c624"; PM = "7ef6e23e"
assert ML[1].startswith("合并提交：" + MC) and "gh 记的 mergedAt 是 2026-12-13T02:49:54Z，就是当地的 21:49:54" in ML[1] and ML[2].startswith("父提交：") and SH in ML[2] and PM in ML[2] and ML[3].endswith("；相同"), ML[1:4]
m5 = _re.search(r"改了 (\d+) 个文件：证据目录里 (\d+) 个，六个文档里的五个 (\d+) 个（KNOWN-ISSUES 没动），work/ 下两份 (\d+) 个", ML[4]); assert m5 and m5.group(3) == "5" and m5.group(4) == "2", ML[4]
NALL, NEV, ND, NW = (int(m5.group(k)) for k in range(1, 5)); assert NEV + ND + NW == NALL, (NEV, ND, NW, NALL)
assert SH in ML[4] and C1 in ML[4] and ML[5].startswith("scripts/、app/ 相对 ") and ML[5].endswith("文件数：0"), ML[4:6]
PRJ = json.loads(m39f("pr-merge.json")); assert PRJ["mergedAt"] == "2026-12-13T02:49:54Z" and PRJ["number"] == 81 and PRJ["state"] == "MERGED"
DRV = lines(M39 + "driver.out"); assert DRV[-2:] == ["POST-MERGE RESULT: PASS", "driver rc=0"] and len(DRV) == 11, DRV[-3:]
PYS = m(DRV, "全量：").rsplit(" ", 2)[0]; assert PYS == "483 passed, 11 subtests passed in 220.18s (0:03:40)", PYS
GS = m(DRV, "文档守卫：").rsplit(" ", 2)[0]; assert GS == "42 passed in 2.57s" and m(DRV, "model_check：").startswith("pass=15 fail=0") and m(DRV, "清单：") == "49 个目录 rc=0"
END = _re.search(r"检出是否干净：\[\] 负载 [\d.]+ [\d.]+ [\d.]+ (\d\d:\d\d:\d\d)", DRV[8]).group(1); assert END == "21:54:21", END
PYH = lines(M39 + "pytest.txt")[0]; PYT0 = _re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载", PYH).group(1); assert PYT0[-8:] == "21:50:26" and MC in PYH, (PYT0, PYH[:50])
D2 = lines(M39 + "premerge/driver.out"); assert D2[-2:] == ["PRE-MERGE RESULT: PASS", "driver rc=0"]
PYS2 = m(D2, "全量：").rsplit(" ", 2)[0]; GS2 = m(D2, "文档守卫：").rsplit(" ", 2)[0]; assert PYS2 == "483 passed, 11 subtests passed in 220.77s (0:03:40)" and GS2 == "42 passed in 2.83s", (PYS2, GS2)
END2 = _re.search(r"检出是否干净：\[\] 负载 [\d.]+ [\d.]+ [\d.]+ (\d\d:\d\d:\d\d)", D2[8]).group(1); assert END2 == "21:47:14", END2
PYH2 = lines(M39 + "premerge/pytest.txt")[0]; PY2T0 = _re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载", PYH2).group(1); assert PY2T0[-8:] == "21:43:18" and SH in PYH2, (PY2T0, PYH2[:50])
D1 = lines(M39 + "premerge/first-out.txt"); assert D1[-2:] == ["PRE-MERGE RESULT: PASS", "driver rc=0"]
PYS1 = m(D1, "全量：").rsplit(" ", 2)[0]; GS1 = m(D1, "文档守卫：").rsplit(" ", 2)[0]; assert PYS1 == "483 passed, 11 subtests passed in 219.64s (0:03:39)" and GS1 == "42 passed in 2.67s", (PYS1, GS1)
END1 = _re.search(r"检出是否干净：\[\] 负载 [\d.]+ [\d.]+ [\d.]+ (\d\d:\d\d:\d\d)", D1[8]).group(1); assert END1 == "21:18:46", END1
RV5 = m39f("reviews/review46-5.md").rstrip(NL).split(NL); RS5 = hashlib.sha256(open(R + "/" + M39 + "reviews/review46-5.md", "rb").read()).hexdigest()[:16]
assert RV5[0] == "通过；阻塞 0 条、不阻塞 5 条。" and len(RV5) == 48 and RS5 == "af7bfa5ce2a4d508", (len(RV5), RS5)
RPL5 = len(m39f("reviews/review46-5-prompt.md").rstrip(NL).split(NL)); assert SH in m39f("reviews/review46-5-prompt.md")
REV47 = m39f("reviews/review47-1.md").rstrip(NL).split(NL); RS47 = hashlib.sha256(open(R + "/" + M39 + "reviews/review47-1.md", "rb").read()).hexdigest()[:16]
assert REV47[0] == "通过；阻塞 0 条、不阻塞 8 条" and len(REV47) == 229 and RS47 == "e3c81c8081b2bc02", (len(REV47), RS47)
RPL47 = len(m39f("reviews/review47-1-prompt.md").rstrip(NL).split(NL)); assert "c97ee0f5" in m39f("reviews/review47-1-prompt.md")
REV48 = m39f("reviews/review47-2.md").rstrip(NL).split(NL); RS48 = hashlib.sha256(open(R + "/" + M39 + "reviews/review47-2.md", "rb").read()).hexdigest()[:16]
assert REV48[0] == "通过；阻塞 0 条、不阻塞 4 条" and len(REV48) == 154 and RS48 == "011f5b0849142b42", (len(REV48), RS48)
RPL48 = len(m39f("reviews/review47-2-prompt.md").rstrip(NL).split(NL))
PRB = m39f("pr-body-81.md").split(NL); PRBL = [i for i, l in enumerate(PRB, 1) if ("第一个提交（" + T(C1) + "）合并之前的整遍") in l]; assert PRBL == [17], PRBL
assert _re.search(r"（干净检出；(21:14:51) 起跑、" + END1 + " 收", PRB[16]), PRB[16][:80]      # 第一个提交那一遍的起跑时刻只记在 PR #81 的正文里
M38R = rd("work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/README.md"); assert "清单在 " + T("4eedec91") + " 上跑过两遍" in M38R, "m38 的 README 里清单所在的提交不对"

# ---------------- work/LOG.md
log = out[LP]
Q1 = B(r'''**PR #81 合并。** 2026-12-12 21:49:54 合并（gh 记的 mergedAt 是 2026-12-13T02:49:54Z），合并提交 ''' + T(MC) + r'''（父提交 ''' + T(PM) + r'''、''' + T(SH) + r'''；树同 ''' + T(SH) + r'''）。PR 一共两个提交（从新到旧 ''' + T(SH) + r'''、''' + T(C1) + r'''），相对 ''' + T(PM) + r''' 改了 ''' + str(NALL) + r''' 个文件：证据目录里 ''' + str(NEV) + r''' 个，六个文档里的五个 ''' + str(ND) + r''' 个（KNOWN-ISSUES 没动），''' + T("work/") + r''' 下两份 ''' + str(NW) + r''' 个（交接、阶段报告）。合并那一下只留下退出码那一行。按约定没有为它单开一轮文档，读数先写进了 PR 正文和给用户的状态；这一笔（第 46 轮，PR #82）补记，证据 ''' + T("work/p10-product-polish/evidence/m39-merge-81-2026-12-12/") + r'''（merge.txt、pr-merge.json、pr-merge.txt、driver.out、pytest.txt、model-check.txt、doc-guards.txt、verify.txt、verify/verify.out、sums.txt、patches/post-merge-81.sh、patches/pre-merge-81.sh、premerge/ 下七份、reviews/review46-5.md、reviews/review46-5-prompt.md 及这一笔的脚本）。''')
Q2 = B(r'''**PR #81 合并前的两遍和合并后的回测都 PASS。** 合并前：''' + T(C1) + r''' 的干净检出上 21:14:51 起跑（这个起跑时刻是当时记在 PR #81 正文里的，没有单独的输出文件）、''' + END1 + r''' 收，全量 ''' + T(PYS1) + r'''（只留了汇总行，逐项输出被第二遍盖掉了）；''' + T(SH) + r''' 的干净检出上 ''' + PY2T0[-8:] + r''' 起跑、''' + END2 + r''' 收，全量 ''' + T(PYS2) + r'''、四个文档守卫 ''' + T(GS2) + r'''。合并后（''' + T(MC) + r''' 的干净检出上）''' + PYT0[-8:] + r''' 起跑、''' + END + r''' 收：全量 ''' + T(PYS) + r'''；model_check pass=15 fail=0；四个文档守卫 ''' + T(GS) + r'''；m38 的核对脚本 ''' + T("verify-r46.sh") + r''' PASS；49 个带清单的证据目录 rc=0；''' + T("scripts/") + r'''、''' + T("app/") + r''' 一个文件都没动；''' + T("POST-MERGE RESULT: PASS") + r'''。入库的验收清单没有重跑，依据见 m39 第 3 节（清单第 2 到 12 步、它调的脚本和演示脚本都不读这些）。这一笔（PR #82）自己的合并前整遍写在它的正文里。''')
Q3 = B(r'''**第二个提交的确认（review46-5，在 ''' + T(SH) + r''' 上，同一位）。** 结论 ''' + T("work/p10-product-polish/evidence/m39-merge-81-2026-12-12/reviews/review46-5.md") + r'''（48 行，sha256 前 16 位 ''' + RS5 + r'''；任务书 ''' + str(RPL5) + r''' 行）：通过；阻塞 0 条、不阻塞 5 条。它逐条对过 review46-4 十条的处置和新加的三处，自己重放（docs-r45b.py、docs-r45c.py 之后九个文件和 8ddf36e5 相同，docs-r46a.py 之后和 ''' + T(SH) + r''' 相同），''' + T("verify-r46.sh") + r''' 在干净克隆里 PASS，49 个目录 0 个不过，凭证扫描 0 命中。五条小处（这一笔改）：m38 的生成脚本说明里还写着 f095e31f（README 里已经改成 4eedec91，说明漏了）；H-303 的「在哪」一格把开头第 3 点说成第 1 节；阶段报告 §2.1、§3.2 的次数改了、没引 PR #80 那一段；''' + T("pre-merge-81.sh") + r''' 的提示句；''' + T("build-57.sh") + r''' 的一行注释、''' + T("docs-r46a.py") + r''' 的一行备注里的旧话。阶段报告从这一笔起当作 2026-12-12 的快照，不再跟着每次合并改。另外（不是确认指出的，是这一笔入库时自己碰到的）：m38 的生成脚本数带清单的证据目录时数的是全树，加了这一页就多一个、重出失败——m37 的生成脚本第 45 轮为同一个错改成只数到那一页，m38 的没有一起改；现在改成只数到 m38（不带 m 编号的目录照算）。等只读审查的时候又查出一句说得不准的：更新说明顶部三节里写「m23 到 m28 六页的 README 仍缺」，其实六页都有 README，缺的是「复现」一节里生成脚本要读的原件（已清掉）——一并改准。记 H-306、H-307、H-308。''')
Q4 = B(r'''**第一个提交的只读审查（review47-1，在 c97ee0f5 上，新请的一位）。** 结论 ''' + T("work/p10-product-polish/evidence/m39-merge-81-2026-12-12/reviews/review47-1.md") + r'''（''' + str(len(REV47)) + r''' 行，sha256 前 16 位 ''' + RS47 + r'''；任务书 ''' + str(RPL47) + r''' 行）：通过；阻塞 0 条、不阻塞 8 条。它核过：18 份入库的输出和原件逐字节相同，merge.txt 和 git 一致，README 的数逐个对上原件，七个文档的新增逐行核过（括号成对，行号引用指的还是那一行），换回提交当时的九份原件之后 ''' + T("verify-r47.sh") + r''' PASS，m38 的文档脚本 docs-r46a.py 改前、改后各重放一遍，九个文件逐字节相同，范围和敏感内容扫描 0 命中，守卫 42 passed。八条不阻塞，都并进第二个提交：审查期间作者在同一个目录备第二个提交、改了三份原件（以后审查期间不动原件目录）；m39 的生成脚本自己也数了全树（改成只数到 m39）；第一个提交那一遍的起跑时刻没有原件（PR #81 的正文入库，README 和这里注明）；「复现」一节三处和脚本真正读的不一致、核对脚本的头注释把可省的目录写成少不了；两份驱动里照抄来的旧话（用法行的输出目录、头注释的基准和旧名）；更新说明「六页的 README 仍缺」（作者等审查的时候自己先查出的）；H-307 的「在哪」自己引自己；版本行还写「下午」。记 H-309 到 H-313。第二个提交推上去之后请同一位确认（review47-2）：''' + T("work/p10-product-polish/evidence/m39-merge-81-2026-12-12/reviews/review47-2.md") + r'''（''' + str(len(REV48)) + r''' 行，sha256 前 16 位 ''' + RS48 + r'''；任务书 ''' + str(RPL48) + r''' 行）：通过；阻塞 0 条、不阻塞 4 条——两处新错（这里和 m39 的 README 起先把它这一位写成「在 e1f4c624 上」，其实审的是 c97ee0f5；更新说明一处多了一个重复的括号）、一个漏掉的目录（m39 的「复现」一节没列 /tmp/r44-run，m37 重出要它）、两处说法说宽（「m38 的四个脚本改前、改后重放」实为只重放了 docs-r46a.py；build-59.sh 还多一步 patch-drv81.py）。都在第三个提交里改掉。记 H-314、H-315。''')
even_bold(Q1 + Q2 + Q3 + Q4, "work/LOG.md 第 45、46 轮补记")
add = [q for q in (Q3, Q1, Q2, Q4) if q not in log]; assert len(add) in (0, 4), len(add)      # 按先后：第二次确认 → 合并 → 合并前后的回测 → 第一个提交的只读审查
if add: log = add_paras(log, add, "work/LOG.md 加 PR #81 的合并、回测、确认三段")
else: note("已有", "work/LOG.md 加 PR #81 的合并、回测、确认三段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
ls303 = [l for l in hl.split(NL) if l.startswith("| H-303 |")]; assert len(ls303) == 1
o303 = "work/LOG.md 第 45 轮；m38 的 README 第 1、3 节 |"; n303 = "work/LOG.md 第 45 轮；m38 的 README 开头第 3 点和第 3 节 |"
if n303 in ls303[0]: note("已有", "H-303 的「在哪」一格")
else:
    assert ls303[0].count(o303) == 1; hl = hl.replace(ls303[0], ls303[0].replace(o303, n303)); note("已改", "H-303 的「在哪」一格")
def row(n, when, kind, what, why, how, fixed, where): return "| H-%s | %s | %s | %s | %s | %s | %s | %s |" % (n, when, kind, what, why, how, fixed, where)
ROW306 = row("306", "第 46 轮第二次确认 review46-5 指出（五条小处）", "工具误用", "改 m38 的 README 时漏了生成脚本说明里同一个提交号（f095e31f，实为 4eedec91）；H-303 的「在哪」一格写错；阶段报告里次数改了、引用没补；三份脚本里留着照抄来的旧话（一行注释、一行备注、一句提示）", "改一处之前没有搜同一个错在别处还有没有；写「在哪」凭印象；改数的时候没有回头看引用", "确认的审查者逐处翻了", "都改准；阶段报告从这一笔起当快照，不再跟着改", "m38 的 patches/mk38.py、pre-merge-81.sh、build-57.sh；m38 的 patches/docs-r46a.py；阶段报告 §2.1、§3.2；幻觉日志 H-303")
assert ROW306.count(" | ") == 7 and ROW306.endswith(" |")
ROW307 = row("307", "第 46 轮入库时自己碰到（build-58 第一遍在 m38 重出那一步停了）", "工具误用", "m38 的生成脚本数带清单的证据目录时数的是全树（加了 m39 就从 48 变成 49，重出失败）；m37 的生成脚本第 45 轮为同一个错改成只数到那一页", "照着 m37 的改法改别的读数时，没有搜别的生成脚本里有没有同一种会跟着树长的读数", "入库脚本的重出那一步", "mk38.py 只数到 m38", "m38 的 patches/mk38.py、m39 的 patches/patch-m38b.py")
assert ROW307.count(" | ") == 7 and ROW307.endswith(" |")
ROW308 = row("308", "第 46 轮等只读审查的时候自己查出", "事实记错", "更新说明顶部三节的「还没做的」写「m23 到 m28 六页的 README 仍缺」；六页都有 README，缺的是「复现」一节里生成脚本要读的原件（已清掉，重不出来）", "照着上一节的「还没做的」往下抄，没有回那一页和交接第 133 行核对", "盘文档版本号的时候顺着读到这一句", "三处都改成「复现」补不了（原件清掉了）", "docs-public/RELEASE-NOTES.md 顶部三节")
assert ROW308.count(" | ") == 7 and ROW308.endswith(" |")
ROW309 = row("309", "第 46 轮只读审查 review47-1 指出（第 2 条）", "工具误用", "改 m38 的生成脚本的计数时，没有搜到自己这一页的 mk39.py 数带清单的证据目录也是数全树（H-307 说的同一种读数）；下一页入库时 m39 重出会红", "H-307 的教训只落到被指出的那一处，没有搜自己新写的脚本", "审查者临时加了一个带空清单的 m40 目录，只比对就红（AssertionError: 51）", "mk39.py 也改成只数到 m39", "m39 的 patches/mk39.py；m39 的 README 4b 节")
assert ROW309.count(" | ") == 7 and ROW309.endswith(" |")
ROW310 = row("310", "第 46 轮只读审查 review47-1 指出（第 1 条）", "工具误用", "审查者在审第一个提交的时候，作者在同一个运行目录里备第二个提交，改了三份原件（mk39.py、docs-r47a.py、verify-r47.sh）；审查者原样跑核对脚本停在 m39 重出那一步，换回提交当时的九份才过", "备下一个提交和审查共用 /tmp/r47-run；入库脚本的规矩是原件在就以它为准", "审查者比修改时刻和逐字节内容发现", "第二个提交把树里的和原件同步；以后审查期间不动原件目录，或者告诉审查者用快照", "m39 的 patches/mk39.py（own 那一段）；m39 的 README 4b 节")
assert ROW310.count(" | ") == 7 and ROW310.endswith(" |")
ROW311 = row("311", "第 46 轮只读审查 review47-1 指出（第 3、4 条）", "事实记错", "README 说读数都是脚本从输出文件和 git 里读出来的，但第一个提交那一遍的 21:14:51 起跑是脚本里写死的字面量（逐项输出被盖掉，没有原件）；「复现」一节三处和脚本真正读的不一致（两遍的驱动输出在 /tmp/r46-run 不在 /tmp/r45-run；/tmp/r32-run 不是核对脚本要的；「m32 入库的 mksums.py」树里没有这个文件）；verify-r47.sh 的头注释把可省的 /tmp/r47-run 写成少不了", "照上一页的 README 和驱动改，没有对着脚本逐行核", "只读审查", "都照脚本实际读的改准；PR #81 的正文入库为 pr-body-81.md，起跑时刻从它第 17 行读，README 和 LOG 里注明", "m39 的 README 2b 节和「复现」一节；m39 的 patches/verify-r47.sh 头注释")
assert ROW311.count(" | ") == 7 and ROW311.endswith(" |")
ROW312 = row("312", "第 46 轮只读审查 review47-1 指出（第 5 条）", "工具误用", "入库的 pre-merge-81.sh 是提示句改过之后的那一份，跑那两遍时印出来的第 3 行和它不一样，README 没点出；它的用法行写输出在 /tmp/r46-run/premerge81/，实际在 /tmp/r45-run/premerge81/；post-merge-81.sh 的头注释有三句是从 post-merge-80.sh 照抄的旧话（「一个提交」、动过的文件和基准、用法里的旧名）", "照着上一份驱动改的时候只改了要改的变量，注释和用法行没有逐句对", "只读审查", "README 的第 2 节和 2b 节各加一句；旧话改准（m39 的 patches/patch-drv81.py，m38、m39 重出，/tmp/r46-run 的原件同步）", "m38、m39 的 patches/pre-merge-81.sh；m39 的 patches/post-merge-81.sh、patches/patch-drv81.py")
assert ROW312.count(" | ") == 7 and ROW312.endswith(" |")
ROW313 = row("313", "第 46 轮只读审查 review47-1 指出（第 7、8 条）", "工具误用", "H-307 的「在哪」一格把自己这一行也列进去（自己引自己；H-308 的同一格也是）；版本行还写「覆盖到 2026-12-12 下午」，新加的几条都是晚上的", "写「在哪」时顺手把日志自己带上；版本行的时段没有跟着改", "只读审查（全表里自己引自己的只有这一行）", "两格去掉半句；版本行改成「晚上」", "幻觉日志 H-307、H-308 的「在哪」一格和版本行")
assert ROW313.count(" | ") == 7 and ROW313.endswith(" |")
ROW314 = row("314", "第 46 轮确认 review47-2 指出（第 1 条）", "事实记错", "work/LOG.md 和 m39 的 README 把只读审查 review47-1 写成「在 e1f4c624 上」——那是 PR #81 的第一个提交（审它的是 review46-4）；review47-1 审的是这一笔的第一个提交 c97ee0f5", "两份脚本里拿 C1（PR #81 的第一个提交）当这一笔的第一个提交用；断言「e1f4c624 出现在任务书和结论里」恰好能过（任务书为了说 PR #81 也提到了它）", "确认的审查者", "两份脚本里换成 c97ee0f5（常量 C82），断言改成它出现在任务书和结论里", "m39 的 patches/docs-r47a.py、patches/mk39.py；work/LOG.md 第 45 轮；m39 的 README 4b 节")
assert ROW314.count(" | ") == 7 and ROW314.endswith(" |")
ROW315 = row("315", "第 46 轮确认 review47-2 指出（第 2、3、4 条）", "工具误用", "更新说明 PR #80 那一节整句替换之后多了一个重复的括号（旧句末尾已经带「（原件清掉了）」）；m39 的「复现」一节标着「脚本真正读的目录」却漏了 /tmp/r44-run（m37 重出要它），核对脚本的头注释同样漏了，/tmp/r45-run 那一条只写了 m37；两处说法说宽（「m38 的四个脚本改前、改后重放」实为只重放了 docs-r46a.py；build-59.sh 还多一步 patch-drv81.py 没写）", "整句替换之前没有看旧句的全貌；上一轮第 4 条只照着被点到的三处改，没有自己把各个脚本真正读的目录从头数一遍；转述别人的核法时凭印象", "确认的审查者（它把各个目录逐个换成空目录跑了一遍）", "先替换带括号的那一句；清单加 /tmp/r44-run、/tmp/r45-run 那一条写全、头注释改准；两处说法改准", "docs-public/RELEASE-NOTES.md 顶部第三节；m39 的 README「复现」一节、4b 节和文件表；m39 的 patches/verify-r47.sh 头注释；work/LOG.md 第 45 轮")
assert ROW315.count(" | ") == 7 and ROW315.endswith(" |")
if "| H-306 |" not in hl: hl = insert_after(hl, "| H-305 |", [ROW306, ROW307, ROW308, ROW309, ROW310, ROW311, ROW312, ROW313, ROW314, ROW315], "幻觉日志加 H-306 到 H-315")
else: note("已有", "幻觉日志加 H-306 到 H-315")
hl = bump(hl, "工具误用", (100,), 107)
hl = bump(hl, "事实记错", (77,), 80)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
hl = swap(hl, HP, VK, fix(vl, [("第四次核对 review46-4 之后三条；", "第四次核对 review46-4 之后三条，第二次确认 review46-5 之后一条，第 46 轮入库时自己又查出一条，等审查的时候又查出一条，只读审查 review47-1 之后五条，确认 review47-2 之后两条；"), ("本表覆盖到 2026-12-12 下午（", "本表覆盖到 2026-12-12 晚上（")], "版本行里的枚举和时段"), "幻觉日志版本行（枚举再加七条，时段改成晚上）")
nums = [int(_re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if _re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 316)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
plan = fwd(plan, [("主工作区快进到 PR #81 的合并提交（主线现在是 " + T(PM) + "，PR #80 的合并提交；这一行原先的目标是 PR #80 的合并提交、再之前是 " + T("f095e31f") + "（PR #78 合并之后）、" + T("4eedec91") + "（PR #77 合并之后）；",
                  "主工作区快进到最新的合并提交（主线现在是 " + T(MC) + "，PR #81 的合并提交；这一行原先写死某一个 PR 的合并提交，每合并一次就过时，第 46 轮改成「最新的」；")], "PLAN 的快进一行：目标改成「最新的合并提交」", PP)
ls = [l for l in plan.split(NL) if "主工作区快进到" in l]; assert len(ls) == 1 and ls[0].startswith("- [ ] ") and T(MC) in ls[0], ls[0][:60]      # 还没快进：不打勾
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
acc = fwd(acc, [("提交 **" + PM + "**（PR #80 的合并提交，2026-12-12 阶段收尾时换上的；本表建立时是 b9d13f2a，", "提交 **" + MC + "**（PR #81 的合并提交，2026-12-12 阶段收尾之后换上的；本表建立时是 b9d13f2a，")], "ACCEPTANCE 表头：提交号换成 PR #81 的合并提交", AP)
acc = once(acc, "| " + T("python3 -m pytest -q scripts/tests") + " |", "483 条全过（最后一次整遍全过的是 " + T(PM) + "（PR #80 的合并提交，合并之后的回测），见下；",
           "483 条全过（最后一次整遍全过的是 " + T(MC) + "（PR #81 的合并提交，合并之后的回测），见下；", "ACCEPTANCE 的 pytest 行：头一句")
acc = once(acc, "| " + T("python3 -m pytest -q scripts/tests") + " |", "整遍跑过的十七次是：" + T(PM) + "（PR #80 的合并提交，在它的干净检出上；树和 " + T("8ddf36e5") + " 的相同；合并之后的回测）：",
           "整遍跑过的二十次是：" + T(MC) + "（PR #81 的合并提交，在它的干净检出上；树和 " + T(SH) + " 的相同；合并之后的回测）：" + T(PYS) + "（" + T(M39 + "pytest.txt") + "）；" + T(SH) + "（PR #81 的第二个提交，在它的干净检出上；合并之前的预跑）：" + T(PYS2) + "（" + T(M39 + "premerge/pytest.txt") + "）；" + T(C1) + "（PR #81 的第一个提交，在它的干净检出上；合并之前的预跑）：" + T(PYS1) + "（" + T(M39 + "premerge/first-out.txt") + "）；" + T(PM) + "（PR #80 的合并提交，在它的干净检出上；树和 " + T("8ddf36e5") + " 的相同；合并之后的回测）：",
           "ACCEPTANCE 的 pytest 行：加第十八到二十次")
acc = insert_after(acc, "| " + T("m38-stage-merge-2026-12-12") + " |", ["| " + T("m39-merge-81-2026-12-12") + " | PR #81 合并后的回测（在合并提交 " + T(MC) + " 的干净检出上；全量、model_check、四个文档守卫、m38 的核对脚本、49 个带清单的目录）；它两个提交合并之前的两遍；第二次确认 review46-5 和它五条小处的处置；只读审查 review47-1 和它八条不阻塞的处置 | 0.4.7（repo " + MC + "） |"], "ACCEPTANCE §4 加 m39 一行")
out[AP] = acc

# ---------------- RELEASE-NOTES
rn = out[RP]
SEC = B(r'''## 2026-12-12 · PR #81（第 45 轮收尾）合并后的回测；补记和小处（第 46 轮，PR #82）

- **对你的影响**：没有变化。这一笔只动证据和文档：产品代码、安装器、教程、插件都没动。
- **改了什么**：① 补记 PR #81 的合并（合并提交 ''' + T(MC) + '''；两个提交）和合并后的回测（证据 ''' + T("m39-merge-81-2026-12-12") + '''）；② 第二次确认（review46-5，通过，五条小处）的处置：m38 生成脚本说明里的提交号、幻觉日志一格、阶段报告的两处引用、三份脚本里的旧话。阶段报告从这一笔起当作 2026-12-12 的快照。
- **怎么确认的**：合并后的回测——全量 ''' + T(PYS) + '''、model_check pass=15 fail=0、四个文档守卫 ''' + T(GS) + '''、m38 的核对脚本 ''' + T("verify-r46.sh") + ''' PASS、49 个带清单的证据目录 rc=0；这一笔自己请了只读审查（review47-1：通过，阻塞 0 条、不阻塞 8 条，都在第二个提交里处置）。
- **还没做的**：主工作区还没有快进（另一个会话的暂存区里有文件，要你定）；m23 到 m28 六页的「复现」补不了（原件清掉了）；要你拍板的 11 条等答复。
''')
first = rn.split(NL)[0]; assert first.startswith("## 2026-12-12 · PR #80（第 45 轮阶段收尾）合并后的回测") or first == SEC.split(NL)[0], first[:60]
if SEC.split(NL)[0] in rn: note("已有", "更新说明顶部加 PR #81 合并那一节")
else:
    rn = rn.replace(first, SEC + NL + first, 1); note("新加", "更新说明顶部加 PR #81 合并那一节")
OLDGAP = "m23 到 m28 六页的 README 仍缺"; NEWGAP = "m23 到 m28 六页的「复现」补不了（原件清掉了）"; OLD1 = OLDGAP + "（原件清掉了）"      # PR #80 那一节旧句的末尾已经带着同一个括号：要先换它，否则括号重一遍（确认 review47-2 的第 2 条）
k1, k2, k3 = rn.count(OLD1), rn.count(OLDGAP), rn.count(NEWGAP); assert (k1, k2, k3) in ((1, 2, 1), (0, 0, 3)), (k1, k2, k3)      # 52ac7fd5 上有两处（PR #81、PR #80 两节）；这一笔新一节里已经是改准的说法（所以是 1、2、1；改完是 0、0、3）
if k1:
    rn = rn.replace(OLD1, NEWGAP); rn = rn.replace(OLDGAP, NEWGAP); note("已改", "更新说明：PR #81、PR #80 两节里「六页的 README 仍缺」改成「复现」补不了（原件清掉了）")
else: note("已有", "更新说明：PR #81、PR #80 两节里「六页的 README 仍缺」改成「复现」补不了（原件清掉了）")
assert rn.count("（原件清掉了）（原件清掉了）") == 0 and rn.count("README 仍缺") == 0, "更新说明里还有旧说法或者重了的括号"
out[RP] = rn

# ---------------- 阶段报告、交接
sr = out[SRP]
sr = fwd(sr, [("理由是只动了证据和文档（" + T("LOG.md:3178") + "、" + T(":3196") + "）", "理由是只动了证据和文档（" + T("LOG.md:3178") + "、" + T(":3196") + "、" + T(":3216") + "）")], "阶段报告 §2.1：补引 PR #80 那一段", SRP)
sr = fwd(sr, [("" + T("LOG.md:3164") + "、" + T(":3178") + "、" + T(":3196") + " |", "" + T("LOG.md:3164") + "、" + T(":3178") + "、" + T(":3196") + "、" + T(":3216") + " |")], "阶段报告 §3.2：补引 PR #80 那一段", SRP)
sr = fwd(sr, [("第四次核对 review46-4 之后又改了 §2.1、§3.2 里的合并次数；再往前，复查 review46-2 之后改过：", "第四次核对 review46-4 之后又改了 §2.1、§3.2 里的合并次数，第二次确认 review46-5 之后补引了 PR #80 那一段的行号；再往前，复查 review46-2 之后改过：")], "阶段报告：作者的更正那一段再补半句", SRP)
sr = fwd(sr, [("两份文件里都改成了实测。", "两份文件里都改成了实测；这一份是 2026-12-12 的阶段快照，之后的合并和回测见 work/LOG.md 第 45 轮以后，这里不再跟着改。")], "阶段报告：开头加「阶段快照」一句", SRP)
out[SRP] = sr
ho = out[HP2]
ho = fwd(ho, [("第 1 节里「PR #80 开着」那几句是合并之前写的。", "第 1 节里「PR #80 开着」那几句是合并之前写的；收尾那一笔 PR #81 也已于 21:49 合并（合并提交 " + T(MC) + "），合并后的回测通过（证据 m39）。")], "交接：作者的更正那一段补 PR #81", HP2)
ho = fwd(ho, [("| 主线提交 | " + T(PM) + "（PR #80）。PR #74 到 #80 七次合并后的回测都通过 | " + T("evidence/m38-stage-merge-2026-12-12/README.md") + " 第 1、2 节；", "| 主线提交 | " + T(MC) + "（PR #81）。PR #74 到 #81 八次合并后的回测都通过 | " + T("evidence/m39-merge-81-2026-12-12/README.md") + " 第 1、2 节；")], "交接 §1：主线提交", HP2)
ho = fwd(ho, [("最近一次有原样输出的整遍是 " + T(PM) + "（PR #80 的合并提交，合并之后的回测）上 " + T("483 passed, 11 subtests passed in 218.65s (0:03:38)") + " | " + T("ACCEPTANCE.md:105") + "；" + T("evidence/m38-stage-merge-2026-12-12/pytest.txt") + " |", "最近一次有原样输出的整遍是 " + T(MC) + "（PR #81 的合并提交，合并之后的回测）上 " + T(PYS) + " | " + T("ACCEPTANCE.md:105") + "；" + T("evidence/m39-merge-81-2026-12-12/pytest.txt") + " |")], "交接 §1：测试那一行", HP2)
ho = fwd(ho, [("；接着是收完收尾那一笔 PR #81（同一页证据；PLAN 第 45 轮那一行已打勾，" + T("PLAN.md:133") + "）。", "；收尾那一笔 PR #81 也已合并（合并提交 " + T(MC) + "，合并后的回测通过，证据 m39），PLAN 第 45 轮那一行已打勾（" + T("PLAN.md:133") + "）。")], "交接第 4 节：待办第 1 条跟上 PR #81", HP2)
out[HP2] = ho

for p, s in out.items():
    o = rd(p)
    print("%s %+d 行；内容%s" % (p, s.count(NL) - o.count(NL), "变了" if s != o else "没变"))
    assert not _re.search("@@[A-Z_0-9]+@@", s), p
    if WRITE:
        io.open(R + "/" + p, "w", encoding="utf-8").write(s)
for st, what in EDITS:
    print("  %s  %s" % (st, what))
print("%s %d 个文件；已改 %d、新加 %d、已有 %d" % ("已写" if WRITE else "干跑", len(out),
      sum(1 for s, _ in EDITS if s == "已改"), sum(1 for s, _ in EDITS if s == "新加"), sum(1 for s, _ in EDITS if s == "已有")))
