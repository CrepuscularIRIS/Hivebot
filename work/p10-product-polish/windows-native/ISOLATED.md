# 给每个成员一块独立屏幕

默认使用已有的 WSL2 发行版 Ubuntu-24.04。若使用其他名称，先在 Windows 命令提示符中运行 `wsl -l -v`，确认版本为 2、默认用户为普通用户、依赖齐全。切到解压目录，用同一个窗口执行以下命令，将示例名称换成实际名称。只影响该窗口启动的应用。变更前先退出托盘，不会迁移旧发行版里的数据。

```bat
set "HIVEBOT_DESK_DISTRO=Offline Guest"
Hivebot-Native.cmd
```

先按 **V** 核对两位成员，再按 **S**。来宾内用 Ctrl+B 打开浏览器，Ctrl+L 定位工作区地址，Ctrl+N 切到笔记，Ctrl+S 保存。不要在终端中使用这组操作。用 `set "HIVEBOT_DESK_DISTRO="` 可恢复默认。

[回到 Windows 安装](START-HERE.md#computer-use) · [验收记录](GOAL.md) · [原生操控验证](calls/full-kit.txt)

| 想做什么 | Windows 入口 | 涉及的环境 |
|---|---|---|
| 操作 Windows 上的记事本等应用 | I → D → 可选 C → S → 电脑 → 选择成员 → 进入电脑 → 操控权限 | 默认原生模式，不需要 WSL |
| 两个成员同时用各自的键鼠、终端和工作文件 | I → 准备 Ubuntu → V → S → 电脑 → 成员 → 进入电脑 → 独立桌面 | Windows 原生 Hivebot 加 WSL2 离线 Linux 桌面 |
| 用 Windows 上的原版团队 | T 绑定原有团队后再按 S | 绑定不修改原版 DS Bot 快捷方式 |

## 1　只在需要并行桌面时准备 WSL2

先运行新版 **Hivebot-Native.cmd → I**，已有新版构建可跳过。普通 PowerShell 运行 `wsl --list --verbose`。确认 **Ubuntu-24.04** 在列表中且 VERSION 列为 2。没有该发行版时，可查[微软安装文档](https://learn.microsoft.com/en-us/windows/wsl/install)和[发行版命令](https://learn.microsoft.com/en-us/windows/wsl/basic-commands)。新增发行版可能需要管理员权限与重启。此功能不自动安装或改动现有发行版。

打开 Ubuntu-24.04，使用普通用户，主目录应为 `/home/用户名`。在 Ubuntu 内安装来宾依赖。只有安装系统包时需要 sudo。

```sh
sudo apt update
sudo apt install bubblewrap xvfb xauth xdotool dbus-daemon python3-pil python3-tk python3-gi gir1.2-gtk-3.0 gir1.2-vte-2.91 gir1.2-webkit2-4.1 fonts-noto-cjk
```

回 Windows 双击 **Hivebot-Native.cmd**，按 **V**。它通过 WSL2 启动两块临时桌面，以模拟请求检查交叉审批被拒、各自审批通过。看到 `PASS independent desktop approvals` 后，每块桌面再对各自的随机标记执行复制、粘贴与保存。旧构建只测剪贴板与保存，若看到 Legacy 提示，请用 I 重新构建。只有两个文件都与各自预期一致才报告 `PASS two offline desktops`。测试不读取真实团队，不需要模型。临时目录在正常结束后删除。

若 V 失败，核对发行版名、默认账号、依赖和环境是否支持 bubblewrap。企业策略禁止时保留策略，可继续使用 Windows 原生 CU。C 只验证 Windows 驱动，V 只验证来宾运行条件。两者都不代表模型已获授权。

## 2　演示私有和共享

1. 按 S 进入团队。选一个成员，点「进入电脑 → 独立桌面」。默认选择私有，点「启动桌面」。启动成功后，此成员在 Windows 各会话的临时应用授权会清除，关掉独立桌面后也不会自动恢复。其他成员、已保存的长期授权不变。先不开启电脑操控，自己点「接管」，单击 Notes 文本区，在下方输入 `Member A`，点「输入」，再点来宾内的 Save。交还后点右上角关闭查看。
2. 对另一个成员保存 `Member B`。回到 A，文件仍是 `Member A`。每个成员独享屏幕、剪贴板和浏览器工作目录。终端从 `/work` 启动。Browser 仅浏览离线工作文件。来宾不挂载 Windows 磁盘，也不导入已有浏览器登录信息。
3. 要切换范围，先保存并**停止桌面**。分别启动两个成员的桌面，选择同一个本地团队群。现在 `/work` 共享。A 保存一段文字，B 点击 Reload 即可读到。若两边同时编辑 Notes，较早加载旧内容的一方会看到冲突提示。先复制自己的未保存文字，再重新加载。终端直接改文件不受 Notes 的冲突检查保护。
4. 从团队模式切回私有，原来两份笔记仍在。群内移除成员后，该成员的群桌面在下次操作或后台检查时停止。撤销不会删除群文件或已读出的内容。不要把个人秘密写进共享目录。

## 3　让 Bot 参与

在专用测试账户核对原生操控权限，选择支持图片及工具的模型，确认总开关就绪，测试成员选择后台权限。**进入独立桌面后，该成员的原生 CU 请求会被拦截。** 要操作 Windows 应用，先停止该成员的独立桌面。这里的范围只约束电脑操控工具，DS Bot 原有的命令行和文件能力仍按原版权限运行。

私有桌面在该成员私聊中提出请求。共享桌面在所选群聊中指派给该成员。

> 请只用 hive_desktop 获取一次画面，等我批准，描述 Notes 中的内容。不要改文件，不使用宿主机工具。

回「进入电脑 → 审批桌面请求」核对目标和操作。截图获批后会写入本次会话附件并传给模型，输入需要另外批准。每次输入后都需要重新观察。拒绝、关闭电脑操控或接管后，请核对请求失效。手动接管约 60 秒没有操作会自动交还。过期审批不会自动执行。其他成员的独立桌面互不占用。

![审批发送桌面截图](activity/desk-ask.png)

### 双成员审批

1. 分别为两位成员启动私有桌面，在两边的私聊各发一次上面的截图请求。在聊天、动态或电脑侧栏看「桌面审批」。每个请求有 60 秒处理时间。列表显示成员、私有或群名、截图或输入、剩余秒数。列表不读取画面和拟输入文字。
2. 点一条查看该成员的本机快照。按 Esc 关闭会保留请求。批准截图时才重新取图交给模型。输入会单独询问，先逐字核对文字、按键或点击位置。点「拒绝」结束这一条。下一条要重新打开，不会沿用上一条决定。
3. 在获准观察后，让两个成员分别请求在 Notes 输入不同标记。接管 A 的独立桌面，A 的待审批请求随即失效。仅批准 B 的输入，查看两边 Notes。分别手动点 Save，确认只有 B 的笔记发生相应变化。不要在演示中使用私人数据。

[并行请求](activity/parallel-requests.png) · [查看输入](activity/parallel-review.png) · [回放结果](activity/parallel.txt) · [双会话脚本](../../../integrations/windows-native/desk_parallel_smoke.py)

测试使用两块真实 Linux 来宾桌面和两个实际 DSH 会话，模型由回环服务按脚本答复。启动、私聊派工、查看和批准通过界面操作，故意交叉提交、接管和保存使用本机宿主接口。验证用的 V 命令单独在无模型环境运行。可在隔离构建的 Linux 测试目录复验。

```bash
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/desk_parallel_smoke.py /tmp/desk-shots /path/to/desktop/dsbot
```

## 4　停止、回退和限制

关闭查看窗口会交还手动控制。需要结束进程时按「停止桌面 → 确认停止」。同时最多 4 个桌面，后台闲置 10 分钟后回收。保存的文件位于该 Ubuntu 用户的 `~/.hivebot-desks/`，按团队实例、使用范围和成员分开。R 仅退回程序构建，不清除文件。删除发行版会丢失其中的数据。

当前实测为 Ubuntu 24.04.5 上的真实桌面进程、临时 Electron 与本地模型替身。Windows Server CI 检查原生模式和独立桌面入口。Windows 11 → WSL2 的跨系统启动、真实服务商、在线浏览器登录共享仍待验证。本功能不创建额外的 Windows 登录会话。

### 托管复验

[9537ceefa 日志摘录](activity/parallel-ci.txt) · [Ubuntu 双来宾检查](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52422989197/job/162163349499) · [Windows Native](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52422989255/job/162163348996)

两端解压同一个 Native ZIP。Ubuntu 直接运行 V 的来宾脚本，分别核对审批、剪贴板和保存。Windows Server 2025 构建与安装用时 18 分 41 秒，实际 Win32 测试窗口收到两次应用内获批点击。Windows 作业没有运行 WSL2。
