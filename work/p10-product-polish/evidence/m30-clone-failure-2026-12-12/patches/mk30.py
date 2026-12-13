#!/usr/bin/env python3
"""m30（第 40 轮）的入库和这一页的 README。
/tmp/r39-run/ 下的先红后绿、变异的输出 -> tdd/；这一轮的补丁、变异驱动、文档脚本、驱动、提交说明 -> patches/；只读审查、复查的结论和任务书 -> reviews/；
全量、model_check、入库的验收清单的输出（/tmp/r39-run/postmerge40/）-> 本目录（清单每一步的输出 -> accept/out/）。数都从输出文件和 git 里读。
全量、清单、只读审查那两节从 /tmp/r39-run/m30-runs.txt、m30-review.txt 取。
用法：mk30.py <检出> [--write]"""
import io, os, re, shutil, subprocess, sys
ROOT = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
BT = chr(96)
FENCE = BT * 3
E = "work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/"
D = ROOT + "/" + E
RUN = "/tmp/r39-run/"
SRC = [("tdd/red-20.txt", RUN + "tdd/red-20.txt"), ("tdd/green-20.txt", RUN + "tdd/green-20.txt"), ("tdd/mut-20.txt", RUN + "tdd/mut-20.txt"),
       ("tdd/guard-21.txt", RUN + "tdd/guard-21.txt"), ("tdd/red-21.txt", RUN + "tdd/red-21.txt"), ("tdd/green-21.txt", RUN + "tdd/green-21.txt"),
       ("tdd/mut-21.txt", RUN + "tdd/mut-21.txt"),
       ("patches/patch-tests-40.py", RUN + "patch-tests-40.py"), ("patches/patch-code-40.py", RUN + "patch-code-40.py"),
       ("patches/patch-guard-40.py", RUN + "patch-guard-40.py"), ("patches/patch-tests-40b.py", RUN + "patch-tests-40b.py"),
       ("patches/patch-code-40b.py", RUN + "patch-code-40b.py"), ("patches/fix-guard-skip.py", RUN + "fix-guard-skip.py"),
       ("patches/mut-20.sh", RUN + "mut-20.sh"), ("patches/docs-r40a.py", RUN + "docs-r40a.py"), ("patches/docs-r40c.py", RUN + "docs-r40c.py"),
       ("patches/docs-r40b.py", RUN + "docs-r40b.py"), ("patches/msg-r40a.txt", RUN + "msg-r40a.txt"), ("patches/msg-r40b.txt", RUN + "msg-r40b.txt"),
       ("patches/mk30.py", RUN + "mk30.py"), ("patches/accept-run.sh", "/tmp/r38-run/accept-run.sh"), ("patches/run-all.sh", RUN + "r40-run/run-all.sh"), ("tdd/guard-30.txt", RUN + "tdd/guard-30.txt"), ("tdd/strict-f.txt", RUN + "tdd/strict-f.txt")]
LATER = [("pytest.txt", RUN + "postmerge40/pytest.txt"), ("model-check.txt", RUN + "postmerge40/model-check.txt"),
         ("accept/summary.txt", RUN + "postmerge40/accept/summary.txt"), ("accept/run.out", RUN + "postmerge40/accept/run.out"),
         ("accept/accept.driver", RUN + "postmerge40/accept.driver"), ("accept/driver.out", RUN + "postmerge40/driver.out"),
         ("DIR:accept/out", RUN + "postmerge40/accept/out"),
         ("pytest-2.txt", RUN + "postmerge40b/pytest.txt"), ("model-check-2.txt", RUN + "postmerge40b/model-check.txt"),
         ("verify-2.out", RUN + "postmerge40b/verify2.out"),
         ("patches/verify-r40.sh", RUN + "r40-run/verify-r40.sh"), ("patches/run-b.sh", RUN + "r40-run/run-b.sh"),
         ("patches/docs-r40d.py", RUN + "docs-r40d.py"), ("patches/msg-r40c.txt", RUN + "msg-r40c.txt"),
         ("verify-3.out", RUN + "postmerge40c.out"), ("patches/docs-r40e.py", RUN + "docs-r40e.py"), ("patches/msg-r40d.txt", RUN + "msg-r40d.txt"),
         ("verify-4.out", RUN + "postmerge40d.out"), ("guards-4.txt", RUN + "postmerge40d-guards.txt"),
         ("patches/docs-r40f.py", RUN + "docs-r40f.py"), ("patches/msg-r40e.txt", RUN + "msg-r40e.txt"),
         ("patches/build-40e.sh", RUN + "build-40e.sh"), ("patches/guard-30.sh", RUN + "guard-30.sh")]
