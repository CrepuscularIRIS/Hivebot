# m38 · PR #80（第 45 轮阶段收尾）的合并记录和合并后的回测

一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：

1. **PR #80 合并。** 合并提交 `7ef6e23e`（gh 记的 mergedAt 是 2026-12-13T01:47:26Z，就是当地的 20:47:26；父提交 `f86ad56a`（主线，PR #79 的合并提交）和 `8ddf36e5`（PR #80 的头）；树和 `8ddf36e5` 的相同；`merge.txt`）。合并那一下只留下退出码那一行（`pr-merge.txt`；gh 自己的输出没有留）。PR 一共三个提交（`8ddf36e5`、`0a080610`、`ba8a23b7`），相对 `f86ad56a` 改了 108 个文件：证据目录里 97 个，六个文档 6 个，`work/` 下四份 4 个（交接、阶段报告、`LEARNINGS.md`、`T28b.md` 的回执），测试 1 个（`scripts/tests/evidence_readme_sources_test.py`）。
2. **合并后回测（在 `7ef6e23e` 的干净检出上，`20:47:56` 起跑、`20:51:49` 收）。** 全量 `483 passed, 11 subtests passed in 218.65s (0:03:38)`，rc=0（`pytest.txt`）；model_check `pass=15 fail=0`（`model-check.txt`）；四个文档守卫 `42 passed in 2.43s`（`doc-guards.txt`）；m37 入库的核对脚本 `verify-r45.sh` PASS（`verify.txt`）；48 个带清单的证据目录 `sha256sum -c` 都是 rc=0（`sums.txt`）；`POST-MERGE RESULT: PASS`（`driver.out`）。合并提交的树和 `8ddf36e5` 的相同，所以这些数也就是 `8ddf36e5` 的数。
3. **入库的验收清单没有重跑。** 相对 `f86ad56a` 的改动只有上面那四类（第 3 节），验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些；清单在 `4eedec91` 上跑过两遍，都是 14 步一致（m35）。

产品代码、安装器、教程、判据脚本都没动，`scripts/`、`app/` 里只多了一条文档守卫的测试。这一页是第 45 轮收尾那一笔（PR #81）的证据：PR #80 自己的内容（证据页 m37、整段只读审查 review46-1、复查 review46-2 和它们的处置）见 `work/p10-product-polish/evidence/m37-stage-close-2026-12-12/README.md`；第三次复查（review46-3）和它四条残留的处置在第 4 节。读数都是脚本（`patches/mk38.py`）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。

## 1. 合并

合并提交 `7ef6e23e`（gh 记的 mergedAt 是 2026-12-13T01:47:26Z，就是当地的 20:47:26）；父提交是 `f86ad56a`（主线，PR #79 的合并提交）和 `8ddf36e5`（PR #80 的头）；合并提交的树和 `8ddf36e5` 的相同——主线在 PR #79 合并之后没有别的改动。合并记录全文（提交、父提交、树、git log、gh 的那一份 json）在 `merge.txt`。合并之前：最后一个提交 `8ddf36e5` 的整遍通过（2b 节），第三次复查通过（第 4 节）。

## 2. 合并后回测（都在合并提交的干净检出上）

游离检出在 `7ef6e23e` 上，跑之前 `git status --porcelain` 为空；驱动是 `patches/post-merge-80.sh`（作者的输出在 `driver.out`）。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。

| 项 | 结果 | 起跑时刻，负载（1、5、15 分钟） | 原件 |
|---|---|---|---|
| 全量 pytest（`scripts/tests`） | `483 passed, 11 subtests passed in 218.65s (0:03:38)`，rc=0 | `20:47:56`，`7.38 8.57 8.34` | `pytest.txt` |
| model_check | `pass=15 fail=0`，rc=0 | `20:51:35` | `model-check.txt` |
| 四个文档守卫 | `42 passed in 2.43s`，rc=0 | `20:51:36` | `doc-guards.txt` |
| 入库的核对脚本 `m37/patches/verify-r45.sh` | PASS：docs-r45b.py「已改 24、新加 3、已有 0」、再干跑「干跑 6 个文件；已改 0、新加 0、已有 27」；docs-r45c.py「已改 22、新加 2、已有 0」、再干跑「干跑 9 个文件；已改 0、新加 0、已有 24」；六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同；m37 重出一样（188 行，71 个文件）；守卫 5 passed；`k086-regen.sh` PASS | `20:51:39` | `verify.txt`、`verify/verify.out` |
| 带清单的证据目录 | 48 个 `sha256sum -c` 都是 rc=0（PR #80 合并之后一共 48 个；这一页入库之后 49 个） | — | `sums.txt` |

