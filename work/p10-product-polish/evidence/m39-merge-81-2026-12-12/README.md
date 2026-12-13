# m39 · PR #81（第 45 轮收尾）的合并记录和合并后的回测

一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：

1. **PR #81 合并。** 合并提交 `52ac7fd5`（gh 记的 mergedAt 是 2026-12-13T02:49:54Z，就是当地的 21:49:54；父提交 `7ef6e23e`（主线，PR #80 的合并提交）和 `eca93cbc`（PR #81 的头）；树和 `eca93cbc` 的相同；`merge.txt`）。合并那一下只留下退出码那一行（`pr-merge.txt`；gh 自己的输出没有留）。PR 一共两个提交（`eca93cbc`、`e1f4c624`），相对 `7ef6e23e` 改了 46 个文件：证据目录里 39 个，六个文档里的五个 5 个，`work/` 下两份 2 个（交接、阶段报告）。
2. **合并后回测（在 `52ac7fd5` 的干净检出上，`21:50:26` 起跑、`21:54:21` 收）。** 全量 `483 passed, 11 subtests passed in 220.18s (0:03:40)`，rc=0（`pytest.txt`）；model_check `pass=15 fail=0`（`model-check.txt`）；四个文档守卫 `42 passed in 2.57s`（`doc-guards.txt`）；m38 入库的核对脚本 `verify-r46.sh` PASS（`verify.txt`）；49 个带清单的证据目录 `sha256sum -c` 都是 rc=0（`sums.txt`）；`scripts/`、`app/` 一个文件都没动；`POST-MERGE RESULT: PASS`（`driver.out`）。合并提交的树和 `eca93cbc` 的相同，所以这些数也就是 `eca93cbc` 的数。
3. **入库的验收清单没有重跑。** 相对 `7ef6e23e` 的改动只有上面那三类（第 3 节），验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些；清单在 `4eedec91` 上跑过两遍，都是 14 步一致（m35）。
4. **第一个提交请了只读审查（review47-1，新请的一位）：通过，阻塞 0 条、不阻塞 8 条**，处置都在第二个提交里；第二个提交请同一位确认（review47-2）：通过，阻塞 0 条、不阻塞 4 条，处置在第三个提交里（4b 节；结论 `reviews/review47-1.md`，229 行，sha16 `e3c81c8081b2bc02`；`reviews/review47-2.md`，154 行，sha16 `011f5b0849142b42`）。

这一页是第 46 轮那一笔（PR #82）的证据。按约定，PR #81 合并之后没有为它单开一轮文档——它的读数先写进了 PR 正文和给用户的状态，这一笔补记。PR #81 自己的内容（证据页 m38、第四次核对 review46-4 的处置）见 `work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/README.md`；第二个提交的确认（review46-5）和它五条小处的处置在第 4 节。读数都是脚本（`patches/mk39.py`）从输出文件和 git 里读出来的（一个例外：第一个提交那一遍的起跑时刻记在 PR #81 的正文里，`pr-body-81.md` 第 17 行，见 2b 节）。

## 1. 合并

合并提交 `52ac7fd5`（gh 记的 mergedAt 是 2026-12-13T02:49:54Z，就是当地的 21:49:54）；父提交是 `7ef6e23e`（主线，PR #80 的合并提交）和 `eca93cbc`（PR #81 的头）；合并提交的树和 `eca93cbc` 的相同——主线在 PR #80 合并之后没有别的改动。合并记录全文在 `merge.txt`。合并之前：两个提交各有一遍整遍通过（2b 节），第二个提交请了确认（第 4 节）。

## 2. 合并后回测（都在合并提交的干净检出上）

游离检出在 `52ac7fd5` 上，跑之前 `git status --porcelain` 为空；驱动是 `patches/post-merge-81.sh`（作者的输出在 `driver.out`）。原件的抬头把 PR #81 写成「一个提交」——驱动的抬头是从上一份照抄的，实际是两个提交；原件不改。入库的这份驱动的头注释还有三句从 post-merge-80.sh 照抄来的旧话（基准写成 f86ad56a、动过的文件、用法里的旧名），已经改准（`patches/patch-drv81.py`，原件同步）；脚本里用的基准一直是 `7ef6e23e`。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。

