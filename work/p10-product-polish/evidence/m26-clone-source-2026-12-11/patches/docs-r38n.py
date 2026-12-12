#!/usr/bin/env python3
"""第七次复核（日志 PR）的处置：m27 的 README 加「只读审查」里第七次那一段；m26 的 README 加一行；H-213。就地改。
用法：python3 docs-r38n.py <仓库> [--write] [--recount]"""
import io, os, re, sys
BT = chr(96)
T = lambda s: BT + s + BT
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
RECOUNT = "--recount" in sys.argv
NL = chr(10)
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
M27 = "work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/"
out = {}
def rd(p): return io.open(R + "/" + p, encoding="utf-8").read()
def rep_i(s, old, new, what):
    # 幂等版：这个脚本会被跑多遍（recount 模式 / 重放），old 不在时就要求 new 已经在了
    if s.count(old) == 1:
        return s.replace(old, new)
    assert s.count(old) == 0 and s.count(new) == 1, (what, s.count(old), s.count(new), old[:40])
    return s

def rep(s, old, new, what):
    assert s.count(old) == 1, (what, s.count(old), old[:60])
    return s.replace(old, new)

def count_now(top):
    n = 0
    for root, _, fs in os.walk(R + "/" + top):
        for f in fs:
            if os.path.relpath(os.path.join(root, f), R + "/" + top) in ("README.md", "SHA256SUMS"):
                continue
            n += 1
    return n

r27 = rd(M27 + "README.md")
if RECOUNT:
    n = count_now(M27)
    m = re.search("共 [0-9]+ 个文件，另有本页和 SHA256SUMS（[0-9]+ 行）", r27)
    assert m
    out[M27 + "README.md"] = r27.replace(m.group(0), "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）" % (n, n + 1))
