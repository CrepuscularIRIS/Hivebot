# m40 · PR #82（第 46 轮）的合并记录和合并后的回测

一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：

1. **PR #82 合并。** 合并提交 `1add7b5c`（gh 记的 mergedAt 是 2026-12-13T04:23:08Z，就是当地的 23:23:08；父提交 `52ac7fd5`（主线，PR #81 的合并提交）和 `7bdfd468`（PR #82 的头）；树和 `7bdfd468` 的相同；`merge.txt`）。合并那一下只留下退出码那一行（`pr-merge.txt`；gh 自己的输出没有留）。PR 一共三个提交（从新到旧 `7bdfd468`、`dd32784e`、`c97ee0f5`），相对 `52ac7fd5` 改了 52 个文件：证据目录里 45 个，六个文档里的五个 5 个，`work/` 下两份 2 个（交接、阶段报告）。
2. **合并后回测（在 `1add7b5c` 的干净检出上，`23:24:05` 起跑、`23:28:05` 收）。** 全量 `483 passed, 11 subtests passed in 222.12s (0:03:42)`，rc=0（`pytest.txt`）；model_check `pass=15 fail=0`（`model-check.txt`）；四个文档守卫 `42 passed in 3.11s`（`doc-guards.txt`）；m39 入库的核对脚本 `verify-r47.sh` PASS（`verify.txt`）；50 个带清单的证据目录 `sha256sum -c` 都是 rc=0（`sums.txt`）；`scripts/`、`app/` 一个文件都没动；`POST-MERGE RESULT: PASS`（`driver.out`）。合并提交的树和 `7bdfd468` 的相同，所以这些数也就是 `7bdfd468` 的数。
3. **入库的验收清单没有重跑。** 相对 `52ac7fd5` 的改动只有上面那三类（第 3 节），验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些；清单在 `4eedec91` 上跑过两遍，都是 14 步一致（m35）。

这一页是第 46 轮收尾那一笔（PR #83）的证据。按约定，PR #82 合并之后没有为它单开一轮文档——它的读数先写进了 PR 的评论（`reviews/pr-comment-82.md`），这一笔补记。PR #82 自己的内容（证据页 m39、两次审查意见的处置）见 `work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md`；第三个提交的确认（review47-3）和它两条小处的处置在第 4 节。读数都是脚本（`patches/mk40.py`）从输出文件和 git 里读出来的；前两个提交合并之前那两遍只留了汇总行，没有原件的数（比如它们的起跑时刻）这一页不写。

## 1. 合并

合并提交 `1add7b5c`（gh 记的 mergedAt 是 2026-12-13T04:23:08Z，就是当地的 23:23:08）；父提交是 `52ac7fd5`（主线，PR #81 的合并提交）和 `7bdfd468`（PR #82 的头）；合并提交的树和 `7bdfd468` 的相同——主线在 PR #81 合并之后没有别的改动。合并记录全文在 `merge.txt`。合并之前：三个提交各有一遍整遍通过（2b 节），第一个提交请了只读审查（review47-1），第二、三个提交各请了一次确认（review47-2、review47-3），意见都在后面的提交里处置（m39 的 4b 节和这一页的第 4 节）。

## 2. 合并后回测（都在合并提交的干净检出上）

游离检出在 `1add7b5c` 上，跑之前 `git status --porcelain` 为空；驱动是 `patches/post-merge-82.sh`（作者的输出在 `driver.out`）。原件的抬头把 PR #82 写成「一个提交」——驱动的抬头是从上一份照抄的，实际是三个提交；原件不改。合并之后第一遍没有开检出（合并提交还没取到本地，驱动以 rc=2 退出，一项都没跑）；`git fetch` 之后重跑，入库的是重跑的那一遍，第一遍的输出被它盖掉了。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。

