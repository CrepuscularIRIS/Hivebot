你是只读审查者，独立于作者。请审 Hivebot 仓库（GitHub: CrepuscularIRIS/Hivebot）的第 39 轮改动：PR #72，分支 p10-r39-close，两个提交 ea2e08fb、8996cd52，基线 main 1f3f874c。用中文写。

## 在哪里审
- 检出已经给你准备好：`/tmp/bot-wt/r39-review1`（游离在 8996cd52，工作区干净）。只读：不要在里面改文件、不要 commit、不要 push、不要动 /home/lingxufeng/bot。
- 要动手的实验（跑脚本、改文件看脚本拦不拦）先拷一份：`cp -a /tmp/bot-wt/r39-review1 /tmp/r39-review1/wt`（先 `mkdir -p /tmp/r39-review1`），在拷贝里做。你的全部产物放 /tmp/r39-review1/ 下。
- 规矩（来自仓库的 CLAUDE.md）：不用 sudo；不用 pkill、killall，清自己起的进程按 PID；凭证不打印、不写进任何文件（`app/ui/.env` 里有真 key，不要打开它）；跑测试前 `unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR`；这台机器同时在跑 GPU 训练，不要跑全量 pytest（约 4 分钟、占满 CPU），不要起 DS-Bot。可以用网络的地方只有 `gh pr view 72 --repo CrepuscularIRIS/Hivebot`。

## 这个 PR 说自己做了什么（作者的说法，待你核实）
只动文档和证据；判据脚本、产品代码、安装器、教程没动。两个提交：
1. ea2e08fb：第十二次复核（review-r38f，在 9cc786c8 上，通过）的结论和任务书入 m27 的 reviews/；它的两条不阻塞的处置；PR #71 合并之后主工作区的回测入证据页 m28；ACCEPTANCE、KNOWN-ISSUES、work/LOG.md、幻觉日志（H-217）、更新说明、PLAN 跟着改。
2. 8996cd52：演示 3 遍在 1f3f874c 的干净检出上重跑——公开仓库 clone 一遍（clone 73.29 秒；三遍 162.7、147.1、132.9 秒；整次 528.8 秒）和本地检出 clone 一遍（clone 2.165 秒；三遍 169.1、159.6、129.0 秒；整次 472.9 秒），都 RESULT: PASS × 3、退出码 0；K-079 实测（本机 smart HTTP/HTTPS 13 种、真 GitHub 3 种；clone 成功时输出里令牌 0 行；失败时 git 自己去掉用户名和令牌，查询串和片段原样打印），结论是判据脚本不改、K-079 关掉；m28 补齐；文档跟着改（ACCEPTANCE 的 §4 证据索引补 m19 到 m28 十行；幻觉日志 H-218，共 218 条）。
证据页：`work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/`（README.md 四节；demo-public/、demo-local/、k079/、patches/）。改文档的脚本是 patches/docs-r39a.py、patches/docs-r39b.py（接力），核对它们的是 patches/verify-r39.sh，写证据页的是 patches/mk28.py（不带 --write 应能逐字节重出）。

