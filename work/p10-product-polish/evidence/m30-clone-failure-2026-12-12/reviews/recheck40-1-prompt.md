请对第二个提交做一次只读复查（PR #74，规矩不变：只读、不用 sudo/pkill、凭证不打印、不跑全量/清单/20 单元/演示；草稿放 /tmp/r40-review1/ 下）。请用中文。

## 被审对象
- 提交：`bf8fbe82`（PR #74 的第二个提交），上一个提交 `9cb10cef`（你审过的那一笔）。检出 /tmp/bot-wt/r40-review1 我已经挪到 bf8fbe82；先核 `git -C /tmp/bot-wt/r40-review1 rev-parse --short=8 HEAD` 是 bf8fbe82、`git -C /tmp/bot-wt/r40-review1 status --porcelain` 没有输出。不是就停下，把看到的写进结论。
- 提交说明：`git -C /tmp/bot-wt/r40-review1 show -s --format=%B bf8fbe82`；改动：`git -C /tmp/bot-wt/r40-review1 diff --stat 9cb10cef bf8fbe82`。

## 只看两件事（不要扩大范围）
1. 你的 4 条阻塞、6 条不阻塞，在这个提交里落没落地——逐条写 落地／没落地／落了一部分，附文件和行号。处置的自述在 work/LOG.md 第 40 轮的「只读审查」「处置（第二个提交）」两段和 m30 的 README（`work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/README.md`）。
2. 这个提交自己新写的话和事实对不对。范围只有它改动的行：
   - `git diff 9cb10cef bf8fbe82 -- scripts work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts`（clone_stderr_safe 改成不是普通文件、读不到、grep 出错都返回 1；ac1-lib.sh 的报错话；clone_source_test.py 多 1 条；product_docs_tables_test.py 那条守卫改成直接调那一条测试、接住 SkipTest）。
   - 文档改动的行：work/LOG.md、docs/product/AI-HALLUCINATION-LOG.md（H-225）、docs/product/ACCEPTANCE.md、docs/product/KNOWN-ISSUES.md、work/p10-product-polish/PLAN.md、docs-public/RELEASE-NOTES.md。
   - m30 的 README 和新入库的文件（tdd/red-21.txt、green-21.txt、mut-21.txt；pytest.txt、model-check.txt、accept/；reviews/）。
   能重算的重算，例如：变异 4/4 是不是真的都红（`bash work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/mut-20.sh <检出> /tmp/r40-review1/mut`，在拷贝里做）；新增那条测试对着 9cb10cef 的库是不是红；pytest.txt、model-check.txt、accept/summary.txt 的读数和各文档里引的数是不是一致（14 步一致、克隆到的提交 9cb10cef、87.88 秒、179.5 秒）；幻觉日志 225 条和分类合计；收集数（`python3 -m pytest --collect-only -q scripts/tests | tail -n 1`）和 ACCEPTANCE 的 pytest 行对不对得上；m30 的 SHA256SUMS 列全、`sha256sum -c`。

允许跑的：三个文档守卫；`scripts/tests/clone_source_test.py`；`sha256sum -c`；探针不超过 6 个。

## 怎么写
- 分类和上次一样：**阻塞合并**、**记录不阻塞**。只报能拿出证据的。
- 写进 /tmp/r40-review1/recheck-1.md（不超过 120 行）：第一行写被审的提交和工作区是否干净；结论（通过／不通过）、两类各几条；每条带文件、行号、证据；再列「核过没问题的」「没核的」。
- 发给我的最后一条消息：结论、两类各几条、各条标题一行、结论文件路径。