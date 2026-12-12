只读审查：PR #78（Hivebot）合并之前。一个提交 4eedec91..e7bf9ef2（分支 p10-r43b-log）。这一笔不动产品代码（scripts/、app/ 没改），只入证据页 m35 和六个文档。
检出在 /tmp/bot-wt/r43-review（e7bf9ef2，干净）。只读：不改检出里的文件、不提交、不推送、不起 DS-Bot 界面、不用网关 key。
要做实验就在 /tmp/r42-review/r44a/ 下做（要改的脚本拷一份出去再改）；动过检出里的文件必须还原，收尾时 git status --porcelain 要为空。
先看 PR 正文（/tmp/r43-run/pr-body-78.md），再看 git log --stat 4eedec91..e7bf9ef2、证据页的 README（work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md）和六个文档的 diff（git diff 4eedec91 e7bf9ef2 -- work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md）。
要你回答五件事：
(1) 回测的证据够不够：m35 里的输出文件（pytest.txt、model-check.txt、doc-guards.txt、verify.txt、sums.txt、accept/run.out、first/ 下那一份）能不能支撑「PR #77 合并之后在合并提交 4eedec91 上回测通过、入库的验收清单 14 步一致」这个说法；第一遍的 FAIL 是不是只因为核对脚本调错了——first/verify.txt 里 docs-r43c 那一步的 AssertionError，和 verify-r35.sh 在合并提交上会碰到的情况（它比的是第五个提交的 m34：133 行 51 个文件，红 6 条；合并提交上是 139 行 59 个文件，红 9 条）对不对得上。
(2) 数对不对：抽 10 个数（时刻、条数、rc、步骤用时、sha256 前 16 位）回到原件核；README 里点到的入库文件是不是都在、文件表和目录里的文件是不是一一对应；在检出里跑 sha256sum -c --quiet SHA256SUMS；跑 python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py。
(3) 重出：在 /tmp/r42-review/r44a/ 下开一个干净检出（git worktree add --detach），跑 m35 的 patches/verify-r37.sh，看是不是 PASS（要 /tmp/r43-run 在，只读它的文件）；再自己核 mk35.py 里解析清单 run.out 的那一段——步骤行的正则认不认 02b、04b，14 步的名字对不对，每步 rc 是不是和期望比而不是都要求 0（04 的期望是 4）。
(4) 文档：work/LOG.md 新加的两段、幻觉日志 H-265、H-266 的说法准不准（对着 /tmp/r43-run/ 里的原件：post-merge-77-first.sh 和 post-merge-77.sh 的 diff、postmerge77-first.out、pr-merge.json）；有没有该记而没记的。
(5) PR 正文和提交说明里有没有说过头的。
省着用上下文：长文件用 grep / tail / 区间读，不要整份读 work/LOG.md；先把结论骨架写进输出文件，再逐条补。
输出写到 /tmp/r39-run/keep/review44-1.md：第一行是结论（通过 / 不通过；阻塞 N 条、不阻塞 M 条）；然后逐条写：编号、阻塞还是不阻塞、文件和行号、证据（命令和输出摘录）、建议。
最后一段写你实际做了什么核验（命令、在哪里跑的）。做完只回复我结论那一段的原文。