收尾时检出干净（`git status --porcelain` 为空），负载 `8.09 8.31 8.29`，`20:51:49`（`driver.out`）。合并提交的树和 `8ddf36e5` 的相同，所以这些数也就是 `8ddf36e5` 的数。驱动开头自己算的三行（`driver.out` 的头三行）：`scripts/ app/ 相对 f86ad56a 的改动：[ 1 file changed, 249 insertions(+)]`；`scripts/、app/ 里相对 f86ad56a 改了的文件：[scripts/tests/evidence_readme_sources_test.py ]`；`相对 f86ad56a 改了的文件里，不在证据目录、六个文档、那一条测试、这一笔的三份工作文件（LEARNINGS、交接、阶段报告）和 T28b 的回执里的个数：0（0 就是清单不用重跑的依据）`。

### 2b. 最后一个提交合并之前的整遍（`8ddf36e5` 的干净检出上）

PR #80 的第三个提交 `8ddf36e5` 推上去之后、请第三次复查的同时跑的（驱动 `patches/pre-merge-80c.sh`；这一份只读，不在这一页重跑）：全量 `483 passed, 11 subtests passed in 219.42s (0:03:39)`（`20:39:04` 起跑，`8.14 8.01 7.92`）；model_check `pass=15 fail=0`；四个文档守卫 `42 passed in 2.85s`；`verify-r45.sh` PASS；48 个目录的清单 rc=0；相对 `0a080610` 的改动里 `scripts/`、`app/` 只有那一条测试，不在证据目录、六个文档、那一条测试、三份工作文件和 T28b 的回执里的改动数 0；`20:39:04` 起跑、`20:42:59` 收（负载 `9.31 8.59 8.15`）。原件在 `premerge/`（`premerge/driver.out`、`premerge/pytest.txt`、`premerge/model-check.txt`、`premerge/doc-guards.txt`、`premerge/verify.txt`、`premerge/sums.txt`）。合并提交的树和 `8ddf36e5` 相同，这一遍的读数和第 2 节是同一个树上的两遍。原件的抬头（`premerge/pytest.txt` 第 1 行和驱动里对应的那一行）把 `8ddf36e5` 写成「PR #80 的第二个提交」——那一份驱动是照第二个提交那一遍改的，抬头没有跟着改；实际是第三个提交（第四次核对 review46-4 指出）。原件不改。

## 3. 验收清单没有重跑的依据

相对 `f86ad56a` 的全部改动只有四类：证据目录 97 个文件、六个文档 6 个、`work/` 下四份（`work/LEARNINGS.md`、`work/HANDOFF.md`、`work/p10-product-polish/STAGE-REPORT-2026-12-12.md`、`work/tickets/receipts/T28b.md`）、一条测试（`scripts/tests/evidence_readme_sources_test.py`）——共 108 个，`patches/mk38.py` 里有断言。验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些（清单第 1 步是全量 pytest，里面的文档守卫读六个文档和证据页、evidence_checksums_test 读证据目录的清单——那一步在合并提交上跑过了，就是第 2 节的全量）。验收清单（m15 的 `scripts/accept.sh`）和演示脚本（`scripts/demo/demo-run.sh`）调到的脚本在这几个目录里：`m1-clean-install-2026-12-09`、`m1-main-path-2026-12-09`、`m15-wait-window-2026-12-09`、`m2-idle-look-2026-12-08`、`m2-ui-footprint-2026-12-08`、`m3-crash-recovery-2026-12-08`、`m3-fault-injection-2026-12-08`；这些目录和 `scripts/demo` 相对 `f86ad56a` 一个文件都没改（`patches/mk38.py` 里也有断言）。清单上一次整遍跑是 PR #77 合并之后在 `4eedec91` 上的两遍，都是 14 步一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 `accept-run.sh`（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。

## 4. 第三次复查（review46-3，在 `8ddf36e5` 上）和它的处置

第三个提交推上去之后请的复查：还是 review-r46a 那一位（接着前两次的上下文），只核 C1 到 C10 的处置和有没有改出新错。任务书 `reviews/review46-3-prompt.md`（19 行，sha16 `eabfed741eee3018`），结论 `reviews/review46-3.md`（57 行，sha16 `4ecdfd18c9602001`）。结论：**通过，阻塞 0 条、不阻塞 4 条**。

