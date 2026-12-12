#!/usr/bin/env python3
"""第 42 轮的文档（PR #76 第七个提交）：复查 6 条不阻塞的处置；H-242 到 H-247。
要改的行从 SA（PR #76 第六个提交 2c286ca7）里取；m32 要先重出；先跑 docs-r42a.py 到 docs-r42d.py，最后跑这一个。
用法：docs-r42e.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "2c286ca7"       # 要改的行从它里面取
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
R32 = m32("README.md"); B42 = m32("patches/build-42.sh"); V = m32("patches/verify-r42.sh")
assert "## 5. 这一笔自己的三处错" in R32 and T("reviews/recheck42-1b.md") in R32 and T("reviews/recheck42-1-prompt.md") in R32      # 复查的结论和两份任务书入库、README 改过之后才写这一段
assert "trap cleanup_verify_wt EXIT" in B42 and '"$TMPD/$M32/patches/verify-r42.sh"' in B42 and "# 4) 文档：五个文档先退回" in B42      # 闸的两处、注释
assert "step docs-r42e 严跑" in V and "这一轮的五个文档从 d4dee199 重放" in R32 and "verify.out 一开始清空" in V
H236 = [l for l in at(SA, HP).split(NL) if l.startswith("| H-236 |")][0]
assert "文件表改成四个；" in H236       # 第七个提交之前的三处措辞（这次在源头改准，重放之后文档里不再是这个说法）
for p in (LP, PP, HP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
KR = "**复查（review-r42b，在 2c286ca7 上；结论原件的修改时间是 09:59:54）。** "
REV6 = (KR + "不阻塞通过，阻塞 0 条、不阻塞 6 条（全文和任务书入 m32 的 reviews/recheck42-1b.md、recheck42-1b-prompt.md）。"
        "第一次是派给 review-r42a 的，它上下文用完、没留结论（那份任务书也入库了：" + T(M32 + "reviews/recheck42-1-prompt.md") + "）；重派给 review-r42b。"
        "6 条都是文档和入库脚本的事：(1) m32 的 README 文件表漏了 " + T("patches/") + " 里三个文件（docs-r42b.py、msg-r42b0.txt、msg-r42b.txt），页里也没有；"
        "(2) H-238 的处置只做了一半——PR 正文「核对」一节里三个文档守卫和 sha256sum -c 各条后面没写在哪里跑的，这一节日志的「处置（第三个和第四个提交）」一段和 H-238 写成了已经做到；"
        "(3) 幻觉日志三栏措辞不准（H-236、H-240、H-241；事实本身都对）；(4) PLAN 这一行把「第三个、第四个提交处置」写成了「第三个到第五个提交处置」；"
        "(5) 入库脚本的「提交之前先核对」有两条路会留下一次性的 worktree，临时提交留在对象库里，跑的还是主工作区里那份核对脚本（暂存区不会被动）；(6)「四个文档」的注释没跟上。"
        "它核过：这一笔的范围 49 个文件、" + T("scripts/") + " 和 " + T("app/") + " 没动；verify-r42.sh 在 2c286ca7 上 PASS、在 7576d57f 上 FAIL；accept/ 四个文件和原件相同；两页的 merge.txt 命令照敲输出相同；20 张截图相同；幻觉日志 241 条。"
        "作者写任务书时有两处路径指得不准（7576d57f 那次的 FAIL 行在 /tmp/r42-run/verify-b3b.out；verify-precommit.out 只留了最后一遍），复查者自己找到了，不单记。")
check_cited(REV6, "m32", {"recheck42-1b.md", "recheck42-1b-prompt.md"}, "复查引的文件")
even_bold(REV6, "REV6")
KD = "**处置（第七个提交）。** "
DISP = (KD + "6 条都改掉。(1) mk32.py 的来源清单补回那三个文件，README 重出（页里和文件表里都有它们了）；入库脚本之外加一道核对——第一版是「" + T("patches/") + " 里每个文件都要在 README 里点到」，从来源清单自己比自己、拦不住（第二次复查指出，H-248），第八个提交换成拿 m32 的 " + T("patches/") + " 目录对来源清单。"
        "(2) PR 正文「核对」一节里三个文档守卫和 sha256sum -c 各条写明是入库脚本在施工工作区里、" + T("git add -A") + " 之后跑的（不在干净检出上）；「处置（第三个和第四个提交）」一段和 H-238 里「写明每一项是在哪里跑的」的说法在源头改成实话（标题第四个提交就改了，各条里的地点到这个提交才补上）。"
        "(3) 另外两处措辞也在源头改准——第二个、第三个提交的文档脚本重出，五个文档从 d4dee199 重放，文档里是改准的说法：H-236 改成「文件表改成五个（第二个提交时入库脚本只退回四个）」；H-241 和「更正（第五个提交）」一段改成「严跑的两步对不上，干跑的两步碰巧对得上」。H-240 说「在 PR 正文里更正」，这个提交在正文里加了「作者的更正」。"
        "(4) PLAN 这一行改回「第三个、第四个提交处置」，加上复查和第七个提交。"
        "(5) 入库脚本的闸加 trap EXIT（除了 SIGKILL——进程被直接杀掉就没有机会收尾；这里原来写的是「不管怎么退出」，第二次复查指出，H-251），改成跑暂存树里那份核对脚本；临时提交留在对象库里这件事写进注释（不在任何分支上，等 git gc 回收），主仓里已有的三个不手动清。"
        "(6) 入库脚本和 README 里「四个文档」的注释改成五个，「顺序」一行补上第 6 步，核对脚本第 3 行的注释改成实话（只清 verify.out）。"
        "记成 H-242 到 H-247（事实记错 46 到 51、判据写错 80 到 81），共 247。这个提交请了复查，结果记在 PR #76 正文里。")
even_bold(DISP, "DISP")
KS = "**截图（作者逐张亲眼核对过的；m32 的 README 第 2c 节有逐张的说明）。** "
if any(l.startswith(KR) for l in log.split(NL)):
    log = reline(log, KR, REV6, "LOG 第 42 轮 复查一段")
    log = reline(log, KD, DISP, "LOG 第 42 轮 处置（第七个提交）一段")
else:
    assert log.rstrip(NL).endswith(line_with(log, KS))     # 这一节最后一段
    log = add_paras(log, [REV6, DISP], "LOG 第 42 轮 复查和处置两段")
    assert log.rstrip(NL).endswith(line_with(log, KD))
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
W = "第 42 轮第一笔的复查指出（review-r42b，在 2c286ca7 上）"
ROWS = [
 ("| H-242 | " + W + " | 事实记错 | m32 的 README 文件表漏了 patches/ 里的三个文件（docs-r42b.py、msg-r42b0.txt、msg-r42b.txt），页里也没有它们：第六个提交（2c286ca7）改 mk32.py 的来源清单时把这三行替换掉了，没有对 HEAD 里已有的文件清单 "
  "| 改生成器的清单时整段替换，没有回头数文件 | 复查者：在 m32 里逐个找 patches/ 下的文件名 | 第七个提交：来源清单补回，README 重出；入库脚本加一道核对——patches/ 里每个文件都要在 README 里点到 | work/LOG.md 第 42 轮「处置（第七个提交）」；m32 的 reviews/recheck42-1b.md |"),
 ("| H-243 | " + W + " | 事实记错 | H-238 的处置只做了一半：PR 正文「核对」一节的标题说每一项写明在哪里跑的，三个文档守卫和 sha256sum -c 各条后面没写（它们是入库脚本在施工工作区里、git add -A 之后跑的，不在干净检出上）；work/LOG.md 的「处置」一段和 H-238 都写成了已经做到 "
  "| 写「已做到」之前没有回读改过的 PR 正文 | 复查者：看 PR 正文那几条的后半句 | 第七个提交：PR 正文各条补上地点；那一段和 H-238 的说法在源头改成实话 | PR #76 正文；work/LOG.md 第 42 轮「处置（第七个提交）」 |"),
 ("| H-244 | " + W + " | 事实记错 | 幻觉日志三栏措辞不准（事实本身都对）：H-236 写「文件表改成四个」（README 的文件表现在写的是五个）；H-240 写「在 PR #76 正文和 work/LOG.md 里更正」（正文里没有）；H-241 和 LOG 的「更正（第五个提交）」一段写「四步的 grep 都对不上」（严跑的两步对不上，干跑的两步碰巧对得上） "
  "| 改了一处没有回头看同一段里的数和别处的说法 | 复查者：对 PR 正文 grep；拿 verify-r42.sh 在 7576d57f 上那一版的串逐条试 | 第七个提交：H-236、H-241 在源头改准（文档脚本重出、文档从头重放）；PR 正文加「作者的更正」，H-240 说的那次更正这次真的做了 | work/LOG.md 第 42 轮「处置（第七个提交）」；本表 H-236、H-240、H-241 |"),
 ("| H-245 | " + W + " | 事实记错 | PLAN 第 42 轮一行把「第三个、第四个提交处置」写成了「第三个到第五个提交处置」（第五个提交是 H-241 的更正，不是审查意见的处置） "
  "| 改这一行时顺手把范围写宽了，没有对 PR 正文和 LOG 的标题 | 复查者：看三个提交里这一行的变化 | 第七个提交：改回「第三个、第四个提交处置」，加上复查和第七个提交 | work/p10-product-polish/PLAN.md 第 42 轮一行 |"),
 ("| H-246 | " + W + " | 判据写错 | 入库脚本的「提交之前先核对」：核对脚本在建 verify.out 之前失败、或脚本被 SIGTERM 打断时，留下一次性的 worktree（set -e 下 cat 失败就退出，走不到删除那一步；没有 trap）；跑的是主工作区里那份核对脚本，不是暂存树里那份（这一次两者相同）；临时提交每次留在对象库里（不在任何分支上） "
  "| 写闸的时候只试了「通过」和「建了 verify.out 之后失败」两条路 | 复查者：把那几行拿到小仓里配四种核对脚本各跑一遍 | 第七个提交：trap EXIT（SIGKILL 除外，H-251）；改成跑暂存树里那份；临时提交的处理写进注释 | m32 的 patches/build-42.sh |"),
 ("| H-247 | " + W + " | 事实记错 | 「四个文档」的注释没跟上：入库脚本第 6、35 行和 README 的复现一行还写四个（第四个提交起是五个）；入库脚本第 6 行的「顺序」没写第 6 步；核对脚本第 3 行注释写「输出目录一开始清空」，代码只清 verify.out（H-236 讲的就是这个四和五，改了正文没改注释） "
  "| 改正文时没有把同一句话的其它出处一起改 | 复查者：grep「四个文档」 | 第七个提交：都改成五个；「顺序」补上第 6 步；核对脚本的注释改成实话 | m32 的 patches/build-42.sh、verify-r42.sh、README.md |"),
]
for r in ROWS:
    assert r.count("|") == 9, (r[:10], r.count("|"))
if "| H-242 |" not in hl:
    hl = insert_after(hl, "| H-241 |", ROWS, "H-242 到 H-247")
else:
    for r in ROWS:
        assert NL + r + NL in hl, ("已经有了，但和这一版不一样", r[:12])
    note("已有", "H-242 到 H-247")
hl = bump(hl, "事实记错", (46,), 51)
hl = bump(hl, "判据写错", (80,), 81)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("第四个提交之后自己又查出一条；", "第四个提交之后自己又查出一条，复查（review-r42b）之后六条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 247, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
K42 = "- [ ] 第 42 轮（进行中）："
N42 = ("- [ ] 第 42 轮（进行中）：PR #75 的合并记录、合并后的回测（证据 m32）；m31 的 build-41.sh 一行注释改正（d4dee199）；"
       "只读审查（review-r42a，在 0f8bbc7d 上）不阻塞通过，阻塞 0 条、不阻塞 5 条，第三个、第四个提交处置；"
       "入库的验收清单在 f00298eb 上重跑一遍：14 步一致、0 步不一致（08:21–08:44；第 1 步全量 470 passed），这一遍的 20 张界面截图入 m32；"
       "复查（review-r42b，在 2c286ca7 上）不阻塞通过，阻塞 0 条、不阻塞 6 条，第七个提交处置；第七个提交的复查结果记在 PR #76 正文里。")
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
