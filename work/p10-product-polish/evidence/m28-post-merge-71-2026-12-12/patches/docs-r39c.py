#!/usr/bin/env python3
"""第一次复核（review-r39a，在 8996cd52 上）之后，把它的两条必改、七条不阻塞的处置写进各份文档（第 39 轮第三笔）。接在 docs-r39b.py 后面跑。
用法：python3 docs-r39c.py <仓库> [--write] [--strict-first]
改什么：work/LOG.md 第 39 轮小节后面加「第一次复核」「处置」两段、K-079 那一段的结尾带上范围；幻觉日志版本行的日期和枚举、H-219（共 219）；
ACCEPTANCE 的 pytest 那一格按时间拆开（总数从测试收集里数）、§4 索引 m27、m28 两行的短号改成 8 位；KNOWN-ISSUES 抬头、K-055 的口径、新记 K-085；
PLAN 的 K-079 那一条的结尾、第 38 轮日志那一条里演示的说法、K-083 那一条；更新说明最上面一节的四条。
要改的整行先从 8996cd52（第二笔）里取出来（line_at），要换掉的旧句子用起止短语从那一行里切（cut），整句不手抄。
m28 里先红后绿的输出（tdd/）已经在的时候核一遍内容，还没有（第一次 --write）的时候只引用——两种情况写出来的字相同。
跑几遍结果都一样；出口逐个文件打印「内容变了／没变」。核对它的是 verify-r39.sh（和前两个脚本串起来，四个旧状态起跑，八个文件逐字节相同）。"""
import io, os, re, subprocess, sys
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
M28 = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/"
TICK_M28 = BT + M28 + BT
MERGE = "1f3f874c"
S5 = "8996cd52"       # 第二笔；要改的行从它里面取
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
    for rev in (S5,):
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
    return fwd(s, [(line_at(S5, path, key), final)], what, path)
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

# ---------------- 数（从复核结论、测试收集、证据文件里读）----------------
S5 = "8996cd52"       # 第二笔；要改的行从它里面取
rv = rd(M28 + "reviews/review-1.md").split(NL)
assert rv[4] == "## 结论：**不通过**" and rv[6] == "必改 2 条，不阻塞 7 条。", (rv[4], rv[6])
def ntests():
    out = subprocess.check_output([sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "scripts/tests"], cwd=R).decode("utf-8")
    return sum(1 for l in out.split(NL) if "::" in l)
NT = ntests()
assert NT == 459, NT          # 第一次复核之后文档守卫多 2 条
def tdd(name, want):          # 先红后绿的输出已经在 m28 里的时候核一遍；还没有（第一次 --write）的时候只引用
    p = R + "/" + M28 + "tdd/" + name
    if os.path.exists(p):
        t = rd(M28 + "tdd/" + name)
        assert want in t, (name, want)
TDD = "tdd/tdd-18.txt"
NOT_TESTED = ("没测的（第一次复核之后四处写成一样的）：SSH 的地址；真 HTTPS 上认查询串令牌的网关；git 2.43.0 以外的版本；submodule；"
              "另有想到但没测、记成 K-085 的四种（服务器把不带令牌的地址重定向到带令牌的地址之后失败、令牌只在用户名位、用户级 gitconfig 的 insteadOf 改写、GIT_TRACE 一类环境变量开着）。")
SCOPE = "判据脚本现在的处理（地址本身带着用户名、令牌、查询串或片段而 clone 失败时不收 git 的报错）是对的；地址本身不带令牌、令牌从别处来的几种没有防护，记成 K-085。"

