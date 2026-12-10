# 等 DS-Bot 团队窗口时只认真正的团队窗口页（K-053，第 29 轮）

- 基座：DS-Bot 0.4.7（AppImage 解开的 squashfs-root，试验目录 /tmp/dsbot-trial）；Ubuntu 24.04.5 LTS、Xvfb；仓库 main=99aed254 加第 29 轮的改动（提交号见 work/LOG.md 第 29 轮）。
- 复跑人：主 agent 本人（模型 GLM），没有任何一项经过独立复核。

## 一句话结论

起图形界面的四份 `gui-up.sh`（三份实体，空闲观感那份是软链）和干净安装实走的 `ac1-lib.sh`，等窗口时都只认「类型是 page、地址以 `http://127.0.0.1` 开头」的那一项；写法收成一个函数 `scripts/lib/wait-window.sh`，找不到它就明确报错，不退回旧写法。改完后崩溃恢复、空闲观感、界面三处核对、干净安装实走四份判据在 0.4.7 上各跑一遍，都是 `RESULT: PASS`。

## 为什么要改

DS-Bot 启动时先出启动窗口（`file://` 的壳），团队窗口页（`http://127.0.0.1:<端口>/`）两秒多以后才出现。旧写法 `grep '127.0.0.1'` 在启动窗口一出现就成立（列表里每一项的调试地址本来就带 127.0.0.1），探针可能连到错的页上（K-053，第 26 轮查出）。这次实测（`runs/startup-timing.txt`，启动后每 0.2 秒读一次调试口的列表）：

| 启动后 | 调试口上的 page 数 | 其中团队窗口页 |
|---|---|---|
| 0.62 秒 | 1（壳窗口） | 0 |
| 0.82 秒 | 2（第二个还没有地址） | 0 |
| 2.83 秒 | 2 | 1 |
| 4.24 秒 | 1（壳窗口已关） | 1 |

旧写法第 0.62 秒就放行，比团队窗口页出现早 2.21 秒。

## 改了什么

- 新增 `scripts/lib/wait-window.sh`（本目录 `scripts/wait-window.sh` 是入库时的副本）：`window_page_ready <端口>` 只读一次（0 = 团队窗口页在，1 = 不在，2 = 调试口没应答）；`wait_window <端口> [最多秒] [间隔秒]` 轮询到它出现。
- 改用它：`m3-crash-recovery-2026-12-08/scripts/gui-up.sh`（长版；`m2-idle-look` 的 `gui-up.sh` 是它的软链）、`m2-ui-footprint-2026-12-08/scripts/gui-up.sh` 与 `m3-fault-injection-2026-12-08/scripts/gui-up.sh`（短版）、`m1-clean-install-2026-12-09/scripts/ac1-lib.sh`。
- 短版两份不带网关 key 时直接退出 3 并写明原因，不再起一个 Chief 没有模型的界面。
- `ac1-lib.sh` 另修两处：`REPO` 没定义（现在取 `HIVEBOT_REPO`，没设时取脚本所在的仓库）；注释写明等窗口函数取哪一份仓库里的。
- 测试 `scripts/tests/wait_window_test.py` 7 条：函数行为 6 条（只有启动窗口不算、旁边有团队窗口页就算、别的页不算、调试口没应答报 2、只剩启动窗口时到时限放弃、团队窗口页一出现就返回），加 1 条静态检查（上面五个文件必须用 `wait_window`，不许再出现宽条件，也不许拿固定 sleep 顶替等窗口）。`ac1-walk.sh` 里判「直接启动 AppImage 出没出壳窗口」的那一段是有意的宽条件（它要判的是 FUSE 在不在，不连探针），测试放行。

## 读数（都在 0.4.7 上；时刻取自各记录文件）

| 判据 | 结果 | 时刻 | 记录 |
|---|---|---|---|
| `python3 -m pytest -q scripts/tests` | 209 passed | — | work/LOG.md 第 29 轮 |
| 崩溃恢复 `crash-recovery-check.sh` | C1 到 C8 全 OK，`RESULT: PASS` | 没记起止时刻（在 20:39 之后、20:45 之前） | `runs/crash-recovery.txt` |
| 空闲观感 `idle-look-check.sh` | L1 到 L5 OK，`RESULT: PASS`，rc=0 | 20:45:24 到 20:46:20 | `runs/idle-look.txt` |
| 长版、短版 `gui-up.sh` 直接起界面 | rc=0，4.4 秒 / 5.1 秒；结束后 app=0 engines=0 | 20:38:53、20:39:05 | `runs/guiup.txt` |
| 干净安装实走 `ac1-walk.sh`（模拟机里 git clone GitHub main 当被测仓库；仪器 = 本仓库） | `RESULT: PASS`；clone 61.64 秒，首启加安装 30.15 秒，出开场 7.128 秒，合计 145.7 秒 | 20:49:37 到 20:52:07 | `runs/clean-install-walk.txt` |
| 界面三处核对 `gui-footprint-check.sh`（修好第 3 项之后） | R1、R2、R3 OK，`RESULT: PASS`，rc=0 | 21:15:08 到 21:16:01 | `runs/ui-footprint.txt`、`shots/03-bot-preset-dropdown.png` |
| 反例：装回第 7 轮修复之前的插件构建（546febf9） | R1、R2、R3 都 FAIL（预设页多出插件的预设、插件行是旧描述、Bot 的预设下拉里多出「dsh-superagent 执行器」「dsh-superagent 主 Session」），`RESULT: FAIL`，rc=1 | 21:25:19 到 21:26:10 | `runs/ui-footprint-old-plugin.txt`、`shots/03-bot-preset-dropdown-old-plugin.png` |
| 反例第一遍（没建成成员 Bot 就跑，拿 TEAM_TOOLS 当成员 Bot） | R1、R2 FAIL；R3 报「找不到成员 Bot（前提不成立）」，rc=1 | 21:17:50 到 21:18:38 | `runs/ui-footprint-old-plugin-first-try.txt` |

