你是只读审查者，独立于作者。请审 Hivebot 仓库（GitHub: CrepuscularIRIS/Hivebot）第 39 轮的第三次提交：PR #72，分支 p10-r39-close，头 4dd590b5；这次只审 8996cd52..4dd590b5 这一个提交（第一次复核之后的处置），外加「第一次复核核过没问题的东西有没有被这一笔弄坏」。用中文写。

## 在哪里审
- 检出已经给你准备好：`/tmp/bot-wt/r39-review2`（游离在 4dd590b5，工作区干净）。只读：不要在里面改文件、不要 commit、不要 push、不要动 /home/lingxufeng/bot。
- 要动手的实验先拷一份：`mkdir -p /tmp/r39-review2 && cp -a /tmp/bot-wt/r39-review2 /tmp/r39-review2/wt`，在拷贝里做。你的全部产物放 /tmp/r39-review2/ 下。
- 规矩（来自仓库的 CLAUDE.md）：不用 sudo；不用 pkill、killall，清自己起的进程按 PID；凭证不打印、不写进任何文件（`app/ui/.env` 里有真 key，不要打开它）；跑测试前 `unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR`；这台机器同时在跑 GPU 训练，不要跑全量 pytest（约 4 分钟），不要起 DS-Bot。可以用网络的地方只有 `gh pr view 72 --repo CrepuscularIRIS/Hivebot`。
- 第一次复核的结论（你这次要核它的处置）：提交里的 `work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/reviews/review-1.md`（在 8996cd52 上：不通过，必改 2 条、不阻塞 7 条）。

## 这一个提交说自己做了什么（作者的说法，待你核实）
1. 必改 1：m28 的 README 里三个不存在的文件名（server-http.txt、server-https.txt）改成实际的名字（带 -log），改的是 `patches/mk28.py` 两处并重出这一页；mk28.py 加一道自查——这一页里写在反引号里的 `k079/…` 路径都要真的在。
2. 必改 2：幻觉日志版本行的「本表覆盖到 2026-12-11 上午」改成「2026-12-12 凌晨」，枚举加「第 39 轮第一次复核之后一条」；新加守卫 `test_hallucination_log_is_not_claimed_to_stop_before_the_last_logged_round`（work/LOG.md 最后一个轮次小节的日期不许晚于版本行的「覆盖到」）。
3. 新加守卫 `test_acceptance_evidence_index_rows_point_at_real_evidence`（ACCEPTANCE §4 证据目录索引每一行：目录要在；写了「repo 短号」和版本号的要在那一页里找得到）。两条新守卫的先红后绿在 `work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/tdd/`（tdd-18.txt：日期那条在 8996cd52 的文档上红、索引那条在第一次复核的探针 G3、G4 上红；green-18.txt；guard-18.txt 36 passed）。驱动是 `patches/tdd-18.sh`。
4. 七条不阻塞的处置：k079/summary.txt 逐例清单重复一行的事写进 m28 的 README；PLAN 里「演示 3 遍没有重跑」改成「留到第 39 轮重跑」；「判据脚本现在的处理是对的」在 PLAN、work/LOG.md、m28 的 README 里带上范围，四处「没测的」统一，想到而没测的四种记成 K-085（KNOWN-ISSUES 一、未修）；m28 的 README 里不写个人路径，K-055 的数注明口径（8996cd52 上 313 行、195 个文件）、不再逐轮数；§4 索引 m27、m28 两行的短号改成 8 位；ACCEPTANCE 的 pytest 那一格按时间从近到远拆开（总数 459 = 现在收集到的条数）。
5. 幻觉日志 H-219（事实记错 31 到 32，共 219）；work/LOG.md 第 39 轮加「第一次复核」「处置（第三次提交）」两段；更新说明、KNOWN-ISSUES 抬头、PLAN 的 K-083 那一条跟着改。改文档的是 `patches/docs-r39c.py`（接在前两个脚本后面），核对用 `patches/verify-r39.sh`（三个脚本串起来、四个旧状态起跑，八个文件逐字节相同；从 d70740c8 带 --strict-first 三个都是 已有 0）。
6. 判据脚本、产品代码、安装器、教程没动；全量没有重跑。

