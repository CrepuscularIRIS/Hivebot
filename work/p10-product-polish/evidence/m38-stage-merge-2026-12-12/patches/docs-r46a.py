#!/usr/bin/env python3
"""第 45 轮收尾这一笔（PR #81）：PR #80 的合并记录、合并后的回测、第三次复查（review46-3）四条残留的处置，写进六个文档、阶段报告和交接。
要改的行从 SA（7ef6e23e，PR #80 的合并提交）里取；读数从 m38 里的文件读。
用法：docs-r46a.py <检出> [--write] [--strict-first]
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
SA = "7ef6e23e"      # 要改的行从它里面取（PR #80 的合并提交）
# ---------------- 这一笔自己的常量和读数（第 45 轮收尾这一笔，PR #81）
def sh(*a): return subprocess.check_output(["git", "-C", R] + list(a)).decode("utf-8").strip()
M38 = "work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/"
SRP, HP2 = "work/p10-product-polish/STAGE-REPORT-2026-12-12.md", "work/HANDOFF.md"
for p in (LP, PP, AP, RP, HP, SRP, HP2):
    out[p] = rd(p)
def m38f(rel): return rd(M38 + rel)
def lines(p): return rd(p).rstrip(NL).split(NL)
import hashlib, json
ML = m38f("merge.txt").rstrip(NL).split(NL)
MC = "7ef6e23e"; SH3 = "8ddf36e5"; C2 = "0a080610"; C1 = "ba8a23b7"
assert ML[1].startswith("合并提交：" + MC) and "gh 记的 mergedAt 是 2026-12-13T01:47:26Z，就是当地的 20:47:26" in ML[1] and ML[2].startswith("父提交：") and SH3 in ML[2] and ML[3].endswith("；相同"), ML[1:4]      # 第 0 行是说明
m5 = re.search(r"改了 (\d+) 个文件：证据目录里 (\d+) 个，六个文档 (\d+) 个，work/ 下四份 (\d+) 个，测试 (\d+) 个", ML[4]); assert m5 and m5.group(3) == "6" and m5.group(5) == "1", ML[4]
NALL, NEV, ND, NW, NT = (int(m5.group(k)) for k in range(1, 6)); assert (ND, NW, NT) == (6, 4, 1) and NEV + ND + NW + NT == NALL, (NEV, ND, NW, NT, NALL)      # 第二个提交：原来 NW、ND 对调了（第四次核对的第 1 条）
assert SH3 in ML[4] and C2 in ML[4] and C1 in ML[4] and ML[5].startswith("scripts/、app/ 相对 ") and "evidence_readme_sources_test.py" in ML[5] and ML[5].endswith("文件数：0")      # 第 5 行是 scripts/、app/ 的改动那一行
DRV = m38f("driver.out").rstrip(NL).split(NL); assert DRV[-2:] == ["POST-MERGE RESULT: PASS", "driver rc=0"] and len(DRV) == 11, DRV[-3:]
def m(l, key):
    x = [v for v in l if v.startswith(key)]; assert len(x) == 1, (key, len(x))
    return x[0][len(key):].strip()
PYS = m(DRV, "全量：").rsplit(" ", 2)[0]; assert PYS == "483 passed, 11 subtests passed in 218.65s (0:03:38)", PYS
MCS = m(DRV, "model_check：").rsplit(" ", 2)[0]; assert MCS == "pass=15 fail=0", MCS
GS = m(DRV, "文档守卫：").rsplit(" ", 2)[0]; assert GS == "42 passed in 2.43s", GS
assert m(DRV, "核对脚本：") == "检出还原干净 VERIFY RESULT: PASS verify-r45 rc=0" and m(DRV, "清单：") == "48 个目录 rc=0"
END = re.search(r"检出是否干净：\[\] 负载 [\d.]+ [\d.]+ [\d.]+ (\d\d:\d\d:\d\d)", DRV[8]).group(1)
PYH = lines(M38 + "pytest.txt")[0]; PYT0 = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载", PYH).group(1); assert MC + "（PR #80；三个提交，合并之后的回测" in PYH and PYT0[-8:] == "20:47:56" and END == "20:51:49", (PYT0, END)
DRV2 = m38f("premerge/driver.out").rstrip(NL).split(NL); assert DRV2[-2:] == ["PRE-MERGE RESULT: PASS", "driver rc=0"], DRV2[-3:]
PYS2 = m(DRV2, "全量：").rsplit(" ", 2)[0]; GS2 = m(DRV2, "文档守卫：").rsplit(" ", 2)[0]; assert PYS2 == "483 passed, 11 subtests passed in 219.42s (0:03:39)" and GS2 == "42 passed in 2.85s", (PYS2, GS2)
END2 = re.search(r"检出是否干净：\[\] 负载 [\d.]+ [\d.]+ [\d.]+ (\d\d:\d\d:\d\d)", DRV2[8]).group(1)
PYH2 = lines(M38 + "premerge/pytest.txt")[0]; PY2T0 = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载", PYH2).group(1); assert SH3 in PYH2 and PY2T0[-8:] == "20:39:04" and END2 == "20:42:59", (PY2T0, END2)
RV3 = m38f("reviews/review46-3.md").rstrip(NL).split(NL); RS3 = hashlib.sha256((R + "/" + M38 + "reviews/review46-3.md") and open(R + "/" + M38 + "reviews/review46-3.md", "rb").read()).hexdigest()[:16]
assert RV3[0].startswith("通过；阻塞 0 条、不阻塞 4 条（都是处置之后残留的小处") and len(RV3) == 57 and RS3 == "4ecdfd18c9602001", (len(RV3), RS3)
PRJ = json.loads(rd(M38 + "pr-merge.json")); assert PRJ["mergedAt"] == "2026-12-13T01:47:26Z"
PRL = "2026-12-12 20:47:26 合并（gh 记的 mergedAt 是 " + PRJ["mergedAt"] + "），合并提交 " + T(MC) + "（父提交 " + T("f86ad56a") + "、" + T(SH3) + "；树同 " + T(SH3) + "）。"
M37R = rd("work/p10-product-polish/evidence/m37-stage-close-2026-12-12/README.md")
assert "因此改了四处文字" in M37R, "m37 的 3c 节那一句还没有改"

def once(s, key, old, new, what):      # 改一段里的一处；已经有了就只核对
    ls = [l for l in s.split(NL) if key in l]; assert len(ls) == 1, (what, len(ls))
    if new in ls[0]:
        assert old not in ls[0], (what, "新旧都在"); note("已有", what); return s
    assert ls[0].count(old) == 1, (what, ls[0].count(old)); note("已改", what); return s.replace(ls[0], ls[0].replace(old, new, 1))

# ---------------- work/LOG.md
log = out[LP]
log = once(log, "**复查（第二个提交，同一位审查者；review46-2）。**", T("docs-r45b.py") + " 改了这一处文字，六个文档重放了一遍。",
           T("docs-r45b.py") + " 为这一处改了文字（它一共改了四处：这一处，跟着 34 页和更新说明的说法改的三处——第三次复查 review46-3 的 N4），六个文档重放了一遍。", "LOG 第 45 轮：docs-r45b.py 改的是四处")
Q6 = B(r'''**最后一个提交合并之前的整遍 PASS（''' + SH3 + r''' 的干净检出上）。** ''' + PY2T0[-8:] + r''' 起跑、''' + END2 + r''' 收：全量 ''' + T(PYS2) + r'''；model_check pass=15 fail=0；四个文档守卫 ''' + T(GS2) + r'''；m37 的核对脚本 ''' + T("verify-r45.sh") + r''' PASS；48 个带清单的证据目录 rc=0；相对 ''' + T(C2) + r''' 的改动里 ''' + T("scripts/") + r'''、''' + T("app/") + r''' 只有那一条测试，不在证据目录、六个文档、那一条测试、三份工作文件和 ''' + T("T28b.md") + r''' 里的改动数 0（''' + T("/tmp/r45-run/premerge80c.out") + r'''；原件入库在 m38 的 ''' + T("premerge/") + r'''）。读数出来之后请了第三次复查（下一段），通过之后才合并。''')
Q7 = B(r'''**合并（PR #80）。** ''' + PRL + r'''合并那一下只留下退出码那一行（''' + T("pr-merge.txt") + r'''；gh 自己的输出没有留），合并这件事靠的是 ''' + T("pr-merge.json") + r''' 和 git（''' + T("merge.txt") + r'''，mk38.py 生成）。PR 一共三个提交（从新到旧 ''' + "、".join(T(c) for c in (SH3, C2, C1)) + r'''），相对 ''' + T("f86ad56a") + r''' 改了 ''' + str(NALL) + r''' 个文件：证据目录里 ''' + str(NEV) + r''' 个，六个文档 ''' + str(ND) + r''' 个，''' + T("work/") + r''' 下四份 ''' + str(NW) + r''' 个（交接、阶段报告、''' + T("LEARNINGS.md") + r'''、''' + T("T28b.md") + r''' 的回执），测试 1 个（''' + T("scripts/tests/evidence_readme_sources_test.py") + r'''）。这一笔记在收尾这一笔（PR #81）里：证据 ''' + T("work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/") + r'''（merge.txt、pr-merge.json、pr-merge.txt、driver.out、pytest.txt、model-check.txt、doc-guards.txt、verify.txt、verify/verify.out、sums.txt、patches/post-merge-80.sh、patches/pre-merge-80c.sh、premerge/ 下六份、reviews/review46-3.md、reviews/review46-3-prompt.md 及这一笔的脚本）。''')
Q8 = B(r'''**合并后的回测 PASS（''' + MC + r''' 的干净检出上）。** ''' + PYT0[-8:] + r''' 起跑、''' + END + r''' 收：全量 ''' + T(PYS) + r'''；model_check ''' + T(MCS) + r'''；四个文档守卫 ''' + T(GS) + r'''；m37 的核对脚本 ''' + T("verify-r45.sh") + r''' PASS（docs-r45b.py、docs-r45c.py 严跑干跑，六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同；m37 重出 188 行 71 个文件一样；守卫 5 passed；k086-regen.sh PASS）；48 个带清单的证据目录 rc=0；''' + T("scripts/") + r'''、''' + T("app/") + r''' 相对 ''' + T("f86ad56a") + r''' 只多那一条测试，范围外的改动数 0；检出干净；''' + T("POST-MERGE RESULT: PASS") + r'''、driver rc=0（''' + T("/tmp/r45-run/postmerge80.out") + r'''）。入库的验收清单没有重跑，依据是这一回的改动范围：清单第 2 到 12 步、它调的脚本和演示脚本都不读这些（m38 第 3 节）。''')
Q9 = B(r'''**第三次复查（review46-3，在 ''' + SH3 + r''' 上，同一位）。** 结论 ''' + T("work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/reviews/review46-3.md") + r'''（57 行，sha256 前 16 位 ''' + RS3 + r'''）：通过；阻塞 0 条、不阻塞 4 条，都是处置之后残留的小处。它核过 C1 到 C10 的处置，复现了第三版守卫在 ''' + T(C2) + r''' 上红在 m37，按登记的数法数 K-055（8996cd52 上 61 行、59 个文件；''' + T(C1) + r''' 上 70 行、67 个文件；''' + T(SH3) + r''' 上 71 行、68 个文件），跑了 ''' + T("verify-r45.sh") + r''' PASS，凭证扫描 0 命中。四条的处置（这一笔）：**N1** ACCEPTANCE 表头按 C4 改成「多数行」还是说满——证据列带提交号的只有 AC-1、AC-6、AC-8、AC-10 四行，改成「四行」（H-300）；**N2** PLAN 的 K-055 行的数没写是哪个提交上的，两个提交上的数都写上（H-301）；**N3** 更新说明里「m37 的 README 里两处错」实为三处；**N4** m37 的 3c 节和这里「改了一处文字」实为四处（H-302；m37 重出）。这一笔（PR #81）自己的合并前整遍写在它的正文里，不进文档；它合并之后也不再为它单开证据页，那一遍的读数只写进 PR 正文和给用户的状态。''')
even_bold(Q6 + Q7 + Q8 + Q9, "work/LOG.md 第 45 轮收尾")
Q10 = B(r'''**第四次核对（review46-4，在这一笔的第一个提交 e1f4c624 上，新请的一位）。** 结论 ''' + T(M38 + "reviews/review46-4.md") + r'''（74 行，sha256 前 16 位 79d5418b4c52c4fe）：通过；阻塞 0 条、不阻塞 10 条（新错 7、残留 3）。它核过：N1 到 N4 的处置；m38 的 merge.txt 和 git 一致，26 个文件和原件 sha256 相同；m37 三个脚本的改法没有改变以前的文档（干净克隆里用改过的 docs-r45b.py、docs-r45c.py 重放，九个文件和 8ddf36e5 逐字节相同）；verify-r46.sh PASS；幻觉日志 302 条的分类对；scripts/、app/ 一个文件没动，凭证扫描 0 命中。十条的处置（这一笔的第二个提交）：这一段上面「合并」那一段里两个数抄反（六个文档、work/ 下四份——取数的变量名对调了）；PLAN 的「主工作区快进」那一行没做的事打了勾；m38 把验收清单上一遍所在的提交写成 PR #78 的合并提交（实为 PR #77 的 4eedec91）；这里两处指错；ACCEPTANCE 表头多一个右括号；m38 没有点出原件抬头把第三个提交写成「第二个提交」；交接的待办第 1 条和阶段报告里两处没跟上 PR #80 合并；pre-merge-81.sh 里照抄来的旧话。记 H-303 到 H-305。''')
even_bold(Q10, "work/LOG.md 第 45 轮第四次核对")
add = [q for q in (Q6, Q7, Q8, Q9, Q10) if q not in log]; assert len(add) in (0, 5), len(add)
if add: log = add_paras(log, add, "work/LOG.md 第 45 轮加合并、合并前后的两遍、第三次复查、第四次核对五段")
else: note("已有", "work/LOG.md 第 45 轮加合并、合并前后的两遍、第三次复查、第四次核对五段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
def row(n, when, kind, what, why, how, fixed, where): return "| H-%s | %s | %s | %s | %s | %s | %s | %s |" % (n, when, kind, what, why, how, fixed, where)
WR3 = "第 45 轮第三次复查 review46-3 指出"
ROWS = [
    row("300", WR3 + "（N1）", "事实记错", "ACCEPTANCE 表头按上一次复查的 C4 改成「表里多数行的提交号写在证据列里」，还是说满：证据列带提交号的只有 AC-1、AC-6、AC-8、AC-10 四行，AC-2 的在「怎么验」列，AC-9 引的是文档", "改那一句的时候凭印象写，没有回到表里数哪几行有提交号", "审查者对着表逐行数了", "改成「四行的提交号写在证据列里，AC-2 的在「怎么验」列，其余各行没有写」", "docs/product/ACCEPTANCE.md 表头"),
    row("301", WR3 + "（N2）", "事实记错", "PLAN 的 K-055 行写「70 行、67 个文件」，是 ba8a23b7 上的数，没写提交号；8ddf36e5 上是 71 行、68 个文件", "转抄审查者重数的那个数时，把「在哪个提交上」丢了", "审查者按登记的数法在三个提交上各数了一遍", "两个提交上的数都写上，写明是审查者数的、每收一批证据脚本就多几行", "work/p10-product-polish/PLAN.md 的 K-055 行"),
    row("303", "第 45 轮第四次核对 review46-4 指出（第 1、3 条）", "事实记错", "work/LOG.md 里 PR #80 改动分类的两个数抄反（写成「六个文档 4 个、work/ 下四份 6 个」，实际是 6 和 4）；m38 的 README 把验收清单上一遍所在的提交写成 f095e31f（PR #78 的合并提交），实际是 4eedec91（PR #77 的）", "取数的变量名和正则的组对调了，断言只核了其中两个值；清单那一句是照上一页的句子改的，没有回 m35 核", "核对的人对着 merge.txt 和 m35 的 README", "改准；断言改成五个值全核、加和也对；清单那一句两个地方都改", "work/LOG.md 第 45 轮；m38 的 README 第 1、3 节"),
    row("304", "第 45 轮第四次核对 review46-4 指出（第 2、6、8、9、10 条）", "工具误用", "PLAN「主工作区快进」那一行还没做的事打了勾（改那一行文字的时候把勾选框一起换了，同一个提交里另外四处都写着「还没快进」）；ACCEPTANCE 表头多一个右括号；交接的待办第 1 条、阶段报告里两处没跟上 PR #80 合并；驱动的说明里留着照抄来的旧话", "改文字的时候顺手改了不该改的字符，改完没有逐行回读；几份文件里同一件事的状态没有一起改", "核对的人逐处对了括号和状态", "不打勾；括号补平；待办和阶段报告跟上；驱动说明改准", "work/p10-product-polish/PLAN.md 的快进行；docs/product/ACCEPTANCE.md 表头；work/HANDOFF.md；阶段报告 §2.1、§3.2；m38 的 patches/pre-merge-81.sh"),
    row("305", "第 45 轮第四次核对 review46-4 指出（第 4、5、7 条）", "事实记错", "work/LOG.md 里两处指错：说验收清单的依据「同 m37 第 3 节」（那一段在 m37 第 2 节，而且这一回的范围不同）、说这一笔合并后的读数「记在 PLAN 那一行的说明里」（那一行里没有读数）；m38 的 README 没有点出原件的抬头把第三个提交写成「第二个提交」", "写指代的时候凭印象，没有回到被指的那一处看", "核对的人逐处翻了", "改准；2b 节点出原件抬头的错", "work/LOG.md 第 45 轮；m38 的 README 2b 节"),
    row("302", WR3 + "（N3、N4）", "事实记错", "两处数错：更新说明里「m37 的 README 里两处错」实为三处（C2、C8、C9）；m37 的 3c 节和 work/LOG.md 里「docs-r45b.py 改了一处文字」实为四处（为守卫改的一处，跟着 34 页和更新说明的说法改的三处）", "写处置的时候只记了最先想到的那一处，改完没有回头数一共改了几处", "审查者对着提交逐处数了", "改准（m37 重出）", "docs-public/RELEASE-NOTES.md；m37 的 3c 节；work/LOG.md 第 45 轮"),
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-3") and l.endswith(" |"), l[:12]
assert sorted(int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in ROWS) == [300, 301, 302, 303, 304, 305]
hl = insert_after(hl, "| H-299 |", sorted(ROWS, key=lambda l: int(re.search(r"[|] H-(\d+) [|]", l).group(1))), "幻觉日志加 H-300 到 H-305")
hl = bump(hl, "事实记错", (72, 75), 77)
hl = bump(hl, "工具误用", (97, 99), 100)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
hl = swap(hl, HP, VK, fix(vl, [("复查 review46-2 之后五条；", "复查 review46-2 之后五条，第三次复查 review46-3 之后三条，第四次核对 review46-4 之后三条；")], "版本行里的枚举"), "幻觉日志版本行（枚举再加一条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 306)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
plan = fwd(plan, [("（第二个、第三个提交里；证据 m37；只差合并和合并后的回测，PR #80）。归我们。", "（第二个、第三个提交里；证据 m37）。PR #80 已合并（合并提交 " + T(MC) + "），合并后的回测通过（证据 m38，收尾这一笔 PR #81 记进文档）。归我们。")], "PLAN 的第 45 轮一行：打勾、合并和回测", PP)
ls = [l for l in plan.split(NL) if "主工作区快进到 PR #8" in l]; assert len(ls) == 1, len(ls)
cur = ls[0]
if "主工作区快进到 PR #81 的合并提交" not in cur:      # 还没快进：不打勾（第四次核对的第 2 条）
    assert cur.startswith("- [ ] ") and "PR #80 的合并提交" in cur, cur[:60]
    nl = cur.replace("主工作区快进到 PR #80 的合并提交", "主工作区快进到 PR #81 的合并提交").replace("（主线现在是 " + T("f86ad56a") + "；这一行原先的目标是 " + T("f095e31f") + "，PR #78 合并之后，再之前是 " + T("4eedec91") + "；",
        "（主线现在是 " + T(MC) + "，PR #80 的合并提交；这一行原先的目标是 PR #80 的合并提交、再之前是 " + T("f095e31f") + "（PR #78 合并之后）、" + T("4eedec91") + "（PR #77 合并之后）；")
    assert nl != cur and T(MC) in nl, nl[:120]
    plan = plan.replace(cur, nl); note("已改", "PLAN 的快进一行：目标写成 PR #81 的合并提交（不打勾）")
else:
    assert cur.startswith("- [ ] "); note("已有", "PLAN 的快进一行：目标写成 PR #81 的合并提交（不打勾）")
plan = fwd(plan, [("第 45 轮复查 review46-2 按同一数法重数是 70 行、67 个文件——它第一份报告里的 64 行、61 个文件数错了，作废）", "第 45 轮第三次复查 review46-3 按同一数法数：" + T(C1) + " 上 70 行、67 个文件，" + T(SH3) + " 上 71 行、68 个文件——每收一批证据脚本就多几行；它第一份报告里的 64 行、61 个文件数错了，作废）")], "PLAN 的 K-055 一行：数写明是哪两个提交上的", PP)
out[PP] = plan

plan = fwd(plan, [("- [ ] 第 45 轮：PR #79 的合并记录和合并后的回测", "- [x] 第 45 轮：PR #79 的合并记录和合并后的回测")], "PLAN 的第 45 轮一行：打勾", PP)
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
acc = fwd(acc, [("提交 **b9d13f2a**（本表建立时；之后每次合并的回测记在 work/LOG.md。2026-12-12 说明：表里多数行的提交号写在证据列里（AC-3、AC-4、AC-5、AC-7、AC-9 这五行没有写提交号，它们各引自己的证据页；复查 review46-2 的 C4），最近一次整遍全过的提交见第 3 节 pytest 那一行；这里的提交号在阶段收尾时换成这一阶段的最后一个合并提交，要等 PR #80 合并）。",
                 "提交 **" + MC + "**（PR #80 的合并提交，2026-12-12 阶段收尾时换上的；本表建立时是 b9d13f2a，之后每次合并的回测记在 work/LOG.md。2026-12-12 说明：表里四行（AC-1、AC-6、AC-8、AC-10）的提交号写在证据列里，AC-2 的写在「怎么验」列，其余各行没有写提交号、各引自己的证据页或文档；复查 review46-2 的 C4、review46-3 的 N1），最近一次整遍全过的提交见第 3 节 pytest 那一行。")], "ACCEPTANCE 表头：提交号换成合并提交、那一句改准", AP)
acc = once(acc, "| " + T("python3 -m pytest -q scripts/tests") + " |", "483 条全过（最后一次整遍全过的是 " + T(C1) + "（PR #80 的第一个提交，合并之前的预跑），见下；主线上带着这 483 条的整遍等 PR #80 合并之后跑，读数记在那一次的文档更新里；",
           "483 条全过（最后一次整遍全过的是 " + T(MC) + "（PR #80 的合并提交，合并之后的回测），见下；", "ACCEPTANCE 的 pytest 行：头一句")
acc = once(acc, "| " + T("python3 -m pytest -q scripts/tests") + " |", "整遍跑过的十五次是：" + T(C1) + "（PR #80 的第一个提交，在它的干净检出上；合并之前的预跑）：",
           "整遍跑过的十七次是：" + T(MC) + "（PR #80 的合并提交，在它的干净检出上；树和 " + T(SH3) + " 的相同；合并之后的回测）：" + T(PYS) + "（" + T(M38 + "pytest.txt") + "）；" + T(SH3) + "（PR #80 的第三个提交，在它的干净检出上；合并之前的预跑）：" + T(PYS2) + "（" + T(M38 + "premerge/pytest.txt") + "）；" + T(C1) + "（PR #80 的第一个提交，在它的干净检出上；合并之前的预跑）：",
           "ACCEPTANCE 的 pytest 行：加第十六、十七次")
acc = insert_after(acc, "| " + T("m37-stage-close-2026-12-12") + " |", ["| " + T("m38-stage-merge-2026-12-12") + " | PR #80 合并后的回测（在合并提交 " + T(MC) + " 的干净检出上；全量、model_check、四个文档守卫、m37 的核对脚本、48 个带清单的目录）；最后一个提交合并之前的整遍；第三次复查 review46-3 和它四条残留的处置 | 0.4.7（repo " + MC + "） |"], "ACCEPTANCE §4 加 m38 一行")
out[AP] = acc

# ---------------- RELEASE-NOTES
rn = out[RP]
rn = fwd(rn, [("m37 的 README 里两处错、ACCEPTANCE 表头", "m37 的 README 里三处错（第三次复查 review46-3 的 N3）、ACCEPTANCE 表头")], "更新说明：第二个提交那一节里「两处错」改三处", RP)
SEC = B(r'''## 2026-12-12 · PR #80（第 45 轮阶段收尾）合并后的回测；第三次复查的处置（第 45 轮收尾，PR #81）

- **对你的影响**：没有变化。这一笔只动证据和文档：产品代码、安装器、教程、插件都没动。
- **改了什么**：① PR #80 合并进主线（合并提交 ''' + T(MC) + '''；三个提交：PR #79 的合并记录和回测、K-086 落成文档守卫、整段只读审查和两次复查的处置、阶段报告和新的交接）；② 第三次复查（review46-3，通过，四条不阻塞）的处置：ACCEPTANCE 表头那句、PLAN 里 K-055 的数、这一份说明里「两处错」改成三处、m37 的 3c 节「一处」改成四处。
- **怎么确认的**：合并后的回测——全量 ''' + T(PYS) + '''、model_check pass=15 fail=0、四个文档守卫 ''' + T(GS) + '''、m37 的核对脚本 ''' + T("verify-r45.sh") + ''' PASS、48 个带清单的证据目录 rc=0。证据 ''' + T("m38-stage-merge-2026-12-12") + '''。
- **还没做的**：主工作区还没有快进；m23 到 m28 六页的 README 仍缺；要你拍板的 11 条等答复。
''')
first = rn.split(NL)[0]; assert first.startswith("## 2026-12-12 · PR #80 的第二个提交") or first == SEC.split(NL)[0], first[:60]
if SEC.split(NL)[0] in rn: note("已有", "更新说明顶部加 PR #80 合并那一节")
else:
    rn = rn.replace(first, SEC + NL + first, 1); note("新加", "更新说明顶部加 PR #80 合并那一节")
out[RP] = rn

# ---------------- 阶段报告、交接
sr = out[SRP]
sr = fwd(sr, [("复查 review46-2 之后又改了：", "PR #80 已于 20:47 合并（合并提交 " + T(MC) + "），合并后的回测通过（证据 m38）；第四次核对 review46-4 之后又改了 §2.1、§3.2 里的合并次数；再往前，复查 review46-2 之后改过：")], "阶段报告：作者的更正那一段补一句", SRP)
sr = fwd(sr, [("出处：" + T("docs-public/RELEASE-NOTES.md:13") + "、" + T(":20") + "；", "出处：" + T("docs-public/RELEASE-NOTES.md") + "（2026-12-12 各节里提到 PR #29 的地方；那一页每次合并都加一节，行号会变）；")], "阶段报告 §7：更新说明的引用改成不帧行号", SRP)
out[SRP] = sr
ho = out[HP2]
ho = fwd(ho, [("待办第 1、8 条跟着改；阶段报告的文件名改成带日期的。其余照经理的原稿。", "待办第 1、8 条跟着改；阶段报告的文件名改成带日期的。其余照经理的原稿；另外补一句：PR #80 已于 20:47 合并（合并提交 " + T(MC) + "），合并后的回测通过（证据 m38）；第 1 节里「PR #80 开着」那几句是合并之前写的。")], "交接：作者的更正那一段补一句", HP2)
ho = fwd(ho, [("| 主线提交 | " + T("f86ad56a") + "（PR #79）。PR #74 到 #79 六次合并后的回测都通过 | " + T("evidence/m37-stage-close-2026-12-12/README.md") + " 第 1 节；", "| 主线提交 | " + T(MC) + "（PR #80）。PR #74 到 #80 七次合并后的回测都通过 | " + T("evidence/m38-stage-merge-2026-12-12/README.md") + " 第 1、2 节；")], "交接 §1：主线提交", HP2)
ho = fwd(ho, [("| PR #80 | 第一个提交 " + T("ba8a23b7") + " 已推到分支 " + T("p10-r45-stage") + "；只读审查整段分支（review46-1：通过，九条不阻塞都已处置）、阶段报告、这一份交接都在第二个提交里；合并和合并后的回测还没做 |", "| PR #80 | 已合并（合并提交 " + T(MC) + "；三个提交）；只读审查整段分支（review46-1）、复查两次（review46-2、review46-3）都通过，意见都已处置；合并后的回测通过 |")], "交接 §1：PR #80 那一行", HP2)
ho = fwd(ho, [("最近一次有原样输出的整遍是 " + T("ba8a23b7") + "（PR #80 的第一个提交，合并之前的预跑）上 " + T("483 passed, 11 subtests passed in 217.19s") + " | " + T("ACCEPTANCE.md:105") + "；" + T("evidence/m37-stage-close-2026-12-12/premerge/pytest.txt") + " |", "最近一次有原样输出的整遍是 " + T(MC) + "（PR #80 的合并提交，合并之后的回测）上 " + T(PYS) + " | " + T("ACCEPTANCE.md:105") + "；" + T("evidence/m38-stage-merge-2026-12-12/pytest.txt") + " |")], "交接 §1：测试那一行", HP2)
ho = fwd(ho, [("1. **收完 PR #80**：合并 → 合并后回测 → 把读数并进 " + T("work/LOG.md") + " 和这一份，PLAN 第 45 轮那一行打勾（" + T("PLAN.md:133") + "）。", "1. **收完 PR #80：已做完**（20:47 合并，合并提交 " + T(MC) + "，合并后的回测通过，读数在 " + T("evidence/m38-stage-merge-2026-12-12/") + "）；接着是收完收尾那一笔 PR #81（同一页证据；PLAN 第 45 轮那一行已打勾，" + T("PLAN.md:133") + "）。")], "交接第 4 节：待办第 1 条跟上", HP2)
out[HP2] = ho
sr = out[SRP]
sr = fwd(sr, [("PR #74 到 #79 六次合并后的回测都通过，最近一次 " + T("f86ad56a") + " 上 " + T("POST-MERGE RESULT: PASS") + "（" + T("PLAN.md:126-133") + "；" + T("evidence/m37-stage-close-2026-12-12/driver.out") + "）", "PR #74 到 #80 七次合并后的回测都通过，最近一次 " + T(MC) + " 上 " + T("POST-MERGE RESULT: PASS") + "（" + T("PLAN.md:126-133") + "；" + T("evidence/m38-stage-merge-2026-12-12/driver.out") + "）")], "阶段报告 §2.1：合并次数跟上 PR #80", SRP)
sr = fwd(sr, [("入库的 14 步验收清单在最近两次合并后没有重跑", "入库的 14 步验收清单在最近三次合并后没有重跑")], "阶段报告 §2.1：清单没重跑的次数", SRP)
sr = fwd(sr, [("之后两次合并没有重跑 |", "之后三次合并没有重跑 |")], "阶段报告 §3.2：清单没重跑的次数", SRP)
out[SRP] = sr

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
