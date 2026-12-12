#!/usr/bin/env python3
"""第 41 轮的文档（PR #75 第五个提交）：复查（recheck41-1，在 cd8975ed 上）4 条不阻塞的处置；H-234、H-235。
要改的行从 SA（PR #75 第四个提交 cd8975ed）里取；m31 的文件要先重出；幂等。先跑 docs-r41a.py、docs-r41b.py、docs-r41c.py，最后跑这一个。
用法：docs-r41d.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "cd8975ed"       # 要改的行从它里面取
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
def m31(p): return io.open(R + "/" + M31 + p, encoding="utf-8").read()
DIRS["m31"] = M31
assert m31("reviews/recheck-1.md").count(NL) == 45 and m31("reviews/recheck-1.md").startswith("复查 PR #75 新进的两个提交 b76d0504、cd8975ed")
V = m31("patches/verify-r41.sh")
assert V.index(': > "$O/verify.out"') < V.index("step docs-r41a 严跑") and V.index('echo "mk31 重出：rc=$rc；$(tail -n 1 "$O/mk31.out")" > "$O/line.txt"') > 0   # 改正之后才写这两段
assert m31("patches/docs-r41c.py").count('assert ("用法：" + os.path.basename(__file__)) in __doc__') == 1
assert (chr(96) + "patches/build-docs.py") not in m31("README.md")     # 不再把它写成 patches/ 下的路径（复查引述旧写法的那句不算）
for p in (LP, HP, PP, RP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
KR2 = "**复查（review-r41a，在 cd8975ed 上）。** "
RVC = (KR2 + "不阻塞通过，阻塞 0 条、不阻塞 4 条（全文和任务书入 m31 的 reviews/recheck-1.md、recheck41-1-prompt.md）。"
       "它核过：上次的 6 条都改对了（合并时刻：提交时刻 06:17:33，gh 的 mergedAt 06:17:34，差 1 秒，LOG、README、merge.txt、PR 正文一致）；H-233 各栏属实，幻觉日志主表 233 行、分类加起来 233；"
       "verify-r41.sh 在 cd8975ed 的干净克隆上 PASS，输出和作者的逐字节相同；b76d0504 那一版确实 FAIL（a 干跑 AssertionError，和 postmerge75-b.out 是同一条）；"
       "build-41.sh 的 put()「HEAD 里有、源文件不一样」会拒，五个文档先退回 51523a64 再重放之后和提交里的逐字节相同，strict 开关认正文；m31 重出干跑和 --write 都逐字节一样（124 行、46 个文件）；reviews/ 两份和 keep/ 的原件逐字节相同，REV_SHA 对得上；三个文档守卫 37 passed，七个证据目录 sha256sum -c 都是 rc=0。"
       "4 条不阻塞：(1) 更新说明「重跑」那条的括注「clone 失败那 10 条加三个文档守卫」加不出 76——那一遍定向是 clone_source_test.py 整份 39 条加三个守卫 37 条，只有这一处不准；"
       "(2) m31 的 README 写了 patches/build-docs.py，库里没有这个文件（它放在 /tmp/r41-run，不入库）；连带 docs-r41c.py 的自查写了两遍（拼脚本的 --self-check 在已经有这句的头上又加一遍）；"
       "(3) verify-r41.sh 不清输出目录里上一遍的 verify.out，mk31 那一步只在整个文件里找那一行——同一个输出目录用第二次时，mk31 失败也会报 PASS（审查者用垫片造出来的；作者的两遍都用了新目录，记下的结果不受影响）；"
       "(4) PR 正文两处小不准：「见『核对』第一条」应是第三条；「LOG、README、更新说明都分开写」不属实（更新说明只写到分钟）。"
       "它没核的：全量、model_check、清单没有重跑；build-41.sh 整个脚本没有重跑（只单独试了 put()）；b76d0504 那一遍 mk31 步骤当时的 rc=0 没有重放——运行目录里的脚本已经换版，旧提交的核对脚本过了一个提交就不能原样重放（只对了那一笔的 README 行数和文件数）；"
       "上一轮没核的仍然没核（clean-install、demo 七张截图的原件已经不在；「其余都是 DS-Bot 自己的界面」没有对着 0.4.7 原版逐项核）。")
even_bold(RVC, "RVC")
KC4 = "**更正（第四个提交）。** "
if any(l.startswith(KR2) for l in log.split(NL)):
    log = reline(log, KR2, RVC, "LOG 第 41 轮 复查")
else:
    assert log.rstrip(NL).endswith(line_with(log, KC4))     # 这一节最后一段
    log = add_paras(log, [RVC], "LOG 第 41 轮 复查一段")
check_cited(line_with(log, "**复查（review-r41a，在 cd8975ed 上"), "m31", {"recheck-1.md", "recheck41-1-prompt.md"}, "这一页的复查引的文件")
KD2 = "**处置（第五个提交）。** 4 条都改掉"      # 第 40 轮也有一个「处置（第五个提交）」段，键带上正文的开头
DIS2 = (KD2 + "：(1) 更新说明的括注改成「clone_source_test.py 整份 39 条加三个文档守卫 37 条」——记成 H-234（事实记错 41 到 42）。"
        "(2) README 里不再把它写成 patches/ 下的文件；拼脚本改成头上已经有那句自查就不再加，docs-r41c.py 里重复的那一行去掉（只动脚本，不动它写出来的文档）。"
        "(3) verify-r41.sh 一开始清空输出目录里的 verify.out，mk31 那一步直接看当遍的退出码和当遍那一行，不在整个文件里找——记成 H-235（判据写错 77 到 78）。"
        "(4) PR 正文那两处在填复查结果的时候改正。幻觉日志共 235。这个提交请了复查，结果记在 PR #75 正文里。")
even_bold(DIS2, "DIS2")
if any(l.startswith(KD2) for l in log.split(NL)):
    log = reline(log, KD2, DIS2, "LOG 第 41 轮 处置（第五个提交）")
else:
    assert log.rstrip(NL).endswith(line_with(log, KR2))
    log = add_paras(log, [DIS2], "LOG 第 41 轮 处置（第五个提交）一段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
H234 = ("| H-234 | 第 41 轮第一笔的复查指出（review-r41a，在 cd8975ed 上） | 事实记错 | 更新说明「重跑」那条写「定向（clone 失败那 10 条加三个文档守卫）76 passed」——括注里的数加不出 76（10 + 37 = 47）；那一遍是 clone_source_test.py 整份 39 条加三个守卫 37 条 "
        "| 写括注时把「这一轮新加的 10 条」当成了「这一遍跑的测试」，没有回去看那一遍的命令（work/LOG.md 和 PR 正文写的都是对的） | 只读审查者：拿括注里的数去加 "
        "| 第五个提交：括注改成「clone_source_test.py 整份 39 条加三个文档守卫 37 条」 | work/LOG.md 第 41 轮「复查」「处置（第五个提交）」；m31 的 reviews/recheck-1.md |")
H235 = ("| H-235 | 第 41 轮第一笔的复查指出（review-r41a，在 cd8975ed 上） | 判据写错 | 入库的 verify-r41.sh 不清输出目录里上一遍的 verify.out（tee -a 往后接），mk31 那一步只在整个文件里找「rc=0」那一行——同一个输出目录用第二次时，mk31 失败也会报 PASS "
        "| 第四个提交改正顺序时只看了新目录上的一遍，没有试「沿用上一遍的输出目录」 | 只读审查者：用只拦 mk31.py 的垫片在沿用上一遍 PASS 留下的目录上跑，末尾退出码是 1 却报 PASS "
        "| 第五个提交：脚本一开始清空 verify.out，每一步只看当遍的退出码和当遍那一行；作者的两遍都用了新目录，记下的结果不受影响 | work/LOG.md 第 41 轮「复查」「处置（第五个提交）」；m31 的 reviews/recheck-1.md |")
for k, row in (("| H-234 |", H234), ("| H-235 |", H235)):
    assert row.count("|") == 9, row.count("|")
    if k not in hl:
        hl = insert_after(hl, "| H-" + str(int(k[4:7]) - 1) + " |", [row], k)
    else:
        hl = reline(hl, k, row, k)
hl = bump(hl, "事实记错", (41,), 42)
hl = bump(hl, "判据写错", (77,), 78)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("只读审查之后一条；", "只读审查之后一条，复查之后两条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 235, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
PK = "- [ ] 第 41 轮（进行中）："
plan = reline(plan, PK, fix(line_at(SA, PP, PK), [("第二个提交处置；它的复查结果记在 PR #75 正文里。", "第二个提交处置；复查（recheck41-1，在 cd8975ed 上）不阻塞通过，阻塞 0 条、不阻塞 4 条，第五个提交处置；再一次的复查结果记在 PR #75 正文里。")], "PLAN 第 41 轮一行"), "PLAN 第 41 轮一行")
out[PP] = plan

# ---------------- 更新说明
rn = out[RP]
K1 = "- **重跑**：在 " + chr(96) + "51523a64" + chr(96) + " 的干净检出上全量"
rn = reline(rn, K1, fix(line_at(SA, RP, K1), [("定向（clone 失败那 10 条加三个文档守卫）", "定向（clone_source_test.py 整份 39 条加三个文档守卫 37 条）")], "更新说明 重跑一条的括注"), "更新说明 重跑一条的括注")
K2 = "- **只读审查**（PR #75）：通过"
rn = reline(rn, K2, fix(line_at(SA, RP, K2), [("第二个提交处置；它的复查见 PR #75 正文。", "第二个提交处置；复查（在 cd8975ed 上）不阻塞通过，阻塞 0 条、不阻塞 4 条，第五个提交处置；见 PR #75 正文。")], "更新说明 只读审查一条"), "更新说明 只读审查一条")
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
