# m30 · clone 失败时 git 报错里的令牌（K-085，第 40 轮修掉）；PLAN 和更新说明真的被查（K-084，第 40 轮钉住）；第 39 轮日志提交的复查

一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：

1. **K-085 修掉。** 判据脚本 clone 失败时，git 的报错先过 `scripts/lib/clone-source.sh` 新加的 `clone_stderr_safe`：报错里同一串非空白字符里 :// 后面有 @（用户名或令牌）、或者有 ? 或 #（查询串、片段）的不收，改收一句；读不到报错文件也不收。干净安装实走（`ac1-walk.sh`）和演示（`scripts/demo/demo-run.sh`）两份脚本都接上。先红后绿：新加的 9 条对着没改的代码 9 failed, 33 passed, 3 subtests passed in 2.53s（`tdd/red-20.txt`），改完 38 passed, 7 subtests passed in 2.36s（`tdd/green-20.txt`）。
2. **K-084 钉住。** 文档守卫多一条：读 PLAN 和更新说明的时候各塞一张坏表，查一遍必须报出来，并钉住真正查表的那一条用的就是这一份范围。两种改法在拷贝里试过，这条守卫都红（`tdd/mut-20.txt`）。三个文档守卫 37 passed in 1.80s（`tdd/guard-21.txt`）。
3. **第 39 轮日志提交第二个提交（`3f4d5fab`）的复查通过**：阻塞 0 条、记录不阻塞 1 条（`reviews/recheck-2.md`、`reviews/recheck2-prompt.md`）。
4. **全量、清单。** 全量、清单还没有跑；跑过之后的结果补在下一笔。
5. **只读审查。** 还没有请。

产品代码、安装器、教程没动；清单和演示的成功路径没动（只动了 clone 失败那一支）。路径段里带令牌的地址看不出来，没有防护（KNOWN-ISSUES 的 K-085 留档里写明）。

## 1. K-085：怎么改的、怎么红的、怎么绿的

以前挡令牌靠的是「地址长什么样」（`clone_kind`）：地址本身可以写的那几种，clone 失败时 git 的报错照收。没有防护的是这一种——服务器把不带令牌的地址重定向到带令牌的地址之后又失败，git 的报错里带着重定向后的地址（「redirect:」那一行；第 39 轮 K-079 实测过它的近亲，见 m28 的 `k079/http-redirect/stderr.txt`）。

改法（`patches/patch-code-40.py`）：

- `scripts/lib/clone-source.sh` 多一个函数 `clone_stderr_safe <文件>`：文件读不到返回 1；文件里有哪一行匹配 `://[^[:space:]]*@|://[^[:space:]]*[?#]` 返回 1；都没有返回 0。
- `ac1-walk.sh` 和 `scripts/demo/demo-run.sh` 的 clone 失败那一行，从「地址不进输出就换掉报错」改成「地址不进输出，或者报错不安全，就换掉报错」。
- `ac1-lib.sh` 取库时 `clone_kind`、`clone_failed_note`、`clone_stderr_safe` 三个函数都要认。

测试（`patches/patch-tests-40.py`；`scripts/tests/clone_source_test.py` 从 29 条到 38 条）：

- 库：第 39 轮 K-079 留下的 git 原样报错（m28 的 `k079/`）里，服务器重定向那一种、片段那一种判成不安全；仓库不存在、口令不对两种判成安全（这两种报错里的地址不带令牌，git 自己把用户名和令牌去掉了）；读不到文件判成不安全。所以「服务器重定向到带令牌的地址」在测试里是真的 git 报错，不再只是推的。
- 走查、演示：让第一次 `user`（clone）不出声地失败、把那一份报错打到标准错误（测试的仪器 `fail_with`）——重定向那一种：输出里只有那一句、假令牌和「redirect:」都不在；仓库不存在那一种：报错照收。

红的这一遍是对着没改的代码跑的：9 failed, 33 passed, 3 subtests passed in 2.53s。绿：38 passed, 7 subtests passed in 2.36s。

## 2. K-084：怎么钉的

`scripts/tests/product_docs_tables_test.py` 多一条 `test_a_broken_table_in_the_plan_or_the_release_notes_is_really_reported`（`patches/patch-guard-40.py`）：读 PLAN 和更新说明的时候（只在读取时换，不动仓库里的文件）各塞一张坏表，`problems_in_scope()` 必须报出这两个文件；另外钉住真正查表的那一条用的就是 `problems_in_scope()`。
变异（`patches/mut-20.sh`，在一份拷贝里做）：

```
基线：1 passed in 0.02s
变异 1（真正查表的那一条只查 docs/product）：1 failed in 0.03s
变异 2（problems() 对这两个文件不读表）：1 failed in 0.03s
还原之后：1 passed in 0.02s
```

## 3. 第 39 轮的尾

日志提交第二个提交（`3f4d5fab`）的复查（review-r39c；只核那 1 条阻塞、1 条不阻塞的处置和这一笔自己新写的行；结论文件的修改时间是 04:28）：通过，阻塞 0 条、记录不阻塞 1 条——上一轮新加的自查只核文件名，不核段落里写的「m28 的」「m29 的」。处置：入库的旧脚本不改；这一轮写文档的脚本（`patches/docs-r40a.py` 里的 `check_cited`）对自己新写的段落同时核文件名和目录。PR #73 的合并提交是 `c9c39f0e`。

## 4. 全量、清单、合并

全量、清单还没有跑；跑过之后的结果补在下一笔。

## 5. 只读审查

还没有请。

## 文件表

| 文件 | 是什么 |
|---|---|
| tdd/ | red-20.txt（K-085 的 9 条对着没改的代码）；green-20.txt（改完之后）；mut-20.txt（K-084 的两个变异）；guard-21.txt（三个文档守卫） |
| patches/ | docs-r40a.py（第一笔改文档的脚本）；mk30.py（入库和写这一页）；msg-r40a.txt（第一笔的提交说明）；mut-20.sh（K-084 的变异驱动（在拷贝里做））；patch-code-40.py（K-085 的改法（库、走查、演示、ac1-lib））；patch-guard-40.py（给 product_docs_tables_test.py 加 K-084 那条的补丁）；patch-tests-40.py（给 clone_source_test.py 加 K-085 的 9 条测试的补丁） |
| reviews/ | recheck-2.md（日志提交第二个提交（3f4d5fab）的复查结论（review-r39c））；recheck2-prompt.md（它的任务书） |

## 复现

在这个提交的干净检出里：

```
# 测试（clone 失败那 9 条、文档守卫的 37 条，都收在全量里）
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/clone_source_test.py scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py
# K-084 的变异（在拷贝里做，不动检出）
bash work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/mut-20.sh . /tmp/m30-mut
# 文档：从 c9c39f0e 的状态重放第一笔
git checkout c9c39f0e -- work/LOG.md docs/product/AI-HALLUCINATION-LOG.md docs/product/ACCEPTANCE.md docs/product/KNOWN-ISSUES.md work/p10-product-polish/PLAN.md docs-public/RELEASE-NOTES.md
python3 work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/docs-r40a.py . --write --strict-first
```

