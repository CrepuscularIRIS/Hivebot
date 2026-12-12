# m28 · 第 39 轮：PR #71 合并之后的回测；演示 3 遍在合并后的主线上重跑；K-079 实测

**一句话结论**：(1) PR #71 合并之后，主工作区全量 457 passed, 7 subtests passed in 218.91s (0:03:38)、model_check pass=15 fail=0；(2) 演示脚本在合并提交 `1f3f874c` 的干净检出上连跑 3 遍，两种 clone 来源各一遍，都是 PASS × 3、退出码 0；(3) K-079 实测：clone 成功时 git 不回显地址里的令牌（本机 7 种、真 GitHub 2 种，输出里令牌 0 行），失败时 git 自己去掉用户名和令牌、查询串和片段原样打印——判据脚本现在的处理（地址本身带着用户名、令牌、查询串或片段而 clone 失败时不收 git 的报错）是对的，不用改；地址本身不带令牌、令牌从别处来的情形里，现在没有防护的只有服务器重定向那一种，记成 K-085（第二次复核对着代码核过：另几种到不了 git）。三样都是作者跑的；只读复核了三次——第一次（review-r39a，在 8996cd52 上）不通过，必改 2 条、不阻塞 7 条；第二次（review-r39b，在 4dd590b5 上，只审处置那一个提交）不通过，必改 3 条、不阻塞 5 条；第三次（review-r39c，在 b85a11c3 上，只审第二次复核的处置那一个提交）不通过，阻塞合并 2 条、记录不阻塞 6 条——处置见「只读审查」；处置之后的那一笔（c68f9fb5）复查通过（阻塞 0 条、不阻塞 2 条，留到日志提交里处置）。

被测的都是 main 的合并提交 `1f3f874c`（树和被审的 `9cc786c8` 相同；`scripts/`、`app/` 相对 PR #70 的合并提交 `5b536066` 一个字节没动，所以入库的验收清单和 20 单元没有重跑）。

## 一、回测：主工作区的全量和 model_check（2026-12-12 00:03:45–00:07:24）

| 项 | 内容 |
|---|---|
| 在哪跑 | 主工作区（/home 下的那个检出，路径写在 `patches/post-merge71.sh` 里），带着另一个会话没提交的改动（CLAUDE.md、work/LOG.md、PLAN.md），不是干净检出 |
| 驱动 | `patches/post-merge71.sh 1f3f874c`：先确认主工作区在这个提交上，去掉 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR，跑全量 pytest，再跑 `scripts/tests/model_check_test.sh` |
| 时间 | 00:03:45–00:07:24（美东时间，机器本地时钟）；全量起跑时负载 9.31 9.66 10.38 |
| 为什么只跑这两样 | `git diff --stat 5b536066..1f3f874c -- scripts app` 是空的，合并提交的树和 `9cc786c8` 的相同（mk28.py 每次都重新核这两条；合并提交在 5b536066 之后 8 个提交，提交时刻 2026-12-12T13:02:18+08:00，美东时间 2026-12-12 00:02:18） |

> # 主工作区 main 1f3f874c（带着另一个会话没提交的改动：CLAUDE.md、work/LOG.md、PLAN.md）；2026-12-12 00:03:45；负载 9.31 9.66 10.38
> 457 passed, 7 subtests passed in 218.91s (0:03:38)
> pytest rc=0
> # 主工作区 main 1f3f874c；2026-12-12 00:07:24
> pass=15 fail=0
> model_check rc=0

## 二、演示 3 遍（AC-8）在合并后的主线上重跑（作者）

为什么重跑：演示脚本 `scripts/demo/demo-run.sh` 最后一次改是 `bbcce844`，之后只作为入库验收清单的第 12 步单遍跑过，没有再连跑 3 遍。被测的检出：/tmp/bot-wt/r39demo，`git rev-parse HEAD` 是 1f3f874cb691a007933bcde3d1a4af0c9587f9c3，跑之前 `git status --porcelain` 是 0 行（驱动里查到不干净就拒绝起跑）。跑了两个 3 遍：

### 公开仓库 clone（00:32:47–00:41:39）

