#!/usr/bin/env python3
"""第十二次复核的处置，和 PR #71 合并之后那次回测的说法（第 39 轮第一笔）。
用法：
  1. 先重出 m27 干净的 README（不带合并后那几段复核；它只用库里的东西）：
       M27_DIR=<仓库>/work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11 M27_SHOTS="$(cat <m27>/patches/shots-m27.txt)" python3 <m27>/patches/mk27readme2.py <仓库> 5b536066 p10-r38-log
     （它固定写到 /tmp/r38-run/m27-README.md；放在别处就用 M27_CLEAN 指给本脚本。）
  2. python3 docs-r39a.py <仓库> [--write] [--strict-first]
m27 的 README = 干净产物 + reviews 行 + 「合并后」小节（第七到第十二次六段），每次从头叠。
第七、八次那两段从 d70740c8 里的这一页取（第八次取来后换两句，P8_FIX）；第九到十一次那三段从 9cc786c8 里的这一页取；
第十二次这一段在这里写（P12）。
其它文档里要改的整行：先从 9cc786c8 里取出来（line_at，不手抄），再只换其中一句。要换掉的旧句子用起止两个短语从那一行里
切出来（cut），整句不手抄——第十次复核必改 1 就是手抄的锚点错了一个标点。带旧文本的替换，起跑前先对一遍旧文本在指定的
旧提交里正好出现一次（swap／fwd，沿用 docs-r38o.py）。
新加的：work/LOG.md 第 39 轮小节（一段标题加四段；这一轮自己写的段落用 reline：有了就要求一模一样）、幻觉日志 H-217、
更新说明最上面一节、PLAN §6 两条。
四条路（八个文档分别是 d70740c8、69bdfc30、53a39d86、9cc786c8 的状态）跑出来八个文件逐字节相同才算数：verify-r39.sh。
分类行的条数、m27 那一页的插入、文件数那一行不对旧提交。跑几遍结果都一样；出口逐个文件打印「内容变了／没变」。"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
STRICT = "--strict-first" in sys.argv
NL = chr(10)
FENCE = chr(96) * 3
BT = chr(96)
T = BT
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M27 = "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/"
M28 = "work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/"
S0, S1, S2, S3 = "d70740c8", "69bdfc30", "53a39d86", "9cc786c8"    # 四个文档状态；S3 也是取最终文字的地方
ALL4 = (S0, S1, S2, S3)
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
            note("已有" if o == n else "已改", what)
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
def cut(s, start, end, what):
    """从 s 里切出「从 start 起、到 end 止（含）」的旧句子：两个短语都要正好出现一次，整句不手抄。"""
    assert s.count(start) == 1, (what, "起", s.count(start), start[:20])
    a = s.index(start)
    assert s.count(end) == 1, (what, "止", s.count(end), end[:20])
    b = s.index(end, a)
    assert b > a, (what, "止在起的前面")
    return s[a:b + len(end)]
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
def reline(s, key, final, what):
    """这一轮自己写的段（旧提交里没有它的历史）：在了就要求一模一样，不一样就整段换成这一版。"""
    ls = [l for l in s.split(NL) if key in l]
    assert len(ls) == 1, (what, key, len(ls))
    if ls[0] == final:
        note("已有", what)
        return s
    note("已改", what)
    return s.replace(ls[0], final)
def para(text, key):
    k = text.find(NL + key)
    assert k >= 0, key
    e = text.find(NL + NL, k + 1)
    return text[k + 1:e]
def insert_after(s, key, line, what):
    """把 line 插在含 key 的那一行后面（line 已经在就什么都不做）。"""
    if line.split(NL)[0][:14] in s:
        note("已有", what)
        return s
    ls = s.split(NL)
    idx = [i for i, l in enumerate(ls) if key in l]
    assert len(idx) == 1, (key, len(idx))
    ls.insert(idx[0] + 1, line)
    note("新加", what)
    return NL.join(ls)
def even_bold(text, what):
    """每一行里的加粗记号都要成对（第九次复核不阻塞 2：一段的段尾多一个加粗记号）。"""
    for l in text.split(NL):
        assert l.count("**") % 2 == 0, (what, "加粗记号不成对", l[:40], l[-40:])
def tracked(prefix):
    """git 跟踪的加上还没跟踪但不被忽略的（提交之前就要数），去掉重复。"""
    o = subprocess.check_output(["git", "-C", R, "ls-files", "-co", "--exclude-standard", "-z", "--", prefix]).decode("utf-8")
    return sorted(set(x for x in o.split(chr(0)) if x))
COUNT_RE = "共 [0-9]+ 个文件，另有本页和 SHA256SUMS（[0-9]+ 行）"
def set_count(s, prefix, what, from_clean=False):
    n = len([x for x in tracked(prefix) if x not in (prefix + "README.md", prefix + "SHA256SUMS")])
    m = re.search(COUNT_RE, s)
    assert m, what
    want = "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）" % (n, n + 1)
    if from_clean and m.group(0) == want:
        print("  %s：干净产物里的就是 %d 个文件，不用改" % (what, n))
    else:
        note("已改" if m.group(0) != want else "已有", what + "（文件数 %d，数 git 跟踪的）" % n)
    return s.replace(m.group(0), want)

# ---------------- 新的说法（旧句子都从 9cc786c8 的那一行里切，不在这里手抄）----------------
TICK_M27 = BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11" + BT
TICK_M28 = BT + M28 + BT
SIX_AC = ("第七次、第十二次通过；换了一位之后第八次、第九次，又换了一位第十次，再换了一位第十一次，又换了一位第十二次；"
          "中间四次不通过，必改 1、3、2、1 条，都是日志提交自己的错；第十次指的在 53a39d86 处置、第十一次复核确认，"
          "第十一次指的在 9cc786c8 处置、第十二次复核确认通过；第十二次的 2 条不阻塞在后面那个提交里处置、没有再请复核")
SIX_M = ("第七次：通过，必改 0 条、不阻塞 2 条；换了一位之后第八次、第九次：不通过，必改 1、3 条；又换了一位第十次：不通过，必改 2 条；"
         "再换了一位第十一次：不通过，必改 1 条——不通过的四次指的都是日志提交自己漏写、放错、没改到的内容和说过头的话；"
         "第十次指的在 53a39d86 处置、第十一次复核确认，第十一次指的在 9cc786c8 处置、第十二次复核确认通过；"
         "第十二次的 2 条不阻塞在后面那个提交里处置、没有再请复核")
KI_NEW = ("之后换人审了五次（第八次、第九次是同一位，第十次、第十一次、第十二次各换了一位；前四次不通过：日志提交自己漏写、放错、没改到的内容和说过头的话；"
          "第十二次通过，必改 0 条、不阻塞 2 条；第十次指的在 53a39d86 处置、第十一次复核确认，第十一次指的在 9cc786c8 处置、第十二次复核确认；"
          "第十二次的 2 条不阻塞在后面那个提交里处置、没有再请复核，结论在 " + BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/reviews/recheck-12.md" + BT + "）。")
M757_FIX = [("第七次到第十次复核之后（日志提交）：", "第七次到第十一次复核之后（日志提交）："),
            ("改 docs-r38o.py 的补丁（patch-p11 到 p13.py）", "早先改 docs-r38o.py 的补丁（patch-p11 到 p13.py；它最后一次是整份重写后入库的，那一次的补丁没有入库）"),
            ("msg-log.txt 到 msg-log7.txt 等 |", "msg-log.txt 到 msg-log7.txt 等；第十二次复核之后（第 39 轮第一笔）：这一页的「没做的」和这一行由 m28 的 patches/docs-r39a.py 换 |")]
VER_FIX = [("第十一次复核之后一条；第 15 轮", "第十一次复核之后一条，第十二次复核之后一条；第 15 轮")]
PK = "| " + BT + "python3 -m pytest -q scripts/tests" + BT + " |"
H217 = ("| H-217 | 第 38 轮第十二次复核之后 | 事实记错 | 两处小地方，都不阻塞：PR #71 正文里 53a39d86 那一行的更正写着它的提交说明说过「那一对错的锚点现在起不来」，引号里的话不是提交说明的原文（原文是「那一对错的锚点在两个旧提交里都找不到，现在起不来」；引的那句在提交说明里字面 0 次）；m26 的 README 文件表 patches 那一行写着「第七次到第十次复核之后」，却列着处置第十一次复核那个提交的说明 msg-log7.txt "
        "| 引文是对着印象里的句子写的，没有从提交说明里贴；文件表那一行是脚本只把 msg-log6 换成 msg-log7、没换「到第几次」 "
        "| 第十二次复核（review-r38f） "
        "| PR 正文里的引文照提交说明的原文改正；文件表那一行改成「第七次到第十一次复核之后」，括号改成实情（下一笔里做，没有再请复核）。防再犯：引文类的小错这一段里是第三次（前两次是第十一次复核的不阻塞 2）——往 PR 正文和文档里放引文，要从 git log 或文件里取原文再贴；没有落成工具 "
        "| work/LOG.md 第 39 轮「第十二次复核」；m27 的 reviews/recheck-12.md |")
assert H217.count("|") == 9, H217.count("|")

# ---------------- m27 的 README：干净产物 + reviews 行 + 「合并后」小节（第七到第十二次）
P8_FIX = [("三条都处置了。它核过没问题的：", "三条都在后续提交里改（第八次复核那时 m26 那一句还没落地，见下面第九次复核）。它核过没问题的："),
          ("另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来比实数少（上面那一行是定稿时现算的：顶层 4 个 .out、out/ 14 个、shots/ 13 张、走查 10 个输出加 3 张、演示 20 个加 8 张，合计 72；审查者数到的 65 是 af556adb 时的数，那时 demo/ 还没收全）。",
           "另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来原来少了 2 个（shots/ 下的两个文本输出，第九次复核指出，已在文件表里补上）。")]
old27 = at(S0, M27 + "README.md")
P7 = para(old27, "**第七次复核（同一位审查者，在 af556adb 上")
P8 = fix(para(old27, "**第八次复核（新派的 review-r38c"), P8_FIX, "P8")
P9 = para(at(S3, M27 + "README.md"), "**第九次复核（review-r38c")
P10 = para(at(S3, M27 + "README.md"), "**第十次复核（新派的 review-r38d")
P11 = para(at(S3, M27 + "README.md"), "**第十一次复核（review-r38e")
P12 = ("**第十二次复核（review-r38f，在 9cc786c8 上，23:41–23:59；只看第十一次那 1 条必改、2 条不阻塞的处置，提交 53a39d86..9cc786c8；结论在 reviews/recheck-12.md）：通过；必改 0 条，不阻塞 2 条（都是这一遍新出的小处，不在第十一次的清单里）。** "
       "第十一次的 3 条都落地了；它实测的六项和作者说的一样：那一对错锚点不带 --strict-first 也报「锚点对不上」、一个文件没写；从 d70740c8 的文档状态带 --strict-first 起跑 21 处 = 已改 13 + 新加 8，再干跑七个文件内容没变；从 69bdfc30、53a39d86 两个状态直接跑，七个文件逐字节相同，也和入库的 9cc786c8 相同；15 处 swap 的旧段落全部来自 git 历史。"
       "不阻塞 2 条：(1) m26 的 README 文件表 patches 那一行「第七次到第十次复核之后」写旧了一档（msg-log7.txt 是处置第十一次复核那个提交的说明），括号里「改 docs-r38o.py 的补丁（patch-p11 到 p13.py）」没包括最后一次改它的补丁（那一次没有入库）；(2) PR 正文 53a39d86 那一行更正里的引文「那一对错的锚点现在起不来」不是提交说明的原文（原文是「那一对错的锚点在两个旧提交里都找不到，现在起不来」）。"
       "它顺手核过没问题的：H-212 到 H-216 都是 8 格、主表 216 行都是 8 格、编号连续，分类 7 + 30 + 27 + 76 + 76 = 216；更新说明「共 216 条」、m26「897 个文件（898 行）」、m27「101 个文件（102 行）」对得上；两个证据目录的 SHA256SUMS 没有多、漏、重复，sha256sum -c 各 rc=0；三个文档守卫 34 passed；53a39d86..9cc786c8 新增 277 行里凭证模式都是 0（命中的只有 recheck-11.md 里引的假令牌）；提交说明 7 条逐条和改动对得上；提到第十一次复核的新句子逐句对过 recheck-11.md；入库的 recheck-11.md 和审查者的文件逐字节相同；work/LOG.md 各行的加粗记号都是偶数个。"
       "它没核的：全量、清单整遍、20 单元没跑，截图没看；主工作区没碰；PR 只看了正文和元数据；第七到十次复核的正文没重审；docs-r38n.py 没重跑，mk27readme2.py 重现干净产物没重跑；错锚点只试了两种错法。"
       "它指出的两处在下一笔里处置，没有再请复核（这一页之后的改动也还没有经过复核）。")
even_bold(P12, "P12")
RV_NEW = fix(line_at(S3, M27 + "README.md", "| reviews/ |"),
             [("recheck-11.md（第十一次复核，再一位审查者） |", "recheck-11.md（第十一次复核，再一位审查者）；recheck-12.md（第十二次复核，又一位审查者，通过）；recheck11-prompt.md、recheck12-prompt.md（第十一次、第十二次实际发出的任务书） |")], "m27 reviews 行")
GEN_NEW = fix(line_at(S3, M27 + "README.md", "这一页本身分三步生成"),
              [("→ m26 的 patches/docs-r38o.py 在「只读审查」里叠上合并后的几段复核、补 reviews 行（每次从头叠）。后两步的脚本在 patches/ 和 m26 的 patches/ 里。",
                "→ m28 的 patches/docs-r39a.py 在「只读审查」里叠上合并后的几段复核（第七到第十二次）、补 reviews 行（每次从头叠；第七、八次那两段取自 d70740c8 里的这一页，第九到十一次那三段取自 9cc786c8 里的这一页，第十二次那段写在脚本里）。干净的这一页只用库里的东西就能重出：" + BT + "M27_DIR=<这一页所在的目录> M27_SHOTS=\"$(cat patches/shots-m27.txt)\" python3 patches/mk27readme2.py <仓库> 5b536066 p10-r38-log" + BT + "（它固定写到 /tmp/r38-run/m27-README.md）。三个脚本在 patches/、m26 的 patches/ 和 m28 的 patches/ 里。")], "m27「复现」里这一页怎么生成")
RV_OLD = "| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |"
head = io.open(os.environ.get("M27_CLEAN", "/tmp/r38-run/m27-README.md"), encoding="utf-8").read()
assert head.count(RV_OLD) == 1, ("reviews 行", head.count(RV_OLD))
assert "第七次复核" not in head and "### 合并后" not in head and "这一页本身分三步生成" not in head, "干净产物里不该带着合并后的几段和「怎么生成」那一句"
r27 = head.replace(RV_OLD, RV_NEW)
note("已改", "m27 reviews 行")
k = r27.find(NL + "## 没做的" + NL)
assert k > 0 and r27[k - 1] == NL, "「## 没做的」前面要有一个空行"
r27 = r27[:k] + NL + "### 合并后（审这个日志提交）" + NL + NL + P7 + NL + NL + P8 + NL + NL + P9 + NL + NL + P10 + NL + NL + P11 + NL + NL + P12 + NL + r27[k:]
note("新加", "m27「合并后」小节（第七到第十二次）")
k2 = r27.rfind(NL + FENCE + NL)
assert k2 > r27.find(NL + "## 复现" + NL)
r27 = r27[:k2 + 5] + NL + GEN_NEW + NL + r27[k2 + 5:]
note("新加", "m27「复现」里这一页怎么生成")
for f in ("recheck-7.md", "recheck-8.md", "recheck-9.md", "recheck-10.md", "recheck-11.md", "recheck-12.md", "recheck12-prompt.md"):
    assert os.path.isfile(R + "/" + M27 + "reviews/" + f), f
for f in ("patch-p9.py", "patch-o3.py"):
    assert not os.path.exists(R + "/" + M27 + "patches/" + f), f
r27 = set_count(r27, M27, "m27 README 文件数", from_clean=True)
even_bold(P7 + NL + P8 + NL + P9 + NL + P10 + NL + P11, "P7 到 P11")
out[M27 + "README.md"] = r27

# ---------------- work/LOG.md：第九到十一次那几段从 9cc786c8 里取；新开第 39 轮小节
LP = "work/LOG.md"
log = rd(LP)
K8 = "**第八次复核（新派的 review-r38c"
K9A, K9B, K9C = "**第九次复核（review-r38c", "**处置（都在下一个提交里；另起一个脚本 docs-r38o.py", "**又出的错（第九次复核指出）。**"
K10A, K10B, K10C = "**第十次复核（新派的 review-r38d", "**处置（都在下一个提交里）。** (1) 那一对锚点改对", "**又出的错（第十次复核指出）。**"
K11A, K11B, K11C = "**第十一次复核（review-r38e", "**处置（都在下一个提交里）。** (1) 起跑前那道检查改严", "**又出的错（第十一次复核指出）。**"
GROUPS = [(K8, (S0, S1)), (K9A, (S1, S2, S3)), (K9B, (S1, S2, S3)), (K9C, (S1, S2, S3)),
          (K10A, (S2, S3)), (K10B, (S2, S3)), (K10C, (S2, S3)), (K11A, (S3,)), (K11B, (S3,)), (K11C, (S3,))]
pending = []
for key, states in GROUPS:
    final = line_at(S3, LP, key)
    if key in log:
        if pending:
            log = add_paras(log, pending, "LOG 第九到十一次的段（起跑时还没有的）")
            pending = []
        log = swap(log, LP, key, final, states, "LOG " + key[2:10])
    else:
        pending.append(final)
if pending:
    log = add_paras(log, pending, "LOG 第九到十一次的段（起跑时还没有的）")
H39 = "## 2026-12-12 第 39 轮："
K12A, K12B, K12C, K12D = "**第十二次复核（review-r38f", "**处置（第十二次的 2 条不阻塞", "**又出的错（第十二次复核指出）。**", "**PR #71 合并和合并后的回测（作者"
H39LINE = "## 2026-12-12 第 39 轮：收第 38 轮的尾——第十二次复核入库、PR #71 合并和合并后的回测（证据 m28）"
N12A = ("**第十二次复核（review-r38f，在 9cc786c8 上，23:41–23:59；只看第十一次 1 条必改、2 条不阻塞的处置，提交 53a39d86..9cc786c8；结论入库为 m27 的 reviews/recheck-12.md）：通过；必改 0 条，不阻塞 2 条（都是这一遍新出的小处，不在第十一次的清单里）。** "
       "第十一次的 3 条都落地了；它实测的六项和作者说的一样：那一对错锚点不带 --strict-first 也报「锚点对不上」、一个文件没写；从 d70740c8 的文档状态带 --strict-first 起跑 21 处 = 已改 13 + 新加 8，再干跑七个文件内容没变；从 69bdfc30、53a39d86 两个状态直接跑，七个文件逐字节相同，也和入库的 9cc786c8 相同；15 处 swap 的旧段落全部来自 git 历史。"
       "不阻塞 2 条：(1) m26 的 README 文件表 patches 那一行「第七次到第十次复核之后」写旧了一档（msg-log7.txt 是处置第十一次复核那个提交的说明），括号里「改 docs-r38o.py 的补丁（patch-p11 到 p13.py）」没包括最后一次改它的补丁（那一次没有入库）；(2) PR 正文 53a39d86 那一行更正里的引文「那一对错的锚点现在起不来」不是提交说明的原文（原文是「那一对错的锚点在两个旧提交里都找不到，现在起不来」）。"
       "它顺手核过没问题的：H-212 到 H-216 都是 8 格、主表 216 行都是 8 格、编号连续，分类 7 + 30 + 27 + 76 + 76 = 216；更新说明「共 216 条」、m26「897 个文件（898 行）」、m27「101 个文件（102 行）」对得上；两个证据目录的 SHA256SUMS 没有多、漏、重复，sha256sum -c 各 rc=0；三个文档守卫 34 passed；53a39d86..9cc786c8 新增 277 行里凭证模式都是 0（命中的只有 recheck-11.md 里引的假令牌）；提交说明 7 条逐条和改动对得上；提到第十一次复核的新句子逐句对过 recheck-11.md；入库的 recheck-11.md 和审查者的文件逐字节相同；work/LOG.md 各行的加粗记号都是偶数个。"
       "它没核的：全量、清单整遍、20 单元没跑，截图没看；主工作区没碰；PR 只看了正文和元数据；第七到十次复核的正文没重审；docs-r38n.py 没重跑，mk27readme2.py 重现干净产物没重跑；错锚点只试了两种错法。")
N12B = ("**处置（第十二次的 2 条不阻塞；都在再下一个提交里，没有再请复核）。** (1) m26 文件表那一行：范围改成「第七次到第十一次复核之后」；括号改成实情（patch-p11 到 p13.py 是早先改 docs-r38o.py 的补丁，它最后一次是整份重写后入库的，那一次的补丁没有入库；没有把那几版补丁补入库，库里那一份就是最终版）。"
       "(2) PR 正文 53a39d86 那一行更正里的引文照提交说明的原文改正（正文在仓库外，不占提交）。两条都不阻塞，按「合并门槛是没有阻塞发现」处理：PR #71 合并的对象就是第十二次审的那个提交 9cc786c8，没有在它后面加未经复核的提交。"
       "做法：改文档的脚本另起一份 docs-r39a.py（放在 m28 的 patches/ 里，不再往 docs-r38o.py 上叠），要换掉的旧句子改成从 9cc786c8 的那一行里按起止短语切出来（cut），整句不再手抄；核对它的是 verify-r39.sh（四个旧状态起跑，八个文件逐字节相同）。")
N12C = "**又出的错（第十二次复核指出）。** H-217：PR 正文更正里的引文又是凭印象写的、不是提交说明的原文——引文类的小错这一段里是第三次（前两次是第十一次复核的不阻塞 2）；m26 文件表那一行只把 msg-log6 换成了 msg-log7、没换「到第几次」。都不阻塞，记在这里。"
N12D = ("**PR #71 合并和合并后的回测（作者，00:02–00:07）。** 第十二次复核通过之后合并：合并提交 " + BT + "1f3f874c" + BT + "（2026-12-12 00:02；树和被审的 9cc786c8 相同，scripts/ 和 app/ 相对 5b536066 一个字节没动）。"
       "合并后在主工作区重跑（带着另一个会话没提交的改动；证据页 " + TICK_M28 + "）：全量 457 passed, 7 subtests passed in 218.91s，model_check pass=15 fail=0。"
       "入库的验收清单、20 单元、演示 3 遍没有重跑：判据脚本和被测产品都没变（清单最后一次是 m27 那一遍 14 步一致，20 单元最后一次是 fa85326b 上 20/20）；演示脚本在 bbcce844 改过之后只作为清单的第 12 步单遍跑过，没有再连跑 3 遍，留到这一轮。")
NEWLOG = [H39LINE, N12A, N12B, N12C, N12D]
even_bold(NL.join(NEWLOG), "LOG 第 39 轮小节")
if H39 not in log:
    log = add_paras(log, NEWLOG, "LOG 第 39 轮小节（标题加四段）")
else:
    for key, final in zip([H39, K12A, K12B, K12C, K12D], NEWLOG):
        log = reline(log, key, final, "LOG 第 39 轮 " + key[2:14])
tail = log.rstrip(NL).split(NL)[-9:]
assert tail == [H39LINE, "", N12A, "", N12B, "", N12C, "", N12D], "LOG 最后应该是第 39 轮小节那五行（隔空行）"
out[LP] = log

# ---------------- m26 的 README
r26 = rd(E + "README.md")
MK1, MK2 = "合并后的回测（m27）和 457 条的整遍是作者做的", "| patches/（第四次复核之后） |"
l706 = line_at(S3, E + "README.md", MK1)
r26 = swap(r26, E + "README.md", MK1,
           fix(l706, [(cut(l706, "日志提交请只读审查看了五次（", "见 m27 的「只读审查」）。", "M706 旧句"),
                       "日志提交请只读审查看了六次（" + SIX_M + "，见 m27 的「只读审查」）。")], "M706"),
           ALL4, "m26 README「没做的」里复核那一句")
r26 = swap(r26, E + "README.md", MK2, fix(line_at(S3, E + "README.md", MK2), M757_FIX, "M757"), ALL4, "m26 README 文件表 patches 那一行")
for f in ("patch-p11.py", "patch-p12.py", "patch-p13.py", "patch-mk26h2.py", "msg-log.txt", "msg-log6.txt", "msg-log7.txt"):
    assert os.path.isfile(R + "/" + E + "patches/" + f), f
assert not [x for x in os.listdir(R + "/" + E + "patches") if x.startswith("patch-o")], "m26 里不该有 patch-o*.py"
r26 = set_count(r26, E, "m26 README 文件数")
out[E + "README.md"] = r26

# ---------------- 幻觉日志
HP = "docs/product/AI-HALLUCINATION-LOG.md"
hl = rd(HP)
VK = "> **版本行**"
hl = swap(hl, HP, VK, fix(line_at(S3, HP, VK), VER_FIX, "版本行"), ALL4, "幻觉日志版本行")
def row(key, prev, states, what):
    global hl
    final = line_at(S3, HP, key)
    if key in hl:
        hl = swap(hl, HP, key, final, states, what)
    else:
        hl = insert_after(hl, prev, final, what)
row("| H-213 |", "| H-212 |", ALL4, "H-213")
row("| H-214 |", "| H-213 |", (S1, S2, S3), "H-214")
row("| H-215 |", "| H-214 |", (S2, S3), "H-215")
row("| H-216 |", "| H-215 |", (S3,), "H-216")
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
bump("工具误用", (75,), 76)      # H-214
bump("判据写错", (75,), 76)      # H-215
bump("事实记错", (29, 30), 31)   # H-216、H-217
hl = insert_after(hl, "| H-216 |", H217, "H-217")
rows = [l for l in hl.split(NL) if re.match("[|] H-[0-9]+ [|]", l)]
cats = 0
for label in ("误操作", "事实记错", "结论下早了", "判据写错", "工具误用"):
    r = [l for l in hl.split(NL) if l.startswith("| " + label + " |")]
    assert len(r) == 1, label
    cats += int(r[0].rsplit("|", 2)[-2].strip())
assert len(rows) == cats, ("主表行数和分类对不上", len(rows), cats)
assert len(rows) == 217 and cats == 217, (len(rows), cats)
for l in rows:
    if l.startswith(("| H-213 |", "| H-214 |", "| H-215 |", "| H-216 |", "| H-217 |")):
        assert l.count("|") == 9, ("格数", l[:10], l.count("|"))
print("幻觉日志：主表 %d 行，分类加起来 %d" % (len(rows), cats))
out[HP] = hl

# ---------------- ACCEPTANCE、KNOWN-ISSUES：整行换，只改其中一句
AP = "docs/product/ACCEPTANCE.md"
AK = "记它的那个日志提交"
ac7 = line_at(S3, AP, AK)
out[AP] = swap(rd(AP), AP, AK,
               fix(ac7, [(cut(ac7, "）；记它的那个日志提交请只读审查看了五次（", "还没有经过复核）。", "AC 旧句"),
                          "）；PR #71（只收证据和文档）合并之后又跑了一次全量和 model_check（" + TICK_M28 + "）；记它的那个日志提交请只读审查看了六次（" + SIX_AC + "）。")], "AC"),
               ALL4, "ACCEPTANCE 复跑人那一句")
l103 = line_at(S3, AP, PK)
out[AP] = swap(out[AP], AP, PK,
               fix(l103, [(cut(l103, "最后一次整遍跑过的是 ", "之后文档守卫多 2 条", "pytest 行旧句甲"),
                           "最后一次整遍跑过的是 " + BT + "1f3f874c" + BT + "（PR #71 合并之后的主线，只多了证据和文档）：457 passed, 7 subtests passed in 218.91s (0:03:38)（" + TICK_M28 + "）；再之前是 " + BT + "5b536066" + BT + "；更早整遍跑过的最后一遍是 " + BT + "a592d613" + BT + "：455 条全过；之后文档守卫多 2 条"),
                          (cut(l103, "只跑过三个文档守卫；整遍在合并之后的主线上跑过", "m27-post-merge-regression-2026-12-11" + BT + "）。", "pytest 行旧句乙"),
                           "只跑过三个文档守卫；在合并之后的主线 " + BT + "5b536066" + BT + "（PR #70 的合并提交）上整遍跑过：457 passed, 7 subtests passed in 216.62s (0:03:36)（" + TICK_M27 + "）。")], "pytest 行"),
               ALL4, "ACCEPTANCE pytest 行（最后一次整遍跑过的提交）")
KP = "docs/product/KNOWN-ISSUES.md"
KK = "第七次审的是记合并后回测的日志提交"
ki109 = line_at(S3, KP, KK)
out[KP] = swap(rd(KP), KP, KK,
               fix(ki109, [(cut(ki109, "之后换人审了四次（", "还没有经过复核）。", "KI 旧句"), KI_NEW)], "KI"),
               ALL4, "KNOWN-ISSUES 复核那一句")
out[KP] = swap(out[KP], KP, "更新到 2026-12-11（", fix(line_at(S3, KP, "更新到 2026-12-11（"), [("更新到 2026-12-11（", "更新到 2026-12-12（")], "KI 日期"), ALL4, "KNOWN-ISSUES 更新日期")

# ---------------- RELEASE-NOTES：最上面加一节
RP = "docs-public/RELEASE-NOTES.md"
RN_TITLE = "## 2026-12-12 · 第 38 轮的日志和证据入库（PR #71）；合并之后又跑了一次全量和 model_check"
RN_SEC = NL.join([
    RN_TITLE, "",
    "- **对你的影响**：没有。产品代码、安装器、教程都没动：PR #71 只收证据和文档（" + T + "scripts/" + T + "、" + T + "app/" + T + " 相对 PR #70 的合并提交一个字节没动），之后这一笔也只动文档和证据。",
    "- **改了什么**：第 38 轮合并后的回测证据页（m27）和日志提交的只读审查结论（第七到第十二次）入库；这一笔把第十二次的结论入库，并改掉它指出的两处小地方（m26 的 README 文件表里一行的范围；另一处在 PR #71 的正文里，不占提交）。",
    "- **重跑**（作者）：PR #71 合并之后，主工作区（合并提交 " + T + "1f3f874c" + T + "，带着另一个会话没提交的改动）全量 457 passed, 7 subtests passed in 218.91s (0:03:38)，" + T + "model_check" + T + " pass=15 fail=0。入库的验收清单、20 单元、演示没有重跑：判据脚本和被测产品都没变（上一次合并后的结果见下一节的「重跑」）。",
    "- **证据**：" + BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/" + BT + "（PR #70 合并后的回测、日志提交的六份复核结论 recheck-7 到 recheck-12）、" + TICK_M28 + "（PR #71 合并后的回测）。",
    "- **只读审查（合并后，审日志提交 PR #71）**：同一位审查者第七次（在 " + T + "af556adb" + T + " 上）通过；之后每换一位各审一次：第八次、第九次（同一位，" + T + "1fc01747" + T + "、" + T + "d70740c8" + T + "）、第十次（" + T + "69bdfc30" + T + "）、第十一次（" + T + "53a39d86" + T + "）都不通过，必改 1、3、2、1 条，都是日志提交自己漏写、放错、没改到的内容和说过头的话，各在下一个提交里处置、由下一次复核确认；第十二次（" + T + "9cc786c8" + T + "，只看第十一次那 3 条的处置）通过，必改 0 条、不阻塞 2 条。PR #71 合并的就是第十二次审的那个提交。",
    "- **作者的更正**：AI 幻觉日志在上一节之后又新增一条（H-217：PR 正文更正里的引文不是提交说明的原文，证据页文件表里一行的范围写旧一档），现在共 217 条。",
    "- **没做的**：演示 3 遍在演示脚本最后一次改（" + T + "bbcce844" + T + "）之后没有再连跑过（只作为入库验收清单的第 12 步单遍跑过）；远程地址 clone 成功时会不会回显地址没有实测（K-079）；这一笔的改动还没有请复核。"])
even_bold(RN_SEC, "更新说明新一节")
for mine, nm in ((RN_SEC, "更新说明新一节"), (KI_NEW, "KI_NEW"), (P12, "P12"), (NL.join(NEWLOG), "LOG 第 39 轮小节"), (H217, "H-217")):
    assert BT + "/" not in mine, ("行内代码的反引号后面紧跟着斜杠", nm)
out[RP] = swap(rd(RP), RP, "H-213：PR 正文里的文件数拿了一个现成的数", line_at(S3, RP, "H-213：PR 正文里的文件数拿了一个现成的数"), ALL4, "更新说明「作者的更正」那一条的条数")
rn = out[RP]
if rn.startswith(RN_TITLE):
    note("已有", "更新说明最上面一节")
    assert rn.startswith(RN_SEC + NL), "更新说明最上面那一节和这一版不一样"
else:
    note("新加", "更新说明最上面一节")
    assert rn.startswith("## ") and not rn.startswith(NL), "更新说明第一行应该就是一个小节标题"
    rn = RN_SEC + NL + NL + rn
out[RP] = rn

# ---------------- PLAN §6：合并 PR #70 那一条后面加两条
PP = "work/p10-product-polish/PLAN.md"
pl = rd(PP)
PLAN_KEY = "- [x] 合并 PR #70 之后，用公开仓库的地址把入库的验收清单另跑一遍"
PA = ("- [x] 第 38 轮的日志 PR（PR #71，合并提交 " + T + "1f3f874c" + T + "）：日志提交请只读审查看了六次。第七次（" + T + "af556adb" + T + "）通过，必改 0 条、不阻塞 2 条；之后换人：第八次、第九次（同一位，" + T + "1fc01747" + T + "、" + T + "d70740c8" + T + "）、第十次（" + T + "69bdfc30" + T + "）、第十一次（" + T + "53a39d86" + T + "）都不通过，必改 1、3、2、1 条，都是日志提交自己漏写、放错、没改到的内容和说过头的话，各在下一个提交里处置、由下一次复核确认；第十二次（" + T + "9cc786c8" + T + "，只看第十一次那 3 条的处置）通过，必改 0 条、不阻塞 2 条（这两条在第 39 轮第一笔里处置，没有再请复核）。各次的结论、任务书和范围在 " + BT + "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/reviews/" + BT + "（recheck-7 到 recheck-12）。PR #71 合并的就是第十二次审的那个提交。合并后主工作区重跑全量 457 passed、model_check 15/0（" + TICK_M28 + "）；入库的验收清单、20 单元、演示 3 遍没有重跑（代码没动）。归我们。")
PB = ("- [ ] 第 39 轮（进行中）：(a) 演示 3 遍在合并后的主线上重跑——演示脚本最后一次改是 " + T + "bbcce844" + T + "，之后只作为清单的第 12 步单遍跑过；(b) K-079 实测（要有一个远程的、带令牌的仓库）；(c) K-083、K-084 记着没修。归我们。")
assert "|" not in PA and "|" not in PB
assert BT + "/" not in PA and BT + "/" not in PB, ("行内代码的反引号后面紧跟着斜杠", "PLAN")
if PA[:20] in pl:
    note("已有", "PLAN §6 两条")
    assert NL + PA + NL + PB + NL in pl, "PLAN 里那两条和这一版不一样，或者挨着的顺序不对"
else:
    ls = pl.split(NL)
    idx = [i for i, l in enumerate(ls) if l.startswith(PLAN_KEY)]
    assert len(idx) == 1, (idx,)
    ls.insert(idx[0] + 1, PB)
    ls.insert(idx[0] + 1, PA)
    note("新加", "PLAN §6 两条")
    pl = NL.join(ls)
out[PP] = pl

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
