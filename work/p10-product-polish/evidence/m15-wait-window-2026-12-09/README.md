# 等 DS-Bot 团队窗口时只认真正的团队窗口页（K-053，第 29 轮；独立审查后返修）

- 基座：DS-Bot 0.4.7（AppImage 解开的 squashfs-root，试验目录 /tmp/dsbot-trial；故障注入用 /tmp/bot-demo-047/fi/home-fresh）；Ubuntu 24.04.5 LTS、Xvfb；仓库 main=4041309d 加本分支的返修（提交号见 work/LOG.md 第 29 轮）。
- 复跑人：主 agent（模型 GLM）。独立审查：只读子代理（默认路由，没有指定模型）审 PR #58，中 3、低 9；整改复查和验收在合并前派出（用哪条路由见 work/LOG.md 第 29 轮）。本页读数都出自返修后从本分支实走。

## 一句话结论

起图形界面的四份 `gui-up.sh`（三份实体，空闲观感那份是软链）和干净安装实走、演示脚本，等窗口时都只认「类型是 page、主机是 127.0.0.1」的那一页，写法收成 `scripts/lib/wait-window.sh`，找不到它就退出 2；启动器等不到窗口时退出 4，并把调试口上实际有的页打出来、把自己起的应用关掉（实走见下）。改完后七份判据从本分支实走全部通过；独立审查指出的 12 条都已处理。

## 为什么要改

DS-Bot 启动时先出启动窗口（`file://` 的壳），团队窗口页（`http://127.0.0.1:<端口>/`）两秒多以后才出现。旧写法 `grep '127.0.0.1'` 在启动窗口一出现就成立（列表里每一项的调试地址本来就带 127.0.0.1），探针可能连到错的页上（K-053，第 26 轮查出）。返修后的采样（`runs/startup-timing.txt`，启动后每 0.2 秒读一次调试口）：

| 启动后 | 调试口上的 page 数 | 其中团队窗口页 |
|---|---|---|
| 0.29 秒 | 1（壳窗口） | 0 |
| 0.59 秒 | 2（第二个还没有地址） | 0 |
| 2.56 秒 | 2 | 1 |
| 3.79 秒 | 1（壳窗口已关） | 1 |

旧写法第 0.29 秒就放行，比团队窗口页出现早 2.27 秒。上一次测量（第一版证据，采样脚本当时没入库）是 0.62 / 0.82 / 2.83 / 4.24 秒，早 2.21 秒；两次的形状一致，数字有零点几秒的抖动。

## 改了什么

### 第一轮（PR #58，已合并）

- 新增 `scripts/lib/wait-window.sh`：`window_page_ready <端口>` 只读一次；`wait_window <端口> [最多秒] [间隔秒]` 轮询到团队窗口页出现。
- 四份 `gui-up.sh`、`ac1-lib.sh` 改用它；短版不带网关 key 时退出 3。
- 测试 `scripts/tests/wait_window_test.py` 7 条。

### 独立审查之后（本分支）

| 审查意见 | 改法 |
|---|---|
| 1（中）找不到库照样起应用，再误报「60 秒内没等到」；ac1-walk 一秒没等 | 启动器 `. …wait-window.sh \|\| { 报错; exit 2; }`；ac1-walk 改 `wait_any_page 8`（有意的宽条件：判 AppImage 到底起没起）|
| 2（中）`REPO` 写死开发机主工作区 | 取 `HIVEBOT_REPO`，没设时取脚本所在的检出 |
| 3（中）新退出码 4 没人接 | 空闲观感先挂收尾、失败带出启动器输出；界面核对把启动器 stderr 存 `gui-up.err`；故障注入的 launch() 看子壳退出码并顺手关掉转发；头注释写明退出码 |
| 4、5（低）时限只数 sleep；limit/step 不校验 | 按墙钟计时；两个参数不是合法数字就返回 2 |
| 6（低）非 JSON、非字典列表打 Traceback；前缀匹配放行仿冒主机 | 明确返回 2；团队窗口页用 `http://127\.0\.0\.1(?::[0-9]*)?/` 整段匹配 |
| 7（低）`WAIT_WINDOW_CURL` 只能是单个命令名，文档却写「数组写法」 | 必须是可执行文件的路径，否则返回 2 |
| 8（低）头注释与夹具写 data:/about:blank | 改成 file:/// 启动窗口 |
| 9（低）测试盲区：按拼写检查、看不到被 source 的文件、demo-run.sh 没改、假 curl 不看参数、真实 curl 没测 | 测试重写为 39 条：假 curl 记下请求的地址并断言；仿冒主机；非清单应答；墙钟；稍后出现；调试口晚开；坏参数；真实 curl（进程内起 HTTP 服务）；四份启动器和 ac1-walk 缺库退出 2；静态检查覆盖 demo-run.sh（每次 launch 后两行内要等窗口）|
| 10、11（低）R3 的死赋值、页面出错被当成找不到、名字没转义、前提没写全 | R3 重写：先确认 Team 页打开了；三处求值先判探针退出码；名字按 JSON 字面量带入；头注释写明 1320×860 与 x 300–720 |
| 12（低）本页读数与记录不符、K-053 说法不准 | 本页重写；KNOWN-ISSUES 的 K-053 行改正 |

