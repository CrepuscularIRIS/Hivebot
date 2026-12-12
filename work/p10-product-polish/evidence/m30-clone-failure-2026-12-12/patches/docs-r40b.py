#!/usr/bin/env python3
"""第 40 轮的文档（收尾那一笔，PR #74）：全量和清单的结果、只读审查的结论。
先跑 docs-r40a.py（第一笔），再跑 docs-r40c.py（第二个提交里处置只读审查的那一部分），最后跑这一个。要改的行从 SA（第一笔 9cb10cef）里取；幂等；--strict-first 时第一遍不许出现「已有」。
数从 /tmp/r39-run/postmerge40/ 的输出里读；只读审查的话从 /tmp/r39-run/r40-review.json 读（log、rn、plan、key 四项）。
用法：docs-r40b.py <检出> [--write] [--strict-first]
"""
import io, json, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "9cb10cef"       # 第 40 轮第一笔；要改的行从它里面取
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
AP = "docs/product/ACCEPTANCE.md"
PP = "work/p10-product-polish/PLAN.md"
RP = "docs-public/RELEASE-NOTES.md"
RES = "/tmp/r39-run/postmerge40/"
def file(p): return io.open(RES + p, encoding="utf-8").read()
def amend(s, keys, pairs, what):
    """把带着 keys[0]（或者改完之后带着 keys[1]）的那一行按 pairs 改（每个旧文本在那一行里正好一个）。已经是改完的样子（旧文本都不在、新文本都在）就算「已有」。
    不从 SA 取整行：这一行在第一个提交和 docs-r40c.py 里已经改过，这里只接着改。"""
    ls = [l for l in s.split(NL) if keys[0] in l or keys[1] in l]
    assert len(ls) == 1, (what, keys, len(ls))
    cur = ls[0]
    olds = [cur.count(o) for o, _ in pairs]
    if all(c == 1 for c in olds):
        final = cur
        for o, n in pairs:
            final = final.replace(o, n)
        note("已改", what)
        return s.replace(cur, final)
    assert all(c == 0 for c in olds), (what, "有的旧文本在、有的不在", olds)
    for o, n in pairs:
        assert cur.count(n) == 1, (what, "新文本不在这一行里", n[:30])
    note("已有", what)
    return s
pytxt, mctxt, sumtxt = file("pytest.txt"), file("model-check.txt"), file("accept/summary.txt")
PYS = [l for l in pytxt.split(NL) if re.match(r"^[0-9]+ passed", l)][-1].strip()
assert pytxt.rstrip(NL).endswith("pytest rc=0"), pytxt[-60:]
assert PYS.startswith("469 passed"), PYS
MC = [l for l in mctxt.split(NL) if re.search(r"pass=[0-9]+ fail=[0-9]+", l)][-1].strip()
assert "model_check rc=0" in mctxt and MC.endswith("pass=15 fail=0"), (MC, mctxt[-40:])
m = re.search(r"和期望一致的步骤：([0-9]+)；不一致的步骤：([0-9]+)", sumtxt)
assert m and m.group(1) == "14" and m.group(2) == "0", m
ADRV = file("accept.driver")
m2 = re.search(r"accept rc=([0-9]+)", ADRV)
assert m2 and m2.group(1) == "0", ADRV[-200:]
CL = re.findall(r"第 (11|12)(?:-[a-z-]+)? 步克隆到的提交：([0-9a-f]+)；被测的提交：([0-9a-f]+)；(一致|不一致)", sumtxt)
assert [c[0] for c in CL] == ["11", "12"] and all(c[1] == c[2] == "9cb10cef" and c[3] == "一致" for c in CL), CL
def step_line(step):
    ls = [l for l in sumtxt.split(NL) if l.startswith(step + " ")]     # 以步骤号开头的那一行（核对克隆提交的那一行里也有这个步骤号）
    assert len(ls) == 1, (step, len(ls))
    return ls[0]
def secs(step):
    return re.search(r"用时 ([0-9]+) 秒", step_line(step)).group(1)
