# m2-idle-look · Bot 等后台任务时，界面上像不像卡住

2026-12-08，第 12 轮；第 14 轮（2026-12-09）重跑并改了「在干活」的判法，留证换成带版本行的，见文末。复核 PLAN 附录 B 里第 10 轮顺带发现的一条：Bot 在等后台任务（`job_output wait`）时，状态接口的 `activity` 显示空闲——界面上这时候看着像不像卡住。

## 结论

**不像卡住。** worker 等后台任务的那段时间里（留证的一次：job_output wait 从 23:11:52 到 23:12:26，读界面的时刻是 23:12:00 和 23:12:03，结果文件 23:12:26 才落盘）：

- 侧栏里 worker 那一行写着「**On it…**」，带绿点；活干完后换回它的自我介绍那一行。
- worker 的会话页底部有一行**带计时的状态**和**停止键**：留证这次是「On it… · 25s」，发送键变成黑色的停止键（Stop generating）。另外两次通过的运行里这一行写的是具体在做什么：「Working out a plan… · 11s」「Wait 40 seconds before writing file… · 11s」。
- Chief 的会话页是空闲的样子：没有停止键、没有状态行。它把活派出去之后自己那一轮就结束了，每条委派上有一条「Delegated to TEAM_TOOLS」，最后一句写明派了什么、排在第几、结果回来会汇报（「已派出（工单 #W16，排在 W15 之后）…两个工单的结果回来我逐一汇报。」）。
- 页面没有卡：这段时间里对页面做了 217 次求值，最慢 252 毫秒，没有一次超过 500 毫秒（run13）。

**状态接口的 `activity` 不能当判据。** 图形界面里等待中途读 `/api/bot` 的 `state`，两次都是 `working`（23:08:27、23:11:59）；第 10 轮在无界面引擎上读到的是空闲（`work` 键为空）。两种都出现过。界面上的「On it…」不是从它来的。自动判据要看侧栏文字，或者看会话事件（`exchangeTurns`、`turn/start`、`turn/end`、`tool/call`）。

## 怎么测的

`work/p10-product-polish/evidence/m2-idle-look-2026-12-08/scripts/idle-look-check.sh <试验目录> <隔离 home> <显示号> <CDP 端口> <截图目录>`

1. 起图形界面（Xvfb、隔离 home、带调试端口），关掉隐私框和更新框。
2. 让 Chief 把一件慢活派给现成的 worker：先 `sleep 40`，再在团队工作区写一个文件。
3. 探针（`crash-probe.mjs idle-look`，第 1 段）每 0.2 秒读侧栏两行字，等 worker 那行出现「On it…」，再等 10 秒，读一次状态接口，然后点侧栏切到 worker 的会话页读界面（有没有停止键、状态行写了什么），停在这一页返回。
4. 脚本截图；再切到 Chief 的会话页读一次、截图。
5. 探针第 2 段每 0.3 秒读侧栏，直到「On it…」消失。
6. 收尾：等结果文件落盘、核对侧栏和会话页回到空闲的样子，优雅退出，核对引擎 0、没有 state.lock。

判据（全过才是 PASS）：

| 编号 | 含义 |
|---|---|
| L1 | worker 那一行出现「在干活」的字样 |
| L2 | 读页面的那一刻结果文件还没出现（或它的修改时间晚于读页面的时刻） |
| L3 | worker 在等后台任务时，侧栏那一行或它的会话页上有「在干活」的可见指示 |
| L4 | 观察项：Chief 的侧栏和会话页这时显示什么（不计分） |
| L5 | 活干完：结果文件落盘、内容对；侧栏的「On it…」消失；worker 会话页回到空闲 |
| 收尾 | 应用退出后引擎 0、没有 state.lock |

## 实测结果

基线：DS-Bot 0.4.7（AppImage sha256 9b6162a6…cef0，解包目录 `/tmp/bot-demo-047/squashfs-root`；试验目录 `/tmp/dsbot-trial/squashfs-root` 是指向它的软链），内嵌 DSH 0.2.2-rc.5，仓库构建的 SuperAgent 插件（安装记录 0.4.7 / verified），Ubuntu 24.04.5 x64，Xvfb 1320×860。

