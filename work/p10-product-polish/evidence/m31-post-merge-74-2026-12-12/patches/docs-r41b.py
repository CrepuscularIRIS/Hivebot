#!/usr/bin/env python3
"""第 41 轮的文档（PR #75 第二个提交）：只读审查（review-r41a，在 301be4ee 上）6 条不阻塞的处置；更新说明开一节。
要改的行从 SA（PR #75 第一笔 301be4ee）里取；数从 m31 的文件和 git 里读；幂等。先跑 docs-r41a.py，最后跑这一个。
用法：docs-r41b.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "301be4ee"       # 要改的行从它里面取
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
RP = "docs-public/RELEASE-NOTES.md"
M31 = "work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/"
DIRS["m31"] = M31
def m31(p): return io.open(R + "/" + M31 + p, encoding="utf-8").read()
def top_section(s, title, block, what):
    """更新说明最上面的一节（新的在前）：没有就放在最前面，有就整节换成 block（到下一个 ## 之前）。"""
    ls = s.split(NL)
    idx = [i for i, l in enumerate(ls) if l == title]
    if not idx:                                   # 放在最前面，后面留一个空行
        note("新加", what)
        return NL.join(block.rstrip(NL).split(NL) + [""] + ls)
    a = idx[0]
    b = next(i for i in range(a + 1, len(ls)) if ls[i].startswith("## "))
    old = NL.join(ls[a:b])                        # 到下一个 ## 之前（连同末尾那个空行）
    new = block.rstrip(NL) + NL
    if old == new:
        note("已有", what)
        return s
    note("已改", what)
    return NL.join(ls[:a]) + NL + new + NL.join(ls[b:])
