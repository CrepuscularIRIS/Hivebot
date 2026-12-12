# m32 · PR #75 合并后的回测；第 41 轮第二次复查的结论和任务书

这一页（第 42 轮第一笔）记三样：PR #75 的合并记录（`patches/mk32.py` 用 git 和 gh 的输出生成）；合并之后的回测（作者在合并提交 `f00298eb` 的干净检出上跑的）；第 41 轮第二次复查（review-r41a，在 `df62f178` 上做的）的结论和任务书。回测的数、起止时刻、提交数都从输出文件和 git 里读。`reviews/` 的每个文件记了入库时的 sha256 前 16 位，重出这一页时核对；审查者原件的修改时间记在第 3、4 节（入库的是拷贝，修改时间不是原件的）。「合并前 MERGEABLE、CLEAN」是作者合并前在屏幕上看到的，没有留下输出文件。基座 DS-Bot 0.4.7（第三方开源）、界面主体、Chief、TEAM_TOOLS 是 DS-Bot 的；判据脚本、文档守卫、安装器、SuperAgent 插件、这一页是我们的。

## 1. PR #75 合并

1. **合并提交 `f00298eb`**（提交时刻 07:53:10，gh 记的 mergedAt 也是 07:53:10；父提交 `51523a64`（PR #74 的合并提交）和 `df62f178`（PR #75 的头）；树和 `df62f178` 的相同，`2445a6bc75bd`）。合并前核过：头是 `df62f178`，MERGEABLE、CLEAN。
2. **它并进来的是第 41 轮第一笔**（5 个提交，`9eb7fa4d` 到 `df62f178`）：PR #74 的合并记录和合并后的回测、第 40 轮验收清单留下的 20 张界面截图（m31）、m30 的一处用法行改正，以及两次审查的处置。只动文档和证据：相对 `51523a64`，`scripts/`、`app/` 一个字节没动（`driver.out` 第一行）。
3. git 和 gh 的原样输出在 `merge.txt`。

## 2. 合并后回测（都在 `f00298eb` 的干净检出上；07:54:52 起跑，07:58:35 收）

| 查什么 | 结果 | 文件 |
|---|---|---|
| 全量（`python3 -m pytest -q scripts/tests`） | `470 passed, 11 subtests passed in 218.90s (0:03:38)`；退出码 0 | `pytest.txt` |
| model_check | pass=15 fail=0；退出码 0 | `model-check.txt` |
| 三个文档守卫 | `37 passed in 2.28s`；退出码 0 | `doc-guards.txt` |
| m31 入库的核对脚本 `verify-r41.sh`（八个步骤：a、b、c、d 各先严跑再干跑，然后比五个文档、mk31 重出、还原） | PASS：`五个文档和提交里的逐字节相同`、`这一页和重出来的一样（136 行，50 个文件）`、`检出还原干净` | `verify-r41.out`、`verify.stdout` |
| 七个证据目录的清单（m1、m26 到 m31） | `sha256sum -c` 都是 rc=0 | `sums.txt` |

驱动的输出在 `driver.out`（第一行是「`scripts/ app/ 相对 51523a64 的改动：[]`」，末行是它的退出码）。**起跑时**：合并提交 f00298eb（PR #75；游离检出 /tmp/bot-wt/r41pm，跑之前 git status --porcelain 为空）；2026-12-12 07:54:52；负载 6.76 8.53 11.11。

**没有重跑的**：入库的验收清单、20 单元、演示。这一笔相对 `51523a64` 只动文档和证据，`scripts/`、`app/` 没动；那一遍合并后的回测（PR #74）在 m31。

## 3. 第 41 轮第二次复查（review-r41a，在 `df62f178` 上）

全文和任务书：`reviews/recheck41-2.md`、`reviews/recheck41-2-prompt.md`；结论 41 行，入库时的 sha256 前 16 位是 2baf011679e3f8e5、d3a9b776eb577dd0。结论原件的修改时间作者没有记下（拷贝时没 stat）。

不阻塞通过，阻塞 0 条、不阻塞 2 条（review-r41a；全文和任务书在 reviews/recheck41-2.md、reviews/recheck41-2-prompt.md）。复查的是 df62f178（cd8975ed..df62f178，14 个文件），检出审前审后都干净。

它核过：上次的 4 条都改对了（在拷贝里重跑 clone_source_test.py 是 39 passed、7 subtests，守卫 37 passed，合起来正是 76、7；README 不再引入库的文件，docs-r41c.py 只删了重复的那一行，c 严跑的输出不变；PR 正文上次指的两处已改）；verify-r41.sh 在 df62f178 的干净克隆上 PASS，八步的输出和作者的逐字节相同；用垫片试「同一个输出目录用第二次、mk31 失败」现在报 FAIL、退出码 1（新目录加垫片 FAIL，沿用目录不加垫片 PASS，拦住某一步的干跑 FAIL）；H-234、H-235 各栏属实，幻觉日志 235 行、分类加起来 235；work/LOG.md 新加的两段事实对，前 3100 行和 cd8975ed 逐字节相同，第 40 轮自己的那一段没被改；m31 重出干跑和 --write 都逐字节一样（136 行、50 个文件），reviews/ 两份和原件逐字节相同；PLAN 那一行和更新说明两条属实；守卫 37 passed；七个证据目录 sha256sum -c 都是 rc=0。

