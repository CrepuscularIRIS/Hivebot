# m30 · clone 失败时 git 报错里的令牌（K-085，第 40 轮修掉）；PLAN 和更新说明真的被查（K-084，第 40 轮钉住）；第 39 轮日志提交的复查

一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：

1. **K-085 修掉。** 判据脚本 clone 失败时，git 的报错先过 `scripts/lib/clone-source.sh` 新加的 `clone_stderr_safe`：报错里同一串非空白字符里 :// 后面有 @（用户名或令牌）、或者有 ? 或 #（查询串、片段）的不收，改收一句；不是普通文件、读不到、grep 自己出错也不收。干净安装实走（`ac1-walk.sh`）和演示（`scripts/demo/demo-run.sh`）两份脚本都接上。先红后绿：第一笔对着没改的代码 9 failed, 33 passed, 3 subtests passed in 2.53s（红的是 6 条新测试加 1 条改过的旧测试，另 3 条新测试本来就是绿的；`tdd/red-20.txt`），改完 38 passed, 7 subtests passed in 2.36s（`tdd/green-20.txt`）；第二个提交又多 1 条（目录也不安全），1 failed, 38 passed, 7 subtests passed in 3.88s（`tdd/red-21.txt`）→ 39 passed, 7 subtests passed in 3.16s（`tdd/green-21.txt`）。
2. **K-084 钉住。** 文档守卫多一条：读 PLAN 和更新说明的时候各塞一张坏表，查一遍必须报出来，并且直接调真正查表的那一条、它必须抛 AssertionError（它被 skip 也判不过）。四种改法在拷贝里试过，这条守卫都红（`tdd/mut-21.txt`；第一笔只有前两种，`tdd/mut-20.txt`）。三个文档守卫 37 passed in 1.80s（`tdd/guard-21.txt`）。
3. **第 39 轮日志提交第二个提交（`3f4d5fab`）的复查通过**：阻塞 0 条、记录不阻塞 1 条（`reviews/recheck-2.md`、`reviews/recheck2-prompt.md`）。
4. **全量、清单。** 在 `9cb10cef`（第一笔）的干净检出上，04:49 起跑：全量 469 passed, 11 subtests passed in 217.95s (0:03:37)（退出码 0；`pytest.txt`）；model_check pass=15 fail=0（`model-check.txt`）；入库的验收清单 14 步和期望一致、0 步不一致，accept 退出码 0，05:13 收（`accept/summary.txt`、`accept/run.out`、每一步的输出在 `accept/out/`）；第 11、12 步 clone 的是这个检出，克隆到的提交都是 `9cb10cef`；干净安装实走从 clone 到 SuperAgent 就绪 87.88 秒，演示 1 遍 179.5 秒；收尾时 app=0 engines=0 Xvfb=0。这一遍 clone 都是成功的，走的是成功那一支；失败那一支的证据在 `tdd/`。第二个提交（只读审查的处置）之后清单没有重跑——它改的只有报错话、clone_stderr_safe 在 grep 出错那一支、测试和文档；全量的结果记在 PR #74 正文里。
5. **只读审查。** 第一笔（`9cb10cef`）：review-r40a，不通过——阻塞合并 4 条、记录不阻塞 6 条（`reviews/review-1.md`、`reviews/review40-1-prompt.md`）。改法本身它用真 git 核过是对的：对着两份脚本里原样的那两行，本机起 HTTP 服务器做 301、302 到带令牌的地址之后失败，令牌不进输出；仓库不存在、口令不对的报错照收。阻塞的 4 条都是文档里和事实对不上的话（「9 条全红」、那 9 条「在三个文档守卫里跑过」、PLAN 里 K-084 一行开着一行勾了、ac1-lib.sh 的报错话没改），都在第二个提交里改掉。不阻塞的 6 条：收不住的几种写进 KNOWN-ISSUES 的 K-085 留档；K-084 的守卫改成直接调那一条测试（接住 SkipTest），变异加到四种；clone_stderr_safe 在 grep 出错时也返回 1（多 1 条测试）。它没核的：全量、清单、演示、20 单元；git 2.43.0 以外的版本、HTTPS、SSH、dumb HTTP。第二个提交的复查记在 PR #74 正文里。

产品代码、安装器、教程没动；清单和演示的成功路径没动（只动了 clone 失败那一支）。规则只看报错里地址的样子，收不住的几种见 KNOWN-ISSUES 的 K-085 留档（路径段里带令牌的地址；服务器在报错正文里回显令牌；报错里只要有一处像带令牌的地址，整段报错都不收）。

## 1. K-085：怎么改的、怎么红的、怎么绿的

以前挡令牌靠的是「地址长什么样」（`clone_kind`）：地址本身可以写的那几种，clone 失败时 git 的报错照收。没有防护的是这一种——服务器把不带令牌的地址重定向到带令牌的地址之后又失败，git 的报错里带着重定向后的地址（「redirect:」那一行；第 39 轮 K-079 实测过它的近亲，见 m28 的 `k079/http-redirect/stderr.txt`）。

