# 崩溃恢复实测（AC-5：引擎崩溃后能恢复）

2026-12-08，第 8 轮。基座 DS-Bot 0.4.7（Linux x64，Xvfb 里的图形界面）；插件是仓库构建，本轮没有改插件源码。

**第 14 轮（2026-12-09）补充：恢复有两种形态**——第 3、4 条说的「暂停、要点 Continue」只是其中一种；另一种是 worker 重启后自己接着干。下面的留证也换成了带版本行的，判据脚本修了几处毛病，见文末「第 14 轮」一节。

## 结论

1. **引擎被杀后不会自己重启。** 启动窗口马上给出失败页：「The local engine stopped — The local engine stopped unexpectedly while running. Try again; if it still fails, copy the details and report it.」，按钮 Try again / Copy details / Save log… / Details（Details 是主进程日志原文）。
2. **点 Try again 就回来了。** 引擎 1.9 秒重新起来，1.2 秒后团队窗口回来。Chief、Bot、对话、之前写好的文件都在，没有丢数据。
3. **干到一半的委派不会自己续跑。** 它变成一张「#Wn Paused delegation from Chief to <worker> — Paused for your decision」卡片（state 里 `work.paused`：reason `interrupted_tools`、kind `needs_verification`），左上角收件图标有数字角标；观察 95 秒不动。
4. **点 Continue 才接着做。** worker 重新做一遍并汇报：手工那次 16 秒后结果文件落盘（它判断 sleep 的时间早已过去，没有重跑）；判据脚本 run1 那次 76 秒（它把 sleep 重跑了一遍；见 `crash-recovery-check-run1.txt`；**更正（第 14 轮）：这只是其中一种形态**——引擎被杀时正有工具调用在跑才会这样；没有在跑的工具调用时，worker 重启后自己接着干，不出现这张卡片）；留证的那次是 44 秒（`crash-recovery-check.txt`）。
5. **插件在这条路径上没添乱。** 恢复后：绑在 Chief 当前会话段上、编排面 ready、Chief 权限仍是 profile 默认（workspace-write / ask）、没被装饰、内部预设没泄露；`health-check.sh`（桌面模式）报就绪。
6. **`/new-part` 只在 Bot 空闲时可用。** Chief 忙着时被拒 `{"ok":false,"error":{"code":"bot/refused","message":"Wait for the current turn to finish before starting a new part"}}`，答完后可用；换段后插件跟着绑到新的会话段。

## 这对我们的含义

- AC-5 里「引擎崩溃后能自动恢复」要按实际说准：**数据自动恢复，进程要人点一下 Try again；进行中的委派要人点一下 Continue。** 这是 DS-Bot 的设计（被打断的工具调用要人来确认），我们不改。
- 恢复两步已写进安装器 README 第 7 步；演示和验收时照这两步说法（已知缺陷清单 K-029）。
- 第 6 轮留下的「/new-part 一直被拒」：现在知道了被拒的条件是 Bot 不空闲；当时那一次没有复现，原因仍未查（K-023 已改写）。

## 手工实测

时间线全文在 `manual-timeline.txt`；主进程日志里与崩溃有关的行在 `main-process-log-crash-lines.txt`。截图在 `shots-manual/`：

| 文件 | 画面 |
|---|---|
| 00-before.png | 干净 home 的 Chief 对话（Chief + FileOps） |
| 01-working.png | 派出慢活后，Chief 说「已委派给 FileOps（工作单 #W2）」 |
| 02-engine-stopped.png | SIGKILL 之后启动窗口的失败页（X11 整屏） |
| 03-paused-delegation.png | Try again 之后团队窗口里的「#W2 Paused delegation …」卡片 |
| 04-recovered.png | Continue 之后：FileOps 的回报、Chief 汇报，之后又换了两段对话 |

## 判据脚本

`scripts/crash-recovery-check.sh <试验目录> <隔离 home> <显示号> <CDP 端口> <截图目录>`

