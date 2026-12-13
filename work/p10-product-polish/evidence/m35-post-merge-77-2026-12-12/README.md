# m35 · PR #77 合并后的回测；入库的验收清单在合并提交上重跑

这一页是第 43 轮收尾（PR #78）的证据。合并记录（`merge.txt`）和读数都是脚本（`patches/mk35.py`）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。PR #77 一共六个提交：`e010848e`（m33 和文档）、`faa6dbdf`、`ae0bedae`（K-083 的改法和测试）、`a695af73`（m34 第一版和文档）、`a8f2b8ca`（只读审查的处置）、`63eea6ba`（复查的处置）。第一个提交 `e7bf9ef2` 之后做了只读审查（第 5 节），第二个提交 `b21575cf` 之后做了复查（5.1 节）；这一页在第三个提交里重出。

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

**原因二：跑着的时候驱动被原地重写了，收尾读乱（幻觉日志 H-267、H-268）。** 清单那一遍 `14:25:17` 起跑。作者先后改了两次：先 `cp -p` 另存第一版（`post-merge-77-first.sh`），再用 Python 的 `open(…, "w")` 把驱动原地重写成第二版——头注释里带着一个笔误 a8f2bca；`14:27:57` 又用 `sed -i` 把笔误补成 a8f2b8ca（两次相隔 11 秒：副本的 ctime 是 14:27:46，复查 review44-2 量的；打包恢复之后 ctime 会变，脚本不断言它）。原地进行重写，正在跑的 bash 手里那一份就换了内容；`sed -i` 是换文件（新的 inode），它手里一直是少 1 个字节的那一版（4858 个字节，入库的第二版是 4859 个）。bash 是边读边执行的：清单跑完（`14:47:58`）之后，它从第 43 行之后的读出位置（第 3792 个字节）接着读手里的那一版，那个位置落在裁决那一行的中间——`"$VRC"` 的引号前，VRC 的值就是第一版核对脚本留下的 `verify-r35 rc=1`，于是有了第 9 行那一句 `line 44: verify-r35 rc=1: command not found`；接着又把「验收清单起跑」和调用 `accept-run.sh` 的两行各执行了一遍。第二次调用被 `accept-run.sh` 拒了（目录里已经有跑过的记录，退出码 2），它那一句提示被驱动的重定向写进 `first/accept-driver.out`，把第一遍的那一份盖掉了；那一份只是 `run.out` 末四行的副本，内容还在。

所以第一遍的 `driver.out` 里：第 8 行（`14:25:17` 起跑）和清单自己的输出是那一遍的；第 11 行「验收清单：rc=2」记的是第二次被拒的那一次的退出码，不是清单的结果；第 9、10 行是读乱多出来的。清单自己的文件（`first/accept/run.out`、`first/accept/summary.txt`、`first/accept/driver.out`）没有被碰，是完整的（下表最后一行）。

这几句是实测和重放出来的。`patches/exp-rewrite.sh`（输出 `exp-rewrite.out`）在一个 6 行的小脚本上实测机制：趁 `sleep 2` 的时候原地进行重写，sleep 之后 bash 先执行到半截的一句（command not found），又把新文件里从「起跑」那一行起的几行执行了一遍；写成新文件再 `mv` 盖上来，不受影响。`patches/exp-rewrite-driver.py`（输出 `exp-rewrite-driver.out`）把这一份驱动的收尾重放一遍：按入库的两份驱动，把会动真文件的每一行换成等长的空操作（读出位置不变），趁第 43 行在跑的时候改脚本——原地写成少 1 个字节的那一版（情形 A），出第 9 行那一句和后面五行，和 `first/driver.out` 第 8 到 13 行一一对应；原地写成入库的第二版（情形 B）没有那一句报错；写成新文件再 `mv` 盖上来（情形 C）收尾只有一遍。只读审查的 N1（第 5 节）说按入库的两份重放不出第 9 行，差的就是那 1 个字节——第一稿在这里写的「先执行到半截的一句」当时并没有对这一份驱动重放过（H-268）。第二遍起跑之后没有再碰驱动文件（它的修改时刻就是上面那个）。

| 项 | 第一遍 |
|---|---|
| 全量 pytest | `478 passed, 11 subtests passed in 216.50s (0:03:36)`（`14:21:36` 起跑，负载 `5.93 5.93 5.80`；`first/pytest.txt`） |
| model_check | `pass=15 fail=0`（`14:25:13`；`first/model-check.txt`） |
| 三个文档守卫 | `37 passed in 2.25s`（`14:25:13`；`first/doc-guards.txt`） |
| m1 到 m34 的清单 | 11 个目录 `sha256sum -c` 都是 rc=0（`first/sums.txt`） |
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