返修中自己又查出、一并改掉的：

- 数应用进程的写法 `pgrep -f '[s]quashfs-root/dsbot'` 会把命令行里带着这几个字的别的进程算进去（这次是采样命令自己）：故障注入判「已经有一个 DS-Bot 在跑」而秒退。三处都改成看命令行开头（`^/[^ ]*/squashfs-root/dsbot( \|$)`，与 crash-recovery 一致）；运行中实测主进程的命令行确实以路径开头。
- 旧版故障注入脚本起不来界面时直接退出，转发（gateway-proxy.mjs）留在端口上（这次留在 4019）。现在 launch() 失败时先 `proxy_stop` 再退出 4。
- 旧版故障注入脚本靠 `DSBOT_KEYFILE` 传错的 key，环境里已有 key 时会被盖住；现在读出文件里的 key、经环境变量交给启动器（环境变量优先，和 scripts/fault-injection.sh 一致）。
- 界面核对的探针 `ui-probe.mjs` 没有时限：页面被挂起时截图命令卡了 9 分钟（23:02 到 23:12）。现在每条命令默认 20 秒（`UI_PROBE_TIMEOUT_MS` 可改），超时退出 3；连不上调试口时一句话说明并退出 3；截图没存下来时判据判 FAIL。
- 启动时序采样：清单压成一行再入库；输出里不带调试地址（带 token 的地址不进证据）；没量到团队窗口页时退出 2。

## 读数（返修后，从本分支实走；都在 0.4.7 上；时刻取自各记录文件）

| 判据 | 结果 | 起止时刻 | 记录 |
|---|---|---|---|
| 启动时序采样 `startup-timing.sh` | 第一个 page 0.29 秒，团队窗口页 2.56 秒，相差 2.27 秒，rc=0 | 23:17:22 到 23:17:30 | `runs/startup-timing.txt` |
| 退出码 4 实走（`WAIT_WINDOW_CURL` 指成只答启动窗口的假 curl） | rc=4，stderr 列出 `page \| Chief — DS Bot \| http://127.0.0.1:43463/`，app-after=0 engines-after=0 lock=0 | 22:38:29 到 22:39:32 | `runs/exit-code-4.txt` |
| 故障注入 `fault-injection-check.sh`（不带 F3） | 11 项 OK，`RESULT: PASS`，rc=0；网关停 16.1 秒出现「Could not reach the model service.」，恢复后 Retry 9 秒回 PONG；错误 key 1.0 秒出卡片，换回后 Retry 3 秒回 PONG | 22:59:55 到 23:01:51 | `runs/fault-injection.txt`、`shots/fi-01-gateway-down.png`、`fi-02-gateway-back-retry.png`、`fi-03-wrong-key.png` |
| 空闲观感 `idle-look-check.sh` | L1 到 L5 OK，`RESULT: PASS`，rc=0 | 23:14:56 到 23:16:26 | `runs/idle-look.txt` |
| 界面三处核对 `gui-footprint-check.sh` | R1、R2、R3 OK，`RESULT: PASS`，rc=0 | 23:18:48 到 23:19:40 | `runs/ui-footprint.txt`、`shots/03-bot-preset-dropdown.png` |
| 崩溃恢复 `crash-recovery-check.sh` | C1 到 C8 全 OK，`RESULT: PASS`，rc=0 | 22:42:08 到 22:44:37 | `runs/crash-recovery.txt` |
| 干净安装实走 `ac1-walk.sh`（模拟机里 git clone 被测仓库；仪器 = 本仓库） | `RESULT: PASS`，rc=0；clone 66.71 秒，安装 30.01 秒（含构建插件），首启到团队窗口页 3.260 秒，点了模型后 10.20 秒出开场，合计 151.9 秒 | 22:44:39 到 22:47:12 | `runs/clean-install-walk.txt` |
| 演示脚本 `scripts/demo/demo-run.sh`（1 遍） | 18 项 OK，`RESULT: PASS on DS-Bot 0.4.7 × 1`，rc=0；主路径 57.29 秒 | 22:47:12 到 22:50:45 | `runs/demo.txt`、`shots/demo-result-1.png`、`demo-after-uninstall-1.png` |
| `python3 -m pytest -q scripts/tests` | 见 work/LOG.md 第 29 轮（清单重新生成之后的那一次） | — | — |

