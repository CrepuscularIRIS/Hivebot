# PR #59 复验报告（第二轮返修；头 40d34f9b）

- 对象：CrepuscularIRIS/Hivebot，分支 `p10-r29-review-fixes`，4 个提交：73480a65（第一轮返修）→ 2111bd37（第二轮返修的代码和测试）→ 0f75a836（安顿脚本不截调用方的记录）→ 40d34f9b（读数、证据、文档）。远端头我用 `git ls-remote` 核对过：`refs/heads/p10-r29-review-fixes` = 40d34f9bfd2b…。
- 检出：`/tmp/r29-accept-2/src`（从 /home/lingxufeng/bot 克隆）。**提醒**：/home/lingxufeng/bot 里的本地分支 `p10-r29-review-fixes` 还停在 73480a65（挂在 /tmp/bot-wt/r29c 上），照原来那条 `git clone -b p10-r29-review-fixes` 克隆出来的是旧提交；我从本地对象库取了 40d34f9b（本地分支 p10-r29-review-fixes-2），和 GitHub 上的头一致，检出干净（0 个改动）。/tmp/bot-wt/r29d 和 /home/lingxufeng/bot 没动。
- 复验人：accept-r29。时间 2026-12-10 01:56 到 02:30（America/New_York）。平台 Ubuntu 24.04.5 LTS、Xvfb :96（你留的，没动），被测 DS-Bot 0.4.7。负载：开跑时 load average 约 10。
- 读法：没写前缀的路径相对检出；`E/` = `work/p10-product-polish/evidence/`，`m15/` = `E/m15-wait-window-2026-12-09/`。
- 网关 key 只进了环境。跑完后在 `/tmp/r29-accept-2/run/out`、`summary.txt`、`run.out`、`shots/` 里按值搜过：0 个文件含 key；输出里也没有 `token=…` 的地址。

## 结论：通过

- 入库的验收清单在 40d34f9b 上从头跑了一遍：**14 步都和期望一致**（04 期望退出码 4，实得 4）。
- 我上一轮的返修项 R1 到 R6 全部解决；低优先级意见除一处措辞外都解决。
- 整改复查的 11 条（PR 上没有评论和评审，原文没找到；按 README「整改复查和验收之后」那张表和提交 2111bd37 的说明逐条核）：9 条解决，2 条（复查 2、复查 10）作者写明没改，属于你已列明的保留项。
- 证据、文档和代码对得上：README「读数」表每一格都能在 `runs/` 里原样找到；两张对照表没有写了代码没做的事（有三处措辞不准，见第五节）；10 张截图我都打开看过，画面和文件名相符。
- 新发现 9 个小问题，都是文档措辞或边角，不阻塞（第五节）。

## 一、重跑入库的验收清单（`m15/scripts/accept.sh`）

先读了入库的清单（65 行）：它从 `HIVEBOT_REPO` 指的检出跑 `scripts/fresh-boot.sh`、`scripts/tests`、各证据目录下的判据；AppImage、解包目录、工作目录用 `ACCEPT_APPIMAGE`、`ACCEPT_SQUASHFS_ROOT`、`ACCEPT_DIR` 传；通过和不通过的步数分开数（:36–37，上一轮「grep -c 一致」的毛病已改）；要求 worker 空闲的判据之前各加了一步「安顿」（:44、:49）；界面核对的成员 Bot 名字从崩溃恢复的输出里取（:53–54），取不到才退回 TEAM_TOOLS。没有替作者改任何东西。

环境：`DSH_LITELLM_API_KEY`（sed 取，不打印）、`HIVEBOT_REPO=/tmp/r29-accept-2/src`、`ACCEPT_APPIMAGE=/tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage`、`ACCEPT_SQUASHFS_ROOT=/tmp/bot-demo-047/squashfs-root`、`ACCEPT_DIR=/tmp/r29-accept-2/run`。全程 01:58:44 到 02:22:26（约 24 分钟），accept.sh 退出码 0。

