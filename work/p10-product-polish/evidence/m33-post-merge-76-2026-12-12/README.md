# m33 · PR #76 合并后的回测；第 42 轮第三次复查的结论和任务书；闸和来源清单两道核对的实测

这一页是第 43 轮第一笔（PR #77）的证据。合并记录（`merge.txt`）和读数都是脚本（`patches/mk33.py`）从输出文件和 git 里读出来的；每一节写明是在哪里、由谁跑的。

## 1. PR #76 合并

合并前 gh 报的是 MERGEABLE、CLEAN——作者合并前在屏幕上看到的，没有留下输出文件。合并之后 gh 记下的状态在下面 merge.txt 的末尾。

```
PR #76（第 42 轮第一笔）的合并记录。mk33.py 生成。前几行的时刻是机器当地时间（EST，UTC-5）；git log 那一行带着提交自己的时区（合并提交是 +08:00），换算过来才是当地时间。
合并提交：80aeb909f321ecd367be4f632e67b969d3ce6cf3（提交时刻 2026-12-13T00:15:40+08:00，就是当地的 11:15:40；gh 记的 mergedAt 是 2026-12-12T16:15:41Z，就是 11:15:41）
父提交：f00298eb0064161ffffae6766dcb68ad17d04192（main，PR #75 的合并提交 f00298eb）、a9c0ee395ebd34061c397afbd6f8b44bb74d6e56（PR #76 的头 a9c0ee39）
树：83ff1c7c926f98ad2fd0285648c3836a9c700834（合并提交）、83ff1c7c926f98ad2fd0285648c3836a9c700834（a9c0ee39）；相同
scripts/、app/ 相对 f00298eb 的改动：没有（git diff --stat 为空）
```
$ git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 4 80aeb909
80aeb909 f00298eb a9c0ee39 12-13 00:15:40 Merge pull request #76 from CrepuscularIRIS/p10-r42-log
a9c0ee39 aaaacc1e 12-12 11:00:41 第 42 轮第一笔（8/8）：第二次复查 5 条不阻塞的处置；来源清单的核对换成真能拦住的，闸的实测加到六条路
aaaacc1e 2c286ca7 12-12 10:16:28 第 42 轮第一笔（7/7）：复查 6 条不阻塞的处置；文件表补回三个文件，入库脚本的闸加 trap
2c286ca7 f299eb47 12-12 08:58:25 第 42 轮第一笔（6/6）：入库的验收清单在 f00298eb 上重跑（14 步一致）；这一遍的 20 张界面截图入 m32
```
gh pr view 76 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName：
```
{"baseRefName":"main","headRefOid":"a9c0ee395ebd34061c397afbd6f8b44bb74d6e56","mergeCommit":{"oid":"80aeb909f321ecd367be4f632e67b969d3ce6cf3"},"mergedAt":"2026-12-12T16:15:41Z","number":76,"state":"MERGED"}
```
```

## 2. 合并后回测（都在 `80aeb909` 的干净检出上；11:16:53 起跑，11:20:33 收）

| 核对 | 在哪里跑的 | 结果 |
|---|---|---|
| 全量 `python3 -m pytest -q -p no:cacheprovider scripts/tests` | 游离检出 `/tmp/bot-wt/r42pm`（跑之前 git status --porcelain 为空）；驱动是作者写的 post-merge-full.sh，输出 `pytest.txt` | `470 passed, 11 subtests passed in 216.39s (0:03:36)`，退出码 0 |
| `scripts/tests/model_check_test.sh` | 同上；`model-check.txt` | pass=15 fail=0，退出码 0 |
| 三个文档守卫 | 同上；`doc-guards.txt` | `37 passed in 2.20s`，退出码 0 |
| m32 入库的 `verify-r42.sh`（十二步） | 游离检出 `/tmp/bot-wt/r42p`（同一个合并提交的另一个干净检出；作者手敲的命令，stdout 在 `verify.stdout`）；输出 `verify-r42.out` | PASS：十二步都 rc=0；五个文档和提交里的逐字节相同；m32 逐字节重出 186 行 66 个文件；检出还原干净 |
| m31 入库的 `verify-r41.sh`（八步） | 同上；`verify-r41.out` | 八步都 rc=0、m31 逐字节重出；只有「五个文档和提交里的不一样」、整遍 FAIL——预期：那个脚本只适用于文档停在第 41 轮状态的提交 |
| m1、m26 到 m32 八个证据目录 `sha256sum -c` | 同上；`sums.txt` | 都是 rc=0 |