改法（`patches/patch-code-40.py`、第二个提交的 `patches/patch-code-40b.py`）：

- `scripts/lib/clone-source.sh` 多一个函数 `clone_stderr_safe <文件>`：不是普通文件、读不到、grep 自己出错，都返回 1；文件里有哪一行匹配 `://[^[:space:]]*@|://[^[:space:]]*[?#]` 返回 1；都没有返回 0。
- `ac1-walk.sh` 和 `scripts/demo/demo-run.sh` 的 clone 失败那一行，从「地址不进输出就换掉报错」改成「地址不进输出，或者报错不安全，就换掉报错」。
- `ac1-lib.sh` 取库时 `clone_kind`、`clone_failed_note`、`clone_stderr_safe` 三个函数都要认，取不到时的报错话也照这三个写。

测试（`patches/patch-tests-40.py`、`patches/patch-tests-40b.py`；`scripts/tests/clone_source_test.py` 从 29 条到 39 条）：

- 库：第 39 轮 K-079 留下的 git 原样报错（m28 的 `k079/`）里，服务器重定向那一种、片段那一种判成不安全；仓库不存在、口令不对两种判成安全（这两种报错里的地址不带令牌，git 自己把用户名和令牌去掉了）；读不到文件、传进来的是目录，判成不安全。
- 走查、演示：让第一次 `user`（clone）不出声地失败、把那一份报错打到标准错误（测试的仪器 `fail_with`）——重定向那一种：输出里只有那一句、假令牌和「redirect:」都不在；仓库不存在那一种：报错照收。
- 说明：K-079 那份报错的原地址自己带着令牌，是近亲；原地址不带令牌、服务器把它重定向过去之后又失败的那一种，作者没有用真 git 造过，是只读审查者（review-r40a）用真 git 2.43.0 对着两份脚本里原样的那两行补造了 301、302 两种，令牌同样不进输出（`reviews/review-1.md`）。

红的这一遍是对着没改的代码跑的：9 failed, 33 passed, 3 subtests passed in 2.53s（按失败数计 9：6 条新测试，其中两条各带两处子测试；加 1 条改过的旧测试）。绿：38 passed, 7 subtests passed in 2.36s；第二个提交多的那 1 条：1 failed, 38 passed, 7 subtests passed in 3.88s → 39 passed, 7 subtests passed in 3.16s。

## 2. K-084：怎么钉的

`scripts/tests/product_docs_tables_test.py` 多一条 `test_a_broken_table_in_the_plan_or_the_release_notes_is_really_reported`（`patches/patch-guard-40.py`；第二个提交的 `patches/patch-tests-40b.py`、`patches/fix-guard-skip.py`）：读 PLAN 和更新说明的时候（只在读取时换，不动仓库里的文件）各塞一张坏表，`problems_in_scope()` 必须报出这两个文件；并且直接调真正查表的那一条测试，它必须抛 AssertionError、话里提到这两个文件。只在源代码里找字样不够（切成空列表、加 skip 都能骗过——只读审查指出的）；它被 skip 时直接调会抛 SkipTest、整条会被记成「跳过」而不是红，所以接住它判不过。
变异（`patches/mut-20.sh`，在一份拷贝里做；每改一次先确认变异真的改进去了）：

```
基线：1 passed in 0.03s
变异 1（真正查表的那一条只查 docs/product）：1 failed in 0.04s
变异 2（problems() 对这两个文件不读表）：1 failed in 0.03s
变异 3（那一条把查出来的问题切成空列表）：1 failed in 0.05s
变异 4（给那一条加 skip）：1 failed in 0.05s
还原之后：1 passed in 0.03s
```

## 3. 第 39 轮的尾

日志提交第二个提交（`3f4d5fab`）的复查（review-r39c；只核那 1 条阻塞、1 条不阻塞的处置和这一笔自己新写的行；结论文件的修改时间是 04:28）：通过，阻塞 0 条、记录不阻塞 1 条——上一轮新加的自查只核文件名，不核段落里写的「m28 的」「m29 的」。处置：入库的旧脚本不改；这一轮写文档的脚本（`patches/docs-r40a.py` 里的 `check_cited`）对自己新写的段落同时核文件名和目录。PR #73 的合并提交是 `c9c39f0e`。

## 4. 全量、清单、合并