WHERE = dict(SRC + LATER)
TDD = {"red-20.txt": "K-085 第一笔加的 9 条，对着没改的代码", "green-20.txt": "第一笔改完", "mut-20.txt": "K-084 第一笔的两个变异", "guard-21.txt": "三个文档守卫", "guard-30.txt": "mk30.py 新加的两道自查，对着真实出过的那一次各试一遍", "strict-f.txt": "docs-r40f.py 第一遍（带 --strict-first）的输出",
       "red-21.txt": "第二个提交多的那 1 条（目录也不安全），对着没改的代码", "green-21.txt": "第二个提交改完", "mut-21.txt": "K-084 的四个变异"}
DESC = {"patch-tests-40.py": "给 clone_source_test.py 加 K-085 的 9 条测试的补丁", "patch-code-40.py": "K-085 的改法（库、走查、演示、ac1-lib）",
        "patch-guard-40.py": "给 product_docs_tables_test.py 加 K-084 那条的补丁", "patch-tests-40b.py": "第二个提交：多 1 条测试、守卫改成直接调那一条",
        "patch-code-40b.py": "第二个提交：clone_stderr_safe 在 grep 出错时也算不安全；ac1-lib.sh 的报错话", "fix-guard-skip.py": "第二个提交：守卫接住 SkipTest（做变异的时候查出 skip 会被记成「跳过」）",
        "mut-20.sh": "K-084 的变异驱动（在拷贝里做，四个变异）", "docs-r40a.py": "第一笔改文档的脚本", "docs-r40c.py": "第二个提交里处置只读审查的文档脚本",
        "docs-r40b.py": "第二个提交里记全量、清单、只读审查的文档脚本（第三个提交只改了它的说明）", "docs-r40d.py": "第三个提交里处置复查的文档脚本", "docs-r40e.py": "第四个提交里处置第三次复查的文档脚本（它引的 reviews/recheck-2.md 这个路径写错了，第五个提交的 docs-r40f.py 改正；脚本照第四个提交实际跑的样子留着）", "docs-r40f.py": "第五个提交里处置第四次复查的文档脚本（用法行里写错的文件名是第 41 轮改正的，只改了说明）", "msg-r40e.txt": "第五个提交的提交说明", "build-40e.sh": "第五个提交的入库脚本（往 reviews/ 放新文件之前先查目标路径）", "guard-30.sh": "试 mk30.py 新加的两道自查", "msg-r40d.txt": "第四个提交的提交说明",
        "verify-r40.sh": "核对文档脚本：从 c9c39f0e 挨着重放，六个文档要和提交里的逐字节相同", "run-b.sh": "在第二个提交的干净检出上跑全量、model_check 和上面的核对", "msg-r40c.txt": "第三个提交的提交说明", "msg-r40a.txt": "第一笔的提交说明", "msg-r40b.txt": "第二个提交的提交说明",
        "mk30.py": "入库和写这一页", "accept-run.sh": "在干净的检出上跑入库的验收清单的驱动", "run-all.sh": "全量、model_check、清单一起跑的驱动"}
REV = {"recheck-2.md": "日志提交第二个提交（3f4d5fab）的复查结论（review-r39c）", "recheck2-prompt.md": "它的任务书",
       "review-1.md": "第 40 轮第一笔（9cb10cef）的只读审查结论（review-r40a）", "review40-1-prompt.md": "它的任务书",
       "recheck-1.md": "第二个提交（bf8fbe82）的复查结论（review-r40a）", "recheck40-1-prompt.md": "它的任务书",
       "recheck40-2.md": "第三个提交（1bcc33eb）的复查结论（review-r40a）", "recheck40-2-prompt.md": "它的任务书",
       "recheck40-3.md": "第四个提交（8420f345）的复查结论（review-r40a）", "recheck40-3-prompt.md": "它的任务书"}
