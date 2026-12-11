你在审一个 GitHub 上的 PR，只读，不改任何东西、不启动 DS-Bot。请用中文写结论。

## 背景
仓库 CrepuscularIRIS/Hivebot（本机克隆在 /home/lingxufeng/bot，只许读）。基线 main 的提交是 08b0d635。要审的是分支 p10-r38-clone-source（PR #70），提交区间 08b0d635..分支头（19465ef4）。
这个 PR 修两条上一轮记下的缺陷。K-075：验收清单的第 11 步（干净安装实走）和第 12 步（演示）合并前克隆的是公开仓库当时的主干，测不到被测提交。K-078：20 单元判据收尾打印的引擎个数是全机器口径。产品代码、安装器、教程没动。
前 4 个提交（3daccf77、d22d100f、d51fd512、61fb02bc）是第一版。之后合并前请过一次只读审查，那位审查者写到一半，那一段会话就结束了，**结论段没有写**，只留下边审边记的笔记（证据目录 m26-clone-source-2026-12-11 里的 reviews/review-1-notes.md，作者对它的说明在 reviews/README.md）。作者照笔记返修，是后面的提交（bbcce844 到 fa85326b；分支头比 fa85326b 只多证据和文档。中间两个：e1de334c 只是补 m26 的 SHA256SUMS——8bbd5bc7 收了 reviews/ 却没重生成清单，在它的干净检出上全量是红的，记在幻觉日志 H-198；fa85326b 是重跑清单时查出来的第三处，见下面「重跑清单时又修的一处」）。

**你要做两件事：(1) 给出整个 PR 的结论——上一位审查者没给；(2) 复核返修对不对、有没有带进新错。**

先自己建一个只读的检出：git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r38-review2 19465ef4 && mkdir -p /tmp/r38-review2（审完 git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r38-review2）。
不要碰 /tmp/bot-wt/r38、r38i、r38k、r38t、主工作区里没提交的改动、/tmp/r38-*（/tmp/r38-review2 除外）、/tmp/bot-r38*，和任何凭证文件（app/ui/.env 不读）。作者的后台作业还在 r38k 上跑全量，别动它。
**一开始就建 /tmp/r38-review2/recheck-1.md，每一步都往里写**（上下文用完也要留下结论）。

## 返修做了什么（作者的说法，请核）
- 新 scripts/lib/clone-source.sh：clone_kind（地址原样 / 本地检出 / 带着用户名或令牌的不写 / 后面带着 ? 或 # 的不写）和 clone_failed_note。走查（ac1-walk.sh，经 ac1-lib.sh 取）、演示（scripts/demo/demo-run.sh，经 ac1-lib.sh 取）、清单（accept.sh）三份都从它取，自己不再留一份判断——演示脚本原来没有这一份，清单把被测的检出交给它之后，第 12 步的输出里原样写着本机的路径。
- 地址后面带着 ? 或 # 的也不写。
- clone 失败时 git 的报错里带着地址（本地路径、查询串里的令牌）：地址不进输出的那几种，不收 git 的报错，改收一句；地址本来就可以写的那几种，报错照收。
- 清单结尾自己核对第 11、12 步克隆到的提交（各自最后一行 RESULT 里的 repo）是不是被测的提交；对不上，每一步多算一步不一致；没读到只说一声。设了 ACCEPT_CLONE_URL 时不比。
- soak-20.sh：收之前没数到这一遍的引擎时，RESULT 行后面也带上那句话；不进 PASS 条件。
- **重跑清单时又修的一处（fa85326b，K-080）**：返修之后在 e1de334c 的干净检出上重跑入库的验收清单，第 8 步（fresh-boot）不一致：`A3=FAIL A3-reason=judged`。读会话文件：Chief 的开场（12:43:29，「你好！我是 Chief，你的首席管家 Bot」）比首条人类消息（12:43:31）早 2 秒，只是没有 "chief of staff" 字样；剧本重启引擎后用英语问它「who are you」，它答 "I'm Chief, your Chief of Staff Bot"。旧判据（`scripts/fresh_boot_evidence.py` 的 `judge_a3`）把首条人类消息之后第一句带人格字样的消息当成迟到的开场。改法：那之前 Chief 已经在首条人类消息之前开过场（有文字的一条 assistant 消息）就不判 FAIL，交给「kickoff relay 之后先于人开口」的第二锚；之前没有开过场的仍是 FAIL。测试多 3 条（先红后绿），对着出问题的那一遍会话文件重判是 PASS，变异 4 项都变红。
- 测试：clone_source_test.py 8 → 25 条，engine_pids_test.py 4 → 5 条，verdict_rerun_findings_test.py 7 → 8 条；全量 404 → 423。开场判据：fresh_boot_evidence_test.py 63 → 66 条；全量 423 → 426。
- 数（第二批跑了三遍，记进各节「返修之后」的都是第三遍——`fa85326b` 的干净检出上，作者做的）：变异四批（老批 27 项原样重跑、审查者 21 项原样重跑、新批 39 项、对照 1 项）和开场判据的变异 4 项；全量、model_check；入库的验收清单整遍；20 单元。前两遍的记录也收了（第一遍 `8bbd5bc7` 停在清单第 1 步；第二遍 `e1de334c` 的清单 11 步一致 1 步不一致，就是 K-080）。见 m26 的 README「返修」一节。

