# recheck-6 — PR #70 (p10-r38-clone-source) 第六次复核笔记（review-r38b）

状态：已审完。结论在文末（通过；必改 0 条，不阻塞 1 条，可以合并）。

- 对象：62818493..dc7f6906（只动文档和 scripts/tests/product_docs_tables_test.py）和 PR #70 的正文
- 检出：/tmp/bot-wt/r38-review7（游离）；输出 /tmp/r38-review6-out
- 不跑：全量 pytest、清单整遍、20 单元

## 过程记录


### 核对记录
- 守卫（scripts/tests/product_docs_tables_test.py）：实跑 13 passed（隔离 HOME/TMPDIR，先 unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR）；collect-only 457 条；三个文档守卫入库记录 34 passed（tdd/guard-after-s3.txt）。
- 第 1 条 ✓：docs/product/ACCEPTANCE.md:103 写「457 条全过（收集到的条数。最后一次整遍跑过的是 a592d613：455 条全过；……457 条的整遍在合并之后的主线上跑，见 m27……）」。保留「全过」两个字是因为同文件里早有一条测试要求这一行的「N 条全过」和 collect-only 的数一致（test_the_pytest_line_in_acceptance_matches_what_is_collected），括号里把「没整遍跑过」说清楚了。
- 第 2 条 ✓：AI-HALLUCINATION-LOG.md:277 两处都是 `( \|)$)`（一个反斜杠）；全文件再没有两个反斜杠的行。
- 第 3 条：新加的 test_plan_and_release_notes_are_in_scope（:108-111）断言两个路径在 DOCS 里。
  - 作者的 tdd/red-17a-scope-not-pinned.txt：范围缩回 docs/product 时 2 failed（这一条 + ACCEPTANCE 行的数当时还没改）；我自己重跑「缩回去」也是红（1 failed）。
  - 我的绕法（/tmp/r38-review2/mut6.py，输出 /tmp/r38-review6-out/scope-mut.txt）：
    - B1 范围不动，查的那条测试（test_every_row_has_the_header_width）跳过 docs/product 以外的：13 passed，往 PLAN.md 注入坏行也不报 → 活。
    - B2 problems() 对 docs/product 以外直接回空：红（test_table_without_separator_row_is_reported 用的临时文件在 docs/product 之外，顺带拦住）。
    - B3 problems() 对 PLAN.md、RELEASE-NOTES.md 不读表：13 passed，注入坏行不报 → 活。
  - 原样守卫对着注入的坏行（PLAN 末行少一格）是红的。
- 第 4 条 ✓：PR #70 正文（/tmp/r38-review6-out/pr70-body.md）：提交表 … 27e718e3、d5ed77e4、e95721d1、e7ef6275、a92f74d1、a592d613、b33d3703、62818493、dc7f6906（e7ef6275 已挪到 a92f74d1 之前）；「数」的标题只说一遍（最后一次整遍跑全量的是 a592d613 455 条；最后一个提交 dc7f6906，收集到 457 条）；第八遍 18:57:37–19:13:03（rerun-accept-8/out/01-pytest.txt 的 start、accept.driver 的 accept rc=1 19:13:03）、第九遍 19:17:36–19:39:14（同上两个文件）；没有占位，表都齐。
- 顺手看的：
  - README「只读审查」第五次那一段和处置表、work/LOG.md 末尾三段：和我 recheck-5.md 的一致（4 条的内容、处置）。
  - H-209（结论下早了：456 条写成全过）、H-210（工具误用：转义多一个反斜杠、范围没钉住、PR 正文三处）：说法和记录对得上。幻觉日志 210 行、最大 H-210；分类 事实记错 29 + 结论下早了 27 + 判据写错 74 + 工具误用 73 + 误操作 7 = 210。
  - RELEASE-NOTES：多一条「第五次复核之后又改…」和改写过的「数」「作者的更正」；没有占位。
  - KNOWN-ISSUES 第四节末尾那句（第三次 7 条、第四次 5 条、第五次 4 条，都通过、必改 0）对。
  - reviews/recheck-5.md 和我的文件逐字节相同。
- 扫描（62818493..dc7f6906 新增 655 行、26 个文本文件，没有新截图）：没有凭证、没有占位；README、KNOWN-ISSUES、ACCEPTANCE、RELEASE-NOTES、AI-HALLUCINATION-LOG、work/LOG、PLAN 和 PR 正文的表列数都齐；/home/lingxufeng 只在 patches/mk26g.py（2 行）、patches/recheck5-prompt.md（1）、reviews/recheck-5.md（1）、reviews/recheck5-prompt.md（1）。
- 文件数：README「共 843 个文件，另有本页和 SHA256SUMS（844 行）」，实数 845 个、844 行，对。

---

## 结论（第六次复核；对象 62818493..dc7f6906 和 PR #70 的正文，分支头 dc7f6906）

**通过。必改 0 条，不阻塞 1 条。可以合并。**

第五次的 4 条都改到位：ACCEPTANCE 的 pytest 行说清了 457 是收集到的条数、最后一次整遍是 a592d613 的 455 条；幻觉日志第 277 行是一个反斜杠；守卫的范围有测试钉着（「缩回 docs/product」是红的）；PR 正文的提交表顺序、「数」的标题、第八遍和第九遍的起止都对着原始文件改对了。没有凭证、占位、坏表。

### 不阻塞的 1 条

**新加的范围测试只钉住「两个路径在 DOCS 里」，没钉住「它们真的被查」**（scripts/tests/product_docs_tables_test.py:108-111）。我试的两种绕法都活着：
- B1：范围不动，让真正查表的那条测试（:104 `found = [p for doc in DOCS for p in problems(doc)]`）跳过 docs/product 以外的——13 passed，往 PLAN.md 注入坏行不报；
- B3：让 problems()（:53）对 PLAN.md、RELEASE-NOTES.md 不读表——13 passed，注入坏行不报。
两种都得有人专门去改查的那一段才会发生，不是现在的问题。以后要钉得更死：在那条范围测试里给这两个路径塞一张坏表（mock read_text），断言 problems() 报出来；再把 :104 那条改成逐个文档断言。记一笔就行，不挡合并。

### 没核的

- 全量（457）、清单、20 单元没有跑（ACCEPTANCE 那一行和 PR 正文都写明 457 条的整遍在合并之后的主线上跑）。
- PR 正文只核了点名的三处和表的形状。