## 5. 只读审查（review44-1，在 `e7bf9ef2` 上）

第一个提交 `e7bf9ef2` 入库之后、合并之前派的只读审查（review-r44a，另一家厂商的模型，全新的小上下文；任务书 `reviews/review44-1-prompt.md`，sha16 `60e231d7db9f73b6`，mtime `15:25:15`；结论 `reviews/review44-1.md`，112 行，sha16 `a54290af14614619`，mtime `15:53:39`）。结论：**通过，阻塞 0 条、不阻塞 5 条**。

它核过的：m35 里 31 个带来源的文件和原件逐字节相同；第二遍 PASS、两遍清单 14 步一致都有原件；抽 12 组数回到原件；文件表和目录一一对应；在干净检出里三个守卫 37 passed、十二个目录的清单、`verify-r37.sh` PASS；`verify-r35.sh` 在 `4eedec91` 上重跑，输出和 `first/verify.txt` 相同（它把这一步比的是什么说准了：红 9 条、27 passed 都成立，对不上的是七个变异各自的红数——脚本要的是第五个提交的 [0, 5, 5, 3, 1, 4, 1]，合并提交上是 [0, 5, 5, 3, 1, 1, 1]）；给 `patches/mk35.py` 解析清单的那一段喂了 5 个改坏的 run.out，都被拦下；把驱动逐行换成等长的空操作做重放。它没核的：全量 pytest 和验收清单没有重跑（要 key、要起界面）。

| 条 | 它指出的 | 处置（第二个提交） |
|---|---|---|
| N1 | 第一遍 `first/driver.out` 第 9 行那一句，按入库的两份驱动重放不出来（读出位置差 2 个字节）；README、H-267、PR 正文把成因写成了已查清 | 查清了：两份之间还有一版（原地重写的、少 1 个字节），见第 4 节；把中间那一版重建出来重放，六行全对上（`patches/exp-rewrite-driver.py`）；README 第 4 节和 H-267 改准，记 H-268；复查里它自己换了 10 种改法再核（5.1 节） |
| N2 | H-265 的「何时」写成「写第六个提交的脚本时」，和提交说明、脚本的修改时刻对不上 | 第二个提交里改成「写 PR #78 第一笔的脚本时」、记 H-269；复查 M1 指出这是照着弱的推断改的，第三个提交改回并写明（5.1 节） |
| N3 | 第一遍的 model_check、文档守卫、清单三项只有汇总行入库，原件还只在 /tmp | 三份原件补进来（`first/model-check.txt`、`first/doc-guards.txt`、`first/sums.txt`），第 4 节那张表的每一行都有原件 |
| N4 | 提交说明里「第 7 步 RESULT: PASS（42 秒）。」重复了一遍 | 不 amend（会换提交号，PR 正文里已经写了第一个提交的号）；记 H-270，第二个提交的说明里不重复 |
| N5 | work/LOG.md 合并那一句把「gh 报 MERGEABLE、CLEAN」写成既成事实，没写那一下没有留输出 | 那一句后面补「（那一下没有留输出文件）」；事实没有错，不进幻觉日志 |

它另记了一条可记可不记的：第二版驱动的头注释里「第五、六个提交把核对脚本换成 verify-r36.sh」不准（只有第六个提交换了），第 4 节已经说明并保留原样。

### 5.1 复查（review44-2，在 `b21575cf` 上）

第二个提交入库之后请的复查：还是 review-r44a 那一位（接着上一次的上下文），只核第二个提交；16:09:39 发的任务书 `reviews/review44-2-prompt.md`（sha16 `fd842001ec422313`，mtime `16:09:39`，12 行），结论 `reviews/review44-2.md`（89 行，sha16 `3fb6b3ef7aa6387c`，mtime `16:24:31`）。结论：**通过，阻塞 0 条、不阻塞 3 条**。