N14A = ("**第一次复核（review-r39a，在 8996cd52 上；结论 01:49 送到）。** 不通过：必改 2 条、不阻塞 7 条（全文和任务书入 m28 的 reviews/review-1.md、review1-prompt.md）。"
        "必改：(1) m28 的 README 正文和文件表里写了三个不存在的文件名（k079/server-http.txt、server-http.txt、server-https.txt；实际都带 -log），名字写死在 mk28.py 里；"
        "(2) 幻觉日志版本行的「本表覆盖到 2026-12-11 上午」没跟着改——两笔都动过这一行，表里最后两行记的是 12-11 深夜和 12-12 的事。"
        "不阻塞：k079/summary.txt 的逐例清单是 14 行、最后一种重复了一次（驱动把同一行写了两次，结论行不受影响）；PLAN 里「演示 3 遍没有重跑」没跟上第二笔；"
        "「判据脚本现在的处理是对的」两处没带范围、四处「没测的」清单不一样（它另列出四种想到但没测的）；证据页 README 正文第一次写出个人路径、K-055 的数是旧的；三个文档守卫范围之外有 12 个探针不拦；"
        "§4 索引的短号 7 位、8 位不一；ACCEPTANCE 的 pytest 那一格读起来绕。"
        "它核过没问题的：改动只在文档和证据（scripts、app、README 的差别为空）；回测、两个演示 3 遍、K-079 的数逐个到原始文件里找，都对得上；本机 13 种把入库的驱动改了路径重跑、逐字节相同，克隆目录的 .git/config 里带令牌也直接查到了；"
        "证据页里没有真令牌；两个文档脚本（当时只有 docs-r39a.py、docs-r39b.py；它跑的是改了路径的副本）的四条路逐字节相同。它没核的：全量、演示 3 遍、真 GitHub 那 3 种没有重跑；48 张截图只看了 3 张。")
N14B = ("**处置（第三次提交）。** 必改 1：改 mk28.py 两处文件名、重出这一页；脚本加一道自查——这一页里写在反引号里的 k079/… 路径都要真的在。"
        "必改 2：日期改成 2026-12-12 凌晨；加一条守卫 test_hallucination_log_is_not_claimed_to_stop_before_the_last_logged_round（work/LOG.md 最后一个轮次小节的日期不许晚于版本行的「覆盖到」）。"
        "不阻塞：PLAN 那一句改成「演示 3 遍留到第 39 轮重跑」；两处带上范围、四处「没测的」统一，想到而没测的四种记成 K-085；README 里不写个人路径，K-055 的数注明口径、不再逐轮数；"
        "给 §4 的索引加一条守卫 test_acceptance_evidence_index_rows_point_at_real_evidence（目录要在；短号和版本号要出现在那一页里）——第一次复核的探针 G3、G4 现在都变红；§4 的短号统一成 8 位；ACCEPTANCE 的 pytest 那一格按时间从近到远拆开。"
        "先红后绿（m28 的 tdd/）：tdd-18.txt——日期那条在 8996cd52 的文档上红（1 failed、1 passed，是一次真出过的错），索引那条在 G3、G4 两个变异上各红一次、基线过；green-18.txt——改完文档两条都过；guard-18.txt——三个文档守卫 36 passed。"
        "没有重跑全量、清单、20 单元、演示（只动了文档、证据和两条文档守卫）。处置之后的那一笔还没有请复核。")
even_bold(N14A + NL + N14B, "LOG 第 39 轮第三拨")
tdd("tdd-18.txt", "1 failed, 1 passed, 13 deselected")
tdd("green-18.txt", "2 passed, 13 deselected")
tdd("guard-18.txt", "36 passed")

# ---------------- work/LOG.md
LP = "work/LOG.md"
log = rd(LP)
H39LINE = ("## 2026-12-12 第 39 轮：收第 38 轮的尾——第十二次复核入库、PR #71 合并和合并后的回测；演示 3 遍在合并后的主线上重跑；"
           "K-079 实测清楚（PR #72；证据 m28）")