| 项 | 结果 | 起跑时刻，负载（1、5、15 分钟） | 原件 |
|---|---|---|---|
| 全量 pytest（`scripts/tests`） | `483 passed, 11 subtests passed in 222.12s (0:03:42)`，rc=0 | `23:24:05`，`9.40 10.04 10.17` | `pytest.txt` |
| model_check | `pass=15 fail=0`，rc=0 | `23:27:48` | `model-check.txt` |
| 四个文档守卫 | `42 passed in 3.11s`，rc=0 | `23:27:48` | `doc-guards.txt` |
| 入库的核对脚本 `m39/patches/verify-r47.sh` | PASS：docs-r47a.py「已改 17、新加 4、已有 0」、再干跑「干跑 7 个文件；已改 0、新加 0、已有 21」；九个文件和提交里的逐字节相同；m37、m38、m39 重出一样 | `23:27:52` | `verify.txt`、`verify/verify.out` |
| 带清单的证据目录 | 50 个 `sha256sum -c` 都是 rc=0（PR #82 合并之后一共 50 个；这一页入库之后 51 个） | — | `sums.txt` |

收尾时检出干净，负载 `12.01 10.67 10.36`，`23:28:05`（`driver.out`）。驱动开头自己算的三行：`scripts/ app/ 相对 52ac7fd5 的改动：[]`；`scripts/、app/ 里相对 52ac7fd5 改了的文件：[]`；`相对 52ac7fd5 改了的文件里，不在证据目录、六个文档、顺手改的阶段报告和交接里的个数：0（0 就是清单不用重跑的依据）`。

### 2b. 三个提交合并之前的三遍（都在各自提交的干净检出上）

驱动是 `patches/pre-merge-82.sh`（这一份只读，不在这一页重跑）。前两遍的逐项输出在同一个目录里，被后一遍盖掉了——只留了汇总行，所以表里不写它们的起跑时刻和负载。

| 提交 | 全量 | 文档守卫 | 收的时刻 | 原件 |
|---|---|---|---|---|
| `c97ee0f5`（第一个提交） | `483 passed, 11 subtests passed in 221.29s (0:03:41)` | `42 passed in 3.01s` | `22:14:33` | 只留了汇总行：`premerge/first-out.txt` |
| `dd32784e`（第二个提交） | `483 passed, 11 subtests passed in 222.10s (0:03:42)` | `42 passed in 3.00s` | `22:58:27` | 只留了汇总行：`premerge/second-out.txt` |
| `7bdfd468`（第三个提交，合并的对象） | `483 passed, 11 subtests passed in 220.80s (0:03:40)` | `42 passed in 2.73s` | `23:15:27` 起跑、`23:19:24` 收（负载 `10.18 10.63 10.33`） | `premerge/driver.out`、`premerge/pytest.txt`、`premerge/model-check.txt`、`premerge/doc-guards.txt`、`premerge/verify.txt`、`premerge/sums.txt` |

三遍的 model_check 都是 pass=15 fail=0，`verify-r47.sh` PASS，50 个目录的清单 rc=0；范围核对都是 `scripts/`、`app/` 一个文件没动。合并提交的树和 `7bdfd468` 相同，第三遍和第 2 节是同一个树上的两遍。

## 3. 验收清单没有重跑的依据

PR #82 相对 `52ac7fd5` 的全部改动只有三类：证据目录 45 个文件、六个文档里的五个 5 个、`work/` 下两份（交接、阶段报告）2 个——共 52 个，`patches/mk40.py` 里有断言。验收清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些（清单第 1 步是全量 pytest，里面的文档守卫读六个文档和证据页、evidence_checksums_test 读证据目录的清单——那一步在合并提交上跑过了，就是第 2 节的全量）。这一笔（PR #83）相对 `1add7b5c` 的改动也只有证据、六个文档里的五个和交接，同一个依据。验收清单（m15 的 `scripts/accept.sh`）和演示脚本（`scripts/demo/demo-run.sh`）调到的脚本在这几个目录里：`m1-clean-install-2026-12-09`、`m1-main-path-2026-12-09`、`m15-wait-window-2026-12-09`、`m2-idle-look-2026-12-08`、`m2-ui-footprint-2026-12-08`、`m3-crash-recovery-2026-12-08`、`m3-fault-injection-2026-12-08`；这些目录和 `scripts/demo` 相对 `52ac7fd5` 一个文件都没改（`patches/mk40.py` 里也有断言）。清单上一次整遍跑是 PR #77 合并之后在 `4eedec91` 上的两遍，都是 14 步一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 `accept-run.sh`（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。

