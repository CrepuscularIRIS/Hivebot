请只读审查一个新的 PR：#73（第 39 轮的日志提交，只有一个提交 `2fcea2a2`，上一个提交 `ed3b560e` = PR #72 的合并提交）。规矩和之前一样（只读、不用 sudo/pkill、不打印凭证、不跑全量/清单/20 单元/演示；草稿放 /tmp/r39-review3/ 下）。请用中文。

## 被审对象
- 检出：/tmp/bot-wt/r39-review4（游离，应当在 2fcea2a2）。先核 `git -C /tmp/bot-wt/r39-review4 rev-parse --short=8 HEAD` 是 2fcea2a2、`git -C /tmp/bot-wt/r39-review4 status --porcelain` 没有输出。不是就停下，把看到的写进结论。
- 结论只对 2fcea2a2 有效。提交说明：`git show -s --format=%B 2fcea2a2`。PR 正文在 `work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/` 里没有，用 `gh pr view 73 --repo CrepuscularIRIS/Hivebot --json body --jq .body` 看（只读）。

## 看什么
1. 范围：`git diff --stat ed3b560e 2fcea2a2`；`git diff --stat ed3b560e 2fcea2a2 -- scripts app README.md` 应当为空。
2. 这个提交自己新写的话和事实对不对。范围：`work/LOG.md` 第 39 轮最后三段（「复查」「PR #72 合并和合并后的回测」「又出的错」）；`docs/product/AI-HALLUCINATION-LOG.md` 的 H-222 行、版本行、分类表；`docs/product/ACCEPTANCE.md` 的 pytest 那一格和 §4 里新加的 m29 一行；`work/p10-product-polish/PLAN.md` 改动的两行；`docs-public/RELEASE-NOTES.md` 最上面一节改动的行；m28 的 README 里改动的行；新证据页 `work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/`（README 和它收的文件）。能重算的重算，例如：m29 里三份输出的读数（passed 数、用时、pass=15 fail=0、36 passed）和文档里写的是否一致；合并提交 `ed3b560e` 的树是否和 `c68f9fb5` 相同；PR #72 是不是 5 个提交、是不是合并的就是 c68f9fb5（`gh pr view 72 --json commits,mergeCommit,headRefOid`）；幻觉日志的条数和分类合计；`scripts/lib scripts/demo app` 相对 `1f3f874c` 是否没有改动；m26、m27、m28、m29 四个目录的 SHA256SUMS 是否列全。
3. 上一轮复查的两条不阻塞（m28 的 README 里 `verify-r39.sh` 还写着「四个文档脚本」；「两处小话」的括号里只列了一处）落没落地。

允许跑的：三个文档守卫（在检出里 `python3 -m pytest -q scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py`，设 HOME=/tmp/r39-review3/home、TMPDIR=/tmp/r39-review3/tmp）；`sha256sum -c`；探针不超过 8 个，在拷贝里做。

## 怎么写
- 分两类：**阻塞合并**（改动的行里有和事实对不上的话、正确性或安全问题）；**记录不阻塞**（其余）。只报能拿出证据的。
- 写进 /tmp/r39-review3/review-4.md（不超过 150 行）：第一行写被审的提交和工作区是否干净；结论（通过／不通过）、两类各几条；每条带文件、行号、证据；再列「核过没问题的」「没核的」。
- 发给我的最后一条消息：结论、两类各几条、各条标题一行、结论文件路径。