#!/usr/bin/env python3
"""第 42 轮的文档（PR #76 第一笔）：PR #75 的合并记录和合并后的回测；第 41 轮第二次复查；新开第 42 轮一节。
要改的行从 SA（PR #76 的第一个提交 d4dee199）里取；数从 m32 的文件里读；幂等。m32 要先重出。
用法：docs-r42a.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "d4dee199"       # 要改的行从它里面取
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
M32 = "work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/"
def m32(p): return io.open(R + "/" + M32 + p, encoding="utf-8").read()
DIRS["m32"] = M32
assert m32("reviews/recheck41-2.md").count(NL) == 41 and m32("reviews/recheck41-2.md").rstrip(NL).endswith("结论：不阻塞通过")
PT = [l for l in m32("pytest.txt").split(NL) if " passed" in l][-1].strip()
assert PT == "470 passed, 11 subtests passed in 218.90s (0:03:38)" and m32("pytest.txt").rstrip(NL).endswith("pytest rc=0")
V = m32("verify-r41.out").rstrip(NL).split(NL)
assert len(V) == 11 and V[10] == "检出还原干净" and m32("verify.stdout").rstrip(NL).endswith("VERIFY RESULT: PASS")
for p in (LP, PP, AP, RP):
    out[p] = rd(p)
def add_section(s, title, paras, what):     # 往末尾开一节（这一轮的文档都写在最后一节）
    if NL + title + NL in s:
        note("已有", what)
        return s
    note("新加", what)
    return add_paras(s + NL + title + NL, paras, what + "的段落")

# ---------------- work/LOG.md
log = out[LP]
KC5 = "**处置（第五个提交）。** 4 条都改掉"      # 第 41 轮这一节最后一段（第 40 轮那一段的开头不同）
K2 = "**第二次复查（review-r41a，在 df62f178 上；结论文件的修改时间是 07:51）。** "
RV2 = (K2 + "不阻塞通过，阻塞 0 条、不阻塞 2 条（全文和任务书入 m32 的 reviews/recheck41-2.md、recheck41-2-prompt.md）。"
       "它核过：上次的 4 条都改对了（在拷贝里重跑 clone_source_test.py 是 39 passed、7 subtests，守卫 37 passed，合起来正是 76、7；README 不再引入库的文件，docs-r41c.py 只删了重复的那一行，c 严跑的输出不变；PR 正文上次指的两处已改）；"
       "verify-r41.sh 在 df62f178 的干净克隆上 PASS，八步的输出和作者的逐字节相同；用垫片试「同一个输出目录用第二次、mk31 失败」现在报 FAIL、退出码 1（新目录加垫片 FAIL，沿用目录不加垫片 PASS，拦住某一步的干跑 FAIL）；"
       "H-234、H-235 各栏属实，幻觉日志 235 行、分类加起来 235；work/LOG.md 新加的两段事实对，前 3100 行和 cd8975ed 逐字节相同，第 40 轮自己的那一段没被改；m31 重出干跑和 --write 都逐字节一样（136 行、50 个文件），reviews/ 两份和原件逐字节相同；PLAN 那一行和更新说明两条属实；守卫 37 passed；七个证据目录 sha256sum -c 都是 rc=0。"
       "2 条不阻塞：(1) PR 正文里 df62f178 那一行和那一条核对排在 cd8975ed 前面，两处指不清——填复查结果的时候改正；(2) 入库的 build-41.sh 第 61 行行尾两句注释叠在一起（不影响执行）——第 42 轮第一笔改正。"
       "它没核的：全量、model_check、清单没有重跑；build-41.sh 整个脚本没有重跑（只单独试了 put()）；H-234、H-235「为什么」那一栏是作者自己的解释，只能核到和别处不矛盾。")
even_bold(RV2, "RV2")
if any(l.startswith(K2) for l in log.split(NL)):
    log = reline(log, K2, RV2, "LOG 第 41 轮 第二次复查")
else:
    assert log.rstrip(NL).endswith(line_with(log, KC5))
    log = add_paras(log, [RV2], "LOG 第 41 轮 第二次复查一段")
check_cited(line_with(log, "**第二次复查（review-r41a，在 df62f178 上"), "m32", {"recheck41-2.md", "recheck41-2-prompt.md"}, "第二次复查引的文件")
KM = "**合并（PR #75；作者）。** "
MER = (KM + "合并提交 f00298eb（提交时刻和 gh 记的 mergedAt 都是 07:53:10；父提交 51523a64 和 df62f178；树和 df62f178 的相同）。合并之前核过：头是 df62f178，MERGEABLE、CLEAN。"
       "合并之后在它的干净检出上回测（证据 m32）：" + PT + "（退出码 0）；model_check pass=15 fail=0；三个文档守卫 37 passed；入库的 verify-r41.sh PASS（八步，m31 逐字节重出 136 行、50 个文件）；m1、m26 到 m31 七个证据目录 sha256sum -c 都是 rc=0（07:54 起跑，07:58 收）。"
       "入库的验收清单、20 单元、演示没有重跑：scripts/、app/ 相对 51523a64 一个字节没动。主工作区仍停在 1f3f874c：另一个会话的暂存区里还是那 10 个文件，ff-main.py 按规矩停着。"
       "运行目录归档：收尾时把 /tmp/r39-run、/tmp/r41-run 打包到 ~/bot-run-archive/2026-12-12-pr75/（r39-run.tar.gz 56M、r41-run.tar.gz 88K，带 SHA256SUMS 和 HEAD.txt）。")
even_bold(MER, "MER")
if any(l.startswith(KM) for l in log.split(NL)):
    log = reline(log, KM, MER, "LOG 第 41 轮 合并一段")
else:
    assert log.rstrip(NL).endswith(line_with(log, K2))
    log = add_paras(log, [MER], "LOG 第 41 轮 合并一段")
SEC = "## 2026-12-12 第 42 轮：PR #75 的合并记录和合并后的回测（PR #76；证据 m32）"
P1 = ("**改掉的一处（第 41 轮第二次复查的不阻塞第 2 条）。** m31 的 patches/build-41.sh 第 61 行行尾两句注释叠着（旧的一句没删；只是注释，不影响执行）：源头改掉，m31 的 patches/build-41.sh 和 SHA256SUMS 重出。"
      "核对脚本要干净检出，所以单独一个提交（d4dee199）；m31 的 verify-r41.sh 在它的干净检出上 PASS（八步；五个文档逐字节相同；m31 逐字节重出 136 行、50 个文件）。")
P2 = ("**入库（作者）。** m32 收三样：PR #75 的合并记录（merge.txt，mk32.py 用 git 和 gh pr view 的输出生成）；合并后回测的输出（pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt、verify-r41.out、verify.stdout）；"
      "第 41 轮第二次复查的结论和任务书（reviews/）。数都从输出文件和 git 里读；入库脚本给 reviews/ 的每个文件记 sha256 前 16 位。")
P3 = "**只读审查（review-r42a）。** 还没有请；请了之后补在这里。"
log = add_section(log, SEC, [P1, P2, P3], "LOG 新开第 42 轮一节")
out[LP] = log

# ---------------- PLAN
plan = out[PP]
KF = "- [ ] 主工作区快进到 "
plan = reline(plan, KF, fix(line_at(SA, PP, KF), [
    ("- [ ] 主工作区快进到 " + T("51523a64") + "（PR #74 合并之后，之前的目标是 " + T("c9c39f0e"),
     "- [ ] 主工作区快进到 " + T("f00298eb") + "（PR #75 合并之后，之前的目标是 " + T("51523a64"))], "PLAN 快进目标"), "PLAN 快进目标")
N41 = ("- [x] 第 41 轮：PR #74 的合并记录、合并后的回测和第 40 轮验收清单留下的 20 张界面截图入库（证据 m31）；m30 的 docs-r40f.py 的用法行改正；"
       "只读审查通过（0 条阻塞、6 条不阻塞），第一次复查不阻塞通过（4 条不阻塞），第二次复查不阻塞通过（2 条不阻塞：PR 正文的排法已改正，入库脚本里一行注释在第 42 轮第一笔改正）；"
       "PR #75 合并提交 f00298eb，合并后回测全量 470 passed、model_check 15/0、文档守卫 37 passed、入库的核对脚本 PASS（证据 m32）。")
if any(l.startswith("- [ ] 第 41 轮（进行中）：") for l in plan.split(NL)):
    plan = reline(plan, "- [ ] 第 41 轮（进行中）：", N41, "PLAN 第 41 轮一行")
else:
    plan = reline(plan, "- [x] 第 41 轮：", N41, "PLAN 第 41 轮一行")
KA = "- [ ] 运行目录归档："
NA = ("- [x] 运行目录归档（第 41 轮收尾打了第一份）：入库的文档脚本重放时要读的原件只在 /tmp/r39-run、/tmp/r41-run 下，机器重启就没了。"
      "第 41 轮起每轮收尾打包一份到 ~/bot-run-archive/（第一份在 2026-12-12-pr75/：r39-run.tar.gz 56M、r41-run.tar.gz 88K，带 SHA256SUMS 和 HEAD.txt）。")
if any(l.startswith(KA) for l in plan.split(NL)):
    plan = reline(plan, KA, NA, "PLAN 运行目录归档一行")
else:
    plan = reline(plan, "- [x] 运行目录归档（第 41 轮收尾打了第一份）：", NA, "PLAN 运行目录归档一行")
NB = "- [ ] 运行目录要不要常驻家目录（现在每轮收尾打包一次；重放旧提交的核对脚本要从包里取）：下一轮定。归我们。"
plan = insert_after(plan, "- [x] 运行目录归档（第 41 轮收尾打了第一份）：", [NB], "PLAN 常驻家目录一问")
N42 = "- [ ] 第 42 轮（进行中）：PR #75 的合并记录、合并后的回测（证据 m32）；m31 的 build-41.sh 一行注释改正（d4dee199）；只读审查：还没有请，请了之后补在这里。"
if any(l.startswith("- [ ] 第 42 轮（进行中）：") for l in plan.split(NL)):
    plan = reline(plan, "- [ ] 第 42 轮（进行中）：", N42, "PLAN 第 42 轮一行")
else:
    plan = insert_after(plan, NB, [N42], "PLAN 第 42 轮一行")
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
K = "470 条全过（最后一次整遍跑过的是 "
acc = reline(acc, K, fix(line_at(SA, AP, K), [
    ("最后一次整遍跑过的是 " + T("51523a64") + "，见下", "最后一次整遍跑过的是 " + T("f00298eb") + "，见下"),
    ("整遍跑过的七次是：", "整遍跑过的八次是："),
    ("整遍跑过的八次是：" + T("51523a64") + "（PR #74 的合并提交",
     "整遍跑过的八次是：" + T("f00298eb") + "（PR #75 的合并提交，在它的干净检出上；树和 " + T("df62f178") + " 的相同）：470 passed, 11 subtests passed in 218.90s (0:03:38)（" + T("work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/pytest.txt") + "）；" + T("51523a64") + "（PR #74 的合并提交")],
    "ACCEPTANCE pytest 行"), "ACCEPTANCE pytest 行")
ROW = "| " + T("m32-post-merge-75-2026-12-12") + " | PR #75 合并后的回测（在合并提交 f00298eb 的干净检出上；全量、model_check、三个文档守卫、m31 的核对脚本）；第 41 轮第二次复查的结论入 m32 | 0.4.7（repo f00298eb） |"
assert ROW.count("|") == 4, ROW.count("|")
acc = insert_after(acc, "| " + T("m31-post-merge-74-2026-12-12") + " |", [ROW], "ACCEPTANCE §4 加 m32 一行")
out[AP] = acc

# ---------------- 更新说明
rn = out[RP]
KR = "- **只读审查**（PR #75）：通过"
rn = reline(rn, KR, fix(line_at(SA, RP, KR), [("第五个提交处置；见 PR #75 正文。", "第五个提交处置；第二次复查（在 df62f178 上）不阻塞通过，阻塞 0 条、不阻塞 2 条（m32 的 " + T("reviews/recheck41-2.md") + "）：PR 正文的排法已改正，入库脚本里一行注释在第 42 轮第一笔改正。")], "更新说明 只读审查一条"), "更新说明 只读审查一条")
KN = "重放要读的原件只在 /tmp 下"
rn = reline(rn, KN, fix(line_at(SA, RP, KN), [("从这一轮起每轮收尾打包一份到家目录（PLAN 里记着）", "第 41 轮收尾的那一份在 ~/bot-run-archive/2026-12-12-pr75/（要不要让原件常驻家目录，下一轮定）")], "更新说明 没做的一条"), "更新说明 没做的一条")
MB = ("- **合并**：PR #75 的合并提交是 " + T("f00298eb") + "（2026-12-12 07:53；树和 " + T("df62f178") + " 的相同）；合并之后在它的干净检出上回测：全量 " + T("470 passed, 11 subtests passed in 218.90s (0:03:38)") + "、model_check pass=15 fail=0、三个文档守卫 37 passed、m31 入库的核对脚本 PASS、m1、m26 到 m31 七个证据目录 " + T("sha256sum -c") + " 都是 rc=0（" + T("work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/") + "）。"
      "入库的验收清单、20 单元、演示没有重跑（" + T("scripts/") + "、" + T("app/") + " 没动）。")
ls = rn.split(NL)
if any(l.startswith("- **合并**：PR #75 的合并提交是") for l in ls):
    note("已有", "更新说明 合并一条")
else:
    i = [k for k, l in enumerate(ls) if l.startswith("- **没做的**：K-083 还没修") and "bot-run-archive/2026-12-12-pr75" in l]
    assert len(i) == 1, i
    ls.insert(i[0], MB)
    note("新加", "更新说明 合并一条")
    rn = NL.join(ls)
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
