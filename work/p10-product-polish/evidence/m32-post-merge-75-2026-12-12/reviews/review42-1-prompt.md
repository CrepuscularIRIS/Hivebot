只读审查任务 review42-1：审 PR #76（第 42 轮第一笔），范围 f00298eb..0f8bbc7d（两个提交：d4dee199、0f8bbc7d；25 个文件）。它只该动文档和证据。

你的检出在 0f8bbc7d：/tmp/bot-wt/r42-review（游离的 worktree）。别在里面改文件；要跑东西就 git clone --shared 一份到 /tmp/r42-review/copy 再跑。/tmp/r42-run、/tmp/r41-run、/tmp/r39-run 里的原件只读，不要改。

结论写到 /tmp/r42-review/review-1.md：第一行是总结，末行写「结论：通过」或「结论：不阻塞通过」或「结论：不通过」；分「阻塞」「不阻塞」「核过的」「没核的」四段，每条带证据（命令和输出）。作者的说法（PR #76 正文、两个提交的说明、work/LOG.md 第 41、42 轮新加的段落、m32 的 README）都只是说法，不是证据；数要自己对。

请逐条核：
1. 范围：git diff --stat f00298eb 0f8bbc7d；git diff --name-only f00298eb 0f8bbc7d | grep -c '^scripts/\|^app/' 要是 0；新文件的模式。
2. d4dee199：是不是只动 m31 的 patches/build-41.sh 的一行注释和 SHA256SUMS；m31 的 verify-r41.sh 在 d4dee199 的干净克隆上是不是 PASS（作者说输出在 /tmp/r42-run/verify-m31-b1/）。
3. m32（work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/）：
   - README 里的每个数和时刻，对它的来源文件（pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt、verify-r41.out、verify.stdout 的原件在 /tmp/r41-run/postmerge75/，pr-merge.json 也在那里）和 git（合并提交 f00298eb 的父提交、树、提交时刻；gh pr view 75 的 mergedAt）。
   - 「07:54 起跑，07:58 收」「五个提交，9eb7fa4d 到 df62f178」「相对 51523a64 scripts/、app/ 一个字节没动」这几句。
   - merge.txt 和 git log、pr-merge.json 对不对。
   - reviews/ 两份和 /tmp/r39-run/keep/recheck41-2.md、recheck41-2-prompt.md 逐字节相同；README 里写的 sha256 前 16 位对不对。
   - mk32.py 干跑是不是逐字节可复现（README 58 行、19 个文件）。
   - 入库的 patches/ 里 docs-r42a.py 第 4 行的用法行写的文件名对不对（第 41 轮在这一种地方错过两次）。
4. 文档：
   - work/LOG.md：第 41 轮新加的「第二次复查」「合并」两段、新开的第 42 轮一节，事实对不对（对照 /tmp/r41-review 下的原件已经不在，用 /tmp/r39-run/keep/recheck41-2.md 和 PR #75 正文）；第 40、41 轮原有的段落没被改（git diff f00298eb 0f8bbc7d -- work/LOG.md 只有加行）。
   - PLAN：快进目标、第 41 轮打勾、运行目录归档、新开的两行。
   - ACCEPTANCE：pytest 那一行（最后一次整遍跑过的是 f00298eb、整遍跑过八次、新加那一项的数和路径）；§4 新加 m32 一行。
   - 更新说明：PR #75 那一节的三条改动。
   - 幻觉日志没动（还是 235 行、分类加起来 235）。
5. m32 的 patches/verify-r42.sh：在 0f8bbc7d 的干净克隆上跑一遍，是不是 PASS、每一步的期望是不是写死的且合理；输出目录沿用上一遍（第二次跑、让 mk32.py 失败——可以用一个只拦 mk32.py 的 python3 垫片）必须报 FAIL。
6. m32 的 patches/build-42.sh：第一次入库带不带 --strict-first（开关的方向）、四个文档是不是先退回 d4dee199 再重放、put() 该拒的情况拒不拒。
7. PR 正文（gh pr view 76 --json body -q .body）：提交表、合并后回测、核对三节里的数和路径是否属实（__R1__ 是留给你的）。

不要跑全量测试（机器上有别的训练任务）；三个文档守卫可以跑（env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py）。
