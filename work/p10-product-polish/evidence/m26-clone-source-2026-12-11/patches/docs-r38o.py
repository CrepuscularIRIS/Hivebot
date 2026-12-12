#!/usr/bin/env python3
"""第九、十、十一次复核（日志 PR #71）的处置。
用法：
  1. 先生成 m27 干净的 README（不带合并后那几段复核），写到 /tmp/r38-run/m27-README.md：
       M27_SRC=<合并后回测的原件> M27_SHOTS="$(cat <m27>/patches/shots-m27.txt)" python3 <m27>/patches/mk27readme2.py <仓库> 5b536066 p10-r38-log
  2. python3 docs-r38o.py <仓库> [--write] [--strict-first]
m27 的 README = 干净产物 + reviews 行 + 「合并后」小节（第七到第十一次五段），每次从头叠；
第七次那段从 d70740c8 里的那一页原样取，第八次那段取来后换两句说法（P8_FIX）。
其它文档里自己写的段落整段换：旧段落按提交从 git 历史里取（不手抄），换成这一版的整段；
更早的段落只换其中一句，旧句子同样先在指定的旧提交里对一遍。
fwd(s, pairs, what, path, states)：states 里每个提交的那份文件，都必须正好有一个旧文本出现一次
（第十次复核必改 1 的那一对错锚点在两个旧提交里都是 0 次，不带 --strict-first 也起不来）。
每一处出口打印「已改／已有／新加」。--strict-first：从这一批改动之前的状态起跑第一遍时用，出现「已有」就报错。
分类行的条数、m27 那一页的插入、文件数那一行不对旧提交。跑几遍结果都一样；出口处逐个文件打印「内容变了／没变」。"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
FENCE = chr(96) * 3
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M27 = "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/"
BASE, LAST, CUR = "d70740c8", "69bdfc30", "53a39d86"    # 第九次复核之前的文档、第九次复核审的提交、第十一次复核审的提交
EDITS, out = [], {}
def rd(p): return io.open(R + "/" + p, encoding="utf-8").read()
_AT = {}
def at(rev, p):
    if (rev, p) not in _AT:
        _AT[rev, p] = subprocess.check_output(["git", "-C", R, "show", rev + ":" + p]).decode("utf-8")
    return _AT[rev, p]
def line_at(rev, p, key):
    ls = [l for l in at(rev, p).split(NL) if key in l]
    assert len(ls) == 1, (rev, p, key, len(ls))
    return ls[0]
def note(status, what):
    EDITS.append((status, what))
    if STRICT:
        assert status != "已有", ("第一遍就已是改完的样子：这一处没有真的改到，去看原文", what)
def fwd(s, pairs, what, path, states):
    """pairs = [(旧, 新), …]：第一个正好出现一次的旧文本换成新；都不在就要求新文本已经在。
    states 里每个提交的那份文件，都必须正好有一个旧文本出现一次——旧文本不是凭印象写的。"""
    for rev in states:
        c = [at(rev, path).count(o) for o, _ in pairs]
        k = sum(1 for x in c if x == 1)
        assert k == 1, ("锚点对不上：在 " + rev + " 的 " + path + " 里，正好出现一次的旧文本有 " + str(k) + " 个（" + what + "）", c)
    for o, n in pairs:
        if s.count(o) == 1:
            note("已有" if o == n else "已改", what)      # 旧文本就是新文本：这一处本来就是这样
            return s.replace(o, n)
    n = pairs[-1][1]
    assert s.count(n) == 1, (what, [s.count(o) for o, _ in pairs], s.count(n))
    note("已有", what)
    return s
def fix(s, pairs, what):
    """用在从旧提交里取出来的文字上：每一对都必须正好出现一次。"""
    for o, n in pairs:
        assert s.count(o) == 1, (what, o[:24], s.count(o))
        s = s.replace(o, n)
    return s
def swap(s, path, key, final, states, what):
    """整行（段）换：states 里每个提交的那份文件中含 key 的那一行，换成 final。"""
    olds = []
    for rev in states:
        o = line_at(rev, path, key)
        if o not in olds:
            olds.append(o)
    return fwd(s, [(o, final) for o in olds], what, path, states)
def add_paras(s, paras, what):
    assert s.endswith(NL)
    note("新加", what)
    flat = []
    for p in paras:
        flat += [p, ""]
    return s + NL.join([""] + flat)
def para(text, key):
    k = text.find(NL + key)
    assert k >= 0, key
    e = text.find(NL + NL, k + 1)
    return text[k + 1:e]
def insert_after(s, path_text, key, line, what):
    """把 line 插在含 key 的那一行后面（只在 line 还不在的时候调用）。"""
    if line.split(NL)[0][:14] in s:
        note("已有", what)
        return s
    ls = s.split(NL)
    idx = [i for i, l in enumerate(ls) if key in l]
    assert len(idx) == 1, (key, len(idx))
    ls.insert(idx[0] + 1, line)
    note("新加", what)
    return NL.join(ls)

# ---------------- 这一句句的改法（都用在从 53a39d86 里取出来的文字上）----------------
SIX = "补上 1fc01747 漏写的六处文档"
N9A_FIX = [("f3769235 的提交说明和 H-213 第 7 格里却写着「六处都写了」（第九次复核的原话是「H-213 第 7 格、这里和 m27 的 README」；第十次复核核过：字面这样写的只有提交说明和 H-213 第 7 格）",
            "f3769235 的提交说明（标题是「" + SIX + "」）和 H-213 第 7 格（写的是「六处都写了」）却都算写上了（第九次复核点名的是 H-213 第 7 格、work/LOG.md、m27 的 README 和那份提交说明；第十次复核核过：字面是「六处都写了」的只有 H-213 第 7 格）")]
N9C_FIX = [("同一个提交的说明和 H-213 第 7 格里都写着「六处都写了」", "同一个提交的说明里写着「" + SIX + "」、H-213 第 7 格里写着「六处都写了」")]
N10B_FIX = [("工具上补两道：每一处改动起跑前先对一遍它的旧文本在指定的旧提交里真的这样写（必改 1 的那一对错锚点在两个旧提交里都找不到，现在起不来）；",
             "工具上补两道：带旧文本的替换，起跑前先对一遍它的旧文本在指定的旧提交里真的这样写（必改 1 的那一对错锚点的旧文本在两个旧提交里都是 0 次；「已经是改完的样子」只认起跑时工作区里的那一份——第一版把旧提交那一头也放松了，放松之后那一对不带 --strict-first 跑得完，第十一次复核指出，见下面）；"),
            ("对着原文改对才起得来。", "对着原文改对才起得来。分类行的条数、m27 那一页的三处插入、文件数那一行不对旧提交。")]
N10C_FIX = [("记 H-215 的这个提交能不能免掉，要等下一次复核。", "记 H-215 的这个提交没有免掉：第十一次复核在它里面又查出一句说过头的话，记 H-216。")]
H213_FIX = [("同一个提交的说明和这一格里写着「六处都写了」，其实没有。", "同一个提交的说明里写着「" + SIX + "」、这一格里原来写着「六处都写了」，其实没有。")]
H214_FIX = [("于是同一个提交的说明和 H-213 第 7 格里写着「六处都写了」", "于是同一个提交的说明里写着「" + SIX + "」、H-213 第 7 格里写着「六处都写了」")]
H215_FIX = [("每一处改动起跑前先对一遍它的旧文本在指定的旧提交里真的这样写（那一对错锚点在两个旧提交里都找不到）",
             "带旧文本的替换，起跑前先对一遍它的旧文本在指定的旧提交里真的这样写（那一对错锚点的旧文本在两个旧提交里都是 0 次；「已经是改完的样子」只认起跑时工作区里的那一份——第一版把旧提交那一头也放松了，放松之后那一对不带 --strict-first 跑得完，第十一次复核指出，见 H-216）")]
VER_FIX = [("第十次复核之后一条；第 15 轮", "第十次复核之后一条，第十一次复核之后一条；第 15 轮")]
RN_FIX = [("，共 215 条。", "，第十一次复核之后又新增一条（H-216：改了检查没有拿那一对错锚点重试，四处写着「现在起不来」，其实不带 --strict-first 跑得完），共 216 条。")]
AC_FIX = [("）；记它的那个日志提交请只读审查看了四次（第七次通过；换了一位之后第八次、第九次、第十次都不通过，必改 1、3、2 条，都是日志提交自己的错，到第十次复核之后的那个提交才都处置了）。",
           "）；记它的那个日志提交请只读审查看了五次（第七次通过；换了一位之后第八次、第九次，又换了一位第十次，再换了一位第十一次，后四次都不通过，必改 1、3、2、1 条，都是日志提交自己的错；第十次指的到 53a39d86 都处置了，第十一次指的那一条在这个提交里处置，还没有经过复核）。")]
KI_FIX = [("之后换了一位审查者又审了三次（第八次、第九次、第十次都不通过：日志提交自己漏写、放错和没改到的内容；到第十次复核之后的那个提交才都处置了）。",
           "之后换人审了四次（第八次、第九次是同一位，第十次、第十一次各换了一位；四次都不通过：日志提交自己漏写、放错、没改到的内容和一句说过头的话；第十次指的到 53a39d86 都处置了，第十一次指的那一条在这个提交里处置，还没有经过复核）。")]
M706_FIX = [("日志提交请只读审查看了四次（第七次：通过，必改 0 条、不阻塞 2 条；换了一位审查者之后第八次、第九次、第十次都不通过，必改 1、3、2 条，指的都是日志提交自己漏写、放错和没改到的地方；到第十次复核之后的那个提交才都处置了，见 m27 的「只读审查」）。",
             "日志提交请只读审查看了五次（第七次：通过，必改 0 条、不阻塞 2 条；换了一位之后第八次、第九次：不通过，必改 1、3 条；又换了一位第十次：不通过，必改 2 条；再换了一位第十一次：不通过，必改 1 条——指的都是日志提交自己漏写、放错、没改到的内容和一句说过头的话；第十次指的到 53a39d86 都处置了，第十一次指的那一条在这个提交里处置，还没有经过复核，见 m27 的「只读审查」）。")]
H216 = "| H-216 | 第 38 轮第十一次复核之后 | 事实记错 | 记 H-215 的那个提交（53a39d86）里，work/LOG.md、文档脚本的说明、提交说明和 PR 正文四处写着「那一对错锚点现在起不来」，其实不带 --strict-first 它跑得完：起跑前那道检查第一版只认「旧提交里正好有一个旧文本出现一次」（拿真实的老错误试过、报错），后来为了让「已经是改完的样子」也放行，把旧提交那一头的条件一起放松成「或者新文本已经在」，而那一对错锚点的新文本正是真文本开头的一截、恰好 1 次——放松之后没有拿那一对重试 | 改了检查没有重跑「拿真实的老错误试」；说法是照改之前的印象写的，没有对着改完的工具再核一遍 | 第十一次复核（review-r38e）：把脚本里那一对换成错的那一对、不带 --strict-first 从 d70740c8 的文档状态起跑，rc=0，出口记「已有」，段尾的记号原样留着 | 检查改回只认旧提交里真的有那个旧文本，「已经是改完的样子」只留给起跑时工作区里的那一份；拿那一对错锚点重试，不带 --strict-first 也报错；四处说法改准；自己写的段落改成「整段从旧提交里取、换成这一版的整段」，旧文本不再手抄。防再犯落成工具的一半：「改完检查要拿真实的老错误重试」目前只是这里的一句提醒，没有落成脚本里的步骤；「说法不比工具强」靠复核 | work/LOG.md 第 38 轮「第十一次复核」「又出的错」；m27 的 reviews/recheck-11.md |"
assert H216.count("|") == 9, H216.count("|")

# ---------------- m27 的 README：干净产物 + reviews 行 + 「合并后」小节
P8_FIX = [("三条都处置了。它核过没问题的：", "三条都在后续提交里改（第八次复核那时 m26 那一句还没落地，见下面第九次复核）。它核过没问题的："),
          ("另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来比实数少（上面那一行是定稿时现算的：顶层 4 个 .out、out/ 14 个、shots/ 13 张、走查 10 个输出加 3 张、演示 20 个加 8 张，合计 72；审查者数到的 65 是 af556adb 时的数，那时 demo/ 还没收全）。",
           "另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来原来少了 2 个（shots/ 下的两个文本输出，第九次复核指出，已在文件表里补上）。")]
old27 = at(BASE, M27 + "README.md")
P7 = para(old27, "**第七次复核（同一位审查者，在 af556adb 上")
P8 = fix(para(old27, "**第八次复核（新派的 review-r38c"), P8_FIX, "P8")
P9 = ("**第九次复核（review-r38c，在 d70740c8 上，21:48–21:58；结论在 reviews/recheck-9.md）：不通过；必改 3 条，不阻塞 5 条。** 必改：(1) 上一个提交说的六处只落了五处——m26 的 README「没做的」那一句还是旧的（文档脚本末尾又从磁盘重读，把改过的那一份盖掉了），f3769235 的提交说明（标题是「" + SIX + "」）和 H-213 第 7 格（写的是「六处都写了」）却都算写上了（第九次复核点名的是 H-213 第 7 格、work/LOG.md、这一页和那份提交说明；第十次复核核过：字面是「六处都写了」的只有 H-213 第 7 格）；(2) 这一页里第八次复核那一段放错了小节（在「没做的」下面），括号里对文件数的解释也不对（run/ 从 af556adb 起一直是 65 个；文件表那一行少的 2 个是 shots/ 下的文本输出）；(3) PR 正文还是 212 条、没写后面三个提交。不阻塞 5 条：ACCEPTANCE 那句「作者做的」还是两遍；work/LOG.md 那一段段尾多一个加粗记号；这一页的 reviews 行没列 recheck-8.md、m26 文件表里的补丁名不是实际文件名；文档脚本还有两条睡着的路，「+0 行」也证明不了内容没变；d70740c8 的提交说明把 f3769235 做的事写成了自己做的。它核过没问题的：H-213 是 8 格、分类 29 + 27 + 75 + 75 + 7 = 213、主表 213 行；文档脚本干跑两遍 +0 行、带 --write 跑两遍内容不变；这一页的生成脚本重跑加文档脚本，产物和入库的逐字节相同；af556adb..d70740c8 新增 930 行没有凭证；SHA256SUMS 列全；文档守卫 34 passed。它没核的：全量、清单、20 单元、截图；m26 那六处是不是还留在主工作区没提交（作者核过：不在）。")
P10 = ("**第十次复核（新派的 review-r38d，在 69bdfc30 上，22:17–22:45；只看第九次那 8 条的处置；结论在 reviews/recheck-10.md）：不通过；必改 2 条，不阻塞 5 条。** 必改：(1) 第九次的不阻塞 2 没有落地——work/LOG.md 第八次复核那一段段尾还多一个加粗记号：文档脚本里那一对锚点的旧文本抄错了一个标点（把句号写进了括号），找不到旧锚点时的兜底判断（「新文本已经在」）恰好被真文本开头的一截满足，函数原样返回；ACCEPTANCE、KNOWN-ISSUES、work/LOG.md、PR 正文和 69bdfc30 的提交说明五处却写着已去掉；(2) H-213 第 7 格和 H-214 第 3、7 格三处说法不实：被脚本丢掉的改动是 m26 的 README「没做的」那一句，不是文件表那一行（文件表那一行 f3769235 就落了）；「末尾改成从这一遍的结果里取」没有做过（入库的 docs-r38n.py 从 d70740c8 起一个字节没动）。不阻塞 5 条：m26 文件表里的补丁名只对了一半（patch-o*.py 不在 m26 里，新加的 patch-p11 到 p13.py 没有名字）；work/LOG.md 第八次那一段的「三条都改了」没跟着这一页改；「三份文档里写着六处都写了」说多了（字面这样写的只有提交说明和 H-213 第 7 格）；三个入库的补丁脚本和落地的文字对不上；两个计数脚本数的是磁盘上的文件、不是 git 跟踪的。它核过没问题的：第九次的必改 1 到 3 都落地（m26 的 README「没做的」那一句是实情；第八次那一段在「合并后」小节；run/ 实数 65、文件表那一行把 shots/ 下的 2 个文本数了进去；PR 正文五个提交、共 214 条）；ACCEPTANCE 只说一遍；reviews 行列全；docs-r38o.py 幂等——在独立副本上干跑七个文件「内容没变」，从 d70740c8 状态带 --write 从头跑，产物和入库的 69bdfc30 逐字节相同；H-214 是 8 格、分类加起来 214、主表 214 行；两个证据目录的 SHA256SUMS 列全（sha256sum -c rc=0）；5b536066..69bdfc30 新增 3717 行没有凭证（ghp_、token= 各几处都是结论原文里列扫描模式名的句子）；文档守卫 34 passed；提到第七、八、九次复核的 17 行逐句对过。它没核的：全量、清单、20 单元、截图；主工作区；PR 的评论和评审记录。")
P11 = ("**第十一次复核（review-r38e，在 53a39d86 上，23:12–23:33；只看第十次那 7 条的处置；结论在 reviews/recheck-11.md）：不通过；必改 1 条，不阻塞 2 条。** 第十次的 7 条都落地了；工具说法里从 d70740c8 状态带 --strict-first 起跑、从 69bdfc30 状态直接跑两头逐字节相同、H-215 是 8 格且分类加起来 215 这三项，实测和作者说的一样。必改：「那一对错锚点现在起不来」说过了——拦住它的是 --strict-first，不是起跑前那道检查（那一对的新文本是真文本开头的一截、恰好 1 次，那一道放行、记「已有」；不带 --strict-first 它跑得完，段尾的记号原样留着）；同一句里还有两处说过头（「每一处改动起跑前先对一遍」——分类行的条数、这一页的三处插入、文件数那一行没有对旧提交；脚本说明里「第七、八次的文字原样取」——第八次那段取来后换了两句）。不阻塞 2 条：KNOWN-ISSUES 里「换了一位审查者又审了三次」不准（第八、九次是同一位，第十次换了一位）；三处引号里的话不是原文（提交说明的标题是「" + SIX + "」，没有字面的「六处都写了」；第九次复核的原话是一串文件和行号；PR 正文更正里引的 69bdfc30 提交说明有两处不是原文）。它核过没问题的：第十次的 7 条都在 53a39d86 上；H-215 是 8 格、分类加起来 215、主表 215 行、编号连续；两个证据目录的 SHA256SUMS 列全（rc=0）；三个文档守卫 34 passed；69bdfc30..53a39d86 新增 387 行没有凭证；提交说明 7 条和改动对得上（只有那半句不对）；提到第十次复核的 25 句里 22 句逐句对过；入库的 recheck-10.md 和审查者的文件逐字节相同。它没核的：全量、清单、20 单元、截图；主工作区；PR 的评论和评审记录；第七、八、九次的正文；docs-r38n.py 没有重跑；作者的两句过程说法重不出来。")
RV_OLD = "| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |"
RV_NEW = "| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录）；recheck-7.md（第七次复核）；recheck-8.md（第八次复核，另一位审查者）；recheck-9.md（第九次复核）；recheck-10.md（第十次复核，又一位审查者）；recheck-11.md（第十一次复核，再一位审查者） |"
GEN_NOTE = "这一页本身分三步生成：mk27.py 把原始文件收进来 → mk27readme2.py 写出干净的这一页 → m26 的 patches/docs-r38o.py 在「只读审查」里叠上合并后的几段复核、补 reviews 行（每次从头叠）。后两步的脚本在 patches/ 和 m26 的 patches/ 里。"
head = io.open(os.environ.get("M27_CLEAN", "/tmp/r38-run/m27-README.md"), encoding="utf-8").read()
assert head.count(RV_OLD) == 1, ("reviews 行", head.count(RV_OLD))
assert "第七次复核" not in head and "### 合并后" not in head, "干净产物里不该带着合并后的几段"
r27 = head.replace(RV_OLD, RV_NEW)
note("已改", "m27 reviews 行")
k = r27.find(NL + "## 没做的" + NL)
assert k > 0 and r27[k - 1] == NL, "「## 没做的」前面要有一个空行"
r27 = r27[:k] + NL + "### 合并后（审这个日志提交）" + NL + NL + P7 + NL + NL + P8 + NL + NL + P9 + NL + NL + P10 + NL + NL + P11 + NL + r27[k:]
note("新加", "m27「合并后」小节（第七到第十一次）")
k2 = r27.rfind(NL + FENCE + NL)
assert k2 > r27.find(NL + "## 复现" + NL)
r27 = r27[:k2 + 5] + NL + GEN_NOTE + NL + r27[k2 + 5:]
note("新加", "m27「复现」里这一页怎么生成")
for f in ("recheck-7.md", "recheck-8.md", "recheck-9.md", "recheck-10.md", "recheck-11.md"):
    assert os.path.isfile(R + "/" + M27 + "reviews/" + f), f
for f in ("patch-p9.py", "patch-o3.py"):
    assert not os.path.exists(R + "/" + M27 + "patches/" + f), f
out[M27 + "README.md"] = r27

# ---------------- work/LOG.md
LP = "work/LOG.md"
log = rd(LP)
K8, K9A, K9B, K9C = "**第八次复核（新派的 review-r38c", "**第九次复核（review-r38c", "**处置（都在下一个提交里；另起一个脚本 docs-r38o.py", "**又出的错（第九次复核指出）。**"
log = swap(log, LP, K8, line_at(CUR, LP, K8), (BASE, LAST), "LOG 第八次复核那一段（段尾的记号、「三条都改了」）")
N9A = fix(line_at(CUR, LP, K9A), N9A_FIX, "N9A")
N9B, N9C = line_at(CUR, LP, K9B), fix(line_at(CUR, LP, K9C), N9C_FIX, "N9C")
if N9A[:16] not in log:
    log = add_paras(log, [N9A, N9B, N9C], "LOG 第九次复核三段")
else:
    log = swap(log, LP, K9A, N9A, (LAST, CUR), "LOG 第九次复核那一段")
    log = swap(log, LP, K9B, N9B, (LAST, CUR), "LOG 第九次「处置」那一段")
    log = swap(log, LP, K9C, N9C, (LAST, CUR), "LOG 第九次「又出的错」那一段")
K10A, K10B, K10C = "**第十次复核（新派的 review-r38d", "**处置（都在下一个提交里）。** (1) 那一对锚点改对", "**又出的错（第十次复核指出）。**"
N10A, N10B, N10C = line_at(CUR, LP, K10A), fix(line_at(CUR, LP, K10B), N10B_FIX, "N10B"), fix(line_at(CUR, LP, K10C), N10C_FIX, "N10C")
if N10A[:16] not in log:
    log = add_paras(log, [N10A, N10B, N10C], "LOG 第十次复核三段")
else:
    log = swap(log, LP, K10B, N10B, (CUR,), "LOG 第十次「处置」那一段")
    log = swap(log, LP, K10C, N10C, (CUR,), "LOG 第十次「又出的错」那一段")
N11A = ("**第十一次复核（review-r38e，在 53a39d86 上，23:12–23:33；只看第十次 2 条必改、5 条不阻塞的处置；结论入库为 m27 的 reviews/recheck-11.md）：不通过；必改 1 条（这次新出的，不在第十次的清单里），不阻塞 2 条。** 第十次的 7 条都落地了；工具说法里从 d70740c8 状态带 --strict-first 起跑（19 处 = 已改 13 + 新加 6）、从 69bdfc30 状态直接跑七个文件逐字节相同、H-215 是 8 格且分类加起来 215 这三项，实测和作者说的一样。必改：「那一对错锚点现在起不来」说过了，拦住它的是 --strict-first，不是起跑前那道检查：那一对错锚点的旧文本在两个旧提交里都是 0 次，可新文本是真文本开头的一截、恰好 1 次，那一道放行、记「已有」；不带 --strict-first 它跑得完，段尾的记号原样留着。同一句里还有两处说过头（「每一处改动起跑前先对一遍」——分类行的条数、m27 那一页的三处插入、文件数那一行没有对旧提交；脚本说明里「第七、八次的文字原样取」——第八次那段取来后换了两句）。不阻塞 2 条：KNOWN-ISSUES 里「换了一位审查者又审了三次」不准（第八、九次是同一位，第十次换了一位）；三处引号里的话不是原文（提交说明的标题是「" + SIX + "」，没有字面的「六处都写了」；第九次复核的原话是一串文件和行号；PR 正文更正里引的 69bdfc30 提交说明有两处不是原文）。它核过没问题的：第十次的 7 条都在 53a39d86 上；H-215 那一行 8 格，分类 7 + 29 + 27 + 76 + 76 = 215、主表 215 行、编号连续；两个证据目录的 SHA256SUMS 列全（rc=0）；三个文档守卫 34 passed；69bdfc30..53a39d86 新增 387 行没有凭证；提交说明 7 条逐条和改动对得上，只有「现在起不来」那半句不对；提到第十次复核的 25 句里 22 句逐句对过；入库的 recheck-10.md 和审查者的文件逐字节相同。它没核的：全量、清单、20 单元、截图；主工作区；PR 的评论和评审记录；第七、八、九次的正文；docs-r38n.py 没有重跑；作者的两句过程说法重不出来。")
N11B = ("**处置（都在下一个提交里）。** (1) 起跑前那道检查改严：旧提交里必须正好有一个旧文本出现一次，「已经是改完的样子」只认起跑时工作区里的那一份；拿那一对错锚点重试，不带 --strict-first 也报「锚点对不上」、一个文件没写。(2) 说过头的两处改准：只说「带旧文本的替换」；脚本说明里写明第八次那段换了两句。(3) 不阻塞的 2 条：KNOWN-ISSUES 那一句改成「之后换人审了四次…」；三处引文改成原话或去掉「字面」「原话」，PR 正文更正里的引文照 69bdfc30 提交说明的原文。做法上改了：自己写的段落不再一句一句对着锚点改，整段从旧提交里取出来、换成这一版的整段（旧段落来自 git 里的历史，不手抄）；更早的段落只换其中一句，旧句子仍然先在指定的旧提交里对一遍。这一遍的验证：从 d70740c8 的文档状态带 --strict-first 起跑，每一处都是「已改」或「新加」；再干跑七个文件内容没变；从 69bdfc30、53a39d86 两个状态直接跑，七个文件和前一条路逐字节相同。第十一次的结论入 m27。")
N11C = "**又出的错（第十一次复核指出）。** H-216：起跑前那道检查第一版是严的（拿真实的老错误试过、报错）；后来为了让「已经是改完的样子」也放行，把旧提交那一头的条件一起放松了，放松之后没有拿那一对错锚点重试，就在这里、脚本的说明、提交说明和 PR 正文里写成「现在起不来」——说法比工具本身强。和 H-215 是同一种错（改完没有对着那一处回读），这次的错出在记 H-215 的那个提交里；记 H-216 的这个提交能不能免掉，还要等下一次复核。"
if N11A[:16] not in log:
    log = add_paras(log, [N11A, N11B, N11C], "LOG 第十一次复核三段")
else:
    note("已有", "LOG 第十一次复核三段")
out[LP] = log

# ---------------- m26 的 README
r26 = rd(E + "README.md")
MK1, MK2 = "合并后的回测（m27）和 457 条的整遍是作者做的", "| patches/（第四次复核之后） |"
r26 = swap(r26, E + "README.md", MK1, fix(line_at(CUR, E + "README.md", MK1), M706_FIX, "M706"), (BASE, LAST, CUR), "m26 README「没做的」里复核那一句")
r26 = swap(r26, E + "README.md", MK2, fix(line_at(CUR, E + "README.md", MK2), [("msg-log.txt 到 msg-log6.txt 等 |", "msg-log.txt 到 msg-log7.txt 等 |")], "M757"), (BASE, LAST, CUR), "m26 README 文件表 patches 那一行")
for f in ("patch-p11.py", "patch-p12.py", "patch-p13.py", "patch-mk26h2.py", "msg-log.txt", "msg-log6.txt", "msg-log7.txt"):
    assert os.path.isfile(R + "/" + E + "patches/" + f), f
assert not [x for x in os.listdir(R + "/" + E + "patches") if x.startswith("patch-o")], "m26 里不该有 patch-o*.py"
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
HP = "docs/product/AI-HALLUCINATION-LOG.md"
hl = rd(HP)
VK = "> **版本行**"
hl = swap(hl, HP, "| H-213 |", fix(line_at(CUR, HP, "| H-213 |"), H213_FIX, "H-213"), (BASE, LAST, CUR), "H-213 第 7 格")
hl = swap(hl, HP, VK, fix(line_at(CUR, HP, VK), VER_FIX, "版本行"), (BASE, LAST, CUR), "幻觉日志版本行")
H214 = fix(line_at(CUR, HP, "| H-214 |"), H214_FIX, "H-214")
if "| H-214 |" not in hl:
    hl = insert_after(hl, HP, "| H-213 |", H214, "H-214")
else:
    hl = swap(hl, HP, "| H-214 |", H214, (LAST, CUR), "H-214 第 4 格")
def bump(label, haves, want):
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
H215 = fix(line_at(CUR, HP, "| H-215 |"), H215_FIX, "H-215")
if "| H-215 |" not in hl:
    hl = insert_after(hl, HP, "| H-214 |", H215, "H-215")
else:
    hl = swap(hl, HP, "| H-215 |", H215, (CUR,), "H-215 第 7 格")
bump("事实记错", (29,), 30)      # H-216
hl = insert_after(hl, HP, "| H-215 |", H216, "H-216")
rows = [l for l in hl.split(NL) if re.match("[|] H-[0-9]+ [|]", l)]
cats = 0
for label in ("误操作", "事实记错", "结论下早了", "判据写错", "工具误用"):
    r = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(r) == 1, label
    cats += int(r[0].rsplit("|", 2)[-2].strip())
assert len(rows) == cats, ("主表行数和分类对不上", len(rows), cats)
for l in rows:
    if l.startswith(("| H-213 |", "| H-214 |", "| H-215 |", "| H-216 |")):
        assert l.count("|") == 9, ("格数", l[:10], l.count("|"))
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), cats))
out[HP] = hl

# ---------------- RELEASE-NOTES、ACCEPTANCE、KNOWN-ISSUES（整行换，只改其中一句）
RP, RNK = "docs-public/RELEASE-NOTES.md", "H-213：PR 正文里的文件数拿了一个现成的数"
out[RP] = swap(rd(RP), RP, RNK, fix(line_at(CUR, RP, RNK), RN_FIX, "RN"), (BASE, LAST, CUR), "RELEASE-NOTES 条数")
AP, AK = "docs/product/ACCEPTANCE.md", "记它的那个日志提交"
out[AP] = swap(rd(AP), AP, AK, fix(line_at(CUR, AP, AK), AC_FIX, "AC"), (BASE, LAST, CUR), "ACCEPTANCE 复跑人那一句")
KP, KK = "docs/product/KNOWN-ISSUES.md", "第七次审的是记合并后回测的日志提交"
out[KP] = swap(rd(KP), KP, KK, fix(line_at(CUR, KP, KK), KI_FIX, "KI"), (BASE, LAST, CUR), "KNOWN-ISSUES 复核那一句")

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