| 步骤 | 期望 | 实得 | 结果 | 要点（`run/out/<步骤>.txt`） |
|---|---|---|---|---|
| 01-pytest | 0 | 0 | 一致 | 252 passed in 56.40s |
| 02-fresh-boot | 0 | 0 | 一致 | RESULT: PASS on DS-Bot 0.4.7（repo 40d34f9b） |
| 02b-settle | 0 | 0 | 一致 | 安顿好了：用了 75 秒，点过 0 次 Continue；收尾后这个 home 上应用和引擎 0 个、state.lock 0 个 |
| 03-startup-timing | 0 | 0 | 一致 | 第一个 page 0.28 秒，团队窗口页 3.43 秒，相差 3.15 秒；收尾 app=0 engines=0 |
| 04-exit-code-4 | 4 | **4** | 一致 | stderr：「60 秒内没等到团队窗口页（调试口 9446）。调试口上现在有：」`page \| Chief — DS Bot \| http://127.0.0.1:38611/`（地址不带 token）；之后 app=0 engines=0 |
| 04b-settle | 0 | 0 | 一致 | 安顿好了：用了 24 秒，点过 0 次 Continue |
| 05-crash-recovery | 0 | 0 | 一致 | C1 到 C8 共 12 行 OK；RESULT: PASS；成员 TEAM_TOOLS（名字被清单取到，没有走退回分支） |
| 06-idle-look | 0 | 0 | 一致 | L1 到 L5 共 6 行 OK；RESULT: PASS |
| 07-ui-footprint | 0 | 0 | 一致 | R1、R2、R3 OK；下拉 5 个内置预设；RESULT: PASS |
| 08-fresh-boot-fi | 0 | 0 | 一致 | RESULT: PASS on DS-Bot 0.4.7 |
| 09-provision-fi | 0 | 0 | 一致 | 1 秒 |
| 10-fault-injection | 0 | 0 | 一致 | 11 项 OK，RESULT: PASS（11 项通过）。**G0 这一行是「busy(thinking)->idle 20.7s」，被当成空下来了**（R1 的改法在真跑里生效）；网关停后 16.1 秒出卡片；恢复后 Retry 15 秒回 PONG；错 key 第一次轮询 0.0 秒出卡片；换回后 3 秒回 PONG；收尾应用 0、转发已退出 |
| 11-clean-install-walk | 0 | 0 | 一致 | 15 行 OK；RESULT: PASS on DS-Bot 0.4.7（repo 4041309）；合计 218.0 秒 |
| 12-demo | 0 | 0 | 一致 | 19 行 OK；RESULT: PASS on DS-Bot 0.4.7 × 1（repo 4041309）；这一遍 291.8 秒 |

汇总末两行：「结束时：app=0 engines=0 代理口 4105 监听数=0 调试口监听数=0 02:22:26」「和期望一致的步骤：14；不一致的步骤：0」。

和入库那一遍（0f75a836 上，01:14:48 到 01:38:01）相比：步骤、通过项数（12、6、3、11、15、19 行 OK）、RESULT 行都一样，秒数不同（两次是不同的运行）。不一样的地方只有两处，都是运行间的抖动：我这一遍两次安顿都没点 Continue（入库那一遍第一次点了 1 次）；故障注入 F1f 回 PONG 用了 15 秒（入库 5 秒），仍在判据范围内。

## 二、逐条核实

### 我上一轮的返修项

