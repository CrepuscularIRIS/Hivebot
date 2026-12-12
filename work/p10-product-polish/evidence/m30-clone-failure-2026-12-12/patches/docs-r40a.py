#!/usr/bin/env python3
"""第 40 轮的文档（第一笔，PR #74）：收第 39 轮的尾、K-085 修掉、K-084 钉住。
要改的行从 SA（PR #73 的合并提交）里取；每一处换行都是幂等的（已是改完的样子就记「已有」），带上 --strict-first 时第一遍不许出现「已有」。
用法：docs-r40a.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "c9c39f0e"       # PR #73 的合并提交；要改的行从它里面取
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
AP = "docs/product/ACCEPTANCE.md"
PP = "work/p10-product-polish/PLAN.md"
RP = "docs-public/RELEASE-NOTES.md"
KP = "docs/product/KNOWN-ISSUES.md"
for p in (LP, HP, AP, PP, RP, KP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
K15E = "**处置（日志提交的第二个提交）。**"
N15E = fix(line_at(SA, LP, K15E), [("处置之后的这个提交还没有请复核；主工作区还没有快进。",
                                    "处置之后的这个提交（3f4d5fab）请了复查，通过（记在第 40 轮）；主工作区还没有快进。")], "LOG 第 39 轮 处置那一段的末句")
log = reline(log, K15E, N15E, "LOG 第 39 轮 处置（日志提交的第二个提交）的末句")
T40 = "## 2026-12-12 第 40 轮：收第 39 轮的尾；修掉 K-085（clone 失败时 git 报错里的令牌）；钉住 K-084（PLAN 和更新说明真的被查）（PR #74；证据 m30）"
N40A = ("**收第 39 轮的尾（复查、PR #73 合并；作者）。** 日志提交第二个提交（3f4d5fab）的复查（review-r39c；只核那 1 条阻塞、1 条不阻塞的处置和这一笔自己新写的行；结论文件的修改时间是 04:28）："
        "通过，阻塞 0 条、记录不阻塞 1 条（全文和任务书入 m30 的 reviews/recheck-2.md、recheck2-prompt.md）。上一轮那两条都落地。"
        "它重算过的都对得上：三段里引的复核文件都在、目录也对；幻觉日志 223 条、分类合计 223；m29 的 README 文件表和目录对得上；三个文档守卫 36 passed；四个目录的 SHA256SUMS 都列全。"
        "不阻塞的那一条：上一轮新加的自查只核文件名，不核段落里写的「m28 的」「m29 的」（它的探针：把「复查」那段里「m28 的」改成「m29 的」，自查没响）。"
        "处置：入库的旧脚本不改；这一轮写文档的脚本（m30 的 patches/docs-r40a.py）对自己新写的段落同时核文件名和目录。"
        "PR #73 合并（合并提交 c9c39f0e，04:28:01）；它的树和 3f4d5fab 相同，合并后的核对是文档守卫 36 passed、四个目录的 SHA256SUMS 核过（记在 PR 正文里）。"
        "主工作区仍停在 1f3f874c：另一个会话的暂存区里还是那 10 个文件，ff-main.py 按规矩停着。")
N40B = ("**K-085 修掉（作者；先红后绿在 m30 的 tdd/）。** 判据脚本以前挡令牌靠的是「地址长什么样」（" + T("clone_kind") + "）：地址本身可以写的那几种，clone 失败时 git 的报错照收。"
        "没有防护的是这一种：服务器把不带令牌的地址重定向到带令牌的地址之后又失败，git 的报错里带着重定向后的地址（「redirect:」那一行）。"
        "改法：clone 失败时先问 " + T("scripts/lib/clone-source.sh") + " 新加的 " + T("clone_stderr_safe") + "——报错里同一串非空白字符里 :// 后面有 @（用户名或令牌）、或者有 ? 或 #（查询串、片段）的返回 1，读不到报错文件也返回 1；"
        "返回 1 的不收报错，改收一句（" + T("clone_failed_note") + "）。干净安装实走（" + T("ac1-walk.sh") + "）和演示（" + T("scripts/demo/demo-run.sh") + "）两份脚本都接上；" + T("ac1-lib.sh") + " 取库时三个函数都要认。"
        "测试：" + T("clone_source_test.py") + " 从 29 条到 38 条，新加的 9 条对着没改的代码全红（red-20.txt：库函数不存在、两份脚本不问），改完 38 passed、7 subtests（green-20.txt）。"
        "报错文本用的是第 39 轮 K-079 实测留下的 git 原样输出（m28 的 k079/http-redirect/stderr.txt 等），「服务器重定向到带令牌的地址」这一种在测试里是真的 git 报错；仓库不存在、口令不对两种报错照样收。"
        "路径段里带令牌的地址看不出来，没有防护（KNOWN-ISSUES 的 K-085 留档里写明）。m1-clean-install 那一页的 SHA256SUMS 跟着重生成（它的两份脚本改了）。")
N40C = ("**K-084 钉住（作者；m30 的 tdd/mut-20.txt）。** 文档守卫的范围测试以前只钉住「PLAN 和更新说明在名单里」，没钉住「它们真的被查」。"
        "现在 " + T("product_docs_tables_test.py") + " 多一条 test_a_broken_table_in_the_plan_or_the_release_notes_is_really_reported：读这两个文件的时候（只在读取时换，不动仓库里的文件）各塞一张坏表，"
        "problems_in_scope() 必须报出这两个文件；另外钉住真正查表的那一条用的就是 problems_in_scope()。"
        "在一份拷贝里做的变异：让那条只查 docs/product，或者让 problems() 对这两个文件不读表，这条守卫都红；还原之后过。三个文档守卫 37 passed（guard-21.txt）。")
N40D = ("**又出的错（写这一轮的脚本时；提交之前自己查出来改掉的）。** 写 K-084 的变异驱动（m30 的 patches/mut-20.sh）时，给改文件的两段传了多余的参数，脚本按第二个参数取文件名、取到的是标签，"
        "两段都抛 FileNotFoundError，文件没有改，驱动却照样各打一行「1 passed」——读起来像变异没有存活。是读回显里的 Traceback 发现的；改掉之后重跑，两个变异都红。"
        "驱动加了一道确认：改完之后找变异的那一行，找不到就退出 1、不打结果。记成 H-224。")
for para, what in ((N15E, "N15E"), (N40A, "N40A"), (N40B, "N40B"), (N40C, "N40C"), (N40D, "N40D")):
    even_bold(para, what)
check_cited(N40A, "m30", {"recheck-2.md", "recheck2-prompt.md"}, "N40A")
fresh = T40 not in log
if fresh:
    log = add_paras(log, [T40, N40A, N40B, N40C, N40D], "LOG 第 40 轮小节（标题加四段）")
for key, final, what in ((T40, T40, "LOG 第 40 轮 标题"), ("**收第 39 轮的尾（复查、PR #73 合并；作者）。**", N40A, "LOG 第 40 轮 收第 39 轮的尾"),
                         ("**K-085 修掉（作者；", N40B, "LOG 第 40 轮 K-085 修掉"), ("**K-084 钉住（作者；", N40C, "LOG 第 40 轮 K-084 钉住"),
                         ("**又出的错（写这一轮的脚本时；", N40D, "LOG 第 40 轮 又出的错")):
    if not fresh:
        log = reline(log, key, final, what)
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
H224 = ("| H-224 | 第 40 轮写 K-084 的变异驱动时自己发现（作者） | 判据写错 | /tmp/r39-run/mut-20.sh（入库在 m30 的 patches/）里给改文件的两段传了多余的参数，脚本按第二个参数取文件名、取到的是标签；"
        "两段都抛 FileNotFoundError，文件没有改，驱动却照样各打一行「1 passed」 "
        "| 变异的驱动只打印测试的结果，没有确认变异真的改进去了；回显里的 Traceback 和「1 passed」隔了两行，一眼看去像正常 "
        "| 作者：读回显里的 Traceback 发现；改掉取参数的位置之后重跑，两个变异都红 "
        "| 驱动加一道确认：改完之后找变异的那一行，找不到就退出 1、不打结果 "
        "| work/LOG.md 第 40 轮「又出的错」；" + T(M30 + "tdd/mut-20.txt") + " |")
assert H224.count("|") == 9, H224.count("|")
if "| H-224 |" not in hl:
    hl = insert_after(hl, "| H-223 |", [H224], "H-224")
else:
    hl = reline(hl, "| H-224 |", H224, "H-224")
hl = bump(hl, "判据写错", (76,), 77)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("写第 39 轮的日志提交时两条；", "写第 39 轮的日志提交时两条，写第 40 轮的变异驱动时一条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 224, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- ACCEPTANCE
ac = out[AP]
PYROW = "| " + T("python3 -m pytest -q scripts/tests")
ac = swap(ac, AP, PYROW, fix(line_at(SA, AP, PYROW), [
    ("459 条全过（收集到的条数。按时间从近到远", "469 条全过（收集到的条数；第 40 轮多了 10 条：clone 失败时报错里的令牌 9 条、PLAN 和更新说明真的被查 1 条。按时间从近到远"),
    (T("clone_source_test.py") + " 29 条", T("clone_source_test.py") + " 38 条"),
    ("；这些之后在 " + T("ed3b560e") + " 上跟着全量整遍跑过，见本格开头）",
     "；第 40 轮又多 1 条（PLAN 和更新说明真的被查，K-084），和 " + T("clone_source_test.py") + " 多的 9 条一起在三个文档守卫里跑过（37 passed，" + T(M30 + "tdd/guard-21.txt") +
     "）；这些之后在 " + T("ed3b560e") + " 上跟着全量整遍跑过，见本格开头）"),
], "ACCEPTANCE pytest 行"), "ACCEPTANCE pytest 行（第 40 轮多了 10 条）")
out[AP] = ac

# ---------------- KNOWN-ISSUES
ki = out[KP]
ki = swap(ki, KP, "更新到 2026-12-12（第 37 轮", fix(line_at(SA, KP, "更新到 2026-12-12（第 37 轮"), [
    ("（第 37 轮、第 38 轮、第 39 轮；", "（第 37 轮、第 38 轮、第 39 轮、第 40 轮；"),
    ("第一次复核之后新增 K-085），", "第一次复核之后新增 K-085；第 40 轮修掉 K-085、钉住 K-084，两条挪到第三节留档），"),
], "KNOWN-ISSUES 抬头"), "KNOWN-ISSUES 抬头（第 40 轮）")
ki = drop_line(ki, "| K-084 |", "KNOWN-ISSUES 第一节去掉 K-084")
ki = drop_line(ki, "| K-085 |", "KNOWN-ISSUES 第一节去掉 K-085")
KI084 = ("| K-084 | 文档守卫（" + T("scripts/tests/product_docs_tables_test.py") + "）的范围测试只钉住「PLAN 和更新说明在名单里」，没钉住「它们真的被查」："
         "让真正查表的那条测试跳过 docs/product 以外的文档，或让 problems() 对这两个文件不读表，其余照样全过（第 38 轮第六次复核指出） "
         "| 第 40 轮（PR #74）：多一条测试——读这两个文件的时候各塞一张坏表，查一遍必须报出来，并钉住真正查表的那一条用的就是这一份范围；"
         "两种改法在拷贝里试过，都红（" + T(M30 + "tdd/mut-20.txt") + "） |")
KI085 = ("| K-085 | 判据脚本挡令牌靠的是「地址长什么样」（" + T("scripts/lib/clone-source.sh") + " 的 " + T("clone_kind") + "）：地址本身带着用户名、令牌、查询串或片段的，clone 失败时不收 git 的报错；"
         "地址本身不带令牌、服务器把它重定向到带令牌的地址之后又失败的，git 的报错里带着重定向后的地址，以前会原样收进走查或演示的 " + T("00-clone.txt") +
         "（第 39 轮第一次复核提出候选，第二次复核对着代码核过，只剩这一种没有防护） "
         "| 第 40 轮（PR #74）：clone 失败时先问 " + T("clone_stderr_safe") + "——报错里同一串非空白字符里 :// 后面有 @、? 或 # 的不收，改收一句；"
         "走查和演示两份脚本都接上，先红后绿用的报错是 K-079 留下的原样输出（" + T(M30 + "tdd/") + "）。路径段里带令牌的地址看不出来，没有防护 |")
assert KI084.count("|") == 4 and KI085.count("|") == 4, (KI084.count("|"), KI085.count("|"))
ki = insert_after(ki, "| K-079 |", [KI084, KI085], "KNOWN-ISSUES 第三节加 K-084、K-085")
out[KP] = ki

# ---------------- PLAN
pl = out[PP]
pl = swap(pl, PP, "- [ ] 主工作区快进到 " + T("ed3b560e"),
          "- [ ] 主工作区快进到 " + T("c9c39f0e") + "（PR #73 合并之后；写这一行的时候另一个会话的暂存区里还有 10 个文件，ff-main.py 按规矩停着，不动它们）。归我们。",
          "PLAN 主工作区快进那一条")
pl = swap(pl, PP, "- [ ] K-083、K-084、K-085 记着没修。归我们。", NL.join([
    "- [ ] K-083 记着没修（goto_team 的测试还有两处没钉住：找钮时不看可见、找标题只看 h1；假探针的计数文件不看 TMPDIR；设置窗重新开在 Team 页上且成员正好叫 Team 的那一种没有试）。归我们。",
    "- [x] K-085（第 38 轮记，第 40 轮修掉，PR #74）：clone 失败时，git 的报错先过 " + T("scripts/lib/clone-source.sh") + " 新加的 " + T("clone_stderr_safe") +
    "——报错里同一串非空白字符里 :// 后面有 @、? 或 # 的不收，改收一句；地址本来可以写的那一支也要问。走查和演示两份脚本都接上，ac1-lib.sh 取库时三个函数都要认。"
    "先红后绿（" + T(M30 + "tdd/") + "：red-20 9 failed、green-20 38 passed）；用的报错是 K-079 留下的原样输出。路径段里带令牌的地址看不出来，没有防护。",
    "- [x] K-084（第 38 轮记，第 40 轮钉住，PR #74）：文档守卫多一条——读 PLAN 和更新说明的时候各塞一张坏表，查一遍必须报出来，并钉住真正查表的那一条用的就是这一份范围；"
    "让那条只查 docs/product、或者让 problems() 对这两个文件不读表，都红（" + T(M30 + "tdd/mut-20.txt") + "）。",
    "- [x] 第 39 轮日志提交的收尾：第二个提交（3f4d5fab）的复查通过（阻塞 0 条、不阻塞 1 条）；PR #73 合并（合并提交 " + T("c9c39f0e") + "）。",
    "- [ ] 第 40 轮（进行中）：这一笔的全量、清单的结果和只读审查，记在这一轮的收尾那一笔里。",
]), "PLAN 第 40 轮的几条")
out[PP] = pl

# ---------------- RELEASE-NOTES
rn = out[RP]
RT = "## 2026-12-12 · clone 失败时 git 报错里的令牌不再进输出（K-085）；文档守卫钉住「PLAN 和更新说明真的被查」（K-084）"
RNSEC = NL.join([
    RT, "",
    "- **对你的影响**：装了 SuperAgent 增强包的用户看不到变化：产品代码、安装器、教程都没动，动的是我们自己的判据脚本和测试。只有一种情况的结果变了——判据脚本 clone 仓库失败时，"
    "如果 git 的报错里出现了带着用户名、令牌、查询串或片段的地址（服务器把地址重定向过去的），这一句报错不再原样写进 " + T("00-clone.txt") + "，改收一句「它的报错不收」。"
    "普通的失败（仓库不存在、口令不对）照旧收 git 的报错，排错不受影响。",
    "- **改了什么**：" + T("scripts/lib/clone-source.sh") + " 多一个函数 " + T("clone_stderr_safe") + "；干净安装实走（" + T("ac1-walk.sh") + "）和演示（" + T("scripts/demo/demo-run.sh") +
    "）clone 失败时先问它；" + T("ac1-lib.sh") + " 取库时三个函数都要认。" + T("scripts/tests/clone_source_test.py") + " 从 29 条到 38 条，新加的用的是第 39 轮 K-079 实测留下的 git 原样报错。" +
    T("scripts/tests/product_docs_tables_test.py") + " 多 1 条（K-084）。",
    "- **重跑**：这一笔的全量、清单还没有跑；跑过之后的结果记在 PR 正文和这一轮的收尾那一笔里。先红后绿和变异在 " + T(M30 + "tdd/") + "。",
    "- **证据**：" + T(M30) + "（先红后绿、变异、只读审查的结论；全量和清单的输出在收尾那一笔里加进来）。",
    "- **作者的更正**：写变异驱动时出的一处错记成 H-224，现在共 224 条。",
    "- **只读审查**：还没有请。",
    "- **没做的**：K-083 还没修；路径段里带令牌的地址看不出来（KNOWN-ISSUES 的 K-085 留档里写明）；主工作区还没有快进；PR #29（Windows 11 真机实测的交付）要不要并主线，等用户答复。",
])
even_bold(RNSEC, "更新说明")
if RT not in rn:
    assert rn.startswith("## 2026-12-12 · 第 38 轮的日志和证据入库")
    rn = RNSEC + NL + NL + rn
    note("新加", "更新说明最上面新一节（第 40 轮）")
else:
    old = rn[rn.index(RT):rn.index("## 2026-12-12 · 第 38 轮的日志和证据入库")]
    if old != RNSEC + NL + NL:
        rn = rn.replace(old, RNSEC + NL + NL)
        note("已改", "更新说明最上面那一节（第 40 轮）")
    else:
        note("已有", "更新说明最上面那一节（第 40 轮）")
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