2 条不阻塞：(1) PR 正文里 df62f178 那一行和那一条核对排在 cd8975ed 前面，两处指不清——填复查结果的时候改正；(2) 入库的 build-41.sh 第 61 行行尾两句注释叠在一起（不影响执行）——第 42 轮第一笔改正（d4dee199）。

它没核的：全量、model_check、清单没有重跑；build-41.sh 整个脚本没有重跑（只单独试了 put()）；H-234、H-235「为什么」那一栏是作者自己的解释，只能核到和别处不矛盾。

## 4. 这一笔（PR #76）自己的只读审查

不阻塞通过，阻塞 0 条、不阻塞 5 条（review-r42a，在 0f8bbc7d 上；全文和任务书见本节末尾）。它只该动文档和证据，审到的也是：25 个文件全在文档和证据下，scripts/、app/ 0 个文件，19 个新文件都是 100644。

它核过：入库的 build-42.sh 从 d4dee199 整段重放，暂存出来的树和 0f8bbc7d 的逐字节相同；第一次入库带了 --strict-first；m31 的 verify-r41.sh（在 d4dee199 上）和 m32 的 verify-r42.sh（在 0f8bbc7d 上）在干净克隆里都 PASS，垫片让 mk32.py 失败时报 FAIL；m32 的十份来源文件和原件逐字节相同，mk32.py 干跑逐字节可复现；README 和四个文档里的数、时刻、路径逐个对过；用法行的文件名都对；work/LOG.md 只加 12 行、删 0 行；PLAN、ACCEPTANCE（八次、f00298eb、路径）、更新说明三条、幻觉日志 235 条分类合计 235 都对。

5 条不阻塞，都是说法上的出入：(1) README 文件表把 build-42.sh 的「四个文档」写成五个；(2) README 开头两句说过头（「都是作者跑的、在干净检出上出的」只对合并后回测成立；「数都从输出文件和 git 里读」不全对，起止时刻、提交数、合并前的状态是写死的）；(3) merge.txt 里写出来的命令和实际跑的差一个字符（日期格式），m31 是同一种写法；(4) PR 正文「核对（都在干净检出上）」名不副实——守卫和清单是在提交前的施工工作区里跑的；(5) build-42.sh 头注释「有一份不一样的就拒绝」说大了，只有 reviews/ 的两个文件会拒，patches/ 和输出文件会被 mk32.py --write 直接覆盖（它改了运行目录里的 docs-r42a.py 再重跑，脚本照常 PASS 并把不一样的文件暂存了进去）。

它没核的：全量、model_check、验收清单没有重跑（任务书不让；470 passed 等数是从输出文件读的）；「合并前 MERGEABLE、CLEAN」没有留下证据；「结论文件的修改时间是 07:51」无法核（第 41 轮的原件已被收尾脚本删掉——所以这一轮起原件不删、修改时间记在页里）。

处置在第三、四个提交：见 work/LOG.md 第 42 轮和 PR #76 正文。

全文和任务书：`reviews/review-1.md`、`reviews/review42-1-prompt.md`；结论 155 行，入库时的 sha256 前 16 位是 bca7df193a2d9de7、5f13839aa347970b；原件的修改时间是 08:36:24、08:10:55（2026-12-12，机器当地时间；原件在 /tmp/r42-review/ 下，收尾不删）。

## 文件表

| 文件 | 是什么 |
|---|---|
| pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt、verify.stdout、verify-r41.out、pr-merge.json | 合并后回测的输出和 gh 的输出：pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt 是 `post-merge-full.sh`、验收脚本之外的两次核对留下的；verify-r41.out、verify.stdout 是 m31 的核对脚本在这个合并提交上的输出；pr-merge.json 是 gh pr view 75 的输出 |
| merge.txt | 合并记录（mk32.py 用 git 和 pr-merge.json 生成） |
| reviews/ | recheck41-2.md（第 41 轮第二次复查的结论（review-r41a，在 df62f178 上））；recheck41-2-prompt.md（它的任务书）；review-1.md（这一页（PR #76 第二个提交，0f8bbc7d）的只读审查结论（review-r42a））；review42-1-prompt.md（它的任务书） |
| patches/ | build-42.sh（入库脚本（只读审查结论放进去之前先查目标路径；五个文档先退回基线再重放——第二个提交时是四个，第四个提交的文档脚本开始也改幻觉日志；patches/ 和输出文件按运行目录里的现状重出、会覆盖；提交之前先在一个一次性的干净检出里跑一遍核对脚本，第五个提交起））；docs-r42a.py（改文档的脚本）；docs-r42b.py（处置只读审查的文档脚本）；docs-r42c.py（第五个提交的文档脚本（更正入库的核对脚本））；mk32.py（入库和写这一页）；msg-r42a.txt（第二个提交的提交说明）；msg-r42a0.txt（第一个提交（m31 的 build-41.sh 注释改正）的提交说明）；msg-r42b.txt（第四个提交的提交说明）；msg-r42b0.txt（第三个提交（m31 的两处说法改正）的提交说明）；msg-r42c.txt（第五个提交的提交说明）；verify-r42.sh（核对文档脚本：从 d4dee199 按入库的顺序重放，五个文档要和提交里的逐字节相同） |

## 复现

在这个提交的干净检出里：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的
bash work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches/verify-r42.sh . /tmp/m32-verify   # 这一轮的四个文档从 d4dee199 重放（要 /tmp/r39-run、/tmp/r41-run、/tmp/r42-run 在；输出目录可以沿用）
```