- clone 来源：公开仓库（脚本默认的 clone 地址；克隆到的是当时公开仓库的主干）；clone 用了 73.29 秒。
- 结论行：RESULT: PASS on DS-Bot 0.4.7 × 3，repo 1f3f874（运行目录那一段不引）；退出码 0；输出里带 FAIL、WARN、注意、失败的行 0 行。
- 克隆到的是不是被测提交：克隆之后记下的短号是 `steps/00-clone.txt` 里的 `1f3f874`；三遍共用的克隆目录跑完之后 `git rev-parse HEAD` 是 `1f3f874cb691a007933bcde3d1a4af0c9587f9c3`、工作区 0 个改动（`demo-public/clone-head.txt`）；每一遍主路径的结论行里记的 repo 见下表。都是被测提交。
- 各遍合计 162.7、147.1、132.9 秒；从开始到结束 528.8 秒（不含下载 AppImage）。
- 起跑和收尾：被测提交 1f3f874c；clone：public；起跑时 Xvfb=0 负载 8.21 8.72 9.91 00:32:47；Xvfb=0 负载 9.88 10.89 10.74 00:41:40。

| 遍 | 主路径结论行里记的 repo | 首启并退出 | 安装 | 选模型到开场 | 健康与模型检查 | 主路径 | 撤销 | 撤销后启动 | 这一遍合计（秒） |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1f3f874 | 17.46 | 32.87 | 10.76 | 3.173 | 68.34 | 1.616 | 11.38 | 162.7 |
| 2 | 1f3f874 | 18.01 | 12.73 | 8.971 | 3.315 | 74.13 | 1.627 | 11.37 | 147.1 |
| 3 | 1f3f874 | 16.92 | 12.56 | 10.68 | 3.533 | 59.99 | 1.607 | 11.35 | 132.9 |

原始输出在 `demo-public/`：`driver.out`（驱动）、`demo.out`（演示脚本的屏幕输出）、`demo-log.txt`、每一步的输出在 `steps/`，每一遍的主路径输出在 `run-N/main-path.txt`，截图 24 张（每遍主路径 4 张、开场 / 建 bot / 群结果 / 撤销后各 1 张）。克隆下来的仓库（home0/）没有收。

### 本地检出 clone（00:41:40–00:49:36）

- clone 来源：本地检出（DEMO_CLONE_URL 指向被测的干净检出；路径照规矩不写）；clone 用了 2.165 秒。
- 结论行：RESULT: PASS on DS-Bot 0.4.7 × 3，repo 1f3f874c（运行目录那一段不引）；退出码 0；输出里带 FAIL、WARN、注意、失败的行 0 行。
- 克隆到的是不是被测提交：克隆之后记下的短号是 `steps/00-clone.txt` 里的 `1f3f874c`；三遍共用的克隆目录跑完之后 `git rev-parse HEAD` 是 `1f3f874cb691a007933bcde3d1a4af0c9587f9c3`、工作区 0 个改动（`demo-local/clone-head.txt`）；每一遍主路径的结论行里记的 repo 见下表。都是被测提交。
- 各遍合计 169.1、159.6、129.0 秒；从开始到结束 472.9 秒（不含下载 AppImage）。
- 起跑和收尾：被测提交 1f3f874c；clone：local；起跑时 Xvfb=0 负载 9.88 10.89 10.74 00:41:40；Xvfb=0 负载 14.48 11.60 11.05 00:49:36。

| 遍 | 主路径结论行里记的 repo | 首启并退出 | 安装 | 选模型到开场 | 健康与模型检查 | 主路径 | 撤销 | 撤销后启动 | 这一遍合计（秒） |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1f3f874c | 17.66 | 36.67 | 10.73 | 3.265 | 71.33 | 1.740 | 11.34 | 169.1 |
| 2 | 1f3f874c | 22.35 | 13.03 | 5.419 | 3.711 | 85.68 | 1.696 | 11.37 | 159.6 |
| 3 | 1f3f874c | 17.10 | 13.98 | 6.630 | 3.305 | 58.05 | 1.944 | 12.13 | 129.0 |

原始输出在 `demo-local/`：`driver.out`（驱动）、`demo.out`（演示脚本的屏幕输出）、`demo-log.txt`、每一步的输出在 `steps/`，每一遍的主路径输出在 `run-N/main-path.txt`，截图 24 张（每遍主路径 4 张、开场 / 建 bot / 群结果 / 撤销后各 1 张）。克隆下来的仓库（home0/）没有收。

## 三、K-079 实测：带令牌的远程地址 clone 时，git 的输出里有没有地址或令牌（作者，本机）

