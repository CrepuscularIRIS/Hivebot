复查任务 recheck42-1（重派；上一位复查者上下文用完、没有留结论。请省着用上下文：大文件用 grep/tail 取片段，别整份读；20 张截图只打开第 6 条点名的那 4 张）。

范围：PR #76 在 0f8bbc7d 之后新进的四个提交——4e16220f（m31 两处说法改正）、7576d57f（只读审查 5 条不阻塞的处置，H-236 到 H-240）、f299eb47（verify-r42.sh 期望参数改正；入库脚本加「提交之前先核对」；H-241）、2c286ca7（入库的验收清单在 f00298eb 上重跑 14 步一致；20 张界面截图入 m32；文档补记）。

你的检出在 2c286ca7：/tmp/bot-wt/r42-review（游离 worktree；里面和 /tmp/r42-review/ 下上一位留下的东西不用管，也别删）。别在里面改文件；要跑东西就 git clone --shared 一份到 /tmp/r42-review/copy3。/tmp/r42-run、/tmp/r41-run、/tmp/r39-run 只读；/tmp/r42-run/accept/ 只读。

结论写到 /tmp/r42-review/recheck-1b.md：第一行是总结，末行写「结论：通过」或「结论：不阻塞通过」或「结论：不通过」；分「阻塞」「不阻塞」「核过的」「没核的」四段，每条带证据（命令和输出）。作者的说法（PR #76 正文、提交说明、work/LOG.md 第 42 轮、m32 的 README）只是说法。

要核的（按这个顺序；先写结论文件、再补细节也行）：
1. 范围：git diff --stat 0f8bbc7d 2c286ca7；scripts/、app/ 0 个文件。
2. verify-r42.sh：在 2c286ca7 的干净克隆上跑一遍（要 /tmp/r39-run、/tmp/r41-run、/tmp/r42-run 在），应 PASS（八步、五个文档逐字节相同、m32 重出 120 行 52 个文件）；7576d57f 那一版确实 FAIL（作者留的输出在 /tmp/r42-run/verify-b3b/verify.out）；沿用输出目录、用只拦 mk32.py 的垫片让 mk32 失败，现在必须报 FAIL。
3. build-42.sh 的「提交之前先核对」：暂存之后把暂存的树做成临时提交、开一次性的干净检出跑核对脚本、不过就 exit 1、用完删 worktree——逻辑有没有漏洞（临时提交/worktree 会不会留下来；失败时暂存区会不会被动）。/tmp/r42-run/verify-precommit.out 是作者那两遍的输出。
4. H-236 到 H-241 六行各栏的事实（对照 /tmp/r42-review/review-1.md 是上一位审查的结论）；幻觉日志主表 241 行、分类加起来 241。
5. m32 的 README：第 2b 节的表和 accept/summary.txt 对（14 行的 rc、用时）；起止时刻对 accept/run.out；accept/ 四个文件和 /tmp/r42-run/accept/ 的原件逐字节相同；summary.txt 头一行 repo: f00298eb。merge.txt 里的 git log 命令照着敲，输出和下面记的逐字节相同（m31 的 merge.txt 也试）。
6. shots/：20 张和 /tmp/r39-run/keep/shots42/ 逐字节相同；打开 foot/03-bot-preset-dropdown.png、fi/03-wrong-key.png、demo/after-uninstall-1.png、clean-install/03-chief-opening.png 四张，对 README 第 2c 节里那四行的说明有没有说错。
7. 文档：work/LOG.md 第 42 轮新加的段落事实（重跑清单一段的数；截图一段）；ACCEPTANCE 验收清单那一行末尾的第 42 轮（还是 3 格）；更新说明 PR #75 那一节的「合并」「重跑验收清单」；PLAN 第 42 轮一行。
8. PR 正文（gh pr view 76 --json body -q .body）：提交表、核对、验收清单、只读审查四节里关于这四个提交的说法是否属实（__R2__ 是留给这一次的）。

不要跑全量测试和验收清单；三个文档守卫可以跑。