H39 = "## 2026-12-12 第 39 轮："
K13B = "**K-079 实测（作者，"
K14A, K14B = "**第一次复核（review-r39a，在 8996cd52 上；", "**处置（第三次提交）。**"
N13B_OLDTAIL = "所以判据脚本不用改，K-079 关掉（挪到已知缺陷清单的「已经修掉的」里，写明是实测关掉、没改脚本）。没测的：SSH 的地址、真 HTTPS 上认查询串令牌的网关、git 2.43.0 以外的版本、submodule。证据入 m28（k079/）。"
N13B_NEWTAIL = ("所以判据脚本不用改（它挡的是地址本身带着用户名、令牌、查询串或片段的那几种，失败时不收 git 的报错；地址本身不带令牌的几种第一次复核之后另记 K-085），"
                "K-079 关掉（挪到已知缺陷清单的「已经修掉的」里，写明是实测关掉、没改脚本）。" + NOT_TESTED + "证据入 m28（k079/）。")
def line_with(s, key):
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (key, len(ls))
    return ls[0]
if K14A not in log:
    log = add_paras(log, [N14A, N14B], "LOG 第 39 轮小节后面第一次复核、处置两段")
else:
    log = reline(log, K14A, N14A, "LOG 第 39 轮 第一次复核")
    log = reline(log, K14B, N14B, "LOG 第 39 轮 处置（第三次提交）")
l13 = line_with(log, K13B)
if N13B_OLDTAIL in l13:
    log = log.replace(l13, fix(l13, [(N13B_OLDTAIL, N13B_NEWTAIL)], "LOG 第 39 轮 K-079 那一段的结尾"))
    note("已改", "LOG 第 39 轮 K-079 那一段的结尾（带上范围、四处「没测的」统一）")
else:
    assert N13B_NEWTAIL in l13
    note("已有", "LOG 第 39 轮 K-079 那一段的结尾")
assert line_with(log, H39) == H39LINE, "LOG 第 39 轮小节标题不是第二笔写的那一行"   # 这一笔不改标题，只核一眼
N12 = [line_with(log, k) for k in ("**第十二次复核（review-r38f", "**处置（第十二次的 2 条不阻塞", "**又出的错（第十二次复核指出）。**", "**PR #71 合并和合并后的回测（作者")]
N13 = [line_with(log, k) for k in ("**演示 3 遍在合并后的主线上重跑（作者，", K13B, "**又出的错（这一笔提交之前自己查出来改掉的", "**入库和文档（第二笔）。**")]
tail = log.rstrip(NL).split(NL)[-21:]   # 标题 + 十段，每段前面一个空行
want = [H39LINE]
for p in N12 + N13 + [N14A, N14B]:
    want += ["", p]
assert tail == want, "LOG 最后应该是第 39 轮小节那一行标题加十段（隔空行）"
out[LP] = log

# ---------------- 幻觉日志
HP = "docs/product/AI-HALLUCINATION-LOG.md"
hl = rd(HP)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(S5, HP, VK), [("本表覆盖到 2026-12-11 上午（", "本表覆盖到 2026-12-12 凌晨（"),
                                                ("写第 39 轮的证据页时一条；", "写第 39 轮的证据页时一条，第 39 轮第一次复核之后一条；")], "版本行"), "幻觉日志版本行（日期、枚举）")
H219 = ("| H-219 | 第 39 轮第一次复核指出（review-r39a，在 8996cd52 上） | 事实记错 | 第一次复核的两条必改和一条不阻塞：(1) m28 的 README 正文和文件表里写了三个不存在的文件名（k079/server-http.txt、server-http.txt、server-https.txt；实际都带 -log），名字写死在 mk28.py 里，脚本只断言了自己引的两个路径、没断言文件表里的；"
        "(2) 幻觉日志版本行的「本表覆盖到 2026-12-11 上午」没跟着改——第 38 轮两笔和第 39 轮两笔都动过这一行（加枚举），表里最后两行记的是 12-11 深夜和 12-12 的事；"
        "(3) PLAN 和 m28 的 README 一句话结论里「判据脚本现在的处理是对的」没带范围（实测盖住的只是地址本身带着用户名、令牌、查询串或片段的那几种），四处「没测的」清单也不一样 "
        "| 写文件表和一句话结论时没有回头对磁盘上的文件名；版本行的日期和枚举是两处，只改了枚举；把带范围的结论抄成不带范围的 "
        "| 只读审查者：ls 对文件表、sed 对版本行、四处清单互相对 "
        "| (1) 改 mk28.py 两处文件名、重出这一页；脚本加一道自查：这一页里写在反引号里的 k079/… 路径都要真的在；(2) 日期改成 2026-12-12 凌晨，加一条守卫 test_hallucination_log_is_not_claimed_to_stop_before_the_last_logged_round（work/LOG.md 最后一个轮次小节的日期不许晚于版本行的「覆盖到」）；(3) 两处带上范围，四处清单统一，想到而没测的四种记成 K-085 "
        "| work/LOG.md 第 39 轮「第一次复核」「处置（第三次提交）」 |")
