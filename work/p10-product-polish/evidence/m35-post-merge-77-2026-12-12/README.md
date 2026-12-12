# m35 · PR #77 合并后的回测；入库的验收清单在合并提交上重跑

这一页是第 43 轮收尾（PR #78）的证据。合并记录（`merge.txt`）和读数都是脚本（`patches/mk35.py`）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。PR #77 一共六个提交：`e010848e`（m33 和文档）、`faa6dbdf`、`ae0bedae`（K-083 的改法和测试）、`a695af73`（m34 第一版和文档）、`a8f2b8ca`（只读审查的处置）、`63eea6ba`（复查的处置）。

回测跑了两遍。第一遍（`14:21:36` 起跑）的裁决是 FAIL，有两个原因（第 4 节）：驱动是第六个提交之前写的（13:50，那时最新的核对脚本就是它调的那个），核对脚本那一步调的还是 `verify-r35.sh`（只适用于 `a8f2b8ca`），在合并提交上 FAIL；清单跑着的时候驱动被原地重写，收尾读乱了几行。回测的各项本身都过了。驱动只改了核对脚本那一处，整个再跑一遍（第二遍起跑之后没有再碰驱动文件）；下面第 2、3 节是第二遍的数（`14:50:58` 起跑）。

## 1. 合并

合并提交 `4eedec91`（gh 记的 mergedAt 是 2026-12-12T19:21:10Z，就是当地的 14:21:10）；父提交是 `80aeb909`（主线，PR #76 的合并提交）和 `63eea6ba`（PR #77 的头）；合并提交的树和 `63eea6ba` 的相同。合并之前那一刻（14:20:52）gh 报的是头 `63eea6ba`、MERGEABLE、CLEAN、base main，主线是 `80aeb909`——作者在屏幕上看到的，没有留下输出文件；这一页用的是合并之后读的那一份（`pr-merge.json`）。

scripts/、app/ 相对 `80aeb909` 的改动：`2 files changed, 153 insertions(+), 19 deletions(-)`——`scripts/tests/page_wait_test.py`、`scripts/tests/ui_footprint_goto_team_test.py`。产品代码（app/）没动；清单第 7 步用的判据脚本（`m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh`，在 work/ 的证据目录里）改了，是 K-083。合并记录全文（提交、父提交、树、git log、gh 的那一份 json）在 `merge.txt`。

## 2. 合并后回测（第二遍；都在合并提交的干净检出上）

游离检出 /tmp/bot-wt/r42pm77，在 `4eedec91` 上，跑之前 `git status --porcelain` 为空；驱动是 `patches/post-merge-77.sh`（第二版；作者的输出在 `driver.out`）。主工作区的暂存区里还有另一个会话的文件，所以不在主工作区里跑、也没有快进。

| 项 | 结果 | 起跑时刻、负载（1、5、15 分钟） | 原件 |
|---|---|---|---|
| 全量 pytest（`scripts/tests`） | `478 passed, 11 subtests passed in 217.79s (0:03:37)`，rc=0 | `14:50:58`，`6.33 7.14 6.86` | `pytest.txt` |
| model_check | `pass=15 fail=0`，rc=0 | `14:54:36` | `model-check.txt` |
| 三个文档守卫 | `37 passed in 2.27s`，rc=0 | `14:54:37` | `doc-guards.txt` |
| 入库的核对脚本 `m34/patches/verify-r36.sh` | PASS：docs-r43b.py「已改 10、新加 6、已有 0」；docs-r43c.py「已改 17、新加 2、已有 0」；docs-r43d.py「已改 11、新加 2、已有 0」，再干跑「干跑 6 个文件；已改 0、新加 0、已有 13」；六个文档和提交里的逐字节相同；m34 重出一样（139 行，59 个文件） | `14:54:40` | `verify.txt`、`verify/verify.out` |
| m1 到 m34 的清单 | 11 个目录 `sha256sum -c` 都是 rc=0 | — | `sums.txt` |

合并提交的树和 `63eea6ba` 的相同，所以这些数也应该和合并前在 `a8f2b8ca` 上预跑的那一遍一样（那时 `63eea6ba` 还没有提交；第 6 个提交只动 m34 和文档）：预跑是 `478 passed, 11 subtests passed in 216.40s (0:03:36)`，rc=0（`pre-merge-pytest.txt`；`13:51:45` 起跑，负载 `6.43 6.16 6.34`）。