| # | 意见 | 结论 | 依据 |
|---|---|---|---|
| R1 | 故障注入 G0 只认探针的一种输出 | **已解决** | `E/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh:80` 改成 `case "$I" in idle*\|*'->idle '*)`。我把这个 case 单独拿出来试：「idle 3」「busy(sending)->idle 26.0s」「busy(thinking)->idle 25.1s」都判 OK，「timeout」和空串判 BAD。我这一遍第 10 步真跑时探针答的就是 `busy(thinking)->idle 20.7s`，判 OK，整份 PASS |
| R2 | 「work/LOG.md 第 29 轮」不存在；pytest 读数没有记录 | **已解决**（留一条保留意见） | 说法改成「随日志 PR 合并」（`m15/README.md:180`、AI 幻觉日志 H-81 到 H-85 的出处栏）；pytest 的原样输出入库（`m15/runs/pytest.txt`：252 passed in 59.29s）。LOG 那一节在本 PR 里仍然没有（全文「第 29 轮」0 处），作者写明随日志 PR 来 |
| R3 | 读数表两格对不上记录 | **已解决** | 新表 13 行逐格核过，全部能在 `runs/` 里原样找到（见第三节） |
| R4 | 采样脚本打出带 token 的地址、临时目录不清，README 说输出不带 | **已解决** | `m15/scripts/startup-timing.sh:32` 去掉问号后面的部分、`:81` 收尾删临时目录（要留样本用 `STARTUP_TIMING_KEEP`）；启动器两处打印地址也去掉查询串（`E/m3-crash-recovery-2026-12-08/scripts/gui-up.sh:67`、`:83`）；README:110 如实写了当时的错；入库的 `runs/` 里没有 `token=`。我这一遍的输出里也没有 |
| R5 | 采样和退出码 4 实走之后同一个 home 必定被拒，README 的复现顺序没提 | **已解决** | 新增 `m15/scripts/settle-home.sh`；入库的清单在 02、04 之后各安顿一次（`m15/scripts/accept.sh:44`、`:49`）；README:118 写明原因，`:157`、`:159` 写明「要求 worker 空闲的判据之前要先安顿」「同一个 home 上一次只能跑一份判据」；`startup-timing.sh:8` 头注释也写了。我这一遍 05、06 都过了 |
| R6 | RELEASE-NOTES、K-053 还写「地址以 http://127.0.0.1 开头」 | **已解决** | `docs-public/RELEASE-NOTES.md:7`、`docs/product/KNOWN-ISSUES.md:75`（K-053，已转到「已修」）、`E/m1-clean-install-2026-12-09/scripts/ac1-lib.sh:38` 都改成「http://127.0.0.1 加可选的端口再加 /」；全仓这两处旧说法已清 |

### 我上一轮的低优先级意见

| 意见 | 结论 | 依据 |
|---|---|---|
| 演示脚本取不到库时的退出码说法不准 | **已解决**（README 还有一处措辞，见第五节 N2） | `scripts/demo/demo-run.sh:7–8` 写明「经判定库出口报 RESULT: ABORTED、退出码 4」；`m15/README.md:175` 同 |
| 调用方头注释没列退出码；故障注入退出 4 时没有 RESULT 行 | **已解决** | `idle-look-check.sh:15`（0/1/2）、`gui-footprint-check.sh:11`（0/1）、`startup-timing.sh:9`（0/2/3/4）、`fault-injection-check.sh:25`；`:61` 起不来界面时先关转发，再打「RESULT: ABORTED（…后面的步骤没有跑）」、退出 4 |
| ac1-walk 不带 key 实际退出 1，头注释写 3 | **已解决** | `ac1-walk.sh:13` 改成明说并退出 3 |
| 故障注入在 home 目录不存在时带着空的 H 往下跑 | **已解决** | `fault-injection-check.sh:27–28`：目录不存在退出 2 |
| 夹具路径 `resources/app/dist/index.html` 不存在 | **已解决** | `scripts/tests/wait_window_test.py` 夹具改成 `resources/app/src/start/start.html`，和记录里的一致 |
| 19 处写死的开发机路径 | **没有改，已如实登记** | `docs/product/KNOWN-ISSUES.md:25`（K-055）、PLAN 里一行未勾的待办 |

### 整改复查的 11 条

说明：GitHub 上 PR #59 没有评论、评审（`gh api …/reviews`、`…/comments`、`issues/59/comments` 都是 0 条），/tmp/r29-accept 里只有复查的任务书（prompt-recheck.md）和复查的实验记录（/tmp/r29-review/RESULTS.txt），没有复查的结论原文。下面按 `m15/README.md:56–71` 的转述和提交 2111bd37 的说明逐条核，编号沿用 README 的「复查 N」。

