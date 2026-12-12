请对你上一份结论（/tmp/r39-review3/review-3.md）的处置做一次很短的只读复查（同一个 PR #72，规矩不变：只读、不用 sudo/pkill、不打印凭证、不跑全量/清单/20 单元/演示；草稿放 /tmp/r39-review3/ 下）。请用中文。

## 被审对象
- 提交：`c68f9fb5`（第五笔），上一个提交 `b85a11c3`。检出还是 /tmp/bot-wt/r39-review3，我已经把它挪到 c68f9fb5；先核 `git -C /tmp/bot-wt/r39-review3 rev-parse --short=8 HEAD` 是 c68f9fb5、`git -C /tmp/bot-wt/r39-review3 status --porcelain` 没有输出。不是就停下，把看到的写进结论。
- 结论只对 c68f9fb5 有效。提交说明：`git show -s --format=%B c68f9fb5`。

## 只看两件事（不要扩大范围）
1. 你那 2 条阻塞、6 条不阻塞，在 c68f9fb5 里落没落地——逐条写 落地／没落地／落了一部分，附文件和行号。提交说明里说 docs-r39d.py 开头说明里那一句有意不改（入库的脚本应当是当时跑的那份），你看这个处置说得通不通。
2. c68f9fb5 自己新写的话和事实对不对。范围只有这个提交改动的行：`git diff b85a11c3 c68f9fb5 -- docs-public docs/product/ACCEPTANCE.md docs/product/KNOWN-ISSUES.md docs/product/AI-HALLUCINATION-LOG.md work/LOG.md scripts/tests/product_docs_tables_test.py`，以及 m28 的 README（`work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/README.md`）里改动的行。能重算的重算，例如：幻觉日志的条数和分类合计；那四处「没测的」是不是都点名了另外三处；README 里 k079 那一行写的是不是行数；「另两行的短号也改成 8 位」是不是只剩在引述旧错误的地方；ACCEPTANCE §4 里 m1-clean-install、m5-demo 两行还是 7 位。

允许跑的：三个文档守卫（在检出里 `python3 -m pytest -q scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py`，设 HOME=/tmp/r39-review3/home、TMPDIR=/tmp/r39-review3/tmp）；探针不超过 8 个，在拷贝里做，不动检出。

## 怎么写
- 分类和上次一样：**阻塞合并**（改动的行里有和事实对不上的话、正确性或安全问题）；**记录不阻塞**（其余）。只报能拿出证据的。
- 写进 /tmp/r39-review3/recheck-1.md（不超过 120 行）：第一行写被审的提交和工作区是否干净；结论（通过／不通过）、两类各几条；每条带文件、行号、证据（命令和输出摘要）；再列「核过没问题的」「没核的」。
- 发给我的最后一条消息：结论、两类各几条、各条的标题（每条一行）、结论文件的路径。