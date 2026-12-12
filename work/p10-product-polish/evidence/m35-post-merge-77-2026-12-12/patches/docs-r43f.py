#!/usr/bin/env python3
"""第 43 轮收尾（PR #78 第二个提交）：只读审查 review44-1（在 e7bf9ef2 上，通过，阻塞 0 条、不阻塞 5 条）的处置——
work/LOG.md 第 43 轮加「只读审查」「处置」两段、合并那一句写明那一下没有留输出；PLAN 第 43 轮一行写上只读审查；
幻觉日志 H-265 的「何时」改准、H-267 写准成因、新记 H-268 到 H-270。
要改的行从 SA（e7bf9ef2，PR #78 的第一个提交）里取；m35 要先重出（第二个提交的那一版）。
用法：docs-r43f.py <检出> [--write] [--strict-first]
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
SA = "e7bf9ef2"      # 要改的行从它里面取（PR #78 的第一个提交）
# ---------------- 这一笔自己的常量和读数（第二个提交：只读审查 review44-1 五条不阻塞的处置）
FIRST, MC = "e7bf9ef2", "4eedec91"
M35 = "work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/"
DIRS["m35"] = M35
def m35(p): return io.open(R + "/" + M35 + p, encoding="utf-8").read()
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
REV = m35("reviews/review44-1.md"); assert REV.startswith("通过；阻塞 0 条、不阻塞 5 条。") and len(REV.rstrip(NL).split(NL)) == 112, REV[:30]
EXD = m35("exp-rewrite-driver.out").split("## 情形 ")
assert "line 44: verify-r35 rc=1: command not found" in EXD[1] and "验收清单：rc=0" in EXD[3] and "读出位置 3792" in EXD[0], EXD[0][-160:]
assert "## 5. 只读审查（review44-1" in m35("README.md") and "## 6. 没做的" in m35("README.md") and "少 1 个字节" in m35("README.md"), "m35 要先重出（第二个提交的那一版）"

# ---------------- work/LOG.md
log = out[LP]
K5 = "gh 报 MERGEABLE、CLEAN 之后 " + T("gh pr merge 77 --merge")
assert at(SA, LP).count(K5) == 1, at(SA, LP).count(K5)
log = fwd(log, [(K5, "gh 报 MERGEABLE、CLEAN 之后（那一下没有留输出文件）" + T("gh pr merge 77 --merge"))], "work/LOG.md 合并那一句写明那一下没有留输出", LP)
P3 = B("**只读审查（review-r44a，在 e7bf9ef2 上；作者派的）。** PR #78 的第一个提交入库之后、合并之前派的（另一家厂商的模型，全新的小上下文，只读）。结论：**通过，阻塞 0 条、不阻塞 5 条**（全文和任务书入 m35 的 reviews/review44-1.md、review44-1-prompt.md）。它核过的：m35 里 31 个带来源的文件和原件逐字节相同，第二遍 PASS 和两遍清单 14 步一致都有原件；抽 12 组数回到原件，文件表和目录一一对应；在干净检出里跑三个守卫（37 passed）、十二个目录的清单、¤verify-r37.sh¤（PASS）；把 ¤verify-r35.sh¤ 在 ¤4eedec91¤ 上重跑，输出和 ¤first/verify.txt¤ 相同（它把这一步比的是什么说准了：红 9 条、27 passed 都成立，对不上的是七个变异各自的红数——脚本要的是第五个提交的 [0, 5, 5, 3, 1, 4, 1]，合并提交上是 [0, 5, 5, 3, 1, 1, 1]）；给 ¤mk35.py¤ 解析清单的那一段喂了 5 个改坏的 run.out，都被拦下；把驱动逐行换成等长的空操作做重放。它没核的：全量 pytest 和验收清单没有重跑（要 key、要起界面）。5 条不阻塞：(N1) 第一遍 ¤first/driver.out¤ 第 9 行那一句按入库的两份驱动重放不出来（读出位置差 2 个字节），而 m35 的 README、H-267、PR 正文把成因写成了已查清；(N2) H-265 的「何时」写成「写第六个提交的脚本时」，和提交说明、脚本的修改时刻对不上；(N3) 第一遍的 model_check、文档守卫、清单三项只有汇总行入库，原件还只在 /tmp；(N4) 第一个提交的说明里「第 7 步 RESULT: PASS（42 秒）。」重复了一遍；(N5) work/LOG.md 合并那一句把「gh 报 MERGEABLE、CLEAN」写成既成事实，没写那一下没有留输出。")
P4 = B(r'''**处置（第二个提交，作者）。** N1：翻出当时的两条命令——先 ¤cp -p¤ 另存第一版，再用 Python 的 ¤open(…, "w")¤ 把驱动原地重写成第二版（头注释里带着笔误 a8f2bca）；一分钟之后用 ¤sed -i¤ 补笔误——那是换文件，正在跑的 bash 手里一直是少 1 个字节的那一版，读出位置（第 3792 个字节）落在裁决那一行 ¤"$VRC"¤ 的引号前，VRC 的值就是 ¤verify-r35 rc=1¤。把中间那一版重建出来重放，第 9 行和后面五行全对上（m35 的 ¤patches/exp-rewrite-driver.py¤、¤exp-rewrite-driver.out¤）；m35 的 README 第 4 节和 H-267 改准，记 H-268。第一个提交的说明不回改，PR 正文在审查栏里更正。N2：H-265 的「何时」改成「写 PR #78 第一笔的脚本时」，记 H-269。N3：三份原件补进 m35 的 ¤first/¤（¤model-check.txt¤、¤doc-guards.txt¤、¤sums.txt¤），第一遍那张表的每一行都有原件了。N4：不 amend（会换提交号），记 H-270。N5：合并那一句后面补「（那一下没有留输出文件）」；事实没有错，不进幻觉日志。m35 重出，README 加第 5 节（审查结论和 5 条的处置）。第二个提交的入库脚本是 ¤build-48.sh¤、核对脚本是 ¤verify-r38.sh¤（第一个提交的 ¤build-47.sh¤、¤verify-r37.sh¤ 不动）。''')
for p in (P3, P4):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 43 轮新加的两段")
check_cited(P3, "m35", {"review44-1.md", "review44-1-prompt.md"}, "work/LOG.md 只读审查一段引的文件")
if "**只读审查（review-r44a" in log:
    note("已有", "work/LOG.md 第 43 轮加只读审查、处置两段")
    assert NL + P3 + NL in log and NL + P4 + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [P3, P4], "work/LOG.md 第 43 轮加只读审查、处置两段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
K265 = "| H-265 | 第 43 轮收尾、写第六个提交的脚本时自己记下 |"
assert at(SA, HP).count(K265) == 1, at(SA, HP).count(K265)
hl = fwd(hl, [(K265, "| H-265 | 第 43 轮收尾、写 PR #78 第一笔的脚本时自己记下 |")], "幻觉日志 H-265 的「何时」改准", HP)
OLD267 = line_at(SA, HP, "| H-267 |"); assert OLD267.startswith("| H-267 | 第 43 轮收尾、合并后的回测第一遍跑完时自己查出 | 工具误用 |"), OLD267[:60]
NEW267 = B(r'''| H-267 | 第 43 轮收尾、合并后的回测第一遍跑完时自己查出（成因到只读审查之后才查清） | 工具误用 | 第一遍回测跑着的时候（清单 14:25:17 起跑）作者把驱动 post-merge-77.sh 改了两次：先 cp -p 另存第一版，再用 Python 的 open(..., "w") 原地重写成第二版（头注释里带着笔误 a8f2bca）；一分钟之后（14:27:57）用 sed -i 把笔误补成 a8f2b8ca。当时的笔记写的是「换了 inode，正在跑的那一遍不受影响」，没有核：原地重写不换文件，正在跑的 bash 手里那一份就换了内容；sed -i 才换文件，所以它手里一直是少 1 个字节的那一版。bash 是边读边执行的：清单跑完（14:47:58）之后，它从第 3792 个字节接着读，落在裁决那一行的中间（"$VRC" 的引号前），VRC 的值是第一版核对脚本留下的 verify-r35 rc=1，于是有了 first/driver.out 第 9 行「line 44: verify-r35 rc=1: command not found」；接着又把「验收清单起跑」和调用 accept-run.sh 的两行各执行了一遍，第二次调用被拒（目录里已经有跑过的记录，退出码 2），它那句提示盖掉了第一遍的 accept-driver.out | 把「另存一份」当成了「换文件」，把 Python 的原地写当成了 sed -i；凭印象下了结论没有核。H-05 早就记过「边跑边改正在运行的 bash 脚本」，没有对照 | 第一遍的 driver.out 末尾多出一行报错、一行重复的「验收清单起跑」，验收清单那一项记的是 rc=2，而清单自己的 run.out 是 accept rc=0、14 步一致 | 第一遍的收尾不能当数，要在 README 里逐行说明哪几行是读乱的；第一遍的 accept-driver.out 没有了（它只是 run.out 末四行的副本，内容还在 run.out 里）。纠正：第二遍起跑之后没有再碰驱动文件；机制先在 6 行的小脚本上实测，再按入库的两份驱动逐行重放（m35 的 patches/exp-rewrite.sh、exp-rewrite-driver.py），脚本和输出入库；以后跑着的长脚本一个字不动——要改就等它跑完，或者停下来、复制一份、改副本再跑 | work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md 第 4 节 |''')
hl = fwd(hl, [(OLD267, NEW267)], "幻觉日志 H-267 写准成因", HP)
ROWS = [
B(r'''| H-268 | 第 43 轮收尾、PR #78 的只读审查（review44-1，在 e7bf9ef2 上）N1 指出 | 事实记错 | m35 的 README 第 4 节、幻觉日志 H-267 和 PR 正文把第一遍收尾第 9 行那一句的成因写成了已查清（「先执行到半截的一句」），其实当时只在 6 行的小脚本上实测了机制，没有对这一份驱动重放；审查按入库的两份驱动逐行换成等长的空操作重放，第 9 行出不来（读出位置差 2 个字节），其余五行都出来了 | 写机制的时候顺手把「这一份驱动也是这样」带上了，没有分开说哪一句是实测的、哪一句是推断的；入库的两份驱动之间其实还有过一版（原地重写的那一版，少 1 个字节），没有想到去查当时的两条命令 | 只读审查 N1 | 说法过头；只涉及这一行的成因，第一遍的收尾不能当数、第二遍 PASS 不受影响。纠正：翻出当时的两条命令（cp -p 加 Python 原地写；一分钟后 sed -i 补笔误），把中间那一版重建出来，重放六行全对上（m35 的 patches/exp-rewrite-driver.py）；README、H-267、PR 正文改准，第一个提交的说明不回改 | work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md 第 4 节、第 5 节 |'''),
B(r'''| H-269 | 第 43 轮收尾、PR #78 的只读审查（review44-1）N2 指出 | 事实记错 | 幻觉日志 H-265 的「何时」写成「写第六个提交的脚本时」；那三次把 Python 写进 JS 模板字符串的事出在合并（14:21）之后、写 PR #78 第一笔的脚本时（这一笔脚本的修改时刻是 14:25 到 15:24），第六个提交是 14:19:58 | 写条目的时候把「上一笔」当成了「这一笔」，没有对照提交时刻和文件的修改时刻 | 只读审查 N2（对照 PR 正文、提交说明和脚本的修改时刻） | 条目里的时刻不准；现象和纠正两栏不受影响。纠正：「何时」改成「写 PR #78 第一笔的脚本时」 | docs/product/AI-HALLUCINATION-LOG.md H-265 一行 |'''),
B(r'''| H-270 | 第 43 轮收尾、PR #78 的只读审查（review44-1）N4 指出 | 工具误用 | 第一个提交 e7bf9ef2 的提交说明第 3 条末尾「第 7 步 RESULT: PASS（42 秒）。 第 7 步 RESULT: PASS。」连着写了两遍：填占位的时候，换上去的文本末尾带着同一句，模板里原来那一句没有删 | 填完占位没有把整段读一遍（改完文档不回读） | 只读审查 N4 | 提交说明里多一句重复的话，不影响内容。纠正：不 amend（会换提交号，PR 正文里已经写了 e7bf9ef2）；第二个提交的说明和 PR 正文里记这一句；以后填完占位读一遍再提交 | git log -1 --format=%B e7bf9ef2 |'''),
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:10]
assert NEW267.count(" | ") == 7
hl = insert_after(hl, "| H-267 |", ROWS, "幻觉日志加 H-268 到 H-270")
hl = bump(hl, "事实记错", (60,), 62)
hl = bump(hl, "工具误用", (84,), 85)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "收尾时三条；第 15 轮" in vl, vl[-60:]
hl = swap(hl, HP, VK, fix(vl, [("收尾时三条；第 15 轮", "收尾时三条，PR #78 只读审查之后三条；第 15 轮")], "版本行里的枚举"), "幻觉日志版本行（枚举加一条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 271)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
OLDP = line_at(SA, PP, "- [x] 第 43 轮（收尾）：")
assert OLDP.endswith("合并后的回测和入库的验收清单整遍重跑通过（证据 m35）。归我们。"), OLDP[-90:]
NEWP = OLDP[:-len("归我们。")] + "PR #78 的只读审查（review44-1，在 " + T("e7bf9ef2") + " 上）通过，阻塞 0 条、不阻塞 5 条，处置在第二个提交（m35 重出）。归我们。"
plan = fwd(plan, [(OLDP, NEWP)], "PLAN 第 43 轮一行写上 PR #78 的只读审查", PP)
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
