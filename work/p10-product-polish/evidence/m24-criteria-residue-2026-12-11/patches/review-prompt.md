你在审一个 GitHub 上的 PR，只读，不改任何东西、不启动 DS-Bot。请用中文写结论。

## 背景
仓库 CrepuscularIRIS/Hivebot（本机克隆在 /home/lingxufeng/bot，只许读）。基线 main 的提交是 a16da02c。要审的是分支 p10-r37-criteria-residue（PR #68），头提交 6a1b916f（5 个提交：9a737779、d24b0f4b、5127bdde、61844b06、6a1b916f）。
先自己建一个只读的检出：`git -C /home/lingxufeng/bot fetch origin` 之后 `git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r37-review 6a1b916f`（审完 `git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r37-review`）。不要碰 /tmp/bot-wt/r37d、r37m、r37n、r37p、r37q，主工作区里没提交的改动，/tmp/r37-*、/tmp/bot-r37-*，和任何凭证文件（app/ui/.env 不读）。
**一开始就建 /tmp/r37-review/review.md，每一步都往里写**（上下文用完也要留下结论）。

这个 PR 做的事：上一轮（PR #66）只读审查留下的 K-069 到 K-072、合并后回测查出的 K-073，都是判据脚本自己的毛病；这一轮改掉，改的过程中又查出 K-073 的后半（界面核对读早了会空过）和 K-074（走查脚本的收尾等全机器的引擎），也改了；另记一条没修的 K-075。产品代码、安装器、教程没动。
证据目录：work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/（有 README）。文档：docs/product/（ACCEPTANCE.md、KNOWN-ISSUES.md、AI-HALLUCINATION-LOG.md）、docs-public/RELEASE-NOTES.md、work/p10-product-polish/PLAN.md、work/LOG.md 最后一节。

## 请核这些（每条写明你实际做了什么、看到了什么；没核的就说没核）
1. **说法对证据**：m24 的 README、ACCEPTANCE 里这一轮加的几句（20 单元那一行、演示那一条、验收清单那一行）、RELEASE-NOTES 最上面一节、KNOWN-ISSUES 的 K-069 到 K-075 各行里的数（20/20、634.0 秒、5.0 到 34.0 秒、7.0、11.3、14.8 和 8.3、156.9/151.1/176.6、199.8/157.0/128.1、14 步、72 秒、109 项、385 等），逐个到入库的输出文件里找；对不上的、入库副本里读不到的写明。
2. **修复本身的道理**：
   - scripts/lib/page-wait.sh 和 m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh：`page_wait_text`、`page_wait_eval`、open_settings、close_settings、R1（等「New task default」、setDefaultCards 至少 1）、R2（等「record-keeping plugin」）、R3。对照入库的截图（m24/accept/shots/foot/*.png、m24/accept/rerun-07-*/）和 DS-Bot 0.4.7 的界面代码（/tmp/bot-demo-047/squashfs-root/resources/app/ 下，只读）看这些等待等的东西在真界面上稳不稳定（卡片上的字、按钮的 aria-label、左栏「Team」带角标），有没有空过或者永远等不到的情形；15 秒上限到了之后是「打一行注意、照常判」还是算不过——哪个合理，有没有把「等不到」当成通过。
   - soak-wait.mjs 的 `median()`、soak.mjs 的中断单元（`busyMs`、`stopped`、`tailsAtEnd`）、暖场前的 `waitQuiet`、soak-20.sh 的 `engine_pids`：逻辑对不对，有没有新的空过（比如 median 碰到空数组、`stopped` 的真假和退出码、`tailsAtEnd` 在中断单元上的含义）。
   - main-path-walk.sh 的 cleanup（`APP_UP`）和删掉默认群名那一处：会不会在「脚本起了应用但 APP_UP 没置 1」之类的情况下漏收尾；收尾没做时会怎样报告。
3. **测试守不守得住**：scripts/tests/page_wait_test.py（16 条）、verdict_library_test.py（26）、soak_wait_test.py（22）、mp_group_title_test.py、main_path_evidence_test.py、verdict_rerun_findings_test.py、engine_pids_test.py、xvfb_reap_test.py 里改到的夹具。你可以跑这几个文件和 `bash scripts/tests/model_check_test.sh`（都很快）。**不要跑全量 pytest，不要跑 wait_window_test.py**（它要 35 秒以上、要起界面）。请自己做变异检查，至少 12 项（在你自己的检出里改、跑、按字节还原），重点放在这一轮新写的等待和中断判据上；也判断入库的变异记录（m24/mutations/、m24/patches/mutate-*.py）可不可信，有没有「改了但测试没变红」却被记成变红的。
4. **文档和计数**：ACCEPTANCE 的 pytest 行（应为 385）、KNOWN-ISSUES 的条数（README 说 74 条、最大 K-075）和各表的列数、幻觉日志的行数（173）和五类合计、PLAN、RELEASE-NOTES、work/LOG.md 最后一节——有没有前后不一致的；K-069 到 K-073 挪到「已经修掉的」之后，别的文档里还有没有说它们「未修」的。RELEASE-NOTES 和 work/LOG.md 里留着 `@@REVIEW@@`、`@@REVIEW_LOG@@` 两个占位（等你的结论之后才填），不算错。全量测试在 6a1b916f 上的输出（385 passed, 4 subtests passed in 206.59s）还没有入库，作者会在下一个提交里放进 m24/mutations/——这一条你知道就行。
5. **K-075 这一条说得对不对**：清单第 11 步（m1-clean-install-2026-12-09/scripts/ac1-walk.sh）和第 12 步（scripts/demo/demo-run.sh、m15-wait-window-2026-12-09/scripts/accept.sh）是不是真的从公开仓库 clone、被测提交进没进这两步；作者「合并后的回测才落到新代码上」这句话对不对。
6. **不该进公开仓的东西**：模式扫描（凭证、带 token 的地址、个人路径之外的隐私）加看内容；m24 里有 46 张截图，抽看几张，看画面上有没有不该出现的东西（key、token、个人信息），也看和读数对不对得上。
7. **新错**：这一轮新写的文字、脚本、补丁（m24/patches/）里有没有错；幻觉日志 H-164 到 H-173 的说法和它引的出处对不对得上。

## 结论怎么写
开头一段：**通过 / 不通过**（不通过要写清哪几条必须改完才能合），然后是必改的（每条带文件、行号、证据）、不阻塞的、你核过没问题的、你没核的。只找真问题，每条附行号与证据；不确定的写成不确定。审完把 /tmp/bot-wt/r37-review 这个检出删掉，并在最后的回复里给出结论全文（至少：通过还是不通过、必改几条、不阻塞几条、/tmp/r37-review/review.md 的路径）。