home 要已装仓库构建的插件，并且已有 Chief 和一个 worker（`fresh-boot.sh` 跑完的 home-fresh 就是）。脚本起图形界面，派一件慢活（先 `sleep 45` 再写文件），等 worker 开始干后 `kill -9` 引擎，然后核对：

| 判据 | 内容 | 2026-12-08 第二次运行 |
|---|---|---|
| C1 | worker 接到活并开始干（结果文件还没出现） | OK |
| C2 | 引擎被杀后启动窗口出现失败页 | OK |
| C3 | 点 Try again 后引擎回来，委派进了「暂停的委派」 | OK |
| C4 | 20 秒后仍在暂停（不自己续跑） | OK |
| C5 | 点 Continue 后 150 秒内结果文件落盘 | OK |
| C6 | 插件：绑定、编排面 ready、权限 = 默认、没装饰、预设没泄露 | OK（4 行） |
| C7 | `health-check.sh`（桌面模式）就绪 | OK（输出原话是「SuperAgent 就绪（绑定一致性未核对）」：桌面模式不带 token，只读了编排面） |
| C8 | `/new-part` 忙时被拒、空闲可用 | WARN + OK（见下） |
| 收尾 | 应用退出后引擎 0、没有 state.lock | OK |

第 14 轮起 C3 认两种恢复形态（暂停等人决定 / worker 自己接着干），C4 只对暂停的形态，C5 改成 180 秒内落盘；见文末。

完整输出在 `crash-recovery-check.txt`（2026-12-08 18:02，RESULT: PASS，524 秒）与 `crash-recovery-check-run1.txt`（第一次运行，留作对照，见下面「写脚本时踩的坑」第 3、4 条）。截图在 `shots/`。

C8 那一行：整跑时探针发完消息立刻调 `new-part`，6 次都没赶上 Chief 忙，只打了一行 WARN；空闲可用是 OK 的。之后把探针改成「等 state 里 Chief 的 activity 变成忙碌再调」，并在真界面上单独验过：`busy=thinking` 时返回 `{"ok":false,"error":{"code":"bot/refused","message":"Wait for the current turn to finish before starting a new part"}}`，30 秒后 `new-part` 成功（`c8-live-verification.txt`）。整份脚本带着这个改动的完整运行留到下次合并前回测时做。

依赖：Xvfb、DS-Bot 自带 CDP（`--remote-debugging-port`）、`xwd` 加 `ffmpeg`（整屏截图）、仓库里的 `scripts/dsbot-provision/runtime.sh`（找这个 home 的引擎进程）。密钥只进应用进程的环境。

## 合并后回测（main=c094416f，PR #17 的合并提交）

- `fresh-boot.sh`：exit 0，77 秒，A1.6、A2.5（Chief 出现后 513 毫秒绑上）、A5、A8 全 OK，A3 / A4 PASS，A6 无回灌（`fresh-boot-post-merge-038.txt`）。本轮没有改插件和安装器的代码，所以没有重打 Windows 包、没有重跑 `verify-overlay-linux.sh`。
- pytest `scripts/tests`：52 passed。残留引擎 0。

## 复现
```sh
cd /home/lingxufeng/bot
T=/tmp/bot-demo-047/rp3            # 里面放一个指向 0.4.7 squashfs-root 的软链
DSBOT_TRIAL=$T bash scripts/fresh-boot.sh          # 建好带 Chief 和 worker 的 home
E=$PWD/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08
bash $E/scripts/crash-recovery-check.sh $T $T/home-fresh :96 9445 /tmp/crash-shots
```

## 顺带发现