| 运行 | 结果 | 说明 |
|---|---|---|
| run12 | PASS | 侧栏「On it…」17 秒出现、75 秒消失；worker 页有 Stop generating 和「Working out a plan… · 11s」 |
| run13 | PASS | worker 页「Wait 40 seconds before writing file… · 11s」；页面求值 217 次最慢 252 毫秒 |
| **run14（留证）** | **PASS** | 输出 `idle-look-check.txt`，截图 `shots/`；见下 |
| run1 到 run11 | FAIL | 都是判据脚本自己的问题，见文末 |

run14 的读数：

- 23:11:49 侧栏 worker 那行变成「TEAM_TOOLS On it…」。
- 23:11:59（等待中途）读状态接口用了 13 毫秒，`activity` worker/Chief = `working/idle`。
- 23:12:00 worker 页：`{"stop": ["Stop generating"], "label": "On it…", …}`，状态行「On it… · 25s」。
- 23:12:03 Chief 页：`{"busy": false, "label": null, "stop": false}`；这时结果文件还没出现。
- 23:13:21 结果文件落盘（`done`）；23:13:25 侧栏的「On it…」消失；收尾引擎 0、无锁。

两点要如实说明：

- run14 的 home 里有前后两件活。上一次运行（run14 的第一次尝试）在探针报错前已经把消息发出去了，我关掉应用时 Chief 那一轮被打断；再启动时 Chief 自己查了一遍（文件不存在、TEAM_TOOLS 空闲）补派成 W15，这次运行的消息排成 W16。所以读界面的时刻（23:12:00）worker 是在等 W15 的后台任务，这次运行自己的结果文件（W16）23:13:21 才落盘，侧栏的「On it…」从 W15 一直亮到 W16 做完（第 2 段时间序列：0 秒出现，82 秒消失）。L2 的核对对象是这次的文件，判据成立；观察到的界面状态就是「等后台任务」时的样子。顺带看到：被重启打断的委派，Chief 重启后会先核实再补派，不重做已经落盘的。
- run12、run13 的截图是探针结束后才截的（那时活已干完），不能当等待中的画面；所以把探针拆成两段，run14 才截到等待中的画面。

## 文件

| 文件 | 内容 |
|---|---|
| `idle-look-check.txt` | run14 的完整输出（RESULT: PASS） |
| `shots/02-worker-page.png` | 23:12:00 worker 的会话页，等待中：侧栏「On it…」、状态行「On it… · 25s」、停止键 |
| `shots/03-chief-page.png` | 23:12:03 Chief 的会话页：空闲样子，委派标记和「已派出」的说明 |
| `shots/04-idle-after.png` | 活干完后的 worker 页 |
| `shots-sha256.txt` | 三张截图的 sha256（原图已目视核对） |
| `scripts/idle-look-check.sh` | 判据脚本 |
| `scripts/crash-probe.mjs` | CDP 探针（在 m3-crash-recovery 那份的基础上加了 `navdump`、`activity`、`uistate`、`idle-look`，并在输出后显式退出） |
| `scripts/gui-up.sh`、`scripts/close-browser.mjs` | 软链到 m3-crash-recovery-2026-12-08 的同名脚本 |
| `runs/run1.txt … run14.txt` | 14 次运行的输出原样留着（失败的也留） |
| `idle-look-check-047.txt` | 第 14 轮重跑的完整输出（RESULT: PASS on DS-Bot 0.4.7，退出码 0）；首行写明被测版本 |
| `shots-rerun-047/` | 第 14 轮重跑的三张截图（02 那张我打开看过） |
| `runs/idle-look-check-rerun2-precondition-047.txt`、`runs/idle-look-check-rerun3-precondition-047.txt`、`runs/idle-look-check-rerun4-text-baseline-047.txt`、`runs/idle-look-check-rerun5-display-bug-047.txt` | 第 14 轮没成的四次运行和一次带笔误的通过，原样留着 |
| `SHA256SUMS` | 本目录全部文件的校验和 |

