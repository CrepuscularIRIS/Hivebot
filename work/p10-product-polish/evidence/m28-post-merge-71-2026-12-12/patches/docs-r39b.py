#!/usr/bin/env python3
"""演示 3 遍、K-079 实测之后，把结果写进各份文档（第 39 轮第二笔）。接在 docs-r39a.py 后面跑。
用法：python3 docs-r39b.py <仓库> [--write] [--strict-first]
数都从 m28 这一页收进来的文件里读（demo.out、steps/00-clone.txt、run-N/main-path.txt、clone-head.txt、k079/summary.txt、
k079/real-summary.txt），不手写。
要改的整行先从 ea2e08fb（第一笔）里取出来（line_at），要换掉的旧句子用起止短语从那一行里切（cut），整句不手抄。
新加的：work/LOG.md 第 39 轮小节后面四段、小节标题换成带 PR 号的；幻觉日志 H-218；ACCEPTANCE 的 AC-8 一行、AC-8 那一节一条、
§4 证据索引十行；KNOWN-ISSUES 里 K-079 从「还没修的」挪到「已经修掉的」；PLAN 两条；更新说明那一节五条。
跑几遍结果都一样；出口逐个文件打印「内容变了／没变」。核对它的是 verify-r39.sh（和 docs-r39a.py 串起来，四个旧状态起跑，
八个文件逐字节相同）。"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
M28 = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/"
TICK_M28 = BT + M28 + BT
MERGE = "1f3f874c"
S4 = "ea2e08fb"       # 第一笔；要改的行从它里面取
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
    for rev in (S4,):
        c = [at(rev, path).count(o) for o, _ in pairs]
        k = sum(1 for x in c if x == 1)
        assert k == 1, ("锚点对不上：在 " + rev + " 的 " + path + " 里，正好出现一次的旧文本有 " + str(k) + " 个（" + what + "）", c)
    for o, n in pairs:
        if s.count(o) == 1:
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
    return fwd(s, [(line_at(S4, path, key), final)], what, path)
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

# ---------------- 数（都从 m28 里的文件读）----------------
def demo_facts(name):
    o = rd(M28 + name + "/demo.out")
    m = re.search(r"RESULT: ([A-Z]+) on DS-Bot ([0-9.]+) × ([0-9]+)（repo ([0-9a-f]+)；", o)
    t = re.search(r"TIMES clone=([0-9.]+) 秒；各遍合计（秒）：第1 遍=([0-9.]+) 第2 遍=([0-9.]+) 第3 遍=([0-9.]+)；从开始到结束 ([0-9.]+) 秒", o)
    rc = re.search(r"demo rc=(\d+) (\d\d:\d\d:\d\d)", o)
    start = re.search(r"demo start (\d\d:\d\d:\d\d)", o)
    clone = rd(M28 + name + "/steps/00-clone.txt").strip()
    headtxt = rd(M28 + name + "/clone-head.txt")
    head = re.search(r"HEAD ([0-9a-f]{40})", headtxt).group(1)
    repos = [re.search(r"RESULT: ([A-Z]+) on DS-Bot ([0-9.]+)（repo ([0-9a-f]+)；", rd(M28 + name + "/run-%d/main-path.txt" % i)).group(3) for i in (1, 2, 3)]
    bad = len([l for l in o.split(NL) if re.search("FAIL|WARN|注意|失败", l)])
    f = dict(verdict=m.group(1), n=int(m.group(3)), repo=m.group(4), clone_s=t.group(1), sum3=(t.group(2), t.group(3), t.group(4)), total=t.group(5),
             rc=int(rc.group(1)), end=rc.group(2), start=start.group(1), clone=clone, head=head, repos=repos, bad=bad)
    assert f["verdict"] == "PASS" and f["n"] == 3 and f["rc"] == 0 and f["bad"] == 0, f
    assert head.startswith(MERGE) and head.startswith(f["repo"]) and head.startswith(f["clone"]) and all(head.startswith(x) for x in repos), f
    return f
PUB, LOC = demo_facts("demo-public"), demo_facts("demo-local")
HEAD_CLONE = (" 都是 " if PUB["head"] == LOC["head"] else " 分别是 ") + BT + PUB["head"] + BT + ("（是同一个提交）" if PUB["head"] == LOC["head"] else " 和 " + BT + LOC["head"] + BT)
NPNG = sum(len([x for x in fs if x.endswith(".png")]) for _, _, fs in os.walk(R + "/" + M28))
assert NPNG == 48, NPNG
KS = rd(M28 + "k079/summary.txt").strip().split(NL)
KR = rd(M28 + "k079/real-summary.txt").strip().split(NL)
KRES = [l.strip() for l in KS if l.startswith("K079 RESULT:")]
KRRES = [l.strip() for l in KR if l.startswith("K079 REAL RESULT:")]
assert len(KRES) == 1 and len(KRRES) == 1 and "令牌出现 0 行" in KRES[0] and "令牌出现 0 行" in KRRES[0], (KRES, KRRES)
KOK = [l for l in KS if l.startswith("  ") and "rc=0" in l]
KBAD = [l for l in KS if l.startswith("  ") and "rc=128" in l]
assert len(KOK) == 7 and len(KBAD) == 6, (len(KOK), len(KBAD))
KR_OK = len([l for l in KR if l.startswith("github-") and "rc=0" in l]); KR_BAD = len([l for l in KR if l.startswith("github-") and "rc=128" in l])
assert KR_OK == 2 and KR_BAD == 1, (KR_OK, KR_BAD)
T_K = re.search(r"(\d\d:\d\d:\d\d)", KS[0]).group(1)
T_KR = re.search(r"(\d\d:\d\d:\d\d)", KR[0]).group(1)

# ---------------- work/LOG.md
LP = "work/LOG.md"
log = rd(LP)
H39 = "## 2026-12-12 第 39 轮："
H39LINE = ("## 2026-12-12 第 39 轮：收第 38 轮的尾——第十二次复核入库、PR #71 合并和合并后的回测；演示 3 遍在合并后的主线上重跑；"
           "K-079 实测清楚（PR #72；证据 m28）")
N13A = ("**演示 3 遍在合并后的主线上重跑（作者，" + PUB["start"] + "–" + LOC["end"] + "）。** 演示脚本最后一次改是 bbcce844，之后只作为入库验收清单的第 12 步单遍跑过；"
        "这一轮在 main " + BT + MERGE + BT + " 的干净检出上（/tmp/bot-wt/r39demo；" + BT + "git status --porcelain" + BT + " 0 行，驱动里查到不干净就拒绝起跑）跑了两个 3 遍。"
        "公开仓库 clone（脚本默认的地址；克隆到的就是当时公开仓库的主干，短号 " + BT + PUB["clone"] + BT + "）：" + PUB["start"] + "–" + PUB["end"] + "，clone " + PUB["clone_s"] + " 秒，三遍 "
        + "、".join(PUB["sum3"]) + " 秒，从开始到结束 " + PUB["total"] + " 秒，RESULT: PASS × 3、退出码 0。"
        "本地检出 clone（DEMO_CLONE_URL 指向被测检出；短号 " + BT + LOC["clone"] + BT + "）：" + LOC["start"] + "–" + LOC["end"] + "，clone " + LOC["clone_s"] + " 秒，三遍 "
        + "、".join(LOC["sum3"]) + " 秒，从开始到结束 " + LOC["total"] + " 秒，RESULT: PASS × 3、退出码 0。"
        "两个 3 遍的输出里带 FAIL、WARN、注意、失败的行都是 0；两个 3 遍各自共用的克隆目录跑完之后 " + BT + "git rev-parse HEAD" + BT + HEAD_CLONE + "、工作区 0 个改动；"
        "每一遍主路径的结论行里记的 repo 都是被测提交。起跑和结束时 Xvfb 都是 0。原始输出和 " + str(NPNG) + " 张截图入 m28（demo-public/、demo-local/；克隆下来的仓库没收）。")
N13B = ("**K-079 实测（作者，" + T_K + " 和 " + T_KR + " 两段）。** 问题是判据脚本 clone 成功时 git 的输出原样收，远程地址带着令牌时会不会被回显。"
        "做法：本机起一个 smart HTTP 的 git 服务器（m28 的 patches/k079-server.py，转给 git http-backend；一个不要认证的 http、一个要 Basic 认证或查询串令牌的 https），"
        "用 git 2.43.0 以 13 种地址 clone，数 stdout、stderr 里令牌出现的行数（令牌是假的）；再在真的 GitHub 上对三种（地址里带 gh 的登录令牌两种——令牌只当 clone 的参数，不打印、不留文件，数完清掉工作目录；查询串里放假令牌一种）。"
        "结果（两份汇总的结论行原样是「" + KRES[0] + "」「" + KRRES[0] + "」）：本机 13 种里成功 " + str(len(KOK)) + " 种，这几种的输出里令牌出现 0 行；真 GitHub 3 种里成功 " + str(KR_OK) + " 种，输出里令牌出现 0 行。"
        "成功时 git 只打一行「Cloning into '…'...」（带 -q 时什么都不打）。失败时 git 自己去掉用户名和令牌（仓库不存在、口令不对、证书不受信任三种都这样），查询串和片段原样打印（重定向失败时「asked for」和「redirect」两行都带着；真 GitHub 上带查询串的地址直接被拒，报错原样带着）。"
        "另外两条：clone 成功之后令牌留在克隆目录的 .git/config 里（证据只收 steps/ 的输出，不收克隆目录）；地址里已经有问号时 git 请求的是「…/info/refs&service=git-upload-pack」，令牌会进服务器的访问日志。"
        "所以判据脚本不用改，K-079 关掉（挪到已知缺陷清单的「已经修掉的」里，写明是实测关掉、没改脚本）。没测的：SSH 的地址、真 HTTPS 上认查询串令牌的网关、git 2.43.0 以外的版本、submodule。证据入 m28（k079/）。")
N13C = ("**又出的错（这一笔提交之前自己查出来改掉的，没有推上去）。** H-218：文档脚本第一版漏了上一版在 9cc786c8 里换过的两行，四条路核对当场拦住；三处行内代码写坏、H-217 第一版多一格、一句恒真的断言，是读 diff 和脚本里的断言查出来的；"
        "K-079 的测试台第一版三处毛病，是看失败清单和服务器日志改掉的；往工具调用的代码串里放 shell 文本又踩了五次 dollar 加花括号（H-05、H-34、H-193 的老毛病），每次整段白跑。记在幻觉日志里。")
N13D = ("**入库和文档（第二笔）。** m28 这一页重写成四节（回测、演示 3 遍、K-079、还收了什么），由 patches/mk28.py 从输出文件和 git 里读数写出来（文件数见那一页最后一行）。"
        "改文档的脚本 docs-r39b.py 接在 docs-r39a.py 后面跑；核对它的还是 verify-r39.sh（四个旧状态先过前一个、再过这一个，八个文件逐字节相同）。"
        "ACCEPTANCE 的 AC-8 那一行和那一节、§4 证据索引补上 m19 到 m28；KNOWN-ISSUES 把 K-079 挪走；PLAN 勾上两条，加两条待做（这一轮的收尾；K-083、K-084）；更新说明那一节和幻觉日志跟着改。这一笔同样还没有请复核。")
NEWLOG13 = [N13A, N13B, N13C, N13D]
even_bold(H39LINE + NL + NL.join(NEWLOG13), "LOG 第 39 轮第二拨")
K13A, K13B, K13C, K13D = "**演示 3 遍在合并后的主线上重跑（作者，", "**K-079 实测（作者，", "**又出的错（这一笔提交之前自己查出来改掉的", "**入库和文档（第二笔）。**"
if K13A not in log:
    log = add_paras(log, NEWLOG13, "LOG 第 39 轮小节后面四段")
else:
    for key, final in zip([K13A, K13B, K13C, K13D], NEWLOG13):
        log = reline(log, key, final, "LOG 第 39 轮 " + key[2:12])
log = reline(log, H39, H39LINE, "LOG 第 39 轮小节标题")
K12A, K12B, K12C, K12D = "**第十二次复核（review-r38f", "**处置（第十二次的 2 条不阻塞", "**又出的错（第十二次复核指出）。**", "**PR #71 合并和合并后的回测（作者"
def line_with(s, key):
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (key, len(ls))
    return ls[0]
N12 = [line_with(log, k) for k in (K12A, K12B, K12C, K12D)]
tail = log.rstrip(NL).split(NL)[-17:]   # 标题 + 八段，每段前面一个空行
want = [H39LINE]
for p in N12 + [N13A, N13B, N13C, N13D]:
    want += ["", p]
assert tail == want, "LOG 最后应该是第 39 轮小节那一行标题加八段（隔空行）"
out[LP] = log

# ---------------- 幻觉日志
HP = "docs/product/AI-HALLUCINATION-LOG.md"
hl = rd(HP)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(S4, HP, VK), [("，第十二次复核之后一条；第 15 轮", "，第十二次复核之后一条，写第 39 轮的证据页时一条；第 15 轮")], "版本行"), "幻觉日志版本行")
H218 = ("| H-218 | 第 39 轮第一笔和第二笔之间 | 工具误用 | 一批提交之前自己查出来的小错，没有推上去：(1) 文档脚本 docs-r39a.py 第一版漏了上一版在 9cc786c8 里换过的两行（H-213 那一行、更新说明「作者的更正」那一条的条数），从旧状态起跑的产物和从 9cc786c8 起跑的不同——verify-r39.sh 的四条路核对当场拦住；"
        "(2) 三处行内代码写坏（反引号后面又接了斜杠，/reviews/ 写在反引号外面），是读 diff 查出来的；(3) H-217 第一版写成 9 格（主表是 8 格），脚本里数竖线的断言拦住；(4) 一句恒真的断言（or True）；(5) K-079 的测试台第一版三处毛病（查询串的请求行没分开认、带片段的地址把服务器弄崩、-q 的位置认错），看失败清单和服务器日志改掉；"
        "(6) 往工具调用的代码串里放 shell 文本，五次踩到 dollar 加花括号，每次整段解析失败、白跑一次 "
        "| 新写的文档脚本没有先对着「上一版换过哪些行」过一遍就跑核对；行内代码是拼出来的字符串，写完没有通读；载体上的老毛病（H-05、H-34、H-193）又犯 "
        "| 作者自己：四条路核对、读 diff、脚本里的断言、K-079 的失败清单和服务器日志 "
        "| (1) 把那两行也纳入脚本；(2)(3)(4) 逐处改掉，给脚本加两道自查（这一轮写的文字里反引号后面不许紧跟斜杠；加粗记号成对）；(5) 改服务器和驱动；(6) 没有改掉，只能每次写之前先想一遍。四条路核对和「新写的段落末尾逐行比」留下来（verify-r39.sh）；「反引号后面不接斜杠」只钉了这一轮的几段文字，不通用；载体的问题又记一条，仍然没有落成工具 "
        "| work/LOG.md 第 39 轮「又出的错」 |")
assert H218.count("|") == 9, H218.count("|")
if "| H-218 |" not in hl:
    hl = insert_after(hl, "| H-217 |", [H218], "H-218")
else:
    hl = reline(hl, "| H-218 |", H218, "H-218")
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
bump("工具误用", (76,), 77)      # H-218
rows = [l for l in hl.split(NL) if re.match("[|] H-[0-9]+ [|]", l)]
cats = 0
for label in ("误操作", "事实记错", "结论下早了", "判据写错", "工具误用"):
    r = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(r) == 1, label
    cats += int(r[0].rsplit("|", 2)[-2].strip())
assert len(rows) == cats == 218, (len(rows), cats)
for l in rows:
    if l.startswith(("| H-217 |", "| H-218 |")):
        assert l.count("|") == 9, ("格数", l[:10], l.count("|"))
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), cats))
out[HP] = hl

# ---------------- ACCEPTANCE
AP = "docs/product/ACCEPTANCE.md"
ac = rd(AP)
R8 = "| AC-8 演示 |"
ac = swap(ac, AP, R8, fix(line_at(S4, AP, R8), [("三遍各 146.7、137.5、131.7 秒 |",
        "三遍各 146.7、137.5、131.7 秒。第 39 轮在合并后的主线 " + BT + MERGE + BT + " 上又跑了两个 3 遍（公开仓库 clone、本地检出 clone），都是 PASS × 3、退出码 0（" + BT + "m28-post-merge-71-2026-12-12/" + BT + "） |")], "AC-8 那一行"), "ACCEPTANCE AC-8 那一行")
B8 = ("- 之后在合并后的主线上又连跑过（第 39 轮，2026-12-12，被测 " + BT + MERGE + BT + "）：公开仓库 clone 一遍 " + BT + "RESULT: PASS × 3" + BT + "，三遍 " + "、".join(PUB["sum3"]) + " 秒，clone "
      + PUB["clone_s"] + " 秒，整次 " + PUB["total"] + " 秒；本地检出 clone 一遍 " + BT + "RESULT: PASS × 3" + BT + "，三遍 " + "、".join(LOC["sum3"]) + " 秒，整次 " + LOC["total"] + " 秒；两个都是退出码 0，没有人工步骤。证据 "
      + TICK_M28 + "（作者跑的；驱动是那一页的 " + BT + "patches/demo39.sh" + BT + "，跑的就是上面那条命令，本地检出那一遍设了 " + BT + "DEMO_CLONE_URL" + BT + " 指向被测检出）。")
AC8L = line_at(S4, AP, "- 读数：" + BT + "RESULT: PASS × 3")
ac = insert_after(ac, AC8L, [B8], "ACCEPTANCE AC-8 那一节加一条")
INDEX = [("m19-newcomer-walk-2026-12-10", "AC-1（第 33 轮：没见过这个项目的人只照文档装了一遍）", None),
         ("m20-newcomer-walk-2-2026-12-10", "AC-1（第 34 轮：第二个没见过这个项目的人照改过的文档又走了一遍）", None),
         ("m21-independent-rerun-2026-12-10", "AC-5 连续 20 单元、AC-6、AC-8（第 35 轮：换一个人从头复跑；20 单元、卸载还原通过，演示 3 遍不通过）", "f6c84a93"),
         ("m22-criteria-race-fix-2026-12-10", "AC-5（20 单元）；K-067、K-068（判据的竞态，第 36 轮查清修掉之后重跑）", "b73afb84"),
         ("m23-post-merge-regression-2026-12-11", "第 36 轮合并后回测（PR #66；13 步一致，第 07 步不过是因为判据读早了）", "eadd656d"),
         ("m24-criteria-residue-2026-12-11", "K-069 到 K-074（判据的残留和收尾，第 37 轮）；入库的验收清单 14 步一致（分支上）", "5127bdde"),
         ("m25-post-merge-regression-2026-12-11", "第 37 轮合并后回测（PR #68；14 步一致）", "6ba1f245"),
         ("m26-clone-source-2026-12-11", "K-075、K-078（判据，第 38 轮）；入库的验收清单九遍（最后一遍 14 步一致）", "d22d100f 起，各遍记在那一页"),
         ("m27-post-merge-regression-2026-12-11", "第 38 轮合并后回测（PR #70；14 步一致，从公开仓库克隆）；日志提交 PR #71 的复核结论（第七到第十二次）", "5b53606"),
         ("m28-post-merge-71-2026-12-12", "第 39 轮：PR #71 合并后的回测；AC-8 演示 3 遍在合并后的主线上重跑（两个 3 遍都通过）；K-079 实测清楚、关掉", MERGE[:7])]
E = "work/p10-product-polish/evidence/"
NEWIDX = []
for d, what, ver in INDEX:          # 第三列里的提交短号必须在那一页的 README 里找得到
    txt = rd(E + d + "/README.md")
    if ver is None:
        cell = "0.4.7（提交号见那一页）"
    else:
        assert ver.split()[0] in txt, (d, ver)
        cell = "0.4.7（repo " + ver + "）"
    NEWIDX.append("| " + BT + d + BT + " | " + what + " | " + cell + " |")
assert all(l.count("|") == 4 for l in NEWIDX)
ac = insert_after(ac, "| " + BT + "m10-auto-update-trap-2026-12-09" + BT + " |", NEWIDX, "ACCEPTANCE §4 证据索引补 m19 到 m28")
out[AP] = ac

# ---------------- KNOWN-ISSUES：K-079 从「还没修的」挪到「已经修掉的」
KP = "docs/product/KNOWN-ISSUES.md"
ki = rd(KP)
ki = swap(ki, KP, "更新到 2026-12-1", fix(line_at(S4, KP, "更新到 2026-12-1"), [("第六次复核之后新增 K-084），基座 DS-Bot", "第六次复核之后新增 K-084；第 39 轮把 K-079 实测清楚，关掉），基座 DS-Bot"), ("更新到 2026-12-12（第 37 轮、第 38 轮；", "更新到 2026-12-12（第 37 轮、第 38 轮、第 39 轮；")], "KI 抬头"), "KNOWN-ISSUES 抬头")
K079_NEW = ("| K-079 | 判据脚本 clone 成功时，git 的输出原样收进走查或演示的 " + BT + "00-clone.txt" + BT + "：远程地址带着令牌时 git 会不会把地址回显出来，一直没有实测 "
            "| 实测关掉，没改脚本（第 39 轮，" + TICK_M28 + "k079/）：本机 smart HTTP/HTTPS 13 种、真 GitHub 3 种。clone 成功时 git 不回显地址里的令牌（输出里令牌 0 行）；"
            "失败时 git 自己去掉用户名和令牌，查询串和片段原样打印——判据脚本现在的处理（这几种地址失败时不收 git 的报错）是对的。没测的：SSH 的地址、git 2.43.0 以外的版本 |")
assert K079_NEW.count("|") == 4, K079_NEW.count("|")
old79 = [l for l in ki.split(NL) if l.startswith("| K-079 |")]
assert len(old79) == 1, old79
if "实测关掉" in old79[0]:
    note("已有", "K-079 挪到「已经修掉的」")
else:
    ls = [l for l in ki.split(NL) if not l.startswith("| K-079 |")]
    last = max(i for i, l in enumerate(ls) if l.startswith("| K-"))
    assert ls[last].startswith("| K-082 |"), ls[last][:12]
    ls.insert(last + 1, K079_NEW)
    ki = NL.join(ls)
    note("新加", "K-079 挪到「已经修掉的」")
out[KP] = ki

# ---------------- PLAN
PP = "work/p10-product-polish/PLAN.md"
pl = rd(PP)
P79 = "- [ ] K-079（第 38 轮返修时记）"
pl = swap(pl, PP, P79, fix(line_at(S4, PP, P79), [
    ("- [ ] K-079（第 38 轮返修时记）：", "- [x] K-079（第 38 轮返修时记，第 39 轮实测清楚、关掉，没改脚本）："),
    ("归我们；要实测得有一个远程的、带令牌的仓库。", "归我们。第 39 轮实测（作者；本机起 smart HTTP/HTTPS 服务器做 13 种，真 GitHub 上再对 3 种；" + TICK_M28 + "k079/）：clone 成功时 git 不回显地址里的令牌（输出里令牌 0 行）；失败时 git 自己去掉用户名和令牌，查询串和片段原样打印——判据脚本现在的处理是对的。没测的：SSH 的地址、git 2.43.0 以外的版本。")], "PLAN K-079"), "PLAN K-079 那一条")
PB = "- [ ] 第 39 轮（进行中）："
PBNEW = ("- [x] 第 39 轮：(a) 演示 3 遍在合并后的主线 " + BT + MERGE + BT + " 的干净检出上重跑——两个 3 遍（默认的公开仓库 clone：三遍 " + "、".join(PUB["sum3"]) + " 秒；DEMO_CLONE_URL 指向被测检出：三遍 " + "、".join(LOC["sum3"])
         + " 秒）都是 PASS × 3、退出码 0；" + "(b) K-079 实测清楚，关掉。证据 " + TICK_M28 + "。归我们。")
pl = swap(pl, PP, PB, PBNEW, "PLAN 第 39 轮那一条")
PLAN_OPEN = ["- [ ] 第 39 轮的收尾：PR #72 请只读复核、处置，合并，合并后回测。归我们。", "- [ ] K-083、K-084 记着没修。归我们。"]
pl = insert_after(pl, PBNEW, PLAN_OPEN, "PLAN 第 39 轮收尾、K-083、K-084 两条")
out[PP] = pl

# ---------------- RELEASE-NOTES：最上面那一节
RP = "docs-public/RELEASE-NOTES.md"
rn = rd(RP)
rn = swap(rn, RP, "## 2026-12-12 · 第 38 轮的日志和证据入库", "## 2026-12-12 · 第 38 轮的日志和证据入库（PR #71）；合并后的回测；演示 3 遍在合并后的主线上重跑；K-079 实测清楚", "更新说明标题")
rn = swap(rn, RP, "- **改了什么**：第 38 轮合并后的回测证据页",
          "- **改了什么**：第 38 轮合并后的回测证据页（m27）和日志提交的只读审查结论（第七到第十二次）入库；第十二次指出的两处小地方改掉（m26 的 README 文件表里一行的范围；另一处在 PR #71 的正文里，不占提交）。第 39 轮的新证据页 m28：PR #71 合并后的回测、演示 3 遍在合并后的主线上重跑、K-079 实测。产品代码、安装器、教程、判据脚本都没动。", "更新说明「改了什么」")
rn = swap(rn, RP, "- **重跑**（作者）：PR #71 合并之后",
          "- **重跑**（作者）：PR #71 合并之后，主工作区（合并提交 " + BT + MERGE + BT + "，带着另一个会话没提交的改动）全量 457 passed, 7 subtests passed in 218.91s (0:03:38)，" + BT + "model_check" + BT + " pass=15 fail=0。"
          "演示 3 遍在 " + BT + MERGE + BT + " 的干净检出上又跑了两个 3 遍：默认的公开仓库 clone 一遍（" + PUB["start"] + "–" + PUB["end"] + "，clone " + PUB["clone_s"] + " 秒，三遍 " + "、".join(PUB["sum3"]) + " 秒）和本地检出 clone 一遍（"
          + LOC["start"] + "–" + LOC["end"] + "，三遍 " + "、".join(LOC["sum3"]) + " 秒），都是 RESULT: PASS × 3、退出码 0，没有人工步骤。入库的验收清单、20 单元没有重跑：判据脚本和被测产品都没变（上一次合并后的结果见下一节的「重跑」）。", "更新说明「重跑」")
rn = swap(rn, RP, "- **证据**：" + BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/",
          "- **证据**：" + BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/" + BT + "（PR #70 合并后的回测、日志提交的六份复核结论 recheck-7 到 recheck-12）、" + TICK_M28 + "（PR #71 合并后的回测、演示 3 遍、K-079 实测）。", "更新说明「证据」")
rn = swap(rn, RP, "- **作者的更正**：AI 幻觉日志在上一节之后又新增一条",
          "- **作者的更正**：AI 幽灵日志在上一节之后又新增一条（H-217：PR 正文更正里的引文不是提交说明的原文，证据页文件表里一行的范围写旧一档）；写第 39 轮的证据页时又新增一条（H-218：文档脚本第一版漏了上一版换过的两行、几处行内代码写坏、测试台三处毛病，都是提交之前自己查出来改掉的），现在共 218 条。".replace("幽灵", "幻觉"), "更新说明「作者的更正」")
rn = swap(rn, RP, "- **没做的**：演示 3 遍在演示脚本最后一次改",
          "- **没做的**：入库的验收清单、20 单元没有重跑（代码没动）；带令牌的地址只测了 HTTP/HTTPS，SSH 的地址没有测（K-079 那一页里写明）；这一笔的改动还没有请复核。", "更新说明「没做的」")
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