| 项 | 结果 | 起跑时刻，负载（1、5、15 分钟） | 原件 |
|---|---|---|---|
| 全量 pytest（`scripts/tests`） | `483 passed, 11 subtests passed in 220.18s (0:03:40)`，rc=0 | `21:50:26`，`8.14 9.33 9.06` | `pytest.txt` |
| model_check | `pass=15 fail=0`，rc=0 | `21:54:07` | `model-check.txt` |
| 四个文档守卫 | `42 passed in 2.57s`，rc=0 | `21:54:08` | `doc-guards.txt` |
| 入库的核对脚本 `m38/patches/verify-r46.sh` | PASS：docs-r46a.py「已改 22、新加 4、已有 0」、再干跑「干跑 7 个文件；已改 0、新加 0、已有 26」；六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同；m37、m38 重出一样 | `21:54:11` | `verify.txt`、`verify/verify.out` |
| 带清单的证据目录 | 49 个 `sha256sum -c` 都是 rc=0（PR #81 合并之后一共 49 个；这一页入库之后 50 个） | — | `sums.txt` |

收尾时检出干净，负载 `8.70 9.02 9.00`，`21:54:21`（`driver.out`）。驱动开头自己算的三行：`scripts/ app/ 相对 7ef6e23e 的改动：[]`；`scripts/、app/ 里相对 7ef6e23e 改了的文件：[]`；`相对 7ef6e23e 改了的文件里，不在证据目录、六个文档、顺手改的阶段报告和交接里的个数：0（0 就是清单不用重跑的依据）`。

### 2b. 两个提交合并之前的两遍（都在各自提交的干净检出上）

驱动是 `patches/pre-merge-81.sh`（这一份只读，不在这一页重跑）。

| 提交 | 全量 | 文档守卫 | 起跑、收 | 原件 |
|---|---|---|---|---|
| `e1f4c624`（第一个提交） | `483 passed, 11 subtests passed in 219.64s (0:03:39)` | `42 passed in 2.67s` | `21:14:51` 起跑（这个起跑时刻是作者当时记在 PR #81 正文里的，`pr-body-81.md` 第 17 行；没有单独的输出文件）、`21:18:46` 收（负载 `8.23 8.42 8.23`） | 只留了汇总行：`premerge/first-out.txt`（它的逐项输出被第二遍盖掉了） |
| `eca93cbc`（第二个提交，合并的对象） | `483 passed, 11 subtests passed in 220.77s (0:03:40)` | `42 passed in 2.83s` | `21:43:18` 起跑、`21:47:14` 收（负载 `11.29 9.81 9.08`） | `premerge/driver.out`、`premerge/pytest.txt`、`premerge/model-check.txt`、`premerge/doc-guards.txt`、`premerge/verify.txt`、`premerge/sums.txt` |

两遍的 model_check 都是 pass=15 fail=0，`verify-r46.sh` PASS，49 个目录的清单 rc=0；范围核对都是 `scripts/`、`app/` 一个文件没动。合并提交的树和 `eca93cbc` 相同，第二遍和第 2 节是同一个树上的两遍。两遍的驱动输出（premerge81.out、premerge81b.out）在 `/tmp/r46-run`；第二个提交那一遍的逐项原件在 `/tmp/r45-run`。入库的 `patches/pre-merge-81.sh` 是后来把提示句（第二次确认的第 4 条）和用法行（只读审查的第 5 条）改准的那一份：跑那两遍的时候第 3 行印出来的还是改之前的话（见两份输出的第 3 行），读数不受影响。

## 3. 验收清单没有重跑的依据

PR #81 相对 `7ef6e23e` 的全部改动只有三类：证据目录 39 个文件、六个文档里的五个 5 个、`work/` 下两份（交接、阶段报告）2 个——共 46 个，`patches/mk39.py` 里有断言。验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些（清单第 1 步是全量 pytest，里面的文档守卫读六个文档和证据页、evidence_checksums_test 读证据目录的清单——那一步在合并提交上跑过了，就是第 2 节的全量）。这一笔（PR #82）相对 `52ac7fd5` 的改动也只有证据、六个文档、阶段报告和交接，同一个依据。验收清单（m15 的 `scripts/accept.sh`）和演示脚本（`scripts/demo/demo-run.sh`）调到的脚本在这几个目录里：`m1-clean-install-2026-12-09`、`m1-main-path-2026-12-09`、`m15-wait-window-2026-12-09`、`m2-idle-look-2026-12-08`、`m2-ui-footprint-2026-12-08`、`m3-crash-recovery-2026-12-08`、`m3-fault-injection-2026-12-08`；这些目录和 `scripts/demo` 相对 `7ef6e23e` 一个文件都没改（`patches/mk39.py` 里也有断言）。清单上一次整遍跑是 PR #77 合并之后在 `4eedec91` 上的两遍，都是 14 步一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 `accept-run.sh`（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。

