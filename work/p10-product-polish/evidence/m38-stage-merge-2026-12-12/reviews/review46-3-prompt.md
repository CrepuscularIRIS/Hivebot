只读复查（第三次，很短）：PR #80 的第三个提交 8ddf36e5（0a080610..8ddf36e5，24 个文件）
你是上两次审过这一段分支的同一位审查者（结论在 m37 的 reviews/review46-1.md、reviews/review46-2.md）。这次只核一件事：你上次提的十条不阻塞（C1–C10）和「顺带」那一条，第三个提交是不是照说的处置了，有没有改出新错。不要重审整棵树，不要重开已经结掉的 B1–B9。

检出：/tmp/bot-wt/r46-review（已经切到 8ddf36e5，只读，不要在里面写东西）。
可以写的只有 /tmp/r45-review/ 这个目录。结论写到 /tmp/r45-review/review46-3.md，第一行写「通过；…」或者「不通过；…」，后面分「核过的」「没核的」「改出新错的」。
不要跑全量 pytest、验收清单、演示（作者的整遍另跑）；可以跑那一条守卫测试、sha256sum -c、mk37.py 只比对、verify-r45.sh（要 /tmp/r45-run、/tmp/r44-run 在；跑的话把检出还原干净）。

逐条要核的：
- C1 STAGE-REPORT-2026-12-12.md 里「没有清单的三个目录」点名列全了吗（实际是 base-eval-2026-12-08、m1-permissions-2026-12-08、product-audit-2026-12-08）；LOG 第 45 轮那一处也改了吗；docs-r45c.py 里有没有对应的断言。
- C2 m37/README.md 第 1 节的算式（40 = m36 32 + m35 2 + 6）；mk37.py 里那行盖数的死代码删了吗。
- C3 scripts/tests/evidence_readme_sources_test.py 里还有没有占位 __SCOPE2__。
- C4 ACCEPTANCE.md 表头那句；C5 PLAN.md 的 K-086 行；C6 PLAN.md 的 K-055 行的数（70 行、67 个文件——请按登记的数法再确认一次）。
- C7 守卫补上「只写文件名点到的脚本」（BARE 正则）：第三版的测试放到 0a080610 的树上跑是不是红在 m37（m37/tdd/scope3-red-on-0a080610.out），现在是不是 5 passed、gaps() 还是 6 页 53 处、要查的页 34 页；有没有因为放宽把别的页拉进来而没人管。
- C8 m37/README.md 里 mk30.py 的拼错；C9「三条」改「四条」。
- C10 STAGE-REPORT、HANDOFF 里指向 m37 的行号引用改成按节引用之后，指的内容还对吗；RELEASE-NOTES 的行号（:13、:20）对吗。
- 顺带：work/tickets/receipts/T28b.md 的冲突块（原来第 27 到 43 行，HEAD 一侧 14 行里 12 行非空、另一侧空）是不是只删了三行标记、正文没丢。
- 幻觉日志新记的 H-295 到 H-299：每一格是不是真有其事；表头的分类数（事实记错 72、工具误用 99，共 299）对不对。
- m37 的 3c 节说的和实际做的一致吗；m37/SHA256SUMS 覆盖的文件都对吗。
- 第三个提交里有没有改到 scripts/、app/ 里除那一条测试以外的东西；有没有带进凭证、配对码、带 token 的地址。
