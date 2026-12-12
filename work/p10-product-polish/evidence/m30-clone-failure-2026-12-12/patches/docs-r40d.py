#!/usr/bin/env python3
"""第 40 轮的文档（第三个提交，PR #74）：第二个提交的复查（review-r40a，在 bf8fbe82 上）2 条阻塞、4 条不阻塞的处置。
先跑 docs-r40a.py，再跑 docs-r40c.py、docs-r40b.py，最后跑这一个。要改的行从 SA（第二个提交 bf8fbe82）里取；幂等。
数从 /tmp/r39-run/postmerge40b/ 的输出里读。用法：docs-r40d.py <检出> [--write] [--strict-first]
"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
BT = chr(96)
def T(x): return BT + x + BT
SA = "bf8fbe82"       # 第 40 轮第二个提交；要改的行从它里面取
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
RES = "/tmp/r39-run/postmerge40b/"
def file(p): return io.open(RES + p, encoding="utf-8").read()
py2 = file("pytest.txt"); mc2 = file("model-check.txt")
PYS2 = [l for l in py2.split(NL) if re.match(r"^[0-9]+ passed", l)][-1].strip()
assert py2.rstrip(NL).endswith("pytest rc=0") and PYS2.startswith("470 passed"), PYS2
MC2 = [l for l in mc2.split(NL) if re.search(r"pass=[0-9]+ fail=[0-9]+", l)][-1].strip()
assert "model_check rc=0" in mc2 and MC2.endswith("pass=15 fail=0"), MC2
VER = io.open(RES + "verify2/verify.out", encoding="utf-8").read()
VEROUT = io.open(RES + "verify2.out", encoding="utf-8").read()       # 驱动的标准输出（最后一行是 VERIFY RESULT）
assert "六个文档和提交里的逐字节相同" in VER and "检出还原干净" in VER and "VERIFY RESULT: PASS" in VEROUT, (VER[-200:], VEROUT[-80:])
W11 = re.search(r"从 clone 到 SuperAgent 就绪合计=([0-9.]+) 秒", io.open("/tmp/r39-run/postmerge40/accept/out/11-clean-install-walk.txt", encoding="utf-8", errors="replace").read()).group(1)
assert W11 == "87.87", W11
for p in (LP, HP, AP, PP, RP):
    out[p] = rd(p)

# ---------------- work/LOG.md
log = out[LP]
log = reline(log, "**全量、清单（作者；在 9cb10cef", fix(line_at(SA, LP, "**全量、清单（作者；在 9cb10cef"), [
    ("第 11 步（干净安装实走）从 clone 到 SuperAgent 就绪 87.88 秒（脚本计时 92 秒）",
     "第 11 步（干净安装实走，清单计时 92 秒）里从 clone 到 SuperAgent 就绪 87.87 秒（走查自己计的合计；RESULT 行的 T+ 是 87.88）"),
    ("收尾时 结束时：app=0", "收尾时 app=0"),
    ("清单没有重跑，全量在 PR 正文里记。",
     "清单没有重跑；它自己的全量在它的干净检出上 " + T(PYS2) + "、model_check " + MC2 + "，文档脚本从 c9c39f0e 挨着重放，六个文档和提交里的逐字节相同"
     "（m30 的 pytest-2.txt、model-check-2.txt、verify-2.out）。"),
], "LOG 全量那一段"), "LOG 第 40 轮 全量、清单（复查之后改准）")
log = reline(log, "**只读审查（review-r40a，在 9cb10cef 上；", fix(line_at(SA, LP, "**只读审查（review-r40a，在 9cb10cef 上；"), [
    ("阻塞的 4 条都是和事实对不上的话：(1)", "阻塞的 4 条都是和事实对不上的话（3 条在文档里，1 条是脚本里的报错话）：(1)"),
], "LOG 只读审查那一段"), "LOG 第 40 轮 只读审查（转述改准）")
log = reline(log, "**处置（第二个提交）。**", fix(line_at(SA, LP, "**处置（第二个提交）。**"), [
    ("ACCEPTANCE 那一句分开写（守卫那一条在三个文档守卫里跑过，clone_source_test.py 的那几条在它自己那一遍里）；",
     "ACCEPTANCE 那一句分开写了一半（守卫那一条在三个文档守卫里跑过，clone_source_test.py 的那几条在它自己那一遍里；后半句没改，复查指出，第三个提交改掉）；"),
    ("处置之后的这个提交请了复查，结果记在 PR 正文里。",
     "处置之后的这个提交（bf8fbe82）请了复查（review-r40a；结论文件的修改时间是 05:36）：不通过，阻塞 2 条、记录不阻塞 4 条（全文和任务书入 m30 的 reviews/recheck-1.md、recheck40-1-prompt.md）。"
     "它核过：代码改动（clone_stderr_safe、K-084 的守卫、ac1-lib.sh 的报错话、新测试）是对的；新测试对着 9cb10cef 的库是红的；四个变异都红，它另试的两种（吞掉 AssertionError、正文里自己 skipTest）也红；"
     "clone_stderr_safe 的 11 种输入返回值都对；文档按 a、c、b 从 c9c39f0e 重放逐字节相同；m30 能逐字节重出、SHA256SUMS 列全；各文档引的数一致；收集数 470；幻觉日志 225 条；新加的行里没有像凭证的串。"
     "阻塞的 2 条：(1) ACCEPTANCE 的 pytest 行里，第 40 轮多的那两条插在「这些之后在 ed3b560e 上跟着全量整遍跑过」前面，读起来像第 40 轮的测试也在 ed3b560e 上跑过；连带 PLAN 和更新说明里「都在第二个提交里改掉」对第 2 条只对了一半。"
     "(2) 同一行写 bf8fbe82 相对 c9c39f0e「只多了判据脚本 clone 失败那一支、测试和文档」，漏了证据。不阻塞的 4 条：87.88 和走查自己计的 87.87 差 0.01；「新加的 10 条都用 K-079 的报错」说满了（7 条用、3 条不用）；"
     "转述它的结论时两处走样；「收尾时 结束时」重复一个词、docs-r40b.py 的说明漏了 docs-r40c.py。它没核的：bf8fbe82 自己的全量和清单、PR 正文、换顺序重放、清单 14 步各自的判据。"),
], "LOG 处置那一段"), "LOG 第 40 轮 处置（第二个提交，补上复查）")
N40H = ("**处置（第三个提交）。** 阻塞的 2 条：(1) ACCEPTANCE 那一行里第 40 轮的两条挪到「这些之后在 ed3b560e 上跟着全量整遍跑过」后面，并写明这 11 条是在 bf8fbe82 上整遍跑过的（470 条）；"
        "(2)「只多了判据脚本 clone 失败那一支、测试和文档」补上「证据」。连带 PLAN 和更新说明里「都在第二个提交里改掉」改成逐条写清哪一笔改的。"
        "不阻塞的 4 条：87.88 改成走查自己计的 87.87（RESULT 行的 T+ 是 87.88）；「新加的 10 条都用 K-079 的报错」改成 7 条用、3 条不用；转述结论的两处走样改准；「收尾时 结束时」去掉重复的词，docs-r40b.py 的说明补上 docs-r40c.py。"
        "幻觉日志新增 H-226（事实记错）、H-227（工具误用：核对脚本第一版拿暂存区比），共 227。bf8fbe82 自己的全量、model_check 和文档脚本的核对入 m30（pytest-2.txt、model-check-2.txt、verify-2.out、patches/verify-r40.sh）。"
        "这个提交请了复查，结果记在 PR #74 正文里。")
even_bold(N40H, "N40H")
if "**处置（第三个提交）。**" not in log:
    assert log.rstrip(NL).endswith(line_with(log, "**处置（第二个提交）。**")), "LOG 的最后一段不是「处置（第二个提交）」"
    log = add_paras(log, [N40H], "LOG 第 40 轮 处置（第三个提交）一段")
else:
    log = reline(log, "**处置（第三个提交）。**", N40H, "LOG 第 40 轮 处置（第三个提交）")
out[LP] = log

# ---------------- 幻觉日志
hl = out[HP]
H225 = ("| H-225 | 第 40 轮只读审查指出（review-r40a，在 9cb10cef 上） | 事实记错 | 第一笔里有四处和事实对不上：(1) work/LOG.md 写「新加的 9 条对着没改的代码全红」，m30 的 README 和提交说明写「9 failed」——读起来都像 9 条新测试都红，"
        "实际 red-20.txt 是 9 failed、33 passed（红的是 6 条新测试加 1 条改过的旧测试，另 3 条新测试本来就是绿的）；(2) ACCEPTANCE 写那 9 条「在三个文档守卫里跑过」，它们不在那三个文件里；"
        "(3) PLAN 里 K-084 一行开着、一行勾了；(4) ac1-lib.sh 的判断加了要认 clone_stderr_safe，报错话没改 "
        "| 写「全红」时没有回读 red-20.txt 的失败名单，把「9 failed」当成「9 条新测试都红」；写守卫那句时把「跟着全量跑过」和「在三个文档守卫里跑过」混了；改 PLAN 时只加了新行、没回去勾旧行；改判断时没顺手改报错话 "
        "| 只读审查者：对着输出文件、测试名单和 PLAN 逐处核 "
        "| 第二个提交：四处都改（第 2 条只改了一半，第三个提交改完）；引「几条红」的话改成照失败名单数 "
        "| work/LOG.md 第 40 轮「K-085 修掉」「只读审查」「处置」；m30 的 reviews/review-1.md |")
H226 = ("| H-226 | 第 40 轮第二个提交的复查指出（review-r40a，在 bf8fbe82 上） | 事实记错 | 三处：(1) ACCEPTANCE 的 pytest 行里，第 40 轮多的那两条插在「这些之后在 ed3b560e 上跟着全量整遍跑过」前面，读起来像第 40 轮的测试也在 ed3b560e 上跑过"
        "（它们是后来才有的；470 条是在 bf8fbe82 上整遍跑过的）；(2) 同一行写 bf8fbe82 相对 c9c39f0e「只多了判据脚本 clone 失败那一支、测试和文档」，漏了证据（31 个改动文件里 21 个是证据）；"
        "(3) 连带 PLAN 和更新说明里「都在第二个提交里改掉」——上一份阻塞的第 2 条只改了一半 "
        "| 往一行里插新句子时只看了新句子，没有回读整行的先后；写「只多了什么」时没有回看 diff --stat；写「都改掉了」时没有逐条对回上一份的清单 "
        "| 只读审查者：回读整行、对 diff --stat、逐条对清单 "
        "| 第三个提交：两条挪到 ed3b560e 那句后面并写明 470 条在哪跑过；补上「证据」；「都改掉了」改成逐条写清哪一笔改的 "
        "| work/LOG.md 第 40 轮「处置（第二个提交）」「处置（第三个提交）」；m30 的 reviews/recheck-1.md |")
H227 = ("| H-227 | 第 40 轮核对第二个提交的文档脚本时自己发现（作者） | 工具误用 | r40-run/verify-r40.sh（入库在 m30 的 patches/）第一版用 " + T("git diff --quiet -- <六个文档>") + " 判断重放结果和提交里的是不是一样——"
        + T("git checkout c9c39f0e -- <文档>") + " 之后暂存区里是旧版本，这条命令是在和暂存区比，六个文档全报「不一样」，VERIFY RESULT: FAIL；文档其实逐字节相同 "
        "| 写核对脚本时忘了 checkout <提交> -- 会同时改暂存区 "
        "| 作者：读输出发现「不一样」的行数正好等于两个提交的改动量，去查命令的语义 "
        "| 改成 " + T("git diff --quiet HEAD -- <文档>") + "；重跑 PASS "
        "| work/LOG.md 第 40 轮「处置（第三个提交）」；m30 的 verify-2.out |")
for h in (H225, H226, H227):
    assert h.count("|") == 9, (h[:12], h.count("|"))
if "| H-226 |" not in hl:
    hl = insert_after(hl, "| H-225 |", [H226, H227], "H-226、H-227")
else:
    hl = reline(hl, "| H-226 |", H226, "H-226")
    hl = reline(hl, "| H-227 |", H227, "H-227")
hl = reline(hl, "| H-225 |", H225, "H-225（转述改准）")
hl = bump(hl, "事实记错", (36,), 37)
hl = bump(hl, "工具误用", (78,), 79)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(SA, HP, VK), [("第 40 轮只读审查之后四条；", "第 40 轮只读审查之后四条，复查之后两条；")], "版本行"), "幻觉日志版本行（枚举）")
rows = [l for l in hl.split(NL) if re.match(r"[|] H-[0-9]{2,3} [|]", l)]
cats = {}
for l in hl.split(NL):
    if l.startswith("| ") and l.count("|") == 4 and l.split("|")[3].strip().isdigit():
        cats[l.split("|")[1].strip()] = int(l.split("|")[3].strip())
assert len(rows) == sum(cats.values()) == 227, (len(rows), cats)
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), sum(cats.values())))
out[HP] = hl

# ---------------- ACCEPTANCE
ac = out[AP]
PYROW = "| " + T("python3 -m pytest -q scripts/tests")
ac = swap(ac, AP, PYROW, fix(line_at(SA, AP, PYROW), [
    ("470 条全过（收集到的条数；最后一次整遍跑过的是 " + T("9cb10cef") + " 上的 469 条，见下；",
     "470 条全过（最后一次整遍跑过的是 " + T("bf8fbe82") + "，见下；收集到的条数也是 470；"),
    ("按时间从近到远，整遍跑过的五次是：",
     "按时间从近到远，整遍跑过的六次是：" + T("bf8fbe82") + "（PR #74 的第二个提交，在它的干净检出上）：" + PYS2 + "（" + T(M30 + "pytest-2.txt") + "）；"),
    ("只多了判据脚本 clone 失败那一支、测试和文档）", "只多了判据脚本 clone 失败那一支、测试、文档和证据）"),
    ("；第 40 轮又多 1 条（PLAN 和更新说明真的被查，K-084），在三个文档守卫里跑过（37 passed，" + T(M30 + "tdd/guard-21.txt") + "）；" +
     T("clone_source_test.py") + " 多的那几条是在它自己那一遍里跑过的（39 passed，" + T(M30 + "tdd/green-21.txt") + "）；这些之后在 " + T("ed3b560e") + " 上跟着全量整遍跑过，见本格开头）",
     "；这些之后在 " + T("ed3b560e") + " 上跟着全量整遍跑过，见本格开头）。第 40 轮又多 11 条：1 条（PLAN 和更新说明真的被查，K-084）在三个文档守卫里跑过（37 passed，" + T(M30 + "tdd/guard-21.txt") + "），" +
     T("clone_source_test.py") + " 多的 10 条是在它自己那一遍里跑过的（39 passed，" + T(M30 + "tdd/green-21.txt") + "）；这 11 条在 " + T("bf8fbe82") + " 上跟着全量整遍跑过，见本格开头"),
], "ACCEPTANCE pytest 行"), "ACCEPTANCE pytest 行（复查之后：先后顺序、证据、bf8fbe82 那一遍）")
out[AP] = ac

# ---------------- PLAN
pl = out[PP]
pl = swap(pl, PP, "- [x] 第 40 轮的收尾：",
          "- [x] 第 40 轮的收尾：在 9cb10cef 的干净检出上全量 469 passed、model_check 15/0、入库的验收清单 14 步一致（证据 m30）；只读审查（review-r40a，在 9cb10cef 上）不通过，阻塞 4 条、不阻塞 6 条，第二个提交处置；"
          "第二个提交（" + T("bf8fbe82") + "）的复查不通过，阻塞 2 条、不阻塞 4 条，第三个提交处置（ACCEPTANCE 那一行里第 40 轮的两条挪到 ed3b560e 那句后面、补上「证据」；连带改掉这里和更新说明里「都在第二个提交里改掉」）；"
          "bf8fbe82 的干净检出上全量 470 passed、model_check 15/0，文档脚本从 c9c39f0e 挨着重放逐字节相同；第三个提交的复查结果记在 PR #74 正文里。",
          "PLAN 第 40 轮的收尾那一条")
out[PP] = pl

# ---------------- RELEASE-NOTES
rn = out[RP]
rn = swap(rn, RP, "- **改了什么**：" + T("scripts/lib/clone-source.sh") + " 多一个函数",
          fix(line_at(SA, RP, "- **改了什么**：" + T("scripts/lib/clone-source.sh") + " 多一个函数"),
              [("新加的 10 条用的是第 39 轮 K-079 实测留下的 git 原样报错（近亲）", "新加的 10 条里 7 条用的是第 39 轮 K-079 实测留下的 git 原样报错（近亲）")], "更新说明「改了什么」"),
          "更新说明「改了什么」（几条用 K-079 的报错）")
rn = swap(rn, RP, "- **只读审查**：",
          "- **只读审查**：第一笔（" + T("9cb10cef") + "，review-r40a）不通过：阻塞 4 条、不阻塞 6 条（m30 的 " + T("reviews/review-1.md") + "）——阻塞的 4 条都是和事实对不上的话（3 条在文档里，1 条是脚本里的报错话），第二个提交处置；"
          "改法本身它用真 git 核过是对的。第二个提交（" + T("bf8fbe82") + "）的复查不通过：阻塞 2 条、不阻塞 4 条（m30 的 " + T("reviews/recheck-1.md") + "），第三个提交处置；它的复查见 PR #74 正文。",
          "更新说明「只读审查」")
rn = swap(rn, RP, "- **重跑**：在 " + T("9cb10cef") + " 的干净检出上",
          fix(line_at(SA, RP, "- **重跑**：在 " + T("9cb10cef") + " 的干净检出上"),
              [("只读审查处置的那一笔多 1 条测试，收集到的 470 条；它自己的全量记在 PR 正文里。",
                "只读审查处置的那一笔（" + T("bf8fbe82") + "）多 1 条测试：在它的干净检出上全量 " + T(PYS2) + "、model_check " + MC2 + "，文档脚本从 c9c39f0e 挨着重放、六个文档和提交里的逐字节相同（" +
                T(M30 + "pytest-2.txt") + "、" + T(M30 + "model-check-2.txt") + "、" + T(M30 + "verify-2.out") + "）。")], "更新说明「重跑」"),
          "更新说明「重跑」（bf8fbe82 那一遍）")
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
