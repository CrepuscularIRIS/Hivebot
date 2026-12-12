复查任务 recheck41-1：PR #75 在你审查过的 301be4ee 之后又进了两个提交——b76d0504（3/3：你上次 6 条不阻塞的处置，加 H-233）和 cd8975ed（4/4：入库的 verify-r41.sh 步骤顺序改正）。只读复查这两个提交（范围 301be4ee..cd8975ed，17 个文件）。

你的检出已经挪到 cd8975ed：/tmp/bot-wt/r41-review。别在里面改文件；要跑东西就像上次那样 git clone --shared 一份到 /tmp/r41-review/copy2 再跑。/tmp/r41-run、/tmp/r39-run 里的原件只读，不要改。

结论写到 /tmp/r41-review/recheck-1.md：第一行是总结，倒数第一行写「结论：通过」或「结论：不阻塞通过」或「结论：不通过」；分「阻塞」「不阻塞」「核过的」「没核的」四段，每条带证据（命令和输出）。作者自己的说法（PR #75 正文、提交说明、work/LOG.md 第 41 轮「处置（第二个提交）」「更正（第四个提交）」）都只是说法，不是证据。

请逐条核：
1. 你上次的 6 条各自改对了没有：m31 的 patches/docs-r41a.py 第 4 行；README「复现」里 verify-r40.sh 那一行；合并时刻（提交时刻 06:17:33 对 gh 的 mergedAt 06:17:34——用 git show -s --format=%ct 51523a64 换算成机器当地时间核；README、work/LOG.md、更新说明、PR 正文各处是否一致）；更新说明里 H-231 的轮次；PLAN 第 41 轮那一行；「又出的错」一段和 H-232 的两处。
2. H-233 那一行各栏的事实（错在哪、为什么、谁发现的、怎么纠正的）；幻觉日志主表行数和分类计数是否还是对得上（233）。
3. 更新说明最上面新加的一节里的事实（数字、路径、时刻）和别处是否一致。
4. m31 的 patches/verify-r41.sh：在一份干净检出上跑一遍（它要 /tmp/r39-run、/tmp/r41-run 在，只读；输出目录自己选），是不是 PASS、每一步的期望是不是写死的且合理；再确认 b76d0504 那一版确实会 FAIL（git show b76d0504:work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/patches/verify-r41.sh，或对 /tmp/r41-run/postmerge75-b.out）。作者说 cd8975ed 上 PASS 的输出在 /tmp/r41-run/postmerge75-c.out 和 /tmp/r41-run/postmerge75-c/verify.out。
5. build-41.sh 的改动：put() 重跑时认「HEAD 里已有且和源文件相同」；五个文档先退回 51523a64 再从头重放；strict 开关认正文。有没有新问题（put() 会不会放过「HEAD 里有、源文件不一样」的情况；重放一遍之后五个文档是不是和提交里的一样）。
6. m31 重出是不是逐字节可复现（patches/mk31.py 干跑）；reviews/ 新加的两份和 /tmp/r39-run/keep/review41-1.md、review41-1-prompt.md 逐字节相同；REV_SHA 记的 sha256 前 16 位对得上。
7. work/LOG.md「更正（第四个提交）」一段的事实（b76d0504 的 verify-r41.sh 哪一步 AssertionError、在哪个提交的干净检出上跑出来的）。
8. 作者在 PR 正文「作者的更正」里自己说的几条是否属实（gh pr view 75 --json body -q .body）。

不要跑全量测试（机器负载高）；三个文档守卫可以跑（env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py）。