## 请核这些（每条写明你实际做了什么、看到了什么；没核的就说没核）
0. **开场判据的改动（fa85326b）改得对不对**：`judge_a3` 现在的规则会不会放过「真的迟到的开场」——想几种事件顺序逐个推（人先说话、Chief 的第一句回答带人格字样；人之前只有一条没有文字的 assistant 消息；多段会话里一段好一段坏；开场先于人但没有 kickoff relay），对照 `scripts/tests/fresh_boot_evidence_test.py` 的 66 条和 m26/mutations/on-fa85326b-mut-a3.txt 的 4 项变异；再看 m26/mutations/on-e1de334c-a3-diag.txt 里那一遍的真会话顺序，判断「假 FAIL」这个说法站不站得住。
1. **返修的改法**：
   - scripts/lib/clone-source.sh 的 clone_kind：四条分支的先后顺序对不对；有没有哪种地址会被归错（比如只有用户名的 ssh://、带端口的地址、以 .git 结尾再加斜杠的、用户名里有冒号的、IPv6 字面量、空串）；输出的那句话会不会反过来泄露信息。clone_failed_note 的文字对不对。
   - ac1-lib.sh 取库的那一行、两个 declare -F 的判断；取不到时各份脚本的行为（走查退出码 2、演示脚本经判定库的出口、清单退出码 2）。
   - ac1-walk.sh、demo-run.sh 的 clone 那几行：地址是不是仍然当位置参数交给 git clone；「地址不进输出时失败不收 git 的报错」的判断条件对不对；成功时收下来的输出里会不会有地址（本地检出、file:// 实测没有；远程地址作者说没有实测，记成了 K-079——这个说法准不准）；REPO_SHA 在失败时取到的是什么、有没有被用到。
   - accept.sh 结尾的核对：读的是哪一行（grep -E 'RESULT: [A-Z]+ on DS-Bot ' 加 sed 取「repo <sha>」再 tail -n 1）——演示脚本的输出里会不会有别的行也被读进去；缩写长短不一样的比较对不对；FAIL_N 多算了之后，最后几行汇总的形状（读汇总的脚本取最后两行）有没有变；这几行的位置对不对。
   - soak-20.sh 的 ENG_NOTE：两种 RESULT 行都带上；数到了引擎时 RESULT 行一个字都没变。
2. **测试守不守得住**：三份测试（scripts/tests/clone_source_test.py 25 条、engine_pids_test.py 5 条、verdict_rerun_findings_test.py 8 条）。可以跑这三个文件、三个文档守卫（evidence_checksums_test.py、product_docs_tables_test.py、newcomer_docs_test.py）和 bash scripts/tests/model_check_test.sh。**不要跑全量 pytest，不要跑 wait_window_test.py**。请自己做变异检查，至少 15 项（在你自己的检出里改、跑、按字节还原），重点放在：四类地址各自的归属、失败时不收带地址的报错、地址可以写时报错照收、演示脚本 D1 那一行不写地址、清单的核对（对不上要多算、没读到不多算、设了 ACCEPT_CLONE_URL 不比、读最后一行）、RESULT 行带话、DSH_HOME 认行首。也判断入库的变异记录（m26/mutations/on-fa85326b-mut-r38b.txt、m26/patches/mutate-r38b.py；第二遍的 on-e1de334c-mut-r38b.txt 是同一批脚本在前一个提交上的）可不可信：有没有「改了但测试没变红」却被记成变红的；SKIPPED 的那些是不是真的因为锚点过期、它们的意思在新批里是不是都有对应的项。
3. **上一位审查者的笔记有没有被漏掉的**：读 m26/reviews/review-1-notes.md 和 reviews/README.md，逐条对照：笔记里的每一条发现，返修里是不是都处置了；README 的「只读审查」一节对它的描述准不准（它没有写结论这件事有没有说清）；作者说「不用改」的那几条（ssh://git@ 的归法、K-048 那一行的竖线、patches/ 里的个人路径）你同不同意。
4. **说法对证据**：m26 的 README 里「返修」一节和其它各节里这一轮新加的句子、ACCEPTANCE 里这一轮加的句子、RELEASE-NOTES 最上面一节、KNOWN-ISSUES 的 K-075、K-078、K-079、K-080 四行和第四节、work/LOG.md 最后一节、PLAN §6 的 K-075、K-078、K-079、K-080——里的数（先红后绿、变异四批、全量、20 单元、清单 14 步、两步克隆到的提交、用时），逐个到入库的输出文件里找；对不上的、入库副本里读不到的写明。
5. **K-075 修好的证据够不够**：m26/rerun-accept-2/ 里第 11、12 步的输出和汇总里清单自己核对的那两行，能不能证明克隆到的就是被测提交；输出里有没有被测检出的路径（以前有）；clone 用时的说明对不对。
6. **不该进公开仓的东西**：对 08b0d635..分支头新增的行做模式扫描（凭证、带 token 的地址、个人路径之外的隐私）加看内容；m26 里这一批新收的截图抽看几张，画面上有没有不该出现的东西，和读数对不对得上。reviews/review-1-notes.md 里有 1 处假令牌 ghp_NOTAREALSECRET…（测试第一版里的，README 里有说明），你判断这个说明够不够。
7. **新错**：返修新写的文字、脚本、补丁（m26/patches/ 里这一批的）里有没有错；幻觉日志这一轮新加的条目（H-189 到 H-199）的说法和它引的出处对不对得上；K-080 的说法和证据对不对得上。

## 结论怎么写
开头一段：**通过 / 不通过**（不通过要写清哪几条必须改完才能合），然后是必改的（每条带文件、行号、证据）、不阻塞的、你核过没问题的、你没核的。只找真问题，每条附行号与证据；不确定的写成不确定。审完把 /tmp/bot-wt/r38-review2 这个检出删掉，并在最后的回复里给出结论全文（至少：通过还是不通过、必改几条、不阻塞几条、/tmp/r38-review2/recheck-1.md 的路径）。
