请对第五个提交做一次很短的只读复查（PR #74；规矩不变：只读、不用 sudo/pkill、凭证不打印、不跑全量/清单/20 单元/演示；草稿放 /tmp/r40-review1/ 下）。请用中文。

## 被审对象
- 提交：23f98d44（PR #74 的第五个提交），上一个提交 8420f345（你复查过的那一笔）。检出 /tmp/bot-wt/r40-review1 我已经挪到 23f98d44；先核 git -C /tmp/bot-wt/r40-review1 rev-parse --short=8 HEAD 是 23f98d44、git -C /tmp/bot-wt/r40-review1 status --porcelain 没有输出。不是就停下，把看到的写进结论。
- 这个提交只动文档和证据：git -C /tmp/bot-wt/r40-review1 diff --stat 8420f345 23f98d44；提交说明 git -C /tmp/bot-wt/r40-review1 show -s --format=%B 23f98d44。

## 只看三件事
1. 你上一份（recheck-3）的 1 条阻塞、1 条不阻塞，在这个提交里落没落地——逐条写 落地／没落地／落了一部分，附文件和行号。自述在 work/LOG.md 第 40 轮的「处置（第四个提交）」（补了第四次复查那一段）和「处置（第五个提交）」。
2. 盖掉的那一份是不是真的回来了：m30 的 reviews/recheck-2.md 应该和 1bcc33eb 里的逐字节相同（39 行，标题「PR #73（第 39 轮的日志提交）只读复查 · 第 2 份」），README 的文件表、README 第 7 行、work/LOG.md「收第 39 轮的尾」那一段、reviews/review-1.md 里引这个路径的句子，现在指向的是不是那一份；这一轮的第三次复查是不是在 reviews/recheck40-2.md（和 /tmp/r40-review1/recheck-2.md 逐字节相同）。
3. 这个提交自己新写的话和事实对不对，范围只有它改动的行：work/LOG.md 第 40 轮「处置（第三个提交）」「处置（第四个提交）」「处置（第五个提交）」；docs/product/AI-HALLUCINATION-LOG.md 的 H-228（改过）、H-229、H-230、分类表两行（事实记错 39、误操作 8）、版本行、「造成真实世界副作用的有四条」那一句；work/p10-product-polish/PLAN.md 第 40 轮收尾那一行；m30 的 README 和新入库的文件（verify-4.out、guards-4.txt、tdd/guard-30.txt、tdd/strict-f.txt、patches/docs-r40f.py、patches/guard-30.sh、patches/build-40e.sh、patches/mk30.py、patches/verify-r40.sh、patches/msg-r40e.txt；reviews/recheck40-3.md、recheck40-3-prompt.md）。能重算的重算，例如：H 230 条和分类合计（39、27、77、79、8）；m30 的 SHA256SUMS（应为 72 行、目录 73 个文件）；patches/mk30.py 里 REV_SHA 的十个值和 reviews/ 里的文件对不对得上、它查重复键的那一段拿 8420f345 里的 mk30.py 试会不会响；入库的 build-40e.sh 里「目标路径在 HEAD 里有了就不放」那一段是不是真能挡住（可以在拷贝里试，别动检出）；想重放文档就跑 bash work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/verify-r40.sh <检出> /tmp/r40-review1/verify（六步；它会在检出里临时改六个文档再还原，跑完 git status --porcelain 应该是空的；不想在检出里跑就在一份拷贝里跑）。

## 怎么写
- 分类同前：阻塞合并、记录不阻塞。只报能拿出证据的。
- 写进 /tmp/r40-review1/recheck-4.md（不超过 80 行）：第一行写被审的提交和工作区是否干净；结论（通过／不通过）、两类各几条；每条带文件、行号、证据；再列「核过没问题的」「没核的」。
- 发给我的最后一条消息：结论、两类各几条、各条标题一行、结论文件路径。完整任务书同一份也存在 /tmp/r39-run/recheck40-4-prompt.md。