## 4. 第三个提交的确认（review47-3，在 `7bdfd468` 上）和两条小处的处置

第三个提交推上去之后请的确认：还是 review-r48a 那一位（接着前两次的上下文）。任务书 `reviews/review47-3-prompt.md`（22 行），结论 `reviews/review47-3.md`（111 行，sha16 `58ea6611c28a80a7`）。结论：**通过，阻塞 0 条、不阻塞 2 条**。它的原话：上一份四条都处置了，处置写得也对；重放链原样跑是 `VERIFY RESULT: PASS`，四个文档守卫 42 passed；这一笔没有带进新错；核对期间 `/tmp/r47-run` 的 18 份原件没动（逐份比过都和树里相同，跑核对脚本前后合计哈希相同）。两条都不挡合并。

| 条 | 它指出的 | 处置（这一笔） |
|---|---|---|
| 1 | m39 的 README「复现」里 `/tmp/r47-run` 那一条写「两份审查结论」，`reviews/` 下现在是三份结论加三份任务书 | 改成「三份审查结论（review46-5、review47-1、review47-2）的原件」，并写明第三个提交的确认 review47-3 入库在这一页的 `reviews/` 里（`patches/patch-m39.py`，m39 重出；记 H-317） |
| 2 | m39 的 README「复现」里 `/tmp/r46-run` 那一条写「m38 重出也要它」，`m38…/patches/mk38.py` 的只比对不要它；`m39/patches/verify-r47.sh` 头注释同一处 | README 去掉那半句；头注释改成「m38 重出要的目录见 m38 的「复现」一节」（`patches/patch-m39.py`；m39 重出，README 改两行、清单跟着变） |

PR #82 合并之后自己碰到的两处（记 H-316）：合并后回测第一遍没有开检出（合并之后没先把合并提交取到本地就跑驱动，rc=2）；`patches/post-merge-82.sh` 的输出抬头照抄写着「一个提交」。都在第 2 节和 `reviews/pr-comment-82.md` 里注明，原件不改。

## 5. 没做的

- 入库的验收清单、演示 3 遍、20 单元没有重跑（PR #82 和这一笔都没动代码、判据脚本和清单）。
- 主工作区还没有快进到 `1add7b5c`（另一个会话的暂存区里还有文件，要用户定）。
- 要用户拍板的 11 条（阶段报告第 7 节）和 M1 出口的补审还没有答复。
- 这一笔（PR #83）自己的合并前整遍和合并后的回测写在 PR 正文和评论里，不再为它单开一轮文档。

## 文件表