## 4. 第二个提交的确认（review46-5，在 `eca93cbc` 上）和五条小处的处置

第二个提交推上去之后请的确认：还是 review-r47a 那一位（接着上一次的上下文）。任务书 `reviews/review46-5-prompt.md`（12 行），结论 `reviews/review46-5.md`（48 行，sha16 `af7bfa5ce2a4d508`）。结论：**通过，阻塞 0 条、不阻塞 5 条**。它核过：上一次十条的处置逐条属实，新加的 LOG「第四次核对」一段、m38 的 4b 节、幻觉日志 H-303 到 H-305 和入库的结论一致；它自己重放，r45b、r45c 之后九个文件和 `8ddf36e5` 相同，r46a 之后和 `eca93cbc` 相同；`verify-r46.sh` 在干净克隆里 PASS；49 个目录 0 个不过；`scripts/`、`app/` 相对 `7ef6e23e` 没动；凭证扫描 0 命中。

| 条 | 它指出的 | 处置（这一笔） |
|---|---|---|
| 1 | `m38…/patches/mk38.py` 的说明里还写「清单在 f095e31f 上跑过两遍」，README 里已经改对、说明没改 | 说明改成 4eedec91（`patches/patch-m38b.py`，m38 重出；README 不变，清单跟着变） |
| 2 | 幻觉日志 H-303 的「在哪」一格写「m38 的 README 第 1、3 节」；第一处其实是开头「一句话结论」的第 3 点 | 改成「开头第 3 点和第 3 节」；记 H-306 |
| 3 | 阶段报告 §2.1、§3.2 里清单没重跑的次数改成三次了，引的还是 PR #79 及以前的 LOG 行号，PR #80 那一段没引 | 两处补引 work/LOG.md 里 PR #80「合并后的回测」那一段；阶段报告开头加一句「这是 2026-12-12 的阶段快照，之后的合并和回测见 work/LOG.md」，以后不再跟着改 |
| 4 | `m38…/patches/pre-merge-81.sh` 的提示句没提 grep 实际放行的测试文件、`LEARNINGS.md`、`T28b.md`（那一笔没动它们，数不受影响） | 提示句改成照 grep 的名单说（`patches/patch-m38b.py`；原件同步） |
| 5 | 脚本里的旧话：`m38…/patches/build-57.sh` 的一行注释还写「HEAD 是 PR #80 的合并提交」；`m38…/patches/docs-r46a.py` 的一行备注写「交接 §6」，待办顺序在交接第 4 节（两处不进文档） | 都改准（`patches/patch-m38b.py`；m38 重出，README 不变） |

另外（不是确认指出的，是这一笔入库时自己碰到的）：m38 的生成脚本 `m38…/patches/mk38.py` 数带清单的证据目录时数的是全树，加了这一页就多一个、重出失败（build-58 第一遍停在这一步）。m37 的生成脚本第 45 轮为同一个错改成只数到那一页，m38 的没有一起改；现在改成只数到 m38（`patches/patch-m38b.py`）。m38 的 README 不受影响，重出还是「这一页和重出来的一样」。

### 4b. 这一笔自己的两次审查：第一个提交的只读审查（review47-1，在 `c97ee0f5` 上，新请的一位）和第二个提交的确认（review47-2）

任务书 `reviews/review47-1-prompt.md`（37 行），结论 `reviews/review47-1.md`（229 行，sha16 `e3c81c8081b2bc02`）：**通过，阻塞 0 条、不阻塞 8 条**。它核过：18 份入库的输出和原件逐字节相同；merge.txt 和 git 一致；README 的数逐个对上原件；七个文档的新增逐行核过（括号成对，行号引用指的还是那一行）；换回提交当时的九份原件之后 `verify-r47.sh` PASS；m38 的文档脚本 docs-r46a.py 改前、改后各重放一遍，九个文件逐字节相同（mk38.py 只跑了只比对；另外两份是驱动，没有重放）；范围和敏感内容扫描 0 命中；四个文档守卫 42 passed。它没重跑全量、model_check、验收清单和演示。

