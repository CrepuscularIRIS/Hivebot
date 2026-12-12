#!/usr/bin/env python3
"""第 43 轮的文档（PR #77 第一个提交）：PR #76 的合并记录、合并后的回测、20 单元的重跑、第 42 轮第三次复查及其 3 条不阻塞的处置；H-254 到 H-256。
要改的行从 SA（主线 80aeb909，PR #76 的合并提交）里取；m33 要先重出；数从 m33 的文件里读。
用法：docs-r43a.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "80aeb909"       # 要改的行从它里面取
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
M33 = "work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/"
def m33(p): return io.open(R + "/" + M33 + p, encoding="utf-8").read()
DIRS["m33"] = M33
R33 = m33("README.md")
assert "## 4. 闸的六条路和来源清单的变异" in R33 and T("reviews/recheck42-3.md") in R33 and T("src-check.txt") in R33      # m33 要先重出
PY = m33("pytest.txt").rstrip(NL).split(NL)
assert PY[-1] == "pytest rc=0"
PT = re.search(r"(\d+ passed, \d+ subtests passed in [\d.]+s \(0:\d\d:\d\d\))", PY[-2]).group(1)
START = re.search(r"(\d\d:\d\d:\d\d)；负载 [\d.]+ [\d.]+ [\d.]+$", PY[0]).group(1)
DR = m33("driver.out").rstrip(NL).split(NL)
END = re.search(r"检出是否干净：\[\] 负载 [\d. ]+ (\d\d:\d\d:\d\d)$", DR[-2]).group(1)
assert DR[0] == "scripts/ app/ 相对 f00298eb 的改动：[]" and DR[-1] == "driver rc=0"
MK = m33("model-check.txt").rstrip(NL).split(NL); assert MK[-2] == "pass=15 fail=0"
GD = m33("doc-guards.txt").rstrip(NL).split(NL); GT2 = GD[-2]; assert GT2.startswith("37 passed")
SM = [l.strip() for l in m33("sums.txt").rstrip(NL).split(NL)]
assert len(SM) == 8 and all(l.endswith(" rc=0") for l in SM) and SM[0].startswith("m1-clean-install") and SM[-1].startswith("m32-post-merge-75")
V42 = m33("verify-r42.out").rstrip(NL).split(NL)
assert V42[-1] == "检出还原干净" and "五个文档和提交里的逐字节相同" in V42 and m33("verify.stdout").rstrip(NL).split(NL)[-1] == "VERIFY RESULT: PASS" and len([l for l in V42 if re.match(r"^docs-r42[a-f] ", l)]) == 12
V41 = m33("verify-r41.out").rstrip(NL).split(NL)
assert V41[-1] == "检出还原干净" and "五个文档和提交里的不一样" in V41 and m33("verify-r41.stdout").rstrip(NL).split(NL)[-1] == "VERIFY RESULT: FAIL" and len([l for l in V41 if re.match(r"^docs-r41[a-d] ", l)]) == 8
M32N = re.search(r"（(\d+) 行，(\d+) 个文件）", [l for l in V42 if l.startswith("mk32 重出：rc=0；")][0])
MC, SH, PM = "80aeb909", "a9c0ee39", "f00298eb"
GTT = [l.strip() for l in m33("gate-test.txt").rstrip(NL).split(NL)]
assert len([l for l in GTT if l.startswith(("old ", "new "))]) == 12
TOT = re.search(r"整遍用时 ([\d.]+)s$", GTT[-1]).group(1)
SC = [l.strip() for l in m33("src-check.txt").rstrip(NL).split(NL)]
assert SC[-1] == "结论：拦住了" and [l for l in SC if l.startswith("改坏的干跑：")][0].startswith("改坏的干跑：rc=1；") and [l for l in SC if l.startswith("没改过的干跑：")][0].startswith("没改过的干跑：rc=0；")
SK = m33("soak/soak.out").rstrip(NL).split(NL)
OKU = [l for l in SK if re.match(r"^\d\d:\d\d:\d\d 单元 \d+/20（[a-z-]+）：OK — ", l)]
assert len(OKU) == 20 and SK[-2] == "SOAK RESULT: PASS" and SK[-3] == "fresh-boot=0 soak=0 health-check=0 no-echo=0 chief-native=0 authorship=0", (len(OKU), SK[-3:])
ROT = [l for l in SK if re.match(r"^\d\d:\d\d:\d\d 轮转 \d：Chief 会话 \S+ → \S+（new-part ok），插件 \d+ms 跟上", l)]
assert len(ROT) == 3
SUMML = [l for l in SK if re.search(r" 汇总：20 个单元里 20 个通过；引擎启动 4 次；轮转 3 次；总耗时 [\d.]+ 秒", l)][0]
ENG = [l for l in SK if l.startswith("launcher=")][0]
assert "engines=0（应为 no 已清 0；收之前数到 1 个，应不少于 1）" in ENG, ENG
REF = [l for l in SK if "轮转第 1 次没成" in l]; assert len(REF) == 1
DK = m33("soak/driver.out").rstrip(NL).split(NL)
SKS = re.search(r"(\d\d:\d\d:\d\d)$", DK[0]).group(1); SKE = re.search(r"(\d\d:\d\d:\d\d)$", DK[1]).group(1)
V43 = m33("patches/verify-r43.sh"); B43 = m33("patches/build-43.sh")
assert "grep -q \"^结论：拦住了\" $Q/src-check-run/out.txt ||" in B43 and "对不上也停" in B43      # 第三次复查的不阻塞第 3 条：那一行要有牙
for p in (LP, PP, AP, RP, HP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
OLD4 = "在哪个检出里跑的当时没有记下来——照实写。"
NEW4 = "在哪个检出里跑的，驱动脚本里记着（游离检出 /tmp/bot-wt/r42p；run-b1b.sh、run-b2.sh）——这一句原来写的是「当时没有记下来」，第三次复查指出不准，第 43 轮第一笔改准（H-254）。"
k8 = line_with(log, "**处置（第八个提交）。** ")
log = log.replace(k8, fwd(k8, [(OLD4, NEW4)], "LOG 处置（第八个提交）(4) 的说法改准", LP))
KR3 = "**第三次复查（review-r42b，在 a9c0ee39 上；结论原件的修改时间是 11:14:10）。** "
REV8 = (KR3 + "通过，阻塞 0 条、不阻塞 3 条（全文和任务书入 m33 的 reviews/recheck42-3.md、recheck42-3-prompt.md）。上次 5 条的处置它逐条核过做了：来源清单的核对换成拿目录对清单，它自己做的四种变异（拿掉另一行、改坏的副本带 --write、往 patches/ 多放一个、挪走一个）都被拦住；"
        "gate-test 照原样跑 63 秒，十二行和入库的相同，入库的那几份 sha256 前后没变，/tmp/bot-wt 下没留下目录；verify-r42.sh 十二步 PASS；守卫 37 passed、八个证据目录的清单核对都是 rc=0；PR 正文的空行去掉了；幻觉日志 253 行无重复、分类加起来对；PLAN 核了。"
        "3 条不阻塞——按合并前的约定记进这一笔，不在 PR #76 里另开提交：(1)「在哪个检出里跑的当时没有记下来」不准，驱动脚本里记着；(2) gate-test.sh 在 run.log 里等 go，而 go 写在核对脚本自己的输出里（六条信号路各空等 10 秒，结果不受影响），「只清自己这一次建出来的」是按比跑之前多出来的算的；(3) 入库脚本里 src-check 那一行对不上也不停。"
        "它没核的：我提交之后那一遍 verify、在干净检出上重跑的 gate-test.sh 和 src-check.sh 没留输出（它自己重跑的一样）；H-253 的第一版没有重演；f299eb47 那一遍 verify 还是重跑不了；全量和验收清单没跑。")
check_cited(REV8, "m33", {"recheck42-3.md", "recheck42-3-prompt.md"}, "第三次复查引的文件")
even_bold(REV8, "REV8")
KM = "**合并（PR #76；作者）。** "
MER = (KM + "合并提交 " + T(MC) + "（提交时刻是 +08:00 的 00:15:40，就是当地的 11:15:40；gh 记的 mergedAt 是 16:15:41Z，也是 11:15:41；父提交 " + T(PM) + "（PR #75 的合并提交）和 " + T(SH) + "（PR #76 的头）；树和 " + T(SH) + " 的相同）。"
       "合并前 gh 报的是 MERGEABLE、CLEAN（作者在屏幕上看到的，没有留下输出文件）。" + T("scripts/") + "、" + T("app/") + " 相对 " + T(PM) + " 一个字节没动。合并记录和读数表在 m33。")
KMR = "**合并后的回测（作者，在 " + T(MC) + " 的干净检出上）。** "
REG = (KMR + START + " 起跑，" + END + " 收（驱动是作者写的 post-merge-full.sh）：全量 " + T(PT) + "，退出码 0；" + T("model_check") + " pass=15 fail=0；三个文档守卫 " + T(GT2) + "。"
       "另在同一个合并提交的干净检出 /tmp/bot-wt/r42p 上手敲命令：m32 入库的 " + T("verify-r42.sh") + " PASS（十二步，m32 逐字节重出 " + M32N.group(1) + " 行 " + M32N.group(2) + " 个文件）；"
       "m31 入库的 " + T("verify-r41.sh") + " 八步都 rc=0、m31 逐字节重出，只有「五个文档和提交里的不一样」、整遍 FAIL——这是预期的（那个脚本只适用于文档停在第 41 轮状态的提交）；"
       "m1、m26 到 m32 八个证据目录 " + T("sha256sum -c") + " 都是 rc=0。入库的验收清单没有重跑：第 42 轮在 " + T(PM) + " 上跑过 14 步一致，而 PR #76 没动 " + T("scripts/") + "、" + T("app/") + "。"
       "20 单元也在同一个干净检出上重跑了一遍，见下一段。")
even_bold(MER, "MER"); even_bold(REG, "REG")
KS = "**20 单元（作者，在 " + T(MC) + " 的干净检出上；AC-5）。** "
SKP = (KS + SKS + " 起跑，" + SKE + " 收（" + T("work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh") + "，无界面引擎，DS-Bot 0.4.7；驱动和第 38 轮那遍同一个）。20 个单元都是 OK；六项汇总都是 0：fresh-boot=0 soak=0 health-check=0 no-echo=0 chief-native=0 authorship=0；" + T("SOAK RESULT: PASS") + "，退出码 0。收引擎：" + T(ENG) + "。"
       "3 次会话段轮转都成了（Chief 换段之后插件 0.5 秒左右跟上）；第 2 次轮转的头一次尝试被拒（" + T("bot/refused") + "：「Wait for the current turn to finish before starting a new part」——K-023：/new-part 只在 Bot 空闲时可用），重试成了。脚本自己的汇总：" + T(SUMML) + "。起跑和收尾时 Xvfb 都是 0。上一次是第 37 轮在 " + T("9a737779") + " 上；PR #74、#75、#76 三次合并之后都没有重跑——这次补上。原件在 m33（" + T("soak/") + "）。")
even_bold(SKP, "SKP")
H43 = "## 2026-12-12 第 43 轮：PR #76 的合并记录和合并后的回测（PR #77；证据 m33）"
KI = "**入库（作者，第 43 轮第一笔）。** "
INS = (KI + "m33 收五样：PR #76 的合并记录（merge.txt，mk33.py 用 git 和 gh pr view 的输出生成）；合并后回测的输出（post-merge-full.sh 的三个文件和驱动的 stdout；在 /tmp/bot-wt/r42p 上手敲命令留下的四个文件）；20 单元的输出（soak/）；第 42 轮第三次复查的结论和任务书；这一笔入库脚本里两道核对（闸的六条路、来源清单的变异）的实测和脚本。"
       "第三次复查 3 条不阻塞的处置（就在这个提交）：(1)「当时没有记下来」在源头改准——上面「处置（第八个提交）」一段和 H-252；记 H-254。"
       "(2) gate-test.sh 的两处改掉：等 go 等的是核对脚本自己的输出（上一版六条信号路各空等 10 秒，整遍 63 秒；现在整遍 " + T(TOT) + "），只清这个临时小仓自己登记的那个 worktree（上一版按比跑之前多出来的算）；入库的表按六条路重出（m33 第 4 节）；记 H-255。"
       "(3) 入库脚本里 src-check 那一行改成拦不住就停，入库的 src-check.txt 记的 mk33.py 的 sha256 前 16 位对不上也停；记 H-256。"
       "合计三条，共 256。")
even_bold(INS, "INS")
KD2 = "**处置（第八个提交）。** "
if any(l.startswith(KR3) for l in log.split(NL)):
    log = reline(log, KR3, REV8, "LOG 第 42 轮 第三次复查一段")
    log = reline(log, KM, MER, "LOG 第 42 轮 合并一段")
    log = reline(log, KMR, REG, "LOG 第 42 轮 合并后的回测一段")
    log = reline(log, KS, SKP, "LOG 第 42 轮 20 单元一段")
    log = reline(log, KI, INS, "LOG 第 43 轮 入库一段")
else:
    assert log.rstrip(NL).endswith(line_with(log, KD2))     # 第 42 轮这一节最后一段、也是文件的最后一段
    log = add_paras(log, [REV8, MER, REG, SKP, H43, INS], "LOG 第 42 轮收尾四段和第 43 轮开头")
    assert log.rstrip(NL).endswith(line_with(log, KI)) and (NL + H43 + NL) in log
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
k252 = line_with(hl, "| H-252 |")
OA = "这两遍当时没有记下在哪个检出里跑的"; OB = "第八个提交：两条补上，写明输出文件在哪、检出没有记下来"
if "驱动脚本里记着是在游离检出 /tmp/bot-wt/r42p 里跑的" in k252 and "却说「检出没有记下来」" in k252:
    note("已有", "H-252 两栏改准")
else:
    assert at(SA, HP).count(OA) == 1 and at(SA, HP).count(OB) == 1, (at(SA, HP).count(OA), at(SA, HP).count(OB))
    hl = hl.replace(k252, fix(k252, [(OA, "驱动脚本里记着是在游离检出 /tmp/bot-wt/r42p 里跑的，说「没有记下」不准"),
                                      (OB, "第八个提交：两条补上地点，却说「检出没有记下来」（又不准）；第 43 轮第一笔在 PR 正文、日志和本行里改成实话（H-254）")], "H-252 两栏改准"))
    note("已改", "H-252 两栏改准")
W = "第 42 轮第三轮复查指出".replace("第三轮复查", "第三次复查") + "（review-r42b，在 a9c0ee39 上）"
ROWS = [
 ("| H-254 | " + W + " | 事实记错 | 第八个提交写「d4dee199、0f8bbc7d 两遍核对脚本在哪个检出里跑的当时没有记下来」，写进了 PR 正文、work/LOG.md 的「处置（第八个提交）」和 H-252；其实驱动脚本里记着——两遍都是在游离检出 /tmp/bot-wt/r42p 里跑的（run-b1b.sh、run-b2.sh），没留下的只是驱动自己的 stdout "
  "| 没有回头查驱动脚本，把「没留输出」说成了「没有记下来」 | 复查者：读两份驱动脚本 | 第 43 轮第一笔：三处在源头改成实话；PR 正文在合并前已经照实改了 | work/LOG.md 第 42 轮「处置（第八个提交）」；本表 H-252 |"),
 ("| H-255 | " + W + " | 判据写错 | gate-test.sh 在 run.log 里等 go，而 go 是核对脚本打到它自己输出里的（那一段把它重定向到 verify-precommit.out），六条信号路每条空等满 10 秒（整遍 63 秒），结果不受影响；「只清自己这一次建出来的」是按比跑之前多出来的算的，别的会话恰好同时新开一个 verify-tmp.* 会被当成自己的删掉 "
  "| 写等待和清理的时候没有对着那一段的输出重定向看 | 复查者：读脚本第 39 行和清理那几行 | 第 43 轮第一笔：等核对脚本自己的输出；按 git worktree list 认这个临时小仓自己登记的那个；表重出，整遍 " + T(TOT) + " | m33 的 patches/gate-test.sh、gate-test.txt |"),
 ("| H-256 | " + W + " | 判据写错 | 第八个提交的入库脚本里「入库的 src-check.txt 量的要就是入库的这一份 mk32.py」那一行对不上也不停，只是少打一行——一道没有牙的核对 "
  "| 加核对时写成了 echo，没有让它失败 | 复查者：读 build-42.sh 第 47 行 | 第 43 轮第一笔：这一笔的入库脚本里改成对不上就停（第 3b 步） | m33 的 patches/build-43.sh |"),
]
for r in ROWS:
    assert r.count("|") == 9, (r[:10], r.count("|"))
if "| H-254 |" not in hl:
    hl = insert_after(hl, "| H-253 |", ROWS, "H-254 到 H-256")
else:
    for r in ROWS:
        assert NL + r + NL in hl, ("已经有了，但和这一版不一样", r[:12])
    note("已有", "H-254 到 H-256")
hl = bump(hl, "事实记错", (54,), 55)
hl = bump(hl, "判据写错", (83,), 85)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("第七个提交的复查之后六条；", "第七个提交的复查之后六条，第八个提交的复查之后三条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 256, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- PLAN
plan = out[PP]
K42 = "- [ ] 第 42 轮（进行中）："
if any(l.startswith("- [x] 第 42 轮：") for l in plan.split(NL)):
    note("已有", "PLAN 第 42 轮一行打勾")
else:
    o42 = line_at(SA, PP, K42)
    N42 = o42.replace(K42, "- [x] 第 42 轮：", 1).rstrip()
    assert N42.endswith("第八个提交的复查结果记在 PR #76 正文里。"), N42[-40:]
    N42 = N42[:-len("第八个提交的复查结果记在 PR #76 正文里。")] + "第三次复查（在 a9c0ee39 上）通过，阻塞 0 条、不阻塞 3 条，记在第 43 轮；已合并：PR #76，合并提交 80aeb909，树和 a9c0ee39 的相同。"
    plan = reline(plan, K42, N42, "PLAN 第 42 轮一行打勾")
N43 = "- [ ] 第 43 轮（进行中）：PR #76 的合并记录、合并后的回测（证据 m33）；第三次复查 3 条不阻塞的处置；20 单元在合并提交上重跑；K-083 的测试。归我们。"
if any(l.startswith("- [ ] 第 43 轮（进行中）：") for l in plan.split(NL)):
    note("已有", "PLAN 第 43 轮一行")
else:
    plan = insert_after(plan, "- [x] 第 42 轮：", [N43], "PLAN 第 43 轮一行")
plan = reline(plan, "- [ ] 主工作区快进到 ", fix(line_at(SA, PP, "- [ ] 主工作区快进到 "), [
    ("主工作区快进到 " + T(PM), "主工作区快进到 " + T(MC)), ("之前的目标是 " + T("51523a64"), "之前的目标是 " + T(PM))], "PLAN 主工作区快进一行"), "PLAN 主工作区快进一行")
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
KP = "| " + T("python3 -m pytest -q scripts/tests") + " |"
old = line_at(SA, AP, KP)
NEWP = ("最后一次整遍跑过的是 " + T(MC) + "，见下")
if NEWP in line_with(acc, KP):
    note("已有", "ACCEPTANCE pytest 一行")
else:
    acc = reline(acc, KP, fix(old, [("最后一次整遍跑过的是 " + T(PM) + "，见下", NEWP),
        ("整遍跑过的八次是：" + T(PM) + "（PR #75 的合并提交",
         "整遍跑过的九次是：" + T(MC) + "（PR #76 的合并提交，在它的干净检出上；树和 " + T(SH) + " 的相同）：" + T(PT) + "（" + T(M33 + "pytest.txt") + "）；" + T(PM) + "（PR #75 的合并提交")], "ACCEPTANCE pytest 一行"), "ACCEPTANCE pytest 一行")
ROWM = ("| " + T("m33-post-merge-76-2026-12-12") + " | PR #76 合并后的回测（在合并提交 " + T(MC) + " 的干净检出上；全量、model_check、三个文档守卫、入库的核对脚本、八个证据目录的清单）；第 42 轮第三次复查的结论入 m33 | 0.4.7（repo " + MC + "） |")
acc = insert_after(acc, "| " + T("m32-post-merge-75-2026-12-12") + " |", [ROWM], "ACCEPTANCE §4 加 m33 一行")
out[AP] = acc

# ---------------- 更新说明
rn = out[RP]
TITLE = "## 2026-12-12 · PR #76（第 42 轮：PR #75 的合并记录、验收清单重跑、三次复查）合并后的回测"
if TITLE in rn:
    note("已有", "更新说明 PR #76 一节")
else:
    ls = rn.split(NL)
    i = [k for k, l in enumerate(ls) if l.startswith("## ")]
    assert i, "更新说明里没有二级标题"
    block = [TITLE, "",
             "- **对你的影响**：没有变化。这一笔只动文档和证据：产品代码、安装器、教程、判据脚本、测试都没动。",
             "- **合并**：PR #76 的合并提交是 " + T(MC) + "（2026-12-12 11:15；树和 " + T(SH) + " 的相同）。",
             "- **重跑**：在它的干净检出上全量 " + T(PT) + "、model_check pass=15 fail=0、三个文档守卫 " + T(GT2) + "、入库的核对脚本 PASS（十二步）、m1、m26 到 m32 八个证据目录 " + T("sha256sum -c") + " 都是 rc=0（" + T(M33) + "）。20 单元（AC-5）也在它的干净检出上重跑了一遍：20 个单元都 OK，" + T("SOAK RESULT: PASS") + "。入库的验收清单没有重跑（第 42 轮在 " + T(PM) + " 上跑过 14 步一致；" + T("scripts/") + "、" + T("app/") + " 没动）。",
             "- **只读审查**（PR #76）：在 0f8bbc7d 上不阻塞通过，阻塞 0 条、不阻塞 5 条；三次复查（在 2c286ca7、aaaacc1e、a9c0ee39 上）都是通过，不阻塞 6 条、5 条、3 条——前两批在 PR #76 里处置，最后一批在第 43 轮第一笔处置（m32 的 reviews/、m33 的 reviews/）。",
             "- **没做的**：K-083 还没修完（第 43 轮）；主工作区还没有快进；PR #29（Windows 11 真机实测的交付）要不要并主线，等用户答复。", ""]
    ls[i[0]:i[0]] = block
    rn = NL.join(ls)
    note("新加", "更新说明 PR #76 一节")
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