# reviews/ 的每个文件入库时的 sha256 前 16 位：重出 README 时逐个核对（H-229：同一路径被换成别的文件，文件名的集合看不出）
REV_SHA = {"recheck-2.md": "7f31e574fdff8b17", "recheck2-prompt.md": "f37e7e3a1b2aa036", "review-1.md": "59e969036921d97f", "review40-1-prompt.md": "d85b9b1b3a03ccf8", "recheck-1.md": "977504119e96547d", "recheck40-1-prompt.md": "5d8db4c0bf6c387e", "recheck40-2.md": "19b453baba09175d", "recheck40-2-prompt.md": "513c142b06844e56", "recheck40-3.md": "3a251e14c46ffb8f", "recheck40-3-prompt.md": "201ba45ee7390ee9"}
def _dup_keys(src):
    import ast
    dups = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Dict):
            k = [x.value for x in node.keys if isinstance(x, ast.Constant)]
            dups += sorted(set(x for x in k if k.count(x) > 1))
    return sorted(set(dups))
_ME = io.open(__file__, encoding="utf-8").read()
assert not _dup_keys(_ME), ("这个脚本的字典字面量里有重复的键（后一个会盖住前一个）", _dup_keys(_ME))
def tail(p, n=1):
    return "".join(io.open(p, encoding="utf-8").read().rstrip(chr(10)).splitlines(True)[-n:]).strip()
red, green, green21, guard = tail(SRC[0][1]), tail(SRC[1][1]), tail(SRC[5][1]), tail(SRC[3][1])
red21, mut20, mut21 = tail(SRC[4][1]), io.open(SRC[2][1], encoding="utf-8").read().strip(), io.open(SRC[6][1], encoding="utf-8").read().strip()
assert red.startswith("9 failed, 33 passed, 3 subtests passed"), red
assert green.startswith("38 passed, 7 subtests passed"), green
assert red21.startswith("1 failed, 38 passed, 7 subtests passed"), red21
assert green21.startswith("39 passed, 7 subtests passed"), green21
assert guard.startswith("37 passed"), guard
assert mut20.count("1 failed") == 2 and mut21.count("1 failed") == 4 and "1 skipped" not in mut21, (mut20, mut21)
def section(name, default):
    p = RUN + name
    return io.open(p, encoding="utf-8").read().strip() if os.path.exists(p) else default
RUNS = section("m30-runs.txt", "全量、清单还没有跑；跑过之后的结果补在下一笔。")
REVIEW = section("m30-review.txt", "还没有请。")
text = []
A = text.append
A("# m30 · clone 失败时 git 报错里的令牌（K-085，第 40 轮修掉）；PLAN 和更新说明真的被查（K-084，第 40 轮钉住）；第 39 轮日志提交的复查")
A("")
A("一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：")
A("")
A("1. **K-085 修掉。** 判据脚本 clone 失败时，git 的报错先过 " + BT + "scripts/lib/clone-source.sh" + BT + " 新加的 " + BT + "clone_stderr_safe" + BT +
  "：报错里同一串非空白字符里 :// 后面有 @（用户名或令牌）、或者有 ? 或 #（查询串、片段）的不收，改收一句；不是普通文件、读不到、grep 自己出错也不收。"
  "干净安装实走（" + BT + "ac1-walk.sh" + BT + "）和演示（" + BT + "scripts/demo/demo-run.sh" + BT + "）两份脚本都接上。先红后绿：第一笔对着没改的代码 " + red +
  "（红的是 6 条新测试加 1 条改过的旧测试，另 3 条新测试本来就是绿的；" + BT + "tdd/red-20.txt" + BT + "），改完 " + green + "（" + BT + "tdd/green-20.txt" + BT + "）；"
  "第二个提交又多 1 条（目录也不安全），" + red21 + "（" + BT + "tdd/red-21.txt" + BT + "）→ " + green21 + "（" + BT + "tdd/green-21.txt" + BT + "）。")