else:
    SEVENTH = ("**第七次复核（同一位审查者，在 af556adb 上，审这个日志提交，21:01–21:09；结论在 reviews/recheck-7.md）：通过；必改 0 条，不阻塞 2 条，可以合并。** "
               "它逐个到入库的输出里核过这一页的数（14 步一致、repo、两步的 clone 用时和 RESULT 行里的短号、主工作区的全量和 model_check、驱动的起止和 Xvfb 0→0）；"
               "「产品没有变」（那个 git diff --stat 为空）和 24 个提交；三张截图它自己也打开看了，和说明逐句对得上，另看的 " + T("02-first-screen-with-key.png") + " 画面上没有 key；"
               "m26 里第六次复核那两段和它写的一致，入库的 recheck-6.md 与它的文件逐字节相同；LOG 四段、PLAN 三处、KNOWN-ISSUES 83 行、幻觉日志 212 行和分类计数；"
               "H-212 说的三处错对着 5b536066 的版本逐处看过，都真的在、都改了；两个证据目录的 SHA256SUMS 列全、哈希全对；5b536066..af556adb 新增 2523 行没有凭证和带密码的地址。"
               "不阻塞的 2 条：(1) PR #71 正文写「证据页 m27（70 个原始文件，作者看过 3 张截图）」，70 是 mk27.py 入库时计划里的数（那时还没有 reviews/ 和多出来的 patches/），和最后的目录对不上——PR 正文改正；"
               "(2) 这一页「## 截图」那一段，计数句和第一条说明挤在同一行（生成脚本拼接时少了一个换行）——改了。它没核的：全量、清单、20 单元（只看了入库的输出）；24 张截图只看了 4 张；patches/ 里的生成脚本没有逐个读；K-079 仍然没有实测（这一遍用的是不带令牌的公开地址）。" + NL)
    _o = NL + "## 没做的" + NL
    _n = NL + "### 合并后（审这个日志提交）" + NL + NL + SEVENTH + NL + "## 没做的" + NL
    EIGHTH = "**第八次复核（新派的 review-r38c，在 1fc01747 上；上一位审查者第八次审到一半会话结束了、没有写结论；结论在 reviews/recheck-8.md）：不通过；必改 1 条，不阻塞 3 条。** 必改的那条：1fc01747 的提交说明里写了改六处文档，实际只写出了这一页的 README——docs-r38n.py 被 patch-docs-n3.py 改 if/else 那几行时缩进掉了 4 格，非重算的那一支在 m27 之后被截断，脚本只写了 1 个文件、打印的也是「已写 1 个文件」。它预检过：缩进改回来再跑是「已写 7 个文件」，六处的文字可以用（H-213 是 8 格、分类 29 + 27 + 75 + 75 + 7 = 213）。不阻塞的 3 条：m26 的文件表没提这一批入库的脚本；ACCEPTANCE 那一句「作者做的」说了两遍、H-213 里「整个 93 个」是旧数；这次的漏和 H-213 是同一类。三条都处置了。它核过没问题的：PR 正文的文件数和检出实数一致；「## 截图」计数句、空行、三条说明各在一行（用改过的生成脚本重跑，产物和入库的逐字节相同）；第七次复核那一段抽 10 处都对；入库的 recheck-7.md 和审查者的文件逐字节相同；新增 289 行没有凭证；坏表没有；两个证据目录的 SHA256SUMS 列全（sha256sum -c rc=0）；文档守卫 34 passed。它没核的：那六处是不是还留在主工作区没提交（任务书不让它碰主工作区；作者核过：不在）。另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来比实数少（上面那一行是定稿时现算的：顶层 4 个 .out、out/ 14 个、shots/ 13 张、走查 10 个输出加 3 张、演示 20 个加 8 张，合计 72；审查者数到的 65 是 af556adb 时的数，那时 demo/ 还没收全）。"
    _n = _n + NL + EIGHTH + NL
    if r27.count("### 合并后（审这个日志提交）") == 1:
        # 已经插过第七次那一段：只把第八次那一段补在「## 没做的」之前（也只补一次）
        if "第八次复核（新派的 review-r38c" not in r27:
            r27 = rep(r27, NL + "## 没做的" + NL, NL + EIGHTH + NL + "## 没做的" + NL, "27-3")
    else:
        r27 = rep(r27, _o, _n, "27-1")

    _o = "| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |"
    _n = "| reviews/ | recheck-6.md、recheck6-prompt.md、recheck-6-out/scope-mut.txt（第六次复核：结论、任务书、它试的三种绕法的记录）；recheck-7.md（第七次复核，审这个日志提交的结论） |"
    if _o in r27:
        r27 = r27.replace(_o, _n)
    else:
        assert r27.count(_n) == 1, "27-2"     # 这个脚本跑过一遍之后锚点就是新的了
    n = count_now(M27)
    m = re.search("共 [0-9]+ 个文件，另有本页和 SHA256SUMS（[0-9]+ 行）（这一行定稿时现算）", r27)
    assert m
    r27 = r27.replace(m.group(0), "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）（这一行定稿时现算）" % (n, n + 1))
    out[M27 + "README.md"] = r27

    r26 = rd(E + "README.md")
    a = "- 合并后的回测（m27）和 457 条的整遍是作者做的，没有再请复核。"
    b = "- 合并后的回测（m27）和 457 条的整遍是作者做的；日志提交请同一位审查者看过一次（第七次复核：通过，必改 0 条、不阻塞 2 条，都处置了，见 m27 的「只读审查」）。"
    if a in r26:
        r26 = rep(r26, a, b, "26-1")
    else:
        assert r26.count(b) == 1, "26-1"

    n = count_now(E)
    m = re.search("共 [0-9]+ 个文件，另有本页和 SHA256SUMS（[0-9]+ 行）", r26)
    assert m
    r26 = r26.replace(m.group(0), "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）" % (n, n + 1))
    out[E + "README.md"] = r26

    log = rd("work/LOG.md")
    assert log.endswith(NL)
    if "**第八次复核（新派的 review-r38c" not in log:      # 幂等：第二遍不能再追加
        log += NL.join(["",
            "**第七次复核（review-r38b，在 af556adb 上，只审日志提交，21:01–21:09；结论入库为 m27 的 reviews/recheck-7.md）：通过；必改 0 条，不阻塞 2 条，可以合并。** 它逐个到入库的输出里核过 m27 的数、三张截图（另看了一张带 key 那一屏，画面上没有 key）、两个证据目录的 SHA256SUMS 和哈希、H-212 说的三处错（对着 5b536066 的版本逐处看过）。不阻塞的 2 条：(1) PR #71 正文里「m27（70 个原始文件…）」的 70 是入库时计划里的数，和最后的目录对不上；(2) m27 的 README「## 截图」那一段计数句和第一条说明挤在同一行。",
            "",
            "**处置。** (1) PR 正文改成照实数写；(2) 生成脚本补一个换行，重生成。又出的错记 H-213。",
            "",
            "**又出的错（第七次复核指出）。** H-213：证据页里拿入库脚本当时的计划数（70）当成这一页定稿时的文件数写进了 PR 正文；README 生成脚本把两段文字拼在一行，写完没有回读渲染出来的样子。",
            "",
            "**第八次复核（新派的 review-r38c，在 1fc01747 上；上一位审查者第八次审到一半会话结束了、没有写结论；结论入库为 m27 的 reviews/recheck-8.md）：不通过；必改 1 条，不阻塞 3 条。** 必改的那条：1fc01747 的提交说明里写了改六处文档，实际只写出了 m27 的 README——docs-r38n.py 被 patch-docs-n3.py 改 if/else 那几行时缩进掉了 4 格，非重算的那一支在 m27 之后被截断，脚本只写了 1 个文件，打印的「已写 1 个文件」没有引起注意（H-213 里记了）。不阻塞的 3 条：m26 的文件表没提这一批入库的脚本；ACCEPTANCE 那一句「作者做的」说了两遍、H-213 里「整个 93 个」是旧数；这次的漏和 H-213 是同一类，并进 H-213。三条都改了。它核过没问题的：PR 正文的文件数、m27「## 截图」那一段各在一行（用改过的脚本重跑，产物和入库的逐字节相同）、m27「只读审查」里第七次那一段抽 10 处都对、新增 289 行没有凭证、SHA256SUMS 列全（sha256sum -c rc=0）、文档守卫 34 passed。（这段记在 H-213 里）。**",
            ""])
    out["work/LOG.md"] = log

    hl = rd("docs/product/AI-HALLUCINATION-LOG.md")
    hl = rep_i(hl, "第六次复核之后一条，写日志时自己又查出一条；", "第六次复核之后一条，写日志时自己又查出一条，第七次复核（日志提交）之后一条；", "H1")
    w = [l for l in hl.split(NL) if l.startswith("| 工具误用 |")]
    assert len(w) == 1
    if w[0].endswith("| 74 |"):
        hl = rep(hl, w[0], w[0][:-len("| 74 |")] + "| 75 |", "H2")
    else:
        assert w[0].endswith("| 75 |"), w[0][-12:]
    h212 = [l for l in hl.split(NL) if l.startswith("| H-212 |")]
    assert len(h212) == 1
    if "| H-213 |" not in hl:      # 幂等：第二遍不能再插
      hl = rep(hl, h212[0] + NL, h212[0] + NL +
        "| H-213 | 第 38 轮第七次复核之后 | 工具误用 | 日志 PR 的正文写「证据页 m27（70 个原始文件，作者看过 3 张截图）」：70 是入库脚本当时计划里的数（那时还没有 reviews/ 和后来补的 patches/），和 run/ 下实有的 65 个（输出 41、截图 24）对不上；m27 的 README「## 截图」那一段，计数句和第一条说明挤在同一行 | 写正文的时候拿了一个现成的数，没有回头看目录；生成脚本两段文字拼接时少一个换行，写完没有回读。另外：处置第七次复核的那个提交，提交说明里写了改六处文档，实际只写出了 m27 的 README——补丁脚本把 if/else 那几行的缩进改掉了，非重算的那一支在 m27 之后被截断，脚本只写了 1 个文件、打印的也是「已写 1 个文件」，没有人对着计划里的 7 个看；文档守卫 34 passed、凭证扫描 0，都没有盯着「计划里的文件是不是都写了」 | 第七次复核第 1、2 条；漏写是第八次复核（另一位审查者）指出的 | 正文照实数写；脚本补换行、重生成；缩进改回来、重跑之后六处都写了。防再犯只靠纪律：PR 正文里的文件数要么现算、要么不写；文档脚本跑完要数「写了几个文件」是不是等于计划里的数 | work/LOG.md 第 38 轮「第七次复核」「又出的错」；m27 的 README「只读审查」 |" + NL, "H3")
    out["docs/product/AI-HALLUCINATION-LOG.md"] = hl

    rn = rd("docs-public/RELEASE-NOTES.md")
    rn = rep_i(rn, "写日志时自己又查出一条（H-212：更新说明「重跑」那一条的三处错），共 212 条。",
             "写日志时自己又查出一条（H-212：更新说明「重跑」那一条的三处错），日志提交复核之后又新增一条（H-213：PR 正文里的文件数拿了一个现成的数），共 213 条。", "N1")
    out["docs-public/RELEASE-NOTES.md"] = rn

    ac = rd("docs/product/ACCEPTANCE.md")
    ac = rep_i(ac, "合并后的回测（" + T("work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11") + "）没有再请复核。",
             "合并后的回测（" + T("work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11") + "）是作者做的；记它的那个日志提交请同一位审查者看过一次（通过，必改 0 条、不阻塞 2 条）。", "A1")
    out["docs/product/ACCEPTANCE.md"] = ac

    ki = rd("docs/product/KNOWN-ISSUES.md")
    ki = rep_i(ki, "第六次（在 dc7f6906 上，同样只看一个提交和 PR 正文）：通过，必改 0 条、不阻塞 1 条（记成 K-084）。重跑都是作者做的。",
             "第六次（在 dc7f6906 上，同样只看一个提交和 PR 正文）：通过，必改 0 条、不阻塞 1 条（记成 K-084）；第七次审的是记合并后回测的日志提交（通过，必改 0 条、不阻塞 2 条）。重跑都是作者做的。", "K1")
    out["docs/product/KNOWN-ISSUES.md"] = ki

