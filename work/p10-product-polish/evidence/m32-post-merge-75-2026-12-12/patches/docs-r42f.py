#!/usr/bin/env python3
"""第 42 轮的文档（PR #76 第八个提交）：第二次复查 5 条不阻塞的处置；H-248 到 H-253。
要改的行从 SA（PR #76 第七个提交 aaaacc1e）里取；m32 要先重出；先跑 docs-r42a.py 到 docs-r42e.py，最后跑这一个。
用法：docs-r42f.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "aaaacc1e"       # 要改的行从它里面取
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
HP = "docs/product/AI-HALLUCINATION-LOG.md"
M32 = "work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/"
def m32(p): return io.open(R + "/" + M32 + p, encoding="utf-8").read()
DIRS["m32"] = M32
R32 = m32("README.md"); SC = m32("src-check.txt"); GT = m32("gate-test.txt"); GR = m32("gate-test-rerun.txt")
B42 = m32("patches/build-42.sh"); V = m32("patches/verify-r42.sh")
assert "## 6. 「提交之前先核对」在六条路上的收尾" in R32 and T("reviews/recheck42-2.md") in R32 and T("src-check.txt") in R32      # 第二次复查的结论入库、README 改过之后才写这一段
GL = [l.strip() for l in GT.split(NL) if l.startswith(("old ", "new "))]
assert len(GL) == 12 and [l.split("：")[0] for l in GL].index("new sigkill") == 11 and "worktree 留下" in GL[11] and "rc=130" in GL[10]
assert [l for l in SC.split(NL)][3] == "结论：拦住了" and GR.rstrip(NL).split(NL)[-1] == "和入库的那一份（gate-test/gate-test.txt）规范化后相同"
assert "trap cleanup_verify_wt EXIT" in B42 and "src-check.sh" in B42 and "gate-test.sh" in B42 and "step docs-r42f 严跑" in V
H242 = [l for l in at(SA, HP).split(NL) if l.startswith("| H-242 |")][0]
assert "第四个提交改 mk32.py 的来源清单" in H242       # 第八个提交之前的说法（这次在源头改准，重放之后文档里不再是这个说法）
for p in (LP, PP, HP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
KR2 = "**第二次复查（review-r42b，在 aaaacc1e 上；结论原件的修改时间是 10:41:40）。** "
REV7 = (KR2 + "通过，阻塞 0 条、不阻塞 5 条（全文和任务书入 m32 的 reviews/recheck42-2.md、recheck42-2-prompt.md）。上次 6 条的处置它逐条核过做了：" + T("verify-r42.sh") + " 在 aaaacc1e 的干净克隆上 PASS（十步）；三个文档守卫 37 passed、八个证据目录的清单核对都是 rc=0；闸的 trap 在开 worktree 之前设好、跑的确实是暂存树里那份；gate-test 照跑一遍，八行结果和入库的 gate-test.txt 规范化后逐行相同；幻觉日志 247 条、分类加起来对；H-236、H-238、H-241 的新措辞和 H-243 到 H-247 的事实都对。"
        "5 条不阻塞：(1) 第七个提交加的那道核对拦不住它要防的错——文件表那一行和断言都从来源清单来（它拿掉来源清单里的一行再 --write，rc=0，文件表少了三个文件）；(2) H-242 把提交号写成第四个，实际是第六个；"
        "(3) gate-test.sh 照原样再跑会盖掉入库的原件（它把结果拷到 mk32.py 的来源路径上），mk32 干跑会断言「入库之后被换掉了」；它的 rm -rf 清的是所有 verify-tmp.*，不只自己的；(4) PR 正文「核对」一节还有两条没写地点；"
        "(5) 小处四条：「不管怎么退出都删 worktree」说过头（SIGKILL 不行）；「同 Ctrl-C」发的是 SIGTERM；正文多一个空行。"
        "它没核的：我提交之后那一遍 verify 没留输出（它自己重跑的一样）；d4dee199、0f8bbc7d 两条里核对脚本在哪里跑的没留输出；f299eb47 那一遍重跑不了（运行目录变了）；「git worktree add 失败」那条路没试。")
check_cited(REV7, "m32", {"recheck42-2.md", "recheck42-2-prompt.md"}, "第二次复查引的文件")
even_bold(REV7, "REV7")
KD7 = "**处置（第七个提交）。** "
KD2 = "**处置（第八个提交）。** "
DISP2 = (KD2 + "5 条都改掉。(1) 那道核对换成拿 m32 的 " + T("patches/") + " 目录对来源清单（目录里有、清单里没有的就断言）；变异实跑留证：拿入库的 mk32.py 做一个拿掉来源清单里 docs-r42b.py 那一行的副本，干跑 rc=1、断言信息点到它，没改过的 rc=0（m32 的 " + T("src-check.txt") + "）；入库脚本每跑一遍都重做这个变异。"
        "(2) H-242 的「第四个提交」在源头改成「第六个提交（2c286ca7）」。"
        "(3) gate-test.sh 只写自己的输出目录（带 --freeze 才拷到入库的那一份），只清自己这一次建出来的 verify-tmp.*；实测加了 SIGINT（Ctrl-C）和 SIGKILL 两条路：改后 SIGINT 也收干净，SIGKILL 收不了（进程被直接杀掉，trap 没有机会跑）——上一段和 H-246 里「不管怎么退出」的说法在源头改准；入库的表按六条路重出（m32 第 6 节），入库脚本每跑一遍都照跑一遍，并要求 old / new 十二行和入库的那一份规范化后相同。"
        "(4) PR 正文那两条补上地点：输出文件是有的（/tmp/r42-run/verify-m31-b1/、verify-b2/，都是提交之后几秒写的），在哪个检出里跑的当时没有记下来——照实写。"
        "(5)「同 Ctrl-C」改成 SIGTERM、SIGINT 分开写；正文的空行去掉。"
        "第八个提交自己的第一版也错过一回：用后台起的 shell 测 SIGINT，后台 shell 自己忽略 SIGINT，那一路跑了 60 秒后「通过」，等于没测——第一次跑超时、表里 old sigint 一行是「通过」，当场查出，没有进提交；记成 H-253。"
        "合计记成 H-248 到 H-253（判据写错 81 到 83、事实记错 51 到 54、工具误用 80 到 81），共 253。这个提交请了复查，这是这一笔的最后一次复查；再有不阻塞的意见记进下一笔的日志，不在这里再开提交。结果记在 PR #76 正文里。")
even_bold(DISP2, "DISP2")
if any(l.startswith(KR2) for l in log.split(NL)):
    log = reline(log, KR2, REV7, "LOG 第 42 轮 第二次复查一段")
    log = reline(log, KD2, DISP2, "LOG 第 42 轮 处置（第八个提交）一段")
else:
    assert log.rstrip(NL).endswith(line_with(log, KD7))     # 这一节最后一段
    log = add_paras(log, [REV7, DISP2], "LOG 第 42 轮 第二次复查和处置两段")
    assert log.rstrip(NL).endswith(line_with(log, KD2))
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
W = "第 42 轮第一笔的第二次复查指出（review-r42b，在 aaaacc1e 上）"
ROWS = [
 ("| H-248 | " + W + " | 判据写错 | 第七个提交加的那道核对（patches/ 里每个文件都要在 README 里点到）拦不住它要防的错：文件表那一行和断言都从来源清单（SRC）来，清单里丢了文件，文件表和断言跟着丢，断言永远成立 "
  "| 写核对的时候没有拿真实的错去试 | 复查者：在一次性 worktree 里拿掉来源清单的一行再 --write，rc=0 | 第八个提交：改成拿 m32 的 patches/ 目录对来源清单；变异实跑留证，入库脚本每跑一遍都重做 | work/LOG.md 第 42 轮「处置（第八个提交）」；m32 的 patches/mk32.py、src-check.txt |"),
 ("| H-249 | " + W + " | 事实记错 | H-242 写「第四个提交改来源清单时把这三行替换掉了」，实际是第六个提交（2c286ca7）；README 第 5 节和 PR 正文写的是对的 "
  "| 写这一行时没有回去看那一行是哪个提交里没的 | 复查者：看三个提交里来源清单的那一行 | 第八个提交：在源头改准 | 本表 H-242 |"),
 ("| H-250 | " + W + " | 工具误用 | gate-test.sh 把结果拷到 /tmp/r42-run/gate-test.txt——那是 mk32.py 的来源：照原样再跑会盖掉入库的原件（差一个时刻、路径和两个随机目录名），mk32 干跑会断言「入库之后被换掉了」，verify-r42.sh 跟着 FAIL、入库脚本会停；它的 rm -rf 清的是 /tmp/bot-wt 下所有 verify-tmp.*，不只自己的 "
  "| 证据脚本直接往入库的来源路径里写；清临时目录时用了通配 | 复查者：在沙盒里模拟重跑的后果；它自己跑的是只改了输出路径的副本 | 第八个提交：脚本只写自己的输出目录，带 --freeze 才拷到入库的那一份；只清自己这一次建出来的目录 | m32 的 patches/gate-test.sh |"),
 ("| H-251 | " + W + " | 事实记错 | work/LOG.md「处置（第七个提交）」写闸「不管怎么退出都删一次性的 worktree」，SIGKILL 做不到；gate-test.sh 的注释写 SIGTERM「同 Ctrl-C」，Ctrl-C 是 SIGINT "
  "| 写的时候没有想哪种信号杀掉进程后 trap 没有机会跑 | 复查者：沙盒里 kill -9，rc=137，worktree 条数 1 → 2 | 第八个提交：说法在源头改准；闸的实测加 SIGINT、SIGKILL 两条路 | work/LOG.md 第 42 轮「处置（第七个提交）」；m32 的 gate-test.txt |"),
 ("| H-252 | " + W + " | 事实记错 | PR 正文「核对」一节说每一项写明在哪里跑的，d4dee199、0f8bbc7d 两条里核对脚本的地点还是没写；这两遍当时没有记下在哪个检出里跑的 "
  "| 补地点时只看了后几条 | 复查者：逐条 grep | 第八个提交：两条补上，写明输出文件在哪、检出没有记下来 | PR #76 正文 |"),
 ("| H-253 | 第 42 轮第一笔，第八个提交入库之前自己跑 gate-test 时查出（作者） | 判据写错 | gate-test.sh 的第一版用后台起的 shell 测 SIGINT：后台 shell 自己忽略 SIGINT、它的子进程也跟着忽略，那一路跑了 60 秒后「通过」，等于没测 "
  "| 写信号测试时不知道后台作业忽略 SIGINT | 自己：第一次跑超时，表里 old sigint 一行是「通过」 | 没有进提交：改成先经 python3 把 SIGINT 恢复成默认再起那一段，重跑 rc=130 | m32 的 patches/gate-test.sh、gate-test.txt |"),
]
for r in ROWS:
    assert r.count("|") == 9, (r[:10], r.count("|"))
if "| H-248 |" not in hl:
    hl = insert_after(hl, "| H-247 |", ROWS, "H-248 到 H-253")
else:
    for r in ROWS:
        assert NL + r + NL in hl, ("已经有了，但和这一版不一样", r[:12])
    note("已有", "H-248 到 H-253")
hl = bump(hl, "判据写错", (81,), 83)
hl = bump(hl, "事实记错", (51,), 54)
hl = bump(hl, "工具误用", (80,), 81)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("复查（review-r42b）之后六条；", "复查（review-r42b）之后六条，第七个提交的复查之后六条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 253, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
K42 = "- [ ] 第 42 轮（进行中）："
N42 = ("- [ ] 第 42 轮（进行中）：PR #75 的合并记录、合并后的回测（证据 m32）；m31 的 build-41.sh 一行注释改正（d4dee199）；"
       "只读审查（review-r42a，在 0f8bbc7d 上）不阻塞通过，阻塞 0 条、不阻塞 5 条，第三个、第四个提交处置；"
       "入库的验收清单在 f00298eb 上重跑一遍：14 步一致、0 步不一致（08:21–08:44；第 1 步全量 470 passed），这一遍的 20 张界面截图入 m32；"
       "复查（review-r42b，在 2c286ca7 上）不阻塞通过，阻塞 0 条、不阻塞 6 条，第七个提交处置；"
       "第二次复查（review-r42b，在 aaaacc1e 上）通过，阻塞 0 条、不阻塞 5 条，第八个提交处置；第八个提交的复查结果记在 PR #76 正文里。")
plan = reline(plan, K42, N42, "PLAN 第 42 轮一行")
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