反例（第一轮做的，返修没有重做）：装回第 7 轮修复之前的插件构建（546febf9），R1、R2、R3 都 FAIL，rc=1；记录 `runs/ui-footprint-old-plugin.txt`、截图 `shots/03-bot-preset-dropdown-old-plugin.png`。

## 中间出过的错

### 第一轮

- 等窗口函数第一版把 curl 命令写成字符串，整串被当成一个命令名，团队窗口页在却一直等不到。改成直接调用 curl。
- `ac1-lib.sh` 第一版留了回退分支（找不到库就用旧写法），被同一轮写的静态检查拦下。去掉，改为明确报错。
- 界面三处核对的第 3 项复跑时 FAIL：按文字精确点名为「File & shell」的按钮，点到的是侧栏的同名会话行。现在只在设置窗的 Team 页里找那一行。
- 改这一项时自己把坐标写成了「x,y」（探针的 `xy` 要「x y」），一度说成是早就有的旧毛病。查提交历史：旧版写的就是「x y」。更正记在 work/LOG.md 第 29 轮和 AI 幻觉日志 H-76。
- 反例第一遍以为全新的 home 里自带 TEAM_TOOLS；没选过模型的全新 home 里 Team 页只有 Chief。建成成员 Bot 后重跑，才是真反例。

### 返修这一轮（都发生在 22:38 到 23:19 之间）

- 把 key 的来源改成「指定文件优先」，故障注入秒退（退出码 3）。改回环境变量优先，并改 launch() 经环境变量传 key。
- 采样命令自己的命令行里带着 `squashfs-root/dsbot` 这几个字，旧版故障注入的「已经在跑」检查把它当成一个在跑的 DS-Bot。改成看命令行开头。
- 第一次重跑故障注入时转发已经留在 4019 端口上（上一次秒退时留下的）；先 reap 掉，再给脚本补上失败时关转发。
- 启动时序采样第一版：清单是多行 JSON，按行读样本时每一行都被当成一个样本，汇总页全是 0；输出里还带着调试地址（含 token）。压成一行、去掉地址后重跑才得到 23:17 的读数。
- 没带 key 重跑采样，退出 3（启动器的保护起作用了）；带上 key 才跑成。
- 两次重跑撞在一起：我的采样脚本和故障注入同时在 home-fresh 上起界面，结果两次都等不到团队窗口页（退出 4 和 ABORTED）。分开、按顺序重跑后通过。判据在同一个 home 上不能并行——这是脚本用法上的事实，写进各脚本的用法行。
- 界面核对的探针卡在截图上 9 分钟：页面被挂起时 `Page.captureScreenshot` 一直不回。给探针加上时限，并让「截图没存下来」判 FAIL。
- 给探针加时限的第一版把 `evaluate` 写成了 `within(...)` 的返回值（不是函数），所有页面命令都报 `TypeError: evaluate is not a function`，那一遍 R1、R2、R3 全 FAIL。改成 `async expression => within(...)` 后重跑通过。
- 跑界面核对时把截图目录指到了证据目录自己（第三個参数省略时的默认值是试验目录下的 ui-footprint-shots，我写成了证据目录），入库的 01-agent-presets.png 被覆盖、多出一个 gui-up.err。已 `git checkout` 还原并删掉多余的文件。