问题（第 38 轮记下）：判据脚本 clone 成功时 git 的输出原样收进 `00-clone.txt`，远程地址带着令牌时会不会被 git 回显出来，没有实测过。做法：本机起一个 smart HTTP 的 git 服务器（`patches/k079-server.py`，转给 `git http-backend`；一个不要认证的 http、一个要 Basic 认证或查询串令牌的 https，自签证书用 `GIT_SSL_CAINFO` 认、不进命令行），用 git 2.43.0（`git --version` 的输出）以 13 种地址 clone，数 stdout、stderr 里令牌出现的行数；令牌是假的（FAKE.token.for-K079）。再在真的 GitHub 上做三种对照：地址里带 gh 的登录令牌两种（令牌只当 clone 的参数，不打印、不留文件，数完就清掉工作目录）、查询串里放假令牌一种。

- K079 RESULT: 成功 7 种，令牌出现 0 行（0 = clone 成功时 git 不回显地址里的令牌）（本机）。
- K079 REAL RESULT: 成功 2 种，输出里令牌出现 0 行（0 = 成功时 git 不回显地址里的令牌）（真 GitHub）。
- 成功时 git 只打一行「Cloning into '…'...」（不带 -q）或者什么都不打（带 -q，演示脚本的写法）。
- 失败时：用户名和令牌（`用户:令牌@主机`）git 自己去掉，报错里只有去掉之后的地址（仓库不存在、口令不对、证书不受信任三种都这样）；查询串和片段原样打印（带片段的地址：报错里带着；带查询串的地址：重定向失败时「asked for」和「redirect」两行都带着；真 GitHub 上带查询串的地址直接被拒，报错原样带着）。
- clone 成功之后，令牌留在克隆目录的 `.git/config` 里（remote.origin.url）：证据只收 `steps/` 的输出，不收克隆目录。
- 地址里已经有问号时，git 请求的是「…/info/refs&service=git-upload-pack」（不是问号）：令牌会进服务器的访问日志（`k079/server-http-log.txt` 里看得到）。
- 所以判据脚本不用改：clone 成功时 git 的输出原样收（里面没有地址）；地址属于不进输出的那几种而 clone 失败时，不收 git 的报错、改收一句（`scripts/lib/clone-source.sh` 的 clone_failed_note）。
- 没测的：SSH 的地址（`git@主机:路径`、`ssh://`）；真 HTTPS 上认查询串令牌的网关（GitHub 不认这种地址）；git 2.43.0 以外的版本；submodule；另有想到但没测、记成 K-085 的四种（服务器把不带令牌的地址重定向到带令牌的地址之后失败、令牌只在用户名位、用户级 gitconfig 的 insteadOf 改写、GIT_TRACE 一类环境变量开着）。这一份清单和 work/p10-product-polish/PLAN.md 的 K-079 条、work/LOG.md 第 39 轮 K-079 那一段、KNOWN-ISSUES 的 K-079 行写成一样的。

成功的几种（`k079/summary.txt` 里的行，令牌是假的）：

```text
http-plain：rc=0，输出里令牌 0 行；克隆下来的 .git/config 里令牌 0 行；stderr 里除了进度行之外的东西：Cloning into 'clone'...|
http-query：rc=0，输出里令牌 0 行；克隆下来的 .git/config 里令牌 1 行；stderr 里除了进度行之外的东西：Cloning into 'clone'...|
https-plain-ca：rc=0，输出里令牌 0 行；克隆下来的 .git/config 里令牌 1 行；stderr 里除了进度行之外的东西：Cloning into 'clone'...|
https-query-ca：rc=0，输出里令牌 0 行；克隆下来的 .git/config 里令牌 1 行；stderr 里除了进度行之外的东西：Cloning into 'clone'...|
https-userinfo-q-ca：rc=0，输出里令牌 0 行；克隆下来的 .git/config 里令牌 1 行；stderr 里除了进度行之外的东西：
http-userinfo：rc=0，输出里令牌 0 行；克隆下来的 .git/config 里令牌 1 行；stderr 里除了进度行之外的东西：Cloning into 'clone'...|
http-userinfo-q：rc=0，输出里令牌 0 行；克隆下来的 .git/config 里令牌 1 行；stderr 里除了进度行之外的东西：
github-userinfo      rc=0  令牌：出 0 行、误 0 行  仓库地址：出 0 行、误 0 行  stderr 1186 字节：Cloning into 'clone'...
github-userinfo-q    rc=0  令牌：出 0 行、误 0 行  仓库地址：出 0 行、误 0 行  stderr 0 字节：
```

