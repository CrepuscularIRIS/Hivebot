被审的提交 `bf8fbe82`（PR #74 的第二个提交，上一个提交 `9cb10cef`）；检出 `/tmp/bot-wt/r40-review1` 游离在 `bf8fbe82`，工作区干净（审前、审后 `git status --porcelain` 都是 0 行）。结论只对这个提交有效。

# PR #74（第 40 轮）第二个提交的只读复查 · 第 1 份

## 结论：**不通过**

阻塞合并 2 条，记录不阻塞 4 条。

上一份的 4 条阻塞：3 条落地、1 条落了一部分；6 条不阻塞：都落地。这一个提交改的代码（`clone_stderr_safe`、K-084 的守卫、`ac1-lib.sh` 的报错话、新测试）逐项核过是对的，全量和清单的读数、收集数、幻觉日志的数、m30 的文件表和 SHA256SUMS 都对得上。阻塞的 2 条都在 ACCEPTANCE 同一格里，各是一句话的事。

下面 m30 指 `work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/`。拷贝在 `/tmp/r40-review1/copy/r40`（已挪到 bf8fbe82，跑完 `git status --porcelain` 0 行），探针 6 个，输出在 `/tmp/r40-review1/probe/`、`/tmp/r40-review1/mut/`。没动被审的检出，没动作者的 `/tmp/r39-run`、`/tmp/r38-run`（只读），没有留下进程。

## 一、上一份 10 条落没落地

| 条 | 落没落地 | 在哪、依据 |
|---|---|---|
| 阻塞 1（「新加的 9 条全红」） | 落地 | `work/LOG.md:3064`、m30 `README.md:5`、`:29`、`:61`、`work/p10-product-polish/PLAN.md:122`、H-225（`docs/product/AI-HALLUCINATION-LOG.md:253`）都改成照 red-20.txt 的失败名单写：6 条新测试（按失败数计 8）加 1 条改过的旧测试，另 3 条是绿的。和入库的 `tdd/red-20.txt`、我上一份重跑的名单一致。第一笔的提交说明改不了，说是在 PR 正文里更正——没核 |
| 阻塞 2（ACCEPTANCE 那一句） | **落了一部分** | 前半落地：`docs/product/ACCEPTANCE.md:104` 把两遍分开写了（守卫那一条引 guard-21.txt 的 37 passed，`clone_source_test.py` 的那几条引 green-21.txt 的 39 passed）。后半没落地：见下面阻塞 1 |
| 阻塞 3（PLAN 里 K-084 一行开着一行勾了） | 落地 | `work/p10-product-polish/PLAN.md:115` 现在是「- [x] K-084（…没修；第 40 轮钉住，见下面那一条）」；PLAN 里以 `- [ ] K-084` 开头的行 0 条 |
| 阻塞 4（ac1-lib.sh 的报错话） | 落地 | `work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh:47`。探针：`HIVEBOT_REPO` 指到只有 `clone_kind`、`clone_failed_note` 两个函数的库（c9c39f0e 那份），退出码 2，报错话是「…里面没有 clone_kind / clone_failed_note / clone_stderr_safe 函数…」 |
| 不阻塞 1、2、3（收不住的几种、误伤、路径段和成功时的 warning） | 落地（照实记下） | `docs/product/KNOWN-ISSUES.md:104`、`work/LOG.md:3064`、`docs-public/RELEASE-NOTES.md:3`、m30 `README.md:11`，和我上一份的实测一致 |
| 不阻塞 4（K-084 只在源代码里找字样） | 落地 | `scripts/tests/product_docs_tables_test.py:174–188` 改成直接调那一条、接住 SkipTest；变异四种都红（见第三节） |
| 不阻塞 5（「不再只是推的」） | 落地 | m30 `README.md:27`、`work/LOG.md:3064`、`PLAN.md:122`、`RELEASE-NOTES.md:4`：写明 K-079 那份是近亲，原地址不带令牌的那一种是审查者补造的 |
| 不阻塞 6（grep 出错时返回 0） | 落地 | `scripts/lib/clone-source.sh:39–42`；`scripts/tests/clone_source_test.py:591` 多 1 条；`tdd/red-21.txt`、`green-21.txt` |

## 二、阻塞合并（2 条）

