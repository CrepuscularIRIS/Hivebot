你在审一个 GitHub 上的 PR，只读，不改任何东西、不启动 DS-Bot。请用中文写结论。

## 背景
仓库 CrepuscularIRIS/Hivebot（本机克隆在 /home/lingxufeng/bot，只许读）。基线 main 的提交是 08b0d635。要审的是分支 p10-r38-clone-source（PR #70），提交区间 08b0d635..分支头（4 个提交：3daccf77、d22d100f、d51fd512，和其后的一个小提交——只改证据页 m26 的 README、SHA256SUMS，收进这份任务书）。
先自己建一个只读的检出：`git -C /home/lingxufeng/bot fetch origin` 之后 `git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r38-review origin/p10-r38-clone-source`（审完 `git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r38-review`）。不要碰 /tmp/bot-wt/r38、r38m，主工作区里没提交的改动，/tmp/r38-*、/tmp/bot-r38-*，和任何凭证文件（app/ui/.env 不读）。
**一开始就建 /tmp/r38-review/review.md，每一步都往里写**（上下文用完也要留下结论）。

这个 PR 做的事：修两条上一轮记下的缺陷。K-075：验收清单的第 11 步（干净安装实走）和第 12 步（演示）合并前克隆的是公开仓库当时的主干，测不到被测提交；现在清单默认把被测的检出交给这两步。K-078：20 单元判据收尾打印的引擎个数是全机器口径；现在只数这一遍自己起的。产品代码、安装器、教程没动。
证据目录：work/p10-product-polish/evidence/m26-clone-source-2026-12-11/（有 README）。文档：docs/product/（ACCEPTANCE.md、KNOWN-ISSUES.md、AI-HALLUCINATION-LOG.md）、docs-public/RELEASE-NOTES.md、work/p10-product-polish/PLAN.md、work/LOG.md 最后一节。

## 请核这些（每条写明你实际做了什么、看到了什么；没核的就说没核）
1. **说法对证据**：m26 的 README、ACCEPTANCE 里这一轮加的几句（复跑人那一句、20 单元那一行、验收清单那一行）、RELEASE-NOTES 最上面一节、KNOWN-ISSUES 的 K-075、K-078 两行、work/LOG.md 最后一节里的数（404 passed、213.96s、pass=15 fail=0、27 项、12 failed 7 passed、20/20、621.4 秒、7.1 秒、6.0 到 25.0 秒、中位数 9.0 秒、8.2 到 26.3 秒、10.3 秒、57.6、56.0、54.0 秒、14 步、96 秒、159 秒、1.710 秒、1.910 秒、d22d100f），逐个到入库的输出文件里找；对不上的、入库副本里读不到的写明。
2. **改法本身的道理**：
   - m1-clean-install-2026-12-09/scripts/ac1-walk.sh 和 ac1-lib.sh：`AC1_CLONE_URL` 的默认值、case 的几支（带着用户名或令牌的地址不写、http 等地址和 scp 写法照写、其余算本地检出）、`user()` 从 `"$*"` 改成 `"$@"` 之后原有的调用是不是都没被带坏（source 这个库的别的脚本有没有）、地址当位置参数交给 `git clone` 的写法在路径带空格、带 `~`、相对路径时各会怎样；输出里有没有可能把本机的路径或令牌写出来（S0.1 那一行、两条结论行、`00-clone.txt` 的内容）。
   - m15-wait-window-2026-12-09/scripts/accept.sh：`ACCEPT_CLONE_URL` 默认取被测的检出，这个取舍对不对（对新人、对合并后的回测各有什么影响；合并后的回测要测公开仓库时怎么办）；汇总头多了一行，有没有谁按行号读 summary.txt；`env AC1_CLONE_URL=…`、`env DEMO_CLONE_URL=…` 这两处传得对不对。
   - scripts/lib/engine-pids.sh 带一个 home 的写法、m3-soak-20-2026-12-08/scripts/soak-20.sh 收引擎那一段（收之前数一次、收之后数一次、数不到出「注意」）：有没有把别的引擎算进来、把自己的引擎漏掉的情形（DSH_HOME 的各种写法、符号链接、末尾斜杠）；「收之前数到 0」时只是打一行注意、不判不过——合理不合理。
3. **测试守不守得住**：scripts/tests/clone_source_test.py（8 条）、engine_pids_test.py（4 条）、verdict_rerun_findings_test.py（7 条）。你可以跑这三个文件、三个文档守卫（evidence_checksums_test.py、product_docs_tables_test.py、newcomer_docs_test.py）和 `bash scripts/tests/model_check_test.sh`（都很快）。**不要跑全量 pytest，不要跑 wait_window_test.py**（要 35 秒以上、要起界面）。请自己做变异检查，至少 12 项（在你自己的检出里改、跑、按字节还原），重点放在：带着令牌的地址不写、本机路径不写、第 11、12 步真的拿到被测的检出、按 home 认引擎、收之前数不到出注意；也判断入库的变异记录（m26/mutations/on-d22d100f-mut-r38.txt、m26/patches/mutate-r38.py）可不可信，有没有「改了但测试没变红」却被记成变红的。
4. **文档和计数**：ACCEPTANCE 的 pytest 行（应为 404 条：clone_source_test.py 8 条、engine_pids_test.py 4 条、verdict_rerun_findings_test.py 7 条）、KNOWN-ISSUES 的条数（README 说仍是 77 条、最大 K-078）和各表的列数、幻觉日志的行数（195）和五类合计、PLAN、RELEASE-NOTES、work/LOG.md 最后一节——有没有前后不一致的；K-075、K-078 挪到「已经修掉的」之后，别的文档里还有没有说它们「未修」的（m24、m25 的 README 里加了「第 38 轮补记」，看补记得对不对）。各文档里留着占位（`@@…@@`，等你的结论之后才填），不算错。
5. **K-075 修好的证据够不够**：入库清单这一遍（m26/rerun-accept/）第 11、12 步的输出能不能证明克隆到的就是被测提交 `d22d100f`；clone 用时 1.7 到 1.9 秒的说明对不对；「合并后的回测要用公开仓库地址另跑一遍」这个安排有没有漏。
6. **不该进公开仓的东西**：模式扫描（凭证、带 token 的地址、个人路径之外的隐私）加看内容；m26 里有 24 张截图，抽看几张，看画面上有没有不该出现的东西（key、token、个人信息），也看和读数对不对得上。red-1b-first-version-detail.txt 里的 ghp_NOTAREALSECRET… 是测试第一版的假令牌（README 里写了），你判断这个说明够不够。
7. **新错**：这一轮新写的文字、脚本、补丁（m26/patches/）里有没有错；幻觉日志 H-189 到 H-195 的说法和它引的出处对不对得上。

## 结论怎么写
开头一段：**通过 / 不通过**（不通过要写清哪几条必须改完才能合），然后是必改的（每条带文件、行号、证据）、不阻塞的、你核过没问题的、你没核的。只找真问题，每条附行号与证据；不确定的写成不确定。审完把 /tmp/bot-wt/r38-review 这个检出删掉，并在最后的回复里给出结论全文（至少：通过还是不通过、必改几条、不阻塞几条、/tmp/r38-review/review.md 的路径）。