A("2. **K-084 钉住。** 文档守卫多一条：读 PLAN 和更新说明的时候各塞一张坏表，查一遍必须报出来，并且直接调真正查表的那一条、它必须抛 AssertionError（它被 skip 也判不过）。"
  "四种改法在拷贝里试过，这条守卫都红（" + BT + "tdd/mut-21.txt" + BT + "；第一笔只有前两种，" + BT + "tdd/mut-20.txt" + BT + "）。三个文档守卫 " + guard + "（" + BT + "tdd/guard-21.txt" + BT + "）。")
A("3. **第 39 轮日志提交第二个提交（" + BT + "3f4d5fab" + BT + "）的复查通过**：阻塞 0 条、记录不阻塞 1 条（" + BT + "reviews/recheck-2.md" + BT + "、" + BT + "reviews/recheck2-prompt.md" + BT + "）。")
A("4. **全量、清单。** " + RUNS)
A("5. **只读审查。** " + REVIEW.split(chr(10))[0].split("。")[0] + "。（详见下面第 5 节）")
A("")
A("产品代码、安装器、教程没动；清单和演示的成功路径没动（只动了 clone 失败那一支）。规则只看报错里地址的样子，收不住的几种见 KNOWN-ISSUES 的 K-085 留档"
  "（路径段里带令牌的地址；服务器在报错正文里回显令牌；报错里只要有一处像带令牌的地址，整段报错都不收）。")
A("")
A("## 1. K-085：怎么改的、怎么红的、怎么绿的")
A("")
A("以前挡令牌靠的是「地址长什么样」（" + BT + "clone_kind" + BT + "）：地址本身可以写的那几种，clone 失败时 git 的报错照收。没有防护的是这一种——服务器把不带令牌的地址重定向到带令牌的地址之后又失败，"
  "git 的报错里带着重定向后的地址（「redirect:」那一行；第 39 轮 K-079 实测过它的近亲，见 m28 的 " + BT + "k079/http-redirect/stderr.txt" + BT + "）。")
A("")
A("改法（" + BT + "patches/patch-code-40.py" + BT + "、第二个提交的 " + BT + "patches/patch-code-40b.py" + BT + "）：")
A("")
A("- " + BT + "scripts/lib/clone-source.sh" + BT + " 多一个函数 " + BT + "clone_stderr_safe <文件>" + BT + "：不是普通文件、读不到、grep 自己出错，都返回 1；文件里有哪一行匹配 " + BT + "://[^[:space:]]*@|://[^[:space:]]*[?#]" + BT + " 返回 1；都没有返回 0。")
A("- " + BT + "ac1-walk.sh" + BT + " 和 " + BT + "scripts/demo/demo-run.sh" + BT + " 的 clone 失败那一行，从「地址不进输出就换掉报错」改成「地址不进输出，或者报错不安全，就换掉报错」。")
A("- " + BT + "ac1-lib.sh" + BT + " 取库时 " + BT + "clone_kind" + BT + "、" + BT + "clone_failed_note" + BT + "、" + BT + "clone_stderr_safe" + BT + " 三个函数都要认，取不到时的报错话也照这三个写。")
A("")
A("测试（" + BT + "patches/patch-tests-40.py" + BT + "、" + BT + "patches/patch-tests-40b.py" + BT + "；" + BT + "scripts/tests/clone_source_test.py" + BT + " 从 29 条到 39 条）：")
A("")
A("- 库：第 39 轮 K-079 留下的 git 原样报错（m28 的 " + BT + "k079/" + BT + "）里，服务器重定向那一种、片段那一种判成不安全；仓库不存在、口令不对两种判成安全（这两种报错里的地址不带令牌，git 自己把用户名和令牌去掉了）；"
  "读不到文件、传进来的是目录，判成不安全。")