在 `9cb10cef`（第一笔）的干净检出上，04:49 起跑：全量 469 passed, 11 subtests passed in 217.95s (0:03:37)（退出码 0；`pytest.txt`）；model_check pass=15 fail=0（`model-check.txt`）；入库的验收清单 14 步和期望一致、0 步不一致，accept 退出码 0，05:13 收（`accept/summary.txt`、`accept/run.out`、每一步的输出在 `accept/out/`）；第 11、12 步 clone 的是这个检出，克隆到的提交都是 `9cb10cef`；干净安装实走从 clone 到 SuperAgent 就绪 87.88 秒，演示 1 遍 179.5 秒；收尾时 app=0 engines=0 Xvfb=0。这一遍 clone 都是成功的，走的是成功那一支；失败那一支的证据在 `tdd/`。第二个提交（只读审查的处置）之后清单没有重跑——它改的只有报错话、clone_stderr_safe 在 grep 出错那一支、测试和文档；全量的结果记在 PR #74 正文里。

## 5. 只读审查

第一笔（`9cb10cef`）：review-r40a，不通过——阻塞合并 4 条、记录不阻塞 6 条（`reviews/review-1.md`、`reviews/review40-1-prompt.md`）。改法本身它用真 git 核过是对的：对着两份脚本里原样的那两行，本机起 HTTP 服务器做 301、302 到带令牌的地址之后失败，令牌不进输出；仓库不存在、口令不对的报错照收。阻塞的 4 条都是文档里和事实对不上的话（「9 条全红」、那 9 条「在三个文档守卫里跑过」、PLAN 里 K-084 一行开着一行勾了、ac1-lib.sh 的报错话没改），都在第二个提交里改掉。不阻塞的 6 条：收不住的几种写进 KNOWN-ISSUES 的 K-085 留档；K-084 的守卫改成直接调那一条测试（接住 SkipTest），变异加到四种；clone_stderr_safe 在 grep 出错时也返回 1（多 1 条测试）。它没核的：全量、清单、演示、20 单元；git 2.43.0 以外的版本、HTTPS、SSH、dumb HTTP。第二个提交的复查记在 PR #74 正文里。

## 文件表

| 文件 | 是什么 |
|---|---|
| tdd/ | red-20.txt（K-085 第一笔加的 9 条，对着没改的代码）；green-20.txt（第一笔改完）；mut-20.txt（K-084 第一笔的两个变异）；guard-21.txt（三个文档守卫）；red-21.txt（第二个提交多的那 1 条（目录也不安全），对着没改的代码）；green-21.txt（第二个提交改完）；mut-21.txt（K-084 的四个变异） |
| patches/ | accept-run.sh（在干净的检出上跑入库的验收清单的驱动）；docs-r40a.py（第一笔改文档的脚本）；docs-r40b.py（第二个提交里记全量、清单、只读审查的文档脚本）；docs-r40c.py（第二个提交里处置只读审查的文档脚本）；fix-guard-skip.py（第二个提交：守卫接住 SkipTest（做变异的时候查出 skip 会被记成「跳过」））；mk30.py（入库和写这一页）；msg-r40a.txt（第一笔的提交说明）；msg-r40b.txt（第二个提交的提交说明）；mut-20.sh（K-084 的变异驱动（在拷贝里做，四个变异））；patch-code-40.py（K-085 的改法（库、走查、演示、ac1-lib））；patch-code-40b.py（第二个提交：clone_stderr_safe 在 grep 出错时也算不安全；ac1-lib.sh 的报错话）；patch-guard-40.py（给 product_docs_tables_test.py 加 K-084 那条的补丁）；patch-tests-40.py（给 clone_source_test.py 加 K-085 的 9 条测试的补丁）；patch-tests-40b.py（第二个提交：多 1 条测试、守卫改成直接调那一条）；run-all.sh（全量、model_check、清单一起跑的驱动） |
| reviews/ | recheck-2.md（日志提交第二个提交（3f4d5fab）的复查结论（review-r39c））；recheck2-prompt.md（它的任务书）；review-1.md（第 40 轮第一笔（9cb10cef）的只读审查结论（review-r40a））；review40-1-prompt.md（它的任务书） |
| accept/accept.driver、accept/driver.out、accept/run.out、accept/summary.txt、model-check.txt、pytest.txt；accept/out/（每一步的输出） | 全量、model_check、入库的验收清单的输出（在 9cb10cef 的干净检出上，04:49 起跑） |

## 复现

在这个提交的干净检出里：

```
# 测试（clone 失败那 10 条、文档守卫的 37 条，都收在全量里）
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/clone_source_test.py scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py
# K-084 的变异（在拷贝里做，不动检出）
bash work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/mut-20.sh . /tmp/m30-mut
# 文档：从 c9c39f0e 的状态重放（三个脚本挨着跑，顺序不能换）
git checkout c9c39f0e -- work/LOG.md docs/product/AI-HALLUCINATION-LOG.md docs/product/ACCEPTANCE.md docs/product/KNOWN-ISSUES.md work/p10-product-polish/PLAN.md docs-public/RELEASE-NOTES.md
python3 work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/docs-r40a.py . --write --strict-first
python3 work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/docs-r40c.py . --write --strict-first
python3 work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/docs-r40b.py . --write --strict-first     # 数从 /tmp/r39-run/postmerge40/ 和 r40-review.json 读
```