1. **ACCEPTANCE 那一句的后半没改（上一份阻塞 2 的第二个小点）。** `docs/product/ACCEPTANCE.md:104`：「…第 40 轮又多 1 条（…K-084），在三个文档守卫里跑过（37 passed，…）；`clone_source_test.py` 多的那几条是在它自己那一遍里跑过的（39 passed，…）；这些之后在 `ed3b560e` 上跟着全量整遍跑过，见本格开头」。
   - 「这些之后在 `ed3b560e` 上…」说的是第 39 轮多的 2 条。它现在还跟在第 40 轮的两句后面，照着读，第 40 轮多的 11 条也成了「在 ed3b560e 上整遍跑过」：它们是后来才有的；整遍跑过的是 `9cb10cef`（469 条），第 470 条还没有整遍跑过。
   - 改法：把这半句挪到第 39 轮「只跑过三个文档守卫」那一句后面，或者写明「第 39 轮多的 2 条之后在 ed3b560e 上…」。
   - 连带着，「都在第二个提交里改掉／处置」对第 2 条只对了一半：m30 `README.md:9`、`:55`，`docs-public/RELEASE-NOTES.md:8`，`work/p10-product-polish/PLAN.md:125`。`PLAN.md:125`「第 40 轮的收尾」已经打了勾，复查没过，这个勾等改完再打。

2. **「相对 c9c39f0e 只多了判据脚本 clone 失败那一支、测试和文档」漏了证据。** `docs/product/ACCEPTANCE.md:104`，说 `9cb10cef` 的那一处。
   - 证据：`git diff --name-only c9c39f0e 9cb10cef` 是 31 个文件——`scripts/` 4 个、文档 6 个、证据 21 个（m1 3、m29 3、m30 15；m1 里有 2 个是证据页里的判据脚本）。除了这 2 个脚本，还有 19 个证据文件不在「只多了」的名单里。
   - 同一格挨着的两处都把证据单列（「只多了证据、文档和文档守卫的测试」「只多了证据和文档」）。改法：补上「和证据」。

## 三、记录不阻塞（4 条）

1. **「从 clone 到 SuperAgent 就绪 87.88 秒」差 0.01 秒。** `work/LOG.md:3070`、m30 `README.md:8`、`:51`。证据：`accept/out/11-clean-install-walk.txt` 里走查自己的一行是「TIMES … 从 clone 到 SuperAgent 就绪合计=87.87 秒」；87.88 是下一行 RESULT 的 T+（`patches/docs-r40b.py:166` 取的是 RESULT 行）。写成「合计 87.87 秒」或者「RESULT 行 T+87.88 秒」都行。

2. **「新加的 10 条用的是第 39 轮 K-079…原样报错」说满了。** `docs-public/RELEASE-NOTES.md:4`。10 条里 7 条用 K-079 的报错（`clone_source_test.py:555–558` 的四个文件）；3 条不用：`:586`（读不到文件）、`:591`（目录）、`:597`（两份脚本里字样的条数）。同一句第一笔就有（那时没有「10 条」两个字），我上一份没有单列。

3. **转述我那份结论时两处走样。** (a) m30 `README.md:9`、`:55` 和 `RELEASE-NOTES.md:8`「阻塞的 4 条都是文档里和事实对不上的话」，H-225「第一笔的文档里有四处」：第 4 条在 `ac1-lib.sh:47` 的报错话里，是脚本。(b) H-225 的（1）写「work/LOG.md、m30 的 README 和提交说明写「新加的 9 条对着没改的代码全红」」：字面写「全红」的只有 `work/LOG.md`；第一笔的 README `:5` 是「…9 failed, 33 passed…」，提交说明是「…9 failed」。

4. **两处小地方。** (a) `work/LOG.md:3070`「收尾时 结束时：」重复了一个词（`patches/docs-r40b.py:181` 是「收尾时 」接输出里的「结束时：」）。(b) `patches/docs-r40b.py:3` 的说明「先跑 docs-r40a.py（第一笔），再跑这一个」没提 docs-r40c.py；README `:75` 和 `docs-r40c.py:3` 写的是 a→c→b、顺序不能换。

## 四、核过没问题的