| 文件 | 是什么 |
|---|---|
| `patches/mk40.py` | 入库和写这一页（这一笔自己的脚本、说明和确认的原件：原件在 /tmp/r48-run，不在时只用树里的这一份） |
| `patches/docs-r48a.py` | 这一笔的文档脚本 |
| `patches/build-61.sh` | 这一笔的入库脚本（在 1add7b5c 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r48.sh` | 这一笔的核对脚本：六个文档、交接、T28b 的回执退回去，依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py、docs-r47a.py、docs-r48a.py，要和提交里的逐字节相同；m37、m38、m39、m40 重出一样；守卫；清单 |
| `patches/msg-r48a.txt` | 这一笔的提交说明 |
| `patches/patch-m39.py` | 确认 review47-3 的两条：改 m39 的 README「复现」里两处和 verify-r47.sh 的头注释（原件同步，m39 重出） |
| `patches/pre-merge-83.sh` | 这一笔合并之前那一遍的驱动（读数写在 PR #83 的正文和评论里，不进这一页） |
| `merge.txt` | 合并记录（mk40.py 用 git 和 pr-merge.json 生成） |
| `pr-merge.json` | 合并之后读到的 gh pr view 82 的那一份 |
| `pr-merge.txt` | 合并那一下留下的退出码那一行（gh pr merge 82 --merge；gh 自己的输出没有留） |
| `driver.out` | post-merge-82.sh 的输出：范围核对的几行、回测的汇总行和裁决 |
| `pytest.txt` | 第 2 节的全量输出 |
| `model-check.txt` | 第 2 节的 model_check 输出 |
| `doc-guards.txt` | 第 2 节的四个文档守卫 |
| `verify.txt` | m39 入库的核对脚本 verify-r47.sh 在合并提交上的输出和退出码 |
| `verify/verify.out` | 它自己写的那一份汇总 |
| `sums.txt` | 第 2 节的 50 个带清单的证据目录的 sha256sum -c |
| `patches/post-merge-82.sh` | 合并后回测的驱动（第 2 节；照 post-merge-81.sh 改的，核对脚本那一步用的是 m39 的 verify-r47.sh；输出抬头照抄写着「一个提交」，见第 2 节） |
| `patches/pre-merge-82.sh` | 三个提交合并之前那三遍的驱动（2b 节；照 pre-merge-81.sh 改的） |
| `premerge/driver.out` | 第三个提交合并之前那一遍的汇总行和裁决（pre-merge-82.sh 的输出） |
| `premerge/first-out.txt` | 第一个提交合并之前那一遍的汇总行和裁决（逐项输出被后一遍盖掉了） |
| `premerge/second-out.txt` | 第二个提交合并之前那一遍的汇总行和裁决（逐项输出被后一遍盖掉了） |
| `premerge/pytest.txt` | 2b 节第三个提交那一遍的全量输出 |
| `premerge/model-check.txt` | 2b 节的 model_check 输出 |
| `premerge/doc-guards.txt` | 2b 节的四个文档守卫 |
| `premerge/verify.txt` | m39 入库的核对脚本在 7bdfd468 上的输出和退出码 |
| `premerge/sums.txt` | 2b 节的 50 个带清单的证据目录的 sha256sum -c |
| `reviews/review47-3.md` | 第三个提交的确认（在 7bdfd468 上；第 4 节；原件在 /tmp/r48-run，不在时只用树里的这一份） |
| `reviews/review47-3-prompt.md` | 确认的任务书 |
| `reviews/pr-comment-82.md` | PR #82 合并之后贴在 PR 里的回测读数（作者的说明） |

## 复现

这一页的读数来自 PR #82 合并之后的那一遍和它三个提交合并之前的那三遍，原件都在 `/tmp/r47-run`（合并记录、合并后那一遍的逐项原件、三遍合并前的汇总行、第三遍的逐项原件、两个驱动、PR 的评论）；这一笔自己的脚本和确认的原件在 `/tmp/r48-run`（可省：不在就只用树里的）；驱动里游离检出的位置在 `/tmp/bot-wt` 下（r48pm82）；第 4 节提到的 `/tmp/r46-run` 是 m39 那一页重出要的目录，这一页的重出不读它。这些目录清掉之后：只比对会失败（回测的原件没有回退），这一页的文件照样在树里。重出这一页（只比对）：

```
python3 work/p10-product-polish/evidence/m40-merge-82-2026-12-12/patches/mk40.py .        # 要 /tmp/r47-run 在；这一笔自己的脚本在 /tmp/r48-run，不在就只用树里的
bash work/p10-product-polish/evidence/m40-merge-82-2026-12-12/patches/verify-r48.sh . /tmp/m40-verify   # 六个文档、交接、T28b 的回执退回去依次重放五个文档脚本，要和提交里的逐字节相同；m37、m38、m39、m40 重出一样；守卫、全部清单。m37 到 m39 重出要的运行目录见 m39 的「复现」一节
```

重出这一页的清单用 m32 那一份 `mksums.py` 的方法（原件在 `/tmp/r32-run`）。合并后回测的驱动 `patches/post-merge-82.sh` 写死了开发机的路径和游离检出的位置，照着改，别原样跑（用法在它的头注释里）。