- 引擎死后，团队窗口页的 CDP 截图命令（`Page.captureScreenshot`）一直不返回；要用 X11 整屏截图（`xwd` + `ffmpeg`）。
- state 里 `exchangeTurns` 的数组会越来越长，最后一个元素才是最新的 turn 号；它在 turn 开始时就更新（派出后约 9 秒），`activity` 里会显示 `working`。
- worker 把 `sleep` 交给后台任务后，这一轮在会话记录里就记成 `turn/end interrupted`；引擎被杀时后台任务一起没了。
- 继续之后 worker 知道中间重启过（「sleep 75 已过（重启等待期间就已超时）」），有时不重跑 sleep，有时重跑。
- worker 的名字是 Chief 起的，每次不一样：`fresh-boot.sh` 的 A4 消息写的是「Use one of your worker Bots (TEAM_TOOLS)…」，三个 home 里 Chief 两次把新建的 worker 就叫成「TEAM_TOOLS」（rp2、rp3），一次叫「FileOps」（rp）。判据脚本现在按 state 里的名字点名 worker，并写明不要新建或改名 Bot。
- Chief 回答开放问题（「下周团队该做什么」）时会去跑 shell 命令（界面显示 Running shell commands…）。上游行为，记一笔。

## 没做的

- SIGTERM（正常退出）干到一半的对照；连续多次崩溃；20 个完整主路径单元；四种故障注入（网关停、key 错、断网、基座版本不符）。
- 同一套判据只在图形界面上跑了，无界面引擎没跑；Windows 没跑。
- 判据脚本带着「等 Chief 忙起来再调 new-part」这个改动的完整运行还没跑（只单独验了那两个探针命令）；下次合并前回测时带上。

## 写脚本时踩的坑（留作提醒）

1. 从 `/tmp` 拿了一份早期草稿的 `gui-up.sh`（`cd` 写死、没有 `DS_BOT_HOME`）当启动器，界面没起来。以入库的那份（m2-ui-footprint 证据目录里的）为准。
2. 截图目录传了相对路径，而 `gui-up.sh` 起应用前会 `cd` 进试验目录，日志写不进去。脚本里现在把路径一律转成绝对路径。
3. `exchangeTurns` 取了数组第 2 个元素当「最新 turn」，白等 90 秒。
4. C8 的判法一开始写成「输出里含 refused 就算过」，把 `never-refused` 也判成了通过（第一次运行就是这样）。现在认 `bot/refused` 原文，`never-refused` 只算没验到。
6. 把「发完消息立刻连着调」改成「等 Chief 忙起来再调」时，把发消息那一步删掉了，结果永远是 `never-refused`。改完探针要在真界面上单跑一次（`c8-live-verification.txt` 就是那一次）。
5. 第一次手工脚本在 120 秒处被 run_code 的默认超时切断——长命令要在 run_code 这一层设 `timeoutMs`，或者放后台跑。

## 更正（2026-12-08 第 11 轮）：合并后回测的 fresh-boot 跑在 DS-Bot 0.3.8 上，不是 0.4.7

`fresh-boot-post-merge-038.txt`（原文件名 `fresh-boot-post-merge-047.txt`）跑的是 **DS-Bot 0.3.8** 的引擎：用的是默认试验目录 `/tmp/dsbot-trial`，那里的 `squashfs-root` 是 0.3.8，输出里又没写版本。辨认依据：`prompt_chars=17464 tools=53`（0.4.7 是 19801 / 51）、`provisioned: /tmp/dsbot-trial/…`。

本轮的崩溃恢复判据不受影响：那是图形界面脚本，界面和引擎用的是 0.4.7 的 AppRun；**更正（第 13 轮）：这句原来写「被测的 home 是 fresh-boot 在 0.3.8 上建好再装的」——那个试验目录已经不在，这句话核实不了，是当时的推断；图形界面和建 home 的回归读的是同一个 `squashfs-root`，更可能本来就是一个版本。留证的输出本身没有版本行，所以第 13 轮给判据脚本加了基线守卫并在 0.4.7 上重跑留证，见下面的「第 13 轮重跑」一节。** 本轮没有改插件和安装器代码。0.4.7 上完整的 fresh-boot 见第 10 轮（main=037bcece）和第 11 轮（main=e6fb0872）。`fresh-boot.sh` 现在遇到非基线版本直接判失败。

## 第 14 轮（2026-12-09）：基线守卫、中止时误报 PASS、探针修复，判据改成认两种恢复形态