## 3. 入库的验收清单在合并提交上整遍重跑（第二遍）

K-083 改的就是这份清单（m15 的 `scripts/accept.sh`）第 7 步用的判据脚本，所以合并之后整遍重跑。驱动是 `patches/accept-run.sh`：在同一个干净检出（`4eedec91`）上，带 key、起图形界面；第 11、12 步按新人走的路，clone 的是公开仓库当时的主干——`https://github.com/CrepuscularIRIS/Hivebot`，克隆到的提交是 `4eedec91`，就是合并提交。起跑 `14:54:41`、收 `15:18:25`（14 步自己的用时之和是 `23 分 41 秒`）；起跑时 Xvfb=0、负载 `7.85, 7.33, 7.00`，跑完后 Xvfb=0、负载 `6.99, 7.01, 6.92`（`accept/driver.out`）。

| 步骤 | rc（期望） | 和期望 | 用时（秒） | 结果那一行的后半 |
|---|---|---|---|---|
| `01-pytest` | 0（0） | 一致 | 218 | 478 passed, 11 subtests passed in 217.28s (0:03:37) |
| `02-fresh-boot` | 0（0） | 一致 | 139 | RESULT: PASS on DS-Bot 0.4.7（repo 4eedec91；试验目录 /tmp/r43-run/postmerge77/accept/trial） |
| `02b-settle` | 0（0） | 一致 | 11 |  |
| `03-startup-timing` | 0（0） | 一致 | 11 |  |
| `04-exit-code-4` | 4（4） | 一致 | 64 |  |
| `04b-settle` | 0（0） | 一致 | 31 |  |
| `05-crash-recovery` | 0（0） | 一致 | 148 | RESULT: PASS on DS-Bot 0.4.7（repo 4eedec91；试验目录 /tmp/r43-run/postmerge77/accept/trial） |
| `06-idle-look` | 0（0） | 一致 | 101 | RESULT: PASS on DS-Bot 0.4.7（repo 4eedec91；试验目录 /tmp/r43-run/postmerge77/accept/trial） |
| `07-ui-footprint` | 0（0） | 一致 | 42 | RESULT: PASS |
| `08-fresh-boot-fi` | 0（0） | 一致 | 123 | RESULT: PASS on DS-Bot 0.4.7（repo 4eedec91；试验目录 /tmp/r43-run/postmerge77/accept/trial-fi） |
| `09-provision-fi` | 0（0） | 一致 | 1 |  |
| `10-fault-injection` | 0（0） | 一致 | 107 | RESULT: PASS（11 项通过） |
| `11-clean-install-walk` | 0（0） | 一致 | 166 | 15:14:03 T+162.1 RESULT: PASS on DS-Bot 0.4.7（repo 4eedec9；Ubuntu 24.04.5 LTS；运行目录 … |
| `12-demo` | 0（0） | 一致 | 259 | [15:18:25 T+258.2s] RESULT: PASS on DS-Bot 0.4.7 × 1（repo 4eedec9；Ubuntu 24.04.5 LTS；运行目录 … |

`结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0 15:18:25`；`和期望一致的步骤：14；不一致的步骤：0`。原件：`accept/summary.txt`（14 步的结果）、`accept/run.out`（清单自己的输出）、`accept/driver.out`（起跑和收尾时的 Xvfb、负载）、`accept/accept-driver.out`（驱动的收尾那几行）。

第 7 步跟着整遍清单在界面上跑，RESULT: PASS，42 秒；改后的判据脚本头一回这样跑是第一遍（43 秒）。

## 4. 第一遍：裁决是 FAIL，有两个原因

第一遍用的驱动是 `patches/post-merge-77-first.sh`（`13:50:42` 写的：第五个提交之后、第六个提交之前，那时最新的核对脚本就是 `verify-r35.sh`）。它的前四项和清单都过了（下表）。

**原因一：核对脚本调错了（幻觉日志 H-266）。** 核对脚本那一步调的是 `verify-r35.sh`——第五个提交的核对脚本，比的是那一个提交的 m34（133 行 51 个文件），在合并提交上对不上，所以 `检出还原干净 VERIFY RESULT: FAIL verify-r35 rc=1`。这一步的输出在 `first/verify.txt`、`first/verify/verify.out`。第二版驱动的头注释里写的是「第五、六个提交把核对脚本换成 verify-r36.sh」，不准——只有第六个提交换了；那个文件第二遍跑完之后没有再动（它的修改时刻是一个证据），就不改了。

