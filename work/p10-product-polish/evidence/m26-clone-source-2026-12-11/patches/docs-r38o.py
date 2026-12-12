#!/usr/bin/env python3
"""第九次复核（日志 PR #71）的处置。从 d70740c8 的状态往前走，就地改。
用法：先跑 mk27readme2.py 生成干净的 m27 README 到 /tmp/r38-run/m27-README.md，再 python3 docs-r38o.py <仓库> [--write]
m27 的 README 是「生成脚本的干净产物 + 第七、八、九次复核三段 + reviews 行」叠出来的，每次从头叠；
其它文档每一处替换都是「旧锚点在就替换，不在就要求新文本已经在」。跑几遍结果都一样。"""
import io, os, re, sys
BT = chr(96)
T = lambda s: BT + s + BT
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
NL = chr(10)
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M27 = "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/"
out = {}
def rd(p): return io.open(R + "/" + p, encoding="utf-8").read()
def fwd(s, pairs, what):
    """按现状往前推一步：pairs 里第一个恰好出现一次的旧文本换成对应的新文本；都不命中就要求最后一个新文本已经在。"""
    for o, n in pairs:
        if s.count(o) == 1:
            return s.replace(o, n)
    assert s.count(pairs[-1][1]) == 1, (what, [s.count(o) for o, _ in pairs], s.count(pairs[-1][1]))
    return s

# ---------------- m27 的 README：干净产物 + 三段复核
head = io.open("/tmp/r38-run/m27-README.md", encoding="utf-8").read()      # mk27readme2.py 的产物（不带第七、八、九次）
old = io.open("/tmp/r38-run/m27-README-HEAD.md", encoding="utf-8").read()   # d70740c8 里的那一份（第七、八次的文字从这里原样取；git show HEAD:… > 这个文件）
def para(text, key):
    k = text.find(NL + key)
    assert k >= 0, key
    e = text.find(NL + NL, k + 1)
    return text[k + 1:e]
P7 = para(old, "**第七次复核（同一位审查者，在 af556adb 上")
P8 = para(old, "**第八次复核（新派的 review-r38c")
P8 = fwd(P8, [("三条都处置了。它核过没问题的：", "三条都在后续提交里改（第八次复核那时 m26 那一句还没落地，见下面第九次复核）。它核过没问题的：")], "P8-a")
P8 = fwd(P8, [("另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来比实数少（上面那一行是定稿时现算的：顶层 4 个 .out、out/ 14 个、shots/ 13 张、走查 10 个输出加 3 张、演示 20 个加 8 张，合计 72；审查者数到的 65 是 af556adb 时的数，那时 demo/ 还没收全）。",
               "另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来原来少了 2 个（shots/ 下的两个文本输出，第九次复核指出，已在文件表里补上）。")], "P8-b")