## 请你核这些（每条都要有命令和输出作证据）
A. 范围：`git diff --stat 1f3f874c..8996cd52` 是不是只有 docs/ 和 work/；`git diff --stat 1f3f874c..8996cd52 -- scripts app README.md` 是不是空的。
B. 数对不对：改动的文档里（work/LOG.md 第 39 轮小节；docs/product/ACCEPTANCE.md 的 AC-8 那一行、AC-8 那一节新加的一条、§4 证据索引 m19 到 m28 十行；docs/product/KNOWN-ISSUES.md 的 K-079 行和抬头；work/p10-product-polish/PLAN.md 的 K-079、第 39 轮两条和新加的两条；docs-public/RELEASE-NOTES.md 最上面一节；docs/product/AI-HALLUCINATION-LOG.md 的 H-217、H-218、分类表和版本行；m28 的 README）每一个数、每一个提交短号，到 m28 的原始文件里找依据（demo-public/、demo-local/ 的 demo.out、steps/00-clone.txt、clone-head.txt、run-N/main-path.txt；k079/summary.txt、k079/real-summary.txt、k079/<例子>/下的 stdout.txt、stderr.txt、rc.txt；pytest-main.txt、model-check-main.txt）。对不上的、找不到依据的，逐条列出（文件:行号）。
C. K-079 的结论站不站得住：不要只信汇总，自己从 k079/<例子>/ 的原始输出重新数（假令牌那一串写在 k079/summary.txt 第一行）。成功的每一种 stdout、stderr 里有没有令牌、有没有带令牌的地址；失败的每一种是不是像文档说的那样。文档里说「clone 成功之后令牌留在克隆目录的 .git/config 里」——这一条证据页里有没有东西能对上，还是只是作者的说法（克隆目录没收）。证据页里有没有真令牌（搜 ghp_、gho_、github_pat_ 这类开头的串；搜到的要说明是真是假）。文档列的「没测的」有没有漏。
D. ACCEPTANCE §4 新加的十行：每一行的「对应的验收项」「留证那次跑在哪个版本上」到那一页自己的 README 里去核（m19 到 m28 各自的 README 开头），说法和提交短号对不对得上，有没有说过头。
E. KNOWN-ISSUES：K-079 从「一、还没修的」挪到「三、已经修掉的」——那一节的表头是「编号 | 现象 | 修在」，新行第三格写的是「实测关掉，没改脚本……」，和这一列的意思合不合；这一份文件里别处有没有写死的条数需要跟着变；抬头那一句通不通。
F. 脚本真能拦住错吗（在拷贝里做，做完把每一条的结果列成表：探针、预期、实际、KILLED 还是 SURVIVED）：
   1. mk28.py：拷贝里改 m28/k079/summary.txt 一个数，或改 m28/README.md 一个字，不带 --write 跑，应当报不一致（rc 非 0 或报告「动了文件」）。
   2. docs-r39b.py：拷贝里改 demo-public/demo.out 里的一个用时，再跑 `python3 work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/patches/docs-r39b.py <拷贝> --write`，看 work/LOG.md 和 ACCEPTANCE 里的数是不是跟着变（说明数是从证据读的，不是手写的）；改完把拷贝还原。
   3. verify-r39.sh：在拷贝里跑 `bash work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/patches/verify-r39.sh <拷贝> /tmp/r39-review1/verify-out`（它会换那八个文档再跑两个脚本，跑完工作区里是产物）；应当 VERIFY RESULT: PASS，并且 verify-out/final-sha256.txt 里的八个哈希和 8996cd52 提交里的那八个文件一样（`git show 8996cd52:<路径> | sha256sum`）。
   4. 三个文档守卫：`python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py`，应当 34 passed。再想两三个它应该拦却可能没拦的错（例如 ACCEPTANCE 表里一格的列数、PLAN 里一条的写法、证据目录里多一个没进 SHA256SUMS 的文件），在拷贝里试，报告拦没拦。
   5. 三个证据目录里 `sha256sum -c --quiet SHA256SUMS`。
G. 话说得实不实：改动的文档和新证据页里，有没有相对证据说过头的句子（「通过」「不需要人工」「干净」「都」这类词）；「没做的」「还没有请复核」有没有照实写；来源有没有写清（界面主体、Chief、TEAM_TOOLS 是 DS-Bot 的；插件、安装器、健康检查、判据脚本是这个仓库自己的）。证据页里有没有不该公开的东西（真令牌、带令牌的地址、个人路径——/tmp 下的路径以前是收的，/home 下的个人路径收没收，看到了就报）。
H. 幻觉日志 H-217、H-218 两行：格数和主表一致（8 格）、分类表的条数加起来等于主表行数（应为 218）、版本行的说法和实际条数一致。

## 怎么交
结论写到 /tmp/r39-review1/review-1.md，最上面一段先给结论：**通过** 或 **不通过**（有不实、有对不上的数、有该拦没拦的，就算不通过）。然后三节：必改（每条：文件:行号、原文、问题、证据、建议怎么改）、不阻塞（同样格式）、核过没问题的（命令加关键输出）。探针单独一张表。只报你亲眼看到证据的问题，不要凭印象；拿不准的写「没核」。不要替作者改任何文件。最后的答复里把结论和必改、不阻塞的条数、每条的一句话告诉我。