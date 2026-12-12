#!/usr/bin/env python3
"""第 44 轮第一笔（PR #79 第三个提交）：复查 review45-2（在 038728a7 上，通过，阻塞 0 条、不阻塞 7 条）的处置——
work/LOG.md 第 44 轮加「复查」「处置（第三个提交）」两段、三处说法改准；PLAN 的 K-086 一行改准、第 44 轮一行写上只读审查和复查；
ACCEPTANCE §4 的 m36 一行写准；KNOWN-ISSUES 的 K-086 两处改准；
幻觉日志 H-273 到 H-277、H-279 的「参考」和占位改准，新记 H-280 到 H-285。
要改的行从 SA（038728a7，PR #79 的第二个提交）里取；m36 要先重出（第三个提交的那一版）。
用法：docs-r44c.py <检出> [--write] [--strict-first]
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
SA = "038728a7"      # 要改的行从它里面取（PR #79 的第二个提交）
# ---------------- 这一笔自己的常量和读数（第三个提交：复查 review45-2 七条不阻塞的处置）
M36 = "work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/"
DIRS["m36"] = M36
def m36(p): return io.open(R + "/" + M36 + p, encoding="utf-8").read()
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
REV2 = m36("reviews/review45-2.md"); assert REV2.startswith("通过；阻塞 0 条、不阻塞 7 条（M1 到 M7）。") and len(REV2.rstrip(NL).split(NL)) == 110, REV2[:30]
assert "### 4.1 复查（review45-2" in m36("README.md") and "## 5. 没做的" in m36("README.md") and "bwrap-verify.sh" in m36("README.md"), "m36 要先重出（第三个提交的那一版）"

# ---------------- work/LOG.md
log = out[LP]
K1 = "，gh pr merge 自己的输出是空的）；合并后回测的输出"
assert at(SA, LP).count(K1) == 1, at(SA, LP).count(K1)
log = fwd(log, [(K1, "；gh 自己的输出没有留）；合并后回测的输出")], "work/LOG.md 第一段：gh 的输出那半句改准", LP)
K2 = "相对 " + T("4eedec91") + " 没有改动，清单和判据脚本所在的目录改了的文件数是 0（驱动自己算的）"
assert at(SA, LP).count(K2) == 1, at(SA, LP).count(K2)
K2N = K2[:-len("（驱动自己算的）")] + "（驱动自己算的；更宽的依据在 m36 的 README 第 3 节——相对 " + T("4eedec91") + " 的全部改动只有 m35 和六个文档，清单的第 2 到 12 步、它调的脚本和演示脚本都不读它们；第 1 步的全量 pytest 读文档和 m35 的清单，那一步就是上面跑过的全量）"
log = fwd(log, [(K2, K2N)], "work/LOG.md「合并和回测」那一段指到更宽的依据", LP)
K3 = "改成「只留下退出码那一行，gh pr merge 自己的输出是空的」"
assert at(SA, LP).count(K3) == 1, at(SA, LP).count(K3)
log = fwd(log, [(K3, "改成「只留下退出码那一行」——第二个提交里顺手加的「gh pr merge 自己的输出是空的」核不了（盘上只有那一行退出码），第三个提交改成「gh 自己的输出没有留」（复查 M4）")], "work/LOG.md 处置那一段：N4 的说法改准", LP)
P7 = B(r'''**复查（review-r45a 同一位，在 038728a7 上；只核第二个提交；作者派的）。** 结论：**通过，阻塞 0 条、不阻塞 7 条**（全文和任务书入 m36 的 reviews/review45-2.md、review45-2-prompt.md）。它核过的：¤mk36.py¤ 的回退是对的（它另换了八种情形，该拦的都拦下、该回退的都回退）；第 3 节的依据换成了更宽的那一个，调到的脚本确是从 accept.sh、demo-run.sh 里读出来的，没有漏；¤verify-r41.sh¤ 在干净检出里重跑 PASS、三个文档守卫 37 passed、13 个和 47 个目录的清单都 rc=0；抽 6 组数回到原件都对。它没重跑的：全量、model_check 和回测的驱动。7 条：(M1) ¤ext-test.py¤ 自己硬读 /tmp/r44-run（m35 的那一份硬读 /tmp/r39-run、/tmp/r38-run）——运行目录一清掉，两页的核对脚本整体是 FAIL（它用 bwrap 把目录挡成空目录实测的），README「复现」一节和头注释里「清掉之后照样跑得通」不成立；(M2) 第 3 节「都不读这些」说满了（清单第 1 步的全量 pytest 读文档和 m35 的清单）；(M3)「幻觉日志共 280」实际是 279，PR 正文「五个文档」在这个提交之后是六个；(M4)「gh pr merge 自己的输出是空的」核不了；(M5) H-279 里留着一个占位、三处指错段名；(M6) 一次没记的白跑（改正文的补丁脚本第一遍断言失败）、build-51 第一遍的结果要作者补一句；(M7)「文件表」前少一个空行、「合并和回测」那一段还是窄的说法。''')
P8 = B(r'''**处置（第三个提交，作者）。** M1：两页的 ¤ext-test.py¤ 改成不读 /tmp 下那几个目录（被改过的「原件」从树里入库的那一份拷到临时目录再改）；m35 的清单重出；¤bwrap-verify.sh¤ 在挡掉那些目录的名字空间里把两页入库的核对脚本各跑一遍，都是 PASS（m35 的那一份只适用于它自己的那个提交，是在 f095e31f 加这一笔改的两个文件上跑的；¤bwrap-verify.out¤，没有入库）；README「复现」一节、核对脚本的头注释、K-086 改准；记 H-281。M2：m36 的 README 第 3 节、上面「合并和回测」那一段、ACCEPTANCE §4、PR 正文改成「清单的第 2 到 12 步、它调的脚本和演示脚本都不读；第 1 步的全量 pytest 读，那一步在合并提交上跑过了」；补上括号；记 H-285。M3：PR 正文改成 279 和六个文档；提交说明不回改，在 m36 的文件表里记一句；记 H-282。M4：各处改成「gh 自己的输出没有留」；记 H-283。M5：H-279 的占位、H-277 和 K-086 的「参考」、H-273 到 H-276 的「参考」改准；记 H-284。M6：记 H-280；build-51 第一遍（17:30）也是 PASS——作者在屏幕上看到的，输出被第二遍盖掉，strict-b.txt 是第一遍的严跑输出、和第二遍的逐字节相同（m36 的 README 里补一句）。M7：补空行；那一段指到 m36 第 3 节。m36 重出，README 加 4.1 节（复查结论和 7 条的处置）。第三个提交的入库脚本是 ¤build-52.sh¤、核对脚本是 ¤verify-r42.sh¤（前两个提交的不动）；按约定不再单独复查。''')
for p in (P7, P8):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 44 轮新加的两段")
check_cited(P7, "m36", {"review45-2.md", "review45-2-prompt.md"}, "work/LOG.md 复查一段引的文件")
if "**复查（review-r45a 同一位" in log:
    note("已有", "work/LOG.md 第 44 轮加复查、处置（第三个提交）两段")
    assert NL + P7 + NL in log and NL + P8 + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [P7, P8], "work/LOG.md 第 44 轮加复查、处置（第三个提交）两段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
OLDREF = "| work/LOG.md 第 44 轮「白跑的四次」 |"; NEWREF = "| work/LOG.md 第 44 轮「这一笔记下的四次白跑」 |"
assert at(SA, HP).count(OLDREF) == 4, at(SA, HP).count(OLDREF)
WHAT = "幻觉日志 H-273 到 H-276 的「参考」改成现在的小标题"
if hl.count(OLDREF) == 4 and hl.count(NEWREF) == 0:
    hl = hl.replace(OLDREF, NEWREF); note("已改", WHAT)
else:
    assert hl.count(OLDREF) == 0 and hl.count(NEWREF) == 4, (hl.count(OLDREF), hl.count(NEWREF)); note("已有", WHAT)
K277 = "| work/LOG.md 第 44 轮「只读审查」一段 |"
assert at(SA, HP).count(K277) == 1, at(SA, HP).count(K277)
hl = fwd(hl, [(K277, "| work/LOG.md 第 44 轮「处置（第二个提交）」一段（这一条出在写 PR #79 正文的时候） |")], "幻觉日志 H-277 的「参考」指对段", HP)
K279 = "写了 bash 的 " + BT + "DL" + BT + "{PIPESTATUS[0]}：模板把美元符号加左花括号当成插值"
assert at(SA, HP).count(K279) == 1, at(SA, HP).count(K279)
hl = fwd(hl, [(K279, "写了 bash 的 PIPESTATUS 取值（美元符号加左花括号加 PIPESTATUS[0]）：模板把美元符号加左花括号当成插值")], "幻觉日志 H-279 里留下的占位改成文字", HP)
M35P = "work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/"
M36P = "work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/"
ROWS = [
r'''| H-280 | 第 44 轮第一笔、PR #79 的复查（review45-2，在 038728a7 上）M6 指出 | 工具误用 | 改 PR #79 正文的补丁脚本第一遍在改了 7 处之后停在断言上（占位的锚点在正文里出现两次，AssertionError: (…, 2)）；fix-pr79a.py 改了补丁，patch-pr79b.py 才过。日志里没有记这一次 | 填占位的时候把「还剩几个」想错了，断言写成 1；白跑之后没有顺手记 | 复查 review45-2 的 M6 | 白跑两次，没有改坏东西（正文文件没有被写）。纠正：占位符按所在位置取，填完剩下的个数先想清楚再写断言；记这一条 | /tmp/r44-run/patch-pr79a.out、patch-pr79b.out（没有入库）；work/LOG.md 第 44 轮「处置（第三个提交）」一段 |''',
r'''| H-281 | 第 44 轮第一笔、PR #79 的复查（review45-2）M1 指出 | 判据写错 | 为 H-272、H-278 补的核对脚本（m35、m36 的 patches/ext-test.py）自己硬读 /tmp 下要被清掉的原件：运行目录一清掉，两页入库的核对脚本整体是 FAIL（复查的人用 bwrap 把目录挡成空目录实测的）；README「复现」一节和核对脚本头注释却写着「清掉之后照样跑得通」；K-086 里「m35、m36 各自改成……」只对入库脚本成立 | 写核对的时候只想着证明回退那一段，没有把「清掉之后整个核对脚本走一遍」从头走一遍；H-272 的防再犯落在了纸上 | 复查 review45-2 的 M1（bwrap 实测） | 两页的核对脚本在运行目录清掉之后跑不了，README 的说法不成立；失败得很明白，不是假 PASS。纠正：ext-test.py 里被改过的「原件」改成从树里入库的那一份拷出来再改，自己不读 /tmp 的那几个目录；m35 的那一份一并改、清单重出；bwrap-verify.sh 把两页的核对脚本在挡掉那些目录的名字空间里各跑一遍；README、头注释、K-086 改准 | ''' + M36P + '''README.md 4.1 节、同目录的 patches/bwrap-verify.sh |''',
r'''| H-282 | 第 44 轮第一笔、PR #79 的复查（review45-2）M3 指出 | 事实记错 | 第二个提交的说明和 PR 正文里写「幻觉日志共 280」：实际是 279 条（按行数 279，按类别 91 + 90 + 63 + 27 + 8 = 279；编号到 279） | 没有数，拿编号的上界推的 | 复查 review45-2 的 M3 | 条数写错一条。纠正：PR 正文改成 279；提交说明不回改，在 m36 的文件表里记一句；以后写条数先数 | docs/product/AI-HALLUCINATION-LOG.md 的类别表；git log -1 --format=%B 038728a7 |''',
r'''| H-283 | 第 44 轮第一笔、PR #79 的复查（review45-2）M4 指出 | 事实记错 | README、work/LOG.md、PR 正文和第二个提交的说明里写「gh pr merge 自己的输出是空的」：盘上只有 pr-merge.txt 那 17 个字节（外面记的退出码那一行），gh 当时打印了什么、有没有被重定向进这个文件，取决于那一段命令是怎么写的，没有记录 | 把「文件里只有一行」说成了「gh 的输出是空的」 | 复查 review45-2 的 M4 | 说法核不了。纠正：各处改成「只留下退出码那一行；gh 自己的输出没有留」；提交说明不回改 | ''' + M36P + '''pr-merge.txt；git log -1 --format=%B 038728a7 |''',
r'''| H-284 | 第 44 轮第一笔、PR #79 的复查（review45-2）M5、M7 指出 | 工具误用 | 第二个提交的文档脚本写出来的几处小错没有回读出来：H-279 里美元符号的位置留下了一个占位（DL）；H-277 和 K-086 的「参考」指到「只读审查」一段，实际在「处置（第二个提交）」一段；H-273 到 H-276 的「参考」还是旧的小标题「白跑的四次」；m36 的 README 少一个右括号、「文件表」前少一个空行 | 改完文档不回读；占位在 B() 之外替换，留了一个在正文里 | 复查 review45-2 的 M5、M7 | 日志里五处指错或残留、README 两处排版。纠正：逐处改准；以后文档脚本写完，grep 一遍占位和旧段名再提交 | docs/product/AI-HALLUCINATION-LOG.md H-273 到 H-279；''' + M36P + '''README.md |''',
r'''| H-285 | 第 44 轮第一笔、PR #79 的复查（review45-2）M2 指出 | 事实记错 | 第二个提交里把「验收清单不用重跑」的依据写成「验收清单、它调的脚本和演示脚本都不读这些」：说满了——清单第 1 步就是全量 pytest，里面的文档守卫读六个文档、evidence_checksums_test 读 m35 的清单；不读的是清单的第 2 到 12 步、它调的脚本和演示脚本。结论不变（第 1 步的那部分在合并提交上跑过了，就是回测的全量） | 把依据写宽的时候没有回头看清单第 1 步是什么 | 复查 review45-2 的 M2 | 依据说过头。纠正：m36 的 README 第 3 节、work/LOG.md、ACCEPTANCE、PR 正文改成「第 2 到 12 步……；第 1 步的全量 pytest 读，那一步在合并提交上跑过了」 | ''' + M36P + '''README.md 第 3 节；m15-wait-window-2026-12-09/scripts/accept.sh 第 58 行 |''',
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:10]
hl = insert_after(hl, "| H-279 |", ROWS, "幻觉日志加 H-280 到 H-285")
hl = bump(hl, "工具误用", (91,), 93)
hl = bump(hl, "判据写错", (90,), 91)
hl = bump(hl, "事实记错", (63,), 66)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "PR #79 只读审查之后三条；第 15 轮" in vl, vl[-60:]
hl = swap(hl, HP, VK, fix(vl, [("PR #79 只读审查之后三条；第 15 轮", "PR #79 只读审查之后三条，复查之后六条；第 15 轮")], "版本行里的枚举"), "幻觉日志版本行（枚举加一条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 286)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
K86 = "先红后绿；m35、m36 两处已经各改各的。归我们。"
assert at(SA, PP).count(K86) == 1, at(SA, PP).count(K86)
plan = fwd(plan, [(K86, "先红后绿；m35、m36 的入库脚本两处已经各改各的，两页的核对脚本（ext-test.py）到 PR #79 的第三个提交才不再读 /tmp 的原件（复查 review45-2 的 M1）。归我们。")], "PLAN 的 K-086 一行改准", PP)
OLDP = line_at(SA, PP, "- [ ] 第 44 轮：")
assert OLDP == "- [ ] 第 44 轮：PR #78 的合并记录、合并后的回测（证据 m36）。归我们。", OLDP
plan = fwd(plan, [(OLDP, "- [ ] 第 44 轮：PR #78 的合并记录、合并后的回测（证据 m36）；只读审查（review45-1，在 " + T("6db1ddb7") + " 上）通过，7 条不阻塞的处置在第二个提交；复查（review45-2，在 " + T("038728a7") + " 上）通过，7 条不阻塞的处置在第三个提交。归我们。")], "PLAN 第 44 轮一行写上只读审查和复查", PP)
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
KA = "清单不读它们）"
assert at(SA, AP).count(KA) == 1, at(SA, AP).count(KA)
acc = fwd(acc, [(KA, "清单的第 2 到 12 步不读它们；第 1 步的全量 pytest 读文档，那一步在合并提交上跑过了）")], "ACCEPTANCE §4 的 m36 一行：清单读什么写准", AP)
out[AP] = acc

# ---------------- KNOWN-ISSUES
ki = out[KI]
KK = "未修：m35、m36 各自改成「原件不在就只用树里入库的那一份」；要落成工具"
assert at(SA, KI).count(KK) == 1, at(SA, KI).count(KK)
ki = fwd(ki, [(KK, "未修：m35、m36 的入库脚本已经改成「原件不在就只用树里入库的那一份」，两页的核对脚本（ext-test.py）到 PR #79 的第三个提交才跟上（复查 review45-2 的 M1，H-281）；要落成工具")], "KNOWN-ISSUES 的 K-086：未修那一栏写准", KI)
KO = "| work/LOG.md 第 44 轮「只读审查」一段；" + M36P + "README.md 第 4 节 |"
assert at(SA, KI).count(KO) == 1, at(SA, KI).count(KO)
ki = fwd(ki, [(KO, "| work/LOG.md 第 44 轮「处置（第二个提交）」「处置（第三个提交）」两段；" + M36P + "README.md 第 4 节、4.1 节 |")], "KNOWN-ISSUES 的 K-086：出处指对段", KI)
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