| 条 | 它指出的 | 处置（第二个提交） |
|---|---|---|
| 1 | 审查在跑的时候，作者在同一个运行目录里备第二个提交，改了三份原件；原样跑 `verify-r47.sh` 会停在 m39 重出那一步（它换回提交当时的九份才跑过） | 第二个提交把树里和原件同步；以后审查期间不动原件目录，或者告诉审查者用快照（H-310） |
| 2 | `patches/mk39.py` 自己数带清单的证据目录时也数了全树——H-307 说的同一种读数，下一页入库时 m39 重出会红 | 改成只数到 m39（不带 m 编号的目录照算） |
| 3 | 「21:14:51 起跑」没有原件，是脚本里写死的字面量；README 说「读数都是脚本读出来的」对这一个数说过头 | PR #81 的正文入库（`pr-body-81.md`），起跑时刻从它第 17 行读；2b 节那一格和 LOG 里注明（H-311） |
| 4 | 「复现」一节三处和脚本真正读的不一致：两遍的驱动输出在 `/tmp/r46-run`，不在 `/tmp/r45-run`；`/tmp/r32-run` 不是核对脚本要的目录；「m32 入库的 mksums.py」树里没有这个文件。`verify-r47.sh` 的头注释把可省的 `/tmp/r47-run` 写成少不了 | 都照脚本实际读的改准（H-311） |
| 5 | 入库的 `patches/pre-merge-81.sh` 是提示句改过之后的那一份，第 3 行和存着的输出对不上，README 没点出；它的用法行写输出在 `/tmp/r46-run/premerge81/`，实际在 `/tmp/r45-run/premerge81/`；`patches/post-merge-81.sh` 的头注释有三句从 post-merge-80.sh 照抄的旧话 | 2b 节和第 2 节各加一句；三处旧话改准（`patches/patch-drv81.py`，m38、m39 里的两份和 `/tmp/r46-run` 的原件同步，m38、m39 重出；H-312） |
| 6 | 更新说明里「m23 到 m28 六页的 README 仍缺」说得不准（六页都有 README，缺的是「复现」要读的原件） | 三处都改成「复现」补不了（原件清掉了）——这一条是作者等审查的时候自己先查出的（H-308） |
| 7 | H-307 的「在哪」一格把自己这一行也列进去 | 去掉；H-308 的同一格也去掉（H-313） |
| 8 | 幻觉日志版本行还写「覆盖到 2026-12-12 下午」 | 改成「晚上」（H-313） |

第二个提交的入库脚本是 `patches/build-59.sh`（在 `c97ee0f5` 上跑——那是这一笔的第一个提交；照 build-58.sh 改的，只换了前提里要求的提交，多一步 patch-drv81.py）；六个文档照旧重放。

第二个提交推上去之后请同一位确认（review47-2，在 dd32784e 上）。任务书 `reviews/review47-2-prompt.md`（28 行），结论 `reviews/review47-2.md`（154 行，sha16 `011f5b0849142b42`）：**通过，阻塞 0 条、不阻塞 4 条**。它核过：上一次八条都处置了；重放链原样跑 PASS（这次不用换原件）；十四份「自己的」文件和原件逐字节相同；mk39.py 只数到 m39（它临时加了 m40、m41 也不红）；两份驱动去掉注释行以后和上一个提交相同；幻觉日志 313 行、分类数对得上；范围和敏感内容扫描 0 命中；守卫 42 passed。四条（处置在第三个提交）：

