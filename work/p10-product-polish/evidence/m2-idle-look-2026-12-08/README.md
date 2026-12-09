# m2-idle-look · Bot 等后台任务时，界面上像不像卡住

2026-12-08，第 12 轮。复核 PLAN 附录 B 里第 10 轮顺带发现的一条：Bot 在等后台任务（`job_output wait`）时，状态接口的 `activity` 显示空闲——界面上这时候看着像不像卡住。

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

基线：DS-Bot 0.4.7（AppImage sha256 9b6162a6…cef0，解包目录 `/tmp/bot-demo-047/squashfs-root`），内嵌 DSH 0.2.2-rc.5，仓库构建的 SuperAgent 插件（安装记录 0.4.7 / verified），Ubuntu 24.04.5 x64，Xvfb 1320×860。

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
| `SHA256SUMS` | 本目录全部文件的校验和 |

## 复现

```sh
cd /home/lingxufeng/bot
S=work/p10-product-polish/evidence/m2-idle-look-2026-12-08
# 试验目录里要有 0.4.7 的 squashfs-root；home 要是 fresh-boot.sh 跑完的（已装插件、已有 Chief 和 worker）
env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR -u ELECTRON_RUN_AS_NODE \
  bash `S/scripts/idle-look-check.sh /tmp/dsbot-trial /tmp/dsbot-trial/home-fresh :96 9444 /tmp/idle-look-shots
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