# m26 文件表那一行（第八次复核不阻塞第 1 条）：两种模式都要落地；recount 读的是改过的那一份
r26f = rd(E + "README.md")
_o = "recheck6-prompt.md 等 |"
_n = "recheck6-prompt.md；第七次复核之后（这个提交）：docs-r38n.py、patch-docs-n5 到 n16.py、msg-log2.txt、msg-log3.txt 等 |"
if _o in r26f:
    r26f = r26f.replace(_o, _n)
else:
    assert r26f.count(_n) == 1, "26-2"
if E + "README.md" in out:
    m = re.search("共 [0-9]+ 个文件，另有本页和 SHA256SUMS（[0-9]+ 行）", out[E + "README.md"])
    assert m
    out[E + "README.md"] = r26f.replace(m.group(0), "共 %d 个文件，另有本页和 SHA256SUMS（%d 行）" % (count_now(E), count_now(E) + 1))
else:
    out[E + "README.md"] = r26f

for p, s in out.items():
    print("%s %+d 行" % (p, s.count(NL) - rd(p).count(NL)))
    assert not re.search("@@[A-Z_0-9]+@@", s), p
    if WRITE:
        io.open(R + "/" + p, "w", encoding="utf-8").write(s)
print("已写" if WRITE else "干跑", len(out), "个文件")
