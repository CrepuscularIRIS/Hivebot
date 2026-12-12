#!/usr/bin/env python3
"""第 44 轮第一笔（PR #79 第二个提交）：只读审查 review45-1（在 6db1ddb7 上，通过，阻塞 0 条、不阻塞 7 条）的处置——
work/LOG.md 第 44 轮第一段点全入库的文件、第二段名单的说法、第三段小标题改准，加「只读审查」「处置」两段；PLAN 加 K-086 一行；
ACCEPTANCE §4 的 m36 一行、更新说明 PR #78 一节：依据和名单的说法；KNOWN-ISSUES 加 K-086；
幻觉日志 H-274 到 H-276 的「何时」改准、H-275 并进 --help 那一次，新记 H-277 到 H-279。
要改的行从 SA（6db1ddb7，PR #79 的第一个提交）里取；m36 要先重出（第二个提交的那一版）。
用法：docs-r44b.py <检出> [--write] [--strict-first]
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
SA = "6db1ddb7"      # 要改的行从它里面取（PR #79 的第一个提交）
# ---------------- 这一笔自己的常量和读数（第二个提交：只读审查 review45-1 七条不阻塞的处置）
MC, SH, PM, C1P = "f095e31f", "f04799d8", "4eedec91", "6db1ddb7"
M36 = "work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/"
DIRS["m36"] = M36
def m36(p): return io.open(R + "/" + M36 + p, encoding="utf-8").read()
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
REV = m36("reviews/review45-1.md"); assert REV.startswith("通过；阻塞 0 条、不阻塞 7 条（N1 到 N7）。") and len(REV.rstrip(NL).split(NL)) == 118, REV[:40]
assert "## 4. 只读审查（review45-1" in m36("README.md") and "## 5. 没做的" in m36("README.md"), "m36 要先重出（第二个提交的那一版）"
EVD2 = "work/p10-product-polish/evidence/"
NMAN = sum(1 for d in os.listdir(R + "/" + EVD2) if os.path.isfile(R + "/" + EVD2 + d + "/SHA256SUMS")); assert NMAN == 47, NMAN      # 带清单的证据目录数（只读审查 review45-1 的 N5）
RP1 = m36("reviews/review45-1-prompt.md"); assert len(RP1.rstrip(NL).split(NL)) == 13 and C1P in RP1, len(RP1.rstrip(NL).split(NL))

# ---------------- work/LOG.md
log = out[LP]
log = fwd(log, [(B(r'''PR #78 的合并记录（¤merge.txt¤，¤mk36.py¤ 用 git'''), B(r'''PR #78 的合并记录（¤merge.txt¤、¤pr-merge.json¤，¤mk36.py¤ 用 git'''))], "work/LOG.md 第 44 轮第一段：点到 pr-merge.json", LP)
log = fwd(log, [(B(r'''；合并那一下的输出这一次留了文件，¤pr-merge.txt¤）；合并后回测的输出（¤pytest.txt¤'''), B(r'''；合并那一段只留下外面记的退出码那一行，¤pr-merge.txt¤，gh pr merge 自己的输出是空的）；合并后回测的输出（¤driver.out¤、¤pytest.txt¤'''))], "work/LOG.md 第 44 轮第一段：pr-merge.txt 的说法、点到 driver.out", LP)
log = fwd(log, [(B(r'''、¤verify.txt¤、¤sums.txt¤；驱动 ¤post-merge-78.sh¤ 是 m35 收尾之后写的，原样入库）；这一笔自己的四个脚本（¤build-50.sh¤、¤docs-r44a.py¤、¤verify-r40.sh¤、¤msg-r44a.txt¤）。'''), B(r'''、¤verify.txt¤、¤verify/verify.out¤、¤sums.txt¤；驱动 ¤post-merge-78.sh¤ 是 m35 收尾之后写的，原样入库）；这一笔自己的脚本和说明（¤mk36.py¤、¤build-50.sh¤、¤docs-r44a.py¤、¤verify-r40.sh¤，提交说明 ¤msg-r44a.txt¤）。'''))], "work/LOG.md 第 44 轮第一段：点全入库的文件", LP)
log = fwd(log, [(B(r'''m1 到 m35 十二个证据目录的清单都是 rc=0；POST-MERGE RESULT: PASS。'''), B(r'''m1 到 m35 十二个证据目录的清单都是 rc=0（名单沿用上一页；带清单的证据目录一共 47 个，其余 35 个由文档守卫里的 ¤evidence_checksums_test.py¤ 管，也在这一遍的 37 passed 里）；POST-MERGE RESULT: PASS。'''))], "work/LOG.md 第 44 轮第二段：名单的说法", LP)
log = fwd(log, [(B(r'''**这一笔里作者白跑的四次（都没有改坏东西；幻觉日志 H-273 到 H-276）。**'''), B(r'''**这一笔记下的四次白跑（都出在第 43 轮收尾，都没有改坏东西；幻觉日志 H-273 到 H-276）。**'''))], "work/LOG.md 第 44 轮第三段：小标题改准", LP)
log = fwd(log, [(B(r'''漏了收尾的输出那一段，build-49 第一遍在'''), B(r'''漏了收尾的输出那一段（调试的时候又拿 --help 当参数跑了一次，脚本把它当成检出目录，报 FileNotFoundError，又白跑一次），build-49 第一遍在'''))], "work/LOG.md 第 44 轮第三段：--help 那一次", LP)
P4 = B(r'''**只读审查（review-r45a，在 6db1ddb7 上；作者派的）。** 第一个提交入库之后、合并之前派的（另一家厂商的模型，全新的小上下文，只读）。结论：**通过，阻塞 0 条、不阻塞 7 条**（全文和任务书入 m36 的 reviews/review45-1.md、review45-1-prompt.md）。它核过的：m36 里 10 份输出和 /tmp/r43-run/postmerge78/ 的原件逐字节相同；merge.txt 和 git 一致；时间线自洽；在 6db1ddb7 的干净检出里重跑 verify-r40.sh PASS、三个文档守卫 37 passed、47 个带清单的目录都是 rc=0；抽 10 组数回到原件都对。它没重跑的：全量 pytest、model_check 和回测的驱动（会把原件盖掉）。7 条：(N1) mk36.py 读它自己那一笔的五个脚本时只认 /tmp/r44-run，「复现」一节没写——和 H-272 同一类；(N2)「验收清单不用重跑」的依据写窄了：驱动只查四个路径，清单还调 m3-crash-recovery、m2-idle-look、m3-fault-injection、m1-clean-install 下的脚本，演示脚本还用 m1-main-path 的（结论仍成立，靠的是「全部改动只有 m35 和六个文档」）；(N3) 四条幻觉日志里有三条的「何时」和「这一笔里白跑的」对不上盘上的时刻——那四次里三次出在 PR #78 合并之前，是第 43 轮收尾的事；(N4) pr-merge.txt 里只有退出码那一行，说成「合并那一下的输出」过了头；(N5)「十二个证据目录」是沿用上一页的名单，带清单的目录一共 47 个；(N6) 该记而没记的：拿 --help 当参数跑 docs-r43g.py 那一次；build-50 第一遍的结果要作者补一句；(N7) work/LOG.md 第一段没点全入库的文件；PR 正文说「六个文档」，实际改了五个（KNOWN-ISSUES 没动）。''')
P5 = B(r'''**处置（第二个提交，作者）。** N1：mk36.py 对这一笔自己的脚本、说明和审查结论改成「/tmp/r44-run 里在就以它为准（只比对时要逐字节相同），不在就只用树里入库的那一份」，核对脚本是 m36 的 ¤patches/ext-test.py¤（三种情形：运行目录不在时重出来的一样；运行目录里的脚本被改过时拦下；回测的原件不在时拦下）；「复现」一节和 ¤verify-r41.sh¤ 的头注释写明。记 H-278 和 K-086——H-272 的防再犯只写在了纸上，要落成文档守卫里的一条测试，下一笔做。N2：m36 的 README 第 3 节把依据写成「相对 4eedec91 的全部改动只有 m35 的 54 个文件和六个文档，清单和它调的脚本都不读这些」，并列出验收清单调到的八个脚本和演示脚本调到的两个（mk36.py 里有断言）；驱动查的四个路径只是其中一部分，驱动原件不改、README 写明；以后合并后回测的驱动按「不在证据目录和六个文档里的改动数」来算。N3：H-274、H-275、H-276 的「何时」改成「第 43 轮收尾……（记在第 44 轮第一笔）」；上面那一段的小标题改成「这一笔记下的四次」；第一个提交的说明和 docs-r44a.py 的说明不回改，在这里记一句（它写的是「这一笔里白跑的四次」）。N4：m36 的 README 和上面第一段改成「只留下退出码那一行，gh pr merge 自己的输出是空的」。N5：各处加半句「名单沿用上一页；带清单的目录一共 47 个，其余 35 个由 evidence_checksums_test 管」。N6：--help 那一次并进 H-275；build-50 第一遍（16:55:28）也是 BUILD RESULT: PASS——作者在屏幕上看到的，输出文件被第二遍盖掉了，strict-a.txt 是第一遍的严跑输出、和第二遍的逐字节相同。N7：上面第一段点全入库的文件；PR 正文改成五个文档。另记这一笔里新白跑的两次（H-277：在 JS 程序的第一行写了 Python 的 chr(96)；H-279：在 JS 的 String.raw 模板里写了 bash 的 PIPESTATUS 取值，模板把它当成插值）。m36 重出，README 加第 4 节、第 5 节；KNOWN-ISSUES 加 K-086、PLAN 加一行。第二个提交的入库脚本是 ¤build-51.sh¤、文档脚本是 ¤docs-r44b.py¤、核对脚本是 ¤verify-r41.sh¤。''')
for p in (P4, P5):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 44 轮新加的两段")
check_cited(P4, "m36", {"review45-1.md", "review45-1-prompt.md"}, "work/LOG.md 只读审查一段引的文件")
if "**只读审查（review-r45a" in log:
    note("已有", "work/LOG.md 第 44 轮加只读审查、处置两段")
    assert NL + P4 + NL in log and NL + P5 + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [P4, P5], "work/LOG.md 第 44 轮加只读审查、处置两段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
hl = fwd(hl, [("| H-274 | 第 44 轮第一笔、合并 PR #78 时自己记下 |", "| H-274 | 第 43 轮收尾、合并 PR #78 时自己记下（记在第 44 轮第一笔） |")], "幻觉日志 H-274 的「何时」", HP)
hl = fwd(hl, [("| H-275 | 第 44 轮第一笔、写 docs-r43g.py 时入库脚本拦下 |", "| H-275 | 第 43 轮收尾、写 PR #78 第三个提交的文档脚本时入库脚本拦下（记在第 44 轮第一笔） |")], "幻觉日志 H-275 的「何时」", HP)
hl = fwd(hl, [("走到复制 strict-g.txt 才停（留下一个 0 字节的文件） |", "走到复制 strict-g.txt 才停（留下一个 0 字节的文件）；调试的时候又拿 --help 当参数跑了一次，脚本把它当成检出目录（FileNotFoundError，找 --help/work/LOG.md），又白跑一次 |")], "幻觉日志 H-275 并进 --help 那一次", HP)
hl = fwd(hl, [("| H-276 | 第 44 轮第一笔、提交 f04799d8 之后自己记下 |", "| H-276 | 第 43 轮收尾、提交 f04799d8 之后自己记下（记在第 44 轮第一笔） |")], "幻觉日志 H-276 的「何时」", HP)
ROWS = [
r'''| H-277 | 第 44 轮第一笔、写 PR #79 的正文时自己记下 | 工具误用 | 在 JS 程序的第一行写了 Python 的 chr(96)（ReferenceError: chr is not defined），整段程序第一句就失败，PR #79 的正文和审查任务书都没有写上；改成 String.fromCharCode(96) 之后重发 | 和 H-265 的第一条是同一类（把 Python 的写法当成了 JS 的）：写 JS 的时候手里还拿着上一段 Python 的写法 | 当场报错 | 什么都没执行，没有改坏东西，白跑一次。纠正：重发；JS 里取字符用 String.fromCharCode | work/LOG.md 第 44 轮「只读审查」一段 |''',
r'''| H-278 | 第 44 轮第一笔、PR #79 的只读审查（review45-1，在 6db1ddb7 上）N1 指出 | 判据写错 | 这一页的入库脚本 mk36.py 读它自己那一笔的五个脚本时只认 /tmp/r44-run，README 的「复现」和 verify-r40.sh 的头注释只写「要 /tmp/r43-run 在」：/tmp/r44-run 一清掉，干净检出里的核对脚本就会失败。这和一小时前 H-272 记下的是同一类（m35 的 mk35.py 读树外的审查结论，复现那一节没写） | H-272 的防再犯只写成了一句纪律（「以后加树外的来源，复现那一节同步写」），没有落成工具；写 mk36.py 的时候照着 m35 改之前的样子起头，没有把 ext() 那一层一起带过来 | 只读审查 N1（把 W 换成不存在的目录干跑，rc=1） | 核对脚本失败得很明白（FAIL，不是假 PASS），没有放过错的结论；但照「复现」一节做的人会卡住。纠正：mk36.py 对这一笔自己的脚本和审查结论改成「在就以 /tmp/r44-run 的为准（只比对时要逐字节相同），不在就只用树里入库的那一份」，核对是这一页的 patches/ext-test.py；「复现」一节和 verify-r41.sh 的头注释写明；记 K-086，要落成文档守卫里的一条测试 | work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/README.md 第 4 节；docs/product/KNOWN-ISSUES.md K-086 |''',
]
ROWS.append(B(r'''| H-279 | 第 44 轮第一笔、写 PR #79 第二个提交的补丁时自己记下 | 工具误用 | 在 JS 的 String.raw 模板里写了 bash 的 ¤DL¤{PIPESTATUS[0]}：模板把美元符号加左花括号当成插值，整段程序在跑到那一句时报 ReferenceError（PIPESTATUS is not defined），那一句之后的 bash 调用没有执行（之前两句写文件的调用已经执行） | 写 bash 的时候忘了外面的载体是 JS 模板（交接笔记里早记着「String.raw 模板里不能有反引号和美元符号加左花括号」） | 当场报错 | 那一段程序里的 bash 命令没有执行，没有改坏东西，白跑一次。纠正：输出重定向进文件、再看退出码，重发 | work/LOG.md 第 44 轮「处置（第二个提交）」一段 |''').replace("¤DL¤", chr(36)))
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:10]
hl = insert_after(hl, "| H-276 |", ROWS, "幻觉日志加 H-277 到 H-279")
hl = bump(hl, "工具误用", (89,), 91)
hl = bump(hl, "判据写错", (89,), 90)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "PR #78 第三个提交前后自己又查出四条；第 15 轮" in vl, vl[-60:]
hl = swap(hl, HP, VK, fix(vl, [("又查出四条；第 15 轮", "又查出四条，PR #79 只读审查之后三条；第 15 轮")], "版本行里的枚举"), "幻觉日志版本行（枚举加一条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 280)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
plan = insert_after(plan, "- [x] K-085（第 38 轮记，第 40 轮修掉，PR #74）", [
    "- [ ] K-086（第 44 轮只读审查之后记）：文档守卫多一条——证据页的入库脚本（patches/mk*.py）里写到的 /tmp 目录，README 的「复现」一节必须写到，或者脚本对它有回退（原件不在就只用树里入库的那一份）。先红后绿；m35、m36 两处已经各改各的。归我们。"], "PLAN 加 K-086 一行")
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
old = line_at(SA, AP, "| " + T("m36-post-merge-78-2026-12-12") + " |")
NEWA = old.replace("入库的验收清单没有重跑（代码、判据脚本相对 4eedec91 零改动）", "入库的验收清单没有重跑（相对 4eedec91 的全部改动只有 m35 和六个文档，清单不读它们）")
assert NEWA != old and NEWA.count(" | ") == old.count(" | ")
acc = fwd(acc, [(old, NEWA)], "ACCEPTANCE §4 的 m36 一行：依据的说法", AP)
out[AP] = acc

# ---------------- 更新说明
rn = out[RP]
rn = fwd(rn, [("、m1 到 m35 十二个证据目录的清单都是 rc=0（" + T(M36) + "）。", "、m1 到 m35 十二个证据目录的清单都是 rc=0（名单沿用上一页；其余 35 个带清单的目录由文档守卫管；" + T(M36) + "）。")], "更新说明 PR #78 一节：名单的说法", RP)
out[RP] = rn

# ---------------- KNOWN-ISSUES
ki = out[KI]
ki = fwd(ki, [("第 40 轮、第 43 轮；第 32 轮 K-058", "第 40 轮、第 43 轮、第 44 轮；第 32 轮 K-058")], "KNOWN-ISSUES 头一行：加上第 44 轮", KI)
ki = fwd(ki, [("挪到第三节留档），基座 DS-Bot 0.4.7（上游", "挪到第三节留档；第 44 轮只读审查之后新增 K-086），基座 DS-Bot 0.4.7（上游")], "KNOWN-ISSUES 头一行：写上 K-086", KI)
ROWK = B(r'''| K-086 | 证据页的入库脚本（各页的 ¤patches/mk*.py¤）会读 /tmp 下运行目录里的原件；树外的来源没在 README 的「复现」一节写全，运行目录清掉之后干净检出里的核对脚本就会失败。两次：m35 的 ¤mk35.py¤ 读 /tmp/r39-run、/tmp/r38-run（PR #78 复查的 M3，H-272），m36 的 ¤mk36.py¤ 读自己那一笔的脚本所在的 /tmp/r44-run（PR #79 只读审查的 N1，H-278）——H-272 的防再犯只写在纸上，一个小时内又犯 | 核对脚本失败得很明白（FAIL，不是假 PASS），没有放过错的结论；但照「复现」一节做的人会卡住 | 未修：m35、m36 各自改成「原件不在就只用树里入库的那一份」；要落成工具——文档守卫多一条：入库脚本里写到的 /tmp 目录，README 的「复现」一节必须写到，或者脚本对它有回退（先红后绿）。第 44 轮记 | work/LOG.md 第 44 轮「只读审查」一段；work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/README.md 第 4 节 |''')
assert ROWK.count(" | ") == 4 and ROWK.startswith("| K-086 |") and ROWK.endswith(" |"), ROWK.count(" | ")
ki = insert_after(ki, "| K-062 |", [ROWK], "KNOWN-ISSUES 加 K-086 一行")
out[KI] = ki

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