assert H219.count("|") == 9, H219.count("|")
if "| H-219 |" not in hl:
    hl = insert_after(hl, "| H-218 |", [H219], "H-219")
else:
    hl = reline(hl, "| H-219 |", H219, "H-219")
def bump(label, haves, want):
    global hl
    rs = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(rs) == 1, (label, len(rs))
    r = rs[0]
    for h in haves:
        if r.endswith("| %d |" % h):
            hl = hl.replace(r, r[:-len("| %d |" % h)] + "| %d |" % want)
            note("已改", "幻觉日志分类「%s」%d → %d" % (label, h, want))
            return
    assert r.endswith("| %d |" % want), r[-12:]
    note("已有", "幻觉日志分类「%s」%d" % (label, want))
bump("事实记错", (31,), 32)      # H-219
rows = [l for l in hl.split(NL) if re.match("[|] H-[0-9]+ [|]", l)]
cats = 0
for label in ("误操作", "事实记错", "结论下早了", "判据写错", "工具误用"):
    r = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(r) == 1, label
    cats += int(r[0].rsplit("|", 2)[-2].strip())
assert len(rows) == cats == 219, (len(rows), cats)
for l in rows:
    if l.startswith(("| H-218 |", "| H-219 |")):
        assert l.count("|") == 9, ("格数", l[:10], l.count("|"))
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), cats))
out[HP] = hl