## 中间出过的错

- 等窗口函数第一版把 curl 命令写成字符串，又用 `"${cmd[@]}"` 调用：整串被当成一个命令名，团队窗口页明明在却一直等不到。改成数组。
- `ac1-lib.sh` 第一版留了回退分支（找不到库就用旧写法），被同一轮写的静态检查拦下。去掉，改为明确报错。
- 界面三处核对的第 3 项（Bot 详情的预设下拉）这一轮复跑时 FAIL。旧写法按文字精确点名为「File & shell」的按钮；这个 home 里的成员 Bot 干过活，侧栏有一行同名会话，点到的是它——回到聊天页，那里没有 Agent preset 下拉。第 7 轮那次是过的（那次的记录里选项列表非空）。现在只在设置窗的 Team 页里找那一行（名字和模型两行，取后面那个），并等到标题真是 Team 再找。
- 改这一项时自己把坐标写成了「x,y」（探针的 `xy` 要「x y」），一度说成是早就有的旧毛病。查提交历史：这份脚本从第 7 轮起只被一个提交动过，旧版写的就是「x y」；证据目录里也没有第 8 到 28 轮复跑这一项的记录。更正记在 work/LOG.md 第 29 轮和 AI 幻觉日志 H-76。
- 反例第一遍以为全新的 home 里自带 TEAM_TOOLS：没选过模型的全新 home 里 Team 页只有 Chief 一个，判据诚实地说前提不成立。建成成员 Bot 后重跑，才是真反例。

## 没做的

- 只在 0.4.7、Ubuntu、Xvfb 上跑过。Windows 真机没有（那边由 install.ps1 起，不用这些脚本）。
- 各份判据里的页面探针（mp-hands.mjs 等）本来就是按地址挑团队窗口页的，没有改；`fresh-boot.sh` 等不起图形界面的判据不涉及。

## 文件

- `scripts/wait-window.sh`：`scripts/lib/wait-window.sh` 的副本。
- `runs/startup-timing.txt`、`guiup.txt`、`crash-recovery.txt`、`idle-look.txt`、`clean-install-walk.txt`、`ui-footprint.txt`、`ui-footprint-old-plugin.txt`、`ui-footprint-old-plugin-first-try.txt`：各次运行的输出（只留结论行和时刻，长行没改）。
- `shots/03-bot-preset-dropdown.png`（现在的插件：下拉里只有 5 个内置预设）、`shots/03-bot-preset-dropdown-old-plugin.png`（修复之前的插件：多两项）。两张都是 1319×859，亲眼打开核对过。

## 复现

```bash
python3 -m pytest -q scripts/tests/wait_window_test.py
E=work/p10-product-polish/evidence
HIVEBOT_REPO=$PWD DSH_LITELLM_API_KEY=<网关 key> bash $E/m3-crash-recovery-2026-12-08/scripts/gui-up.sh <试验目录> <隔离 home> :92 9444 /tmp/gui.log
HIVEBOT_REPO=$PWD DSH_LITELLM_API_KEY=<网关 key> bash $E/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh <试验目录> <隔离 home> :96 9445 /tmp/shots
HIVEBOT_REPO=$PWD DSH_LITELLM_API_KEY=<网关 key> bash $E/m2-idle-look-2026-12-08/scripts/idle-look-check.sh <试验目录> <隔离 home> :96 9445 /tmp/shots
DSH_LITELLM_API_KEY=<网关 key> bash $E/m1-clean-install-2026-12-09/scripts/ac1-walk.sh <运行目录> <DS-Bot 0.4.7 的 AppImage>
HIVEBOT_REPO=$PWD DSH_LITELLM_API_KEY=<网关 key> bash $E/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh <试验目录> <有一个成员 Bot 的隔离 home> /tmp/shots 'File & shell'
```

## 来源

- K-053：`docs/product/KNOWN-ISSUES.md`；第 26 轮的评估 `work/p10-product-polish/evidence/m12-fault-injection-verdict-2026-12-09/README.md`。
- 启动时序：上面的采样。探针按地址挑团队窗口页的写法见 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/mp-hands.mjs`。