失败的几种（同上，令牌换成 <令牌>；最后一种在真 GitHub 上，报错原文在 `k079/github-query-fake/stderr.txt`。真 GitHub 那三行里的「出」「误」是驱动里两个计数的标签：出是 stdout 里的行数、误是 stderr 里的行数，不是「误报」——所以最后一种的「误 1 行」就是报错里原样带着的那个假令牌）：

```text
http-404：rc=128，Cloning into 'clone'...|fatal: repository 'http://127.0.0.1:18765/nope.git/' not found|
http-fragment：rc=128，Cloning into 'clone'...|fatal: http://127.0.0.1:18765/repo.git#x<令牌>/info/refs not valid: is this a git repository?|
http-redirect：rc=128，Cloning into 'clone'...|fatal: unable to update url base from redirection:|  asked for: http://127.0.0.1:18765/redir.git?token=<令牌>/info/refs&service=git-upload-pack|
https-query-wrong：rc=128，Cloning into 'clone'...|fatal: could not read Username for 'https://127.0.0.1:18766': terminal prompts disabled|
https-userinfo-noca：rc=128，Cloning into 'clone'...|fatal: unable to access 'https://127.0.0.1:18766/repo.git/': server certificate verification failed. CAfile: none CRLfile: none|
https-userinfo-wrong：rc=128，Cloning into 'clone'...|fatal: Authentication failed for 'https://127.0.0.1:18766/repo.git/'|
github-query-fake    rc=128  令牌：出 0 行、误 1 行  仓库地址：出 0 行、误 1 行  stderr 147 字节：Cloning into 'clone'...
```

## 四、这一页还收了什么

第十二次复核（review-r38f，在 `9cc786c8` 上；通过，必改 0 条、不阻塞 2 条）的结论和任务书入在 m27 的 `reviews/`（recheck-12.md、recheck12-prompt.md）。它指出的两处小地方由 `patches/docs-r39a.py` 改：m26 的 README 文件表里一行的范围；另一处（PR 正文里的引文）改在 PR #71 的正文里，不占提交。演示 3 遍和 K-079 的结果由 `patches/docs-r39b.py` 写进各份文档；三次复核之后的处置和日志提交由 `patches/docs-r39c.py`、`patches/docs-r39d.py`、`patches/docs-r39e.py`、`patches/docs-r39f.py` 写（一个接一个跑）。六个脚本都由 `patches/verify-r39.sh` 核对：八个文档分别换成旧状态各跑一遍，产物逐字节相同；从最早的状态带 --strict-first 起跑，第一遍不许出现「已有」。

## 只读审查

第十二次复核的结论在 m27 的 `reviews/recheck-12.md`。

第一次复核（review-r39a，在 `8996cd52` 上；不通过，必改 2 条、不阻塞 7 条）的结论和任务书在 `reviews/review-1.md`、`reviews/review1-prompt.md`。它核过没问题的：改动只在文档和证据；回测、两个演示 3 遍、K-079 的数逐个到原始文件里找，都对得上；本机 13 种把入库的驱动改了路径重跑，逐字节相同，克隆目录的 .git/config 里带令牌也直接查到了；证据页里没有真令牌；两个文档脚本（当时只有 docs-r39a.py、docs-r39b.py）的四条路逐字节相同。

必改的两条（这一页正文和文件表里三个写错的文件名；幻觉日志版本行的日期）和七条不阻塞的处置在 work/LOG.md 第 39 轮「第一次复核」「处置（第三次提交）」两段，改文档的是 `patches/docs-r39c.py`。它没核的：全量、演示 3 遍、真 GitHub 那 3 种没有重跑；48 张截图只看了 3 张；另有三条见 `reviews/review-1.md` 第五节。

第二次复核（review-r39b，在 `4dd590b5` 上；不通过，必改 3 条、不阻塞 5 条）只审 `8996cd52..4dd590b5` 这一个提交，外加「第一次复核核过没问题的有没有被弄坏」；结论和任务书在 `reviews/review-2.md`、`reviews/review2-prompt.md`。它核过没问题的：第一次复核的两条必改都改干净了，第一次复核核过没问题的没有被弄坏（范围还是只有文档、证据和一个测试文件；三条文档脚本的四条路逐字节相同；三个清单都过；没有真令牌）。必改的三条都是第三次提交自己新写的话和事实对不上：「没测的」写着统一了，可 KNOWN-ISSUES 的 K-079 行没改；K-055 新加的那句把两条数法说成一条；K-085 把两种到不了 git 的情形写成「没有防护」。不阻塞的五条：两条新守卫和 mk28.py 的自查比概括的松；三处小话。处置在 work/LOG.md 第 39 轮「第二次复核」「处置（第四次提交）」两段，改文档的是 `patches/docs-r39d.py`。

