# 崩溃恢复实测（AC-5：引擎崩溃后能恢复）

2026-12-08，第 8 轮。基座 DS-Bot 0.4.7（Linux x64，Xvfb 里的图形界面）；插件是仓库构建，本轮没有改插件源码。

## 结论

1. **引擎被杀后不会自己重启。** 启动窗口马上给出失败页：「The local engine stopped — The local engine stopped unexpectedly while running. Try again; if it still fails, copy the details and report it.」，按钮 Try again / Copy details / Save log… / Details（Details 是主进程日志原文）。
2. **点 Try again 就回来了。** 引擎 1.9 秒重新起来，1.2 秒后团队窗口回来。Chief、Bot、对话、之前写好的文件都在，没有丢数据。
3. **干到一半的委派不会自己续跑。** 它变成一张「#Wn Paused delegation from Chief to <worker> — Paused for your decision」卡片（state 里 `work.paused`：reason `interrupted_tools`、kind `needs_verification`），左上角收件图标有数字角标；观察 95 秒不动。
4. **点 Continue 才接着做。** worker 重新做一遍并汇报：手工那次 16 秒后结果文件落盘（它判断 sleep 的时间早已过去，没有重跑）；判据脚本那次 76 秒（它把 sleep 重跑了一遍）。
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
| C7 | `health-check.sh`（桌面模式）就绪 | OK |
| C8 | `/new-part` 忙时被拒、空闲可用 | WARN + OK（见下） |
| 收尾 | 应用退出后引擎 0、没有 state.lock | OK |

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

本轮的崩溃恢复判据不受影响：那是图形界面脚本，界面和引擎用的是 0.4.7 的 AppRun；被测的 home 是 fresh-boot 在 0.3.8 上建好再装的，交给 0.4.7 的界面跑。本轮没有改插件和安装器代码。0.4.7 上完整的 fresh-boot 见第 10 轮（main=037bcece）和第 11 轮（main=e6fb0872）。`fresh-boot.sh` 现在遇到非基线版本直接判失败。