起跑时负载 6.37；收的时候检出还是干净的（`driver.out`）。入库的验收清单没有重跑：第 42 轮在 `f00298eb` 上跑过 14 步一致（m32 的 `accept/`），而 PR #76 没动 `scripts/`、`app/`。20 单元见 2b。

## 2b. 20 单元在合并提交上重跑（第 43 轮；11:21:04 起跑，11:32:19 收）

AC-5 的 20 单元（`m3-soak-20-2026-12-08/scripts/soak-20.sh`，无界面引擎，DS-Bot 0.4.7）在 `80aeb909` 的干净检出 `/tmp/bot-wt/r42pm` 上重跑（驱动是作者写的 soak-b.sh，和第 38 轮那遍同一个；上一次是第 37 轮在 `9a737779` 上，PR #74、#75、#76 三次合并之后都没有重跑）。20 个单元都是 OK（crash 2 次、graceful-stop 1 次、normal 17 次）；六项汇总都是 0：`fresh-boot=0 soak=0 health-check=0 no-echo=0 chief-native=0 authorship=0`；`SOAK RESULT: PASS`，退出码 0。收引擎那一行：`launcher=1719838 alive=no state.lock=已清 engines=0（应为 no 已清 0；收之前数到 1 个，应不少于 1）`。3 次会话段轮转都成了（Chief 换段之后插件 0.5 秒左右跟上）；第 2 次轮转的头一次尝试被拒（11:28:29，日志写「轮转第 1 次没成」：`bot/refused`：「Wait for the current turn to finish before starting a new part」——K-023 说的就是它：/new-part 只在 Bot 空闲时可用），11:28:40 重试成了。脚本自己的汇总：`11:32:17 汇总：20 个单元里 20 个通过；引擎启动 4 次；轮转 3 次；总耗时 530.8 秒；正常单元耗时中位数 11.3 秒（前 6 个 14.2 秒，后 6 个 9.8 秒）；正常退出后自动续跑 1/1，崩溃后出现暂停的委派 2/2；state.json 2242 → 3294 字节；会话目录 2 → 5；插件库 {"kv":2,"trigger":2,"disposition":2,"thread":1,"ticket":0,"decision":2,"outbox":0,"trigger_thread":2,"effect":0} → {"kv":2,"trigger":23,"disposition":23,"thread":3,"ticket":0,"decision":23,"outbox":0,"trigger_thread":23,"effect":0}`。起跑和收尾时 Xvfb 都是 0。原件在 `soak/`（soak.out、driver.out）；试验目录 /tmp/r42-run/soak20（约 219M：soak-out/、home）没有入库。

## 3. 第 42 轮第三次复查（review-r42b，在 `a9c0ee39` 上）

**通过——阻塞 0 条、不阻塞 3 条。** 上次 5 条的处置都到位了：来源清单的核对换成拿目录对清单，复查者自己做的四种变异（拿掉另一行、改坏的副本带 --write、往 patches/ 多放一个文件、挪走一个文件）都拦住；H-242 改成第六个提交；gate-test.sh 照原样再跑不再碰入库的那一份（63 秒，十二行和入库的相同；入库的 gate-test.txt、gate-test-rerun.txt、src-check/out.txt 的 sha16 前后没变；/tmp/bot-wt 下没留下目录）；verify-r42.sh 在 a9c0ee39 的干净克隆上 PASS（十二步）；守卫 37 passed、八个目录 rc=0；PR 正文的空行去掉了；幻觉日志 253 行无重复、分类加起来对。不阻塞的 3 条：

1. 「在哪个检出里跑的当时没有记下来」不准。那两遍的驱动脚本里记着：d4dee199 那遍是 run-b1b.sh 第 10 到 12 行（游离检出 /tmp/bot-wt/r42p，打 dirty 计数，再跑 verify-r41.sh）；0f8bbc7d 那遍是 run-b2.sh 第 7 到 8 行（同一个检出里 fetch、checkout、打 dirty 计数，再跑 verify-r42.sh）。没留下的只是驱动自己的 stdout。这句话出现在 PR 正文第 27、32 行，work/LOG.md「处置（第八个提交）」第 (4) 条，H-252 的后果一栏。
2. gate-test.sh 两处小毛病：它在 run.log 里等 go，但 go 写在 verify-precommit.out 里，六条信号路每条都空等满 10 秒（结果不受影响）；「只清自己这一次建出来的」是按「比跑之前多出来的」算的，别的会话恰好同时新开一个 verify-tmp.* 会被当成自己的删掉。
3. 入库的 src-check.txt 过没过期没有断言：入库脚本里那一行对不上也不停，只是少打一行（现在两者一致，6fa39491d2c093ae）。

