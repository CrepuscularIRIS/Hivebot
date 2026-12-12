#!/usr/bin/env python3
"""第九次、第十次复核（日志 PR #71）的处置。
用法：
  1. 先生成 m27 干净的 README（不带合并后那几段复核），写到 /tmp/r38-run/m27-README.md：
       M27_SRC=<合并后回测的原件> M27_SHOTS="$(cat <m27>/patches/shots-m27.txt)" python3 <m27>/patches/mk27readme2.py <仓库> 5b536066 p10-r38-log
  2. python3 docs-r38o.py <仓库> [--write] [--strict-first]
m27 的 README = 干净产物 + reviews 行 + 「合并后」小节（第七到第十次四段），每次从头叠；
第七、八次的文字从 d70740c8 里的那一页原样取。
其它文档每一处都走 fwd：旧锚点在就换（记「已改」），不在就要求新文本已经在（记「已有」）。
每一处改动起跑前先对一遍它的旧文本在指定的旧提交里真的这样写：那个提交里必须正好有一个旧文本出现一次
（第十次复核必改 1 的那一对错锚点在两个旧提交里都找不到，现在起不来）。
--strict-first：从这一批改动之前的状态起跑第一遍时用，出现「已有」就报错。
跑几遍结果都一样；出口处逐个文件打印「内容变了／没变」。"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
FENCE = chr(96) * 3
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M27 = "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/"
BASE, LAST = "d70740c8", "69bdfc30"        # 上一个文档状态、第九次复核审的那个提交
EDITS = []
out = {}
def rd(p): return io.open(R + "/" + p, encoding="utf-8").read()
_AT = {}
def at(rev, p):
    if (rev, p) not in _AT:
        _AT[rev, p] = subprocess.check_output(["git", "-C", R, "show", rev + ":" + p]).decode("utf-8")
    return _AT[rev, p]
def note(status, what):
    EDITS.append((status, what))
    if STRICT:
        assert status != "已有", ("第一遍就已是改完的样子：这一处没有真的改到，去看原文", what)
def fwd(s, pairs, what, path, states=(BASE, LAST)):
    """pairs = [(旧, 新), …]：第一个正好出现一次的旧文本换成新；都不在就要求新文本已经在。
    states 里每一份（旧提交里的，或 WORK = 起跑时工作区里的），都必须正好有一个旧文本出现一次，或者已经是改完的样子——旧文本不是凭印象写的。"""
    n = pairs[-1][1]
    for rev in states:
        t = rd(path) if rev == "WORK" else at(rev, path)      # WORK = 起跑时工作区里的那一份
        c = [t.count(o) for o, _ in pairs]
        k = sum(1 for x in c if x == 1)
        assert k == 1 or (k == 0 and t.count(n) == 1), ("锚点对不上：在 " + rev + " 的 " + path + " 里，正好出现一次的旧文本有 " + str(k) + " 个（" + what + "）", c)
    for o, n in pairs:
        if s.count(o) == 1:
            note("已改", what)
            return s.replace(o, n)
    assert s.count(n) == 1, (what, [s.count(o) for o, _ in pairs], s.count(n))
    note("已有", what)
    return s

def fix(s, pairs, what):
    """用在从旧提交里取出来的文字上：每一对都必须正好出现一次。"""
    for o, n in pairs:
        assert s.count(o) == 1, (what, o[:24], s.count(o))
        s = s.replace(o, n)
    return s
def para(text, key):
    k = text.find(NL + key)
    assert k >= 0, key
    e = text.find(NL + NL, k + 1)
    return text[k + 1:e]

# ---------------- m27 的 README：干净产物 + reviews 行 + 「合并后」小节
P8_FIX = [("三条都处置了。它核过没问题的：", "三条都在后续提交里改（第八次复核那时 m26 那一句还没落地，见下面第九次复核）。它核过没问题的："),
          ("另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来比实数少（上面那一行是定稿时现算的：顶层 4 个 .out、out/ 14 个、shots/ 13 张、走查 10 个输出加 3 张、演示 20 个加 8 张，合计 72；审查者数到的 65 是 af556adb 时的数，那时 demo/ 还没收全）。",
           "另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来原来少了 2 个（shots/ 下的两个文本输出，第九次复核指出，已在文件表里补上）。")]
old27 = at(BASE, M27 + "README.md")
P7 = para(old27, "**第七次复核（同一位审查者，在 af556adb 上")
P8 = fix(para(old27, "**第八次复核（新派的 review-r38c"), P8_FIX, "P8")
P9 = ("**第九次复核（review-r38c，在 d70740c8 上，21:48–21:58；结论在 reviews/recheck-9.md）：不通过；必改 3 条，不阻塞 5 条。** 必改：(1) 上一个提交说的六处只落了五处——m26 的 README「没做的」那一句还是旧的（文档脚本末尾又从磁盘重读，把改过的那一份盖掉了），f3769235 的提交说明和 H-213 第 7 格里却写着「六处都写了」（第九次复核的原话是「H-213 第 7 格、work/LOG.md 和这一页」；第十次复核核过：字面这样写的只有提交说明和 H-213 第 7 格）；(2) 这一页里第八次复核那一段放错了小节（在「没做的」下面），括号里对文件数的解释也不对（run/ 从 af556adb 起一直是 65 个；文件表那一行少的 2 个是 shots/ 下的文本输出）；(3) PR 正文还是 212 条、没写后面三个提交。不阻塞 5 条：ACCEPTANCE 那句「作者做的」还是两遍；work/LOG.md 那一段段尾多一个加粗记号；这一页的 reviews 行没列 recheck-8.md、m26 文件表里的补丁名不是实际文件名；文档脚本还有两条睡着的路，「+0 行」也证明不了内容没变；d70740c8 的提交说明把 f3769235 做的事写成了自己做的。它核过没问题的：H-213 是 8 格、分类 29 + 27 + 75 + 75 + 7 = 213、主表 213 行；文档脚本干跑两遍 +0 行、带 --write 跑两遍内容不变；这一页的生成脚本重跑加文档脚本，产物和入库的逐字节相同；af556adb..d70740c8 新增 930 行没有凭证；SHA256SUMS 列全；文档守卫 34 passed。它没核的：全量、清单、20 单元、截图；m26 那六处是不是还留在主工作区没提交（作者核过：不在）。")
P10 = ("**第十次复核（新派的 review-r38d，在 69bdfc30 上，22:17–22:45；只看第九次那 8 条的处置；结论在 reviews/recheck-10.md）：不通过；必改 2 条，不阻塞 5 条。** 必改：(1) 第九次的不阻塞 2 没有落地——work/LOG.md 第八次复核那一段段尾还多一个加粗记号：文档脚本里那一对锚点的旧文本抄错了一个标点（把句号写进了括号），找不到旧锚点时的兜底判断（「新文本已经在」）恰好被真文本开头的一截满足，函数原样返回；ACCEPTANCE、KNOWN-ISSUES、work/LOG.md、PR 正文和 69bdfc30 的提交说明五处却写着已去掉；(2) H-213 第 7 格和 H-214 第 3、7 格三处说法不实：被脚本丢掉的改动是 m26 的 README「没做的」那一句，不是文件表那一行（文件表那一行 f3769235 就落了）；「末尾改成从这一遍的结果里取」没有做过（入库的 docs-r38n.py 从 d70740c8 起一个字节没动）。不阻塞 5 条：m26 文件表里的补丁名只对了一半（patch-o*.py 不在 m26 里，新加的 patch-p11 到 p13.py 没有名字）；work/LOG.md 第八次那一段的「三条都改了」没跟着这一页改；「三份文档里写着六处都写了」说多了（字面这样写的只有提交说明和 H-213 第 7 格）；三个入库的补丁脚本和落地的文字对不上；两个计数脚本数的是磁盘上的文件、不是 git 跟踪的。它核过没问题的：第九次的必改 1 到 3 都落地（m26 的 README「没做的」那一句是实情；第八次那一段在「合并后」小节；run/ 实数 65、文件表那一行把 shots/ 下的 2 个文本数了进去；PR 正文五个提交、共 214 条）；ACCEPTANCE 只说一遍；reviews 行列全；docs-r38o.py 幂等——在独立副本上干跑七个文件「内容没变」，从 d70740c8 状态带 --write 从头跑，产物和入库的 69bdfc30 逐字节相同；H-214 是 8 格、分类加起来 214、主表 214 行；两个证据目录的 SHA256SUMS 列全（sha256sum -c rc=0）；5b536066..69bdfc30 新增 3717 行没有凭证（ghp_、token= 各几处都是结论原文里列扫描模式名的句子）；文档守卫 34 passed；提到第七、八、九次复核的 17 行逐句对过。它没核的：全量、清单、20 单元、截图；主工作区；PR 的评论和评审记录。")
RV_OLD = "| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |"
RV_NEW = "| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录）；recheck-7.md（第七次复核）；recheck-8.md（第八次复核，另一位审查者）；recheck-9.md（第九次复核）；recheck-10.md（第十次复核，又一位审查者） |"
GEN_NOTE = "这一页本身分三步生成：mk27.py 把原始文件收进来 → mk27readme2.py 写出干净的这一页 → m26 的 patches/docs-r38o.py 在「只读审查」里叠上合并后的几段复核、补 reviews 行（每次从头叠）。后两步的脚本在 patches/ 和 m26 的 patches/ 里。"
head = io.open(os.environ.get("M27_CLEAN", "/tmp/r38-run/m27-README.md"), encoding="utf-8").read()
assert head.count(RV_OLD) == 1, ("reviews 行", head.count(RV_OLD))
assert "第七次复核" not in head and "### 合并后" not in head, "干净产物里不该带着合并后的几段"
r27 = head.replace(RV_OLD, RV_NEW)
note("已改", "m27 reviews 行")
k = r27.find(NL + "## 没做的" + NL)
assert k > 0 and r27[k - 1] == NL, "「## 没做的」前面要有一个空行"
r27 = r27[:k] + NL + "### 合并后（审这个日志提交）" + NL + NL + P7 + NL + NL + P8 + NL + NL + P9 + NL + NL + P10 + NL + r27[k:]
note("新加", "m27「合并后」小节（第七到第十次）")
k2 = r27.rfind(NL + FENCE + NL)
assert k2 > r27.find(NL + "## 复现" + NL)
r27 = r27[:k2 + 5] + NL + GEN_NOTE + NL + r27[k2 + 5:]
note("新加", "m27「复现」里这一页怎么生成")
for f in ("recheck-7.md", "recheck-8.md", "recheck-9.md", "recheck-10.md"):
    assert os.path.isfile(R + "/" + M27 + "reviews/" + f), f
for f in ("patch-p9.py", "patch-o3.py"):
    assert not os.path.exists(R + "/" + M27 + "patches/" + f), f
out[M27 + "README.md"] = r27

# ---------------- work/LOG.md
L8_OLD, L8_NEW = "并进 H-213。三条都改了。", "并进 H-213。三条都在后续提交里改（第八次复核那时 m26 那一句还没落地，见下面第九次复核）。"
LT_OLD, LT_NEW = "文档守卫 34 passed。（这段记在 H-213 里）。**", "文档守卫 34 passed。（这段记在 H-213 里。）"
log_last = at(LAST, "work/LOG.md")
N9A_FIX = [("H-213 第 7 格、这里和 m27 的 README 却写着「六处都写了」", "f3769235 的提交说明和 H-213 第 7 格里却写着「六处都写了」（第九次复核的原话是「H-213 第 7 格、这里和 m27 的 README」；第十次复核核过：字面这样写的只有提交说明和 H-213 第 7 格）")]
N9B_FIX = [("段尾的记号去掉；两个文件表改对；", "段尾的记号去掉（这一个提交里没有改成，第十次复核指出，再下一个提交才落地）；两个文件表改对（m26 那一行的补丁名第一次只对了一半，第十次复核指出，才改对）；")]
N9C_FIX = [("同一个提交的说明和三份文档里都写着「六处都写了」", "同一个提交的说明和 H-213 第 7 格里都写着「六处都写了」")]
N9A = fix(para(log_last, "**第九次复核（review-r38c"), N9A_FIX, "N9A")
N9B = fix(para(log_last, "**处置（都在下一个提交里；另起一个脚本 docs-r38o.py"), N9B_FIX, "N9B")
N9C = fix(para(log_last, "**又出的错（第九次复核指出）。**"), N9C_FIX, "N9C")
N10A = "**第十次复核（新派的 review-r38d，在 69bdfc30 上，22:17–22:45；只看第九次那 8 条的处置；结论入库为 m27 的 reviews/recheck-10.md）：不通过；必改 2 条，不阻塞 5 条。** 必改：(1) 第九次的不阻塞 2 没有落地——这一页第八次复核那一段段尾还多一个加粗记号：文档脚本里那一对锚点的旧文本抄错了一个标点（把句号写进了括号），找不到旧锚点时的兜底判断（「新文本已经在」）恰好被真文本开头的一截满足，函数原样返回；ACCEPTANCE、KNOWN-ISSUES、这里、PR 正文和 69bdfc30 的提交说明五处却写着已去掉；(2) H-213 第 7 格和 H-214 第 3、7 格三处说法不实：被脚本丢掉的改动是 m26 的 README「没做的」那一句，不是文件表那一行（文件表那一行 f3769235 就落了）；「末尾改成从这一遍的结果里取」没有做过（入库的 docs-r38n.py 从 d70740c8 起一个字节没动）。不阻塞 5 条：m26 文件表里的补丁名只对了一半（patch-o*.py 不在 m26 里，新加的 patch-p11 到 p13.py 没有名字）；这里第八次那一段的「三条都改了」没跟着 m27 改；「三份文档里写着六处都写了」说多了（字面这样写的只有提交说明和 H-213 第 7 格）；三个入库的补丁脚本和落地的文字对不上；两个计数脚本数的是磁盘上的文件、不是 git 跟踪的。它核过没问题的：第九次的必改 1 到 3 都落地；ACCEPTANCE 只说一遍；m27 的 reviews 行列全；docs-r38o.py 幂等——独立副本上干跑七个文件「内容没变」，从 d70740c8 状态带 --write 从头跑，产物和入库的 69bdfc30 逐字节相同；H-214 是 8 格、分类加起来 214、主表 214 行；两个证据目录的 SHA256SUMS 列全（rc=0）；5b536066..69bdfc30 新增 3717 行没有凭证（ghp_、token= 各几处都是结论原文里列扫描模式名的句子）；文档守卫 34 passed；提到第七、八、九次复核的 17 行逐句对过。它没核的：全量、清单、20 单元、截图；主工作区；PR 的评论和评审记录。"
N10B = "**处置（都在下一个提交里）。** (1) 那一对锚点改对，段尾的记号真的去掉了；ACCEPTANCE、KNOWN-ISSUES、PR 正文里「都处置了」到这个提交才成立，69bdfc30 的提交说明在 PR 正文里更正。(2) H-213 第 7 格、H-214 第 3、7 格改成实情（docs-r38n.py 没有再改，它留在库里是 d70740c8 那一遍的记录）。不阻塞的 5 条：m26 文件表的补丁名照实际文件写；「三条都改了」补半句；「三份文档」改成「提交说明和 H-213 第 7 格」；没落地的两个补丁（m27 的 patches/patch-p9.py、patch-o3.py）从库里拿掉，patch-p12.py 末尾那句注释后面没有替换、留着原样；docs-r38o.py 的 m26 文件数改成数 git 跟踪的（mk27readme2.py 的没改：干净检出里两个数一样）。工具上补两道：每一处改动起跑前先对一遍它的旧文本在指定的旧提交里真的这样写（必改 1 的那一对错锚点在两个旧提交里都找不到，现在起不来）；每一处的出口打印「已改／已有／新加」，带 --strict-first 从这一批改动之前的状态起跑时，第一遍出现「已有」就报错。这道检查第一次用就拦住了作者自己凭印象抄的另一个锚点（「三条都改了」前面那半句），对着原文改对才起得来。这一遍的验证：从 d70740c8 的文档状态带 --strict-first 起跑，每一处都是「已改」或「新加」，第二遍除了 m27 那一页的三处（每次从头叠）全是「已有」；从 69bdfc30 的状态直接跑，两头的产物逐字节相同；两头比对还拦住了作者这个提交里新抄错的三处（整句替换把前半句吃掉：m26 的 README 两处、更新说明一处），改对之后两头才相同。第十次的结论入 m27。"
N10_OLD = "从 69bdfc30 的状态直接跑，两头的产物逐字节相同。"
N10_NEW = "从 69bdfc30 的状态直接跑，两头的产物逐字节相同；两头比对还拦住了作者这个提交里新抄错的三处（整句替换把前半句吃掉：m26 的 README 两处、更新说明一处），改对之后两头才相同。"
N10_FIX = [(N10_OLD, N10_NEW), ("带 --strict-first 从上一个提交的状态起跑时，第一遍出现「已有」就报错。", "带 --strict-first 从这一批改动之前的状态起跑时，第一遍出现「已有」就报错。")]
N10C = "**又出的错（第十次复核指出）。** H-215：文档脚本里一对锚点的旧文本抄错了一个标点，找不到旧锚点时的那句兜底（新文本已经在）恰好被真文本开头的一截满足，于是这一处原样返回；五个地方却写着「已去掉」。和 H-214 是同一种错（写完没有对着那一行回读），这次的错出在记 H-214 的那个提交里；记 H-215 的这个提交能不能免掉，要等下一次复核。"
log = rd("work/LOG.md")
log = fwd(log, [(L8_OLD, L8_NEW)], "LOG 第八次那一段「三条都改了」", "work/LOG.md")
log = fwd(log, [(LT_OLD, LT_NEW)], "LOG 第八次那一段段尾的记号", "work/LOG.md")
if N9A[:16] not in log:            # 哨兵取自要追加的那一段的开头，不另手写
    assert log.endswith(NL)
    log += NL.join(["", N9A, "", N9B, "", N9C, ""])
    note("新加", "LOG 第九次复核三段")
else:
    for i, (o, n) in enumerate(N9A_FIX + N9B_FIX + N9C_FIX):
        log = fwd(log, [(o, n)], "LOG 第九次复核第 %d 处说法" % (i + 1), "work/LOG.md", (LAST,))
if N10A[:16] not in log:           # 同上（手写的哨兵第二次干跑时露出来是错的：段首是「新派的」）
    assert log.endswith(NL)
    log += NL.join(["", N10A, "", N10B, "", N10C, ""])
    note("新加", "LOG 第十次复核三段")
else:
    for i, (o, n) in enumerate(N10_FIX):
        log = fwd(log, [(o, n)], "LOG 第十次复核「处置」第 %d 处补正" % (i + 1), "work/LOG.md", ("WORK",))
out["work/LOG.md"] = log

# ---------------- m26 的 README
M706_OLD0 = "- 合并后的回测（m27）和 457 条的整遍是作者做的，没有再请复核。"
M706_OLD1 = "日志提交请只读审查看了三次（第七次：通过，必改 0 条、不阻塞 2 条；换了一位审查者之后第八次：不通过，必改 1 条；第九次：不通过，必改 3 条——后两次指的都是日志提交自己漏写和放错的内容，见 m27 的「只读审查」）。"
M706_NEW = "日志提交请只读审查看了四次（第七次：通过，必改 0 条、不阻塞 2 条；换了一位审查者之后第八次、第九次、第十次都不通过，必改 1、3、2 条，指的都是日志提交自己漏写、放错和没改到的地方；到第十次复核之后的那个提交才都处置了，见 m27 的「只读审查」）。"
M757_OLD3 = "第七次到第九次复核之后（日志提交）：docs-r38n.py、docs-r38o.py、改过它们俩的补丁（patch-docs-n*.py、patch-n*.py、patch-o*.py）、msg-log2.txt 到 msg-log5.txt 等 |"
M757_NEW = "第七次到第十次复核之后（日志提交）：docs-r38n.py、docs-r38o.py、改 docs-r38n.py 的补丁（patch-docs-n*.py、patch-n*.py）、改 docs-r38o.py 的补丁（patch-p11 到 p13.py）、patch-mk26h2.py、msg-log.txt 到 msg-log6.txt 等 |"
M757_OLDS = ["recheck6-prompt.md 等 |", "recheck6-prompt.md；第七次复核之后（这个提交）：docs-r38n.py、msg-log2.txt 等 |",
             "recheck6-prompt.md；第七次复核之后（这个提交）：docs-r38n.py、patch-docs-n5 到 n16.py、msg-log2.txt、msg-log3.txt 等 |"]
for f in ("patch-p11.py", "patch-p12.py", "patch-p13.py", "patch-mk26h2.py", "msg-log.txt", "msg-log6.txt"):
    assert os.path.isfile(R + "/" + E + "patches/" + f), f
assert not [x for x in os.listdir(R + "/" + E + "patches") if x.startswith("patch-o")], "m26 里不该有 patch-o*.py"
r26 = rd(E + "README.md")
M706_FINAL = "- 合并后的回测（m27）和 457 条的整遍是作者做的；" + M706_NEW
r26 = fwd(r26, [(M706_OLD0, M706_FINAL), ("- 合并后的回测（m27）和 457 条的整遍是作者做的；" + M706_OLD1, M706_FINAL)], "m26 README「没做的」里复核那一句", E + "README.md")
M757_STEM = "recheck6-prompt.md；"
r26 = fwd(r26, [(o, M757_STEM + M757_NEW) for o in M757_OLDS] + [(M757_STEM + M757_OLD3, M757_STEM + M757_NEW)], "m26 README 文件表 patches 那一行", E + "README.md")
names = [x for x in subprocess.check_output(["git", "-C", R, "ls-files", "-z", "--", E]).decode("utf-8").split(chr(0)) if x]
n = len([x for x in names if x not in (E + "README.md", E + "SHA256SUMS")])
m = re.search("共 [0-9]+ 个文件，另有本页和 SHA256SUMS（[0-9]+ 行）", r26)
assert m
want = "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）" % (n, n + 1)
r26 = r26.replace(m.group(0), want)
note("已改" if m.group(0) != want else "已有", "m26 README 文件数（数 git 跟踪的）")
disk = sum(len(fs) for _, _, fs in os.walk(R + "/" + E)) - 2
print("m26 文件数：git 跟踪 %d 个，磁盘上除本页和 SHA256SUMS 之外 %d 个" % (n, disk))
out[E + "README.md"] = r26

# ---------------- 幻觉日志
H213_OLD0 = "缩进改回来、重跑之后六处都写了。防再犯只靠纪律："
H213_OLD1 = "缩进改回来、重跑之后写了五处，第六处（m26 文件表那一句）又被脚本末尾从磁盘重读那一段盖掉，第九次复核才指出、才落地——同一个提交里说「六处都写了」，其实没有。防再犯只靠纪律："
H213_NEW = "缩进改回来、重跑之后写了五处，第六处（m26 的 README「没做的」那一句）又被脚本末尾从磁盘重读那一段盖掉，第九次复核才指出、才落地——同一个提交的说明和这一格里写着「六处都写了」，其实没有。防再犯只靠纪律："
VER_FINAL = "第六次复核之后一条，写日志时自己又查出一条，第七次复核（日志提交）之后一条，第九次复核之后一条，第十次复核之后一条；第 15 轮"
VER_OLDS = ["第六次复核之后一条；第 15 轮", "第六次复核之后一条，写日志时自己又查出一条；第 15 轮",
            "第六次复核之后一条，写日志时自己又查出一条，第七次复核（日志提交）之后一条；第 15 轮",
            "第六次复核之后一条，写日志时自己又查出一条，第七次复核（日志提交）之后一条，第九次复核之后一条；第 15 轮"]
H214_FIX = [("每跑一遍都把 m26 文件表那一处改动算出来又丢掉", "每跑一遍都把 m26 的 README「没做的」那一句的改动算出来又丢掉"),
            ("于是同一个提交的说明和三份文档里写着「六处都写了」", "于是同一个提交的说明和 H-213 第 7 格里写着「六处都写了」"),
            ("末尾改成从这一遍的结果里取；出口处打印每个文件「内容变没变」；说法改成实情；不再在那个脚本上叠补丁，另起 docs-r38o.py（m27 那一页改成「干净产物 + 三段复核」每次从头叠）。防再犯落成工具的一半",
             "docs-r38n.py 没有再改（它留在库里是 d70740c8 那一遍的记录）；另起 docs-r38o.py，出口处打印每个文件「内容变没变」；说法改成实情；m27 那一页改成「干净产物 + 复核几段」每次从头叠。防再犯落成工具的一半")]
H215 = "| H-215 | 第 38 轮第十次复核之后 | 判据写错 | 处置第九次复核的提交（69bdfc30）里，work/LOG.md 第八次复核那一段段尾多出来的加粗记号没有去掉：文档脚本那一对锚点的旧文本抄错了一个标点（把句号写进了括号），找不到旧锚点时的兜底判断（「新文本已经在」）恰好被真文本开头的一截满足，函数原样返回；ACCEPTANCE、KNOWN-ISSUES、work/LOG.md、PR 正文和提交说明五处却写着「已去掉」。同一个提交里 H-213 第 7 格、H-214 第 3、7 格还有三处说法不实（把被丢掉的改动说成文件表那一行；把没做过的「末尾改成从这一遍的结果里取」写成做了） | 抄锚点时凭印象写标点，没有对着原文那一句贴；兜底断言和被查的文本有公共开头，等于恒真；「已处置」是对着计划写的，不是对着改完的那一行回读的 | 第十次复核（review-r38d）：实测旧锚点在 work/LOG.md 全文出现 0 次；从 d70740c8 状态带 --write 重跑，产物和入库的 69bdfc30 逐字节相同 | 锚点改对、段尾的记号去掉；三处说法改成实情；每一处改动起跑前先对一遍它的旧文本在指定的旧提交里真的这样写（那一对错锚点在两个旧提交里都找不到）；每一处出口打印「已改／已有／新加」，带 --strict-first 起跑时第一遍出现「已有」就报错。防再犯落成工具的一半：「旧文本在旧提交里真的这样写」「已改／已有」和 --strict-first 在 docs-r38o.py 里；「每处都回读」还靠人看出口 | work/LOG.md 第 38 轮「第十次复核」「又出的错」；m27 的 reviews/recheck-10.md |"
assert H215.count("|") == 9, H215.count("|")
HLP = "docs/product/AI-HALLUCINATION-LOG.md"
hl_last = at(LAST, HLP)
h214_old = [l for l in hl_last.split(NL) if l.startswith("| H-214 |")]
assert len(h214_old) == 1
H214 = fix(h214_old[0], H214_FIX, "H-214")
hl = rd(HLP)
hl = fwd(hl, [(H213_OLD0, H213_NEW), (H213_OLD1, H213_NEW)], "H-213 第 7 格", HLP)
hl = fwd(hl, [(o, VER_FINAL) for o in VER_OLDS], "幻觉日志版本行", HLP)
if "| H-214 |" not in hl:
    h213 = [l for l in hl.split(NL) if l.startswith("| H-213 |")]
    assert len(h213) == 1
    hl = hl.replace(h213[0], h213[0] + NL + H214)
    note("新加", "H-214")
else:
    for i, (o, n) in enumerate(H214_FIX):
        hl = fwd(hl, [(o, n)], "H-214 第 %d 处说法" % (i + 1), HLP, (LAST,))
def bump(label, haves, want):
    """分类行里的条数：haves 是它原来的可能取值，换成 want；已经是 want 就记「已有」。"""
    global hl
    rows = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(rows) == 1, (label, len(rows))
    r = rows[0]
    for h in haves:
        if r.endswith("| %d |" % h):
            hl = hl.replace(r, r[:-len("| %d |" % h)] + "| %d |" % want)
            note("已改", "幻觉日志分类「%s」%d → %d" % (label, h, want))
            return
    assert r.endswith("| %d |" % want), r[-12:]
    note("已有", "幻觉日志分类「%s」%d" % (label, want))
bump("工具误用", (75,), 76)      # H-214
bump("判据写错", (75,), 76)      # H-215
if "| H-215 |" not in hl:
    h214 = [l for l in hl.split(NL) if l.startswith("| H-214 |")]
    assert len(h214) == 1
    hl = hl.replace(h214[0], h214[0] + NL + H215)
    note("新加", "H-215")
else:
    note("已有", "H-215")
rows = [l for l in hl.split(NL) if re.match("[|] H-[0-9]+ [|]", l)]
cats = 0
for label in ("误操作", "事实记错", "结论下早了", "判据写错", "工具误用"):
    r = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(r) == 1, label
    cats += int(r[0].rsplit("|", 2)[-2].strip())
assert len(rows) == cats, ("主表行数和分类对不上", len(rows), cats)
for l in rows:
    if l.startswith(("| H-213 |", "| H-214 |", "| H-215 |")):
        assert l.count("|") == 9, ("格数", l[:10], l.count("|"))
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), cats))
out[HLP] = hl

# ---------------- RELEASE-NOTES、ACCEPTANCE、KNOWN-ISSUES
RN_OLD0 = "日志提交复核之后又新增一条（H-213：PR 正文里的文件数拿了一个现成的数），共 213 条。"
RN_OLD1 = "第九次复核之后又新增一条（H-214：文档脚本把一处改动算出来又丢掉，出口处只打行数差），共 214 条。"
RN_213 = "日志提交复核之后又新增一条（H-213：PR 正文里的文件数拿了一个现成的数），"
RN_NEW = "第九次复核之后又新增一条（H-214：文档脚本把一处改动算出来又丢掉，出口处只打行数差），第十次复核之后又新增一条（H-215：文档脚本的一对锚点抄错、兜底判断恒真，一处没改到却写着已去掉），共 215 条。"
AC_OLD0 = "）是作者做的；记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。"
AC_OLD1 = "）；记它的那个日志提交请只读审查看了三次（第七次通过；换了一位之后第八次、第九次各指出日志提交自己的错，都处置了）。"
AC_NEW = "）；记它的那个日志提交请只读审查看了四次（第七次通过；换了一位之后第八次、第九次、第十次都不通过，必改 1、3、2 条，都是日志提交自己的错，到第十次复核之后的那个提交才都处置了）。"
KI_OLD0 = "第七次审的是记合并后回测的日志提交（通过，必改 0 条、不阻塞 2 条）。重跑都是作者做的。"
KI_OLD1 = "第七次审的是记合并后回测的日志提交（通过，必改 0 条、不阻塞 2 条），之后换了一位审查者又审了两次（第八次、第九次：日志提交自己漏写和放错的内容，都处置了）。重跑都是作者做的。"
KI_NEW = "第七次审的是记合并后回测的日志提交（通过，必改 0 条、不阻塞 2 条），之后换了一位审查者又审了三次（第八次、第九次、第十次都不通过：日志提交自己漏写、放错和没改到的内容；到第十次复核之后的那个提交才都处置了）。重跑都是作者做的。"
for p, o0, o1, new, what in (("docs-public/RELEASE-NOTES.md", RN_OLD0, RN_OLD1, RN_NEW, "RELEASE-NOTES 条数"),
                              ("docs/product/ACCEPTANCE.md", AC_OLD0, AC_OLD1, AC_NEW, "ACCEPTANCE 复跑人那一句"),
                              ("docs/product/KNOWN-ISSUES.md", KI_OLD0, KI_OLD1, KI_NEW, "KNOWN-ISSUES 复核那一句")):
    out[p] = fwd(rd(p), [(o0, RN_213 + new), (o1, new)] if p.startswith("docs-public") else [(o0, new), (o1, new)], what, p)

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