它核过的：C1 到 C10 和顺带那一条都处置了（逐条）；守卫补上裸名字之后 5 passed、`gaps()` 还是 6 页 53 处、34 页——多拉进来的一页是 m9-first-run，另 7 页多 13 份脚本，都写到了；第三版的测试放到 `0a080610` 上红在 m37，它复现了；K-055 按登记的数法数是 8996cd52 上 61 行、59 个文件，`ba8a23b7` 上 70 行、67 个文件，`8ddf36e5` 上 71 行、68 个文件；`verify-r45.sh` 它跑了一遍 PASS；m37 重出一样；新增行的凭证扫描 0 命中；H-295 到 H-299 各格属实。它没核的：全量、model_check、验收清单、演示、20 单元；`docs-r45c.py` 没有通读（重放经 `verify-r45.sh`）。

| 条 | 它指出的 | 处置（这一笔） |
|---|---|---|
| N1 | ACCEPTANCE 表头改成「多数行的提交号写在证据列里」还是说满：证据列带提交号的只有 AC-1、AC-6、AC-8、AC-10 四行，AC-2 的在「怎么验」列，AC-9 引的是文档 | 改成「四行的提交号写在证据列里，AC-2 的写在「怎么验」列，其余各行没有写提交号」；记 H-300 |
| N2 | PLAN 的 K-055 行「70 行、67 个文件」是 `ba8a23b7` 上的数，没写提交号；`8ddf36e5` 上是 71 行、68 个文件 | 两个提交上的数都写上，并写明是审查者按登记的数法数的、每收一批证据脚本就多几行；记 H-301 |
| N3 | 更新说明里「m37 的 README 里两处错」，实为三处（C2、C8、C9） | 改成三处；记 H-302 |
| N4 | m37 的 3c 节「docs-r45b.py 改了一处文字」，实际四处（为守卫改的一处，跟着 34 页和更新说明的说法改的三处） | m37 的 3c 节和 work/LOG.md 那一句改成四处（m37 的生成脚本 `patches/patch-mk37g.py` 改，重出）；记 H-302 |

### 4b. 第四次核对（review46-4，在这一笔的第一个提交 `e1f4c624` 上；新请的一位）

这一笔的第一个提交推上去之后请的核对（上一位审查者这次上下文用满了、没有看完，换了一位新请的；任务书 `reviews/review46-4-prompt.md`，23 行，sha16 `c653c5c86c846fb1`；结论 `reviews/review46-4.md`，74 行，sha16 `79d5418b4c52c4fe`）：通过；阻塞 0 条、不阻塞 10 条（新错 7、残留 3）。它核过：N1 到 N4 的处置；`merge.txt` 和 git 一致，这一页 26 个文件和原件 sha256 相同；m37 三个脚本的改法没有改变以前的文档——在干净克隆里用改过的 `docs-r45b.py`、`docs-r45c.py` 重放，九个文件和 `8ddf36e5` 逐字节相同；`verify-r46.sh` PASS；幻觉日志 302 条的分类对；`scripts/`、`app/` 一个文件没动，新增行的凭证扫描 0 命中。十条的处置（第二个提交）：`work/LOG.md` 里 PR #80 改动分类的两个数抄反（六个文档、work/ 下四份）；PLAN 的「主工作区快进」那一行没做的事打了勾；这一页把验收清单上一遍所在的提交写成 PR #78 的合并提交（实为 PR #77 的 `4eedec91`）；`work/LOG.md` 两处指错（「同 m37 第 3 节」、「读数记在 PLAN 那一行里」）；ACCEPTANCE 表头多一个右括号；这一页没有点出原件抬头的错（2b 节末尾）；交接的待办第 1 条和阶段报告里两处没跟上 PR #80 合并；`patches/pre-merge-81.sh` 里照抄来的旧话。记 H-303 到 H-305。

## 5. 没做的

- 入库的验收清单、演示 3 遍、20 单元没有重跑（PR #80 和这一笔都没动代码、判据脚本和清单）。
- 主工作区还没有快进到 `7ef6e23e`（另一个会话的暂存区里还有文件）。
- 要用户拍板的 11 条和 M1 出口的补审还没有问清（三条已经在等答复）。
- K-055 的三个数是审查者数的，作者没有再数。

## 文件表

