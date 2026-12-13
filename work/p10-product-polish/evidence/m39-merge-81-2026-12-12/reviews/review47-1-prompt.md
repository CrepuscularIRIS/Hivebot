你是 Hivebot 项目的只读审查者（审查 review47-1）。请只在给你的检出和实验目录里工作，用中文回答。

## 审什么
PR #82（第 46 轮，分支 p10-r46-log，一个提交 c97ee0f5，基于 52ac7fd5＝PR #81 的合并提交）。它只动证据和文档，声称做了三件事：
1. 补记 PR #81 的合并和合并后的回测：新证据页 work/p10-product-polish/evidence/m39-merge-81-2026-12-12/（生成脚本 patches/mk39.py；README 的读数都由脚本从原件和 git 里读出来）。
2. 第二次确认 review46-5 的五条小处（m38 的生成脚本说明里的提交号、幻觉日志 H-303 的「在哪」一格、阶段报告 §2.1 和 §3.2 的引用并注明它是 2026-12-12 的阶段快照、pre-merge-81.sh 的提示句、build-57.sh 的一行注释和 docs-r46a.py 的一行备注）。
3. 入库时自己碰到的一处：m38 的 patches/mk38.py 数带清单的证据目录时改成只数到 m38（patches/patch-m38b.py；幻觉日志记 H-307）。

## 在哪
- 检出（只读，不要在里面改任何文件）：/tmp/bot-wt/r48-review（游离检出，在 c97ee0f5 上；跑之前 git status --porcelain 应为空）。
- 你的实验目录：/tmp/r47-review/（随便写；要重放文档就在这里另开一份克隆，例如 git clone -q /tmp/bot-wt/r48-review /tmp/r47-review/clone）。
- 原件（只读）：
  - PR #81 合并后那一遍：/tmp/r46-run/postmerge81.out（＝m39 的 driver.out）、/tmp/r46-run/postmerge81/（pytest.txt、model-check.txt、doc-guards.txt、verify.txt、verify/verify.out、sums.txt）、/tmp/r46-run/pr-merge-81.json、/tmp/r46-run/pr-merge-81.txt、/tmp/r46-run/post-merge-81.sh。
  - 两个提交合并之前的那两遍：/tmp/r46-run/premerge81.out（第一个提交 e1f4c624，只剩汇总行）、/tmp/r46-run/premerge81b.out（第二个提交 eca93cbc）、/tmp/r45-run/premerge81/（第二个提交那一遍的逐项输出）、/tmp/r46-run/pre-merge-81.sh。
  - 第二次确认：/tmp/r45-review/review46-5.md、/tmp/r46-run/review46-5-prompt.md。
  - m38 的原件（这一笔改过四个脚本）：/tmp/r46-run/（mk38.py、pre-merge-81.sh、build-57.sh、docs-r46a.py）。
- 对照：基线 52ac7fd5（git -C /tmp/bot-wt/r48-review diff 52ac7fd5 c97ee0f5）。

## 请逐项核实（每条写文件和行号）
A. m39 入库的每一份输出和原件逐字节相同（cmp）；merge.txt 和 git 一致（合并提交 52ac7fd5 的父提交、树、gh 记的 mergedAt 2026-12-13T02:49:54Z＝当地 21:49:54；PR #81 两个提交 eca93cbc、e1f4c624）；README 里的数（46 个文件＝证据 39＋六个文档里的五个 5＋work 下两份 2；483 passed, 11 subtests passed in 220.18s (0:03:40)；model_check pass=15 fail=0；守卫 42 passed in 2.57s；49 个目录；21:50:26 起跑、21:54:21 收；合并前两遍 219.64s／220.77s 和各自的起跑、收的时刻）逐个对原件。
B. python3 work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py . 在检出里只比对要通过；「复现」一节写的 /tmp 目录和脚本真正读到的一致。
C. 文档改动（work/LOG.md、work/p10-product-polish/PLAN.md、docs/product/ACCEPTANCE.md、docs-public/RELEASE-NOTES.md、docs/product/AI-HALLUCINATION-LOG.md、work/HANDOFF.md、work/p10-product-polish/STAGE-REPORT-2026-12-12.md）：每一句事实都对得上原件；没有说过头（例如把「作者跑的」写成「别人核过」）；没有自相矛盾；括号成对；引用的行号（LOG.md:3164、:3178、:3196、:3216；PLAN.md:126-133、:133；ACCEPTANCE.md:105）指的还是它说的那一行。幻觉日志：H-303 的「在哪」改对了；H-306、H-307 两行的八个格子都有内容、分类和版本行的数（事实记错 77、工具误用 102、共 307）对得上。
D. 重放链：在你自己的克隆里跑 bash work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh <克隆> /tmp/r47-review/verify.out，要 VERIFY RESULT: PASS；再确认 docs-r47a.py 重放出来的七个文件和提交里的逐字节相同（脚本自己会比）。
E. m38 的四个脚本改了说明、提示句、注释、备注和一处计数：确认改前的文档（用 52ac7fd5 里的 m38 脚本重放）和改后的一样——九个文件逐字节相同；mk38.py 的新计数在当前树上算出来是 48、只比对通过；README 没有变。
F. review46-5 的五条是不是都处置了（逐条对 /tmp/r45-review/review46-5.md）；有没有处置写错或写少的。
G. 范围：git diff --name-only 52ac7fd5 c97ee0f5 -- scripts app 应为空；全部改动只在证据目录、六个文档里的五个、阶段报告、交接里。暂存的文件里没有凭证、令牌、带 token 的地址、个人会话路径之外不该有的东西（/home/lingxufeng 下开发机的路径在证据脚本里是允许的）。
H. 四个文档守卫在你的克隆里通过：env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py（期望 42 passed）。
你不用重跑全量 pytest、model_check、验收清单和演示（作者在合并前另跑整遍）。

## 纪律
- 只读：不改检出、不改原件、不碰 /home/lingxufeng/bot（主工作区）和 /tmp/bot-wt 下的别的目录；不 git push、不改分支。
- 只动自己产生的进程和文件；不用 pkill -f、killall、sudo；测试用隔离的 HOME／TMPDIR（例如 HOME=/tmp/r47-review/home TMPDIR=/tmp/r47-review/tmp），不弹前台窗口。
- 机器在跑 GPU 训练：别起重的活。
- 下结论要有证据：每条写「文件:行号」和你跑的命令的原样输出片段。没核到的写「没核」，不要猜。

## 交付
把结论写到 /tmp/r47-review/review47-1.md：第一行写「通过；阻塞 N 条、不阻塞 M 条」或「不通过；…」；然后阻塞的条、不阻塞的条（每条：在哪、是什么、证据、建议），最后列你核过什么、没核什么。写完把全文作为你的最终回答。