| # | 意见（按 README 的转述） | 结论 | 依据 |
|---|---|---|---|
| 复查 1（中） | 三份运行记录早于所用脚本的最后修改；退出码 4 的收尾里 SIGTERM、SIGKILL 两段没实走 | **已解决** | 记录全部换成 0f75a836 上的那一遍（`m15/runs/acceptance-summary.txt`：01:14:48 到 01:38:02，晚于 0f75a836 的提交时间 01:12；40d34f9b 只改证据和文档，没再动脚本）。两段收尾用替身进程测：`scripts/tests/wait_window_test.py` 的 `test_a_launcher_that_never_sees_the_team_window_closes_its_own_app_and_exits_4[sigterm]/[sigkill]`。**我自己做了变异检查**（在副本 /tmp/r29-accept-2/mut 上）：原样 2 条都过；去掉 `gui-up.sh:46` 的 `kill -9` 那一行，sigkill 那条变红（1 failed, 1 passed）；还原后和检出一致 |
| 复查 2（低） | 静态检查仍按拼写 | **没改（已写明）** | `m15/README.md:67`、`:133`；/tmp/r29-review/RESULTS.txt 第 4 节的六种伪造启动器仍能过静态检查。保留意见 |
| 复查 3（低） | 测试会杀机器上所有的 Xvfb :99 | **已解决** | `scripts/tests/wait_window_test.py:27–36`：显示号取 `200 + 进程号 % 700`，只清这次测试期间新起的 Xvfb（先记下已有的） |
| 复查 4（低） | 退出码 2、4 各有一种误报（`WAIT_WINDOW_CURL='curl -s'` 报成没等到；库文件是空的照样起应用） | **已解决** | `gui-up.sh:20`（source 之后查 `declare -F wait_window`，没有就退出 2、不起任何东西）、`:73`（`wait_window` 返回 2 时关掉自己起的应用、退出 2）；两条测试守着。变异检查：去掉第 20 行，`test_a_launcher_refuses_when_the_library_file_has_no_wait_window` 变红 |
| 复查 5（低） | 退出 3 的报错多列一处 | **已解决** | `gui-up.sh:26–27`（指定文件里没有 key 时回落到本检出的 app/ui/.env）、`:29`（三处都查过才报，列出三处）；测试 `…exits_3_and_says_where_it_looked`、`…falls_back_to_the_checkouts_env_file…` |
| 复查 6（低） | 调用方头注释没写退出码；故障注入新路径退出 4 时没有 RESULT 行 | **已解决** | 同上表第二条 |
| 复查 7（低） | 旧前缀说法还在三处 | **已解决** | K-053、RELEASE-NOTES:7、ac1-lib.sh:38。仓库里还按前缀挑页的只剩 `scripts/fault-injection.sh:111`、`scripts/stored-key-walk.sh:109`（就是复查 10 说的两处，没并入） |
| 复查 8（低） | 「输出里不带调试地址」不成立 | **已解决** | 同 R4；测试 `…prints_its_address_without_the_token`。变异检查：去掉 `gui-up.sh:83` 的 `.split("?")[0]`，这条测试变红 |
| 复查 9（低） | 本页读数和出处与记录不符 | **已解决** | 读数表 13 行逐格核过，全部对上（第三节）；`runs/pytest.txt`、`runs/acceptance-summary.txt` 入库；指向日志的说法加了「随日志 PR 合并」 |
| 复查 10（低） | 清点漏了两处 `wait_page()` | **没并入（已写明）** | `m15/README.md:66`、`:132`；K-053 行。保留意见 |
| 复查 11（低） | 采样的临时目录不清 | **已解决** | `startup-timing.sh:81`。边角：第 24 行「应用没有启动」那条早退不经过收尾，会留下临时目录（见 N5） |

## 三、证据和文档对不对得上

### README「读数」表（`m15/README.md:75–91`）对 `runs/`