第三次复核（review-r39c，在 `b85a11c3` 上；不通过，阻塞合并 2 条、记录不阻塞 6 条）只审 `4dd590b5..b85a11c3` 这一个提交，外加上一条 3 条必改、5 条不阻塞落没落地；结论和任务书在 `reviews/review-3.md`、`reviews/review3-prompt.md`。它核过：第二次复核的 3 条必改都落地，5 条不阻塞里 3 条落地、2 条落了一部分；三个文档守卫 36 passed、收集数 459；K-055 的四个数、幻觉日志的条数重算相同；这一页的 SHA256SUMS 核对通过；没有真令牌；两条守卫的查法用 12 个探针核过，和提交说明、work/LOG.md 写的一致。阻塞的两条都是第四次提交自己新写的：更新说明和 work/LOG.md 写着「§4 另两行的短号也改成 8 位」，那两行没改、也不该改（那一页里只有 7 位）；mk28.py 把逐例清单本身写进了文件表，写的不是行数。记录不阻塞六条：「四处都写明是哪四处」说过头（这一页没点名）；K-085 第二格对「令牌只在用户名位」说得不准；ACCEPTANCE 和测试文件的头注释把索引守卫说成「每一行里的」，实际只查第三格；全是数字的短号不查，概括里没提；work/LOG.md 里「（K-084）」指路不准；两处小话（docs-r39d.py 开头的说明写「前两段里说过头的四句话」，实际改了三段五句；work/LOG.md 上一段写「三处小话改掉」，实际两处）——docs-r39d.py 是当时跑的那份，不改。处置在 work/LOG.md 第 39 轮「第三次复核」「处置（第五次提交）」两段，改文档的是 `patches/docs-r39e.py`。

复查（review-r39c，在 `c68f9fb5` 上；只核第三次复核 2 条阻塞、6 条不阻塞的处置和这一笔自己新写的行）通过：阻塞 0 条、记录不阻塞 2 条（结论和任务书在 `reviews/recheck-1.md`、`reviews/recheck1-prompt.md`）。上次 2 条阻塞都落地；6 条不阻塞 5 条落地，1 条（docs-r39d.py 开头说明那一句）是有意不改、改用记录，它认为说得通。两条不阻塞——这一页里 `verify-r39.sh` 还写着「核对四个文档脚本」；「两处小话」的括号里只列了一处——在日志提交里改掉，没有再请复核。PR #72 合并的就是 c68f9fb5（合并提交 ed3b560e）；合并后的回测在 m29（`../m29-post-merge-72-2026-12-12/`）。

## 没做的

- 入库的验收清单、20 单元没有重跑：判据脚本和被测产品都没变。上一次的结果：清单是 m27 那一遍（14 步一致），20 单元是 `fa85326b` 上的 20/20。
- 主工作区的全量带着另一个会话没提交的改动跑的（和 m27 那一次一样）；那一笔之后那三个文件还在，没有动它们。
- K-083、K-084、K-085 记着没修。

## 文件

