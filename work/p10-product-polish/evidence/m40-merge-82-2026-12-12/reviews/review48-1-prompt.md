只读审查：Hivebot 仓库 PR #83（第 46 轮收尾这一笔）的提交 6e0e441a。你是独立审查者，只找真问题，每条附文件和行号与证据；不改任何入库文件，不推送，不合并。

## 审什么
- 仓库：/home/lingxufeng/bot（主工作区，别在里面改东西，也别切它的分支）。请自己开一个只读检出：`git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r49-review 6e0e441a`（已存在就先用原来的）。基准是主线 1add7b5c（PR #82 的合并提交）。只看这一笔增量：`git diff --stat 1add7b5c 6e0e441a`（42 个文件，+1472 −19）。
- 这一笔只动证据和文档：新证据页 work/p10-product-polish/evidence/m40-merge-82-2026-12-12/（补记 PR #82 的合并和合并后的回测、它三个提交合并之前的三遍、第三个提交的确认 review47-3）；m39 改了 4 个文件（README「复现」里两处措辞、mk39.py、verify-r47.sh 的头注释——确认 review47-3 的两条）；六个文档（work/LOG.md 加第 46 轮小节、PLAN 两行、ACCEPTANCE 三处、更新说明顶部一节、幻觉日志 H-316/H-317 与计数、交接四行）。提交说明见 `git log -1 6e0e441a`。
- 原件（只读，别改）：/tmp/r47-run（PR #82 的运行目录：pr-merge-82.json、postmerge82/、premerge82/、premerge82{,b,c}.out、postmerge82.out、review47-3.md 等），/tmp/r48-run（这一笔的运行目录：mk40.py、docs-r48a.py、docs-r48a-body.py、gen-docs-r48a.py、build-61.sh、verify-r48.sh、patch-m39.py、pre-merge-83.sh、post-merge-83.sh、derive.py）。作者在审查期间不会再改 /tmp/r48-run 里已有的文件。你自己的临时文件都放 /tmp/r48-review/ 下。
- 入库的核对脚本：`bash work/p10-product-polish/evidence/m40-merge-82-2026-12-12/patches/verify-r48.sh <检出> /tmp/r48-review/verify`（要求检出干净；它会把六个文档、交接退回去依次重放五个文档脚本再还原；m37、m38、m39、m40 重出要的原件在 /tmp/r44-run、/tmp/r45-run、/tmp/r46-run、/tmp/r47-run 等，都在机器上）。

## 请核这些
1. 范围：相对 1add7b5c，scripts/、app/ 一个文件都没动；改动只落在证据目录和六个文档里（交接算 work/ 下）。
2. m40 的 30 来个文件和 /tmp/r47-run 的原件逐字节相同（除了 merge.txt 是生成的、README 和清单是重出的、这一笔自己的脚本以 /tmp/r48-run 为准）；merge.txt 和 git 一致（父提交、树、三个提交、改动数 52 = 证据 45 + 五个文档 5 + work 两份 2）；README 里的每个数（全量 222.12s、守卫 3.11s、50 个目录、三遍合并前的数、收的时刻）对得上原件；README 的说法有没有不准的（例如「前两遍只留了汇总行」「第一遍没开检出」有没有依据——后者没有原件，只有作者的说法，看它有没有如实说明）。
3. m39 的改动是不是只有那三处字符串（对 1add7b5c 的 diff）；README 是不是只改了两行；改后的说法对不对（m38 的只比对到底要不要 /tmp/r46-run：可以看 m38 的 mk38.py）。
4. 六个文档的新文字逐行核：数字、提交号、时刻、括号成对、行号引用（交接里引的 PLAN.md:120、:133，ACCEPTANCE.md:105 等）指的还是那一行；幻觉日志的分类计数（事实记错 81、工具误用 108）和主表一致、H-316/H-317 两行的出处对不对；更新说明和 LOG 的说法是否互相一致。
5. 有没有留下过时的说法：六个文档、README、教程里还有哪里把主线说成 52ac7fd5 或更早、把 PR #82 说成开着（注意区分「历史记录」和「现状描述」；交接第 1 节有一段是合并之前写的，开头有作者的更正说明）。
6. 四个文档守卫（scripts/tests/product_docs_tables_test.py、evidence_checksums_test.py、newcomer_docs_test.py、evidence_readme_sources_test.py）在你的检出里跑一遍；入库的核对脚本 verify-r48.sh 在你的检出里跑一遍。
7. 敏感内容：这一笔新增的行里有没有凭证、配对码、带 token 的地址。
8. 全量 pytest 和合并后回测的驱动不用重跑（作者的合并前整遍在跑，结果会写进 PR 正文）。

## 怎么报
把结论写到 /tmp/r48-review/review48-1.md：第一行写「通过；阻塞 N 条、不阻塞 M 条。」或「不通过；…」；然后分「阻塞」「不阻塞」两节，每条写在哪（文件:行号）、是什么、证据（命令和输出）、建议；再写一节「核过什么」（逐项列出你实际跑了什么、看到了什么），最后一节「没核的」。看不准的写成问题而不是放行。最后在回复里给出结论文件的全路径、行数和 sha256 前 16 位。