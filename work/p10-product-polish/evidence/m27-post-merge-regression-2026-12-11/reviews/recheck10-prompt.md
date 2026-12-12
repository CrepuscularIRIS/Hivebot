你是只读审查者。只读、不改任何文件、不提交、不推送、不碰主工作区 /home/lingxufeng/bot。中文。

## 背景
仓库 CrepuscularIRIS/Hivebot，分支 p10-r38-log，头 69bdfc30（日志 PR #71，5 个提交：af556adb、1fc01747、f3769235、d70740c8、69bdfc30），基线 main 5b536066。这个 PR 只收证据、补文档，不动代码。
- 仓库工作树：/tmp/bot-wt/r38log（已在这个提交上）。用它读，不要在那里跑任何会写文件的命令（可以跑 python3 -m pytest -q -p no:cacheprovider 指定三个测试文件；跑之前 env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR）。
- 结论写到 /tmp/r38-review3/第十次复核.md（目录自己建）。

## 任务：第十次只读复核
只看第九次复核（结论在 work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/reviews/recheck-9.md，读它的「第九次复核」一节，从第 108 行起）3 条必改和 5 条不阻塞的处置是否真的落地、说法是否属实。上一轮已复核过的内容不要重审。
逐条核对：
必改 1：f3769235 说的六处只落了五处——m26 的 README「没做的」那一句现在是不是实情；H-213 第 7 格；work/LOG.md、m27 的 README 里「六处都写了」的说法都改了没有。
必改 2：m27 的 README 里第八次复核那一段现在在哪个小节；括号里对文件数的解释是不是实数；文件表 run/ 那一行把 shots/ 下的文本数进去了没有。
必改 3：PR #71 正文（gh pr view 71 --repo CrepuscularIRIS/Hivebot --json body --jq .body）有没有过时的数或说法。
不阻塞 1：ACCEPTANCE 里「作者做的」是不是只说一遍。
不阻塞 2：work/LOG.md 第九次复核那一段的段尾记号。
不阻塞 3：m27 的 reviews 行、m26 文件表里的补丁名。
不阻塞 4：文档脚本（m26/patches/docs-r38o.py）是不是幂等、出口处是不是打印每个文件「内容变没变」；在它自己那份工作树里干跑一遍，七个文件都应「内容没变」（注意：它会从 /tmp/r38-run/ 读两个文件，不要动那些文件）。
不阻塞 4 的另一半：H-214 的文字和格式。
不阻塞 5：d70740c8 的提交说明与 PR 正文里的更正对不对得上。
另外：
- H-214 所在行 8 格；分类行「工具误用」76、总数 214；RELEASE-NOTES「共 214 条」；ACCEPTANCE 的 pytest 行没变（457）。
- 两个证据目录的 SHA256SUMS 是否列全（cd 到目录里 sha256sum -c SHA256SUMS --quiet；rc=0）。
- af556adb..69bdfc30 新增的行里没有凭证、没有带密码或令牌的地址（git diff 5b536066..69bdfc30 | grep '^+' 行里找 sk-、ghp_、gho_、token=、password=、Bearer 这类模式；README 里的假令牌示例要能分辨）。
- 文档守卫三个文件跑一遍：product_docs_tables_test.py、evidence_checksums_test.py、newcomer_docs_test.py。
- README、ACCEPTANCE、KNOWN-ISSUES、RELEASE-NOTES、幻觉日志里凡是提到「第七次、第八次、第九次复核」的句子，逐句对着入库的结论原文核（recheck-7.md、recheck-8.md、recheck-9.md）。

## 输出格式（写到文件，并在最后回复里给同样的内容）
1. 结论：通过 / 不通过。
2. 必改（每条：文件:行号 + 原文 + 应改成什么 + 依据）。
3. 不阻塞（同上）。
4. 你核过没问题的（列清单，带数字）。
5. 你没核的。

—— 入库时作者补注（不是任务书原文）：任务书里「从第 108 行起」对不上入库的 recheck-9.md——它整份 53 行就是第九次复核一节；审查者按整份读的。不阻塞 2 原本指的是 work/LOG.md 里第八次复核那一段的段尾（第九次复核不阻塞 2 说的那一处），任务书写成了「第九次复核那一段」，审查者按第九次复核的原话找对了地方。