T07, T11, T12 = secs("07-ui-footprint"), secs("11-clean-install-walk"), secs("12-demo")
W11 = re.search(r"T\+([0-9.]+)", step_line("11-clean-install-walk")).group(1)
W12 = re.search(r"T\+([0-9.]+)s", step_line("12-demo")).group(1)
DRV = file("driver.out")
T_END = re.search(r"清单：accept-run rc=0  ([0-9:]+)", DRV).group(1)
FIN = [l for l in ADRV.split(NL) if "app=" in l and "engines=" in l][0].strip()
REV = json.load(io.open("/tmp/r39-run/r40-review.json", encoding="utf-8"))
for p in (LP, AP, PP, RP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
K40D = "**又出的错（写这一轮的脚本时；"
N40E = ("**全量、清单（作者；在 9cb10cef 的干净检出上，04:49 起跑；m30 的 pytest.txt、model-check.txt、accept/）。** "
        "全量 " + T(PYS) + "（退出码 0）；model_check " + MC + "；入库的验收清单和期望一致的步骤 " + m.group(1) + "、不一致的步骤 " + m.group(2) + "（accept 退出码 " + m2.group(1) + "，" + T_END + " 收）；"
        "第 11、12 步 clone 的是这个检出，克隆到的提交都是 9cb10cef；第 7 步 " + T07 + " 秒；第 11 步（干净安装实走）从 clone 到 SuperAgent 就绪 " + W11 + " 秒（脚本计时 " + T11 + " 秒）；第 12 步（演示 1 遍）从开始到结束 " + W12 + " 秒；"
        "收尾时 " + FIN + "。清单这一遍 clone 都是成功的，走的是成功那一支（这一轮只动了失败那一支）；失败那一支的证据是 m30 的 tdd/。"
        "这一遍跑的是第一个提交；第二个提交（只读审查的处置）改的只有报错话、clone_stderr_safe 在 grep 出错那一支、测试和文档，清单没有重跑，全量在 PR 正文里记。")
N40F = REV["log"]
N40G = REV["disposition"]
for para, what in ((N40E, "N40E"), (N40F, "N40F"), (N40G, "N40G")):
    even_bold(para, what)
check_cited(N40F, "m30", set(REV["names"]), "N40F")
if K40D not in log:
    raise SystemExit("LOG 里没有第 40 轮「又出的错」那一段：先跑 docs-r40a.py")
if "**全量、清单（作者；在 9cb10cef" not in log:
    # 「又出的错」是 LOG 的最后一段：三段接在文件末尾（add_paras 自己加空行）
    assert log.rstrip(NL).endswith(line_with(log, K40D)), "LOG 的最后一段不是「又出的错」，不能直接接在后面"
    log = add_paras(log, [N40E, N40F, N40G], "LOG 第 40 轮 全量清单、只读审查、处置三段")
else:
    log = reline(log, "**全量、清单（作者；在 9cb10cef", N40E, "LOG 第 40 轮 全量、清单")
    log = reline(log, REV["key"], N40F, "LOG 第 40 轮 只读审查")
    log = reline(log, "**处置（第二个提交）。**", N40G, "LOG 第 40 轮 处置（第二个提交）")
out[LP] = log

# ---------------- ACCEPTANCE
ac = out[AP]
PYROW = "| " + T("python3 -m pytest -q scripts/tests")
ac = amend(ac, (PYROW, PYROW), [
    ("469 条全过（收集到的条数；", "470 条全过（收集到的条数；最后一次整遍跑过的是 " + T("9cb10cef") + " 上的 469 条，见下；"),
    (T("clone_source_test.py") + " 38 条", T("clone_source_test.py") + " 39 条"),
    ("按时间从近到远，整遍跑过的四次是：",
     "按时间从近到远，整遍跑过的五次是：" + T("9cb10cef") + "（PR #74 的第一笔，在它的干净检出上；相对 " + T("c9c39f0e") + " 只多了判据脚本 clone 失败那一支、测试和文档）：" + PYS + "（" + T(M30 + "pytest.txt") + "）；"),
], "ACCEPTANCE pytest 行（第 40 轮的那一遍）")
ROW30 = ("| " + T(M30.rstrip("/").rsplit("/", 1)[-1]) + " | K-085（clone 失败时 git 报错里的令牌，第 40 轮修掉）、K-084（文档守卫，第 40 轮钉住）；日志提交第二个提交的复查结论、第 40 轮第一笔的只读审查；PR #74 第一笔上的全量和清单 "
         "| 0.4.7（repo 9cb10cef） |")
assert ROW30.count("|") == 4, ROW30.count("|")
ac = insert_after(ac, "| " + T("m29-post-merge-72-2026-12-12") + " |", [ROW30], "ACCEPTANCE §4 证据目录索引加 m30 一行")
out[AP] = ac

# ---------------- PLAN
pl = out[PP]
pl = amend(pl, ("- [ ] 第 40 轮（进行中）：", "- [x] 第 40 轮的收尾："), [("- [ ] 第 40 轮（进行中）：这一笔的全量、清单的结果和只读审查，记在这一轮的收尾那一笔里。", REV["plan"])], "PLAN 第 40 轮的收尾那一条")
out[PP] = pl

# ---------------- RELEASE-NOTES
rn = out[RP]
rn = amend(rn, ("- **重跑**：这一笔的全量、清单还没有跑", "- **重跑**：在 " + T("9cb10cef") + " 的干净检出上"), [
    ("- **重跑**：这一笔的全量、清单还没有跑；跑过之后的结果记在 PR 正文和这一轮的收尾那一笔里。先红后绿和变异在 ",
     "- **重跑**：在 " + T("9cb10cef") + " 的干净检出上全量 " + T(PYS) + "、model_check " + MC + "、入库的验收清单 " + m.group(1) + " 步一致、0 步不一致（" +
     T(M30 + "pytest.txt") + "、" + T(M30 + "model-check.txt") + "、" + T(M30 + "accept/") + "）。只读审查处置的那一笔多 1 条测试，收集到的 470 条；它自己的全量记在 PR 正文里。先红后绿和变异在 "),
], "更新说明「重跑」")
rn = amend(rn, ("- **证据**：" + T(M30) + "（先红后绿",) * 2, [
    ("（先红后绿、变异、只读审查的结论；全量和清单的输出在收尾那一笔里加进来）。", "（先红后绿、变异、全量和清单的输出、只读审查的结论）。"),
], "更新说明「证据」")
rn = amend(rn, ("- **只读审查**：",) * 2, [("- **只读审查**：还没有请。", "- **只读审查**：" + REV["rn"])], "更新说明「只读审查」")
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