P9 = ("**第九次复核（review-r38c，在 d70740c8 上，21:48–21:58；结论在 reviews/recheck-9.md）：不通过；必改 3 条，不阻塞 5 条。** 必改：(1) 上一个提交说的六处只落了五处——m26 的 README「没做的」那一句还是旧的（文档脚本末尾又从磁盘重读，把改过的那一份盖掉了），H-213 第 7 格、work/LOG.md 和这一页却写着「六处都写了」；(2) 这一页里第八次复核那一段放错了小节（在「没做的」下面），括号里对文件数的解释也不对（run/ 从 af556adb 起一直是 65 个；文件表那一行少的 2 个是 shots/ 下的文本输出）；(3) PR 正文还是 212 条、没写后面三个提交。不阻塞的 5 条：ACCEPTANCE 那句「作者做的」还是两遍；work/LOG.md 那一段段尾多一个加粗记号；这一页的 reviews 行没列 recheck-8.md、m26 文件表里的补丁名不是实际文件名；文档脚本还有两条睡着的路，「+0 行」也证明不了内容没变；d70740c8 的提交说明把 f3769235 做的事写成了自己做的。它核过没问题的：H-213 是 8 格、分类 29 + 27 + 75 + 75 + 7 = 213、主表 213 行；文档脚本干跑两遍 +0 行、带 --write 跑两遍内容不变；这一页的生成脚本重跑加文档脚本，产物和入库的逐字节相同；af556adb..d70740c8 新增 930 行没有凭证；SHA256SUMS 列全；文档守卫 34 passed。它没核的：全量、清单、20 单元、截图；m26 那六处是不是还留在主工作区没提交（作者核过：不在）。")
RV_OLD = "| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |"      # 生成脚本 mk27readme.py 原有的那一行
RV_NEW = "| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录）；recheck-7.md（第七次复核）；recheck-8.md（第八次复核，另一位审查者）；recheck-9.md（第九次复核） |"
assert head.count(RV_OLD) == 1, ("reviews row", head.count(RV_OLD))
r27 = head.replace(RV_OLD, RV_NEW)
assert "### 合并前" in r27 and r27.count(NL + "## 没做的" + NL) == 1
k = r27.find(NL + "## 没做的" + NL)
r27 = r27[:k] + NL + "### 合并后（审这个日志提交）" + NL + NL + P7 + NL + NL + P8 + NL + NL + P9 + NL + r27[k:]
out[M27 + "README.md"] = r27

# ---------------- work/LOG.md
log = rd("work/LOG.md")
if "**第九次复核（review-r38c" not in log:
    assert log.endswith(NL)
    log += NL.join(["",
        "**第九次复核（review-r38c，在 d70740c8 上，21:48–21:58；结论入库为 m27 的 reviews/recheck-9.md）：不通过；必改 3 条，不阻塞 5 条。** 必改：(1) f3769235 说的六处只落了五处——m26 的 README「没做的」那一句还是旧的（docs-r38n.py 末尾又从磁盘重读，把改过的那一份盖掉了），H-213 第 7 格、这里和 m27 的 README 却写着「六处都写了」；(2) m27 的 README 里第八次复核那一段放错了小节，括号里对文件数的解释也不对（run/ 一直是 65 个，65 不是旧数；文件表那一行少的 2 个是 shots/ 下的文本输出）；(3) PR 正文还是 212 条、没写后面三个提交。不阻塞 5 条：ACCEPTANCE 那句「作者做的」还是两遍；这一页段尾多一个加粗记号；m27 的 reviews 行没列 recheck-8.md、m26 文件表里的补丁名不是实际文件名；docs-r38n.py 还有两条睡着的路，「+0 行」证明不了内容没变；d70740c8 的提交说明把 f3769235 做的事写成了自己做的。",
        "",
        "**处置（都在下一个提交里；另起一个脚本 docs-r38o.py，不再在 docs-r38n.py 上叠补丁）。** (1) m26 那一句改成实情；H-213 第 7 格、这里、m27 的说法都改成「五处落地、第六处第九次才落地」。(2) 第八次那一段挪进「合并后」小节（现在这一页是「生成脚本的干净产物 + 三段复核」叠出来的，每次从头叠），括号改成实数；文件表 run/ 那一行把 shots/ 下的文本数进去。(3) PR 正文重写。不阻塞的 5 条：ACCEPTANCE 只说一遍；段尾的记号去掉；两个文件表改对；出口处打印每个文件「内容变没变」（落成工具）；d70740c8 的提交说明在 PR 正文里更正。它核过没问题的：H-213 是 8 格、分类 29 + 27 + 75 + 75 + 7 = 213、主表 213 行；docs-r38n.py 干跑两遍 +0 行、带 --write 跑两遍内容不变；m27 的 README 生成脚本重跑加 docs-r38n.py，产物和入库的逐字节相同；af556adb..d70740c8 新增 930 行没有凭证；SHA256SUMS 列全；文档守卫 34 passed。",
        "",
        "**又出的错（第九次复核指出）。** H-214：文档脚本每跑一遍都把一处改动算出来又丢掉（末尾从磁盘重读），出口处只打行数差，「+0 行」正好把它藏住——同一个提交的说明和三份文档里都写着「六处都写了」。和 H-213 是同一类（写完没有对着计划逐项核），另记一条：这次的错在工具的出口上。",
        ""])