它没核的：作者提交之后那一遍 verify、在干净检出上重跑的 gate-test.sh 和 src-check.sh 没留输出（它自己重跑的结果一样）；H-253 的第一版没有重演；f299eb47 那一遍 verify 还是重跑不了；全量和验收清单没跑。

全文和任务书：`reviews/recheck42-3.md`、`reviews/recheck42-3-prompt.md`；结论 64 行，入库时的 sha256 前 16 位是 353bfa514e396b1f、a2a6806d5d50fe63；原件的修改时间是 11:14:10、11:03:13。

3 条不阻塞的处置就在这一笔（按合并前的约定，PR #76 合并之后不再为不阻塞的意见另开提交）：(1)「在哪个检出里跑的当时没有记下来」不准——PR 正文在合并前已经照实改了，work/LOG.md 和 H-252 里的同一句在这个提交改准（H-254）；(2)`patches/gate-test.sh` 的两处改掉（等 go 等的是核对脚本自己的输出；只清这个临时小仓自己登记的那个 worktree），表重出，见第 4 节（H-255）；(3) 入库脚本里 src-check 那一行改成对不上就停（`patches/build-43.sh` 第 3b 步，H-256）。

## 4. 闸的六条路和来源清单的变异（这一笔的入库脚本）

把这一笔入库脚本里「提交之前先核对」那一段原样拿出来（改前的取自 `2c286ca7` 的 m32 入库脚本，改后的取自 `patches/build-43.sh`），在临时小仓里配六种核对脚本各跑一遍（`patches/gate-test.sh`；原件 `gate-test.txt`）。和 m32 第 6 节那一张相比改了两处：等 go 的文件改对（上一版在 run.log 里等，go 其实写在核对脚本自己的输出里，六条信号路各空等 10 秒）；只清这个临时小仓自己登记的那个 worktree（上一版按「比跑之前多出来的」算，别的会话恰好同时新开的会被当成自己的）。整遍 `2.1`（上一版 63 秒）。

```
对照提交 2c286ca7（改前，没有 trap；取自它的 m32 入库脚本）；改后取自 /tmp/r43-run/build-43.sh（9 行）。2026-12-12 11:33:55 跑的；每一条都是新开的临时小仓。
rc 是那一段的退出码；worktree 条数是临时小仓里 git worktree list --porcelain 的条数（起跑前 → 收尾后）；「留下的」是这个临时小仓自己登记、收尾后还在的那个；暂存的树看 git write-tree 前后。
old pass：通过；worktree 回到 1；自己登记的、收尾后还在的 worktree 0；暂存的树前后相同；用时 0.1s；最后一步 BLOCK-DONE
old early-exit：不过（rc=1）；worktree 留下（1 → 2）；自己登记的、收尾后还在的 worktree 1；暂存的树前后相同；用时 0.1s；最后一步 提交前核对：FAIL
old missing：不过（rc=1）；worktree 留下（1 → 2）；自己登记的、收尾后还在的 worktree 1；暂存的树前后相同；用时 0.1s；最后一步 提交前核对：FAIL
old sigterm：不过（rc=143）；worktree 留下（1 → 2）；自己登记的、收尾后还在的 worktree 1；暂存的树前后相同；用时 0.1s；最后一步
old sigint：不过（rc=130）；worktree 留下（1 → 2）；自己登记的、收尾后还在的 worktree 1；暂存的树前后相同；用时 0.1s；最后一步
old sigkill：不过（rc=137）；worktree 留下（1 → 2）；自己登记的、收尾后还在的 worktree 1；暂存的树前后相同；用时 0.1s；最后一步
new pass：通过；worktree 回到 1；自己登记的、收尾后还在的 worktree 0；暂存的树前后相同；用时 0.1s；最后一步 BLOCK-DONE
new early-exit：不过（rc=1）；worktree 回到 1；自己登记的、收尾后还在的 worktree 0；暂存的树前后相同；用时 0.1s；最后一步 检出不干净
new missing：不过（rc=1）；worktree 回到 1；自己登记的、收尾后还在的 worktree 0；暂存的树前后相同；用时 0.1s；最后一步 bash: /tmp/bot-wt/verify-tmp.Pvapn7/work
new sigterm：不过（rc=143）；worktree 回到 1；自己登记的、收尾后还在的 worktree 0；暂存的树前后相同；用时 0.1s；最后一步 Terminated
new sigint：不过（rc=130）；worktree 回到 1；自己登记的、收尾后还在的 worktree 0；暂存的树前后相同；用时 0.1s；最后一步
new sigkill：不过（rc=137）；worktree 留下（1 → 2）；自己登记的、收尾后还在的 worktree 1；暂存的树前后相同；用时 0.1s；最后一步
收尾：十二个临时小仓都删了；别的会话的 verify-tmp.*、gate-tmp.* 没碰；整遍用时 2.1s
```