| README 这一格 | 记录 | 结果 |
|---|---|---|
| 01：252 passed；01:14:48–01:15:48 | pytest.txt | 对上 |
| 02：RESULT: PASS；01:15:48–01:17:30 | acceptance-summary.txt、settle.txt 的 start | 对上 |
| 02b：用了 19 秒，点过 1 次 Continue；01:17:30–01:17:50 | settle.txt:1、:4、:6 | 对上 |
| 03：0.28 / 2.88 / 相差 2.60 秒；01:17:50–01:17:59 | startup-timing.txt:10、:13 | 对上 |
| 04：退出码 4，stderr 列出 `page \| Chief — DS Bot \| http://127.0.0.1:42991/`，之后 app=0 engines=0；01:17:59–01:19:02 | exit-code-4.txt、acceptance-summary.txt:9 | 对上 |
| 04b：用了 24 秒，点过 0 次；01:19:02–01:19:28 | settle.txt:9、:12、:14 | 对上 |
| 05：C1 到 C8 共 12 行 OK，RESULT: PASS；01:19:28–01:22:25 | crash-recovery.txt（12 行 OK，0 行 FAIL） | 对上 |
| 06：L1 到 L5 共 6 行 OK；01:22:25–01:23:58 | idle-look.txt（6 行 OK） | 对上 |
| 07：R1、R2、R3 OK，下拉 5 项；01:23:58–01:24:52 | ui-footprint.txt:8（options 5 项） | 对上 |
| 08、09：01:24:52–01:26:28、01:26:28–01:26:29 | acceptance-summary.txt（用时 96 秒、1 秒）；fault-injection.txt 的 start 01:26:29 | 对上 |
| 10：11 项 OK；16.1 秒出卡片；Retry 5 秒回 PONG；错 key 0.0 秒出卡片；换回 5 秒；01:26:29–01:28:33 | fault-injection.txt:3–:14 | 对上 |
| 11：clone 130.2 秒，安装 33.47 秒，首启到团队窗口页 2.703 秒，10.17 秒出开场，合计 223.4 秒；01:28:33–01:32:21 | clean-install-walk.txt（W1a、W4、W2b、W6b、TIMES） | 对上 |
| 12：19 行 OK，主路径 85.15 秒；01:32:21–01:38:01 | demo.txt（19 行 OK；「主路径走通（85.15 秒）」；TIMES 行写 85.16） | 对上 |
| 汇总那一行 | acceptance-summary.txt:19–20 | 逐字对上 |

另外核过的：「为什么要改」的小表（0.28 / 0.66 / 2.88 / 5.84 秒）对 startup-timing.txt；上两次测量（0.62 / 0.82 / 2.83 / 4.24，早 2.21）对 startup-timing-first-measurement.txt；`runs/guiup.txt` 的 4.4 秒 / 5.1 秒、20:38:53、20:39:05；反例记录 R1、R2、R3 都 FAIL、退出码 1；`runs/` 里 0 处 `token=`。

### 两张对照表有没有写了代码没做的事

逐行对过代码（`m15/README.md:33–52`、`:56–71`），没有发现「表里写了、代码没做」的行。有三处说法不准：README:58 说「从 2111bd37 重跑一遍，记录全部换成新的」，而入库的记录是 0f75a836 上那一遍（README:3、:124 自己也是这么写的）；README:8 把演示脚本也算进「取不到它就退出 2」；README:157 说「13 步」（见第五节）。

### KNOWN-ISSUES、ACCEPTANCE、RELEASE-NOTES、AI 幻觉日志

