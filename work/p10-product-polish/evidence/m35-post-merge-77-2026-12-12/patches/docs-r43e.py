#!/usr/bin/env python3
"""第 43 轮收尾（PR #78）：PR #77 的合并、合并后的回测和入库的验收清单在合并提交上整遍重跑（证据 m35）的记录——
work/LOG.md 加两段，PLAN 第 43 轮打勾、快进的目标换成 4eedec91，ACCEPTANCE 的 pytest 行、验收清单一行、§4 加 m35，KNOWN-ISSUES 的 K-083 留档行，更新说明加 PR #77 一节；幻觉日志 H-265、H-266。
要改的行从 SA（4eedec91，合并提交）里取；m35 要先重出；数从 m35 的文件里读。
用法：docs-r43e.py <检出> [--write] [--strict-first]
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
SA = "4eedec91"      # 要改的行从它里面取（合并提交；它的文档和 63eea6ba 的相同）
# ---------------- 这一笔自己的常量和读数（都从 m35 的文件里读；m35 要先重出）
MC, PM, SH = "4eedec91", "80aeb909", "63eea6ba"
M35 = "work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/"
def m35(p): return io.open(R + "/" + M35 + p, encoding="utf-8").read()
def m35l(p): return m35(p).rstrip(NL).split(NL)
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)
assert m35("merge.txt").startswith("PR #77（第 43 轮）的合并记录。mk35.py 生成。") and MC in m35("merge.txt"), "m35 要先重出"
PY = m35l("pytest.txt"); PYS = [l for l in PY if re.match(r"^\d+ (passed|failed)", l)][-1]
assert PYS.startswith("478 passed, 11 subtests passed in ") and PY[-1] == "pytest rc=0", (PYS, PY[-1])
PYT = re.search(r"；(2026-\d\d-\d\d \d\d:\d\d:\d\d)；负载 ([\d.]+ [\d.]+ [\d.]+)", PY[0]); PYT0, PYL0 = PYT.group(1)[-8:], PYT.group(2)      # 头一行是「…；2026-12-12 14:50:58；负载 …」，只取时刻
MCk = m35l("model-check.txt"); MCS = [l for l in MCk if "pass=" in l][-1]; assert MCS.replace(" ", "") == "pass=15fail=0", MCS
G = m35l("doc-guards.txt"); GSUM = [l for l in G if " passed" in l][-1]; assert GSUM.startswith("37 passed"), GSUM
V = m35l("verify.txt"); assert "VERIFY RESULT: PASS" in V and V[-1] == "verify-r36 rc=0", V[-2:]
SUMS = m35l("sums.txt"); assert len(SUMS) == 11 and all(l.endswith(" sha256sum -c rc=0") for l in SUMS), SUMS
AC = m35l("accept/run.out"); assert AC[0].startswith("accept start ") and AC[-1].startswith("accept rc=0 "), (AC[0], AC[-1])
ACT0, ACT1 = AC[0].split()[-1], AC[-1].split()[-1]
STEPS = [re.match(r"^(\d\d[a-z]?-[a-z0-9-]+)\s+rc=(\d+)（期望 (\d+)）(\S+)\s+用时 (\d+) 秒\s*(.*)$", l) for l in AC]      # 02b、04b 也认
STEPS = [m for m in STEPS if m]; assert [m.group(1) for m in STEPS] == ["01-pytest", "02-fresh-boot", "02b-settle", "03-startup-timing", "04-exit-code-4", "04b-settle", "05-crash-recovery", "06-idle-look", "07-ui-footprint", "08-fresh-boot-fi", "09-provision-fi", "10-fault-injection", "11-clean-install-walk", "12-demo"] and all(m.group(2) == m.group(3) and m.group(4) == "一致" for m in STEPS), [m.group(1) for m in STEPS]      # 14 步就是这些；每步 rc 等于期望（04 的期望是 4）
S1 = [m for m in STEPS if m.group(1).startswith("01-")][0]; S7 = [m for m in STEPS if m.group(1).startswith("07-")][0]
S7R = re.search(r"RESULT: PASS", S7.group(6)); assert S7R, S7.group(6)
S1P = re.search(r"\d+ passed, 11 subtests passed in [\d.]+s \(0:03:\d\d\)", S1.group(6)); assert S1P, S1.group(6)
ACEND = [l for l in AC if l.startswith("结束时：")][0]; ACCNT = [l for l in AC if l.startswith("和期望一致的步骤：")][0]
assert ACCNT == "和期望一致的步骤：14；不一致的步骤：0" and "app=0 engines=0 Xvfb :96=0（起跑时 0）" in ACEND, (ACCNT, ACEND)
ACREPO = [l for l in AC if l.startswith("repo: ")][0].split()[1]; assert ACREPO.startswith("4eedec9"), ACREPO
# 第一遍（m35 的 first/）：清单自己的输出是完整的；驱动的收尾读乱了三行（幻觉日志 H-267）
ACF = m35l("first/accept/run.out"); assert ACF[0].startswith("accept start ") and ACF[-1].startswith("accept rc=0 "), (ACF[0], ACF[-1])
STEPSF = [m for m in (re.match(r"^(\d\d[a-z]?-[a-z0-9-]+)\s+rc=(\d+)（期望 (\d+)）(\S+)\s+用时 (\d+) 秒\s*(.*)$", l) for l in ACF) if m]
assert len(STEPSF) == 14 and all(m.group(2) == m.group(3) and m.group(4) == "一致" for m in STEPSF), len(STEPSF)
S7F = [m for m in STEPSF if m.group(1).startswith("07-")][0].group(5); ACTF0, ACTF1 = ACF[0].split()[-1], ACF[-1].split()[-1]
assert [l for l in ACF if l.startswith("和期望一致的步骤：")] == ["和期望一致的步骤：14；不一致的步骤：0"]
DRF = m35l("first/driver.out"); assert DRF[7].startswith("验收清单起跑 " + ACTF0) and "command not found" in DRF[8] and DRF[9].startswith("验收清单起跑 " + ACTF1) and DRF[10].startswith("验收清单：rc=2 "), (DRF[7], DRF[8], DRF[10])
assert BT + "14:27:57" + BT in m35("README.md"), "m35 的 README 里没有驱动被重写的时刻"      # 时刻是 mk35.py 从文件的修改时间读出来写进 README 的
def rep1(s, o, n, what):
    if s.count(o) == 1:
        note("已改", what); return s.replace(o, n)
    assert s.count(o) == 0 and s.count(n) == 1, (what, s.count(o), s.count(n))
    note("已有", what); return s
def swapline(s, o, n, what):
    """整行换整行：旧行在就换，不在就要求新行在。"""
    ls = s.split(NL)
    if ls.count(o) == 1 and n not in ls:
        note("已改", what); return NL.join(n if l == o else l for l in ls)
    assert n in ls and o not in ls, (what, ls.count(o), ls.count(n))
    note("已有", what); return s

# ---------------- work/LOG.md
log = out[LP]
P1 = B("**合并（作者；PR #77，14:21:10）。** gh 报 MERGEABLE、CLEAN 之后 ¤gh pr merge 77 --merge¤；合并提交 ¤" + MC + "¤（父提交 ¤" + PM + "¤、¤" + SH + "¤；树和 ¤" + SH + "¤ 的相同）。合并前在 ¤a8f2b8ca¤ 的干净检出上预跑过全量：¤478 passed, 11 subtests passed in 216.40s (0:03:36)¤（13:51:45 起跑，负载 6.43）。合并记录入 ¤" + M35 + "¤（¤merge.txt¤）。主工作区没有快进（另一个会话的暂存区里还有文件）。")
P2 = B("**合并后的回测（作者）。** 都在合并提交的干净检出 /tmp/bot-wt/r42pm77 上（驱动 ¤" + M35 + "patches/post-merge-77.sh¤；跑了两遍——第一遍的裁决是 FAIL，有两个原因：驱动调错了核对脚本（verify-r35.sh）；清单跑着的时候作者把这个驱动文件原地重写了，收尾读乱了几行（幻觉日志 H-266、H-267）。驱动只改核对脚本那一处、第二遍起跑之后没有再碰它，整个再跑一遍；下面是第二遍的数，第一遍的汇总和那几项的输出入 m35 的 first/）：全量 ¤" + PYS + "¤（" + PYT0 + " 起跑，负载 " + PYL0 + "）；model_check " + MCS + "；三个文档守卫 " + GSUM + "；入库的核对脚本 ¤verify-r36.sh¤ PASS；m1 到 m34 十一个目录的清单都是 rc=0。入库的验收清单整遍重跑了两遍（K-083 改的就是第 7 步用的判据脚本；第 11、12 步按新人走的路 clone 公开仓库，克隆到的就是合并提交 " + ACREPO + "）：第一遍 " + ACTF0 + "–" + ACTF1 + "，清单自己的输出是完整的、14 步一致；第二遍 " + ACT0 + "–" + ACT1 + "，" + ACCNT + "，" + ACEND.split(" 代理口")[0] + "；第 1 步全量 ¤" + S1P.group(0) + "¤，第 7 步两遍都是 RESULT: PASS（" + S7F + " 秒、" + S7.group(5) + " 秒；改后的判据脚本头一回跟着整遍清单在界面上跑是第一遍）。演示 3 遍、20 单元这一轮没有重跑（PR #77 没动它们的判据；第 42 轮在 " + PM + " 上的那一遍在 m33 里）。")
for p in (P1, P2):
    assert "|" not in p
    even_bold(p, "work/LOG.md 第 43 轮新加的两段")
if "**合并（作者；PR #77" in log:
    note("已有", "work/LOG.md 第 43 轮加合并、合并后的回测两段")
    assert NL + P1 + NL in log and NL + P2 + NL in log, "已经有了，但和这一版不一样"
else:
    log = add_paras(log, [P1, P2], "work/LOG.md 第 43 轮加合并、合并后的回测两段")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
ROWS = [
B("| H-265 | 第 43 轮收尾、写第六个提交的脚本时自己记下 | 工具误用 | 把 Python 脚本写进 JS 的模板字符串里送出去：一次把 Python 的 r'''…''' 当成了 JS 的字符串写法，一次正文里带了一个反引号（Unterminated template），一次在普通模板字符串里写 sed 的转义（s 命令没闭合）——三次都是整段没有解析、什么都没执行 | 对载体语言的转义规则凭印象写，没有先想清楚哪些字符在 JS 模板字符串里有特殊含义 | 每次都是送出去立刻报语法错 | 各白跑一次，没有改坏任何文件。纠正：正文里的反引号先换成一个不常用的占位字符、Python 里再换回去；bash 和 Python 一律用 String.raw 模板，里面不写反引号和美元符号加左花括号；长脚本拆成几段分别送 | work/LOG.md 第 43 轮各段 |"),
B("| H-266 | 第 43 轮收尾、合并后的回测第一遍的核对脚本那一步跑完时自己查出 | 判据写错 | 合并后回测的驱动 post-merge-77.sh 是 13:50 写的（第五个提交之后、第六个提交之前），当时调的核对脚本 verify-r35.sh 是对的；第六个提交把它换成 verify-r36.sh 之后驱动没有跟着改。第一遍在合并提交上跑，前四项和清单都过了，核对脚本那一步 FAIL（verify-r35.sh 比的是第五个提交的 m34：133 行 51 个文件，合并提交上是 139 行 59 个文件），整遍的裁决是 FAIL | 写好驱动之后又有一个提交换了被调用的脚本，没有回头核驱动；也没有先把驱动对着要合并的提交干跑一遍 | 核对脚本那一步跑完时看到「VERIFY RESULT: FAIL verify-r35 rc=1」，去读 verify.txt 才知道调错了脚本——不是回测不过 | 整遍回测要再跑一遍（约 30 分钟）；第一遍的输出只能当「驱动的错」的证据。纠正：驱动只改那一处（换成 verify-r36.sh），整个再跑一遍；以后合并之前把回测驱动里调用的脚本名对着要合并的提交核一遍 | work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md 第 4 节 |"),
B("| H-267 | 第 43 轮收尾、合并后的回测第一遍跑完时自己查出 | 工具误用 | 第一遍回测跑着的时候（清单 " + ACTF0 + " 起跑，14:27:57 的时候）作者把驱动 post-merge-77.sh 原地重写了：另存了第一版，再在原来的文件上改成第二版。在笔记里写的是「换了 inode，正在跑的那一遍不受影响」，没有核——原地重写不换文件。bash 是边读边执行的：清单跑完之后，正在跑的驱动从错的位置读了三行——先执行到半截的一句（command not found），又把「验收清单起跑」和调用 accept-run.sh 的两行各执行了一遍；第二次调用被拒（目录里已经有跑过的记录，退出码 2），它那句提示盖掉了第一遍的 accept-driver.out。事后实测（m35 的 patches/exp-rewrite.sh）：原地进行重写就会读乱，写成新文件再 mv 盖上来才不受影响 | 把「另存一份」当成了「换文件」，凭印象下了结论没有核；改一个正在跑的长脚本之前没有停下来想它会不会被重新读 | 第一遍的 driver.out 末尾多出一行报错、一行重复的「验收清单起跑」，验收清单那一项记的是 rc=2，而清单自己的 run.out 是 accept rc=0、14 步一致 | 第一遍的收尾不能当数，要在 README 里逐行说明哪几行是读乱的；第一遍的 accept-driver.out 没有了（它只是 run.out 末四行的副本，内容还在 run.out 里）。纠正：第二遍起跑之后没有再碰驱动文件；把机制实测了一遍，脚本和输出入库；以后跑着的长脚本一个字不动——要改就等它跑完，或者停下来、复制一份、改副本再跑 | work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md 第 4 节 |"),
]
for l in ROWS: assert l.count(" | ") == 7 and l.startswith("| H-2") and l.endswith(" |"), l[:10]
hl = insert_after(hl, "| H-264 |", ROWS, "幻觉日志加 H-265 到 H-267")
hl = bump(hl, "工具误用", (82,), 84)
hl = bump(hl, "判据写错", (87,), 88)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "复查之后两条；第 15 轮" in vl, vl[-40:]
hl = swap(hl, HP, VK, fix(vl, [("复查之后两条；第 15 轮", "复查之后两条，收尾时三条；第 15 轮")], "版本行里的枚举"), "幻觉日志版本行（枚举加一条）")
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 268)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
L120 = line_at(SA, PP, "- [ ] 主工作区快进到 " + T(PM))
plan = fwd(plan, [(L120, fix(L120, [("主工作区快进到 " + T(PM) + "（PR #76 合并之后，之前的目标是 " + T("f00298eb"), "主工作区快进到 " + T(MC) + "（PR #77 合并之后，之前的目标是 " + T(PM))], "PLAN 快进那一行"))], "PLAN 快进那一行的目标换成合并提交", PP)
L121 = line_at(SA, PP, "- [x] K-083 已修（PR #77")
plan = fwd(plan, [(L121, fix(L121, [("合并后的回测另记）。归我们。", "合并后的回测见 m35：" + PYS.split(" in ")[0] + "，验收清单 14 步一致）。归我们。")], "PLAN K-083 已修那一行"))], "PLAN K-083 已修那一行写上合并后的回测", PP)
L130 = line_at(SA, PP, "- [ ] 第 43 轮（进行中）：")
N130 = fix(L130, [("- [ ] 第 43 轮（进行中）：", "- [x] 第 43 轮（收尾）："), ("合并和合并后的回测另记。归我们。", "PR #77 合并（" + T(MC) + "），合并后的回测和入库的验收清单整遍重跑通过（证据 m35）。归我们。")], "PLAN 第 43 轮一行")
assert N130.count(T(MC)) == 1
plan = fwd(plan, [(L130, N130)], "PLAN 第 43 轮一行打勾", PP)
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
KP = "| " + T("python3 -m pytest -q scripts/tests") + " |"
old = line_at(SA, AP, KP)
NEWP = fix(old, [
    ("478 条全过（最后一次整遍全过的是 " + T(PM) + "，那时还是 470 条，见下；收集到的条数也是 478；", "478 条全过（最后一次整遍全过的是 " + T(MC) + "，见下；收集到的条数也是 478；"),
    ("整遍跑过的十次是：", "整遍跑过的十二次是：" + T(MC) + "（PR #77 的合并提交，在它的干净检出上；树和 " + T(SH) + " 的相同）：" + T(PYS) + "（" + T(M35 + "pytest.txt") + "）；" + T("a8f2b8ca") + "（PR #77 的第五个提交，在它的干净检出上；合并前的预跑）：478 passed, 11 subtests passed in 216.40s (0:03:36)（同上的 " + T("pre-merge-pytest.txt") + "）；"),
    ("，478 条的整遍全过等合并提交上的回测）", "；478 条的整遍在 " + T(MC) + " 上跑过，见本格开头）"),
], "ACCEPTANCE pytest 一行")
assert NEWP.count(" | ") == old.count(" | ") and NEWP.count(BT) % 2 == 0 and T("ui_footprint_goto_team_test.py") + " 16 条" in NEWP
acc = fwd(acc, [(old, NEWP)], "ACCEPTANCE pytest 一行加上合并提交上的 478 passed", AP)
KA = "| 入库的验收清单 " + T("m15-wait-window-2026-12-09/scripts/accept.sh")
old = line_at(SA, AP, KA)
assert old.endswith("合并之后没有重跑）。 |"), old[-40:]
NEWA = old[:-len(" |")] + "；PR #77 合并之后（在 " + T(MC) + " 的干净检出上，" + ACT0 + "–" + ACT1 + "；第 11、12 步 clone 的是公开仓库当时的主干，克隆到的就是合并提交）：14 步一致、0 步不一致，" + ACEND.split(" 代理口")[0] + "，代理口和调试口都没有监听；第 1 步全量 " + T(S1P.group(0)) + "；第 7 步 RESULT: PASS（合并之后跑了两遍，都是；改后的判据脚本第一次跟着整遍清单在界面上跑是第一遍，" + S7F + " 秒）。证据 " + T(M35 + "accept/") + "。" + " |"
assert NEWA.count(" | ") == old.count(" | ")
acc = swapline(acc, old, NEWA, "ACCEPTANCE 验收清单一行加上合并提交上的整遍重跑")
ROW35 = "| " + T("m35-post-merge-77-2026-12-12") + " | PR #77 合并后的回测（在合并提交的干净检出上；全量、model_check、三个文档守卫、m34 的核对脚本、m1 到 m34 的清单）；入库的验收清单在合并提交上整遍重跑（14 步一致，第 7 步 RESULT: PASS） | 0.4.7（repo " + MC + "） |"
assert ROW35.count(" | ") == 2 and ROW35.endswith(" |")
acc = insert_after(acc, "| " + T("m34-k083-2026-12-12") + " |", [ROW35], "ACCEPTANCE §4 加 m35 一行")
out[AP] = acc

# ---------------- KNOWN-ISSUES
ki = out[KI]
K3 = line_at(SA, KI, "| K-083 |")
assert K3.endswith("改后 R3 OK（" + T("work/p10-product-polish/evidence/m34-k083-2026-12-12/") + "） |"), K3[-80:]
KI3 = K3[:-len(" |")] + "。合并之后（" + T(MC) + "）入库的验收清单整遍重跑 14 步一致，第 7 步 RESULT: PASS（" + T(M35) + "）" + " |"
assert KI3.count(" | ") == 2
ki = swapline(ki, K3, KI3, "KNOWN-ISSUES K-083 留档行写上合并后的整遍重跑")
out[KI] = ki

# ---------------- 更新说明
rn = out[RP]
TITLE = "## 2026-12-12 · PR #77（第 43 轮：K-083 修完、证据 m33 和 m34、两次只读审查）合并后的回测；入库的验收清单在合并提交上重跑"
if TITLE in rn:
    note("已有", "更新说明 PR #77 一节")
else:
    ls = rn.split(NL)
    i = [k for k, l in enumerate(ls) if l.startswith("## ")]
    assert i, "更新说明里没有二级标题"
    block = [TITLE, "",
             "- **对你的影响**：没有变化。产品代码、安装器、教程、插件都没动；这一笔只动证据和文档。",
             B("- **改了什么**：PR #77 合并进主线（合并提交 ¤" + MC + "¤）：K-083 的修复和它的测试、两份证据页（m33、m34）、两次审查的结论和处置。"),
             B("- **怎么确认的**：在合并提交的干净检出上全量 ¤" + PYS + "¤、model_check " + MCS + "、三个文档守卫 " + GSUM + "、入库的核对脚本 PASS；入库的验收清单按新人的路整遍重跑（合并之后跑了两遍），都是 14 步一致、0 步不一致（第 7 步 RESULT: PASS——改后的判据脚本第一次跟着整遍清单在界面上跑就是第一遍；第 11、12 步克隆到的就是合并提交）（¤" + M35 + "¤）。"),
             "- **没做的**：演示 3 遍、20 单元这一轮没有重跑（PR #77 没动它们的判据；第 42 轮在 " + PM + " 上的那一遍在 m33 里）；主工作区还没有快进；PR #29（Windows 11 真机实测的交付）要不要并主线，等用户答复。", ""]
    for l in block: even_bold(l, "更新说明 PR #77 一节")
    ls[i[0]:i[0]] = block
    rn = NL.join(ls)
    note("新加", "更新说明 PR #77 一节")
NK = "- **没做的**：入库的验收清单没有在改后的提交上整遍重跑，合并提交上的全量和清单重跑等合并之后；"
old = line_at(SA, RP, NK)
NEWK = "- **没做的**：演示 3 遍、20 单元这一轮没有重跑（见上面 PR #77 那一节）；" + T("ae0bedae") + " 上全量 1 failed（ACCEPTANCE 的 pytest 行没跟上测试条数，第四个提交改掉；合并提交上 478 条全过）；主工作区还没有快进；PR #29（Windows 11 真机实测的交付）要不要并主线，等用户答复。"
assert old.endswith("等用户答复。") and "第四个提交改掉；只读审查之后又多了 3 条测试" in old, old[-120:]
rn = swapline(rn, old, NEWK, "更新说明 K-083 一节的「没做的」改准")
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