log = fwd(log, [("文档守卫 34 passed。（这段记在 H-213 里。）", "文档守卫 34 passed。（这段记在 H-213 里）")], "log-tail")
out["work/LOG.md"] = log

# ---------------- m26 的 README：那一句 + 文件表
r26 = rd(E + "README.md")
r26 = fwd(r26, [
    ("- 合并后的回测（m27）和 457 条的整遍是作者做的，没有再请复核。", "- 合并后的回测（m27）和 457 条的整遍是作者做的；日志提交请只读审查看了三次（第七次：通过，必改 0 条、不阻塞 2 条；换了一位审查者之后第八次：不通过，必改 1 条；第九次：不通过，必改 3 条——后两次指的都是日志提交自己漏写和放错的内容，见 m27 的「只读审查」）。"),
    ("- 合并后的回测（m27）和 457 条的整遍是作者做的；日志提交请同一位审查者看过两次（第七次：通过，必改 0 条、不阻塞 2 条；换了一位审查者之后的第八次：不通过，必改 1 条；第九次：不通过，必改 3 条——后两次指的是日志提交自己漏写和放错的内容，见 m27 的「只读审查」）。", "- 合并后的回测（m27）和 457 条的整遍是作者做的；日志提交请只读审查看了三次（第七次：通过，必改 0 条、不阻塞 2 条；换了一位审查者之后第八次：不通过，必改 1 条；第九次：不通过，必改 3 条——后两次指的都是日志提交自己漏写和放错的内容，见 m27 的「只读审查」）。"),
], "26-1")
TABLE = "recheck6-prompt.md；第七次到第九次复核之后（日志提交）：docs-r38n.py、docs-r38o.py、改过它们俩的补丁（patch-docs-n*.py、patch-n*.py、patch-o*.py）、msg-log2.txt 到 msg-log5.txt 等 |"
r26 = fwd(r26, [
    ("recheck6-prompt.md 等 |", TABLE),
    ("recheck6-prompt.md；第七次复核之后（这个提交）：docs-r38n.py、msg-log2.txt 等 |", TABLE),
    ("recheck6-prompt.md；第七次复核之后（这个提交）：docs-r38n.py、patch-docs-n5 到 n16.py、msg-log2.txt、msg-log3.txt 等 |", TABLE),
], "26-2")
m = re.search("共 [0-9]+ 个文件，另有本页和 SHA256SUMS（[0-9]+ 行）", r26)
assert m
n = 0
for root, _, fs in os.walk(R + "/" + E):
    for f in fs:
        if os.path.relpath(os.path.join(root, f), R + "/" + E) in ("README.md", "SHA256SUMS"):
            continue
        n += 1
r26 = r26.replace(m.group(0), "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）" % (n, n + 1))
out[E + "README.md"] = r26

# ---------------- 幻觉日志：H-213 第 7 格的说法改成实情；版本行、分类、H-214
hl = rd("docs/product/AI-HALLUCINATION-LOG.md")
hl = fwd(hl, [("缩进改回来、重跑之后六处都写了。防再犯只靠纪律：", "缩进改回来、重跑之后写了五处，第六处（m26 文件表那一句）又被脚本末尾从磁盘重读那一段盖掉，第九次复核才指出、才落地——同一个提交里说「六处都写了」，其实没有。防再犯只靠纪律：")], "H213")
if "第九次复核之后一条" not in hl:
    hl = fwd(hl, [("第六次复核之后一条，写日志时自己又查出一条；", "第六次复核之后一条，写日志时自己又查出一条，第七次复核（日志提交）之后一条；")], "H1a")
    hl = fwd(hl, [("第七次复核（日志提交）之后一条；", "第七次复核（日志提交）之后一条，第九次复核之后一条；")], "H1b")