**原因二：跑着的时候驱动被原地重写了，收尾读乱（幻觉日志 H-267）。** 清单那一遍 `14:25:17` 起跑；`14:27:57` 作者把驱动改成第二版（第一版另存为 `post-merge-77-first.sh`）——是在原来的文件上重写，没有换文件；当时以为换了文件、正在跑的那一遍不受影响，没有核。bash 是边读边执行的：清单跑完（`14:47:58`）之后，正在跑的驱动从错的位置读了三行，就是 `first/driver.out` 的第 9 到 11 行——先执行到半截的一句（`verify-r35 rc=1: command not found`），又把「验收清单起跑」和调用 `accept-run.sh` 的两行各执行了一遍。第二次调用被 `accept-run.sh` 拒了（目录里已经有跑过的记录，退出码 2），它那一句提示被驱动的重定向写进 `first/accept-driver.out`，把第一遍的那一份盖掉了；那一份只是 `run.out` 末四行的副本，内容还在。

所以第一遍的 `driver.out` 里：第 8 行（`14:25:17` 起跑）和清单自己的输出是那一遍的；第 11 行「验收清单：rc=2」记的是第二次被拒的那一次的退出码，不是清单的结果；第 9、10 行是读乱多出来的。清单自己的文件（`first/accept/run.out`、`first/accept/summary.txt`、`first/accept/driver.out`）没有被碰，是完整的（下表最后一行）。

机制是事后实测的（`patches/exp-rewrite.sh`，输出 `exp-rewrite.out`）：一个 6 行的脚本在第 4 行 `sleep 2` 的时候改它——原地进行重写，sleep 之后 bash 先执行到半截的一句（command not found），又把新文件里从「起跑」那一行起的几行执行了一遍；写成新文件再 `mv` 盖上来，不受影响。第二遍起跑之后没有再碰驱动文件（它的修改时刻就是上面那个）。

| 项 | 第一遍 |
|---|---|
| 全量 pytest | `478 passed, 11 subtests passed in 216.50s (0:03:36)`（`14:21:36` 起跑，负载 `5.93 5.93 5.80`；`first/pytest.txt`） |
| model_check | `pass=15 fail=0` |
| 三个文档守卫 | `37 passed in 2.25s` |
| m1 到 m34 的清单 | 11 个目录都是 rc=0 |
| 入库的核对脚本 | `verify-r35.sh` FAIL（rc=1；逐行见下表） |
| 入库的验收清单整遍重跑（`14:25:17`–`14:47:58`；清单自己的输出，没被碰） | `和期望一致的步骤：14；不一致的步骤：0`，`结束时：app=0 engines=0 Xvfb :96=0（起跑时 0）`；克隆到的提交 `4eedec91`（`first/accept/`） |
| 驱动里「验收清单」那一项 | `rc=2`——第二次（被拒的）调用的退出码，读乱的结果；不是清单的结果 |

| `first/verify.txt` 里的各行（第一遍调错的那个核对脚本） | 结果 |
|---|---|
| `docs-r43b --strict-first` | rc=0；已写 6 个文件；已改 10、新加 6、已有 0 |
| `docs-r43c --strict-first` | rc=1；AssertionError: (9, '9 failed, 27 passed in 16.42s', {0: 0, 1: 5, 2: 5, 3: 3, 4: 1, 5: 1, 6: 1}) |
| `docs-r43c 再干跑` | rc=1；AssertionError: (9, '9 failed, 27 passed in 16.42s', {0: 0, 1: 5, 2: 5, 3: 3, 4: 1, 5: 1, 6: 1}) |
| `六个文档` | 六个文档和提交里的不一样 |
| `mk34 重出（第一次，只比对）` | 这一页和重出来的一样（139 行，59 个文件） |
| `mk34 重出` | rc=0；这一页和重出来的一样（139 行，59 个文件） |

合并之后这份清单在界面上跟着整遍跑了两遍（第一遍、第二遍），第 7 步两遍都是 RESULT: PASS（43 秒、42 秒）。

## 5. 没做的