它核过的：N1 的答复——重放脚本是从入库的两份驱动出发的，三处替换和会话记录里第一条命令的原文一致；它从入库的两份重跑，输出相同。它自己换了 10 种改法再核（都是原地重写、读出位置都是第 3792 个字节）：只有落点之前少 1 个或 2 个字节能重放出那六行——少 1 个落在引号前的空格上（手里那一版），少 2 个落在引号上，出的是同一句；少 3 个、4 个是别的报错，多 1 个、2 个和改在落点之后的都不出那句。上一轮它只试了少 2 个，说的「差 2 个字节」漏了少 1 个那一种。N3、N4、N5 的处置对（`first/` 三份和原件逐字节相同；第一个提交说明里重复的那一句在模板里就有；work/LOG.md 合并那一句已经补上）。干净检出里 `verify-r38.sh` PASS（16:15:21–16:15:22）、十二个目录的 `sha256sum -c` 都是 rc=0、三个守卫 37 passed；抽 10 组数回到原件；第二个提交带来源的 7 个新文件和原件逐字节相同。它没核的：全量 pytest 和验收清单没有重跑；三次模板字符串失败里另外两次的时间看不到。

| 条 | 它指出的 | 处置（第三个提交） |
|---|---|---|
| M1 | H-265 的「何时」和 H-269 现在的说法不对：它上一轮的 N2 是拿这一笔脚本的修改时刻去推没落盘的失败，推错了；作者没有对照记录就照改 | 翻会话记录：能在记录里核到的一次（反引号那一次，Unterminated template）出在 14:08:36 到 14:18:43 之间、给第六个提交的页面脚本打补丁的时候，在合并之前——摘录在 `author/tpl-failure-b56.txt`（`patches/extract-tpl-failure.py` 从解出来的那一块里摘的；原件没有入库）；另两次不在解出来的那一块里，没有可核的记录。H-265 的「何时」改回并写明哪一次有记录；H-269 改成实际发生的事（编号不动）；这一节上面的 N2 那一行、work/LOG.md、PR 正文同步 |
| M2 | 「一分钟之后用 sed -i」不准：副本的 ctime 是 14:27:46，sed -i 是 `14:27:57`，相差 11 秒（H-267、H-268、work/LOG.md、PR 正文两处） | 都改成「11 秒之后」；第 4 节写明这个数是它量的、脚本不断言它；记 H-271 |
| M3 | `patches/mk35.py` 还读 /tmp/r39-run 里的审查结论和 /tmp/r38-run 里的 `accept-run.sh`，复现那一句和 `verify-r38.sh` 的头注释只写「要 /tmp/r43-run 在」——原件一清掉，干净检出里的核对就会失败 | `patches/mk35.py` 对树外的这几份原件改成「在就和树里入库的那一份逐字节比（修改时刻也比），不在就只用树里的」；复现那一句和 `verify-r39.sh` 的头注释写明；核对是 `patches/ext-test.py`（四种情形）；记 H-272 |

它另记了一条可记可不记的：`patches/mk35.py` 里一句注释还是旧说法「驱动先执行到半截的一句」，一并改准。

第三个提交的入库脚本是 `patches/build-49.sh`、核对脚本是 `patches/verify-r39.sh`、文档脚本是 `patches/docs-r43g.py`、提交说明是 `patches/msg-r43g.txt`（前两个提交的不动）。

## 6. 没做的