## 复现

```sh
cd /home/lingxufeng/bot
S=work/p10-product-polish/evidence/m2-idle-look-2026-12-08
# 试验目录里要有 0.4.7 的 squashfs-root；home 要是 fresh-boot.sh 跑完的（已装插件、已有 Chief 和 worker）
env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR -u ELECTRON_RUN_AS_NODE \
  bash $S/scripts/idle-look-check.sh /tmp/dsbot-trial /tmp/dsbot-trial/home-fresh :96 9444 /tmp/idle-look-shots
```

一次约 3 到 4 分钟（起界面约 1 分钟，一件慢活约 1 分钟，收尾约 20 秒）。不要指向真实的 `~/.dsh`、`~/.ds-bot`：脚本把 HOME、DS_BOT_HOME 都指到传入的 home，key 只进进程环境、不落文件。

## 写判据时踩的坑（run1 到 run11 为什么没成）

1. **把「activity 是空闲」当前提。** 头四次等的就是「先忙后空闲」，要么等到活干完，要么文件先出现。查上游实现才明白 `activity` 是按会话事件置位的（`ds-bot/src/host/turns.js` 的 `activityView`），空键就读成空闲，和界面上显示什么没有关系。改成只看界面。
2. **探针打印完不退出。** WebSocket 的关闭握手和连接保活让进程多活到 `timeout 120` 被杀，所以有几次「读界面」晚了十几秒，窗口已经过去（run7、run9）。输出后显式 `process.exit`，一次调用从最长 120 秒降到 0.07 秒。
3. **把慢的调用排在读界面前面。** 修好第 2 条之前，我先等 `worker-turn`、再 `navdump`、再启动读界面的探针，每一步都可能拖时间。改成发完消息立刻启动探针，探针内部按侧栏文字对齐时刻。
4. **侧栏按钮的属性是 `data-bot-id` 还是 `data-session-id` 没先看清**，第一次选择器空手而归（run11）。
5. 自己的笔误：页面表达式里少了半边括号、正则里的反斜杠在字符串里被吃掉、判据里的匹配串和探针的输出格式对不上（Python 的字典表示是单引号）、给探针传的参数位次超出了解构、辅助函数先用后定义。
6. 教训：**观察性判据先老老实实把现场记下来，再谈通过不通过**——这次真正定结论的是时间线（`soak-timeline.py`）和截图，不是我先写的那几条断言。

## 没做的

- 只在 0.4.7 的图形界面（Xvfb）上看过，没在真实显示器上人工看；「On it…」和状态行有没有动效没核对。
- 状态行有时只写笼统的「On it…」（留证这次 25 秒都是它），有时写具体在做什么；什么时候切换没查。
- Chief 的页面上没有「正在等谁」的常驻标记，只有委派标记和它自己的说明——按上游设计如此，记进已知缺陷清单的说明里，不算我们的缺陷。

## 第 14 轮（2026-12-09）：基线守卫、中止标记，「在干活」改了判法

**结论不变，留证换了一份带版本行的。** `idle-look-check-047.txt`（00:57:15 到 00:58:50，RESULT: PASS on DS-Bot 0.4.7，退出码 0）：

- 派活前侧栏：worker、Chief 都不在干活（「TEAM_TOOLS Hi! Boot check done …」「Chief Chief of Staff」）。
- 00:57:49 worker 被标成在干活，这一行写「TEAM_TOOLS On it…」。
- 00:57:59 读页面，结果文件还没出现；等待中途读状态接口用了 52 毫秒，activity worker/Chief = working/idle；worker 页有 Stop generating，状态行「Sleep 40 seconds and print exit code… 11s」。
- 00:58:02 Chief 页空闲；两张截图截于等待中。
- 00:58:41 结果文件落盘（done）；00:58:46 worker 不再标着在干活，侧栏换回「TEAM_TOOLS Hi! Boot check done …」；worker 页回到空闲；收尾引擎 0、无锁。