| 文件 | 是什么 |
|---|---|
| `merge.txt` | 合并记录（mk38.py 用 git 和 pr-merge.json 生成） |
| `pr-merge.json` | 合并之后读到的 gh pr view 80 的那一份 |
| `pr-merge.txt` | 合并那一下留下的退出码那一行（gh pr merge 80 --merge；gh 自己的输出没有留） |
| `driver.out` | post-merge-80.sh 的输出：范围核对的几行、回测的汇总行和裁决 |
| `pytest.txt` | 第 2 节的全量输出 |
| `model-check.txt` | 第 2 节的 model_check 输出 |
| `doc-guards.txt` | 第 2 节的四个文档守卫 |
| `verify.txt` | m37 入库的核对脚本 verify-r45.sh 在合并提交上的输出和退出码 |
| `verify/verify.out` | 它自己写的那一份汇总 |
| `sums.txt` | 48 个带清单的证据目录的 sha256sum -c |
| `patches/post-merge-80.sh` | 合并后回测的驱动（第 2 节；照 pre-merge-80c.sh 改的，核对脚本那一步用的是 m37 的 verify-r45.sh） |
| `patches/pre-merge-80c.sh` | 最后一个提交合并之前那一遍的驱动（2b 节；照 pre-merge-80b.sh 改的） |
| `premerge/driver.out` | 最后一个提交合并之前那一遍的汇总行和裁决（pre-merge-80c.sh 的输出） |
| `premerge/pytest.txt` | 2b 节的全量输出 |
| `premerge/model-check.txt` | 2b 节的 model_check 输出 |
| `premerge/doc-guards.txt` | 2b 节的四个文档守卫 |
| `premerge/verify.txt` | m37 入库的核对脚本在 8ddf36e5 上的输出和退出码 |
| `premerge/sums.txt` | 2b 节的 48 个带清单的证据目录的 sha256sum -c |
| `reviews/review46-3.md` | 第三次复查的结论（在 8ddf36e5 上；第 4 节；原件在 /tmp/r46-run，不在时只用树里的这一份） |
| `reviews/review46-3-prompt.md` | 第三次复查的任务书 |
| `patches/mk38.py` | 入库和写这一页（这一笔自己的脚本、说明和复查的原件：原件在 /tmp/r46-run，不在时只用树里的这一份） |
| `patches/docs-r46a.py` | 这一笔的文档脚本 |
| `patches/build-56.sh` | 这一笔的入库脚本（在 7ef6e23e 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r46.sh` | 这一笔的核对脚本：六个文档、阶段报告、交接、T28b 的回执退回去，依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py，要和提交里的逐字节相同；m37、m38 重出一样；守卫；清单 |
| `patches/msg-r46a.txt` | 这一笔的提交说明 |
| `patches/patch-mk37g.py` | 给 m37 的生成脚本改 3c 节那一句（复查的 N4） |
| `patches/pre-merge-81.sh` | 这一笔合并之前那一遍的驱动（读数写在 PR #81 的正文里，不进这一页） |
| `patches/build-57.sh` | 这一笔第二个提交的入库脚本（在 e1f4c624 上跑；其余同 build-56.sh） |
| `patches/msg-r46b.txt` | 这一笔第二个提交的提交说明 |
| `patches/patch-2.py` | 第二次提交要改的那几处（改 mk38.py、pre-merge-81.sh、docs-r46a 的正文） |
| `reviews/review46-4.md` | 第四次核对的结论（在这一笔的第一个提交上，新请的一位；4b 节；原件在 /tmp/r46-run，不在时只用树里的这一份） |
| `reviews/review46-4-prompt.md` | 第四次核对的任务书 |

## 复现

这一页的读数来自 PR #80 合并之后的那一遍和它最后一个提交合并之前的那一遍，两遍的原件在 `/tmp/r45-run`（合并记录、两个驱动、两遍的输出）；这一笔自己的脚本和第三次复查的原件在 `/tmp/r46-run`；驱动里游离检出的位置在 `/tmp/bot-wt` 下（post-merge-80.sh、pre-merge-80c.sh 写死的）。这些目录清掉之后：只比对会失败（回测的原件没有回退），这一页的文件照样在树里。重出这一页（只比对）：

```
python3 work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/patches/mk38.py .        # 要 /tmp/r45-run 在（合并记录、回测的原件、两个驱动）；这一笔自己的脚本在 /tmp/r46-run，不在就只用树里的
bash work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/patches/verify-r46.sh . /tmp/m38-verify   # 六个文档、阶段报告、交接、T28b 的回执退回去依次重放三个文档脚本，要和提交里的逐字节相同；m37、m38 重出一样；守卫、全部清单。要 /tmp/r46-run、/tmp/r45-run、/tmp/r44-run、/tmp/r43-run、/tmp/r32-run 在（k086-regen.sh 要的那几个目录见 m37 的「复现」）
```

重出清单用 m32 入库的 `mksums.py`（原件在 `/tmp/r32-run`）。合并后回测的驱动 `patches/post-merge-80.sh` 写死了开发机的路径和游离检出的位置，照着改，别原样跑（用法在它的头注释里）。