- **`clone_stderr_safe`（`scripts/lib/clone-source.sh:39–42`）**：11 种输入的返回值都对——普通文件没有匹配、空文件、指向普通文件的符号链接返回 0；带 `@`、`?`、`#` 返回 1；不存在的文件、目录、没有读权限的普通文件、grep 退出码 2、grep 退出码 130 都返回 1（`probe/p4-lib.sh`）。两份脚本里调用它的那一行没动；成功那一支之后 `$?=0`、文件不变。
- **新增那条测试对着 9cb10cef 的库是红的**：拷贝里把库退回 9cb10cef，`1 failed, 38 passed, 7 subtests passed in 2.59s`，失败的正是 `test_a_directory_is_not_safe_either`（`tdd/red-21.txt`：`1 failed, 38 passed, 7 subtests passed in 3.88s`）。改完 `39 passed, 7 subtests passed in 2.53s`（`green-21.txt`：3.16s）。
- **K-084 的守卫**：作者的四个变异在拷贝里重跑（`mut-20.sh`）——基线 1 passed，四个各 1 failed，还原 1 passed，和 `tdd/mut-21.txt` 相同。我另试两种——那一条自己把 AssertionError 吞掉、正文里自己 `skipTest`——也都红（`probe/mut-extra2.sh`）。三个文档守卫 `37 passed in 1.85s`。`import inspect` 删干净了（文件里没有别处用）。
- **文档重放**：六个文档退回 c9c39f0e，a→c→b 各带 `--strict-first --write`：已改 9、新加 4、已有 0；12、1、0；5、2、0，六个文档和提交里的逐字节相同。再干跑 c、b 全是「已有」（13 个、9 个）。a 单独在最终状态上干跑会断言失败（版本行已被 c 接着改过）；提交说明只对 c、b 说了「再干跑全是已有」，属实。
- **m30**：文件表和目录对得上（tdd/ 7、patches/ 15、reviews/ 4、输出 21，加 README、SHA256SUMS 共 49 个）。`tdd/` 七份的尾行和 README 引的数一致。`SHA256SUMS` 列 48 个、目录里 48 个，`sha256sum -c` rc=0。`mk30.py` 不带 `--write`：「这一页和重出来的一样（81 行，49 个文件）」——直接干跑、把输入暂存后重出，两遍都是。41 个带 SHA256SUMS 的证据目录都是 rc=0。
- **全量、清单的读数**：`pytest.txt` 469 passed, 11 subtests passed in 217.95s (0:03:37)，rc=0；`model-check.txt` pass=15 fail=0；`accept/summary.txt` 一致 14 步、不一致 0 步，第 11、12 步克隆到的提交都是 `9cb10cef`，第 7 步 43 秒，第 11 步脚本计时 92 秒，第 12 步 T+179.5s，结束时 app=0 engines=0 Xvfb :96=0；`accept/run.out` 04:52:39 起、05:13:41 收、rc=0；`accept/driver.out` 04:49:00 起跑。`work/LOG.md:3070`、README `:8`、`RELEASE-NOTES.md:5` 引的数都一样（87.88 那一处见不阻塞 1）。
- **数**：收集 `470 tests collected`；`clone_source_test.py` 39、`product_docs_tables_test.py` 16、`evidence_checksums_test.py` 5、`newcomer_docs_test.py` 16；ACCEPTANCE 那一行点名的 22 个文件的条数都对；459 + 11 = 470。幻觉日志主表 225 行、H-01 到 H-225 连续；分类 36、27、77、78、7 合计 225，逐类和主表相同；版本行多了「第 40 轮只读审查之后四条」。K-084、K-085 还在 KNOWN-ISSUES 第三节（`:103`、`:104`）。ACCEPTANCE §4 加的 m30 那一行（`:157`）三个文档守卫核过。
- **其余**：`reviews/review-1.md` 和我那份逐字节相同；`work/LOG.md:3072` 写「结论文件的修改时间是 05:13」，我那份是 05:13:44。`work/LOG.md:3072` 转述我的 4 条、6 条和没核的，和原文件一致。`patches/msg-r40b.txt` 和提交说明相同。`patch-code-40b.py`、`patch-tests-40b.py`、`fix-guard-skip.py` 和提交里的代码对得上。
- **凭证**：这一个提交新加的行里像令牌的串 0 处命中；`accept-run.sh` 把 key 读进变量，只经环境变量传给清单。

## 五、没核的

- bf8fbe82 自己的全量、清单、演示、20 单元（按规矩没跑；入库的那一遍是 `9cb10cef` 上的）。
- PR #74 的正文（第一笔提交说明的更正、第二个提交的全量）。
- 换个顺序（a→b→c）重放会不会失败：只照 README 的 a→c→b 跑了。
- `accept/out/` 里 14 步各自的判据对不对：只核了汇总里的数和第 11、12 步的头尾。