截图在 `shots-rerun-047/`。02-worker-page.png 我打开核对过：worker 的会话页，侧栏「TEAM_TOOLS ● On it…」，底部状态行和黑色的停止键，与同一时刻的读数一致。00:55 那次同一份逻辑也是 PASS（`runs/idle-look-check-rerun5-display-bug-047.txt`），只是两行说明文字因为脚本的一个笔误是空的，笔误已修，所以留 00:57 这次作证据。

### 改了什么

1. **基线守卫**（同 `fresh-boot.sh`）：第一行 `base: DS-Bot x（基线 y；试验目录 …）`，不是基线版本就拒绝出结论；最后一行 `RESULT: … on DS-Bot x（试验目录 …）`。指向 0.3.8 目录时实测被拒（`base-guard-refused-038.txt`）。
2. **中止标记**：判据没跑完（被中止）时最后一行是 `RESULT: ABORTED`、退出码 2，不会按「不通过数 0」打出 PASS。这条是在崩溃恢复那份判据上发现的，两份一起改了，见那边 README 的第 14 轮一节。
3. **派活前先核对 worker 空闲**：看状态（暂停的委派条数）和侧栏标记，最多等 60 秒（应用刚起来时 Chief 常在收拾上一轮留下的暂停委派）。worker 手上还有活就拒绝跑并说明换干净 home——之前在一个被中止过几次的 home 上，worker 排着队，L5 白判了两条失败。
4. **「在干活」不再看侧栏第二行的字。** 查了 ds-bot 的实现（0.4.7 解包目录 `resources/app/node_modules/ds-bot/client.js` 第 59346 到 59440 行，`src/client/sidebar.js` 的 `BotRow`）：第二行按「待回答的提问 → 正在跑 → 在群聊里干活 → 等谁交回 → 消息预览」的顺序只显示一条，提问那一行还带会走的计时。所以 worker 有没人回答的提问时，它在干活也只显示提问；没提问时又在「On it…」和具体状态之间切换。可靠的是它自己写在按钮上的标记：`aria-label` 里有「Working」当且仅当在跑；`data-status`（窄栏是 `title`）的状态行里，正在跑的那一行以「…」结尾。探针的 `busy` 和 `idle-look` 命令取这两个信号的或。**界面语言不是英文时，「Working」要换成对应语言的词**——只在英文界面下验过。
5. **轮询容错**：引擎刚重启的一两秒里页面里的 `fetch("/api/bot")` 会抛 Failed to fetch，探针以前立刻报错，现在当作「还没好」继续等到期限。

### 第 14 轮没成的几次（原样留着）

| 运行 | home | 现象 | 对应的改动 |
|---|---|---|---|
| rerun2（00:03） | 被中止过几次的 | L1 到 L4 OK，L5 两条 FAIL：侧栏 37 秒从「On it…」变成「Looking through files…」，第 2 段提前结束；worker 还排着别的活，文件没落盘 | 第 3、4 条 |
| rerun3（00:15） | 干净的 | L0 FAIL「worker 现在不是空闲的」——新加的前置检查用正则猜字，「Worker」里含「Work」被当成在干活 | 第 4 条（不再用正则） |
| rerun4（00:33） | 干净的 | 我改成「和派活前读到的基线比」，基线是「? Worker Waiting for your answer 1m」，计时文字会走，L1 被误触发；L5 一条 FAIL | 第 4 条（改看 ds-bot 自己的标记） |
| rerun5（00:55） | 干净的 | PASS，两行说明文字是空的（`jget` 少传一个参数） | 笔误已修 |

### 顺带记下的 DS-Bot 行为

Chief 新建的 worker 在开场那一轮会向用户提一个问题（`ask_user`，带选项）。没人回答时侧栏一直显示「Waiting for your answer Nm」和问号角标，它照常接活。已记进已知缺陷清单第二节（K-039）。

### 这一轮新添的没做的

- 只在英文界面下验过第 4 条。
- 判据仍然只看 worker 等后台任务的这一段；Chief 的页面上没有「正在等谁」的常驻标记（上游设计如此）。