- **KNOWN-ISSUES**：K-053 转到「已修」（:75），说法改成「加可选的端口再加 /」；新增 K-054（:24，fresh-boot 收尾不等 worker 空闲，有绕法）、K-055（:25，19 行写死的开发机路径）、K-056（:47，归 DS-Bot：连续被打断两次后停下等人确认；成员 Bot 的名字不固定）。按行数 55 条、最大编号 K-056、空过 K-045，和说明一致。K-054、K-056 的现象我上一轮的归因实验见过（日志里的 `stopped auto-resuming … after repeated restart interruption`）；**协调库里的 `pause_reason=repeated_restart_interruption` 我没核对**（这一遍两个 home 都没有进入那个状态，grep 不到）。
- **ACCEPTANCE.md**：pytest 行 252 条、`wait_window_test.py` 50 条（我 `--collect-only` 数了，50 条）；读数 0.28 / 2.88 / 早 2.60 对记录；「等 DS-Bot 团队窗口…」那一行写明经过只读审查、整改复查、验收各一次，且都走会话默认路由。
- **RELEASE-NOTES.md**：:7 的说法已改；:9、:11 的数字（0.28 / 2.88 / 2.60、H-74 到 H-95 共 95 条、在 2111bd37 上 14 步一致、补一处后在 0f75a836 上全部通过）和证据一致。
- **AI 幻觉日志 H-89 到 H-95**（`docs/product/AI-HALLUCINATION-LOG.md:117–123`）：H-89（测试杀 Xvfb）、H-90（替身没被认出来、变异检查）、H-93（读数又对不上）、H-94（G0 只认一种输出）、H-95（安顿脚本截记录）和代码、提交 0f75a836 的说明、我的变异检查对得上；H-91（留下 10 个替身进程）、H-92（协调库里的 pause_reason）是作者的自述，我没法复核。分类计数 9 / 17 / 38 / 28 / 3 合计 95，按新增七条逐类加了一遍，对。

### 截图（10 张都用 read_image 打开看过，画面和文件名相符）

`m15/shots/`：`03-bot-preset-dropdown.png`（设置窗 Team 页 TEAM_TOOLS，Agent preset 下拉 5 项）；`03-bot-preset-dropdown-old-plugin.png`（File & shell，下拉 7 项，多出 dsh-superagent 执行器、主 Session）；`crash-04-recovered.png`（Chief 会话里 #W2，TEAM_TOOLS 回报 sleep 45 跑完、crash-1796883593.txt 内容 done）；`idle-02-worker-page.png`（TEAM_TOOLS 页，侧栏 On it…，Wait 40 seconds as instructed… 12s）；`idle-03-chief-page.png`（Chief 页空闲的样子，侧栏 TEAM_TOOLS On it…）；`fi-01-gateway-down.png`（Retried (5/5) after 9s，Could not reach the model service.，Retry）；`fi-02-gateway-back-retry.png`（同一张卡片下面 PONG，Went on after the failed turn）；`fi-03-wrong-key.png`（LiteLLM (local) refused this request (400). No connected db.，Retry）；`demo-result-1.png`（群「You, Chief, Recorder-A」，classroom-A.txt 内容 HIVEBOT-A-OK，Chief 已核实）；`demo-after-uninstall-1.png`（撤销后应用照常启动，侧栏只剩 Chief 和那个群，没有 SuperAgent 记账面板）。

### 清单

六个证据目录的 SHA256SUMS 逐个 `sha256sum -c`：31、21、33、26、34、18 条全部 OK；每个目录里被跟踪的文件都在清单里。

## 四、保留意见（已写明，不阻塞）

- 静态检查仍按拼写（复查 2）；`scripts/fault-injection.sh:106–116`、`scripts/stored-key-walk.sh:104–114` 各自的 `wait_page()` 没并入（复查 10）。
- 带断网（F3）的故障注入两轮都没重跑；收尾里的 SIGTERM、SIGKILL 两段只在替身上测过（真实应用都走 Browser.close）。
- 三个子代理都走会话默认路由，是不是另一家厂商没有核实（文档里如实写了）。
- `work/LOG.md 第 29 轮` 仍不在本 PR 里（随日志 PR 合并）。合并后请确认那一节真的写进去。
- 19 处写死的开发机路径（K-055）没修；fresh-boot 收尾前不等 worker 空闲（K-054）没修，靠安顿脚本绕开。
- 只在 0.4.7、Ubuntu、Xvfb 上跑过。

## 五、新发现的问题（都不阻塞，可并进日志 PR 或另记）