| 目录或文件 | 内容 |
|---|---|
| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |
| pytest-main.txt、model-check-main.txt | 主工作区在 `1f3f874c` 上的全量和 model_check 的输出（原样） |
| demo-public/ | 演示 3 遍（clone 来源：公开仓库）：driver.out、demo.out、demo-log.txt、clone-head.txt；steps/（clone、AppImage、解包、安装、健康检查、模型检查、撤销的输出）；run-1 到 run-3/（launch.txt、main-path.txt、main-path/ 里的主路径输出和 4 张截图）；shots/（12 张） |
| demo-local/ | 演示 3 遍（clone 来源：本地检出）：driver.out、demo.out、demo-log.txt、clone-head.txt；steps/（clone、AppImage、解包、安装、健康检查、模型检查、撤销的输出）；run-1 到 run-3/（launch.txt、main-path.txt、main-path/ 里的主路径输出和 4 张截图）；shots/（12 张） |
| k079/ | K-079 实测：summary.txt（本机 13 种的汇总；里面的逐例清单是 14 行、只有 13 行不同，最后一种重复了一次——驱动把同一行写了两次，结论行不受影响）、real-summary.txt（真 GitHub 三种，只有计数）、<例子>/{stdout.txt,stderr.txt,rc.txt}（16 种各一个目录）、server-http-log.txt、server-https-log.txt（本地服务器收到的请求行）、openssl.out |
| patches/ | demo39.sh（演示 3 遍的驱动）、docs-r39a.py（第十二次复核之后改八个文档的脚本）、docs-r39b.py（演示 3 遍、K-079 之后改文档的脚本）、docs-r39c.py（第一次复核之后改文档的脚本）、docs-r39d.py（第二次复核之后改文档的脚本）、docs-r39e.py（第三次复核之后改文档的脚本）、docs-r39f.py（日志提交改文档的脚本（复查、合并、合并后的回测））、k079-ghq.sh（补一条：真 GitHub 上查询串里放假令牌的报错原文）、k079-real.sh（K-079 在真的 GitHub 上的对照，只留计数）、k079-server.py（实测用的本地 git 服务器）、k079.sh（K-079 实测的驱动，本机）、mk28.py（入库和写这一页）、msg-r39a.txt（第一笔的提交说明）、msg-r39b.txt（第二笔的提交说明）、msg-r39c.txt（第三笔的提交说明）、msg-r39d.txt（第四笔的提交说明）、msg-r39e.txt（第五笔的提交说明）、post-merge71.sh（回测的驱动）、tdd-18.sh（第一次复核之后两条新守卫的红、变异）、tdd-19.sh（第二次复核之后两条守卫收紧：旧守卫穿过、新守卫拦住）、verify-r39.sh（核对六个文档脚本的四条路） |
| reviews/ | 三次只读复核的结论和任务书，加上对第五笔的复查（原样）：第一次（review-r39a，在 8996cd52 上）review-1.md、review1-prompt.md；第二次（review-r39b，在 4dd590b5 上，只审第三次提交）review-2.md、review2-prompt.md；第三次（review-r39c，在 b85a11c3 上，只审第四次提交）review-3.md、review3-prompt.md；对第五笔的复查（在 c68f9fb5 上）recheck-1.md、recheck1-prompt.md |
| tdd/ | 两条新守卫的先红后绿：第一次复核之后 tdd-18.txt（日期那条在旧文档上红；索引那条在两个变异上红）、green-18.txt（改完两条都过）、guard-18.txt（三个文档守卫 36 passed）；第二次复核之后两条收紧，tdd-19.txt（第二次复核的七个探针：旧守卫穿过、新守卫都拦）、green-19.txt、guard-19.txt（36 passed）；第三次复核之后只改了测试文件的头注释，guard-20.txt（36 passed） |

共 217 个文件，另有本页和 SHA256SUMS（218 行）（这一行定稿时现算，数的是本目录里的文件）。

## 复现

```sh
# 主工作区先在合并提交上；输出写 /tmp/r38-run/postmerge71（已有记录会被盖掉）
bash patches/post-merge71.sh 1f3f874c
# 演示 3 遍：<检出> 是合并提交的干净检出，<运行目录> 是新的目录；public 用默认的 clone 地址，local 把 DEMO_CLONE_URL 指向 <检出>
bash patches/demo39.sh <检出> <运行目录> <输出目录> public
# K-079：本机起服务器做 13 种（输出写 /tmp/r39-k079）；真 GitHub 的那三种要用 gh 的登录令牌，只留计数
bash patches/k079.sh
# 入库并重写这一页（不带 --write 只核对：这一页能逐字节重出）
python3 patches/mk28.py <仓库> --write
# 第一次复核之后两条新守卫的红和变异（在带着旧文档的检出上跑；做完把 ACCEPTANCE.md 还原）
bash patches/tdd-18.sh <检出> <输出目录>
# 第二次复核之后两条守卫收紧的对照（旧守卫是 4dd590b5 里的那一版；做完把变异还原）
bash patches/tdd-19.sh <检出> <输出目录>
# 核对改文档的六个脚本（跑完工作区里是产物，要重新 git add）
bash patches/verify-r39.sh <检出> <输出目录>
```

这一页由 `patches/mk28.py` 写：数从输出文件和 git 里读，不手写。