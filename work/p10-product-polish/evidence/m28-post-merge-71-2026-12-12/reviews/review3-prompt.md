你是只读审查者（review-r39c）。请用中文。只读：不改被审检出里的任何文件、不提交、不推送；不用 sudo、不用 pkill；不打印任何凭证（看到像令牌的串只写位置）。不要跑全量 pytest、验收清单、20 单元、演示（机器上还有别的作业）。

## 被审对象
- 仓库检出：/tmp/bot-wt/r39-review3（游离，应当在 b85a11c3）。先核对：`git -C /tmp/bot-wt/r39-review3 rev-parse --short=8 HEAD` 是 b85a11c3，`git -C /tmp/bot-wt/r39-review3 status --porcelain` 没有输出。不是就停下，把看到的写进结论。
- 被审提交：`b85a11c3`（第 39 轮第四笔），它的上一个提交是 `4dd590b5`。基线 main `1f3f874c`。
- 你的结论只对 b85a11c3 有效。草稿都放在 /tmp/r39-review3/ 下（home、tmp 两个子目录自己建；跑东西时设 HOME=/tmp/r39-review3/home、TMPDIR=/tmp/r39-review3/tmp）。

## 背景
PR #72（第 39 轮）到 4dd590b5 为止请过两次只读复核：第一次（review-r39a，在 8996cd52 上）必改 2、不阻塞 7；第二次（review-r39b，在 4dd590b5 上）不通过，必改 3、不阻塞 5，全文在 `work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/reviews/review-2.md`。b85a11c3 是第二次复核 3+5 条的处置，提交说明用 `git show -s --format=%B b85a11c3` 看。
这个仓库是 Hivebot：界面主体、Chief、TEAM_TOOLS 来自开源的 DS-Bot；dsh-superagent 插件、安装器、健康检查、判据脚本是这个仓库自己的。本轮只动文档、证据和文档守卫测试。

## 这次只看三件事（不要扩大范围）
1. 第二次复核的 3 条必改、5 条不阻塞，在 b85a11c3 里落没落地。逐条写：落地／没落地／落了一部分，附 b85a11c3 里的文件和行号。
2. b85a11c3 自己新写的话和仓库里的事实对不对。范围：`docs/product/KNOWN-ISSUES.md` 的 K-079、K-055、K-083 附近新写的 K-085 三行；`work/LOG.md` 第 39 轮最后两段（「第二次复核」「处置（第四次提交）」）和它改过的前三段；`docs/product/AI-HALLUCINATION-LOG.md` 的 H-220 行和版本行；`docs-public/RELEASE-NOTES.md` 最上面一节；`docs/product/ACCEPTANCE.md` 里被这个提交改过的行；`work/p10-product-polish/PLAN.md` 被改过的行；m28 的 README 被改过的行（`work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/README.md`）。能重算的就重算，例如：K-055 的四个数（登记的数法：`git grep -I -n '/home/lingxufeng/bot' <提交> -- scripts work/p10-product-polish/evidence`，只算 .sh/.py/.mjs 和没有扩展名的；第一次复核的数法：`git grep -I -n '/home/lingxufeng' <提交> -- scripts work/p10-product-polish/evidence`，什么文本文件都算；注意有的文件不是合法 UTF-8，解码要容错）；幻觉日志的条数和分类小计；测试收集数；`k079/summary.txt` 逐例清单的行数。
3. 两条收紧过的守卫（`scripts/tests/product_docs_tables_test.py` 里 `test_acceptance_evidence_index_rows_point_at_real_evidence`、`test_hallucination_log_is_not_claimed_to_stop_before_the_last_logged_round`）：读代码；提交说明里写了它们现在查什么、没查什么，核对这句话准不准。可以自己写几个探针（把测试文件和要改的文档拷到 /tmp/r39-review3/tmp 下改，对着拷贝跑，不动检出），探针总数不超过 12 个。入库的先红后绿在 m28 的 `tdd/`（tdd-19.txt、green-19.txt、guard-19.txt），驱动是 `patches/tdd-19.sh`；可以读，不必重跑。
允许跑的：三个文档守卫（在检出里 `python3 -m pytest scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py -q`，设 HOME 和 TMPDIR 如上）。

## 怎么写
- 分两类：**阻塞合并**（改动的行里有和事实对不上的话、正确性或安全问题）；**记录不阻塞**（措辞、证据的组织方式、命名、超出这个提交范围的事）。只报你能拿出证据的；拿不准的写进「没核的」。
- 结论写到 /tmp/r39-review3/review-3.md，第一行写被审的提交和工作区是否干净；然后是结论（通过／不通过）、阻塞的条数、不阻塞的条数；每条带文件、行号、证据（命令和输出摘要）；再列「核过没问题的」和「没核的」。全文不超过 200 行。
- 发给我的最后一条消息：结论、两类各几条、各条的标题（每条一行）、结论文件的路径。