- 演示只跑 ×1（两遍都是）。演示 3 遍、20 单元这一轮没有重跑：PR #77 没动演示脚本和 soak 的判据（只动了上面那两个文件），第 42 轮在 `80aeb909` 上跑过的那两样还在 m33 里。
- 这一遍没有单独收界面截图：清单第 7 步自己看的三处（预设页、插件行、Bot 的预设下拉）只留了输出里的三行。
- 主工作区还没有快进到 `4eedec91`（另一个会话的暂存区里还有文件）。
- 第三个提交按约定不再单独复查（只读审查通过之后的处置提交，只动 m35 和三个文档；入库脚本和核对脚本照前两个提交的样子）。
- H-265 里三次失败中另两次的时间没有可核的记录（更早的会话块没有解出来），条目里只写能核到的那一次。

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
| `patches/build-47.sh` | 第一个提交的入库脚本（在 4eedec91 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r37.sh` | 第一个提交的核对脚本：六个文档退回 4eedec91 的状态重放 docs-r43e.py，要和提交里的逐字节相同；m35 重出一样 |
| `patches/docs-r43e.py` | 第一个提交的文档脚本 |
| `patches/msg-r43e.txt` | 第一个提交的提交说明（第 3 条末尾有一句重复——只读审查的 N4，没有回改） |
| `patches/post-merge-77.sh` | 合并后回测的驱动（第二遍；第 2、3 节） |
| `patches/post-merge-77-first.sh` | 合并后回测的驱动的第一版（第 4 节） |
| `patches/accept-run.sh` | 在干净检出上跑入库的验收清单的驱动（和第 42 轮用的同一份，没有改；原件在 /tmp/r38-run/，不在时只用树里的这一份） |
| `patches/exp-rewrite.sh` | 实测：正在跑的 bash 脚本被原地重写、被换文件，各会怎样（第 4 节） |
| `exp-rewrite.out` | 实测的输出（两种情形） |
| `first/model-check.txt` | 第一遍的 model_check 输出（只读审查 N3 之后补进来） |
| `first/doc-guards.txt` | 第一遍的三个文档守卫（同上） |
| `first/sums.txt` | 第一遍 m1 到 m34 的 sha256sum -c（同上） |
| `patches/exp-rewrite-driver.py` | 把这一份驱动的收尾重放一遍（第 4 节；只读审查 N1 的答复） |
| `exp-rewrite-driver.out` | 重放的输出（三种情形） |
| `reviews/review44-1.md` | 只读审查的结论（在 e7bf9ef2 上；第 5 节；原件在 /tmp/r39-run/keep/，不在时只用树里的这一份） |
| `reviews/review44-1-prompt.md` | 只读审查的任务书 |
| `patches/build-48.sh` | 第二个提交的入库脚本（在 e7bf9ef2 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r38.sh` | 第二个提交的核对脚本：六个文档退回 4eedec91，依次重放 docs-r43e.py、docs-r43f.py，要和提交里的逐字节相同；m35 重出一样 |
| `patches/docs-r43f.py` | 第二个提交的文档脚本 |
| `patches/msg-r43f.txt` | 第二个提交的提交说明 |
| `reviews/review44-2.md` | 复查的结论（在 b21575cf 上；5.1 节；原件在 /tmp/r39-run/keep/，不在时只用树里的这一份） |
| `reviews/review44-2-prompt.md` | 复查的任务书 |
| `author/tpl-failure-b56.txt` | 作者会话记录里「Unterminated template」那一次失败的摘录（5.1 节 M1 的依据；原件没有入库） |
| `patches/extract-tpl-failure.py` | 从会话记录里摘那一段的脚本 |
| `patches/build-49.sh` | 第三个提交的入库脚本（在 b21575cf 上跑；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名） |
| `patches/verify-r39.sh` | 第三个提交的核对脚本：六个文档退回 4eedec91，依次重放 docs-r43e.py、docs-r43f.py、docs-r43g.py，要和提交里的逐字节相同；m35 重出一样 |
| `patches/docs-r43g.py` | 第三个提交的文档脚本 |
| `patches/msg-r43g.txt` | 第三个提交的提交说明 |
| `patches/ext-test.py` | M3 的核对：树外的原件不在时改读树里入库的那一份（重出来的一样），在但不一样时拦下（四种情形） |

## 复现

在这个提交的干净检出里（要 /tmp/r43-run 在。两份审查结论和 `patches/accept-run.sh` 的原件在 /tmp/r39-run/keep/、/tmp/r38-run/ 下：在就和树里入库的那一份逐字节比，不在就只用树里的——它们清掉之后这里照样跑得通）：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的
bash work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/verify-r39.sh . /tmp/m35-verify   # 六个文档退回 4eedec91，依次重放 docs-r43e.py、docs-r43f.py、docs-r43g.py；m35 重出一样
bash work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/post-merge-77.sh 4eedec91   # 第 2、3 节整个再跑一遍（要 key；约 30 分钟；会开游离检出 /tmp/bot-wt/r42pm77、写 /tmp/r43-run/postmerge77/）
bash work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/exp-rewrite.sh /tmp/exp-rewrite.out   # 第 4 节的实测，几秒钟（在临时目录里做，不动别的文件）
python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/extract-tpl-failure.py   # 5.1 节 M1 的摘录重出一遍（要 /tmp/r43-run/decompress-b56.txt 在；写 /tmp/r43-run/tpl-failure-b56.txt）
python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/ext-test.py .   # M3：树外的原件不在、被改过各会怎样（把 mk35.py 拷到临时目录里改了路径跑，几秒钟；不动检出里的文件）
python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/exp-rewrite-driver.py work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/post-merge-77-first.sh work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/post-merge-77.sh /tmp/exp-rewrite-driver.out   # 第 4 节的重放，几秒钟（同上）
```

m35 里的文件重出：`python3 work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/patches/mk35.py .`（不带 --write 只比对）。

清单的驱动 `patches/accept-run.sh` 写死了 /tmp/bot-demo-047 下的 0.4.7 AppImage 和它的解包目录（squashfs-root）；上面跑清单那一条命令要它们在。

