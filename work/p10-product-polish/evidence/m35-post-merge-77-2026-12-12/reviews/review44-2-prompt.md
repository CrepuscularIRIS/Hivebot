只读复查：PR #78（Hivebot）第 2 个提交 b21575cf（e7bf9ef2..b21575cf），只核这一个提交——它是对你上一次 5 条不阻塞的处置。
检出在 /tmp/bot-wt/r43-review（b21575cf，干净）。只读：不改检出里的文件、不提交、不推送、不起 DS-Bot 界面、不用网关 key。
要做实验就在 /tmp/r42-review/r44b/ 下做（要改的脚本拷一份出去再改）；动过检出里的文件必须还原，收尾时 git status --porcelain 要为空。
先看 PR 正文（/tmp/r43-run/pr-body-78.md，已更新），再看 git log --stat e7bf9ef2..b21575cf、m35 的 README 第 4 节和第 5 节、三个文档的 diff（git diff e7bf9ef2 b21575cf -- work/LOG.md work/p10-product-polish/PLAN.md docs/product/AI-HALLUCINATION-LOG.md）。
要你回答四件事：
(1) N1 的答复对不对：m35 的 patches/exp-rewrite-driver.py 是不是真的从入库的两份驱动出发、按当时的第一条命令（cp -p 加 Python 的 open(..., "w") 原地写）重建了中间那一版（少 1 个字节），重放出来的六行和 first/driver.out 第 8 到 13 行是不是一一对应；你自己再换一个改法核一遍（例如把中间那一版再改短或改长 1 个字节，看落点怎么变）；README 第 4 节、H-267、H-268、PR 正文现在的说法还有没有说过头的。
(2) N2 到 N5 的处置对不对：H-265 的「何时」；m35 的 first/ 下三份原件和 /tmp/r43-run/postmerge77-first/ 里的原件是不是逐字节相同；H-270 的说法；work/LOG.md 合并那一句。
(3) 重出和数：在 /tmp/r42-review/r44b/ 下开一个干净检出，跑 m35 的 patches/verify-r38.sh，看是不是 PASS（要 /tmp/r43-run 在，只读它的文件）；抽 6 个数回到原件；sha256sum -c；三个文档守卫。
(4) 幻觉日志 H-268 到 H-270 的说法准不准、有没有该记而没记的；PR 正文和第 2 个提交的说明里有没有说过头的。
省着用上下文：长文件用 grep / tail / 区间读，不要整份读 work/LOG.md；先把结论骨架写进输出文件，再逐条补。
输出写到 /tmp/r39-run/keep/review44-2.md：第一行是结论（通过 / 不通过；阻塞 N 条、不阻塞 M 条）；然后逐条写：编号、阻塞还是不阻塞、文件和行号、证据（命令和输出摘录）、建议。
最后一段写你实际做了什么核验（命令、在哪里跑的）。做完只回复我结论那一段的原文。
