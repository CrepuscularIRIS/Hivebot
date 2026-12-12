#!/usr/bin/env python3
"""第 39 轮日志提交：第五笔的复查之后、PR #72 合并之后改文档。用法：docs-r39f.py <仓库> [--write] [--strict-first]
接在 docs-r39a.py 到 docs-r39e.py 后面跑；要改的行从 ed3b560e（PR #72 的合并提交）里取，不手抄旧文本。数从 m29 的输出和 git 里读。
改的地方：
  work/LOG.md：第 39 轮小节后面加「复查」「PR #72 合并和合并后的回测」「又出的错」三段。
  幻觉日志：加 H-222；版本行的枚举加一条；分类「工具误用」77 → 78。
  ACCEPTANCE：pytest 那一格的开头加上合并提交上的那一遍；§4 证据目录索引加 m29 一行。
  PLAN：「第 39 轮的收尾」勾上并写明读数；后面加一条「主工作区快进」（没做）。
  更新说明：最上面一节的标题、「重跑」「证据」「作者的更正」「没做的」四行。
KNOWN-ISSUES 不用改（抬头的日期已经是 2026-12-12）。一共写五个文件。
不带 --write 只报会不会动；每个文件出口打印「内容变了／没变」。"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
M28 = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/"
TICK_M28 = BT + M28 + BT
MERGE = "1f3f874c"
S8 = "ed3b560e"       # PR #72 的合并提交（树同 c68f9fb5）；要改的行从它里面取
EDITS, out = [], {}
def rd(p): return io.open(R + "/" + p, encoding="utf-8").read()
def at(rev, p): return subprocess.check_output(["git", "-C", R, "show", rev + ":" + p]).decode("utf-8")
def line_at(rev, p, key):
    ls = [l for l in at(rev, p).split(NL) if key in l]
    assert len(ls) == 1, (rev, p, key, len(ls))
    return ls[0]
def note(status, what):
    EDITS.append((status, what))
    if STRICT:
        assert status != "已有", ("第一遍就已是改完的样子：这一处没有真的改到，去看原文", what)
def fwd(s, pairs, what, path):
    for rev in (S8,):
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
def cut(s, start, end, what):
    assert s.count(start) == 1, (what, "起", s.count(start), start[:20])
    a = s.index(start)
    assert s.count(end) == 1, (what, "止", s.count(end), end[:20])
    b = s.index(end, a)
    assert b > a, (what, "止在起的前面")
    return s[a:b + len(end)]
def swap(s, path, key, final, what):
    return fwd(s, [(line_at(S8, path, key), final)], what, path)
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
def even_bold(text, what):
    for l in text.split(NL):
        assert l.count("**") % 2 == 0, (what, "加粗记号不成对", l[:40], l[-40:])



# ---------------- 数（从 m29 的输出和 git 里读）
M29 = "work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/"
PY, MC, GD = rd(M29 + "pytest.txt"), rd(M29 + "model-check.txt"), rd(M29 + "doc-guards.txt")
m = re.search(r"(\d+) passed, (\d+) subtests passed in ([0-9.]+)s \(([0-9:]+)\)", PY)
assert m and PY.rstrip(NL).endswith("pytest rc=0") and PY.startswith("# 合并提交 ed3b560e")
PYSUM = "%s passed, %s subtests passed in %ss (%s)" % m.groups()
assert re.search(r"^pass=(\d+) fail=(\d+)$", MC, re.M).groups() == ("15", "0") and MC.rstrip(NL).endswith("model_check rc=0")
g = re.search(r"(\d+) passed in", GD)
assert g and GD.rstrip(NL).endswith("guards rc=0")
assert len(at("ed3b560e", "work/LOG.md").split(NL)) > 3000       # 被取的那个提交带着第 39 轮的小节

# ---------------- work/LOG.md
LP = "work/LOG.md"
H39 = "## 2026-12-12 第 39 轮："
def line_with(s, key):
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (key, len(ls))
    return ls[0]
def steps(s, line0, line1, line2, what, path):
    # 同一行分两笔改：旧状态的样子（line0）→ 第一个提交的样子（line1）→ 第二个提交的样子（line2）。
    # 旧状态直接换成 line2；停在 line1 的换成 line2；已经是 line2 的算「已有」。
    assert at(S8, path).count(line0) == 1, (what, "旧提交里的那行不是正好一个")
    c0, c1, c2 = s.count(line0), s.count(line1), s.count(line2)
    if c0 == 1:
        note("已改", what)
        return s.replace(line0, line2)
    if c1 == 1:
        note("已改", what)
        return s.replace(line1, line2)
    assert c2 == 1, (what, c0, c1, c2)
    note("已有", what)
    return s
log = rd(LP)
assert line_with(log, H39) == line_at(S8, LP, H39)
K14A, K14B = "**第一次复核（review-r39a", "**处置（第三次提交）。**"
K14C, K14D = "**第二次复核（review-r39b", "**处置（第四次提交）。**"
K14E, K14F = "**第三次复核（review-r39c", "**处置（第五次提交）。**"
K15A, K15B, K15C = "**复查（review-r39c", "**PR #72 合并和合并后的回测（作者", "**又出的错（写第五笔和回测驱动时"
K15D, K15E = "**日志提交的只读审查（review-r39c", "**处置（日志提交的第二个提交）。**"
N15A = ("**复查（review-r39c，在 c68f9fb5 上；只核第三次复核 2 条阻塞、6 条不阻塞的处置和第五笔自己新写的行；结论文件的修改时间是 03:46）。** "
        "通过：阻塞 0 条、记录不阻塞 2 条（全文和任务书入 m28 的 reviews/recheck-1.md、recheck1-prompt.md）。"
        "上次 2 条阻塞都落地；6 条不阻塞 5 条落地，1 条（docs-r39d.py 开头说明那一句）是有意不改、改用记录，它认为说得通（那份脚本是产出 b85a11c3 的脚本，verify-r39.sh 靠原样重跑它来核对）。"
        "它重算过的：幻觉日志 221 条、分类合计 221；四处「没测的」都点了另外三处；m28 的 README 里 k079 那一行写的是行数；「另两行的短号也改成 8 位」只剩在引述旧错误的地方；ACCEPTANCE §4 那两行还是 7 位；"
        "三个文档守卫 36 passed；测试文件只改了头注释；5 个探针的结果都和新说法一致。"
        "两条不阻塞：m28 的 README 里 verify-r39.sh 还写着「核对四个文档脚本」（实际五个）；「两处小话」的括号里只列了一处。它没核的：verify-r39.sh、docs-r39e.py 干跑、mk28.py 干跑没有重跑；PR 正文没看。"
        "它另报机器上有一个卡住的 rev（作者那条自查命令里的，作者随手清掉了）。两条不阻塞在日志提交里处置，没有再请复核。")
N15B = ("**PR #72 合并和合并后的回测（作者，03:48–03:53）。** 合并前核对了 PR 的头（c68f9fb5a9af0e9fde5ea873397712e5acca2623）、复核用的检出也在同一个提交上且工作区干净，记在 PR 正文里；"
        "gh pr merge 72 --merge，03:48:13 合并，合并提交 ed3b560e（树和 c68f9fb5 相同）。回测没有像前两轮那样在主工作区跑：主工作区的暂存区里有另一个会话的 10 个文件（CLAUDE.md、work/LOG.md、PLAN.md、classroom/ 下 7 个），"
        "ff-main.py 按规矩停下（「主工作区的暂存区里有东西，停。」），作者没有动它们。于是全量、model_check、三个文档守卫都在合并提交的干净检出 /tmp/bot-wt/r39m 上跑（" + M29 + "）：全量 " + PYSUM + "；model_check pass=15 fail=0；文档守卫 36 passed。"
        "scripts/lib、scripts/demo、app 相对 1f3f874c 的改动为空，入库的验收清单、20 单元、演示没有重跑（演示 3 遍在合并前的 1f3f874c 的干净检出上跑过，m28）。"
        "主工作区这时还停在 1f3f874c，等那个会话的暂存区清了再快进。")
N15C = ("**又出的错（写第五笔和回测驱动时；都是脚本自己的断言或读输出时当场查出来的）。** H-222：(1) docs-r39e.py 第一版取错了一段的键（把「K-079 实测」那一段当成「处置（第三次提交）」）、把一句循环写成了字符串拼列表，两处都是脚本自己的断言拦下的；"
        "(2) 给 PR 正文打补丁时有一个旧串抄错（守卫那条的原文），断言拦下；(3) 回测驱动 post-merge72b.sh 的最后一行引号写坏，三项检查都跑完、各自的 rc 行都是 0，脚本自己却以 2 退出，最后一行「检出是否干净」没有打出来（作者事后手动核过是 0 行）。")
N15D = ("**日志提交的只读审查（review-r39c，在 2fcea2a2 上；只审日志提交这一个提交；结论文件的修改时间是 04:12）。** "
        "不通过：阻塞合并 1 条、记录不阻塞 1 条（全文和任务书入 m29 的 reviews/review-4.md、review4-prompt.md）。"
        "它重算过的都对得上：范围（23 个文件全在文档、证据下，scripts、app、README 的改动为空）；三个文档守卫 36 passed；PR #72 是 5 个提交、头 c68f9fb5、03:48:13 合并、合并提交的树和它相同；m29 三份输出的读数和各份文档一致；"
        "主工作区的头和暂存区；回测检出干净；驱动的毛病和 H-222 说的一致；scripts/lib、scripts/demo、app 相对 1f3f874c 没有改动；四个目录的 SHA256SUMS 都列全；幻觉日志 222 条；上一轮复查的两条不阻塞都落地。"
        "阻塞的一条：上一段写「全文和任务书入 m28 的 reviews/review-1.md」，那是第一次复核的结论，复查的结论是 reviews/recheck-1.md（和第一次复核必改 1 是同一类：文件名写错）。"
        "不阻塞的一条：docs-r39f.py、verify-r39.sh 在 m28、m29 的 patches/ 下各存一份，是重复的。它没核的：verify-r39.sh、docs-r39f.py、mk28.py、mk29.py 的干跑没有重跑，全量没有重跑。")
N15E = ("**处置（日志提交的第二个提交）。** 阻塞的那一条：那一个词改掉（recheck-1.md），脚本加一道自查——「复查」那一段里写的复核文件只能是 recheck-1.md 和 recheck1-prompt.md。"
        "不阻塞的那一条：m29 不再存 docs-r39f.py 和 verify-r39.sh（它用的就是 m28 那两份，README 里本来就写着），mk29.py 的清单相应去掉。幻觉日志新增 H-223（事实记错 34 到 35，共 223）。处置之后的这个提交还没有请复核；主工作区还没有快进。")
if K15A not in log:
    log = add_paras(log, [N15A, N15B, N15C, N15D, N15E], "LOG 第 39 轮小节后面复查、合并和回测、又出的错、日志提交的只读审查、处置五段")
else:
    if K15D not in log:
        log = add_paras(log, [N15D, N15E], "LOG 第 39 轮小节后面日志提交的只读审查、处置两段")
    for key, final, what in ((K15A, N15A, "LOG 第 39 轮 复查（改文件名）"), (K15B, N15B, "LOG 第 39 轮 PR #72 合并和合并后的回测"),
                             (K15C, N15C, "LOG 第 39 轮 又出的错"), (K15D, N15D, "LOG 第 39 轮 日志提交的只读审查"),
                             (K15E, N15E, "LOG 第 39 轮 处置（日志提交的第二个提交）")):
        log = reline(log, key, final, what)
N12 = [line_with(log, k) for k in ("**第十二次复核（review-r38f", "**处置（第十二次的 2 条不阻塞", "**又出的错（第十二次复核指出）。**", "**PR #71 合并和合并后的回测（作者")]
N13 = [line_with(log, k) for k in ("**演示 3 遍在合并后的主线上重跑（作者，", "**K-079 实测（作者，", "**又出的错（这一笔提交之前自己查出来改掉的", "**入库和文档（第二笔）。**")]
N14 = [line_with(log, k) for k in (K14A, K14B, K14C, K14D)]
N15 = [line_with(log, k) for k in (K14E, K14F)]
N16 = [line_with(log, k) for k in (K15A, K15B, K15C, K15D, K15E)]
# 新段落里「全文和任务书入」后面引的复核文件对着目录核，名字只能是那几个（H-219、H-223 都是文件名写错）
def cited(para):
    a = para.index("（全文和任务书入")
    a = para.index("reviews/", a) + len("reviews/")
    b = para.index("）。", a)
    return set(x.strip() for x in para[a:b].split("、"))
for para, want_names, m in ((line_with(log, K14E), {"review-3.md", "review3-prompt.md"}, M28), (N15A, {"recheck-1.md", "recheck1-prompt.md"}, M28),
                            (N15D, {"review-4.md", "review4-prompt.md"}, M29)):
    names = cited(para)
    assert names == want_names, ("新段落里引的复核文件不对", names, want_names)
    for n in names:
        assert os.path.isfile(R + "/" + m + "reviews/" + n), ("复核文件不在", m, n)
tail = log.rstrip(NL).split(NL)[-39:]   # 标题 + 十九段，每段前面一个空行
want = [H39 + line_at(S8, LP, H39)[len(H39):]]
for p in N12 + N13 + N14 + N15 + N16:
    want += ["", p]
assert tail == want, "LOG 最后应该是第 39 轮小节那一行标题加十九段（隔空行）"
for p in N16:
    even_bold(p, "LOG 新加的三段")
out[LP] = log

# ---------------- 幻觉日志
HP = "docs/product/AI-HALLUCINATION-LOG.md"
hl = rd(HP)
VK = "> **版本行**"
VL0 = line_at(S8, HP, VK)
VL1 = fix(VL0, [("第三次复核之后一条；", "第三次复核之后一条，写第 39 轮的日志提交时又一条；")], "版本行（第一个提交）")
VL2 = fix(VL1, [("写第 39 轮的日志提交时又一条；", "写第 39 轮的日志提交时两条；")], "版本行（第二个提交）")
hl = steps(hl, VL0, VL1, VL2, "幻觉日志版本行（枚举）", HP)
H222 = ("| H-222 | 第 39 轮写第五笔和回测驱动的时候 | 工具误用 | 三处小错，都是脚本自己的断言或读输出时当场查出来的，没有推上去："
        "(1) docs-r39e.py 第一版把一段的键取错（「K-079 实测」那一段当成了「处置（第三次提交）」）、把一句循环写成了字符串拼列表，末尾那段核对断言拦下；"
        "(2) 给 PR 正文打补丁时一个旧串抄错（守卫那条的原文），断言拦下；"
        "(3) 回测驱动 post-merge72b.sh 的最后一行引号写坏，三项检查都跑完、各自的 rc 行都是 0，脚本自己以 2 退出，最后一行「检出是否干净」没有打出来（作者事后手动核过是 0 行） "
        "| 段落的键凭印象写、没有先对着文件核；多行命令拼进一个 bash -c 时引号层层嵌套，没有先存成文件再跑（这个毛病第 38 轮记过） "
        "| 作者自己：脚本的断言、读输出 "
        "| (1)(2) 当场改掉；(3) 驱动按跑过的那份入库，毛病写进 m29 的 README，结果读三个输出文件各自的 rc 行。没有落成通用的工具：拼进 bash -c 的命令以后还是先存成文件再跑 "
        "| work/LOG.md 第 39 轮「又出的错（写第五笔和回测驱动时」 |")
assert H222.count("|") == 9, H222.count("|")
if "| H-222 |" not in hl:
    hl = insert_after(hl, "| H-221 |", [H222], "H-222")
else:
    hl = reline(hl, "| H-222 |", H222, "H-222")
def bump(label, haves, want_):
    global hl
    rs = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(rs) == 1, (label, len(rs))
    r = rs[0]
    for h in haves:
        if r.endswith("| %d |" % h):
            hl = hl.replace(r, r[:-len("| %d |" % h)] + "| %d |" % want_)
            note("已改", "幻觉日志分类「%s」%d → %d" % (label, h, want_))
            return
    assert r.endswith("| %d |" % want_), r[-12:]
    note("已有", "幻觉日志分类「%s」%d" % (label, want_))
H223 = ("| H-223 | 第 39 轮日志提交的只读审查指出（review-r39c，在 2fcea2a2 上） | 事实记错 | work/LOG.md 第 39 轮「复查」那一段写「全文和任务书入 m28 的 reviews/review-1.md、recheck1-prompt.md」，可 review-1.md 是第一次复核（review-r39a，在 8996cd52 上）的结论，复查的结论是 recheck-1.md；同一件事在 m28、m29 的 README、提交说明和 PR 正文里都写对了 "
        "| 写新段落时文件名凭手打，没有对着目录核；第一次复核必改 1 就是同一类（README 里写错文件名），那一回只在 mk28.py 里加了自查，没有落到写文档的脚本上 "
        "| 只读审查者：对着目录逐个核文件名 "
        "| 日志提交的第二个提交改掉那一个词；docs-r39f.py 加一道自查（新段落里「全文和任务书入」后面引的文件对着目录核，名字只能是那几个）。自查只钉这三段，不通用 "
        "| work/LOG.md 第 39 轮「日志提交的只读审查」「处置（日志提交的第二个提交）」 |")
assert H223.count("|") == 9, H223.count("|")
if "| H-223 |" not in hl:
    hl = insert_after(hl, "| H-222 |", [H223], "H-223")
else:
    hl = reline(hl, "| H-223 |", H223, "H-223")
bump("工具误用", (77,), 78)      # H-222
bump("事实记错", (34,), 35)      # H-223
rows = [l for l in hl.split(NL) if re.match("[|] H-[0-9]+ [|]", l)]
cats = 0
for label in ("误操作", "事实记错", "结论下早了", "判据写错", "工具误用"):
    r = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(r) == 1, label
    cats += int(r[0].rsplit("|", 2)[-2].strip())
assert len(rows) == cats == 223, (len(rows), cats)
for l in rows:
    if l.startswith(("| H-221 |", "| H-222 |", "| H-223 |")):
        assert l.count("|") == 9, ("格数", l[:10], l.count("|"))
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), cats))
out[HP] = hl

# ---------------- ACCEPTANCE
AP = "docs/product/ACCEPTANCE.md"
ac = rd(AP)
PYK = "| " + BT + "python3 -m pytest -q scripts/tests" + BT + " | 每次合并 |"
assert line_at(S8, AP, PYK).count("459 条全过") == 1
ac = swap(ac, AP, PYK, fix(line_at(S8, AP, PYK), [
    ("整遍跑过的三次是：" + BT + "1f3f874c" + BT + "（PR #71 合并之后的主线，只多了证据和文档）：",
     "整遍跑过的四次是：" + BT + "ed3b560e" + BT + "（PR #72 的合并提交，在它的干净检出上；相对 " + BT + "1f3f874c" + BT + " 只多了证据、文档和文档守卫的测试）：" + PYSUM
     + "（" + BT + M29 + BT + "）；" + BT + "1f3f874c" + BT + "（PR #71 合并之后的主线，只多了证据和文档）："),
    ("guard-18.txt 是收紧之前的那一遍）",
     "guard-18.txt 是收紧之前的那一遍；这些之后在 " + BT + "ed3b560e" + BT + " 上跟着全量整遍跑过，见本格开头）")], "ACCEPTANCE pytest 那一格"), "ACCEPTANCE pytest 那一格（合并提交上的那一遍）")
M28ROW = "| " + BT + "m28-post-merge-71-2026-12-12" + BT + " |"
M29ROW = "| " + BT + "m29-post-merge-72-2026-12-12" + BT + " | 第 39 轮合并后回测（PR #72，在合并提交的干净检出上）；对第五笔的复查结论入 m28 | 0.4.7（repo ed3b560e） |"
ac = insert_after(ac, M28ROW, [M29ROW], "ACCEPTANCE §4 证据目录索引加 m29 一行")
assert ac.count(chr(10) + M29ROW + chr(10)) == 1 and ac.index(M28ROW) < ac.index(M29ROW) < ac.index(M28ROW) + len(M28ROW) + len(M29ROW) + 2
out[AP] = ac

# ---------------- PLAN
PP = "work/p10-product-polish/PLAN.md"
pl = rd(PP)
PK = "- [ ] 第 39 轮的收尾："
PNEW = ("- [x] 第 39 轮的收尾：PR #72 请只读复核三次（第一次必改 2 条、不阻塞 7 条；第二次必改 3 条、不阻塞 5 条；第三次阻塞 2 条、不阻塞 6 条），各在下一笔里处置；第五笔的复查通过（阻塞 0 条、不阻塞 2 条）。"
        "PR #72 合并（合并提交 " + BT + "ed3b560e" + BT + "，五个提交）。合并后的回测在合并提交的干净检出上：全量 " + PYSUM + "、" + BT + "model_check" + BT + " pass=15 fail=0、三个文档守卫 36 passed（" + BT + M29 + BT + "）；"
        "入库的验收清单、20 单元没有重跑（代码没动）。归我们。")
pl = fwd(pl, [(line_at(S8, PP, PK), PNEW)], "PLAN「第 39 轮的收尾」勾上", PP)
pl = insert_after(pl, "- [x] 第 39 轮的收尾：", [
    "- [ ] 主工作区快进到 " + BT + "ed3b560e" + BT + "（PR #72 合并之后；写这一行的时候另一个会话的暂存区里有 10 个文件，ff-main.py 按规矩停着，不动它们）。归我们。"], "PLAN 加「主工作区快进」一条")
out[PP] = pl

# ---------------- RELEASE-NOTES
RP = "docs-public/RELEASE-NOTES.md"
rn = rd(RP)
RT = "## 2026-12-12 · 第 38 轮的日志和证据入库（PR #71）"
rn = swap(rn, RP, RT, fix(line_at(S8, RP, RT), [("在合并后的主线上重跑；K-079 实测清楚", "在合并后的主线上重跑；第 39 轮收尾（PR #72 合并、合并后的回测）；K-079 实测清楚")], "更新说明标题"), "更新说明最上面一节的标题")
RK2 = "- **重跑**（作者）：PR #71 合并之后"
rn = swap(rn, RP, RK2, fix(line_at(S8, RP, RK2), [
    ("第三次复核之后只改了测试文件的头注释，又跑了一遍（36 passed）。",
     "第三次复核之后只改了测试文件的头注释，又跑了一遍（36 passed）；PR #72 合并之后，在合并提交 " + BT + "ed3b560e" + BT + " 的干净检出上又整遍跑了一遍：" + PYSUM
     + "，" + BT + "model_check" + BT + " pass=15 fail=0，三个文档守卫 36 passed（" + BT + M29 + BT + "；那时主工作区另一个会话的暂存区里有东西，没有在主工作区跑）。")], "更新说明「重跑」"), "更新说明「重跑」里加合并后的那一遍")
RK5 = "- **证据**：" + BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/"
rn = swap(rn, RP, RK5, fix(line_at(S8, RP, RK5), [
    ("（PR #71 合并后的回测、演示 3 遍、K-079 实测）。",
     "（PR #71 合并后的回测、演示 3 遍、K-079 实测）、" + BT + M29 + BT + "（PR #72 合并后的回测）。")], "更新说明「证据」"), "更新说明「证据」里加 m29")
RK3 = "- **作者的更正**：AI 幻觉日志在上一节之后又新增一条（H-217"
R30 = line_at(S8, RP, RK3)
R31 = fix(R30, [("记成 H-221，现在共 221 条。", "记成 H-221；写第五笔和回测驱动时自己又出的三处小错记成 H-222，现在共 222 条。")], "更新说明「作者的更正」（第一个提交）")
R32 = fix(R31, [("记成 H-222，现在共 222 条。", "记成 H-222；日志提交的只读审查又指出一处文件名写错，记成 H-223，现在共 223 条。")], "更新说明「作者的更正」（第二个提交）")
rn = steps(rn, R30, R31, R32, "更新说明「作者的更正」里的条数", RP)
RK4 = "- **没做的**：入库的验收清单、20 单元没有重跑（代码没动）；K-079"
R40 = line_at(S8, RP, RK4)
R41 = fix(R40, [("在本节最后一次提交里处置；处置之后的那一笔还没有请复核。",
                 "在第五笔里处置；第五笔（c68f9fb5）的复查通过，阻塞 0 条、不阻塞 2 条（两条在日志提交里处置，没有再请复核）；PR #72 合并的就是 c68f9fb5（合并提交 ed3b560e）。")], "更新说明「没做的」（第一个提交）")
R42 = fix(R41, [("入库的验收清单、20 单元没有重跑（代码没动）；K-079 没测的几样见",
                 "入库的验收清单、20 单元没有重跑（代码没动）；主工作区还没有快进到 ed3b560e；日志提交请过一次只读审查，不通过的那一条（work/LOG.md 里一个文件名写错）已改、记成 H-223，处置之后还没有请复核；K-079 没测的几样见")], "更新说明「没做的」（第二个提交）")
rn = steps(rn, R40, R41, R42, "更新说明「没做的」里的话", RP)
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
