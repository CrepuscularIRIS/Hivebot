复查任务 recheck41-2：PR #75 在你复查过的 cd8975ed 之后又进了一个提交 df62f178（5/5：你上次 4 条不阻塞的处置，加 H-234、H-235）。只读复查它（范围 cd8975ed..df62f178，14 个文件）。

你的检出已经挪到 df62f178：/tmp/bot-wt/r41-review。别在里面改文件；要跑东西就 git clone --shared 一份到 /tmp/r41-review/copy3 再跑。/tmp/r41-run、/tmp/r39-run 里的原件只读，不要改。

结论写到 /tmp/r41-review/recheck-2.md：第一行是总结，末行写「结论：通过」或「结论：不阻塞通过」或「结论：不通过」；分「阻塞」「不阻塞」「核过的」「没核的」四段，每条带证据（命令和输出）。作者的说法（PR #75 正文、提交说明、work/LOG.md 第 41 轮「复查」「处置（第五个提交）」）只是说法，不是证据。

请逐条核：
1. 你上次的 4 条各自改对了没有：更新说明「重跑」那条的括注（现在是「clone_source_test.py 整份 39 条加三个文档守卫 37 条」——可以自己跑一遍那两个数）；m31 的 README 第 4 节不再把它写成 patches/ 下的路径、docs-r41c.py 里重复的那一行去掉了（它的输出没变：verify-r41.sh 的 c 严跑仍是新加 1）；verify-r41.sh 一开始清空 verify.out、mk31 那一步只看当遍的退出码和当遍那一行。
2. verify-r41.sh 在 df62f178 的干净克隆上是不是 PASS（作者说八步的输出在 /tmp/r41-run/postmerge75-d/verify.out、postmerge75-d.out）；再用你上次的垫片试一遍「同一个输出目录用第二次、mk31 失败」——现在必须报 FAIL（作者没试这一种）。
3. H-234、H-235 两行各栏的事实；幻觉日志主表 235 行、分类加起来 235；版本行。
4. work/LOG.md：新加的「复查」「处置（第五个提交）」两段的事实；第 40 轮自己的「处置（第五个提交）」一段还在、没被改。
5. m31 重出是不是逐字节可复现（patches/mk31.py 干跑；README 136 行、50 个文件）；reviews/ 新加的 recheck-1.md、recheck41-1-prompt.md 和 /tmp/r39-run/keep/recheck41-1.md、recheck41-1-prompt.md 逐字节相同；REV_SHA 对得上；README 第 5 节的复查一段和第 4 节新加的一段事实对不对。
6. PLAN 第 41 轮那一行、更新说明的两条。
7. PR 正文（gh pr view 75 --json body -q .body）：你上次指出的两处改了没有；提交表、核对、只读审查三节里关于 df62f178 的说法是否属实（__R3__ 是留给这一次的）。

不要跑全量测试（机器负载高）；三个文档守卫可以跑。
