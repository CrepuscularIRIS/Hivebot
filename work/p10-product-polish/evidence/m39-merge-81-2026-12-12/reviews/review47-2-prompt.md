请接着做一次确认（review47-2），还是只读、中文，纪律同上一份任务书。作者保证：从现在起到你交结论之前，不改 /tmp/r47-run 里的任何原件。

## 审什么
你上一份结论（review47-1，八条不阻塞）的处置，在 PR #82 的第二个提交 `dd32784e` 里（父提交 `c97ee0f5`）。
- 检出（只读，已挪到 dd32784e；跑之前 git status --porcelain 应为空）：/tmp/bot-wt/r48-review
- 你的实验目录还是 /tmp/r47-review/（可以再开一份克隆，例如 git clone -q /tmp/bot-wt/r48-review /tmp/r47-review/clone2）
- 原件：/tmp/r47-run（这一笔自己的脚本：mk39.py、docs-r47a.py、verify-r47.sh、patch-drv81.py、build-59.sh、msg-r47b.txt、两份审查结论和任务书）；/tmp/r46-run（pre-merge-81.sh、post-merge-81.sh 的原件——这一笔也改了它们的旧话）；/tmp/r45-run、/tmp/r45-review 同上一次。
- 提交说明：/tmp/r47-run/msg-r47b.txt；入库脚本的输出：/tmp/r47-run/build-59.out（BUILD RESULT: PASS）。

## 请逐条确认（每条写文件和行号、命令的原样输出片段）
1. 你上一次八条是不是都处置了、处置写得对不对：
   ① 审查期间改了原件——现在树里的九份「自己的」文件（m39/patches 下 mk39.py、docs-r47a.py、verify-r47.sh、build-58.sh、build-59.sh、msg-r47a.txt、msg-r47b.txt、patch-m38b.py、patch-drv81.py、pre-merge-82.sh 和 reviews 下四份）和 /tmp/r47-run 的原件逐字节相同（cmp）；
   ② mk39.py 数带清单的目录改成只数到 m39——请像上次那样临时放一个带空清单的 m40 目录（只在你的克隆里）验证只比对不红，跑完删掉；
   ③ 起跑时刻：m39/pr-body-81.md 和 /tmp/r46-run/pr-body-81.md 逐字节相同；mk39.py 从它第 17 行读 21:14:51；README 2b 节那一格和 work/LOG.md 里注明了没有单独的输出文件；
   ④「复现」一节：现在写的目录和 mk39.py、verify-r47.sh 真正读的一致吗（逐个对）；verify-r47.sh 头注释改对了吗；「m32 入库的 mksums.py」那句改对了吗；
   ⑤ 两份驱动：m38/patches/pre-merge-81.sh、m39/patches/pre-merge-81.sh、m39/patches/post-merge-81.sh 和 /tmp/r46-run 的原件逐字节相同；改动只落在注释和用法行（和 c97ee0f5 比 diff），脚本里真正用的变量没变；README 第 2 节和 2b 节各加了那一句；
   ⑥ 更新说明三处都改成「复现」补不了（原件清掉了），全文件里没有「README 仍缺」；
   ⑦ H-307、H-308 的「在哪」一格不再引自己；全表没有别的一行自己引自己（H-27 除外）；
   ⑧ 版本行改成「晚上」。
2. 第二个提交新加的内容有没有新错：work/LOG.md 新加的「第一个提交的只读审查」一段（事实、数、括号）；四段的先后顺序（第二次确认 → 合并 → 合并前后的回测 → 只读审查）；幻觉日志 H-309 到 H-313 五行的八个格子都有内容，分类和版本行的数对得上（事实记错 79、工具误用 106、结论下早了 27、判据写错 93、误操作 8，共 313）；m39 的 README 4b 节那张表对你八条的转述和你的原文一致；「一句话结论」第 4 点。
3. 重放链：在你自己的克隆里原样跑 bash work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh <克隆> /tmp/r47-review/verify2，要 VERIFY RESULT: PASS（这次不用换原件）；docs-r47a.py 严跑「已写 7 个文件；已改 17、新加 4、已有 0」、干跑「干跑 7 个文件；已改 0、新加 0、已有 21」；七个文件和提交里的逐字节相同。m38 重出「这一页和重出来的一样（108 行，33 个文件）」、m39 重出一样。
4. m38 的四个脚本在上一个提交的基础上这一笔又改了 pre-merge-81.sh 的用法行：确认 m38 的 README 没变（52ac7fd5 和 dd32784e 之间）、m38 的清单过。
5. 范围：git diff --name-only 52ac7fd5 dd32784e -- scripts app 为空；两个提交合起来改动只落在证据目录（m38、m39）、六个文档里的五个、阶段报告、交接里；新增内容里没有凭证、令牌、带 token 的地址。
6. 四个文档守卫在你的克隆里 42 passed。
不用重跑全量、model_check、验收清单和演示。

## 交付
写到 /tmp/r47-review/review47-2.md：第一行「通过；阻塞 N 条、不阻塞 M 条」或「不通过；…」，然后阻塞的、不阻塞的（在哪、是什么、证据、建议），最后列核过什么、没核什么。写完把全文作为最终回答。