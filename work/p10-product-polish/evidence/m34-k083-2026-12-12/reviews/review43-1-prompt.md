只读审查：PR #77（Hivebot）合并之前。四个提交 80aeb909..a695af73（分支 p10-r43-log）。
检出在 /tmp/bot-wt/r43-review（a695af73，干净）。只读：不改检出里的文件、不提交、不推送、不起 DS-Bot 界面、不用网关 key。
要做实验就在 /tmp/r42-review/r43a/ 下做（把要改的脚本拷一份出去再改）；动过检出里的文件必须还原，收尾时 git status --porcelain 要为空。
先看 PR 正文（/tmp/r43-run/pr-body-77.md），再看 git log --stat 80aeb909..a695af73、两个证据页的 README（work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/、m34-k083-2026-12-12/），
以及改动：m2 的 scripts/gui-footprint-check.sh（git diff 80aeb909 a695af73 -- work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08）、scripts/tests/ui_footprint_goto_team_test.py、scripts/tests/page_wait_test.py、六个文档的 diff。
要你回答五件事：
(1) 改法对不对：对着 m34 的 case3/*.run.out 和截图，改后的两条页面表达式（只到设置窗左栏里找、只认 aria-current=page）和 open_settings 的那一条在 0.4.7 的结构上认不认得准；有没有把别的情况判错（例如左栏里有两项同名的钮、当前页的钮没有 aria-current、设置窗没开）。
(2) 测试钉没钉住：自己至少做两个和 m34 第 4 节不同的变异，看该红的红不红；m34 里说「对着没改的脚本 6 条红」你自己核一遍。
(3) 文档和证据对不对得上：抽 8 个数（时刻、条数、rc、sha256 前 16 位）回到原件核；ACCEPTANCE 的 pytest 行和实际收集到的一致吗（跑 python3 -m pytest -q scripts/tests/product_docs_tables_test.py 和 scripts/tests/evidence_checksums_test.py）。
(4) 幻觉日志 H-257 到 H-259 的说法准不准；有没有该记而没记的。
(5) PR 正文里有没有说过头的。
省着用上下文：长文件用 grep / tail / 区间读，不要整份读 work/LOG.md；先把结论骨架写进输出文件，再逐条补。
输出写到 /tmp/r39-run/keep/review43-1.md：第一行是结论（通过 / 不通过；阻塞 N 条、不阻塞 M 条）；然后逐条写：编号、阻塞还是不阻塞、文件和行号、证据（命令和输出摘录）、建议。
最后一段写你实际做了什么核验（命令、在哪里跑的）。做完只回复我结论那一段的原文。