A("- 走查、演示：让第一次 " + BT + "user" + BT + "（clone）不出声地失败、把那一份报错打到标准错误（测试的仪器 " + BT + "fail_with" + BT + "）——重定向那一种：输出里只有那一句、假令牌和「redirect:」都不在；仓库不存在那一种：报错照收。")
A("- 说明：K-079 那份报错的原地址自己带着令牌，是近亲；原地址不带令牌、服务器把它重定向过去之后又失败的那一种，作者没有用真 git 造过，"
  "是只读审查者（review-r40a）用真 git 2.43.0 对着两份脚本里原样的那两行补造了 301、302 两种，令牌同样不进输出（" + BT + "reviews/review-1.md" + BT + "）。")
A("")
A("红的这一遍是对着没改的代码跑的：" + red + "（按失败数计 9：6 条新测试，其中两条各带两处子测试；加 1 条改过的旧测试）。绿：" + green + "；第二个提交多的那 1 条：" + red21 + " → " + green21 + "。")
A("")
A("## 2. K-084：怎么钉的")
A("")
A(BT + "scripts/tests/product_docs_tables_test.py" + BT + " 多一条 " + BT + "test_a_broken_table_in_the_plan_or_the_release_notes_is_really_reported" + BT + "（" + BT + "patches/patch-guard-40.py" + BT + "；第二个提交的 " + BT + "patches/patch-tests-40b.py" + BT + "、" + BT + "patches/fix-guard-skip.py" + BT + "）："
  "读 PLAN 和更新说明的时候（只在读取时换，不动仓库里的文件）各塞一张坏表，" + BT + "problems_in_scope()" + BT + " 必须报出这两个文件；"
  "并且直接调真正查表的那一条测试，它必须抛 AssertionError、话里提到这两个文件。只在源代码里找字样不够（切成空列表、加 skip 都能骗过——只读审查指出的）；"
  "它被 skip 时直接调会抛 SkipTest、整条会被记成「跳过」而不是红，所以接住它判不过。")
A("变异（" + BT + "patches/mut-20.sh" + BT + "，在一份拷贝里做；每改一次先确认变异真的改进去了）：")
A("")
A(FENCE)
A(mut21)
A(FENCE)
A("")
A("## 3. 第 39 轮的尾")
A("")
A("日志提交第二个提交（" + BT + "3f4d5fab" + BT + "）的复查（review-r39c；只核那 1 条阻塞、1 条不阻塞的处置和这一笔自己新写的行；结论文件的修改时间是 04:28）：通过，阻塞 0 条、记录不阻塞 1 条——"
  "上一轮新加的自查只核文件名，不核段落里写的「m28 的」「m29 的」。处置：入库的旧脚本不改；这一轮写文档的脚本（" + BT + "patches/docs-r40a.py" + BT + " 里的 " + BT + "check_cited" + BT + "）对自己新写的段落同时核文件名和目录。"
  "PR #73 的合并提交是 " + BT + "c9c39f0e" + BT + "。")
