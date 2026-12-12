#!/usr/bin/env python3
"""m30（第 40 轮）的入库和这一页的 README。
/tmp/r39-run/ 下的先红后绿、变异、驱动的输出 -> tdd/；这一轮的文档脚本、变异驱动、补丁、提交说明 -> patches/；只读审查的结论和任务书 -> reviews/。
数都从输出文件和 git 里读。全量、清单、只读审查那两节从 /tmp/r39-run/m30-runs.txt、m30-review.txt 取（还没有的时候写「还没有」）。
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
       ("tdd/guard-21.txt", RUN + "tdd/guard-21.txt"),
       ("patches/patch-tests-40.py", RUN + "patch-tests-40.py"), ("patches/patch-code-40.py", RUN + "patch-code-40.py"),
       ("patches/patch-guard-40.py", RUN + "patch-guard-40.py"), ("patches/mut-20.sh", RUN + "mut-20.sh"),
       ("patches/docs-r40a.py", RUN + "docs-r40a.py"), ("patches/msg-r40a.txt", RUN + "msg-r40a.txt"), ("patches/mk30.py", RUN + "mk30.py")]
LATER = [("pytest.txt", RUN + "postmerge40/pytest.txt"), ("model-check.txt", RUN + "postmerge40/model-check.txt"),
         ("accept/summary.txt", RUN + "bot-r40-accept/summary.txt"), ("accept/run.out", RUN + "bot-r40-accept/run.out"),
         ("tdd/guard-22.txt", RUN + "tdd/guard-22.txt"), ("patches/docs-r40b.py", RUN + "docs-r40b.py"),
         ("patches/msg-r40b.txt", RUN + "msg-r40b.txt"), ("patches/r40-accept-run.sh", RUN + "r40-run/accept-run.sh"),
         ("patches/post-merge74.sh", RUN + "r40-run/post-merge74.sh")]
TDD = {"red-20.txt": "K-085 的 9 条对着没改的代码", "green-20.txt": "改完之后", "mut-20.txt": "K-084 的两个变异", "guard-21.txt": "三个文档守卫", "guard-22.txt": "收尾那一笔的三个文档守卫"}
DESC = {"patch-tests-40.py": "给 clone_source_test.py 加 K-085 的 9 条测试的补丁", "patch-code-40.py": "K-085 的改法（库、走查、演示、ac1-lib）",
        "patch-guard-40.py": "给 product_docs_tables_test.py 加 K-084 那条的补丁", "mut-20.sh": "K-084 的变异驱动（在拷贝里做）",
        "docs-r40a.py": "第一笔改文档的脚本", "docs-r40b.py": "收尾那一笔改文档的脚本", "msg-r40a.txt": "第一笔的提交说明", "msg-r40b.txt": "收尾那一笔的提交说明",
        "mk30.py": "入库和写这一页", "r40-accept-run.sh": "在分支的干净检出上跑清单的驱动", "post-merge74.sh": "合并后回测的驱动"}
REV = {"recheck-2.md": "日志提交第二个提交（3f4d5fab）的复查结论（review-r39c）", "recheck2-prompt.md": "它的任务书"}
def tail(p, n=1):
    return "".join(io.open(p, encoding="utf-8").read().rstrip(chr(10)).splitlines(True)[-n:]).strip()
red, green, mut = tail(SRC[0][1]), tail(SRC[1][1]), io.open(SRC[2][1], encoding="utf-8").read().strip()
guard = tail(SRC[3][1])
assert red.startswith("9 failed, 33 passed, 3 subtests passed"), red
assert green.startswith("38 passed, 7 subtests passed"), green
assert mut.count("1 failed") == 2 and "还原之后：1 passed" in mut, mut
assert guard.startswith("37 passed"), guard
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
  "：报错里同一串非空白字符里 :// 后面有 @（用户名或令牌）、或者有 ? 或 #（查询串、片段）的不收，改收一句；读不到报错文件也不收。"
  "干净安装实走（" + BT + "ac1-walk.sh" + BT + "）和演示（" + BT + "scripts/demo/demo-run.sh" + BT + "）两份脚本都接上。先红后绿：新加的 9 条对着没改的代码 " + red +
  "（" + BT + "tdd/red-20.txt" + BT + "），改完 " + green + "（" + BT + "tdd/green-20.txt" + BT + "）。")
A("2. **K-084 钉住。** 文档守卫多一条：读 PLAN 和更新说明的时候各塞一张坏表，查一遍必须报出来，并钉住真正查表的那一条用的就是这一份范围。"
  "两种改法在拷贝里试过，这条守卫都红（" + BT + "tdd/mut-20.txt" + BT + "）。三个文档守卫 " + guard + "（" + BT + "tdd/guard-21.txt" + BT + "）。")
A("3. **第 39 轮日志提交第二个提交（" + BT + "3f4d5fab" + BT + "）的复查通过**：阻塞 0 条、记录不阻塞 1 条（" + BT + "reviews/recheck-2.md" + BT + "、" + BT + "reviews/recheck2-prompt.md" + BT + "）。")
A("4. **全量、清单。** " + RUNS)
A("5. **只读审查。** " + REVIEW)
A("")
A("产品代码、安装器、教程没动；清单和演示的成功路径没动（只动了 clone 失败那一支）。路径段里带令牌的地址看不出来，没有防护（KNOWN-ISSUES 的 K-085 留档里写明）。")
A("")
A("## 1. K-085：怎么改的、怎么红的、怎么绿的")
A("")
A("以前挡令牌靠的是「地址长什么样」（" + BT + "clone_kind" + BT + "）：地址本身可以写的那几种，clone 失败时 git 的报错照收。没有防护的是这一种——服务器把不带令牌的地址重定向到带令牌的地址之后又失败，"
  "git 的报错里带着重定向后的地址（「redirect:」那一行；第 39 轮 K-079 实测过它的近亲，见 m28 的 " + BT + "k079/http-redirect/stderr.txt" + BT + "）。")
A("")
A("改法（" + BT + "patches/patch-code-40.py" + BT + "）：")
A("")
A("- " + BT + "scripts/lib/clone-source.sh" + BT + " 多一个函数 " + BT + "clone_stderr_safe <文件>" + BT + "：文件读不到返回 1；文件里有哪一行匹配 " + BT + "://[^[:space:]]*@|://[^[:space:]]*[?#]" + BT + " 返回 1；都没有返回 0。")
A("- " + BT + "ac1-walk.sh" + BT + " 和 " + BT + "scripts/demo/demo-run.sh" + BT + " 的 clone 失败那一行，从「地址不进输出就换掉报错」改成「地址不进输出，或者报错不安全，就换掉报错」。")
A("- " + BT + "ac1-lib.sh" + BT + " 取库时 " + BT + "clone_kind" + BT + "、" + BT + "clone_failed_note" + BT + "、" + BT + "clone_stderr_safe" + BT + " 三个函数都要认。")
A("")
A("测试（" + BT + "patches/patch-tests-40.py" + BT + "；" + BT + "scripts/tests/clone_source_test.py" + BT + " 从 29 条到 38 条）：")
A("")
A("- 库：第 39 轮 K-079 留下的 git 原样报错（m28 的 " + BT + "k079/" + BT + "）里，服务器重定向那一种、片段那一种判成不安全；仓库不存在、口令不对两种判成安全（这两种报错里的地址不带令牌，git 自己把用户名和令牌去掉了）；"
  "读不到文件判成不安全。所以「服务器重定向到带令牌的地址」在测试里是真的 git 报错，不再只是推的。")
A("- 走查、演示：让第一次 " + BT + "user" + BT + "（clone）不出声地失败、把那一份报错打到标准错误（测试的仪器 " + BT + "fail_with" + BT + "）——重定向那一种：输出里只有那一句、假令牌和「redirect:」都不在；仓库不存在那一种：报错照收。")
A("")
A("红的这一遍是对着没改的代码跑的：" + red + "。绿：" + green + "。")
A("")
A("## 2. K-084：怎么钉的")
A("")
A(BT + "scripts/tests/product_docs_tables_test.py" + BT + " 多一条 " + BT + "test_a_broken_table_in_the_plan_or_the_release_notes_is_really_reported" + BT + "（" + BT + "patches/patch-guard-40.py" + BT + "）："
  "读 PLAN 和更新说明的时候（只在读取时换，不动仓库里的文件）各塞一张坏表，" + BT + "problems_in_scope()" + BT + " 必须报出这两个文件；另外钉住真正查表的那一条用的就是 " + BT + "problems_in_scope()" + BT + "。")
A("变异（" + BT + "patches/mut-20.sh" + BT + "，在一份拷贝里做）：")
A("")
A(FENCE)
A(mut)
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
tdd = [k for k, _ in SRC if k.startswith("tdd/")] + (["tdd/guard-22.txt"] if os.path.exists(RUN + "tdd/guard-22.txt") else [])
A("| tdd/ | " + "；".join(k.split("/")[1] + "（" + TDD[k.split("/")[1]] + "）" for k in tdd) + " |")
WHERE0 = dict(SRC + LATER)
pat = sorted(k for k in WHERE0 if k.startswith("patches/") and os.path.isfile(WHERE0[k]))
A("| patches/ | " + "；".join(k.split("/")[1] + "（" + DESC[k.split("/")[1]] + "）" for k in pat) + " |")
A("| reviews/ | " + "；".join(k + "（" + v + "）" for k, v in REV.items()) + " |")
A("")
A("## 复现")
A("")
A("在这个提交的干净检出里：")
A("")
A(FENCE)
A("# 测试（clone 失败那 9 条、文档守卫的 37 条，都收在全量里）")
A("python3 -B -m pytest -q -p no:cacheprovider scripts/tests/clone_source_test.py scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py")
A("# K-084 的变异（在拷贝里做，不动检出）")
A("bash " + E + "patches/mut-20.sh . /tmp/m30-mut")
A("# 文档：从 c9c39f0e 的状态重放第一笔")
A("git checkout c9c39f0e -- work/LOG.md docs/product/AI-HALLUCINATION-LOG.md docs/product/ACCEPTANCE.md docs/product/KNOWN-ISSUES.md work/p10-product-polish/PLAN.md docs-public/RELEASE-NOTES.md")
A("python3 " + E + "patches/docs-r40a.py . --write --strict-first")
A(FENCE)
A("")
text = chr(10).join(text) + chr(10)
for k, v in REV.items():
    assert BT + "reviews/" + k + BT in text, k
allsrc = SRC + [x for x in LATER if os.path.exists(x[1])]
WHERE = dict(SRC + LATER)
pat = sorted(k for k in WHERE if k.startswith("patches/") and os.path.isfile(WHERE[k]))
for rel, src in allsrc:
    assert os.path.isfile(src), ("清单里的文件不在", rel)
    old = D + rel
    cur = io.open(old, encoding="utf-8").read() if os.path.exists(old) else None
    new = io.open(src, encoding="utf-8").read()
    if cur != new:
        print("换掉 " if cur is not None else "新加 ", rel)
        if WRITE:
            os.makedirs(os.path.dirname(old), exist_ok=True)
            shutil.copyfile(src, old)
assert sorted(os.listdir(D + "reviews")) == sorted(REV), os.listdir(D + "reviews")
cur = io.open(D + "README.md", encoding="utf-8").read() if os.path.exists(D + "README.md") else None
if cur == text:
    print("这一页和重出来的一样（" + str(len(text.splitlines())) + " 行，" + str(sum(len(f) for _, _, f in os.walk(D))) + " 个文件）")
else:
    print("这一页写了（" + str(len(text.splitlines())) + " 行，" + str(sum(len(f) for _, _, f in os.walk(D))) + " 个文件）")
    if WRITE:
        io.open(D + "README.md", "w", encoding="utf-8").write(text)
assert sorted("patches/" + x for x in os.listdir(D + "patches")) == pat, (sorted(os.listdir(D + "patches")), pat)
