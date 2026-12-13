#!/usr/bin/env python3
"""第 45 轮第一笔（PR #80 的第一个提交；阶段收尾）：PR #79 的合并记录和合并后的回测并进这一笔记（证据 m37）；K-086 落成文档守卫（先红后绿）——
work/LOG.md 加第 45 轮一节；PLAN 的 K-086 勾掉、加第 45 轮一行；ACCEPTANCE 的 pytest 行（483 条；整遍跑过的加 f86ad56a 那一次）和 §4 的 m37 一行；
KNOWN-ISSUES 的 K-086 挪到第三节留档；更新说明顶部加一节；
幻觉日志新记 H-286 到 H-288。
要改的行从 SA（f86ad56a，PR #79 的合并提交）里取；读数从 m37 里的文件读（m37 还没入库的时候读 /tmp/r45-run、/tmp/r44-run 里的原件）。
用法：docs-r45a.py <检出> [--write] [--strict-first]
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
SA = "f86ad56a"      # 要改的行从它里面取（PR #79 的合并提交）
# ---------------- 这一笔自己的常量和读数（第 45 轮第一笔：PR #79 的合并和回测、K-086 落成文档守卫）
def sh(*a): return subprocess.check_output(["git", "-C", R] + list(a)).decode("utf-8").strip()
M37 = "work/p10-product-polish/evidence/m37-stage-close-2026-12-12/"
DIRS["m37"] = M37
TESTF = "scripts/tests/evidence_readme_sources_test.py"
PM, MC, SH = "f095e31f", "f86ad56a", "c9d647ec"
def m37(rel, alt):      # 读数从 m37 里的文件读；m37 还没入库（第一遍严跑）的时候读原件
    p = R + "/" + M37 + rel
    if os.path.isfile(p):
        s = rd(M37 + rel)
        if os.path.isfile(alt): assert s == io.open(alt, encoding="utf-8").read(), ("m37 里的和原件不一样", rel)
        return s
    assert not os.path.isdir(R + "/" + M37) or not os.listdir(R + "/" + M37), ("m37 入库了一半", rel)
    return io.open(alt, encoding="utf-8").read()
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
PYT0 = re.search(r"(2026-12-12 \d\d:\d\d:\d\d)", m37("pytest.txt", "/tmp/r44-run/postmerge79/pytest.txt").split(NL)[0]).group(1)
PYEND = re.search(r"(\d\d:\d\d:\d\d)$", [l for l in m37("driver.out", "/tmp/r44-run/postmerge79.out").rstrip(NL).split(NL) if l.startswith("检出是否干净")][0]).group(1)
PYL = [l for l in m37("pytest.txt", "/tmp/r44-run/postmerge79/pytest.txt").split(NL) if re.match(r"^\d+ (passed|failed)", l)][-1]; assert PYL.startswith("478 passed, 11 subtests passed in 218.16s"), PYL
MCL = [l for l in m37("model-check.txt", "/tmp/r44-run/postmerge79/model-check.txt").split(NL) if "pass=" in l][-1].strip(); assert MCL == "pass=15 fail=0", MCL
GSL = [l for l in m37("doc-guards.txt", "/tmp/r44-run/postmerge79/doc-guards.txt").split(NL) if " passed" in l][-1]; assert GSL == "37 passed in 2.30s", GSL
NSUM = len(m37("sums.txt", "/tmp/r44-run/postmerge79/sums.txt").rstrip(NL).split(NL)); assert NSUM == 13, NSUM
VL = m37("verify/verify.out", "/tmp/r44-run/postmerge79/verify/verify.out"); M36R = [l for l in VL.split(NL) if l.startswith("m36 重出：")][-1]; assert "rc=0" in M36R and "129 行，32 个文件" in M36R, M36R
assert m37("driver.out", "/tmp/r44-run/postmerge79.out").rstrip(NL).split(NL)[-2:] == ["POST-MERGE RESULT: PASS", "driver rc=0"]
ALLF = [f for f in sh("diff", "--name-only", PM, MC).split(NL) if f]
N36 = sum(1 for f in ALLF if "/m36-post-merge-78-2026-12-12/" in f); N35 = sum(1 for f in ALLF if "/m35-post-merge-77-2026-12-12/" in f); NDOC = len(ALLF) - N36 - N35
assert sh("rev-parse", MC, MC + "^", MC + "^2").split(NL) == [sh("rev-parse", MC), sh("rev-parse", PM), sh("rev-parse", SH)]
RED1 = m37("tdd/red-first-version.out", "/tmp/r45-run/tdd-k086-red.out"); N0 = len(set(re.findall(r"'(m\d\d)-[a-z0-9-]+-2026-12-\d\d':", [l for l in RED1.split(NL) if l.startswith("E  ")][0])))
RED2 = m37("tdd/red-on-f86ad56a.out", "/tmp/r45-run/tdd/k086-red-on-f86ad56a.out"); FIXP = sorted(set(re.findall(r"'(m\d\d)-[a-z0-9-]+-2026-12-\d\d':", [l for l in RED2.split(NL) if l.startswith("E  ")][0])))
assert "1 failed, 4 passed" in RED1 and "1 failed, 4 passed" in RED2 and FIXP == ["m20", "m29", "m30", "m32", "m33", "m34"] and N0 == 13, (N0, FIXP)
GRN = m37("tdd/green.out", "/tmp/r45-run/tdd/k086-green.out").rstrip(NL).split(NL)[-1]; assert GRN.startswith("5 passed"), GRN
MUT = m37("tdd/mutate.out", "/tmp/r45-run/tdd/k086-mutate.out").rstrip(NL).split(NL); assert MUT[-1] == "MUTATION RESULT: PASS" and len(MUT) == 4, MUT
PRB = [l for l in m37("tdd/old-gen-probe.out", "/tmp/r45-run/old-gen-probe.out").rstrip(NL).split(NL) if " rc=" in l]; assert len(PRB) == 10 and all(" rc=1 | " in l for l in PRB), PRB
REG = m37("tdd/regen.out", "/tmp/r45-run/tdd/regen.out").rstrip(NL).split(NL); assert REG[-1] == "REGEN RESULT: PASS", REG[-1]
PFA = [l for l in m37("pytest-first.out", "/tmp/r45-run/pytest-a.txt").split(NL) if re.match(r"^\d+ (failed|passed)", l)][-1]; assert PFA == "1 failed, 482 passed, 11 subtests passed in 217.75s (0:03:37)", PFA
NT = 482 + 1
TS = rd(TESTF)
import importlib.util
spec = importlib.util.spec_from_file_location("k086t", R + "/" + TESTF); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
NKG = len(mod.KNOWN_GAPS); NKD = sum(len(v["dirs"]) for v in mod.KNOWN_GAPS.values())
assert (NKG, NKD) == (6, 47), (NKG, NKD)
NALL, NDALL = NKG + len(FIXP), NKD + 11
assert NALL == 12 and NDALL == 58
assert "def gaps(" in TS and "def headings(" in TS

# ---------------- work/LOG.md
log = out[LP]
H45 = "## 2026-12-12 第 45 轮：PR #79 的合并记录和合并后的回测；K-086 落成文档守卫（PR #80；证据 m37）"
P1 = B(r'''**入库。** PR #79（第 44 轮第一笔，证据 m36）合并之后没有再另开「只记上一次合并」的 PR——那样一轮套一轮；它的合并记录和合并之后的回测并进阶段收尾这一笔，证据是 m37（¤m37-stage-close-2026-12-12¤）。阶段收尾的其余部分（只读审查整段分支、manager 任务 D 写阶段报告并更新 ¤work/HANDOFF.md¤）在 PR #80 后面的提交里，m37 到时重出。''')
P2 = ("**合并。** " + B(r'''¤gh pr merge 79 --merge¤，gh 记的 mergedAt 2026-12-12T23:00:31Z（当地 18:00:31）；合并提交 ¤''' + MC + r'''¤（父提交 ¤''' + PM + r'''¤、¤''' + SH + r'''¤，树同 ¤''' + SH + r'''¤）。PR #79 三个提交（¤6db1ddb7¤、¤038728a7¤、¤c9d647ec¤）；相对 ¤''' + PM + r'''¤ 改了 ''' + str(len(ALLF)) + r''' 个文件 = m36 ''' + str(N36) + r''' + m35 ''' + str(N35) + r''' + 六个文档 ''' + str(NDOC) + r'''；¤scripts/¤、¤app/¤ 没动。'''))
P3 = (B(r'''**合并后的回测 PASS**（¤''' + MC + r'''¤ 的干净检出 /tmp/bot-wt/r45pm79；''' + PYT0[-8:] + r''' 起跑、''' + PYEND + r''' 收）：全量 ¤''' + PYL + r'''¤；model_check ¤''' + MCL + r'''¤；三个文档守卫 ¤''' + GSL + r'''¤；m36 入库的 ¤verify-r42.sh¤ PASS（六个文档逐字节相同、m36 重出一样（''' + M36R.split("（")[1].rstrip("）") + r'''）、两页的 ¤ext-test.py¤ PASS）；m1 到 m36 ''' + str(NSUM) + r''' 个目录的清单 rc=0；¤scripts/¤、¤app/¤ 相对 ''' + PM + r''' 的改动 ¤[]¤，不在证据目录和六个文档里的改动数 0；检出干净、Xvfb 0。入库的验收清单没有重跑，理由同第 44 轮。原件和读数在 m37。'''))
P4 = B(r'''**K-086 落成文档守卫（先红后绿）。** 新测试 ¤''' + TESTF + r'''¤：每个证据页 ¤patches/¤ 里 ¤mk*.py¤、¤ext-test*.py¤、¤verify-*.sh¤、¤bwrap-verify*.sh¤ 写到的每一个 /tmp 顶层目录，README 的「复现」一节都要写到（没有这一节的页查整个 README；mktemp 的模板不算；¤build-*.sh¤、¤accept-run.sh¤ 这类跑一次就完了的不在内）。**红**：最终的测试放到 ¤''' + MC + r'''¤ 的干净检出里跑，1 failed、4 passed，报出 ''' + str(len(FIXP)) + r''' 页；连同补不了的 ''' + str(NKG) + r''' 页，一共 ''' + str(NALL) + r''' 页、''' + str(NDALL) + r''' 处。**补**：m29、m30、m32、m33、m34 五页改生成脚本的原件（先断言原件和树里入库的那一份逐字节相同）再带 --write 重出，每页只动 README、mk 脚本和 SHA256SUMS；m20 的 README 不是脚本生成的，手补一句。补不了的 m23 到 m28 ''' + str(NKG) + r''' 页（''' + str(NKD) + r''' 处）：README 是 mk 脚本生成的，而重出要读的原件已经清掉——''' + str(len(PRB)) + r''' 个生成脚本在干净检出里只比对跑都是 rc=1（m37 的 ¤tdd/old-gen-probe.out¤）；缺的目录记在测试的 ¤KNOWN_GAPS¤ 表里，表和树里实际缺的逐项一样才过，新页不在这张表里。**绿**：¤''' + GRN + r'''¤；两个变异（删掉表里 m28 那一行 → 红在 m28；m34 的 README 换回改之前的 → 红在 m34；还原之后绿；m37 的 ¤tdd/mutate.out¤）；五个重出的页只比对还是一样、六个清单 rc=0（m37 的 ¤patches/k086-regen.sh¤）。带着这条守卫的第一遍全量 ¤''' + PFA + r'''¤——挂的是核对 ACCEPTANCE 里 pytest 那一行的守卫（收集到 ''' + str(NT) + r''' 条，那一行还写着 478），文档脚本改掉这一行之后才全过。''')
P5 = B(r'''**这一笔里白跑的、自己查出的。** 守卫第一版把代码块里以井号开头的注释行当成标题，「复现」一节在第一条注释处就断了，m29、m30、m31、m33 四页被误报（第一遍报出 ''' + str(N0) + r''' 页，H-286）；在 JS 的模板字符串里又写了 bash 的 PIPESTATUS 取值（H-279 同一个错，H-287）；¤k086-regen.sh¤ 第一遍 FAIL——目录名抄错、把「检出是干净的」当前提（H-288）；五页第一次带 --write 重出时跑的还是树里的旧脚本，只把脚本换成了新的、README 没动，看 ¤git status¤ 才发现，再跑一遍才对。''')
for p in (P1, P2, P3, P4, P5):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 45 轮")
if H45 in log:
    note("已有", "work/LOG.md 加第 45 轮一节")
    for p in (P1, P2, P3, P4, P5):
        assert NL + p + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [H45, P1, P2, P3, P4, P5], "work/LOG.md 加第 45 轮一节")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
ROWS = [
    B(r'''| H-286 | 第 45 轮落成 K-086 的时候自己查出（去看守卫报出来的页时） | 判据写错 | 守卫第一版把代码块里以井号开头的注释行当成标题：README「复现」一节的命令块里到处是「# 回测（…输出写 /tmp/r39-run/postmerge72）」这样的注释，一节在第一条注释处就断了，m29、m30、m31、m33 四页被报成缺目录（第一遍报出 ''' + str(N0) + r''' 页，4 页是误报） | 找标题只认行首的井号，没有先跳过围栏代码块——产品文档表头的守卫早就这么做了，写新守卫时没有照搬 | 没有照着报出来的清单去改页，先逐页去看 README 的「复现」一节和脚本里写的那一行，对不上才回头查查法 | 多报四页，没有改坏东西。纠正：¤headings()¤ 先跳过代码块，加一条测试钉住（造一页，目录写在命令块的注释里，要算写到了）；记 H-286 | ''' + M37 + r'''tdd/red-first-version.out；''' + TESTF + r''' 的 ¤headings()¤、¤test_checker_on_a_made_up_page¤ |'''),
    B(r'''| H-287 | 第 45 轮落成 K-086 的时候自己查出（当场） | 工具误用 | 在 JS 的模板字符串里又写了 bash 的 PIPESTATUS 取值（美元符号加左花括号加 PIPESTATUS[0]）：和 H-279 同一个错，程序在求值那一步就抛 ReferenceError，那条命令没有跑 | 写长命令时照上一轮的写法抄，没有把「模板里不能出现美元符号加左花括号」落成习惯 | 当场（程序失败） | 白跑一次，没有改坏东西（那一步之前写好的文件都在，后面的步骤没有跑）。纠正：退出码不用管道取，先把输出重定向进文件再看 ¤$?¤；记 H-287 | work/LOG.md 第 45 轮「这一笔里白跑的」一段 |'''),
    B(r'''| H-288 | 第 45 轮落成 K-086 的时候自己查出（第一遍跑就 FAIL） | 工具误用 | 写核对脚本 ¤k086-regen.sh¤ 时抄错两处：m20 的目录名日期写成 12-12（实为 12-10），进不去目录；把「检出是干净的」当前提，可它是要在提交之前、带着没提交的改动的检出里跑的 | 目录名凭印象写，没有从页的名字里取；前提没有想清楚它什么时候跑 | 第一遍跑就 FAIL（rc=1） | 没有改坏东西（脚本只读）。纠正：目录名改成对的；改成「跑完和跑之前的改动清单比」；第一遍的输出留在 m37；记 H-288 | ''' + M37 + r'''tdd/regen-first-run.out、同目录的 ¤patches/k086-regen.sh¤ |'''),
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:12]
hl = insert_after(hl, "| H-285 |", ROWS, "幻觉日志加 H-286 到 H-288")
hl = bump(hl, "判据写错", (91,), 92)
hl = bump(hl, "工具误用", (93,), 95)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "PR #79 只读审查之后三条，复查之后六条；" in vl, vl[-200:]
hl = swap(hl, HP, VK, fix(vl, [("PR #79 只读审查之后三条，复查之后六条；", "PR #79 只读审查之后三条，复查之后六条，第 45 轮落成 K-086 的时候三条；")], "版本行里的枚举"), "幻觉日志版本行（枚举加一条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 289)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
K86 = line_at(SA, PP, "- [ ] K-086（")
assert K86.startswith("- [ ] K-086（第 44 轮只读审查之后记）：文档守卫多一条") and K86.endswith("归我们。"), K86[:40]
K86N = K86.replace("- [ ] K-086（第 44 轮只读审查之后记）：", "- [x] K-086（第 44 轮记，第 45 轮修掉，PR #80）：", 1)[:-len("归我们。")] + B(r'''第 45 轮落成 ¤''' + TESTF + r'''¤（先红后绿）：能补的六页 m20、m29、m30、m32、m33、m34 的「复现」补齐；m23 到 m28 ''' + str(NKG) + r''' 页的原件已清掉、生成脚本重不出来，缺的 ''' + str(NKD) + r''' 处记在测试的 ¤KNOWN_GAPS¤ 表里（表和树逐项一样才过）。证据 m37。归我们。''')
if NL + K86N + NL in plan:
    assert NL + K86 + NL not in plan; note("已有", "PLAN 的 K-086 一行勾掉")
else:
    assert plan.count(NL + K86 + NL) == 1, "PLAN 的 K-086 一行对不上"
    plan = plan.replace(K86, K86N); note("已改", "PLAN 的 K-086 一行勾掉")
OLDP = line_at(SA, PP, "- [ ] 第 44 轮："); assert OLDP.endswith("归我们。"), OLDP[-20:]
OLDPN = OLDP.replace("- [ ] 第 44 轮：", "- [x] 第 44 轮：", 1)[:-len("归我们。")] + "PR #79 已合并（合并提交 " + T(MC) + "），合并后的回测通过（第 45 轮记进 m37）。归我们。"
K44 = "第 44 轮：PR #78 的合并记录、合并后的回测（证据 m36）；只读审查（review45-1"
if NL + OLDPN + NL in plan:
    assert NL + OLDP + NL not in plan; note("已有", "PLAN 的第 44 轮一行勾掉")
else:
    assert plan.count(NL + OLDP + NL) == 1, "PLAN 的第 44 轮一行对不上"
    plan = plan.replace(OLDP, OLDPN); note("已改", "PLAN 的第 44 轮一行勾掉")
NEWP = "- [ ] 第 45 轮：PR #79 的合并记录和合并后的回测、K-086 落成文档守卫（证据 m37）；阶段收尾——只读审查整段分支、manager（任务 D）写阶段报告并更新 " + T("work/HANDOFF.md") + "（PR #80）。归我们。"
plan = insert_after(plan, K44, [NEWP], "PLAN 加第 45 轮一行")
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
A1 = "478 条全过（最后一次整遍全过的是 " + T(PM) + "，见下；收集到的条数也是 478；第 40 轮多了 11 条："
A1N = str(NT) + " 条全过（最后一次整遍全过的是 " + T(MC) + "，见下；收集到的条数也是 " + str(NT) + "；第 45 轮多了 5 条：证据页的入库脚本写到的 /tmp 目录、README 的「复现」一节要写到（K-086，m37）；第 40 轮多了 11 条："
acc = fwd(acc, [(A1, A1N)], "ACCEPTANCE 的 pytest 行：条数和最后一次", AP)
A2 = "整遍跑过的十三次是：" + T(PM) + "（PR #78 的合并提交，在它的干净检出上；树和 " + T("f04799d8") + " 的相同）："
A2N = ("整遍跑过的十四次是：" + T(MC) + "（PR #79 的合并提交，在它的干净检出上；树和 " + T(SH) + " 的相同）：" + T(PYL) + "（" + T(M37 + "pytest.txt") + "）；" + T(PM) + "（PR #78 的合并提交，在它的干净检出上；树和 " + T("f04799d8") + " 的相同）：")
acc = fwd(acc, [(A2, A2N)], "ACCEPTANCE 的 pytest 行：整遍跑过的加 f86ad56a 那一次", AP)
ROW37 = "| " + T("m37-stage-close-2026-12-12") + " | PR #79 合并后的回测（在合并提交 " + T(MC) + " 的干净检出上；全量、model_check、三个文档守卫、m36 的核对脚本、m1 到 m36 的清单）；K-086 落成文档守卫的先红后绿（六个旧页的「复现」补齐，m23 到 m28 记在测试的表里） | 0.4.7（repo " + MC + "） |"
acc = insert_after(acc, "| " + T("m36-post-merge-78-2026-12-12") + " |", [ROW37], "ACCEPTANCE §4 加 m37 一行")
out[AP] = acc

# ---------------- KNOWN-ISSUES
ki = out[KI]
ki = fwd(ki, [("第 43 轮、第 44 轮；", "第 43 轮、第 44 轮、第 45 轮；")], "KNOWN-ISSUES 头一行：更新到第 45 轮", KI)
ki = fwd(ki, [("第 44 轮只读审查之后新增 K-086）", "第 44 轮只读审查之后新增 K-086，第 45 轮修掉）")], "KNOWN-ISSUES 头一行：K-086 修掉", KI)
K86R = line_at(SA, KI, "| K-086 |")
cells = K86R.split(" | ")
assert len(cells) == 5 and cells[0] == "| K-086" and cells[4].endswith(" |") and "未修：" in cells[3], (len(cells), cells[3][:10])
head, sep, tail = ki.partition("## 二、")
assert sep
if NL + K86R + NL in head:
    ki = head.replace(K86R + NL, "", 1) + sep + tail; note("已改", "KNOWN-ISSUES：K-086 从第一节挪走")
else:
    assert K86R not in head and "| K-086 | " + cells[1][:20] in tail, "第一节里没有这一行，第三节里也没有挪过去的那一行"
    note("已有", "KNOWN-ISSUES：K-086 从第一节挪走")
ARCH = "| K-086 | " + cells[1] + " | PR #80 的第一个提交：文档守卫多一条（" + T(TESTF) + "，先红后绿）；能补的六页（m20、m29、m30、m32、m33、m34）的「复现」补齐；m23 到 m28 " + str(NKG) + " 页的原件已清掉、生成脚本重不出来，缺的 " + str(NKD) + " 处记在测试的 " + T("KNOWN_GAPS") + " 表里（表和树逐项一样才过）——" + T(M37) + " |"
assert ARCH.count(" | ") == 2
ki = insert_after(ki, "| K-085 |", [ARCH], "KNOWN-ISSUES：K-086 挪到第三节留档")
out[KI] = ki

# ---------------- RELEASE-NOTES
rn = out[RP]
OLDH = "## 2026-12-12 · PR #78（第 43 轮收尾：证据 m35、只读审查和复查的处置）合并后的回测"
NEWH = "## 2026-12-12 · PR #79（第 44 轮第一笔：证据 m36、两次审查的处置）合并后的回测；K-086 落成文档守卫（第 45 轮，PR #80）"
SEC = NL.join([NEWH, "",
    "- **对你的影响**：没有变化。这一笔只动证据、文档和测试：产品代码、安装器、教程、插件都没动。",
    "- **改了什么**：PR #79 合并进主线（合并提交 " + T(MC) + "）。文档守卫多一条（" + T(TESTF) + "）：证据页的入库脚本和核对脚本写到的 /tmp 目录，README 的「复现」一节必须写到——照「复现」做的人不会再卡在没写的目录上；六个旧证据页的「复现」因此补齐（m20、m29、m30、m32、m33、m34），m23 到 m28 的原件已经清掉、补不了，如实记在测试的表里。",
    "- **怎么确认的**：PR #79 合并提交的干净检出上全量 " + T(PYL) + "、model_check " + T(MCL) + "、三个文档守卫 " + T(GSL) + "、m36 的核对脚本 PASS、m1 到 m36 " + str(NSUM) + " 个目录的清单 rc=0（证据 " + T("m37-stage-close-2026-12-12") + "）。新守卫先红后绿：在没改的页上红（报出 " + str(len(FIXP)) + " 页），补齐之后绿，两个变异都红、还原之后绿。",
    "- **没做的**：m23 到 m28 " + str(NKG) + " 页的 README 补不了（原件清掉了）；入库的验收清单、演示 3 遍、20 单元这一轮没有重跑（这一笔没动它们的判据）；主工作区还没有快进；PR #29（Windows 11 真机实测的交付）要不要并主线，等用户答。",
    "", ""])
if rn.startswith(NEWH):
    note("已有", "更新说明顶部加一节")
    assert rn.startswith(SEC), "已经有了，但和这一版不一样"
else:
    assert rn.startswith(OLDH), rn[:40]
    rn = SEC + rn; note("新加", "更新说明顶部加一节")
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