A("")
A("## 4. 全量、清单、合并")
A("")
A(RUNS)
A("")
A("## 5. 只读审查")
A("")
A(REVIEW)
A("")
A("## 文件表")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
A("| tdd/ | " + "；".join(k.split("/")[1] + "（" + TDD[k.split("/")[1]] + "）" for k, _ in SRC if k.startswith("tdd/")) + " |")
pat = sorted(k for k in WHERE if k.startswith("patches/") and os.path.isfile(WHERE[k]))
A("| patches/ | " + "；".join(k.split("/")[1] + "（" + DESC[k.split("/")[1]] + "）" for k in pat) + " |")
A("| reviews/ | " + "；".join(k + "（" + v + "）" for k, v in REV.items()) + " |")
OUT = sorted(k for k, _ in LATER if os.path.isfile(WHERE[k]) and not k.startswith("patches/") and not k.startswith("tdd/") and not k.startswith("DIR:"))
if OUT:
    A("| " + "、".join(OUT) + "；accept/out/（每一步的输出） | pytest.txt、model-check.txt、accept/ 是 9cb10cef 那一遍（04:49 起跑）；pytest-2.txt、model-check-2.txt、verify-2.out 是 bf8fbe82 那一遍（verify-2.out 是三步版核对脚本 a、c、b 出的）；verify-3.out 是四步版（a、c、b、d）在 1bcc33eb 上出的；verify-4.out 是五步版（a、c、b、d、e）在 8420f345 上出的；guards-4.txt 是 8420f345 的干净检出上三个文档守卫的输出 |")
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里（重出这一页要 /tmp/r39-run、/tmp/r38-run 在）：")
A("")
A(FENCE)
A("# 测试（clone 失败那 10 条、文档守卫的 37 条，都收在全量里）")
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/clone_source_test.py scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py")
A("# K-084 的变异（在拷贝里做，不动检出）")
A("bash " + E + "patches/mut-20.sh . /tmp/m30-mut")
A("# 文档：从 c9c39f0e 的状态重放（六个脚本挨着跑，顺序不能换）")
A("git checkout c9c39f0e -- work/LOG.md docs/product/AI-HALLUCINATION-LOG.md docs/product/ACCEPTANCE.md docs/product/KNOWN-ISSUES.md work/p10-product-polish/PLAN.md docs-public/RELEASE-NOTES.md")
A("python3 " + E + "patches/docs-r40a.py . --write --strict-first")
A("python3 " + E + "patches/docs-r40c.py . --write --strict-first")
A("python3 " + E + "patches/docs-r40b.py . --write --strict-first     # 数从 /tmp/r39-run/postmerge40/ 和 r40-review.json 读")
A("python3 " + E + "patches/docs-r40d.py . --write --strict-first     # 数从 /tmp/r39-run/postmerge40b/ 里读")
A("python3 " + E + "patches/docs-r40e.py . --write --strict-first     # 第四个提交")
A("python3 " + E + "patches/docs-r40f.py . --write --strict-first     # 最后这一个")
A("# 或者直接跑核对：bash " + E + "patches/verify-r40.sh . /tmp/m30-verify")
A(FENCE)
A("")
text = chr(10).join(text) + chr(10)
for k in REV:
    assert BT + "reviews/" + k + BT in text or BT + "reviews/" + list(REV)[0] + BT in text, k
for rel, src in [x for x in LATER if x[0].startswith("DIR:")]:
    if os.path.isdir(src):
        for name in sorted(os.listdir(src)):
            keep = name[:-4] + ".txt" if name.endswith(".log") else name      # 仓库不收 .log（.gitignore）：改名成 .txt
            if os.path.isfile(src + "/" + name) and not os.path.exists(D + rel[4:] + "/" + keep):
                if WRITE:
                    os.makedirs(D + rel[4:], exist_ok=True)
                    shutil.copyfile(src + "/" + name, D + rel[4:] + "/" + keep)
                print(("新加  " if WRITE else "要加  ") + rel[4:] + "/" + keep)
allsrc = [x for x in SRC + LATER if os.path.isfile(x[1])]
for rel, src in allsrc:
    old = D + rel
    cur = io.open(old, encoding="utf-8").read() if os.path.exists(old) else None
    new = io.open(src, encoding="utf-8").read()
    if cur != new:
        print("换掉 " if cur is not None else "新加 ", rel)
        if WRITE:
            os.makedirs(os.path.dirname(old), exist_ok=True)
            shutil.copyfile(src, old)
import hashlib
for k, v in REV_SHA.items():
    got = hashlib.sha256(io.open(D + "reviews/" + k, "rb").read()).hexdigest()[:16]
    assert got == v, ("reviews/" + k + " 入库之后被换掉了：入库时是 " + v + "，现在是 " + got, k, v, got)
assert sorted(os.listdir(D + "reviews")) == sorted(REV), os.listdir(D + "reviews")
cur = io.open(D + "README.md", encoding="utf-8").read() if os.path.exists(D + "README.md") else None
n = sum(len(f) for _, _, f in os.walk(D))
if cur == text:
    print("这一页和重出来的一样（" + str(len(text.splitlines())) + " 行，" + str(n) + " 个文件）")
else:
    print("这一页%s（%d 行，%d 个文件）" % ("写了" if WRITE else "和重出来的不一样", len(text.splitlines()), n))
    if not WRITE:
        sys.exit(1)      # 只比对而不一致：退出码不能是 0（第 45 轮只读审查的 B9）
    io.open(D + "README.md", "w", encoding="utf-8").write(text)