| 条 | 它指出的 | 处置（第三个提交） |
|---|---|---|
| 1 | 新错：work/LOG.md 和这一页的 README 把 review47-1 写成「在 e1f4c624 上」——那是 PR #81 的第一个提交（审它的是 review46-4）；review47-1 审的是 `c97ee0f5`。两份脚本拿 C1 当这一笔的第一个提交用，断言又恰好能过 | 两份脚本里换成 `c97ee0f5`（常量 C82），断言改成它出现在任务书和结论里；README 重出、六个文档重放（H-314） |
| 2 | 新错：更新说明 PR #80 那一节多了一个重复的括号——旧句末尾已经带「（原件清掉了）」，整句替换后又带一个 | 先替换带括号的那一句，再替换剩下的（H-315） |
| 3 | 「复现」一节的目录清单漏了 `/tmp/r44-run`（m37 重出要它：mk37.py 读的 PR #79 回测的原件和驱动，没有回退）；`/tmp/r45-run` 那一条只写了 m37，实测 m38、m39 也要；`verify-r47.sh` 的头注释同样漏了 | 清单加一条、`/tmp/r45-run` 那一条写全；头注释改准（H-315） |
| 4 | 两处说法说宽：「m38 的四个脚本改前、改后重放，九个文件逐字节相同」——它只重放了 docs-r46a.py；文件表里 build-59.sh「只换了前提里要求的提交」，其实还多一步 patch-drv81.py | 都改准（H-315） |

第三个提交的入库脚本是 `patches/build-60.sh`（在 dd32784e 上跑；照 build-59.sh 改的，只换了前提里要求的提交）；六个文档照旧重放。

## 5. 没做的

- 入库的验收清单、演示 3 遍、20 单元没有重跑（PR #81 和这一笔都没动代码、判据脚本和清单）。
- 主工作区还没有快进到 `52ac7fd5`（另一个会话的暂存区里还有文件，要用户定）。
- 要用户拍板的 11 条和 M1 出口的补审还没有答复。

## 文件表