## 请你核这些（每条都要有命令和输出作证据）
A. 范围：`git diff --stat 8996cd52..4dd590b5`；`git diff --stat 8996cd52..4dd590b5 -- scripts app README.md` 应当只有 `scripts/tests/product_docs_tables_test.py`。
B. 两条必改是不是真改掉了：README 里还有没有 `server-http.txt`、`k079/out/`；`ls …/k079/` 对文件表；mk28.py 不带 --write 能不能逐字节重出；自查那一道拦不拦（在拷贝里把 k079/ 下一个文件改个名、或往 mk28.py 里加一句引用不存在的 `k079/nope.txt`，应当报错）。版本行的日期、枚举、条数（主表行数、分类合计、版本行枚举加起来是不是都是 219）。
C. 两条新守卫站不站得住（在拷贝里做，每条列：探针、预期、实际、KILLED 还是 SURVIVED）：
   - 基线（拷贝干干净净）两条都过；三个文档守卫 36 passed。
   - 日期那条：把版本行日期改回 2026-12-11、或把 work/LOG.md 里再加一个日期更晚的轮次小节（如 `## 2026-12-13 第 40 轮：x`），应当红；tdd-18.txt 里说的「在 8996cd52 的文档上红」自己再做一遍（拷贝里 `git checkout 8996cd52 -- docs work/LOG.md` 后跑这一条，应当 1 failed）。
   - 索引那条：至少再试四个——版本号写错（m25 那行改成 0.4.8）、短号改成另一个真实存在但那一页里没有的提交、目录名对但指向一个空目录、把表头改一个字（rows 取不到时会不会悄悄过）。它读文件的方式有没有问题（m16 的 run/summary.txt 不是干净的 UTF-8；有没有读到大文件或二进制；跑一遍要多久）。
   - 这两条有没有「恒真」的地方（断言写得太松、永远成立）。
D. 七条不阻塞的处置逐条对：每一条到文件里看改没改、改得对不对（第一次复核的原文在 review-1.md）。特别核：K-085 的描述和 `scripts/lib/clone-source.sh` 的 `clone_kind`、`scripts/demo/demo-run.sh`、`scripts/…/ac1-walk.sh` 的实际行为对不对得上——哪几种地址 clone 失败时不收 git 的报错、哪几种照收；「令牌只在用户名位那一种被挡住」对不对；列的四个没测的情形是不是真的都没测、描述准不准。K-055 的 313 行、195 个文件在 8996cd52 上自己数一遍。
E. 文档里的数和话：ACCEPTANCE pytest 那一格的总数 459 和 `python3 -m pytest --collect-only -q scripts/tests` 一致；那一格拆开之后时间顺序、三个提交的说法对不对；§4 十行的短号都是 8 位（或写明口径）；KNOWN-ISSUES 现在多少条、三节各多少、有没有写死的条数要跟着变；LOG 第 39 轮小节「第一次复核」「处置」两段里的每一句能不能在 review-1.md 和 tdd/ 里找到依据；m28 的 README「只读审查」一节对第一次复核的概括准不准（它说「它核过没问题的」「它没核的」和 review-1.md 一致吗；「两个文档脚本（当时只有…）」对不对）；更新说明最上面一节。
F. 脚本：在拷贝里跑 `bash work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/patches/verify-r39.sh <拷贝> /tmp/r39-review2/verify-out`（原脚本写死了 /tmp/r38-run/m27-README.md 和 $M27/patches/shots-m27.txt——前者是作者的文件，只读不写的话可以用；要改路径就拷一份改），应当 VERIFY RESULT: PASS，verify-out/final-sha256.txt 的八个哈希和 4dd590b5 里的八个文件相同。docs-r39c.py 再干跑两遍内容都不变；它里面新加的那句 `assert o not in n` 是防什么的，有没有误伤。三个证据目录 `sha256sum -c --quiet SHA256SUMS`。扫一遍这一个提交新增的行里有没有真令牌、带令牌的地址、个人路径（/tmp 下的路径以前是收的；/home 下的看还有没有新出现的）。
G. 话说得实不实：这一个提交改动的文字里有没有说过头、有没有把「没做」写成「做了」；「处置之后的那一笔还没有请复核」这类状态句是不是到处一致（PR 正文、m28 的 README、work/LOG.md、更新说明、PLAN）。

## 怎么交
结论写到 /tmp/r39-review2/review-2.md，最上面一段先给结论：**通过** 或 **不通过**（两条必改没改干净、新加的东西有错或不实、第一次复核核过的事实被弄坏了，就算不通过）。然后三节：必改（文件:行号、原文、问题、证据、建议）、不阻塞（同样格式）、核过没问题的（命令加关键输出）。探针单独一张表。只报你亲眼看到证据的问题；拿不准的写「没核」。不要替作者改任何文件。最后的答复里把结论、必改和不阻塞的条数、每条的一句话告诉我。