# m36 · PR #78（第 43 轮收尾）的合并记录和合并后的回测

一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：

1. **PR #78 合并。** 合并提交 `f095e31f`（gh 记的 mergedAt 是 2026-12-12T21:43:28Z，就是当地的 16:43:28；父提交 `4eedec91`（主线，PR #77 的合并提交）和 `f04799d8`（PR #78 的头）；树和 `f04799d8` 的相同；`merge.txt`）。合并那一段只留下外面记的退出码那一行（`pr-merge.txt`；gh pr merge 自己的输出是空的），合并这件事靠的是 `pr-merge.json` 和 git。PR 一共三个提交（`f04799d8`、`b21575cf`、`e7bf9ef2`），相对 `4eedec91` 改了 60 个文件：m35 里 54 个，其余是六个文档。
2. **合并后回测（在 `f095e31f` 的干净检出上，`16:43:50` 起跑、`16:47:34` 收）。** 全量 `478 passed, 11 subtests passed in 218.38s (0:03:38)`，rc=0（`pytest.txt`）；model_check `pass=15 fail=0`（`model-check.txt`）；三个文档守卫 `37 passed in 2.24s`（`doc-guards.txt`）；m35 入库的核对脚本 `verify-r39.sh` PASS（`verify.txt`）；m1 到 m35 十二个证据目录的清单都是 rc=0（`sums.txt`；名单沿用上一页——带清单的证据目录一共 47 个，其余 35 个由文档守卫里的 `evidence_checksums_test.py` 管，也在这一遍的 37 passed 里）；`POST-MERGE RESULT: PASS`（`driver.out`）。
3. **入库的验收清单没有重跑。** `scripts/`、`app/` 相对 `4eedec91` 的改动是 `[]`，清单和判据脚本所在的目录改了的文件数是 0（驱动自己算的，第 3 节）；清单在 `4eedec91` 上跑过两遍，都是 14 步一致（m35）。

产品代码、安装器、教程、判据脚本、测试都没动；这一页是第 44 轮第一笔（PR #79）的证据。合并记录（`merge.txt`）和读数都是脚本（`patches/mk36.py`）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。第一个提交的入库脚本是 `patches/build-50.sh`、文档脚本是 `patches/docs-r44a.py`、核对脚本是 `patches/verify-r40.sh`、提交说明是 `patches/msg-r44a.txt`；这一页在第二个提交里重出（第 4 节：只读审查和处置）。

## 1. 合并

合并提交 `f095e31f`（gh 记的 mergedAt 是 2026-12-12T21:43:28Z，就是当地的 16:43:28）；父提交是 `4eedec91`（主线，PR #77 的合并提交）和 `f04799d8`（PR #78 的头）；合并提交的树和 `f04799d8` 的相同——主线在 PR #77 合并之后没有别的改动。合并记录全文（提交、父提交、树、git log、gh 的那一份 json）在 `merge.txt`。

合并之后的回测在第 2 节；PR #78 自己的内容（证据页 m35、只读审查 review44-1 和复查 review44-2 的处置）见 `work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md`。

## 2. 合并后回测（都在合并提交的干净检出上）

游离检出 /tmp/bot-wt/r42pm78，在 `f095e31f` 上，跑之前 `git status --porcelain` 为空；驱动是 `patches/post-merge-78.sh`（作者的输出在 `driver.out`）。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。

| 项 | 结果 | 起跑时刻、负载（1、5、15 分钟） | 原件 |
|---|---|---|---|
| 全量 pytest（`scripts/tests`） | `478 passed, 11 subtests passed in 218.38s (0:03:38)`，rc=0 | `16:43:50`，`6.79 6.54 6.66` | `pytest.txt` |
| model_check | `pass=15 fail=0`，rc=0 | `16:47:29` | `model-check.txt` |
| 三个文档守卫 | `37 passed in 2.24s`，rc=0 | `16:47:30` | `doc-guards.txt` |
| 入库的核对脚本 `m35/patches/verify-r39.sh` | PASS：docs-r43e.py「已改 10、新加 4、已有 0」；docs-r43f.py「已改 7、新加 2、已有 0」；docs-r43g.py「已改 10、新加 2、已有 0」、再干跑「干跑 6 个文件；已改 0、新加 0、已有 12」；六个文档逐字节相同；m35 重出一样（197 行，54 个文件）；树外原件的核对 PASS | `16:47:32` | `verify.txt`、`verify/verify.out` |
| m1 到 m35 的清单 | 12 个目录 `sha256sum -c` 都是 rc=0（名单沿用上一页；其余 35 个带清单的目录由 `scripts/tests/evidence_checksums_test.py` 的 `test_every_manifest_verifies_inside_its_own_directory` 管） | — | `sums.txt` |

收尾时检出干净（`git status --porcelain` 为空），负载 `6.57 6.58 6.65`，`16:47:34`（`driver.out`）。合并提交的树和 `f04799d8` 的相同，所以这些数也就是 `f04799d8` 的数。

## 3. 验收清单没有重跑的依据

