只读审查：PR #79（Hivebot）合并之前。一个提交 f095e31f..6db1ddb7（分支 p10-r44a-log）。这一笔不动产品代码（scripts/、app/ 没改），只入证据页 m36 和六个文档。
检出在 /tmp/bot-wt/r45-review（6db1ddb7，干净）。只读：不改检出里的文件、不提交、不推送、不起 DS-Bot 界面、不用网关 key。
要做实验就在 /tmp/r44-review/r45a/ 下做（要改的脚本拷一份出去再改）；动过检出里的文件必须还原，收尾时 git status --porcelain 要为空。
先看 PR 正文（/tmp/r44-run/pr-body-79.md），再看 git log --stat f095e31f..6db1ddb7、证据页的 README（work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/README.md）和六个文档的 diff（git diff f095e31f 6db1ddb7 -- work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md）。
要你回答五件事：
(1) 回测的证据够不够：m36 里的输出文件（pytest.txt、model-check.txt、doc-guards.txt、verify.txt、verify/verify.out、sums.txt、driver.out）和 /tmp/r43-run/postmerge78/ 里的原件是不是逐字节相同，能不能支撑「PR #78 合并之后在合并提交 f095e31f 上回测通过」这个说法；「验收清单不用重跑」的依据（driver.out 的头两行）成不成立——自己用 git diff --name-only 4eedec91 f095e31f -- scripts app 和清单、判据脚本所在的两个目录（work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts、work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts）核一遍。
(2) 数对不对：抽 10 个数（时刻、条数、rc、sha256 前 16 位）回到原件核；合并记录 merge.txt 里的提交、父提交、树和 git 里的是不是一致；README 里点到的入库文件是不是都在、文件表和目录里的文件是不是一一对应；在检出里跑 sha256sum -c --quiet SHA256SUMS；跑三个文档守卫：python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py
(3) 重出：在 /tmp/r44-review/r45a/ 下开一个干净检出（git worktree add --detach），跑 m36 的 patches/verify-r40.sh，看是不是 PASS（要 /tmp/r43-run 在，只读它的文件）；再看 mk36.py 的来源清单和它读数的几处断言：pr-merge.txt 是不是只有一行、入库的驱动里核对脚本那一步用的是不是 verify-r39.sh、十二个目录的名字对不对。
(4) 文档：work/LOG.md 第 44 轮一节的三段、PLAN 的两行、ACCEPTANCE 的两处、更新说明的一节、幻觉日志 H-273 到 H-276 的说法准不准（对着原件：/tmp/r43-run/pr-merge-78.json、pr-merge-78.txt、postmerge78.out、postmerge78/ 下的各份输出；H-273 到 H-276 说的四次白跑没有落盘的原件，第三条可以看 /tmp/r43-run/build-49.out 和 strict-g.txt 现在是什么样，第四条看 /tmp/r43-run/verify-r39.out/——只判断这几条的说法有没有和盘上能看到的对不上）；有没有该记而没记的。
(5) PR 正文和提交说明里有没有说过头的。
省着用上下文：长文件用 grep / tail / 区间读，不要整份读 work/LOG.md；先把结论骨架写进输出文件，再逐条补。
输出写到 /tmp/r44-run/keep/review45-1.md：第一行是结论（通过 / 不通过；阻塞 N 条、不阻塞 M 条）；然后逐条写：编号、阻塞还是不阻塞、文件和行号、证据（命令和输出摘录）、建议。
最后一段写你实际做了什么核验（命令、在哪里跑的）。做完只回复我结论那一段的原文。