| 文件 | 是什么 |
|---|---|
| `merge.txt` | 合并记录（mk39.py 用 git 和 pr-merge.json 生成） |
| `pr-merge.json` | 合并之后读到的 gh pr view 81 的那一份 |
| `pr-merge.txt` | 合并那一下留下的退出码那一行（gh pr merge 81 --merge；gh 自己的输出没有留） |
| `driver.out` | post-merge-81.sh 的输出：范围核对的几行、回测的汇总行和裁决 |
| `pytest.txt` | 第 2 节的全量输出 |
| `model-check.txt` | 第 2 节的 model_check 输出 |
| `doc-guards.txt` | 第 2 节的四个文档守卫 |
| `verify.txt` | m38 入库的核对脚本 verify-r46.sh 在合并提交上的输出和退出码 |
| `verify/verify.out` | 它自己写的那一份汇总 |
| `sums.txt` | 第 2 节的 49 个带清单的证据目录的 sha256sum -c |
| `patches/post-merge-81.sh` | 合并后回测的驱动（第 2 节；照 post-merge-80.sh 改的，核对脚本那一步用的是 m38 的 verify-r46.sh） |
| `patches/pre-merge-81.sh` | 两个提交合并之前那两遍的驱动（2b 节；照 pre-merge-80c.sh 改的；入库的这一份的提示句和用法行是后来改准的，见 2b 节） |
| `premerge/driver.out` | 第二个提交合并之前那一遍的汇总行和裁决（pre-merge-81.sh 的输出） |
| `premerge/first-out.txt` | 第一个提交合并之前那一遍的汇总行和裁决（逐项输出被第二遍盖掉了） |
| `premerge/pytest.txt` | 2b 节第二个提交那一遍的全量输出 |
| `premerge/model-check.txt` | 2b 节的 model_check 输出 |
| `premerge/doc-guards.txt` | 2b 节的四个文档守卫 |
| `premerge/verify.txt` | m38 入库的核对脚本在 eca93cbc 上的输出和退出码 |
| `premerge/sums.txt` | 2b 节的 49 个带清单的证据目录的 sha256sum -c |
| `pr-body-81.md` | PR #81 的正文（合并之后留下的那一份；2b 节第一个提交那一遍的起跑时刻记在它第 17 行——没有单独的输出文件） |
| `reviews/review46-5.md` | 第二个提交的确认（在 eca93cbc 上；第 4 节；原件在 /tmp/r47-run，不在时只用树里的这一份） |
| `reviews/review46-5-prompt.md` | 确认的任务书 |
| `reviews/review47-1.md` | 这一笔第一个提交的只读审查（在 c97ee0f5 上；4b 节） |
| `reviews/review47-1-prompt.md` | 只读审查的任务书 |
| `reviews/review47-2.md` | 第二个提交的确认（在 dd32784e 上；4b 节） |
| `reviews/review47-2-prompt.md` | 确认的任务书 |
| `patches/mk39.py` | 入库和写这一页（这一笔自己的脚本、说明和确认的原件：原件在 /tmp/r47-run，不在时只用树里的这一份） |
| `patches/docs-r47a.py` | 这一笔的文档脚本 |
| `patches/build-58.sh` | 第一个提交的入库脚本（在 52ac7fd5 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r47.sh` | 这一笔的核对脚本：六个文档、阶段报告、交接、T28b 的回执退回去，依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py、docs-r47a.py，要和提交里的逐字节相同；m37、m38、m39 重出一样；守卫；清单 |
| `patches/msg-r47a.txt` | 第一个提交的说明 |
| `patches/build-59.sh` | 第二个提交的入库脚本（在 c97ee0f5 上跑；照 build-58.sh 改的，只换了前提里要求的提交，多一步 patch-drv81.py） |
| `patches/msg-r47b.txt` | 第二个提交的说明 |
| `patches/patch-m38b.py` | review46-5 第 1、4、5 条：改 m38 里四个脚本的说明和提示句；另外把 mk38.py 数带清单目录的读数改成只数到 m38（原件同步，m38 重出） |
| `patches/pre-merge-82.sh` | 这一笔合并之前那一遍的驱动（读数写在 PR #82 的正文里，不进这一页） |
| `patches/patch-drv81.py` | 只读审查第 5 条：改 m38、m39 里 pre-merge-81.sh 的用法行和 m39 里 post-merge-81.sh 的头注释（/tmp/r46-run 的原件同步，m38、m39 重出） |
| `patches/build-60.sh` | 第三个提交的入库脚本（在 dd32784e 上跑；照 build-59.sh 改的，只换了前提里要求的提交） |
| `patches/msg-r47c.txt` | 第三个提交的说明 |

## 复现

这一页的读数来自 PR #81 合并之后的那一遍和它两个提交合并之前的那两遍。脚本真正读的目录（`patches/mk39.py`、`patches/verify-r47.sh` 里的）：

- `/tmp/r46-run`：合并记录（pr-merge.json、pr-merge.txt）、合并后那一遍的原件（postmerge81/ 和 postmerge81.out）、两遍合并前整遍的驱动输出（premerge81.out、premerge81b.out）、两个驱动、PR #81 的正文（pr-body-81.md）。
- `/tmp/r44-run`：m37 重出要它（mk37.py 读的 PR #79 回测的原件和驱动，没有回退）——核对脚本第一步就是 m37 重出。
- `/tmp/r45-run`：第二个提交合并之前那一遍的逐项原件（premerge81/；第一个提交那一遍的逐项输出被它盖掉了）；m37、m38、m39 重出都要它。
- `/tmp/r47-run`：这一笔自己的脚本、说明和三份审查结论（review46-5、review47-1、review47-2）的原件（可省：不在就只用树里的；第三个提交的确认 review47-3 入库在 m40 的 reviews/ 里）。
- `/tmp/bot-wt`：驱动里游离检出的位置（r47pm81、r48pm82）。
- 核对脚本还会调 m37 的 k086-regen.sh，它要 `/tmp/r38-run`、`/tmp/r39-run`、`/tmp/r39-review3`、`/tmp/r41-run`、`/tmp/r42-run`、`/tmp/r43-run` 在（见 m37 的「复现」一节）。

这些目录清掉之后：只比对会失败（回测的原件没有回退），这一页的文件照样在树里。重出这一页（只比对）：

```
python3 work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py .        # 要 /tmp/r45-run、/tmp/r46-run 在（合并记录、回测的原件、两个驱动）；这一笔自己的脚本在 /tmp/r47-run，不在就只用树里的
bash work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh . /tmp/m39-verify   # 六个文档、阶段报告、交接、T28b 的回执退回去依次重放四个文档脚本，要和提交里的逐字节相同；m37、m38、m39 重出一样；守卫、全部清单
```

重出这一页的清单用 `/tmp/r32-run/mksums.py`（原件；m32 那一页没有把它入库，树里没有这个文件——只有入库脚本用，核对脚本不用）。合并后回测的驱动 `patches/post-merge-81.sh` 写死了开发机的路径和游离检出的位置，照着改，别原样跑（用法在它的头注释里）。