依据是这样一个更宽的事实：相对 `4eedec91` 的全部改动只有 m35 的 54 个文件和六个文档（共 60 个，`patches/mk36.py` 里有断言），验收清单、它调的脚本和演示脚本都不读这些。验收清单（m15 的 `scripts/accept.sh` 和演示脚本（`scripts/demo/demo-run.sh`）调到的脚本在这几个目录里：`m1-clean-install-2026-12-09`、`m1-main-path-2026-12-09`、`m15-wait-window-2026-12-09`、`m2-idle-look-2026-12-08`、`m2-ui-footprint-2026-12-08`、`m3-crash-recovery-2026-12-08`、`m3-fault-injection-2026-12-08`（演示脚本用的是 m1-clean-install、m1-main-path 下的两个库，其余是验收清单的）。这些目录相对 `4eedec91` 一个文件都没改（`patches/mk36.py` 里也有断言）。驱动开头自己算的只是其中四个路径——`scripts/ app/ 相对 4eedec91 的改动：[]`；`清单和判据脚本所在的目录相对 4eedec91 改了的文件数：0（0 就是清单不用重跑的依据）`（`driver.out` 的头两行；只读审查 review45-1 的 N2 指出它写窄了，驱动原件不改）。清单上一次整遍跑是 PR #77 合并之后在 `4eedec91` 上的两遍，都是 14 步一致、0 步不一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 `accept-run.sh`（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。

## 4. 只读审查（review45-1，在 `6db1ddb7` 上）

第一个提交 `6db1ddb7` 入库之后、合并之前派的只读审查（review-r45a，另一家厂商的模型，全新的小上下文；任务书 `reviews/review45-1-prompt.md`，sha16 `23176c050c06880f`，mtime `16:58:07`，13 行；结论 `reviews/review45-1.md`，118 行，sha16 `6e33da93c00fa047`，mtime `17:12:23`）。结论：**通过，阻塞 0 条、不阻塞 7 条**。

它核过的：m36 里 10 份输出和 /tmp/r43-run/postmerge78/ 的原件逐字节相同；`merge.txt` 和 git 一致；时间线自洽（合并 16:43:28，游离检出 16:43:47，全量 16:43:50 起跑，收 16:47:34）；在 `6db1ddb7` 的干净检出里重跑 `verify-r40.sh` PASS，三个文档守卫 37 passed，47 个带清单的目录 `sha256sum -c` 都是 rc=0；抽 10 组数回到原件都对。它没重跑的：全量 pytest、model_check 和回测的驱动（会把原件盖掉）。

| 条 | 它指出的 | 处置（第二个提交） |
|---|---|---|
| N1 | `patches/mk36.py` 读它自己那一笔的五个脚本时只认 /tmp/r44-run，「复现」一节和 `verify-r40.sh` 的头注释只写「要 /tmp/r43-run 在」——/tmp/r44-run 一清掉，干净检出里的核对就会失败（和 H-272 同一类） | 这一笔自己的脚本、说明和审查结论改成「/tmp/r44-run 里在就以它为准（只比对时要逐字节相同），不在就只用树里入库的那一份」；核对是 `patches/ext-test.py`（三种情形）；「复现」一节和 `verify-r41.sh` 的头注释写明。记 H-278、K-086（要落成文档守卫里的一条测试） |
| N2 |「验收清单不用重跑」的依据写窄了：驱动只查四个路径，清单还调 m3-crash-recovery、m2-idle-look、m3-fault-injection、m1-clean-install 下的脚本，演示脚本还用 m1-main-path 的（结论仍成立） | 第 3 节改成更宽的依据（全部改动只有 m35 和六个文档，清单不读它们），列出清单和演示脚本真正调到的脚本，`patches/mk36.py` 里有断言；驱动原件不改 |
| N3 | 四条幻觉日志里有三条的「何时」和「这一笔里白跑的」对不上盘上的时刻：那四次里三次出在 PR #78 合并之前，是第 43 轮收尾的事 | H-274、H-275、H-276 的「何时」改成「第 43 轮收尾……（记在第 44 轮第一笔）」；work/LOG.md 那一段的小标题改成「这一笔记下的四次」；第一个提交的说明和 `patches/docs-r44a.py` 的说明不回改，在这里记一句 |
| N4 | `pr-merge.txt` 里只有退出码那一行，说成「合并那一下的输出」过了头 | 第 1 节、文件表和 work/LOG.md 改成「只留下退出码那一行，gh pr merge 自己的输出是空的」 |
| N5 |「m1 到 m35 十二个证据目录」是沿用上一页的名单；带清单的目录一共 47 个 | 各处加半句「名单沿用上一页；其余 35 个由 `evidence_checksums_test.py` 管」 |
| N6 | 该记而没记的：拿 --help 当参数跑 docs-r43g.py 那一次；build-50 第一遍是过还是没过，盘上看不出来 | 并进 H-275；build-50 第一遍（16:55:28）也是 BUILD RESULT: PASS——作者在屏幕上看到的，输出文件被第二遍盖掉了；strict-a.txt 是第一遍的严跑输出（/tmp/r44-run），和第二遍的逐字节相同 |
| N7 | work/LOG.md 第一段没有点全入库的文件（pr-merge.json、driver.out、verify/verify.out、mk36.py 没点到；msg-r44a.txt 是提交说明，不是脚本）；PR 正文说「六个文档」，实际改了五个（KNOWN-ISSUES 没动） | 第一段重写；PR 正文改正 |

