#!/usr/bin/env python3
"""第 42 轮的文档（PR #76 第六个提交）：入库的验收清单在 f00298eb 上重跑（14 步一致）、这一遍的 20 张界面截图入 m32。
要改的行从 SA（PR #76 第五个提交 f299eb47）里取；m32 要先重出；数从 m32 的 accept/ 里读；幂等。先跑 docs-r42a.py 到 docs-r42c.py，最后跑这一个。
用法：docs-r42d.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
assert ("用法：" + os.path.basename(__file__)) in __doc__, ("用法行里的脚本名和文件对不上", os.path.basename(__file__))
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "f299eb47"       # 要改的行从它里面取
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
R32 = m32("README.md")
assert "## 2b. 入库的验收清单在" in R32 and "## 2c. 这一遍留下的 20 张界面截图" in R32
SM = [l.strip() for l in m32("accept/summary.txt").rstrip(NL).split(NL)]
assert SM[0] == "repo: f00298eb" and SM[-1] == "和期望一致的步骤：14；不一致的步骤：0"
ST = [l for l in SM if re.match(r"^[0-9]+[a-z]?-[a-z0-9-]+ +rc=\d", l)]
assert len(ST) == 14
S01 = [l for l in ST if l.startswith("01-pytest")][0]; S11 = [l for l in ST if l.startswith("11-clean-install-walk")][0]; S12 = [l for l in ST if l.startswith("12-demo")][0]
PT1 = re.search(r"(\d+ passed, \d+ subtests passed in [\d.]+s \(0:\d\d:\d\d\))", S01).group(1)
T11 = re.search(r"T\+([\d.]+)", S11).group(1); T12 = re.search(r"T\+([\d.]+)", S12).group(1)      # 第 11 步写的是「T+159.4」加制表符，第 12 步是「T+227.8s」
ENDL = [l for l in SM if l.startswith("结束时")][0]
RO = m32("accept/run.out").rstrip(NL).split(NL)
ACSTART = RO[0].split()[-1]; ACEND = re.search(r"accept rc=0 (\d\d:\d\d:\d\d)$", RO[-1]).group(1)
assert RO[-1].startswith("accept rc=0 ")
DRV = m32("accept/driver.out")
LOAD = re.search(r"起跑时 Xvfb=(\d+) 负载 ([\d.]+), ([\d.]+), ([\d.]+) (\d\d:\d\d:\d\d)", DRV)
assert LOAD and LOAD.group(1) == "0" and LOAD.group(5) == ACSTART
assert "跑完后 Xvfb=0" in DRV
for p in (LP, PP, AP, RP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
KA = "**重跑入库的验收清单（作者，在 f00298eb 的干净检出上）。** "
ACR = (KA + ACSTART + " 起跑，" + ACEND + " 收（" + T("work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh") + "；第 11、12 步 clone 的是公开仓库当时的主干，就是 f00298eb）。"
       "和期望一致的步骤 14、不一致的步骤 0，accept rc=0：" + T(ENDL) + "。第 1 步全量 " + T(PT1) + "；第 11 步干净安装实走 " + T(S11.split("  ", 2)[-1].strip()) + "；第 12 步演示 " + T(S12.split("  ", 2)[-1].strip()) + "。"
       "起跑时负载 " + LOAD.group(2) + "。上一次整遍跑是第 40 轮在 9cb10cef 上（m30）；PR #74、#75 两次合并之后都没有重跑——这次补上。原件和读数表在 m32（accept/），这一遍留下的 20 张界面截图也入 m32（shots/）。"
       "20 单元（soak-20.sh）没有重跑：它不在入库的清单里，上一次是第 37 轮在 9a737779 上跑的。")
even_bold(ACR, "ACR")
KC = "**更正（第五个提交）。** "
if any(l.startswith(KA) for l in log.split(NL)):
    log = reline(log, KA, ACR, "LOG 第 42 轮 重跑清单一段")
else:
    assert log.rstrip(NL).endswith(line_with(log, KC))
    log = add_paras(log, [ACR], "LOG 第 42 轮 重跑清单一段")
KS = "**截图（作者逐张亲眼核对过的；m32 的 README 第 2c 节有逐张的说明）。** "
SH = (KS + "20 张，都是这一遍清单在 f00298eb 上留下的，分六组：干净安装实走 3、演示 4、崩溃恢复 4、故障注入 3、界面核对 3、空闲时 3。"
       "我们加在界面上的只有左栏「SuperAgent 记账」和设置 → Plugins 里的 SuperAgent 开关，卸载之后第一处没有了（after-uninstall-1）；其余都是 DS-Bot 自己的界面。"
       "和第 40 轮那 20 张（m31）比，界面一样、文字和时刻是这一遍自己的：Chief 的开场这一遍写的是「Hi! I'm Chief, your team's Chief of Staff — I'll run your Bot crew, delegate the work…」（第 40 轮是「…your Chief of Staff — I'll run your Bot team: routing work…」）；演示的群名叫「You, Chief, Recorder-A」，Recorder-A 建的是 classroom-A.txt。"
       "故障注入那三张里「key 错」的一张还是「LiteLLM (local) refused this request (400). No connected db.」——看不出是 key 的问题，K-030 记着，健康检查会点明。")
even_bold(SH, "SH")
if any(l.startswith(KS) for l in log.split(NL)):
    log = reline(log, KS, SH, "LOG 第 42 轮 截图一段")
else:
    assert log.rstrip(NL).endswith(line_with(log, KA))
    log = add_paras(log, [SH], "LOG 第 42 轮 截图一段")
out[LP] = log

# ---------------- PLAN
plan = out[PP]
K42 = "- [ ] 第 42 轮（进行中）："
N42 = ("- [ ] 第 42 轮（进行中）：PR #75 的合并记录、合并后的回测（证据 m32）；m31 的 build-41.sh 一行注释改正（d4dee199）；"
       "只读审查（review-r42a，在 0f8bbc7d 上）不阻塞通过，阻塞 0 条、不阻塞 5 条，第三个到第五个提交处置；"
       "入库的验收清单在 f00298eb 上重跑一遍：14 步一致、0 步不一致（08:21–08:44；第 1 步全量 470 passed），这一遍的 20 张界面截图入 m32；"
       "复查的结果记在 PR #76 正文里。")
plan = reline(plan, K42, N42, "PLAN 第 42 轮一行")
out[PP] = plan

# ---------------- ACCEPTANCE
acc = out[AP]
KK = "| 入库的验收清单 " + T("m15-wait-window-2026-12-09/scripts/accept.sh") + "（14 步"
old = line_at(SA, AP, KK)
ADD = ("第 42 轮（PR #75 合并之后，在 " + T("f00298eb") + " 的干净检出上，" + ACSTART + "–" + ACEND + "；第 11、12 步 clone 的是公开仓库当时的主干）：14 步一致、0 步不一致，结束时 app=0 engines=0、Xvfb " + T(":96") + " 起跑 0 个结束 0 个，代理口和调试口都没有监听；"
       "第 1 步全量 " + T(PT1) + "。证据 " + T("work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/accept/") + "（上一次整遍跑是第 40 轮在 " + T("9cb10cef") + " 上，PR #74、#75 合并之后没有重跑）。")
assert old.rstrip().endswith("|"), old[-40:]          # 表格行：新句子放在末尾那一格里面，不放到收尾的竖线后面
acc = reline(acc, KK, old.rstrip()[:-1].rstrip() + " " + ADD + " |", "ACCEPTANCE 验收清单一行加第 42 轮")
out[AP] = acc

# ---------------- 更新说明
rn = out[RP]
KM = "- **合并**：PR #75 的合并提交是"
old = line_at(SA, RP, KM)
assert old.endswith("入库的验收清单、20 单元、演示没有重跑（" + T("scripts/") + "、" + T("app/") + " 没动）。"), old[-80:]
rn = reline(rn, KM, old[:-len("入库的验收清单、20 单元、演示没有重跑（" + T("scripts/") + "、" + T("app/") + " 没动）。")] + "20 单元、演示没有重跑（" + T("scripts/") + "、" + T("app/") + " 没动）。", "更新说明 合并一条（去掉「验收清单没有重跑」）")
NEWB = "- **重跑验收清单**：入库的验收清单（14 步）在 " + T("f00298eb") + " 的干净检出上又跑了一遍（" + ACSTART + "–" + ACEND + "）：14 步一致、0 步不一致，结束时没有留下应用、引擎和 Xvfb；这一遍的 20 张界面截图入库（" + T("work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/") + "）。"
if any(l.startswith("- **重跑验收清单**：") for l in rn.split(NL)):
    note("已有", "更新说明 重跑清单一条件")
else:
    rn = insert_after(rn, KM, [NEWB], "更新说明 重跑清单一条件")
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
