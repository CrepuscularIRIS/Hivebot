#!/usr/bin/env python3
"""第 42 轮的文档（PR #76 第四个提交）：只读审查（review-r42a，在 0f8bbc7d 上）5 条不阻塞的处置；H-236 到 H-240。
要改的行从 SA（PR #76 第三个提交 4e16220f）里取；m31、m32 要先重出；幂等。先跑 docs-r42a.py，最后跑这一个。
用法：docs-r42b.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "4e16220f"       # 要改的行从它里面取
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
HP = "docs/product/AI-HALLUCINATION-LOG.md"
PP = "work/p10-product-polish/PLAN.md"
M32 = "work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/"
M31 = "work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/"
def m32(p): return io.open(R + "/" + M32 + p, encoding="utf-8").read()
def m31(p): return io.open(R + "/" + M31 + p, encoding="utf-8").read()
DIRS["m32"] = M32
assert m32("reviews/review-1.md").count(NL) == 155 and m32("reviews/review-1.md").startswith("审查 PR #76")
R32 = m32("README.md")
assert "第二个提交时是四个" in R32 and "都是作者跑的、在合并提交" not in R32     # 第二个提交时入库脚本只退回四个文档（审查指出的那一处）；这个提交起是五个
assert 'git log --format="' in m32("merge.txt") and 'git log --format="' in m31("merge.txt")     # 写出来的命令就是真跑的那一条
assert "只有 reviews/ 的文件受 put() 保护" in m32("patches/build-42.sh") and "只有 reviews/ 的文件受 put() 保护" in m31("patches/build-41.sh")
for p in (LP, HP, PP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
KR = "**只读审查（review-r42a"      # 旧文本「…（review-r42a）。** 还没有请」和新文本共有的开头
RVT = ("**只读审查（review-r42a，在 0f8bbc7d 上；结论原件的修改时间是 08:36:24）。** 不阻塞通过，阻塞 0 条、不阻塞 5 条（全文和任务书入 m32 的 reviews/review-1.md、review42-1-prompt.md）。"
       "它核过：25 个文件全在文档和证据下（scripts/、app/ 0 个，19 个新文件都是 100644）；入库的 build-42.sh 从 d4dee199 整段重放，暂存出来的树和 0f8bbc7d 的逐字节相同；第一次入库带了 --strict-first；"
       "m31 的 verify-r41.sh（在 d4dee199 上）和 m32 的 verify-r42.sh（在 0f8bbc7d 上）在干净克隆里都 PASS，垫片让 mk32.py 失败时报 FAIL；m32 的十份来源文件和原件逐字节相同，mk32.py 干跑逐字节可复现；README 和四个文档里的数、时刻、路径逐个对过；用法行的文件名都对；"
       "work/LOG.md 只加 12 行、删 0 行；PLAN、ACCEPTANCE、更新说明、幻觉日志 235 条分类合计 235 都对。"
       "5 条不阻塞，都是说法上的出入：(1) README 文件表把 build-42.sh 的「四个文档」写成五个；(2) README 开头两句说过头（「都是作者跑的、在干净检出上出的」只对合并后回测成立；「数都从输出文件和 git 里读」不全对——起止时刻、提交数、合并前的状态是写死的）；"
       "(3) merge.txt 里写出来的命令和实际跑的差一个字符（日期格式），m31 是同一种写法；(4) PR 正文「核对（都在干净检出上）」名不副实——守卫和清单是在提交前的施工工作区里跑的；"
       "(5) build-42.sh 的头注释「有一份不一样的就拒绝」说大了，只有 reviews/ 的两个文件会拒，patches/ 和输出文件会被 mk32.py --write 直接覆盖（审查者改了运行目录里的 docs-r42a.py 再重跑，脚本照常 PASS 并把不一样的文件暂存了进去）。"
       "它没核的：全量、model_check、验收清单没有重跑（任务书不让）；「合并前 MERGEABLE、CLEAN」没有留下证据；「结论文件的修改时间是 07:51」无法核（第 41 轮的原件已被收尾脚本删掉）。")
even_bold(RVT, "RVT")
log = reline(log, KR, RVT, "LOG 第 42 轮 只读审查")
check_cited(line_with(log, "**只读审查（review-r42a，在 0f8bbc7d 上"), "m32", {"review-1.md", "review42-1-prompt.md"}, "这一页的只读审查引的文件")
KD = "**处置（第三个和第四个提交）。** "
DIS = (KD + "5 条都改掉：(1) README 文件表写明：第二个提交时入库脚本只退回四个文档（审查指出的那一处写成五个）；这个提交的文档脚本开始也改幻觉日志，入库脚本退回的是五个。"
       "(2) README 开头改成实话：合并记录是脚本生成的、回测是作者在合并提交的干净检出上跑的、第二次复查是审查者做的；起止时刻和提交数改成从文件和 git 里算（mk32.py 里断言）；「合并前 MERGEABLE、CLEAN」写明没有留下输出文件。"
       "(3) merge.txt 里写出来的命令改成就是真跑的那一条（mk31.py、mk32.py 各留一个 LOGCMD），m31 的 merge.txt 重出——第三个提交（4e16220f），同一个提交里 build-41.sh 的头注释也改成实话。"
       "(4) PR 正文「核对」一节的标题改成「每一项写明在哪里跑的」；各条里的地点没有补全（守卫和 sha256sum -c 是入库脚本在施工工作区里、git add -A 之后跑的），到第七个提交才补上（H-243）。(5) build-41.sh、build-42.sh 的头注释改成实话（只有 reviews/ 受 put() 保护，其余会被重出覆盖）；入库脚本在暂存之前把 patches/ 相对 HEAD 的改动打出来。"
       "审查者的原件从这一轮起收尾不删，结论的 sha256 前 16 位和原件的修改时间记在证据页里。"
       "记成 H-236 到 H-240（H-236：README 的文件数和两句说过头；H-237：merge.txt 的命令行；H-238：PR 正文的「都在干净检出上」；H-239：入库脚本头注释说大了；H-240：4e16220f 的提交说明写「四个文件」，实际五个——README 里嵌着同一条命令，也重出了），共 240。"
       "这个提交请了复查，结果记在 PR #76 正文里。")
even_bold(DIS, "DIS")
if any(l.startswith(KD) for l in log.split(NL)):
    log = reline(log, KD, DIS, "LOG 第 42 轮 处置（第三个和第四个提交）")
else:
    assert log.rstrip(NL).endswith(line_with(log, "**只读审查（review-r42a，在 0f8bbc7d 上"))     # 这一节最后一段
    log = add_paras(log, [DIS], "LOG 第 42 轮 处置一段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
ROWS = [
 ("| H-236 |", "| H-236 | 第 42 轮第一笔的只读审查指出（review-r42a，在 0f8bbc7d 上） | 事实记错 | m32 的 README 文件表把 build-42.sh 写成「五个文档先退回基线再重放」（实际四个）；开头两句说过头：「都是作者跑的、在 f00298eb 的干净检出上出的」只对合并后回测成立，「数都从输出文件和 git 里读」不全对（起止时刻、提交数、合并前的状态是写死的） "
  "| README 的说明文字是手写的，写完没有逐句回头对脚本和事实 | 只读审查者：拿文件表的说明对脚本实际退回几个文件 | 第四个提交：文件表改成五个（第二个提交时入库脚本只退回四个）；开头改成实话；起止时刻、提交数改成从文件和 git 里算并断言 | work/LOG.md 第 42 轮「只读审查」「处置（第三个和第四个提交）」；m32 的 reviews/review-1.md |"),
 ("| H-237 |", "| H-237 | 第 42 轮第一笔的只读审查指出（review-r42a，在 0f8bbc7d 上） | 事实记错 | 证据页 merge.txt 里写出来的 git log 命令和实际跑的差一个字符（日期格式：写的是下划线，跑的是空格）——m31、m32 同一种写法；记下的输出本身和真命令逐字节相同 "
  "| 命令那一行文字是另写的字符串，不是从实际传给 git 的参数来的 | 只读审查者：照写的命令敲一遍，和下面记的输出对不上 | 第三、四个提交：mk31.py、mk32.py 各留一个 LOGCMD，写出来的就是真跑的那一条；两页的 merge.txt 重出 | work/LOG.md 第 42 轮「处置（第三个和第四个提交）」；m31、m32 的 merge.txt；m32 的 reviews/review-1.md |"),
 ("| H-238 |", "| H-238 | 第 42 轮第一笔的只读审查指出（review-r42a，在 0f8bbc7d 上） | 事实记错 | PR #76 正文「核对（都在干净检出上）」名不副实：两个提交各自的三个文档守卫和八个证据目录的清单是在提交前的施工工作区里跑的（数本身属实，审查者在干净克隆里重跑一样） "
  "| 写正文时把「核对」这一节整个按干净检出说了，没有逐条对是在哪里跑的 | 只读审查者：对入库脚本和驱动脚本看每一项在哪里跑 | 第四个提交：PR 正文「核对」一节的标题改成「每一项写明在哪里跑的」（提交说明改不了）；各条里的地点到第七个提交才补上（H-243） | PR #76 正文；work/LOG.md 第 42 轮「处置（第三个和第四个提交）」 |"),
 ("| H-239 |", "| H-239 | 第 42 轮第一笔的只读审查指出（review-r42a，在 0f8bbc7d 上） | 判据写错 | 入库脚本 build-41.sh、build-42.sh 的头注释「可以重跑：已经一样的不动，有一份不一样的就拒绝」说大了：只有 reviews/ 的文件受 put() 保护，patches/ 和输出文件会被 mk 脚本 --write 直接覆盖——审查者改了运行目录里的 docs-r42a.py 再重跑，脚本照常 PASS 并把不一样的文件暂存了进去 "
  "| 写注释时把 put() 的规矩说成了整个脚本的；入库脚本对「入库脚本自己被改过」没有提示 | 只读审查者：改运行目录里的源文件再重跑入库脚本 | 第三、四个提交：注释改成实话；入库脚本在暂存之前打出 patches/ 相对 HEAD 的改动清单 | work/LOG.md 第 42 轮「处置（第三个和第四个提交）」；m31、m32 的 patches/build-41.sh、build-42.sh |"),
 ("| H-240 |", "| H-240 | 第 42 轮第一笔，第三个提交之后自己核对时查出（作者） | 事实记错 | 提交 4e16220f 的提交说明写「只动 m31 的四个文件」，实际五个：README 里嵌着同一条 git log 命令，也重出了一行 "
  "| 写提交说明时数的是自己改的源头文件，没有看 git status 里实际改了哪些 | 自己：提交之后看 git diff --stat | 提交说明改不了，在 PR #76 正文和 work/LOG.md 里更正；以后写提交说明前先看 git status | PR #76 正文；work/LOG.md 第 42 轮「处置（第三个和第四个提交）」 |"),
]
prev = "| H-235 |"
for k, row in ROWS:
    assert row.count("|") == 9, (k, row.count("|"))
    if k not in hl:
        hl = insert_after(hl, prev, [row], k)
    else:
        hl = reline(hl, k, row, k)
    prev = k
hl = bump(hl, "事实记错", (42,), 46)
hl = bump(hl, "判据写错", (78,), 79)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("复查之后两条；", "复查之后两条，第 42 轮第一笔的只读审查之后五条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 240, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
K42 = "- [ ] 第 42 轮（进行中）："
N42 = ("- [ ] 第 42 轮（进行中）：PR #75 的合并记录、合并后的回测（证据 m32）；m31 的 build-41.sh 一行注释改正（d4dee199）；"
       "只读审查（review-r42a，在 0f8bbc7d 上）不阻塞通过，阻塞 0 条、不阻塞 5 条，第三个、第四个提交处置（m31 的 merge.txt 命令行和两个入库脚本的头注释改正）；它的复查结果记在 PR #76 正文里。")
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
