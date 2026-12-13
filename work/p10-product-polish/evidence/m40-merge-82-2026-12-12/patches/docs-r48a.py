#!/usr/bin/env python3
"""第 46 轮收尾（PR #83）：PR #82 的合并记录和合并后的回测（证据 m40）；第三个提交的确认（review47-3）两条小处的处置。
要改的行从 SA（1add7b5c，PR #82 的合并提交）里取；读数从 m40 里的文件读。
用法：docs-r48a.py <检出> [--write] [--strict-first]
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
SA = "1add7b5c"      # 要改的行从它里面取（PR #82 的合并提交）
def B(s): return s.replace("¤", BT)      # 段落里的反引号写成 ¤
# ---------------- 这一笔自己的常量和读数（第 46 轮收尾，PR #83：PR #82 的合并记录和合并后的回测；第三个提交的确认 review47-3）
def lines(p): return rd(p).rstrip(NL).split(NL)
def m(l, key):
    x = [v for v in l if v.startswith(key)]; assert len(x) == 1, (key, len(x))
    return x[0][len(key):].strip()
import hashlib, json, re as _re
M40 = "work/p10-product-polish/evidence/m40-merge-82-2026-12-12/"
HP2 = "work/HANDOFF.md"
for p in (LP, PP, AP, RP, HP, HP2):
    out[p] = rd(p)
def m40f(rel): return rd(M40 + rel)
def once(s, key, old, new, what):      # 改一段里的一处；已经有了就只核对
    ls = [l for l in s.split(NL) if key in l]; assert len(ls) == 1, (what, len(ls))
    if new in ls[0]:
        assert old not in ls[0], (what, "新旧都在"); note("已有", what); return s
    assert ls[0].count(old) == 1, (what, ls[0].count(old)); note("已改", what); return s.replace(ls[0], ls[0].replace(old, new, 1))
ML = m40f("merge.txt").rstrip(NL).split(NL)
MC = "1add7b5c"; SH = "7bdfd468"; C82 = "dd32784e"; C83 = "c97ee0f5"; PM = "52ac7fd5"
assert ML[1].startswith("合并提交：" + MC) and "gh 记的 mergedAt 是 2026-12-13T04:23:08Z，就是当地的 23:23:08" in ML[1] and ML[2].startswith("父提交：") and SH in ML[2] and PM in ML[2] and ML[3].endswith("；相同"), ML[1:4]
m5 = _re.search(r"改了 (\d+) 个文件：证据目录里 (\d+) 个，六个文档里的五个 (\d+) 个（KNOWN-ISSUES 没动），work/ 下两份 (\d+) 个", ML[4]); assert m5 and m5.group(3) == "5" and m5.group(4) == "2", ML[4]
NALL, NEV, ND, NW = (int(m5.group(k)) for k in range(1, 5)); assert NEV + ND + NW == NALL, (NEV, ND, NW, NALL)
assert SH in ML[4] and C82 in ML[4] and C83 in ML[4] and ML[5].startswith("scripts/、app/ 相对 ") and ML[5].endswith("文件数：0"), ML[4:6]
PRJ = json.loads(m40f("pr-merge.json")); assert PRJ["mergedAt"] == "2026-12-13T04:23:08Z" and PRJ["number"] == 82 and PRJ["state"] == "MERGED"
DRV = lines(M40 + "driver.out"); assert DRV[-2:] == ["POST-MERGE RESULT: PASS", "post-merge-82 driver rc=0"] and len(DRV) == 11, DRV[-3:]
PYS = m(DRV, "全量：").rsplit(" ", 2)[0]; assert PYS == "483 passed, 11 subtests passed in 222.12s (0:03:42)", PYS
GS = m(DRV, "文档守卫：").rsplit(" ", 2)[0]; assert GS == "42 passed in 3.11s" and m(DRV, "model_check：").startswith("pass=15 fail=0") and m(DRV, "清单：") == "50 个目录 rc=0"
END = _re.search(r"检出是否干净：\[\] 负载 [\d.]+ [\d.]+ [\d.]+ (\d\d:\d\d:\d\d)", DRV[8]).group(1); assert END == "23:28:05", END
PYH = lines(M40 + "pytest.txt")[0]; PYT0 = _re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载", PYH).group(1); assert PYT0[-8:] == "23:24:05" and MC in PYH, (PYT0, PYH[:50])
def endof(name):
    D = lines(M40 + name); assert D[-2:] == ["PRE-MERGE RESULT: PASS", "pre-merge-82 driver rc=0"], D[-3:]
    e = _re.search(r"检出是否干净：\[\] 负载 [\d.]+ [\d.]+ [\d.]+ (\d\d:\d\d:\d\d)$", D[8]); assert e, D[8]
    return m(D, "全量：").rsplit(" ", 2)[0], m(D, "文档守卫：").rsplit(" ", 2)[0], e.group(1)
R1 = endof("premerge/first-out.txt"); R2 = endof("premerge/second-out.txt"); R3 = endof("premerge/driver.out")
assert R1[0] == "483 passed, 11 subtests passed in 221.29s (0:03:41)" and R2[0] == "483 passed, 11 subtests passed in 222.10s (0:03:42)" and R3[0] == "483 passed, 11 subtests passed in 220.80s (0:03:40)", (R1[0], R2[0], R3[0])
assert (R1[1], R2[1], R3[1]) == ("42 passed in 3.01s", "42 passed in 3.00s", "42 passed in 2.73s") and (R1[2], R2[2], R3[2]) == ("22:14:33", "22:58:27", "23:19:24"), (R1, R2, R3)
PYH3 = lines(M40 + "premerge/pytest.txt")[0]; PY3T0 = _re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载", PYH3).group(1); assert PY3T0[-8:] == "23:15:27" and SH in PYH3, (PY3T0, PYH3[:50])
assert R1[2] < R2[2] < PY3T0[-8:] < R3[2] < "23:23:08" < PYT0[-8:], (R1[2], R2[2], PY3T0, R3[2])      # 三个提交的三遍 → 合并 → 合并后
RV = m40f("reviews/review47-3.md").rstrip(NL).split(NL); RS = hashlib.sha256(open(R + "/" + M40 + "reviews/review47-3.md", "rb").read()).hexdigest()[:16]
assert RV[0] == "通过；阻塞 0 条、不阻塞 2 条" and len(RV) == 111 and RS == "58ea6611c28a80a7", (len(RV), RS)
RPL = len(m40f("reviews/review47-3-prompt.md").rstrip(NL).split(NL)); assert SH in m40f("reviews/review47-3-prompt.md")
REV48 = m40f("reviews/review48-1.md").rstrip(NL).split(NL); RS48 = hashlib.sha256(open(R + "/" + M40 + "reviews/review48-1.md", "rb").read()).hexdigest()[:16]
assert REV48[0] == "通过；阻塞 0 条、不阻塞 7 条。" and len(REV48) == 151 and RS48 == "0b291cc6270a9265", (len(REV48), RS48)
RPL48 = len(m40f("reviews/review48-1-prompt.md").rstrip(NL).split(NL)); assert "6e0e441a" in m40f("reviews/review48-1-prompt.md")
assert "前两遍的汇总行里没有提交号" in rd(M40 + "README.md") and "4b. 这一笔的只读审查（review48-1" in rd(M40 + "README.md"), "m40 的 README 还没重出（2b 节的依据、4b 节）"
assert PYS in m40f("reviews/pr-comment-82.md") and MC in m40f("reviews/pr-comment-82.md")
M39R = rd("work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md"); assert "三份审查结论（review46-5、review47-1、review47-2）" in M39R and "m38 重出也要它" not in M39R, "m39 的 README「复现」里那两处还没改"
K1, K2 = ("第 46 轮确认 review47-3 指出（两条小处）", "第 46 轮收尾时自己碰到（PR #82 合并之后跑第一遍回测）")

# ---------------- work/LOG.md
log = out[LP]
H46 = "## 2026-12-12 第 46 轮：PR #82 的合并记录和合并后的回测（PR #83；证据 m40）"
P1 = B(r'''**PR #82 合并。** 2026-12-12 23:23:08 合并（gh 记的 mergedAt 是 2026-12-13T04:23:08Z），合并提交 ''' + T(MC) + r'''（父提交 ''' + T(PM) + r'''、''' + T(SH) + r'''；树同 ''' + T(SH) + r'''）。PR 一共三个提交（从新到旧 ''' + T(SH) + r'''、''' + T(C82) + r'''、''' + T(C83) + r'''），相对 ''' + T(PM) + r''' 改了 ''' + str(NALL) + r''' 个文件：证据目录里 ''' + str(NEV) + r''' 个，六个文档里的五个 ''' + str(ND) + r''' 个（KNOWN-ISSUES 没动），''' + T("work/") + r''' 下两份 ''' + str(NW) + r''' 个（交接、阶段报告）。合并那一下只留下退出码那一行。这一笔（PR #83）补记，证据 ''' + T("work/p10-product-polish/evidence/m40-merge-82-2026-12-12/") + r'''（合并记录、回测的原件、合并前那三遍的汇总行和第三遍的逐项原件、第三个提交的确认、PR 的评论）。''')
P2 = B(r'''**PR #82 合并前的三遍和合并后的回测都 PASS。** 合并前，三个提交各在自己的干净检出上跑了一遍（前两遍只留了汇总行，逐项输出被后一遍盖掉了；第三遍有逐项原件）：''' + T(C83) + r''' 上 ''' + T(R1[0]) + r'''、四个文档守卫 ''' + T(R1[1]) + r'''，''' + R1[2] + r''' 收；''' + T(C82) + r''' 上 ''' + T(R2[0]) + r'''、''' + T(R2[1]) + r'''，''' + R2[2] + r''' 收；''' + T(SH) + r''' 上 ''' + PY3T0[-8:] + r''' 起跑、''' + R3[2] + r''' 收，''' + T(R3[0]) + r'''、''' + T(R3[1]) + r'''，PR #82 的核对脚本 ''' + T("verify-r47.sh") + ''' PASS，50 个带清单的目录 rc=0。合并后（''' + T(MC) + r''' 的干净检出上）''' + PYT0[-8:] + r''' 起跑、''' + END + r''' 收：全量 ''' + T(PYS) + r'''；model_check pass=15 fail=0；四个文档守卫 ''' + T(GS) + r'''；''' + T("verify-r47.sh") + r''' PASS；50 个带清单的证据目录 rc=0；''' + T("scripts/") + r'''、''' + T("app/") + r''' 一个文件都没动；''' + T("POST-MERGE RESULT: PASS") + r'''。合并后那一遍第一次没有开检出（合并之后没先把合并提交取到本地，驱动以 rc=2 退出，一项都没跑），''' + T("git fetch") + r''' 之后重跑——入库的是重跑的那一遍，第一遍的输出被盖掉了，没有原件。入库的验收清单没有重跑，依据见 m40 第 3 节。''')
P3 = B(r'''**第三个提交的确认（review47-3，在 ''' + T(SH) + r''' 上，同一位）。** 结论 ''' + T("work/p10-product-polish/evidence/m40-merge-82-2026-12-12/reviews/review47-3.md") + r'''（''' + str(len(RV)) + r''' 行，sha256 前 16 位 ''' + RS + r'''；任务书 ''' + str(RPL) + r''' 行）：通过；阻塞 0 条、不阻塞 2 条——m39 的 README「复现」里 ''' + T("/tmp/r47-run") + r''' 那一条写「两份审查结论」（现在是三份）；''' + T("/tmp/r46-run") + r''' 那一条把 m38 也写成少不了的（m38 的只比对不要它），''' + T("verify-r47.sh") + r''' 的头注释同一处。都不挡合并。这一笔改掉（m40 的 ''' + T("patches/patch-m39.py") + r'''，m39 重出，README 改两行）。记 H-317。''')
P5 = B(r'''**这一笔头一个提交的只读审查（review48-1，在 6e0e441a 上，新请的一位）。** 结论 ''' + T("work/p10-product-polish/evidence/m40-merge-82-2026-12-12/reviews/review48-1.md") + r'''（''' + str(len(REV48)) + r''' 行，sha256 前 16 位 ''' + RS48 + r'''；任务书 ''' + str(RPL48) + r''' 行）：通过；阻塞 0 条、不阻塞 7 条。它核过：29 份入库的文件和原件逐字节相同，merge.txt 和 git 一致，README 的每个读数都回到原件找到了，六个文档的新文字逐行读过，四个文档守卫 42 passed，''' + T("verify-r48.sh") + r''' 在它的检出里 PASS，敏感内容 0 命中。七条不阻塞，都在第二个提交里处置（m40 的 4b 节）：这里把 ''' + T("patch-m39.py") + r''' 写成「m39 的」、把 PR #82 的核对脚本说成「这一笔的」；m40 的 README 没写前两遍归属的依据；H-316 的「为什么错」写反；交接第 1 节的现状描述有五行没跟上；同步原件之后在 ''' + T(SH) + r''' 上跑它自己的核对脚本会红，README 没写（作者实跑确认）。记 H-318、H-319。''')
P4 = B(r'''**这一笔（PR #83）只做补记和小处。** 补记 PR #82 的合并和合并后的回测（证据 m40）、改上面两条；产品代码、安装器、教程、插件都没动，入库的验收清单没有重跑。合并后回测的驱动 ''' + T("post-merge-82.sh") + r''' 输出的抬头照抄写着「一个提交」（实际三个），原件不改，在 m40 第 2 节和 PR #82 的评论里注明；合并之后没先取回合并提交就跑驱动那一下记 H-316。这一笔自己的合并前整遍和合并后的回测写在 PR 正文和评论里，不再为它单开一轮文档。之后停下等用户：要拍板的 11 条（阶段报告第 7 节）和主工作区暂存区里另一个会话的文件怎么处理。''')
even_bold(H46 + P1 + P2 + P3 + P4 + P5, "work/LOG.md 第 46 轮")
if H46 in log:
    for q in (P1, P2, P3, P4, P5): assert NL + q + NL in log, "LOG 第 46 轮的小节在，但段落和这一版不一样"
    note("已有", "work/LOG.md 加第 46 轮的小节（五段）")
else:
    assert NL + P1 + NL not in log
    log = add_paras(log, [H46, P1, P2, P3, P4, P5], "work/LOG.md 加第 46 轮的小节（五段）")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
def row(n, when, kind, what, why, how, fixed, where): return "| H-%s | %s | %s | %s | %s | %s | %s | %s |" % (n, when, kind, what, why, how, fixed, where)
ROW316 = row("316", K2, "工具误用", T("gh pr merge") + " 之后没有先把合并提交取到本地（" + T("git fetch") + "）就跑合并后回测的驱动：开不出干净检出，驱动以 rc=2 退出，一项都没跑；合并后回测的驱动 post-merge-82.sh 输出的抬头照抄写着「一个提交」，实际是三个（H-312 说的是同一类：照上一份改驱动，抬头没逐句对）", "照上一轮的做法直接跑（上一轮合并之后取回过合并提交，reflog 里 21:50:05 有一次；这一轮漏了这一步）；驱动只改了变量，echo 的抬头没有逐句对", "驱动的非零退出码；读原件抬头的时候", T("git fetch") + " 之后重跑，第二遍 PASS（原件是第二遍的；第一遍的输出被盖掉）；抬头的错在 PR #82 的评论、m40 第 2 节和这里注明，原件不改", "work/p10-product-polish/evidence/m40-merge-82-2026-12-12/README.md 第 2 节、patches/post-merge-82.sh；work/LOG.md 第 46 轮")
ROW317 = row("317", K1, "事实记错", "m39 的 README「复现」里 " + T("/tmp/r47-run") + " 那一条写「两份审查结论」，第三个提交之后 " + T("reviews/") + " 下是三份结论加三份任务书；" + T("/tmp/r46-run") + " 那一条写「m38 重出也要它」，m38 的只比对不要它；verify-r47.sh 的头注释同一处", "第三个提交加了第三份审查结论、上一笔改目录清单的时候，没有把相邻的条目一起对一遍", "确认的审查者", "两处改准（m40 的 " + T("patches/patch-m39.py") + "，m39 重出）", "m39 的 README「复现」一节；m39 的 patches/verify-r47.sh 头注释；m40 的 patches/patch-m39.py")
for r_ in (ROW316, ROW317): assert r_.count(" | ") == 7 and r_.endswith(" |")
ROW318 = row("318", "第 46 轮收尾只读审查 review48-1 指出（第 1、2、4、5、6 条）", "事实记错", "work/LOG.md 第 46 轮小节把 patch-m39.py 写成「m39 的」（实际在 m40 的 patches/ 下）；同一段里把 PR #82 的核对脚本 verify-r47.sh 说成「这一笔的」（这一笔是 PR #83，它的是 verify-r48.sh）；H-316 的「为什么错」写「那一次合并提交恰好在本地」，其实上一轮合并之后取回过（reflog 里 21:50:05 有一次），这一轮是漏了这一步；交接第 1 节的现状描述有五行没跟上（开头那一段还用现在时写主线是 f86ad56a、PR #80 开着；证据页、幻觉日志条数、LOG 行数、回测驱动都还是旧的数）", "同一段里「这一笔」换了所指，写的时候没有回头看；写因果凭印象，没有查 reflog；交接只改了状态表和待办，第 1 节的现状段落没有逐句对", "只读审查", "都改准（文档脚本连脚本一起改；交接那五行按现在的树重算）", "work/LOG.md 第 46 轮；幻觉日志 H-316；work/HANDOFF.md 第 1 节和文件表；m40 的 patches/docs-r48a.py")
ROW319 = row("319", "第 46 轮收尾只读审查 review48-1 指出（第 7 条）", "工具误用", "这一笔改了 m39 的 mk39.py、verify-r47.sh 并把 /tmp/r47-run 的原件同步成改过的那一份之后，在 7bdfd468（PR #82 的头）上跑它自己的 verify-r47.sh 会停在 m39 重出那一步（原件和那一份提交里的不一样）；README 和入库脚本都没有写，同步之前的原件只在归档包里", "改旧页的脚本时只想到这一页重得出一样，没有回头看旧提交自己的核对脚本还跑不跑得通", "审查者读代码推出来，作者在 7bdfd468 的干净检出上实跑确认", "m40 的 README「复现」一节和入库脚本写明：要验 7bdfd468，先从 ~/bot-run-archive/2026-12-12-pr82/r47-run.tar.gz 取回同步之前的那两份原件", "m40 的 README「复现」一节、patches/build-61.sh、patches/build-62.sh；m40 的 patches/patch-m39.py；m40 的 verify47-on-7bdfd468.out")
for r_ in (ROW318, ROW319): assert r_.count(" | ") == 7 and r_.endswith(" |")
if "| H-316 |" not in hl: hl = insert_after(hl, "| H-315 |", [ROW316, ROW317, ROW318, ROW319], "幻觉日志加 H-316 到 H-319")
else:
    assert "| H-317 |" in hl
    if "| H-319 |" not in hl: hl = insert_after(hl, "| H-317 |", [ROW318, ROW319], "幻觉日志加 H-318、H-319")
    else: note("已有", "幻觉日志加 H-318、H-319")
hl = bump(hl, "工具误用", (107, 108), 109)
hl = bump(hl, "事实记错", (80, 81), 82)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
hl = swap(hl, HP, VK, fix(vl, [("确认 review47-2 之后两条；", "确认 review47-2 之后两条，第三个提交的确认 review47-3 之后一条，PR #82 合并之后自己又碰到一条，只读审查 review48-1 之后两条；")], "版本行里的枚举"), "幻觉日志版本行（枚举再加四条）")
nums = [int(_re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if _re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 320)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
plan = fwd(plan, [("主线现在是 " + T(PM) + "，PR #81 的合并提交；", "主线现在是 " + T(MC) + "，PR #82 的合并提交；")], "PLAN 的快进一行：主线换成 PR #82 的合并提交", PP)
plan = fwd(plan, [("合并后的回测通过（证据 m38，收尾这一笔 PR #81 记进文档）。归我们。",
                   "合并后的回测通过（证据 m38，收尾这一笔 PR #81 记进文档）。第 46 轮（PR #82、PR #83）：PR #81 的合并记录和合并后的回测（证据 m39）、PR #82 的合并记录和合并后的回测（证据 m40），都只动证据和文档；第一个提交请了只读审查（review48-1：通过，七条不阻塞都在第二个提交里处置）。归我们。"), ("合并后的回测通过（证据 m38，收尾这一笔 PR #81 记进文档）。第 46 轮（PR #82、PR #83）：PR #81 的合并记录和合并后的回测（证据 m39）、PR #82 的合并记录和合并后的回测（证据 m40），都只动证据和文档。归我们。", "合并后的回测通过（证据 m38，收尾这一笔 PR #81 记进文档）。第 46 轮（PR #82、PR #83）：PR #81 的合并记录和合并后的回测（证据 m39）、PR #82 的合并记录和合并后的回测（证据 m40），都只动证据和文档；第一个提交请了只读审查（review48-1：通过，七条不阻塞都在第二个提交里处置）。归我们。")], "PLAN：第 45 轮那一行补第 46 轮", PP)
ls = [l for l in plan.split(NL) if "主工作区快进到" in l]; assert len(ls) == 1 and ls[0].startswith("- [ ] ") and T(MC) in ls[0], ls[0][:60]      # 还没快进：不打勾
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
acc = fwd(acc, [("提交 **" + PM + "**（PR #81 的合并提交，2026-12-12 阶段收尾之后换上的；本表建立时是 b9d13f2a，", "提交 **" + MC + "**（PR #82 的合并提交，2026-12-12 第 46 轮换上的；本表建立时是 b9d13f2a，")], "ACCEPTANCE 表头：提交号换成 PR #82 的合并提交", AP)
acc = once(acc, "| " + T("python3 -m pytest -q scripts/tests") + " |", "483 条全过（最后一次整遍全过的是 " + T(PM) + "（PR #81 的合并提交，合并之后的回测），见下；",
           "483 条全过（最后一次整遍全过的是 " + T(MC) + "（PR #82 的合并提交，合并之后的回测），见下；", "ACCEPTANCE 的 pytest 行：头一句")
acc = once(acc, "| " + T("python3 -m pytest -q scripts/tests") + " |", "整遍跑过的二十次是：" + T(PM) + "（PR #81 的合并提交，在它的干净检出上；树和 " + T("eca93cbc") + " 的相同；合并之后的回测）：",
           "整遍跑过的二十四次是：" + T(MC) + "（PR #82 的合并提交，在它的干净检出上；树和 " + T(SH) + " 的相同；合并之后的回测）：" + T(PYS) + "（" + T(M40 + "pytest.txt") + "）；" + T(SH) + "（PR #82 的第三个提交，在它的干净检出上；合并之前的预跑）：" + T(R3[0]) + "（" + T(M40 + "premerge/pytest.txt") + "）；" + T(C82) + "（PR #82 的第二个提交，在它的干净检出上；合并之前的预跑）：" + T(R2[0]) + "（" + T(M40 + "premerge/second-out.txt") + "）；" + T(C83) + "（PR #82 的第一个提交，在它的干净检出上；合并之前的预跑）：" + T(R1[0]) + "（" + T(M40 + "premerge/first-out.txt") + "）；" + T(PM) + "（PR #81 的合并提交，在它的干净检出上；树和 " + T("eca93cbc") + " 的相同；合并之后的回测）：",
           "ACCEPTANCE 的 pytest 行：加第二十一到二十四次")
ROW40 = "| " + T("m40-merge-82-2026-12-12") + " | PR #82 合并后的回测（在合并提交 " + T(MC) + " 的干净检出上；全量、model_check、四个文档守卫、m39 的核对脚本、50 个带清单的目录）；它三个提交合并之前的三遍；第三个提交的确认 review47-3 和它两条小处的处置；这一笔的只读审查 review48-1 和它七条不阻塞的处置 | 0.4.7（repo " + MC + "） |"
cur40 = [l for l in acc.split(NL) if l.startswith("| " + T("m40-merge-82-2026-12-12") + " |")]
if not cur40: acc = insert_after(acc, "| " + T("m39-merge-81-2026-12-12") + " |", [ROW40], "ACCEPTANCE 第 4 节：加 m40 一行")
elif cur40 != [ROW40]:
    assert len(cur40) == 1; acc = acc.replace(cur40[0], ROW40); note("已改", "ACCEPTANCE 第 4 节：m40 一行补只读审查")
else: note("已有", "ACCEPTANCE 第 4 节：m40 一行补只读审查")
out[AP] = acc

# ---------------- 更新说明
rn = out[RP]
SECR = B(NL.join(["## 2026-12-12 · PR #82（第 46 轮）合并后的回测；收尾（PR #83）", "",
    "- **对你的影响**：没有变化。这一笔只动证据和文档：产品代码、安装器、教程、插件都没动。",
    "- **改了什么**：① PR #82 合并进主线（合并提交 " + T(MC) + "；三个提交：PR #81 的合并记录和回测、两次审查意见的处置）和它合并后的回测（证据 " + T("m40-merge-82-2026-12-12") + "）；② 第三个提交的确认（review47-3，通过，两条小处）：m39 的 README「复现」里两处措辞、核对脚本的头注释；③ 这一笔的只读审查（review48-1，通过，七条不阻塞）的处置：交接第 1 节的现状描述按现在的树改准。",
    "- **怎么确认的**：合并后的回测——全量 " + T(PYS) + "、model_check pass=15 fail=0、四个文档守卫 " + T(GS) + "、m39 的核对脚本 " + T("verify-r47.sh") + " PASS、50 个带清单的目录 rc=0。",
    "- **还没做的**：主工作区还没有快进（另一个会话的暂存区里有文件，要你定）；m23 到 m28 六页的「复现」补不了（原件清掉了）；要你拍板的 11 条（" + T("work/HANDOFF.md") + " 第 4 节待办第 2 条）等答复。"]) + NL)
even_bold(SECR, "更新说明 PR #82 一节")
first = line_at(SA, RP, "## 2026-12-12 · PR #81（第 45 轮收尾）合并后的回测")
if SECR + first in rn: note("已有", "更新说明顶部加 PR #82 合并那一节")
elif SECR.split(NL)[0] in rn:
    i, j = rn.index(SECR.split(NL)[0]), rn.index(first); assert i < j
    rn = rn[:i] + SECR + rn[j:]; note("已改", "更新说明顶部 PR #82 一节补只读审查那一条")
else:
    rn = rn.replace(first, SECR + first, 1); note("新加", "更新说明顶部加 PR #82 合并那一节")
out[RP] = rn

# ---------------- 交接
ho = out[HP2]
ho = fwd(ho, [("收尾那一笔 PR #81 也已于 21:49 合并（合并提交 " + T(PM) + "），合并后的回测通过（证据 m39）。", "收尾那一笔 PR #81 也已于 21:49 合并（合并提交 " + T(PM) + "，合并后的回测通过，证据 m39）；第 46 轮 PR #82（补记 PR #81）也已于 23:23 合并（合并提交 " + T(MC) + "，合并后的回测通过，证据 m40）。")], "交接：作者的更正那一段补 PR #82", HP2)
ho = fwd(ho, [("| 主线提交 | " + T(PM) + "（PR #81）。PR #74 到 #81 八次合并后的回测都通过 | " + T("evidence/m39-merge-81-2026-12-12/README.md") + " 第 1、2 节；", "| 主线提交 | " + T(MC) + "（PR #82）。PR #74 到 #82 九次合并后的回测都通过 | " + T("evidence/m40-merge-82-2026-12-12/README.md") + " 第 1、2 节；")], "交接：主线提交一行", HP2)
ho = fwd(ho, [("最近一次有原样输出的整遍是 " + T(PM) + "（PR #81 的合并提交，合并之后的回测）上 " + T("483 passed, 11 subtests passed in 220.18s (0:03:40)") + " | " + T("ACCEPTANCE.md:105") + "；" + T("evidence/m39-merge-81-2026-12-12/pytest.txt") + " |",
               "最近一次有原样输出的整遍是 " + T(MC) + "（PR #82 的合并提交，合并之后的回测）上 " + T(PYS) + " | " + T("ACCEPTANCE.md:105") + "；" + T("evidence/m40-merge-82-2026-12-12/pytest.txt") + " |")], "交接：测试一行", HP2)
ho = fwd(ho, [("，PLAN 第 45 轮那一行已打勾（" + T("PLAN.md:133") + "）。", "，PLAN 第 45 轮那一行已打勾（" + T("PLAN.md:133") + "）；第 46 轮 PR #82 也已合并（合并提交 " + T(MC) + "，合并后的回测通过，证据 m40）。")], "交接第 4 节：待办第 1 条跟上 PR #82", HP2)
ho = fwd(ho, [("第 1 节里「PR #80 开着」那几句是合并之前写的；", "第 1 节开头那一段在 PR #83 里按 PR #82 合并之后改写过（原稿写的是 PR #80 开着的时候）；")], "交接：作者的更正那一句跟上第 1 节的改写", HP2)
ho = swap(ho, HP2, "p10 产品打磨做到第 45 轮", "p10 产品打磨做到第 46 轮，Linux 阶段在收尾，三条完成标准（好用、稳、拿得出手）都还只是部分达标。主线是 " + T(MC) + "（PR #82 的合并提交，2026-12-12 23:23:08 当地时间），合并后的回测通过；PR #74 到 #82 九次合并后的回测都通过。第 45 轮的收尾（只读审查整段分支、阶段报告、这一份交接）在 PR #80 里，它和补记用的 PR #81、PR #82 都已合并（读数在 m38、m39、m40）。这一份交接最近一次更新所在的 PR #83（第 46 轮的收尾：补记 PR #82 的合并）合并之后，主线是它的合并提交，读数在 PR 的正文和评论里——不再为记合并单开一轮文档。本地看到的 " + T("origin/main") + " 是 " + T(MC) + "。", "交接第 1 节：开头那一段按 PR #82 合并之后改写")
ho = swap(ho, HP2, "上一轮「合并后回测」的驱动是", "最近一次「合并后回测」的驱动是 PR #82 的 " + T("post-merge-82.sh") + "（入库在 " + T("evidence/m40-merge-82-2026-12-12/patches/") + "）：在合并提交的干净检出上依次跑全量、model_check 的用例、四个文档守卫、上一页入库的核对脚本、全部带清单目录的清单，约 5 分钟；跑之前先把合并提交取到本地。它写死了开发机路径和游离检出的位置，照着改，别原样跑（" + T("evidence/m40-merge-82-2026-12-12/README.md") + " 的「复现」一节）。", "交接：回测驱动一段")
EV = R + "/work/p10-product-polish/evidence"
NDIRS = sorted(d for d in os.listdir(EV) if os.path.isdir(EV + "/" + d)); NRM = sum(1 for d in NDIRS if os.path.isfile(EV + "/" + d + "/README.md")); NSUM2 = sum(1 for d in NDIRS if os.path.isfile(EV + "/" + d + "/SHA256SUMS"))
assert (len(NDIRS), NSUM2) == (54, 51) and NRM >= 48, (len(NDIRS), NSUM2, NRM)      # 不带清单的三个：base-eval、m1-permissions、product-audit
ho = swap(ho, HP2, "证据页：51 个目录", "| " + T("work/p10-product-polish/evidence/") + " | 证据页：" + str(len(NDIRS)) + " 个目录，" + str(NRM) + " 个有 README.md，" + str(NSUM2) + " 个带清单。每页开头是一句话结论，末尾多数有「复现」 | " + T("ACCEPTANCE.md") + " 第 4 节有索引；最新的一页是 " + T("m40-merge-82-2026-12-12") + " |", "交接：文件表里证据页一行")
ho = swap(ho, HP2, "AI 幻觉日志，288 条", "| " + T("docs/product/AI-HALLUCINATION-LOG.md") + " | AI 幻觉日志，" + str(nums[-1]) + " 条 | 第 4 节「已经落成工具或判据的防再犯措施」 |", "交接：文件表里幻觉日志一行")
NLG = log.count(NL); L45 = [i for i, l in enumerate(log.split(NL), 1) if l.startswith("## 2026-12-12 第 45 轮")]; assert len(L45) == 1 and NLG == 3240, (L45, NLG)      # 这一笔加完第 46 轮小节（五段）之后是 3240 行
ho = swap(ho, HP2, "全局日志，每轮一节；3200 行", "| " + T("work/LOG.md") + " | 全局日志，每轮一节；" + str(NLG) + " 行，只读最后两节 | 第 45、46 轮（" + str(L45[0]) + " 到 " + str(NLG) + " 行） |", "交接：文件表里 LOG 一行")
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