assert m31("reviews/review-1.md").count(NL) == 53 and io.open(R + "/" + M31 + "reviews/review-1.md", encoding="utf-8").read().startswith("被审的提交 " + T("301be4ee"))
assert m31("patches/docs-r41a.py").split(NL)[3] == "用法：docs-r41a.py <检出> [--write] [--strict-first]"
CT = subprocess.check_output(["git", "-C", R, "show", "-s", "--format=%ct", "51523a64"]).decode().strip()
import datetime
LOC = datetime.datetime.fromtimestamp(int(CT)).strftime("%H:%M:%S")
assert LOC == "06:17:33", LOC          # 合并提交的提交时刻（机器当地时间）；gh 记的 mergedAt 是 06:17:34
V_FIRST = io.open("/tmp/r39-run/postmerge40b/verify/verify.out", encoding="utf-8").read().rstrip(NL).split(NL)
assert len(V_FIRST) == 8 and V_FIRST[-1] == "检出还原干净", V_FIRST[-1]      # 三步版那一版的脚本不把结论写进 verify.out
for p in (LP, HP, PP, RP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
KM, KE, KR = "**合并（PR #74；作者）。**", "**又出的错（第 40 轮收尾清理的时候；", "**只读审查（review-r41a，在"
log = reline(log, KM, fix(line_at(SA, LP, KM), [("合并提交 51523a64（06:17:34；父提交", "合并提交 51523a64（提交时刻 06:17:33，gh 记的 mergedAt 是 06:17:34；父提交")], "LOG 合并一段"), "LOG 第 40 轮 合并一段（两个时刻分开写）")
KE2 = "**又出的错（第 40 轮收尾清理的时候；第一个提交之后、第二个提交之前自己查出来）。** "
ERR = (KE2 + "收尾清理时删了 /tmp/r39-run/postmerge40b/verify2/——那是 m30 入库的 docs-r40d.py 重放时要读的原件（三步版核对脚本自己写的 verify.out）。"
       "改正 docs-r40f.py 的用法行、提交了第一个提交（9eb7fa4d）之后，在它的干净检出上重跑 m30 的核对脚本，d 这一步 FileNotFoundError，整遍报了一次假的 FAIL（文档没有被改坏）。"
       "处置：库里 m30 的 verify-2.out 是那一遍驱动标准输出的原样拷贝（9 行，带结论），从它恢复 verify2/verify.out。被删的原件多半比它少最后一句结论——那一版脚本不把结论写进 verify.out（同一遍驱动第一遍留下的 postmerge40b/verify/verify.out 就是 8 行、没有结论），那一版脚本本身没有留底，不能逐字节证明；"
       "重放不受影响：docs-r40d.py 只查其中两句话，恢复之后重跑，六个文档和提交里的逐字节相同。"
       "防再犯：清理之前先对一遍——m31 的 patches/cleanup-guard.sh 列出证据页的脚本引用了哪些 /tmp 路径、哪些已经不在；「不在了」的每一行都要确认没有脚本在重放时要读它。记成 H-232（工具误用）。"
       "连带的一条：这些原件只存在 /tmp 下，机器重启就都没了——入库的文档脚本到时候重放不了。从这一轮起，每轮收尾把 /tmp/r39-run、/tmp/r41-run 打包一份到家目录（~/bot-run-archive/）；要不要让它们常驻在家目录，下一轮定（PLAN 里记着）。")
even_bold(ERR, "ERR")
log = reline(log, KE, ERR, "LOG 第 41 轮 又出的错（两个时刻、恢复件的说法改准）")
RVT = ("**只读审查（review-r41a，在 301be4ee 上；结论文件的修改时间是 07:04）。** 通过，阻塞 0 条、记录不阻塞 6 条（全文和任务书入 m31 的 reviews/review-1.md、review41-1-prompt.md）。"
       "它核过：51523a64 到 301be4ee 共 49 个文件，只动文档和证据；合并的父提交、树和 gh 的状态一致；回测的数和输出文件一致（在拷贝里 clone_source_test.py 39 passed、7 subtests，三个文档守卫 37 passed，合起来正是定向那一行的 76、7）；"
       "m31 的 17 个文件和 20 张截图和来源逐字节相同，m1、m26 到 m31 七个证据目录 sha256sum -c 都是 rc=0；20 张截图它都打开看过，README 第 3 节逐行和图一致；m30 的改动只有 4 个文件、docs-r40f.py 只动第 4 行，verify-r40.sh 在 51523a64、9eb7fa4d 的拷贝里都 PASS；"
       "恢复件和库里 m30 的 verify-2.out 逐字节相同；verify-r41.sh 在拷贝里 PASS；build-41.sh 的 put() 试了六种情况都挡得住。"
       "6 条不阻塞，都是文档和脚本说明里的小出入：(1) m31 的 patches/docs-r41a.py 第 4 行的用法又写成了 docs-r40f.py——和 H-231 同一种错；"
       "(2) README「复现」里 verify-r40.sh 那一行照着做是 FAIL（它拿六个文档和 HEAD 比，这个提交的五份文档又被第 41 轮改过；要到 9eb7fa4d 的检出里跑才 PASS）；"
       "(3) 06:17:34 是 gh 的 mergedAt，提交时刻是 06:17:33——这里、README 和提交说明把两个时刻说成了一个；"
       "(4) 更新说明里「第 40 轮后来又记了 H-225 到 H-231」——H-231 是第 41 轮记的；(5) PLAN 第 41 轮那一行打了勾，同一行却写着「只读审查还没有请」；"
       "(6)「又出的错」两处不准：那次假的 FAIL 出在第一个提交之后；恢复件多半比被删的原件多最后一句结论。"
       "它没核的：51523a64 那一遍的全量、model_check、定向本身没有重跑；作者那几遍是不是在干净检出上跑的是自述；clean-install、demo 七张的原件已经不在；「其余都是 DS-Bot 自己的界面」没有对着 0.4.7 原版逐项核；那次假的 FAIL 的原始输出没有留下；build-41.sh 整个脚本没有重跑；GitHub 上 PR 正文没看。")
even_bold(RVT, "RVT")
log = reline(log, KR, RVT, "LOG 第 41 轮 只读审查（补上结果）")
check_cited(line_with(log, "**只读审查（review-r41a，在 301be4ee 上"), "m31", {"review-1.md", "review41-1-prompt.md"}, "这一页的只读审查引的文件")
KD = "**处置（第二个提交）。** 6 条都改掉"      # 第 40 轮也有一个「处置（第二个提交）」段，键带上正文的开头才是这一轮的
DIS = (KD + "：(1) docs-r41a.py 的用法行就地改正；拼脚本的做法也改了——用法那一行按输出文件名生成，不再手写（patches/docs-r41b.py 起的新脚本起跑时还先查自己的用法行）；同一种错隔了一个提交又犯一次，记成 H-233。"
       "(2) README「复现」里写明 verify-r40.sh 只在 9eb7fa4d 的干净检出里跑才 PASS，这一提交里跑的是 verify-r41.sh。(3) 三个地方的合并时刻都分开写：提交时刻 06:17:33，gh 记的 mergedAt 是 06:17:34（提交说明改不了，在 PR 正文里更正）。"
       "(4) 更新说明里改成「第 40 轮后来又记了 H-225 到 H-230，第 41 轮第一笔记了 H-231 到 H-233」。(5) PLAN 第 41 轮那一行改回「进行中」，写上只读审查的结果。(6)「又出的错」那一段和 H-232 按上面两处改准。"
       "入库脚本 build-41.sh 的 put() 改成重跑时也认「HEAD 里已有且和源文件相同」（原来一进来就拒绝，第二次入库跑不下去；和源文件不一样的照旧拒绝）。更新说明最上面另开一节记这一笔。幻觉日志新增 H-233（事实记错 40 到 41），共 233。这个提交请了复查，结果记在 PR #75 正文里。")
even_bold(DIS, "DIS")
if not any(l.startswith(KD) for l in log.split(NL)):
    assert log.rstrip(NL).endswith(line_with(log, "**只读审查（review-r41a，在"))     # 这一节最后一段
    log = add_paras(log, [DIS], "LOG 第 41 轮 处置（第二个提交）一段")
else:
    log = reline(log, KD, DIS, "LOG 第 41 轮 处置（第二个提交）")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
VK = "> **版本行**"
H232 = fix(line_at(SA, HP, "| H-232 |"), [
    ("| H-232 | 第 41 轮第一笔提交之前自己发现（作者） |", "| H-232 | 第 41 轮第一笔的第一个提交之后、第二个提交之前自己发现（作者） |"),
    ("从库里 m30 的 verify-2.out（同一批行的原样拷贝）恢复；恢复之后重跑，六个文档和提交里的逐字节相同。",
     "从库里 m30 的 verify-2.out（那一遍驱动标准输出的原样拷贝）恢复——多半比被删的原件多最后一句结论（那一版脚本不把结论写进 verify.out），重放不受影响；恢复之后重跑，六个文档和提交里的逐字节相同。"),
], "H-232")
assert H232.count("|") == 9, H232.count("|")
hl = reline(hl, "| H-232 |", H232, "H-232（两处说法改准）")
H233 = ("| H-233 | 第 41 轮第一笔的只读审查指出（review-r41a，在 301be4ee 上） | 事实记错 | m31 的 patches/docs-r41a.py 第 4 行的用法写成「用法：docs-r40f.py」——拼脚本时头一段是从 docs-r40f.py 取的，只换了说明的两行和 SA；这是 H-231 记下的同一种错，隔了一个提交又犯 "
        "| 记下 H-231 的时候只改了那一个文件，没有改拼脚本的做法（用法那一行还是手写） | 只读审查者：对核对脚本和 README 里实际调用的文件名 "
        "| 第二个提交：就地改正；拼脚本时用法那一行改成按输出文件名生成，新脚本起跑时先查自己的用法行（docs-r41b.py 起有） "
        "| work/LOG.md 第 41 轮「只读审查」「处置（第二个提交）」；m31 的 reviews/review-1.md |")
assert H233.count("|") == 9, H233.count("|")
if "| H-233 |" not in hl:
    hl = insert_after(hl, "| H-232 |", [H233], "H-233")
else:
    hl = reline(hl, "| H-233 |", H233, "H-233")
hl = bump(hl, "事实记错", (40,), 41)
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("写第 41 轮第一笔时一条；", "写第 41 轮第一笔时一条，只读审查之后一条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 233, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
PL41 = ("- [ ] 第 41 轮（进行中）：PR #74 的合并记录、合并后的回测（合并提交 51523a64 的干净检出上：全量 470 passed、model_check 15/0、入库的核对脚本 PASS）和第 40 轮验收清单留下的 20 张界面截图入库（证据 m31）；"
        "m30 的 docs-r40f.py 的用法行改正；只读审查（review-r41a，在 301be4ee 上）通过，阻塞 0 条、不阻塞 6 条，第二个提交处置；它的复查结果记在 PR #75 正文里。")
plan = reline(plan, "- [ ] 第 41 轮（进行中）：", PL41, "PLAN 第 41 轮一行") if (NL + "- [ ] 第 41 轮（进行中）：") in plan else reline(plan, "- [x] 第 41 轮：", PL41, "PLAN 第 41 轮一行")
out[PP] = plan

# ---------------- 更新说明
rn = out[RP]
rn = reline(rn, "- **作者的更正**：写变异驱动时", fix(line_at(SA, RP, "- **作者的更正**：写变异驱动时"), [
    ("第 40 轮后来又记了 H-225 到 H-231，加上第 41 轮第一笔的 H-232，现在共 232 条。", "第 40 轮后来又记了 H-225 到 H-230，第 41 轮第一笔记了 H-231 到 H-233，现在共 233 条。")], "作者的更正"), "更新说明 作者的更正（哪一轮记的）")
SEC = NL.join([
 "## 2026-12-12 · PR #74（K-085、K-084）合并后的回测；第 40 轮留下的 20 张界面截图入库",
 "",
 "- **对你的影响**：没有变化。这一笔只动文档和证据：产品代码、安装器、教程、判据脚本、测试都没动。",
 "- **做了什么**：记下 PR #74 的合并（合并提交 " + T("51523a64") + "）和合并后的回测；第 40 轮验收清单留下的 20 张界面截图入库——我们加在界面上的只有左栏「SuperAgent 记账」和设置 → Plugins 里的 SuperAgent 开关，卸载之后第一处没有了；改正证据页里两个脚本用法行写错的文件名。",
 "- **重跑**：在 " + T("51523a64") + " 的干净检出上全量 " + T("470 passed, 11 subtests passed in 218.41s (0:03:38)") + "、model_check pass=15 fail=0、定向（clone 失败那 10 条加三个文档守卫）" + T("76 passed, 7 subtests passed in 5.49s") + "、入库的核对脚本 PASS（" + T("work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/") + "）。",
 "- **只读审查**（PR #75）：通过，阻塞 0 条、不阻塞 6 条（m31 的 " + T("reviews/review-1.md") + "）——都是文档和脚本说明里的小出入，第二个提交处置；它的复查见 PR #75 正文。",
 "- **没做的**：K-083 还没修；主工作区还没有快进；重放要读的原件只在 /tmp 下，从这一轮起每轮收尾打包一份到家目录（PLAN 里记着）；PR #29（Windows 11 真机实测的交付）要不要并主线，等用户答复。",
])
rn = top_section(rn, "## 2026-12-12 · PR #74（K-085、K-084）合并后的回测；第 40 轮留下的 20 张界面截图入库", SEC, "更新说明 最上面开一节（PR #75）")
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