处置里新记的：H-277（这一笔里又白跑一次——在 JS 程序的第一行写了 Python 的 chr(96)）、H-278（N1）、H-279（在 JS 的 String.raw 模板里写了 bash 的 PIPESTATUS 取值，模板把它当成插值）；KNOWN-ISSUES 加 K-086、PLAN 加一行。第二个提交的入库脚本是 `patches/build-51.sh`、文档脚本是 `patches/docs-r44b.py`、核对脚本是 `patches/verify-r41.sh`、提交说明是 `patches/msg-r44b.txt`。

## 5. 没做的

- 入库的验收清单、演示 3 遍、20 单元没有重跑（这一笔和 PR #78 都没动代码、判据脚本和清单）。
- 主工作区还没有快进到 `f095e31f`（另一个会话的暂存区里还有文件）。
- K-086 还没有落成文档守卫里的测试（下一笔做）。
## 文件表

| 文件 | 是什么 |
|---|---|
| `merge.txt` | 合并记录（mk36.py 用 git 和 pr-merge.json 生成） |
| `pr-merge.json` | 合并之后读到的 gh pr view 78 的那一份 |
| `pr-merge.txt` | 合并那一段留下的退出码那一行（gh pr merge 78 --merge；gh 自己的输出是空的） |
| `driver.out` | post-merge-78.sh 的输出：回测的汇总行和裁决 |
| `pytest.txt` | 第 2 节的全量输出 |
| `model-check.txt` | 第 2 节的 model_check 输出 |
| `doc-guards.txt` | 第 2 节的三个文档守卫 |
| `verify.txt` | m35 入库的核对脚本 verify-r39.sh 在合并提交上的输出和退出码 |
| `verify/verify.out` | 它自己写的那一份汇总 |
| `sums.txt` | m1 到 m35 的 sha256sum -c（名单沿用上一页；带清单的目录一共 47 个，其余的由文档守卫管） |
| `patches/mk36.py` | 入库和写这一页（这一笔自己的脚本、说明和审查结论：原件在 /tmp/r44-run，不在时只用树里的这一份） |
| `patches/post-merge-78.sh` | 合并后回测的驱动（第 2 节；m35 收尾之后写的，核对脚本那一步用的是 m35 的 verify-r39.sh） |
| `patches/build-50.sh` | 第一个提交的入库脚本（在 f095e31f 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r40.sh` | 第一个提交的核对脚本：六个文档退回 f095e31f 的状态重放 docs-r44a.py，要和提交里的逐字节相同；m36 重出一样 |
| `patches/docs-r44a.py` | 第一个提交的文档脚本 |
| `patches/msg-r44a.txt` | 第一个提交的提交说明 |
| `reviews/review45-1.md` | 只读审查的结论（在 6db1ddb7 上；第 4 节；原件在 /tmp/r44-run/keep/，不在时只用树里的这一份） |
| `reviews/review45-1-prompt.md` | 只读审查的任务书 |
| `patches/ext-test.py` | N1 的核对：/tmp/r44-run 不在时改读树里入库的那一份（重出来的一样），里面的脚本被改过、回测的原件不在时拦下（三种情形） |
| `patches/docs-r44b.py` | 第二个提交的文档脚本 |
| `patches/build-51.sh` | 第二个提交的入库脚本（在 6db1ddb7 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r41.sh` | 第二个提交的核对脚本：六个文档退回 f095e31f，依次重放 docs-r44a.py、docs-r44b.py，要和提交里的逐字节相同；m36 重出一样；最后跑 ext-test.py |
| `patches/msg-r44b.txt` | 第二个提交的提交说明 |

## 复现

在这个提交的干净检出里（要 /tmp/r43-run 在——回测的原件和驱动都在它下面。这一笔自己的脚本、说明和审查结论的原件在 /tmp/r44-run 里：在就和树里入库的那一份逐字节比，不在就只用树里的——它清掉之后这里照样跑得通，`patches/ext-test.py` 核的就是这件事）：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的
bash work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/verify-r41.sh . /tmp/m36-verify   # 六个文档退回 f095e31f 的状态，依次重放 docs-r44a.py、docs-r44b.py，要和提交里的逐字节相同；m36 重出一样；最后跑一遍 ext-test.py
python3 work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/ext-test.py .   # /tmp/r44-run 不在、里面的脚本被改过、回测的原件不在，各会怎样（把 mk36.py 拷到临时目录里改了路径跑，几秒钟；不动检出里的文件）
bash work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/post-merge-78.sh f095e31f   # 第 2 节整个再跑一遍（约 5 分钟；会开游离检出 /tmp/bot-wt/r42pm78、写 /tmp/r43-run/postmerge78/——会把这一遍的原件盖掉，要留就先拷走）
```

m36 里的文件重出：`python3 work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/mk36.py .`（不带 --write 只比对）。