w = [l for l in hl.split(NL) if l.startswith("| 工具误用 |")]
assert len(w) == 1
for a, b in (("| 74 |", "| 75 |"), ("| 75 |", "| 76 |")):
    if w[0].endswith(a):
        hl = hl.replace(w[0], w[0][:-len(a)] + b)
        w = [l for l in hl.split(NL) if l.startswith("| 工具误用 |")]
assert w[0].endswith("| 76 |"), w[0][-12:]
h213 = [l for l in hl.split(NL) if l.startswith("| H-213 |")]
assert len(h213) == 1
if "| H-214 |" not in hl:
    hl = hl.replace(h213[0], h213[0] + NL + "| H-214 | 第 38 轮第九次复核之后 | 工具误用 | 文档脚本（docs-r38n.py）每跑一遍都把 m26 文件表那一处改动算出来又丢掉：末尾从磁盘重读，把改过的那一份盖掉；出口处只打行数差，「+0 行」正好把它藏住。于是同一个提交的说明和三份文档里写着「六处都写了」，其实只落了五处（上一条 H-213 说的就是这六处） | 改脚本的时候补丁一段一段往后接，出口处重读了磁盘；打印只看行数差，没看内容变没变 | 第九次复核（review-r38c）对着每个文件逐处核 | 末尾改成从这一遍的结果里取；出口处打印每个文件「内容变没变」；说法改成实情；不再在那个脚本上叠补丁，另起 docs-r38o.py（m27 那一页改成「干净产物 + 三段复核」每次从头叠）。防再犯落成工具的一半：出口处的内容比对在 docs-r38o.py 里；「跑完对着计划逐项数」还只靠纪律 | work/LOG.md 第 38 轮「第九次复核」；m27 的 reviews/recheck-9.md |")
out["docs/product/AI-HALLUCINATION-LOG.md"] = hl

# ---------------- RELEASE-NOTES、ACCEPTANCE、KNOWN-ISSUES
rn = rd("docs-public/RELEASE-NOTES.md")
rn = fwd(rn, [("日志提交复核之后又新增一条（H-213：PR 正文里的文件数拿了一个现成的数），共 213 条。", "日志提交复核之后又新增一条（H-213：PR 正文里的文件数拿了一个现成的数），第九次复核之后又新增一条（H-214：文档脚本把一处改动算出来又丢掉，出口处只打行数差），共 214 条。")], "N1")
out["docs-public/RELEASE-NOTES.md"] = rn
ac = rd("docs/product/ACCEPTANCE.md")
ac = fwd(ac, [
    ("）是作者做的；记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。", "）；记它的那个日志提交请只读审查看了三次（第七次通过；换了一位之后第八次、第九次各指出日志提交自己的错，都处置了）。"),
    ("）；记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。", "）；记它的那个日志提交请只读审查看了三次（第七次通过；换了一位之后第八次、第九次各指出日志提交自己的错，都处置了）。"),
], "A1")
out["docs/product/ACCEPTANCE.md"] = ac
ki = rd("docs/product/KNOWN-ISSUES.md")
ki = fwd(ki, [("第七次审的是记合并后回测的日志提交（通过，必改 0 条、不阻塞 2 条）。重跑都是作者做的。", "第七次审的是记合并后回测的日志提交（通过，必改 0 条、不阻塞 2 条），之后换了一位审查者又审了两次（第八次、第九次：日志提交自己漏写和放错的内容，都处置了）。重跑都是作者做的。")], "K1")
out["docs/product/KNOWN-ISSUES.md"] = ki

for p, s in out.items():
    o = rd(p)
    print("%s %+d 行；内容%s" % (p, s.count(NL) - o.count(NL), "变了" if s != o else "没变"))
    assert not re.search("@@[A-Z_0-9]+@@", s), p
    if WRITE:
        io.open(R + "/" + p, "w", encoding="utf-8").write(s)
print("已写" if WRITE else "干跑", len(out), "个文件")
