# m36 · PR #78（第 43 轮收尾）的合并记录和合并后的回测

一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：

1. **PR #78 合并。** 合并提交 `f095e31f`（gh 记的 mergedAt 是 2026-12-12T21:43:28Z，就是当地的 16:43:28；父提交 `4eedec91`（主线，PR #77 的合并提交）和 `f04799d8`（PR #78 的头）；树和 `f04799d8` 的相同；`merge.txt`）。合并那一下的输出留在 `pr-merge.txt`。PR 一共三个提交（`f04799d8`、`b21575cf`、`e7bf9ef2`），相对 `4eedec91` 改了 60 个文件：m35 里 54 个，其余是六个文档。
2. **合并后回测（在 `f095e31f` 的干净检出上，`16:43:50` 起跑、`16:47:34` 收）。** 全量 `478 passed, 11 subtests passed in 218.38s (0:03:38)`，rc=0（`pytest.txt`）；model_check `pass=15 fail=0`（`model-check.txt`）；三个文档守卫 `37 passed in 2.24s`（`doc-guards.txt`）；m35 入库的核对脚本 `verify-r39.sh` PASS（`verify.txt`）；m1 到 m35 十二个证据目录的清单都是 rc=0（`sums.txt`）；`POST-MERGE RESULT: PASS`（`driver.out`）。
3. **入库的验收清单没有重跑。** `scripts/`、`app/` 相对 `4eedec91` 的改动是 `[]`，清单和判据脚本所在的目录改了的文件数是 0（驱动自己算的，第 3 节）；清单在 `4eedec91` 上跑过两遍，都是 14 步一致（m35）。

产品代码、安装器、教程、判据脚本、测试都没动；这一页是第 44 轮第一笔（PR #79）的证据。合并记录（`merge.txt`）和读数都是脚本（`patches/mk36.py`）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。这一笔的入库脚本是 `patches/build-50.sh`、文档脚本是 `patches/docs-r44a.py`、核对脚本是 `patches/verify-r40.sh`、提交说明是 `patches/msg-r44a.txt`。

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
| m1 到 m35 的清单 | 12 个目录 `sha256sum -c` 都是 rc=0 | — | `sums.txt` |

收尾时检出干净（`git status --porcelain` 为空），负载 `6.57 6.58 6.65`，`16:47:34`（`driver.out`）。合并提交的树和 `f04799d8` 的相同，所以这些数也就是 `f04799d8` 的数。

## 3. 验收清单没有重跑的依据

驱动开头自己算了两样（`driver.out` 的头两行）：`scripts/ app/ 相对 4eedec91 的改动：[]`；`清单和判据脚本所在的目录相对 4eedec91 改了的文件数：0（0 就是清单不用重跑的依据）`。K-083 改的判据脚本和清单本身都在这三个目录里，所以清单在这一笔上重跑，跑的还是 `4eedec91` 上跑过的同一样东西——那两遍都是 14 步一致、0 步不一致（m35 的第 3 节和第 4 节）。要重跑的话，用 m35 入库的 `accept-run.sh`（要 key、要起界面，约 25 分钟；用法见 m35 的 README「复现」）。

## 文件表

| 文件 | 是什么 |
|---|---|
| `merge.txt` | 合并记录（mk36.py 用 git 和 pr-merge.json 生成） |
| `pr-merge.json` | 合并之后读到的 gh pr view 78 的那一份 |
| `pr-merge.txt` | 合并那一下的输出（gh pr merge 78 --merge；这一回留了文件） |
| `driver.out` | post-merge-78.sh 的输出：回测的汇总行和裁决 |
| `pytest.txt` | 第 2 节的全量输出 |
| `model-check.txt` | 第 2 节的 model_check 输出 |
| `doc-guards.txt` | 第 2 节的三个文档守卫 |
| `verify.txt` | m35 入库的核对脚本 verify-r39.sh 在合并提交上的输出和退出码 |
| `verify/verify.out` | 它自己写的那一份汇总 |
| `sums.txt` | m1 到 m35 的 sha256sum -c |
| `patches/mk36.py` | 入库和写这一页 |
| `patches/post-merge-78.sh` | 合并后回测的驱动（第 2 节；m35 收尾之后写的，核对脚本那一步用的是 m35 的 verify-r39.sh） |
| `patches/build-50.sh` | 这一笔的入库脚本（在 f095e31f 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r40.sh` | 这一笔的核对脚本：六个文档退回 f095e31f 的状态重放 docs-r44a.py，要和提交里的逐字节相同；m36 重出一样 |
| `patches/docs-r44a.py` | 这一笔的文档脚本 |
| `patches/msg-r44a.txt` | 这一笔的提交说明 |

## 复现

在这个提交的干净检出里（要 /tmp/r43-run 在——回测的原件和驱动都在它下面）：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的
bash work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/verify-r40.sh . /tmp/m36-verify   # 六个文档退回 f095e31f 的状态重放 docs-r44a.py，要和提交里的逐字节相同；m36 重出一样
bash work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/post-merge-78.sh f095e31f   # 第 2 节整个再跑一遍（约 5 分钟；会开游离检出 /tmp/bot-wt/r42pm78、写 /tmp/r43-run/postmerge78/——会把这一遍的原件盖掉，要留就先拷走）
```

m36 里的文件重出：`python3 work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/patches/mk36.py .`（不带 --write 只比对）。

