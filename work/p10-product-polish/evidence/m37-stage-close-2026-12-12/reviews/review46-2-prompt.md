# 复查任务：PR #80 的第二个提交（只读审查的处置）

你是这条线的只读审查者（上一次审第一个提交的是同一位，结论在树里的 work/p10-product-polish/evidence/m37-stage-close-2026-12-12/reviews/review46-1.md）。
这一次只核一件事：**你对第一个提交提的九条（B1–B9），第二个提交的处置是不是属实、有没有改出新错。** 不要重新审整棵树，不要提清单外的新需求；看到了就单列在「顺带看到的」，不算阻塞。

## 对象和边界
- 提交 0a080610（ba8a23b7..0a080610，60 个文件）。只读检出 /tmp/bot-wt/r46-review 已经切到 0a080610；审前、审后各看一眼 git status --short，应为 0 行，HEAD 应是 0a080610。
- 可以写的只有 /tmp/r45-review/（实验脚本、临时检出用 git clone --shared 或 git archive 导出到那里）。不要写 /tmp/r45-run、/tmp/r44-run、/tmp/r45-manager 和任何别的检出。
- git 只用只读命令（show、log、diff、ls-tree、rev-parse、archive）。不跑全量 pytest、model_check、入库的验收清单、演示、20 单元（机器上另有一遍合并前的整遍在跑）。四个文档守卫和 evidence_readme_sources_test.py 可以跑（几秒）。
- 别改检出里的文件；要做变异就在你自己的导出树或克隆里做。

## 逐条要核的（结论写「属实／部分属实／不属实」，每条带 文件:行号 和证据）
1. **B1 守卫的范围。** scripts/tests/evidence_readme_sources_test.py 的说明（docstring）、page_scripts()、written()、tmp_dirs() 是不是像 work/LOG.md 第 45 轮「处置（第二个提交，作者）」一段和 m37 的 3b 节写的那样；KNOWN_GAPS 表和树里实际缺的是否逐项一致（用它的 gaps() 自己算）；有没有新的漏洞——比如「复现」点到的脚本在子目录里、NAMED 正则漏掉的写法、跳过注释行带来的漏报、前后界判断的边角。m7-verdict、m8、m22、m35 四页补的那一句是否属实（对着脚本里写死的路径看）。
2. **B2。** m37 的「复现」一节和 patches/k086-regen.sh、verify-r43.sh 的头注释是不是把三个目录都写全了；可以再用 bwrap 挡目录实测。
3. **B3。** 五处是不是都改了、改得对不对（m37 的「红」那一段、测试的说明和 headings() 的注释、幻觉日志 H-286、work/LOG.md 第 45 轮；提交说明 msg-r45a.txt 没回改、LOG 里有没有带一句）。
4. **B4、B5、B6。** work/LOG.md 第 45 轮的「Xvfb 0」；ACCEPTANCE 的 pytest 行（行首、整遍跑过的第十五次、和 product_docs_tables_test 对得上）；清单那一处的半句。
5. **B7、B8。** KNOWN-ISSUES 的 K-054 和 PLAN 的 K-054 行补的话对不对（对着 scripts/fresh-boot.sh 的 A4.1 和 c246752e）；ACCEPTANCE 表头加的那句说明。
6. **B9。** m37 表里两份 mk25.py 是否带上了页目录；PLAN 的「主工作区快进」目标和 K-055 的数；mk30.py、mk32.py、mk33.py、mk34.py 的收尾是不是改成了不一致就退出码 1（可以自己实验：给 README 临时加一行、只比对、看退出码，做完还原）；tdd/exit-before.out、exit-after.out 和说法对不对。
7. **阶段报告和交接。** work/p10-product-polish/STAGE-REPORT-2026-12-12.md、work/HANDOFF.md 里「作者的更正」是否属实、有没有改错经理的原意（经理的原稿在 /tmp/r45-manager/，只读）；两份文件里还有没有和树里的事实对不上的地方（只看作者改过的那几处和它们直接牵连的句子）。
8. **work/LEARNINGS.md 的冲突解决**（148 行一带）：保留的是不是 HEAD 那一节、去掉的是不是重复的那一条；有没有丢内容。
9. **m37 的 3b 节和文件表**里的数（16 页、33 页、10 页 58 处、6 页 53 处、199 行 54 个文件、134 行、sha256 前 16 位）和原件对不对得上；这一页自己的「复现」在放宽之后的守卫下是不是绿的。

## 输出
写到 /tmp/r45-review/review46-2.md：第一行是结论（「通过；阻塞 N 条、不阻塞 M 条」），阻塞的放最前面；每条带 文件:行号 与证据（跑过的命令和输出）；末尾分「核过的」「没核的」「顺带看到的」三节。写完把结论和文件路径回给派你的人。
