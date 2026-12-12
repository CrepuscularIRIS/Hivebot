#!/usr/bin/env python3
"""第 43 轮的第二个文档提交（PR #77 第四个提交）：K-083 修完的记录、证据页 m34 的索引、KNOWN-ISSUES 里 K-083 挪到第三节留档；H-257 到 H-259。
要改的行从 SA（ae0bedae，K-083 的改法那个提交）里取；m34 要先重出；数从 m34 的文件里读。
用法：docs-r43b.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "ae0bedae"       # 要改的行从它里面取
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
MC, MC1, TESTC, FIX, BASE = "80aeb909", "e010848e", "faa6dbdf", "ae0bedae", "80aeb909"      # 主线、第一个提交（实走时被测的脚本）、第二个、第三个
R34 = m34("README.md")
assert "## 4. 测试：先红后绿，变异" in R34 and T("pytest-full.txt") in R34 and T("case3/after-run.out") in R34      # m34 要先重出
REDL = m34("mut/red.txt").rstrip(NL).split(NL)
REDN = sum(1 for l in REDL if l.startswith("FAILED")); REDS = [l for l in REDL if " passed" in l or " failed" in l][-1]
MUTN = {n: sum(1 for l in m34("mut/mut-" + str(n) + ".txt").rstrip(NL).split(NL) if l.startswith("FAILED")) for n in range(5)}
assert REDN == 6 and REDS.startswith("6 failed, 27 passed") and [MUTN[n] for n in range(5)] == [0, 3, 3, 2, 1], (REDN, REDS, MUTN)
PYL = m34("pytest-full.txt").rstrip(NL).split(NL)
PTOT2 = [l for l in PYL if re.match(r"^\d+ (failed|passed)", l)][0]
assert PTOT2 == "1 failed, 474 passed, 11 subtests passed in 233.88s (0:03:53)", PTOT2
assert PYL[0].startswith("repo: " + FIX + " ; 起跑 12:26:32") and PYL[-1].startswith("pytest rc=1 收 12:30:27"), (PYL[0], PYL[-1])
FPB = m34("footprint/before-run.out").rstrip(NL).split(NL); FPA = m34("footprint/after-run.out").rstrip(NL).split(NL)
B3 = [l for l in FPB if l.startswith("R3 FAIL: ")][0]; A3 = [l for l in FPA if l.startswith("R3 OK: ")][0]
assert "RESULT: FAIL" in FPB and "RESULT: PASS" in FPA and FPB[-1] == "footprint(before) rc=1 12:17:53" and FPA[-1] == "footprint(after) rc=0 12:18:33"
B1 = [l for l in FPB if l.startswith("R1 OK: ")][0]; B2 = [l for l in FPB if l.startswith("R2 OK: ")][0]
A1 = [l for l in FPA if l.startswith("R1 OK: ")][0]; A2 = [l for l in FPA if l.startswith("R2 OK: ")][0]
for p in (LP, PP, AP, RP, HP, KI):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
assert [l for l in log.split(NL) if l.startswith("## ")][-1].startswith("## 2026-12-12 第 43 轮"), "第 43 轮这一节应该排在最后"
K1 = B("**K-083 修完（第 43 轮，PR #77 的第二个、第三个提交）。** K-083 是第 38 轮第四次复核之后记下的：验收清单第 7 步的 goto_team 里测试没钉住的两处、假探针的计数文件写死在 /tmp，以及一处没有试过的——设置窗重新开在 Team 页上、成员 Bot 又正好叫「Team」。"
      "第二个提交 ¤" + TESTC + "¤ 钉住前两处（测试 8 → 11 条），计数文件改放 Python 的临时目录。第三处在 0.4.7 的真界面上实走到了：隔离 home 是 11:51 用 fresh-boot 建的（成员 Chief、TeamTools），实走脚本用和主路径走查同一双手在界面上又建了一个名字正好叫「Team」的成员——这个名字不拦。"
      "改前（¤" + MC1 + "¤ 的脚本，12:15:01–12:15:27）的 goto_team 到整个页面上找「第一行正好是 Team」的可见的钮、取最后一个；这样的钮有三处：侧栏里它的会话行、设置窗左栏的 Team 那一项、Overview 页上它的卡片。取最后一个取到的是那张卡片，点过去开的是「Team」这个 Bot 的详情页，标题也是 Team，成功的条件就成立——三次调用都回 0：第一、三次之后停在详情页上，第二次之后停在真的 Team 页。"
      "在界面上真跑第 7 步（成员名传 TeamTools）：R1、R2 OK，R3 FAIL，报的是「" + B3[len("R3 FAIL: "):B3.index("——先核对前提")] + "……」——报错了原因（12:17 收，rc=1）。")
K2 = B("**改法和测试（第三个提交 ¤" + FIX + "¤）。** 三处：goto_team 找钮、认成功都只在设置窗自己的左栏里找（0.4.7 实测左栏是 ¤nav.bt-settings-nav¤、当前页的钮带 ¤aria-current=\"page\"¤）；open_settings 里等左栏出现的那一条也只在左栏里找。m2 的 SHA256SUMS 里那一行跟着改。"
      "测试先红后绿：¤ui_footprint_goto_team_test.py¤ 11 → 13 条（找钮和认成功的两条页面表达式交给 node、配一个照 0.4.7 真界面结构搭的假页面求值），¤page_wait_test.py¤ 加两种情形（条数不变，20 条）。"
      "对着没改的脚本 6 条红——当时先看到的是 5 条：¤page_wait_test.py¤ 那一条第一版按选择器里的字认行，变异实跑时没红，改成按等的是哪个钮认之后才红（¤" + M34 + "mut/mut-4-first.txt¤）；那一遍 5 条红的输出当时没有单独留文件，入库的 ¤mut/red.txt¤ 是事后重做的。"
      "五个变异都红（找钮退回整页找 3 条、成功退回按标题判 3 条、不认 aria-current 2 条、等左栏那一条退回整页找 1 条）。"
      "改后（同一个工作区里带着还没提交的改法，12:15:52–12:16:18）三次调用都停在真的 Team 页；第 7 步 R1、R2、R3 OK，rc=0（12:18 收）。证据页 m34（¤" + M34 + "¤）：实走的输出和七张截图、第 7 步改前改后的输出、变异、全量，数都由 ¤patches/mk34.py¤ 从文件和 git 里读；三处改法在 ¤80aeb909¤ 的那一份上重放，得到的就是 ¤" + FIX + "¤ 的那一份，入库脚本每跑一遍都核对。")
K3 = B("**全量和没做的。** ¤" + FIX + "¤ 的干净检出上全量 ¤" + PTOT2 + "¤（12:26:32–12:30:27；¤" + M34 + "pytest-full.txt¤）：挂的是核对 ACCEPTANCE 那一行的守卫——测试多了 5 条，pytest 那一行还写着 470 和 8 条，按设计拦住了；第四个提交（这一笔文档）改掉。"
      "那一行在 ¤" + TESTC + "¤ 上就已经对不上了：那个提交是从别的分支 cherry-pick 过来的，当时只跑了它自己那一个测试文件。这一遍起跑时负载 13.68、收时 19.50，比平时的 216–219 秒慢——起跑之前没有先看负载，和「负载高时暂停全量」的约定不符，记在这里。"
      "入库的验收清单没有在改后的提交上整遍重跑（只在同一个 home 上单独跑了第 7 步），合并提交上的全量和清单重跑等合并之后。")
K4 = B("**作者的三处错（H-257 到 H-259）。** (1) 第二遍实走（12:00:55–12:02:33，第一遍走通的那一次；那一遍设置窗的引导框没点掉，goto_team 点不到东西，停在 Overview 上也回 0）的输出和截图，被第三遍（入库的那一遍）用同一个输出目录先 rm -rf 删掉了，没有入库（H-257）——所以让改前回 0 的其实有两条路，m34 的读数记的是第二条。"
      "(2) 第三个提交的说明把回 0 的原因写成「条件在 Overview 上成立」，那一遍其实是点到了卡片、进了详情页（H-258；提交说明已推送，不回改，m34 和这里写准）。(3) 幻觉日志版本行的「凌晨」没跟上表里已经记到的 12-12 上午（H-259）。")
for _k, _n in ((K1, "K1"), (K2, "K2"), (K3, "K3"), (K4, "K4")): even_bold(_k, _n)
if any(l.startswith("**K-083 修完（第 43 轮，PR #77 的第二个、第三个提交）。**") for l in log.split(NL)):
    note("已有", "LOG 第 43 轮 K-083 四段")
    assert log.rstrip(NL).endswith(line_with(log, "**作者的三处错（H-257 到 H-259）。**")), "第 43 轮这一节的最后一段应该是「作者的三处错」"
else:
    assert log.rstrip(NL).endswith(line_with(log, "**入库（作者，第 43 轮第一笔）。**")), "第 43 轮这一节最后一段、也是文件的最后一段，应该是「入库（作者，第 43 轮第一笔）」"
    log = add_paras(log, [K1, K2, K3, K4], "LOG 第 43 轮 K-083 四段")
    assert log.rstrip(NL).endswith(line_with(log, "**作者的三处错（H-257 到 H-259）。**"))
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
WHEN = "第 43 轮 K-083 实走到之后、写证据页 m34 时自己查出"
ROWS = [
    "| H-257 | " + WHEN + " | 工具误用 | 第二遍实走（12:00:55–12:02:33，第一遍走通的那一次）的输出和截图放在 /tmp/r43-run/k083/out/case3-before/；改脚本之后第三遍用同一个输出目录、先 rm -rf 再跑，第二遍的原件被删了 "
    "| 那是设置窗的引导框没点掉的一遍：goto_team 点不到任何东西、停在 Overview 上也回 0（Overview 上「Team」那一节的小标题就让成功的条件成立）。那一遍的读数和作者当时打开看过的两张截图只留在当时的会话里，没有入库 "
    "| 写 m34 的 README 要引第一遍的读数时去找文件，找不到 | m34 如实写明这一遍没有入库，读数记的是点掉了引导框的第三遍（点到了卡片、进了详情页）；以后实走每一遍换一个输出目录，不删上一遍 | " + M34 + "README.md 第 1 节 |",
    "| H-258 | " + WHEN + " | 事实记错 | 第三个提交（" + FIX + "）的说明写：成功的条件「在 Overview 上就成立（那一节的小标题就是 Team），所以回 0——三次调用都回 0，设置窗两次停在「Team」这个 Bot 的详情页上」 "
    "| 点掉了引导框的那一遍里，回 0 是因为点到了 Overview 上的卡片、进了「Team」这个 Bot 的详情页——详情页的标题也是 Team；「停在 Overview 上也成立」是第一遍（引导框挡着、没点到）的机制。两条路都让它回 0，提交说明把第二条记到了第一条头上 "
    "| 写 m34 的 README 时对着截图和 page 读数逐次核对 | 提交说明已推送，不回改；m34 的 README 和 work/LOG.md 按两条路写准（KNOWN-ISSUES 的留档行只记第二条：界面上真跑第 7 步走的就是它） | " + FIX + " 的提交说明；" + M34 + "README.md 第 1 节 |",
    "| H-259 | " + WHEN + " | 事实记错 | 幻觉日志版本行写「本表覆盖到 2026-12-12 凌晨」，第 42 轮的条目（12-12 上午记的）已经在表里，开头的时段没跟着改 "
    "| 表里记到 12-12 中午；守卫只比到日（test_hallucination_log_is_not_claimed_to_stop_before_the_last_logged_round），拦不住时段词 "
    "| 给第 43 轮的条目找版本行里该加的位置时读到 | 版本行改成「中午」，枚举里加上第 43 轮的三条；守卫没有改（只比到日是有意的） | 本表版本行 |",
]
for l in ROWS:
    assert l.count(" | ") == 7 and l.endswith(" |"), (l[:12], l.count(" | "))
if "| H-257 |" not in hl:
    hl = insert_after(hl, "| H-256 |", ROWS, "H-257 到 H-259")
else:
    note("已有", "H-257 到 H-259")
    for l in ROWS: assert NL + l + NL in hl, l[:12]
hl = bump(hl, "事实记错", (55,), 57)
hl = bump(hl, "工具误用", (81,), 82)
VK = "> **版本行**"
vl = line_at(SA, HP, VK)
assert "本表覆盖到 2026-12-12 凌晨（" in vl and "第八个提交的复查之后三条；第 15 轮" in vl, vl[-60:]
hl = fwd(hl, [(vl, fix(vl, [("本表覆盖到 2026-12-12 凌晨（", "本表覆盖到 2026-12-12 中午（"), ("第八个提交的复查之后三条；第 15 轮", "第八个提交的复查之后三条，第 43 轮 K-083 实走到之后、写证据页时三条；第 15 轮")], "版本行里的两处"))],
         "幻觉日志版本行（时段改成中午，枚举加三条）", HP)
nums = [int(re.search(r"[|] H-(\d+) [|]", l).group(1)) for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
assert nums == list(range(1, 260)), (len(nums), nums[-3:])
out[HP] = hl

# ---------------- KNOWN-ISSUES
ki = out[KI]
k3 = line_at(SA, KI, "更新到 2026-12-12（第 37 轮")
ki = fwd(ki, [(k3, fix(k3, [("更新到 2026-12-12（第 37 轮、第 38 轮、第 39 轮、第 40 轮；", "更新到 2026-12-12（第 37 轮、第 38 轮、第 39 轮、第 40 轮、第 43 轮；"),
                            ("第 40 轮修掉 K-085、钉住 K-084，两条挪到第三节留档）", "第 40 轮修掉 K-085、钉住 K-084，两条挪到第三节留档；第 43 轮在真界面上实走到 K-083 的第三处并修掉，挪到第三节留档）")], "KNOWN-ISSUES 头部的两处"))],
         "KNOWN-ISSUES 头部（轮次、末尾的枚举）", KI)
ki = drop_line(ki, "| K-083 |", "KNOWN-ISSUES 第一节去掉 K-083")
NEWK = B("| K-083 | 验收清单第 7 步的 goto_team（¤m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh¤）里测试没钉住的两处：找左栏那一项时不看「可见」、等 Team 标题时只看 h1；假探针的计数文件写死在 /tmp、不看 TMPDIR；成员 Bot 正好叫「Team」时 goto_team 在整个页面上取最后一个同名的钮，取到的是 Overview 页上它的卡片，点过去开的是那个 Bot 的详情页，第 3 项误报「界面的问题」（记着的时候最后一处写的是「没有试」，第 43 轮在 0.4.7 的真界面上实走到了） "
        "| PR #77（¤" + TESTC + "¤、¤" + FIX + "¤）：前两处钉住测试（8 → 11 条），计数文件改放 Python 的临时目录；goto_team 只到设置窗自己的左栏里找、只认左栏把 Team 标成当前页（¤aria-current=\"page\"¤），open_settings 里等左栏的那一条也只在左栏里找；测试 13 条，对着没改的脚本 6 条红，五个变异都红。同一个 home 上第 7 步改前 R3 FAIL、改后 R3 OK（¤" + M34 + "¤） |")
assert NEWK.count(" | ") == 2 and NEWK.endswith(" |")
ki = insert_after(ki, "| K-082 |", [NEWK], "KNOWN-ISSUES 第三节加 K-083 留档一行")
assert len([l for l in ki.split(NL) if l.startswith("| K-083 |")]) == 1 and ki.index("| K-083 |") > ki.index("## 三、"), "K-083 应该只留在第三节"
out[KI] = ki

# ---------------- PLAN
plan = out[PP]
o114 = line_at(SA, PP, "- [ ] K-083（第 38 轮第四次复核之后记，没修）")
N114 = B("- [x] K-083（第 38 轮第四次复核之后记，没修；第 43 轮修完）：验收清单第 7 步的 goto_team 里测试没钉住的两处（找钮时不看可见、找标题只看 h1）钉住；假探针的计数文件改放临时目录；"
        "设置窗重新开在 Team 页上且成员正好叫 Team 的那一种在第 43 轮真界面上实走到了——点错页（取到的是 Overview 上那个 Bot 的卡片），改成只到设置窗左栏里找、只认左栏的当前页（PR #77，¤" + TESTC + "¤、¤" + FIX + "¤；证据 ¤" + M34 + "¤）。见 ¤docs/product/KNOWN-ISSUES.md¤。")
o121 = line_at(SA, PP, "- [ ] K-083 记着没修（goto_team 的测试还有两处没钉住")
N121 = B("- [x] K-083 已修（PR #77 的第二个、第三个提交 ¤" + TESTC + "¤、¤" + FIX + "¤；证据 m34；合并后的回测另记）。归我们。")
o130 = line_at(SA, PP, "- [ ] 第 43 轮（进行中）：")
assert o130.endswith("K-083 的测试。归我们。"), o130[-30:]
N130 = o130[:-len("K-083 的测试。归我们。")] + B("K-083 修完（PR #77 的第二个、第三个提交 ¤" + TESTC + "¤、¤" + FIX + "¤；证据 m34）。归我们。")
plan = fwd(plan, [(o114, N114)], "PLAN K-083 那一行打勾并写明改法", PP)
plan = fwd(plan, [(o121, N121)], "PLAN K-083 待办那一行打勾", PP)
plan = fwd(plan, [(o130, N130)], "PLAN 第 43 轮一行", PP)
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
KP = "| " + T("python3 -m pytest -q scripts/tests") + " |"
old = line_at(SA, AP, KP)
NEWP = "475 条全过（最后一次整遍全过的是 " + T(MC) + "，那时还是 470 条，见下；收集到的条数也是 475；"
if NEWP in line_with(acc, KP):
    note("已有", "ACCEPTANCE pytest 一行")
else:
    assert old.startswith("| " + T("python3 -m pytest -q scripts/tests") + " |") and old.rstrip().endswith(" |")
    acc = reline(acc, KP, fix(old, [
        ("470 条全过（最后一次整遍跑过的是 " + T(MC) + "，见下；收集到的条数也是 470；", NEWP),
        ("整遍跑过的九次是：" + T(MC) + "（PR #76 的合并提交",
         "整遍跑过的十次是：" + T(FIX) + "（PR #77 的第三个提交，在它的干净检出上；测试刚多了 5 条、这一行还没跟上）：" + T(PTOT2) + "，退出码 1——挂的是核对这一行的那个守卫（" + T("ui_footprint_goto_team_test.py") + " 写着 8 条，实际 13 条），第四个提交改掉（" + T(M34 + "pytest-full.txt") + "）；" + T(MC) + "（PR #76 的合并提交"),
        ("新的 " + T("ui_footprint_goto_team_test.py") + " 8 条（第三次复核之后多 5 条：成功的条件、点的坐标、每轮等的次数都钉住，同名的钮取最后一个）",
         "新的 " + T("ui_footprint_goto_team_test.py") + "（第三次复核之后多 5 条：成功的条件、点的坐标、每轮等的次数都钉住，同名的钮取最后一个；其中「成功的条件」「同名的钮取最后一个」两条在第 43 轮按 K-083 换掉——现在只到设置窗自己的左栏里找、只认左栏把 Team 标成当前页。第 43 轮 K-083 又多 5 条、现在 13 条：找钮和认成功的两条页面表达式交给 node、配假页面求值 4 条，计数文件改放临时目录 1 条）"),
        (T("crash_probe_test.py") + " 6 条、" + T("ui_footprint_goto_team_test.py") + " 8 条、", T("crash_probe_test.py") + " 6 条、" + T("ui_footprint_goto_team_test.py") + " 13 条、"),
    ], "ACCEPTANCE pytest 一行"), "ACCEPTANCE pytest 一行")
ACREC = B("- **第 43 轮（界面三处核对，K-083 修后）**（2026-12-12，作者）：隔离 home 里有 Chief、TeamTools，又在界面上建了一个名字正好叫「Team」的成员。改前（¤" + MC1 + "¤ 的脚本，12:17 收）：" + B1 + "；" + B2 + "；" + B3 + "。实际是 goto_team 点到了 Overview 页上「Team」那个 Bot 的卡片、开的是它的详情页。"
         "改后（带着后来提交成 ¤" + FIX + "¤ 的改法，12:18 收）：" + A1 + "；" + A2 + "；" + A3 + "。同一个 home 上单独跑的第 7 步，两遍都不是整遍清单（¤" + M34 + "footprint/¤）。")
assert "|" not in ACREC and ACREC.count("**") % 2 == 0
acc = insert_after(acc, "- **第 37 轮（界面三处核对，K-073 修后）**", [ACREC], "ACCEPTANCE 加第 43 轮界面核对一条")
ROW34 = "| " + T("m34-k083-2026-12-12") + " | K-083：验收清单第 7 步的 goto_team 在成员 Bot 正好叫「Team」时点错页——同一个 home 上改前、改后各实走一遍，第 7 步改前 R3 FAIL、改后 R3 OK，改法可重放，变异五个都红，全量 pytest（1 failed：ACCEPTANCE 的 pytest 行没跟上） | 0.4.7（repo " + FIX + "） |"
assert ROW34.count(" | ") == 2 and ROW34.endswith(" |")
acc = insert_after(acc, "| " + T("m33-post-merge-76-2026-12-12") + " |", [ROW34], "ACCEPTANCE §4 加 m34 一行")
out[AP] = acc

# ---------------- 更新说明
rn = out[RP]
TITLE = "## 2026-12-12 · K-083：验收清单第 7 步在成员 Bot 正好叫「Team」时点错页（第 43 轮，PR #77）"
if TITLE in rn:
    note("已有", "更新说明 K-083 一节")
else:
    ls = rn.split(NL)
    i = [k for k, l in enumerate(ls) if l.startswith("## ")]
    assert i, "更新说明里没有二级标题"
    block = [TITLE, "",
             B("- **对你的影响**：没有变化。改的是验收清单里的一份判据脚本（m2 的 ¤gui-footprint-check.sh¤ 的 goto_team）和它的测试；产品代码、安装器、教程、插件都没动。"),
             "- **改了什么**：成员 Bot 的名字正好是「Team」时，goto_team 原来到整个页面上找「第一行正好是 Team」的钮、取最后一个，取到的是 Overview 页上那个 Bot 的卡片，第 3 项误报「界面的问题」。现在只到设置窗自己的左栏里找、只认左栏把 Team 标成当前页；open_settings 里等左栏的那一条也只在左栏里找。测试 8 → 13 条，对着没改的脚本 6 条红，五个变异都红。",
             B("- **怎么确认的**：在 DS-Bot 0.4.7 的真界面上真的建了一个叫「Team」的成员，同一个 home 上改前、改后各实走一遍：改前三次调用都回 0、两次停在「Team」这个 Bot 的详情页上；改后三次都停在真的 Team 页。验收清单第 7 步单独跑：改前 R3 FAIL，改后 R1、R2、R3 OK（¤work/p10-product-polish/evidence/m34-k083-2026-12-12/¤）。"),
             B("- **没做的**：入库的验收清单没有在改后的提交上整遍重跑，合并提交上的全量和清单重跑等合并之后；¤" + FIX + "¤ 上全量 1 failed（ACCEPTANCE 的 pytest 行没跟上测试条数，第四个提交改掉）；主工作区还没有快进；PR #29（Windows 11 真机实测的交付）要不要并主线，等用户答复。"), ""]
    for l in block: even_bold(l, "更新说明 K-083 一节")
    ls[i[0]:i[0]] = block
    rn = NL.join(ls)
    note("新加", "更新说明 K-083 一节")
rn = fwd(rn, [("- **没做的**：K-083 还没修完（第 43 轮）；", "- **没做的**：K-083 已在 PR #77 里修掉（见上面 K-083 那一节）；")], "更新说明 PR #76 一节的「没做的」", RP)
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
