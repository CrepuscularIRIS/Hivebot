请对第四个提交做一次很短的只读复查（PR #74；规矩不变：只读、不用 sudo/pkill、凭证不打印、不跑全量/清单/20 单元/演示；草稿放 /tmp/r40-review1/ 下）。请用中文。

## 被审对象
- 提交：8420f345（PR #74 的第四个提交），上一个提交 1bcc33eb（你复查过的那一笔）。检出 /tmp/bot-wt/r40-review1 我已经挪到 8420f345；先核 git -C /tmp/bot-wt/r40-review1 rev-parse --short=8 HEAD 是 8420f345、git -C /tmp/bot-wt/r40-review1 status --porcelain 没有输出。不是就停下，把看到的写进结论。
- 这个提交只动文档和证据：git -C /tmp/bot-wt/r40-review1 diff --stat 1bcc33eb 8420f345；提交说明 git -C /tmp/bot-wt/r40-review1 show -s --format=%B 8420f345。

## 只看两件事
1. 你上一份（recheck-2）的 1 条阻塞、2 条不阻塞，在这个提交里落没落地——逐条写 落地／没落地／落了一部分，附文件和行号。自述在 work/LOG.md 第 40 轮的「处置（第四个提交）」。
2. 这个提交自己新写的话和事实对不对，范围只有它改动的行：work/LOG.md 第 40 轮新改的几段（含 ACCEPTANCE 相关的句子和「处置（第二个提交）」里改掉的那个词）；docs/product/AI-HALLUCINATION-LOG.md 的 H-226（改过）、H-228、版本行；work/p10-product-polish/PLAN.md 改动的行；m30 的 README 和新入库的文件（verify-3.out、patches/docs-r40e.py、patches/msg-r40d.txt；reviews/recheck-2.md、recheck40-2-prompt.md）。能重算的重算，例如：README 里对 verify-2.out／verify-3.out／入库脚本三个版本的描述和 patches/verify-r40.sh 的步骤数（现在是五步，最后一步 e）对不对得上；H 228 条和分类合计（事实记错 38、结论下早了 27、判据写错 77、工具误用 79、误操作 7）；m30 的 SHA256SUMS（应为 61 行、目录 62 个文件）。想重放文档就跑 bash work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/verify-r40.sh <检出> /tmp/r40-review1/verify（它会在检出里临时改六个文档再还原，跑完 git status --porcelain 应该是空的；不想在检出里跑就在一份拷贝里跑）。

## 怎么写
- 分类同前：阻塞合并、记录不阻塞。只报能拿出证据的。
- 写进 /tmp/r40-review1/recheck-3.md（不超过 80 行）：第一行写被审的提交和工作区是否干净；结论（通过／不通过）、两类各几条；每条带文件、行号、证据；再列「核过没问题的」「没核的」。
- 发给我的最后一条消息：结论、两类各几条、各条标题一行、结论文件路径。
