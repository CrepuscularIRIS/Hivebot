第六次复核，很短（10 分钟以内）：只看 PR #70 最后一个提交 dc7f6906（62818493..dc7f6906，只动文档和 scripts/tests/product_docs_tables_test.py 一个测试文件）和 PR #70 的正文。结论写到 /tmp/r38-review2/recheck-6.md（开头一段写「通过 / 不通过」，必改、不阻塞分列，每条附文件和行号）。

检出（游离；不要碰 /tmp/bot-wt/r38）：
    git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r38-review7 dc7f6906
审完自己把这个 worktree 删掉；跑测试前先 unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR，HOME 和临时目录放在 /tmp/r38-review2/home、/tmp/r38-review2/tmp。不打印凭证，不改任何被审的文件。

请核你第五次的 4 条改到位没有：
1. docs/product/ACCEPTANCE.md 的 pytest 行：现在写的是「457 条全过（收集到的条数。最后一次整遍跑过的是 a592d613：455 条全过；……457 条的整遍在合并之后的主线上跑，见 m27……）」。实跑文档守卫（应 13 passed）。
2. docs/product/AI-HALLUCINATION-LOG.md 第 277 行（原第 274 行）的转义是不是一个反斜杠了。
3. scripts/tests/product_docs_tables_test.py 新加的 test_plan_and_release_notes_are_in_scope：把范围缩回 docs/product 时它红不红（m26 的 tdd/red-17a-scope-not-pinned.txt 是作者拿你的改法跑的输出）；有没有别的改法能绕过它。
4. PR #70 的正文（gh pr view 70 --repo CrepuscularIRIS/Hivebot --json body --jq .body）：提交表的顺序、「数」那个标题、第八遍和第九遍两条的起止时刻（对着 m26 的 rerun-accept-8/out/01-pytest.txt、rerun-accept-8/accept.driver、rerun-accept-9/ 下同样的两个文件核）。
另外顺手看一眼：新写的几段（证据页 README「只读审查」第五次那一段和处置表、work/LOG.md 末尾三段、H-209 和 H-210、RELEASE-NOTES、KNOWN-ISSUES 第四节那一句）和记录对不对得上；幻觉日志的行数和分类计数（实数 210）；62818493..dc7f6906 新增的行里有没有凭证、占位、坏表。

不用看：以前核过又没改的部分；全量、清单、20 单元不用重跑。这是合并前的最后一次，没有必改的就合并。