读法和 m32 第 6 节一样：改后在「核对脚本在建 verify.out 之前退出」「核对脚本不存在」「跑到一半被 SIGTERM、SIGINT（Ctrl-C）、SIGKILL」五条路上都留下一个 worktree；改后只有 SIGKILL 那条路收不了，其余五条路都回到起跑前的条数，该不过的照样不过，暂存的树十二次前后都相同。入库的那一份做好之后又照跑一遍，old / new 十二行规范化后逐行相同（`gate-test-rerun.txt`）。

来源清单的核对（H-248 那一种）：拿 m33 里入库的 `patches/mk33.py` 做一个拿掉来源清单一行的副本，干跑 rc=1、断言信息是「目录里有、来源清单里没有的文件」；没改过的 rc=0（`patches/src-check.sh`；原件 `src-check.txt`）。入库脚本每跑一遍都重做这个变异，拦不住就停；入库的 `src-check.txt` 里记的 mk33.py 的 sha256 前 16 位要和入库的那一份相同，对不上也停。

## 文件表

| 文件 | 是什么 |
|---|---|
| pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt、verify.stdout、verify-r42.out、verify-r41.out、pr-merge.json | 合并后回测的输出（不在 soak/ 下的那一些）：前三个和 driver.out 是 post-merge-full.sh 在 `/tmp/bot-wt/r42pm` 上留下的（driver.out 是驱动的 stdout）；sums.txt、verify.stdout、verify-r42.out、verify-r41.out 是作者在 `/tmp/bot-wt/r42p` 上手敲命令留下的；pr-merge.json 是 gh pr view 76 的输出 |
| merge.txt | 合并记录（mk33.py 用 git 和 pr-merge.json 生成） |
| soak/ | 20 单元在合并提交上重跑的原件：soak.out（soak-20.sh 自己的输出，81 行）、driver.out（驱动的 stdout，起跑和收尾两行）；试验目录没有入库 |
| gate-test.txt | 第 4 节那张表的原件：`patches/gate-test.sh` 的输出（入库脚本的闸在六条路上的收尾，改前、改后各一遍） |
| gate-test-rerun.txt | 入库之后又照跑了一遍 `patches/gate-test.sh` 的输出（没带 --freeze；最后一行是它自己和入库那一份的比较） |
| src-check.txt | `patches/src-check.sh` 的输出：拿入库的 mk33.py 做变异，看来源清单的核对拦不拦得住 |
| reviews/ | recheck42-3.md（第 42 轮第三次复查的结论（review-r42b，在 a9c0ee39 上））；recheck42-3-prompt.md（它的任务书） |
| patches/ | build-43.sh（入库脚本（只读审查结论放进去之前先查目标路径；五个文档先退回基线再重放；闸的六条路和来源清单的变异每跑一遍都重做；提交之前先在一个一次性的干净检出里跑一遍核对脚本））；docs-r43a.py（第一个提交的文档脚本）；gate-test.sh（入库脚本的「提交之前先核对」那一段在六条路上的收尾，改前（2c286ca7）、改后各跑一遍（输出 gate-test.txt；默认只写自己的输出目录，带 --freeze 才拷到入库的那一份））；mk33.py（入库和写这一页）；msg-r43a.txt（第一个提交的提交说明）；src-check.sh（来源清单核对的变异实跑：拿入库的 mk 脚本做一个拿掉来源清单一行的副本，干跑必须断言（输出 src-check.txt））；verify-r43.sh（核对文档脚本：从 80aeb909 按入库的顺序重放，五个文档要和提交里的逐字节相同） |

## 复现

在这个提交的干净检出里（第 43 轮回测用的是 /tmp/bot-wt/r42pm，核对脚本用的是 /tmp/bot-wt/r42p）：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的
bash work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/patches/verify-r43.sh . /tmp/m33-verify   # 这一轮的五个文档从 80aeb909 重放（要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在）
bash work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/patches/gate-test.sh . 2c286ca7   # 第 4 节那张表照跑一遍，只写 /tmp/r43-run/gate-test-run/，末行应当是「规范化后相同」
bash work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/patches/src-check.sh . work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/patches/mk33.py   # 来源清单的变异，末行应当是「结论：拦住了」
```