**留证换了一份带版本行的。** `crash-recovery-check-rerun-047.txt`（01:08 到 01:12:06，RESULT: PASS on DS-Bot 0.4.7，退出码 0；home 是重跑前刚用 `fresh-boot.sh` 重建的，首行写明版本）。按「进程、会话、在途任务、人工确认」分开核对：

| 核对项 | 读数 |
|---|---|
| 进程 | 01:09:53 杀引擎；2 秒后启动窗口出现失败页；点 Try again 后引擎进程 1 个 |
| 会话 | worker 的第 4 轮被打断；Chief 的会话在重启前后是同一个（latestTurn 6） |
| 在途任务 | Try again 后 3 秒，状态里出现暂停的委派：W2，`interrupted_tools`，`needs_verification`，Chief → TEAM_TOOLS |
| 人工确认 | 团队窗口里有「#W2 Paused delegation from Chief to TEAM_TOOLS · Paused for your decision」卡片，带 Cancel / View chat / Continue（探针读到了按钮；截图 `shots-rerun-047/03-paused-delegation.png`，我打开核对过）；20 秒后仍在暂停，没有自己续跑 |
| 结果 | 点 Continue 后 64 秒结果文件落盘（done）。Chief 汇报原话里有「第一次被 DSH 重启打断，它重跑了整整 45 秒」——又是从头重做（K-033） |
| 插件与权限 | C6 四条 OK；健康检查原话「SuperAgent 就绪（绑定一致性未核对）」；C8 忙时被拒（`bot/refused`）、空下来后可用 |
| 收尾 | 应用退出后引擎 0、没有 state.lock |

同一份判法 00:53 那次（Continue 后 60 秒落盘）和 01:03 那次（78 秒）也是 PASS，输出留着（`…rerun5-pass-splash-shot-047.txt`、`…rerun6-pass-splash-shot-047.txt`）；那两次「暂停卡片」的截图截到的是启动画面的淡出，所以又跑了上面这次留证。

### 改了什么，为什么

1. **基线守卫**（同 `fresh-boot.sh`）：第一行 `base: DS-Bot x（基线 y；试验目录 …）`，不是基线版本就拒绝出结论（指向 0.3.8 目录时实测被拒：`base-guard-refused-038.txt`）；最后一行 `RESULT: … on DS-Bot x（试验目录 …）`。
2. **中止时误报 PASS。** 第一次重跑（23:46 起）卡住了：探针打印完不退出，C5 之后的循环每次调用拖到 120 秒，9 分钟没动静。我中止了它，回头看输出，最后一行竟是「RESULT: PASS on DS-Bot 0.4.7」——C6 到 C8 根本没跑，收尾函数按「不通过数是 0」打的。这次是我自己盯着中止才发现的；要是只看最后一行，就是一份假通过。输出留着：`crash-recovery-check-rerun1-aborted-047.txt`。现在加了「跑完」标记：没跑完最后一行是 `RESULT: ABORTED`、退出码 2。中止路径实测（`abort-test-047.txt`）：给脚本发 SIGTERM，它要等手头那条命令结束才跑收尾，应用照样关掉、无锁。等后台任务那份判据同构，一起改了。
3. **探针打印完不退出。** 第 12 轮修这个问题时只改了等后台任务那份里的探针副本，这份没同步。补上显式退出。
4. **轮询不容错。** 点完 Try again 引擎要约 2 秒才回来，这几秒里页面里的 `fetch("/api/bot")` 抛 Failed to fetch；探针以前把它当成错误立刻返回，判据就判了 C3 失败（00:15 那次，`…rerun2-c3-race-047.txt`）。现在当作「还没好」继续等到期限。当时分不清是产品没恢复还是读得太早，手工另做了一次观察（`retry-immediate-probe-047.txt`）：失败页一出现就点 Try again，2 秒引擎回来、6 秒起只剩团队窗口。
5. **认两种恢复形态。** 00:23 那次（`…rerun3-auto-form-047.txt`）C3 等了 60 秒也没等到暂停的委派。看会话时间线才明白：引擎被杀时 worker 手上没有正在跑的工具调用，重启后它收到「DeepSeek Harness restarted while you were working…」，**自己开了新一轮**，先花约 50 秒弄清进度（读自己的对话、ls、glob），再把 `sleep 45` 从头做一遍。旧判据只认「暂停 → Continue」，所以判失败；更糟的是它在 60 秒处关了应用，把 worker 正在跑的活打断了（K-033 说过不要这样做）。现在 C3 认两种：`paused`（状态里出现暂停的委派，并且界面上看得到带 Continue 的卡片）或 `auto`（worker 的 turn 编号超过被杀时那一轮）；C4 只对暂停的形态；C5 180 秒内落盘。
6. **派活前先核对 worker 空闲**（侧栏标记和暂停的委派条数，最多等 60 秒）。00:03 那次用的是被中止过几次的 home，worker 排着前面留下的活，C1 白等了 90 秒。00:33 那次是这个检查自己出了错（`…rerun4-precondition-bug-047.txt`）：我用了这份探针里没有的命令，探针回的用法提示 `usage` 被我当成状态的读数写进了失败信息。现在两份探针都有 `busy` 命令，依据见等后台任务那份 README 第 14 轮一节的第 4 条。
7. **暂停的形态要求界面上看得到卡片**，并且等 5 秒再截图：状态里已经有暂停的委派时，屏幕上可能还是启动画面的淡出（rerun5、rerun6 的 03 截图就是这样）。