## 没做的

- 只在 0.4.7、Ubuntu、Xvfb 上跑过。Windows 真机没有（那边由 install.ps1 起，不用这些脚本）。
- 带断网（F3）的故障注入这次没有重跑（上一轮跑过，约 8 分钟）。
- `fresh-boot.sh` 等不起图形界面的判据不涉及；各份判据里的页面探针（mp-hands.mjs、crash-probe.mjs、fault-probe.mjs）按地址挑团队窗口页的写法没有改。`ui-probe.mjs` 的页选择规则没改（先按地址挑，挑不到就用第一个 page），只加了时限。

## 文件

- `scripts/wait-window.sh`：`scripts/lib/wait-window.sh` 的副本（返修后的版本）。`scripts/startup-timing.sh`：启动时序采样。
- `runs/startup-timing.txt`（返修后）、`runs/startup-timing-first-measurement.txt`（第一版证据时的测量，采样脚本当时没入库）、`runs/exit-code-4.txt`、`runs/fault-injection.txt`、`runs/idle-look.txt`、`runs/crash-recovery.txt`、`runs/clean-install-walk.txt`、`runs/demo.txt`、`runs/ui-footprint.txt`、`runs/ui-footprint-old-plugin.txt`、`runs/ui-footprint-old-plugin-first-try.txt`。
- `shots/03-bot-preset-dropdown.png`（现在的插件：下拉里只有 5 个内置预设）、`shots/03-bot-preset-dropdown-old-plugin.png`（修复之前的插件：多两项）、`shots/fi-01-gateway-down.png`、`fi-02-gateway-back-retry.png`、`fi-03-wrong-key.png`（故障注入）、`shots/demo-result-1.png`、`demo-after-uninstall-1.png`（演示脚本）。都亲眼打开核对过。

## 复现

前提：DS-Bot 0.4.7 解在 `<试验目录>/squashfs-root`；`<隔离 home>` 是 fresh-boot.sh 建好并装了插件的 home（Chief 已选模型、有一个成员 Bot）。**同一个 home 上一次只能跑一份判据**；显示号和调试口不要和别的判据撞。

```bash
export DSH_LITELLM_API_KEY=<网关 key>     # 启动器优先用它；没设时读 DSBOT_KEYFILE，再没有就读本检出的 app/ui/.env
E=work/p10-product-polish/evidence
python3 -m pytest -q scripts/tests/wait_window_test.py
bash $E/m15-wait-window-2026-12-09/scripts/startup-timing.sh <试验目录> <隔离 home>            # 显示 :96、调试口 9446
HIVEBOT_REPO=$PWD bash $E/m3-crash-recovery-2026-12-08/scripts/gui-up.sh <试验目录> <隔离 home> :92 9444 /tmp/gui.log
HIVEBOT_REPO=$PWD bash $E/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh <试验目录> <隔离 home> :96 9445 /tmp/shots
HIVEBOT_REPO=$PWD bash $E/m2-idle-look-2026-12-08/scripts/idle-look-check.sh <试验目录> <隔离 home> :96 9447 /tmp/shots
HIVEBOT_REPO=$PWD bash $E/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh <试验目录> <隔离 home> /tmp/shots 'File & shell'
bash $E/m1-clean-install-2026-12-09/scripts/ac1-walk.sh <运行目录> <DS-Bot 0.4.7 的 AppImage>
bash scripts/demo/demo-run.sh <运行目录> <DS-Bot 0.4.7 的 AppImage> 1
# 故障注入要一个网关地址指向代理端口的 home（做法见 m3-fault-injection 的 README「复现」）
bash $E/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh <fi 试验目录> <fi home> :96 9445 4103 /tmp/shots
```

退出码（启动器）：0 成功；2 取不到 `scripts/lib/wait-window.sh`（没有起任何东西）；3 读不到网关 key（没有起任何东西）；4 等不到团队窗口页（已把自己起的应用关掉）。

## 来源

- K-053：`docs/product/KNOWN-ISSUES.md`；第 26 轮的评估 `work/p10-product-polish/evidence/m12-fault-injection-verdict-2026-12-09/README.md`。
- 启动时序：上面的采样。探针按地址挑团队窗口页的写法见 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/mp-hands.mjs`。