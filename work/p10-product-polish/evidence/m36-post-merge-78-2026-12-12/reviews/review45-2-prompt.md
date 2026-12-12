只读复查：PR #79（Hivebot）第 2 个提交 038728a7（6db1ddb7..038728a7），只核这一个提交——它是对你上一次 7 条不阻塞的处置。
检出在 /tmp/bot-wt/r45-review（038728a7，干净）。只读：不改检出里的文件、不提交、不推送、不起 DS-Bot 界面、不用网关 key。
要做实验就在 /tmp/r44-review/r45b/ 下做（要改的脚本拷一份出去再改；不要改 /tmp/r44-run、/tmp/r43-run 里的原件）；动过检出里的文件必须还原，收尾时 git status --porcelain 要为空。
先看 PR 正文（/tmp/r44-run/pr-body-79.md，已更新），再看 git log --stat 6db1ddb7..038728a7、m36 的 README 第 1 到 5 节和复现一节、六个文档的 diff（git diff 6db1ddb7 038728a7 -- work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md docs/product/AI-HALLUCINATION-LOG.md docs/product/KNOWN-ISSUES.md）。
要你回答四件事：
(1) N1 的处置对不对：mk36.py 的 own()/own_rd()/own_mt() 是不是真的做到「/tmp/r44-run 里在就以它为准、不在就只用树里入库的那一份」；patches/ext-test.py 的三种情形是不是各说明一件事（把 /tmp/r44-run 换成不存在的目录，重出来的一样；原件被改过时拦下；回测的原件目录 /tmp/r43-run 不在时明确失败而不是悄悄过）；你自己再换一种情形核一遍（例如只把 /tmp/r44-run 里这一笔的某一个脚本改一个字节，或者只把树里入库的某一个脚本改掉，看是不是拦下——在你自己的拷贝里做）；README 复现那一句和 verify-r41.sh 的头注释写全了没有。
(2) N2 的处置对不对：README 第 3 节现在的依据（相对 4eedec91 的全部改动只有 m35 和六个文档，验收清单和演示脚本不读它们）是不是比原来的更站得住；mk36.py 里取「验收清单和演示脚本调到的脚本」的那一段是不是真从 accept.sh、demo-run.sh 里读出来的；你上一轮列的调用有没有漏掉的。
(3) N3 到 N7 的处置对不对：H-274 到 H-276 的「何时」、H-275 并进 --help 那一次、pr-merge.txt 的说法、「十二个证据目录」的名单说法、work/LOG.md 第一段点全文件、PR 正文「五个文档」；K-086 的说法和它在 PLAN、KNOWN-ISSUES 里的两处。
(4) 重出和数：在 /tmp/r44-review/r45b/ 下开一个干净检出，跑 m36 的 patches/verify-r41.sh，看是不是 PASS（只读 /tmp/r43-run、/tmp/r44-run 里的文件）；抽 6 个数回到原件；sha256sum -c；三个文档守卫。新记的 H-277 到 H-279 的说法准不准、有没有该记而没记的；PR 正文和第 2 个提交的说明里有没有说过头的。
省着用上下文：长文件用 grep / tail / 区间读，不要整份读 work/LOG.md；先把结论骨架写进输出文件，再逐条补。
输出写到 /tmp/r44-run/keep/review45-2.md：第一行是结论（通过 / 不通过；阻塞 N 条、不阻塞 M 条）；然后逐条写：编号、阻塞还是不阻塞、文件和行号、证据（命令和输出摘录）、建议。
最后一段写你实际做了什么核验（命令、在哪里跑的）。做完只回复我结论那一段的原文。