### 没成的几次（原样留着）

| 文件 | 现象 | 对应上面哪一条 |
|---|---|---|
| `crash-recovery-check-rerun1-aborted-047.txt`（23:47） | C1 到 C5 OK 后卡住，我中止了它；最后一行却是 RESULT: PASS | 2、3 |
| `crash-recovery-check-rerun2-c3-race-047.txt`（00:15） | C3 FAIL：点完 Try again 第一次读状态就 Failed to fetch | 4 |
| `crash-recovery-check-rerun3-auto-form-047.txt`（00:23） | C3 FAIL：60 秒内没有暂停的委派 | 5（worker 自己续跑的形态） |
| `crash-recovery-check-rerun4-precondition-bug-047.txt`（00:33） | C0 FAIL「activity=usage」 | 6 |
| `…rerun5-pass-splash-shot-047.txt`（00:53）、`…rerun6-pass-splash-shot-047.txt`（01:03） | PASS，但「暂停卡片」的截图是启动画面 | 7 |

### 这一轮新添的没做的

- **自己续跑（auto）那一支，在通过的运行里还没走到过**：三次通过都是暂停形态；它的现场只有 00:23 那次失败输出和会话时间线。
- 「引擎被杀时有没有工具调用在跑」这两种形态的边界没有系统地去试（比如正好卡在工具调用的前一刻）。
- 「点了 Try again 偶尔也回不来」这一次观察排除不了：00:15 那次应用日志里有一行「Failed to load URL … ERR_CONNECTION_RESET」，之后两次手工和三次判据都正常回来。
- 完成标准写的是「自动恢复」，实测暂停形态要点两下；按哪个说法验收仍待用户定（ACCEPTANCE §2）。

### 文件（第 14 轮新增）

| 文件 | 内容 |
|---|---|
| `crash-recovery-check-rerun-047.txt` | 留证的完整输出（RESULT: PASS on DS-Bot 0.4.7，退出码 0） |
| `shots-rerun-047/` | 这次的四张截图（03 是暂停卡片，04 是 Continue 之后的 Chief 页） |
| `abort-test-047.txt` | 中止路径实测：RESULT: ABORTED，退出码 2 |
| `base-guard-refused-038.txt` | 基线守卫的拒绝路径 |
| `retry-immediate-probe-047.txt` | 手工观察：立刻点 Try again 会怎样（控制台输出转录，应用日志末尾已打码） |
| `…rerun1-aborted`、`…rerun2-c3-race`、`…rerun3-auto-form`、`…rerun4-precondition-bug`、`…rerun5-pass-splash-shot`、`…rerun6-pass-splash-shot`（都是 `-047.txt`） | 这一轮没成或不完整的六次运行，原样留着 |