- 演示只跑 ×1（两遍都是）。演示 3 遍、20 单元这一轮没有重跑：PR #77 没动演示脚本和 soak 的判据（只动了上面那两个文件），第 42 轮在 `80aeb909` 上跑过的那两样还在 m33 里。
- 这一遍没有单独收界面截图：清单第 7 步自己看的三处（预设页、插件行、Bot 的预设下拉）只留了输出里的三行。
- 主工作区还没有快进到 `4eedec91`（另一个会话的暂存区里还有文件）。

## 文件表

| 文件 | 是什么 |
|---|---|
| `merge.txt` | 合并记录（mk35.py 用 git 和 pr-merge.json 生成） |
| `pr-merge.json` | 合并之后读到的 gh pr view 77 的那一份 |
| `driver.out` | post-merge-77.sh（第二遍）的输出：回测的汇总行和验收清单那一遍的收尾 |
| `pytest.txt` | 第 2 节的全量输出 |
| `pre-merge-pytest.txt` | 合并前的预跑（a8f2b8ca 的干净检出上） |
| `model-check.txt` | 第 2 节的 model_check 输出 |
| `doc-guards.txt` | 第 2 节的三个文档守卫 |
| `verify.txt` | 入库的核对脚本 verify-r36.sh 在合并提交上的输出和退出码（第二遍） |
| `verify/verify.out` | 它自己写的那一份汇总 |
| `sums.txt` | m1 到 m34 的 sha256sum -c |
| `accept/summary.txt` | 第 3 节：清单 14 步的结果 |
| `accept/run.out` | 第 3 节：清单自己的输出 |
| `accept/driver.out` | 第 3 节：起跑和收尾时的 Xvfb、负载 |
| `accept/accept-driver.out` | 第 3 节：驱动的收尾 |
| `first/driver.out` | 第一遍驱动的输出（裁决是 FAIL：核对脚本调错；第 9 到 11 行是跑着的时候驱动被原地重写、收尾读乱的结果） |
| `first/pytest.txt` | 第一遍的全量输出 |
| `first/verify.txt` | 第一遍调错的 verify-r35.sh 的输出 |
| `first/verify/verify.out` | 它自己写的那一份汇总 |
| `first/accept/summary.txt` | 第一遍清单 14 步的结果 |
| `first/accept/run.out` | 第一遍清单自己的输出 |
| `first/accept/driver.out` | 第一遍起跑和收尾时的 Xvfb、负载 |
| `first/accept-driver.out` | 第一遍里被盖掉的那一份：只剩第二次（被拒的）调用的一句提示（H-267） |
| `patches/mk35.py` | 入库和写这一页 |
| `patches/build-47.sh` | 入库脚本（在 4eedec91 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r37.sh` | 核对文档脚本：六个文档退回 4eedec91 的状态重放 docs-r43e.py，要和提交里的逐字节相同；m35 重出一样 |
| `patches/docs-r43e.py` | 这一笔的文档脚本 |
| `patches/msg-r43e.txt` | 这一笔的提交说明 |
| `patches/post-merge-77.sh` | 合并后回测的驱动（第二遍；第 2、3 节） |
| `patches/post-merge-77-first.sh` | 合并后回测的驱动的第一版（第 4 节） |
| `patches/accept-run.sh` | 在干净检出上跑入库的验收清单的驱动（和第 42 轮用的同一份，没有改） |
| `patches/exp-rewrite.sh` | 实测：正在跑的 bash 脚本被原地重写、被换文件，各会怎样（第 4 节） |
| `exp-rewrite.out` | 实测的输出（两种情形） |

## 复现

在这个提交的干净检出里（要 /tmp/r43-run 在）：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的
bash work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/verify-r37.sh . /tmp/m35-verify   # 六个文档退回 4eedec91 重放 docs-r43e.py；m35 重出一样
bash work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/post-merge-77.sh 4eedec91   # 第 2、3 节整个再跑一遍（要 key；约 30 分钟；会开游离检出 /tmp/bot-wt/r42pm77、写 /tmp/r43-run/postmerge77/）
bash work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/exp-rewrite.sh /tmp/exp-rewrite.out   # 第 4 节的实测，几秒钟（在临时目录里做，不动别的文件）
```

m35 里的文件重出：`python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/mk35.py .`（不带 --write 只比对）。