# ---------------- ACCEPTANCE
AP = "docs/product/ACCEPTANCE.md"
ac = rd(AP)
PYK = "| " + BT + "python3 -m pytest -q scripts/tests" + BT + " | 每次合并 |"
pyl = [l for l in ac.split(NL) if l.startswith(PYK)]
assert len(pyl) == 1, len(pyl)
OLDSEG = cut(line_at(S5, AP, PYK), "457 条全过（收集到的条数。", "（" + BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11" + BT + "）。", "pytest 那一格的旧段")
NEWSEG = (str(NT) + " 条全过（收集到的条数。按时间从近到远，整遍跑过的三次是：" + BT + "1f3f874c" + BT + "（PR #71 合并之后的主线，只多了证据和文档）：457 passed, 7 subtests passed in 218.91s (0:03:38)（" + TICK_M28 + "）；"
          + BT + "5b536066" + BT + "（PR #70 的合并提交）：457 passed, 7 subtests passed in 216.62s (0:03:36)（" + BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11" + BT + "）；"
          + BT + "a592d613" + BT + "：455 条全过。" + BT + "1f3f874c" + BT + " 之后多 2 条（第 39 轮第一次复核之后：ACCEPTANCE §4 证据目录索引的每一行要在那一页里找得到依据；幻觉日志版本行的「覆盖到」不许早于 work/LOG.md 最后一个轮次小节），"
          "只跑过三个文档守卫（36 passed，" + TICK_M28 + "tdd/guard-18.txt）。" + BT + "a592d613" + BT + " 到 " + BT + "5b536066" + BT + " 之间文档守卫多 2 条——第四次复核之后按 GitHub 的读法数表格的格数，第五次复核之后钉住它的范围——那两条当时也只跑过三个文档守卫。")
assert "457 条全过" not in NEWSEG and OLDSEG.count("457 passed") == 2
if OLDSEG in pyl[0]:
    assert pyl[0].count(OLDSEG) == 1
    ac = ac.replace(pyl[0], pyl[0].replace(OLDSEG, NEWSEG))
    note("已改", "ACCEPTANCE pytest 那一格（按时间拆开；总数 459）")
else:
    assert NEWSEG in pyl[0], "pytest 那一格既不是旧样子也不是新样子"
    note("已有", "ACCEPTANCE pytest 那一格")
for d, o, n in (("m27-post-merge-regression-2026-12-11", "repo 5b53606）", "repo 5b536066）"), ("m28-post-merge-71-2026-12-12", "repo 1f3f874）", "repo 1f3f874c）")):
    key = "| " + BT + d + BT + " |"
    ls = [l for l in ac.split(NL) if l.startswith(key)]
    assert len(ls) == 1, (d, len(ls))
    if ls[0].count(o) == 1:
        ac = ac.replace(ls[0], ls[0].replace(o, n))
        note("已改", "ACCEPTANCE §4 " + d[:3] + " 那一行的短号改成 8 位")
    else:
        assert ls[0].count(n) == 1
        note("已有", "ACCEPTANCE §4 " + d[:3] + " 那一行的短号")
out[AP] = ac

# ---------------- KNOWN-ISSUES
KP = "docs/product/KNOWN-ISSUES.md"
ki = rd(KP)
ki = swap(ki, KP, "更新到 2026-12-1", fix(line_at(S5, KP, "更新到 2026-12-1"), [("第 39 轮把 K-079 实测清楚，关掉）", "第 39 轮把 K-079 实测清楚，关掉；第一次复核之后新增 K-085）")], "KI 抬头"), "KNOWN-ISSUES 抬头")
K055 = line_at(S5, KP, "| K-055 |")
K055NEW = fix(K055, [("把开发机的路径 ", "（这个数登记时是 2026-12-10 的口径；第 39 轮第一次复核按同一条命令在 8996cd52 上数是 313 行、195 个文件，之后每轮都收证据和复核材料，不再逐轮跟着数，对外分发前整体重审时再数）把开发机的路径 ")], "K-055")
ki = swap(ki, KP, "| K-055 |", K055NEW, "KNOWN-ISSUES K-055")
K085 = ("| K-085 | 判据脚本挡令牌靠的是「地址长什么样」（" + BT + "scripts/lib/clone-source.sh" + BT + " 的 " + BT + "clone_kind" + BT + "）：地址本身带着用户名、令牌、查询串或片段的，clone 失败时不收 git 的报错。"
        "地址本身不带、令牌从别处来的几种没有防护，也都没有实测（第 39 轮第一次复核指出）：服务器把不带令牌的地址重定向到带令牌的地址之后又失败（git 的报错两行都带地址，脚本照收）；用户级 gitconfig 的 " + BT + "url.…insteadOf" + BT + " 把地址改写成带令牌的；跑判据的环境里 " + BT + "GIT_TRACE" + BT + "、" + BT + "GIT_CURL_VERBOSE" + BT + " 一类变量开着（git 自己打印请求）。"
        "令牌只在用户名位（" + BT + "https://令牌@主机/路径" + BT + "）那一种按写法归在「带着用户名或令牌」里，被挡住，但没实测 "
        "| 这几种情况下 clone 失败时令牌有可能进 " + BT + "00-clone.txt" + BT + "，再随证据进公开仓库；都是小概率的配置问题 "
        "| 未修（修法：跑 git 的那几行前面去掉 " + BT + "GIT_TRACE" + BT + " 一类变量；clone 失败时一律不收 git 的报错，或者先在报错里找令牌再决定） "
        "| " + TICK_M28 + "reviews/review-1.md 不阻塞第 3 条；同目录 " + BT + "k079/" + BT + " |")
assert K085.count("|") == 6, K085.count("|")
if "| K-085 |" not in ki:
    ki = insert_after(ki, "| K-084 |", [K085], "K-085")
else:
    ki = reline(ki, "| K-085 |", K085, "K-085")
assert len([l for l in ki.split(NL) if l.startswith("| K-079 |")]) == 1
out[KP] = ki

# ---------------- PLAN
PP = "work/p10-product-polish/PLAN.md"
pl = rd(PP)
P79 = "- [x] K-079（第 38 轮返修时记，第 39 轮实测清楚、关掉，没改脚本）"
P79OLD = "查询串和片段原样打印——判据脚本现在的处理是对的。没测的：SSH 的地址、git 2.43.0 以外的版本。"
pl = swap(pl, PP, P79, fix(line_at(S5, PP, P79), [(P79OLD, "查询串和片段原样打印——" + SCOPE + NOT_TESTED.replace("记成 K-085", "记在 K-085"))], "PLAN K-079"), "PLAN K-079 那一条的结尾")
P71 = "- [x] 第 38 轮的日志 PR（PR #71，合并提交"
P71OLD = "入库的验收清单、20 单元、演示 3 遍没有重跑（代码没动）。归我们。"
pl = swap(pl, PP, P71, fix(line_at(S5, PP, P71), [(P71OLD, "入库的验收清单、20 单元没有重跑（代码没动）；演示 3 遍留到第 39 轮重跑（见下一条）。归我们。")], "PLAN 第 38 轮日志那一条"), "PLAN 第 38 轮日志那一条（演示 3 遍的说法）")
pl = reline(pl, "- [ ] K-083、K-084", "- [ ] K-083、K-084、K-085 记着没修。归我们。", "PLAN K-083、K-084、K-085 那一条")
out[PP] = pl

# ---------------- RELEASE-NOTES
RP = "docs-public/RELEASE-NOTES.md"
rn = rd(RP)
rn = swap(rn, RP, "- **改了什么**：第 38 轮合并后的回测证据页（m27）",
          fix(line_at(S5, RP, "- **改了什么**：第 38 轮合并后的回测证据页（m27）"),
              [("产品代码、安装器、教程、判据脚本都没动。",
                "产品代码、安装器、教程、判据脚本都没动；第一次复核（review-r39a，在 8996cd52 上；不通过，必改 2 条、不阻塞 7 条）之后多改的只有文档和两条文档守卫的测试：m28 的 README 里三个写错的文件名、幻觉日志版本行的日期、两处说法带上范围、§4 索引的短号统一成 8 位，新记 K-085。")], "更新说明「改了什么」"), "更新说明「改了什么」")
rn = swap(rn, RP, "- **重跑**（作者）：PR #71 合并之后",
          fix(line_at(S5, RP, "- **重跑**（作者）：PR #71 合并之后"),
              [("（上一次合并后的结果见下一节的「重跑」）。", "（上一次合并后的结果见下一节的「重跑」）；第一次复核之后文档守卫多 2 条（现在收集到 %d 条），只跟着三个文档守卫跑过（36 passed）。" % NT)], "更新说明「重跑」"), "更新说明「重跑」")
rn = swap(rn, RP, "- **作者的更正**：AI 幻觉日志在上一节之后又新增一条",
          fix(line_at(S5, RP, "- **作者的更正**：AI 幻觉日志在上一节之后又新增一条"),
              [("现在共 218 条。", "第一次复核又指出两条必改（文件名写错、版本行的日期没跟着改）和一句没带范围的结论，记成 H-219，现在共 219 条。")], "更新说明「作者的更正」"), "更新说明「作者的更正」")
rn = swap(rn, RP, "- **没做的**：入库的验收清单、20 单元没有重跑",
          fix(line_at(S5, RP, "- **没做的**：入库的验收清单、20 单元没有重跑"),
              [("这一笔的改动还没有请复核。", "第一次复核指出的都处置了，处置之后的那一笔还没有请复核。")], "更新说明「没做的」"), "更新说明「没做的」")
even_bold(NL.join([l for l in rn.split(NL) if l.startswith("- **")][:8]), "更新说明最上面一节")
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
