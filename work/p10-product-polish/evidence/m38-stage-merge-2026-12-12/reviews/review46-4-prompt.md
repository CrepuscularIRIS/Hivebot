只读核对（第四次，短）：PR #81 的提交 e1f4c624（7ef6e23e..e1f4c624，41 个文件）——第 45 轮收尾这一笔
你是新请的只读审查者（另一位审查者前三次的结论在 m37、m38 的 reviews/ 里，可以读来对照；那一位这次没有看完）。这一笔只动证据和文档。请核下面几件，不要重审整棵树。

检出：/tmp/bot-wt/r47-review（已经在 e1f4c624，只读，不要在里面写东西）。可以写的只有 /tmp/r45-review/。
结论写到 /tmp/r45-review/review46-4.md，第一行写「通过；…」或者「不通过；…」，后面分「核过的」「没核的」「改出新错的」。
不要跑全量 pytest、验收清单、演示（作者的整遍另跑）；可以跑那一条守卫测试、sha256sum -c、mk37.py 和 mk38.py 只比对、verify-r46.sh（要 /tmp/r46-run、/tmp/r45-run、/tmp/r44-run、/tmp/r43-run、/tmp/r32-run 在；跑的话把检出还原干净）。

要核的：
1. 你上次（review46-3）四条残留的处置：
   - N1 ACCEPTANCE.md 表头那一句（证据列带提交号的到底是不是 AC-1、AC-6、AC-8、AC-10 四行，AC-2 的在不在「怎么验」列）。
   - N2 PLAN.md 的 K-055 行：两个提交上的数和提交号；「每收一批证据脚本就多几行」这句说得对不对。
   - N3 RELEASE-NOTES.md 里「两处错」改成「三处」；N4 m37 的 3c 节和 work/LOG.md 里「改了一处」改成「四处」（docs-r45b.py 在第三个提交里到底改了几处）。
2. 证据页 m38（work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/）：
   - merge.txt 和 git（合并提交 7ef6e23e 的父提交、树、三个提交、相对 f86ad56a 的改动数）对不对；pr-merge.json、pr-merge.txt 的说法（「gh 自己的输出没有留」）。
   - 回测的读数和 /tmp/r45-run/postmerge80/ 的原件逐字节相同吗；driver.out 是不是 /tmp/r45-run/postmerge80.out；premerge/ 六份是不是 /tmp/r45-run/premerge80c/ 和 premerge80c.out 的原样。
   - README 里每句带数的话能不能回到原件（起跑和收的时刻、负载、48 / 49 个带清单的目录、「清单和演示脚本调到的脚本所在的目录改了的文件数 0」）。
   - mk38.py 只比对 rc=0；SHA256SUMS 覆盖的文件都对。
3. m37 的三个脚本在这一笔里改了，这是我最想请你盯的地方：
   - mk37.py 的 3c 节那一句（N4）；mk37.py、docs-r45b.py、docs-r45c.py 里「要查的页 34 页」那个读数改成只数到 m37（加了 m38 之后树上是 35 页）。
   - 请确认这个改法没有改变「以前那两个提交的文档是什么样」：在一个干净克隆里，把六个文档退回 ba8a23b7、阶段报告、交接、T28b.md 退回 0a080610，用这一笔里（改过之后）的 docs-r45b.py、docs-r45c.py 依次重放，结果应该和 8ddf36e5 里那九个文件逐字节相同（git show 8ddf36e5:<路径> 去比）。
   - m37 重出来和提交里的一样吗（README 188 行、71 个文件）；m37 里改了的文件只有 README、SHA256SUMS、mk37.py、docs-r45b.py、docs-r45c.py 这几个吗；/tmp/r45-run 的原件和树里的是否同步。
4. 文档：verify-r46.sh（依次重放 r45b、r45c、r46a）；四个文档守卫；work/LOG.md 第 45 轮末尾四段里的数；ACCEPTANCE 的 pytest 行（「整遍跑过的十七次」的头两个）和 §4 的 m38 一行；PLAN 的三行（第 45 轮打勾、快进目标、K-055）；HANDOFF 的四行；阶段报告的两处；幻觉日志 H-300 到 H-302 各格是否属实、表头的分类数（事实记错 75，共 302）。
5. 有没有改出新错；有没有带进凭证、配对码、带 token 的地址；scripts/、app/ 相对 7ef6e23e 是不是一个文件都没动。