- **N1（低，文档）** `m15/README.md:157`「按顺序跑上面「读数」里的 13 步」：清单是 14 步（01、02、02b、03、04、04b、05 到 12），同一页 :91 写的也是 14。
- **N2（低，文档）** `m15/README.md:8` 把演示脚本和启动器并列写成「取不到它就退出 2」；演示脚本实际经判定库出口退出 4（`scripts/demo/demo-run.sh:7–8`、README:175 自己也是这么写的）。
- **N3（低，文档）** `m15/README.md:58`「从 2111bd37 重跑一遍，记录全部换成新的」：入库的记录是 0f75a836 上那一遍（:3、:124）。
- **N4（低）** `E/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh:80` 打给使用者的那句还是「用 fresh-boot.sh 刚建好的 home 再跑」，没有像 `idle-look-check.sh:67` 那样改成先跑 settle-home.sh（只改了 :78 的注释）。
- **N5（低）** `m15/scripts/startup-timing.sh:24`「应用没有启动」那条早退不经过收尾，`mktemp -d` 的目录会留下（:81 的删除走不到）。那时还没有样本，不含 token。
- **N6（低）** `m15/scripts/settle-home.sh:29–33`、`:60`：收尾等 20 秒后应用和引擎还在时只在文字里报个数，退出码仍是 0（头注释写「0 = 安顿好了」）。我这一遍两次收尾都是 0 个。
- **N7（低，文档）** `docs/product/KNOWN-ISSUES.md:25`（K-055）「19 行（17 个文件）」没算 `scripts/bot-reap:20` 的允许目录表；按 `git grep` 连它一起是 20 行、18 个文件。那一处是白名单，不算「悄悄用主工作区」，可以在行里说明一句。
- **N8（低）** `scripts/tests/wait_window_test.py` 的 sigkill 那条测试失败时不清理替身：我做变异检查时它留下了一个不理 SIGTERM 的替身进程（PID 3361097，02:25:52 起），我按进程号清掉了（bot-reap 以「不在沙箱内」拒绝，改用 kill -9）。只在测试失败时发生。
- **N9（低，代码整洁）** `m15/scripts/startup-timing.sh:45–50` 有一段重复的 `if not body.strip()`，后一段永远走不到。

## 六、没核对的部分

- 整改复查 11 条的原文没找到（PR 上 0 条评论和评审），我是按 README 的转述核的。
- 协调库里的 `pause_reason=repeated_restart_interruption`（H-92、K-054、K-056 的说法）和「留下 10 个替身进程」（H-91）是作者自述，没法复核。
- 作者在 2111bd37 上那一遍（14 步一致）的记录没有入库，只核了 0f75a836 上那一遍。
- 安顿脚本「点 Continue」那一段我这一遍没触发（两次都是 0 次），只读了代码；入库那一遍的记录里是 1 次。
- K-054 说的「fresh-boot 收尾前不等 worker 空闲」没有单独测；我这一遍 02b 用了 75 秒才安顿好，和它的说法相符。
- Windows 真机、0.4.9、真 FUSE 机器、带断网的故障注入都没跑。

## 七、清理和留下的东西

- 按你的要求删了 `/tmp/r29-accept-2/run/` 下的 `trial`、`trial-fi`、`ac1-run`、`demo-run`（先删掉指向 /tmp/bot-demo-047/squashfs-root 的两个软链，再删目录；squashfs-root 和 AppImage 完好）。留下 `out/`（15 个文件）、`summary.txt`、`shots/`（crash、fi、foot、idle）、`stuck-curl`；`/tmp/r29-accept-2/run.out`。
- 收尾清点（02:24 到 02:30）：DS-Bot 应用 0、引擎 0、转发 0、AppRun 0、替身 0；4105、944x 监听 0。Xvfb 只剩你留的 :96（PID 1105825）和两个 `Xvfb -displayfd`（PID 3338625、3338667，不是我的，仓库脚本不用 displayfd，没动）。
- 检出 `/tmp/r29-accept-2/src` 干净（0 个改动，HEAD 40d34f9b）；变异检查在副本 `/tmp/r29-accept-2/mut` 上做，做完已还原。/tmp/r29-accept-2 共约 1.7G（检出 1.3G，其中 .git 0.7G；变异用的副本 0.5G），不需要了可以整个删。
- /home/lingxufeng/bot 里有 4 个未提交的改动，不是我产生的（我只对它跑过只读的 git 命令）。
- 变异检查的脚本 `/tmp/r29-accept-2/mut-exp.sh`；PR 信息 `pr.json`、`pr-body.md`。
