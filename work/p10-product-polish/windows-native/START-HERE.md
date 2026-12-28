# 将已有 DS Bot 团队接入 Hivebot 原生 Windows 桌面

**本轮预览**　在「电脑」选择成员，点「进入电脑」。可以从右侧预览一个自选窗口，或点「操控权限」检查驱动与授权。预览不会将画面发送给 Bot。选择「语音通话」进入原生语音聊天。请看[验证范围](GOAL.md)。

适用 Windows x64，原生 DS Bot 0.4.15 已配好团队和模型，想保留原来的数据并使用聊天、动态、电脑三栏。也可在空白预览里先看界面。无需 WSL、Ubuntu、Docker 或管理员权限。

[下载原生安装套件](../../../downloads/Hivebot-Windows-Native.zip?raw=1) · [实测与限制](README.md) · [上游 Windows 支持说明](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/README.zh.md)

| 入口 | 适用场景 |
|---|---|
| **Hivebot-Native.cmd** | 本文使用。原生 Windows Electron，DS Bot 0.4.15 自带 DSH 0.2.2-rc.5。沿用 Windows 原生操控权限 |
| [Install-Hivebot.cmd](../windows-local/START-HERE.md) | WSL2 桌面，DSH 0.3.0-rc.5，提供独立 Linux Hive Desk 及 Local 4 的派工增强 |
| 已安装的 DS Bot.exe | 原版桌面和原生功能。原版快捷方式不会变成三栏界面 |

原生包是联网构建套件。Windows Server 2025 上从解压安装到自检用了 **27 分 52 秒**，其中 npm 下载和安装依赖约 26 分钟。这个时间不含准备 Git、Node 和 Python，也不代表新用户能在 30 分钟内完成。演示前请提前构建并预览。

可在 ZIP 所在目录打开 PowerShell，运行 `Get-FileHash .\Hivebot-Windows-Native.zip -Algorithm SHA256`。当前套件 SHA256 为 `59e735c6b9f4e1464e6911094d0c8176b52a13164821ab85b070352ec2cbe84b`。

## 1　先安装并预览

1. 在普通 Windows 终端检查 `git --version`、`node --version`、`npm --version`、`py --version`。需要 Git for Windows、Node.js 24 x64（含 npm）、Python 3.11 或更高版本。没有 py 时可使用 python。缺少工具可从 [Git](https://git-scm.com/downloads/win)、[Node.js](https://nodejs.org/en/download) 和 [Python](https://www.python.org/downloads/windows/) 安装。装好后重新打开终端。
2. 右键 ZIP → 全部解压到短路径，例如 `D:\HiveNative`。已检出对应 Git 分支也可直接使用仓库根目录。不要解压到现有 DS Bot 安装目录或团队目录。
3. 双击 **Hivebot-Native.cmd**，按 **I**。安装器向上游取固定版本源码，按锁文件下载依赖和 Windows 运行时，再在本机编译。需要联网及数 GB 的可用空间。首次构建请等到控制台显示 Ready。套件不含上游二进制文件、模型密钥、聊天记录。
4. 再双击，按 **P**。预览使用独立数据目录。左上角应有 Hivebot，展开侧栏依次点 **聊天 → 动态 → 电脑 → 操控权限**。无模型的新团队可能会显示 Chief 的模型设置提示。验收界面不需要打开电脑操控。
5. 用系统托盘菜单彻底退出。仅关闭窗口可能只是隐藏到托盘。

下图是 Windows 实测的 Computer 页。点击 **Control** 打开[原生权限页](permissions.png)。空白预览的 Computer use 为 Off，接入已有团队后请重新核对开关。

![Windows 原生 Computer 页](local.png)

## 2　接回原有的五模型和 Hive Dev

先完全退出原 DS Bot 和预览版。**将原数据目录和工作目录完整备份到私有位置**。数据目录可能包含凭据，禁止上传、发到聊天或交给验收人员。

1. 重新双击，按 **T**。程序会尝试从 `%APPDATA%\DS Bot\locations.json` 显示原目录。如果显示为空或不是所需团队，以原版「设置」里记录的路径为准。
2. **Data directory** 是包含 `bot\state.json` 和 `profiles\ds-bot` 的目录。例如程序位于 `D:\DS-Bot-0.4.15\DS Bot.exe`，如果数据文件是 `D:\DS-Bot-0.4.15\data\bot\state.json`，就在此填 `D:\DS-Bot-0.4.15\data`。不要选择 exe、resources、.env 或单个 YAML 文件。
3. **Workspace** 填原来的团队工作区。两项可按回车接受提示中的默认值。核对后输入 **USE**。安装器只保存路径到 `%LOCALAPPDATA%\HivebotNative\team.json`。启动后，DS Bot 会在原目录正常读写消息、文件和设置，也会沿用已有授权。不要让两个程序同时打开同一份数据。
4. 保持两个桌面都退出，再按 **D** 核对构建与模型。它只解析 `profiles\ds-bot\cordis.patch.yml`，核对模型 ID、端点和凭据引用名。若用自定义命名，可能显示 CHECK。请在原版设置中核对，无需为了消除提示覆盖现有配置。
5. 按 **S** 启动，确认原来的 **Hive Dev**、成员和模型仍在。预览和团队使用不同的 Electron 配置目录，窗口布局、浏览器登录态可能不同。需要时在应用内重新登录。**P** 随时回到预览。**S** 在没有选过团队时也只打开预览。

| 模型 | 预设线路 | 分工 |
|---|---|---|
| DeepSeek V4.1 Flash | OpenCode Go | 主持、查证与复验 |
| HY 4.1 Flash | OpenCode Go | 看图和电脑操作 |
| Kimi K3.1 Pro | Kimi Coding | 方案与拆解 |
| GLM-5.4 | 智谱直连 | 实现 |
| MiniMax M4 | MiniMax 直连 | 独立顾问 |

这里沿用已有成员和模型绑定。不会自动重建团队、代填密钥、打开端口 17830 或调整计费服务商。MATCH 仅证明本地字段匹配。没有团队的体验者可在预览版按 DS Bot 原生方式手动配置自己的模型。

## 3　排查及回退

- **找不到栏目**　确认使用本套件的 S 或 P，展开侧栏。若看到旧界面，先从托盘完全退出两个版本再重试。D 可核对当前启用的界面文件。
- **安装中断**　核对 GitHub、npm、Node.js 和上游运行时下载是否可达，检查磁盘空间，重试 I。只有候选程序通过构建校验才会切换当前版本。
- **提示锁占用**　从托盘退出程序，等待引擎结束。不要手动删除 state.lock 或同时运行两份团队。
- **看不到独立 Hive Desk**　原生版操作对象是 Windows 本机。原生操控入口由 DS Bot 提供。只在了解范围后对指定成员授权，保留审批，测试后撤销。不需要为此开启全盘权限。
- **回退**　退出应用，按 R 在最近两次成功安装之间切换。首次安装没有上一版时，直接打开原版 DS Bot.exe。回退程序不会撤销新消息。需要还原数据时使用自己的备份。
- **卸载**　退出原生版，先备份想保留的预览内容，确认外部团队不在安装目录内。只移除解压目录以及 `%LOCALAPPDATA%\HivebotNative`。保留原版、原数据目录和工作区。

应用内来电默认关闭。在「电脑」选中成员后开启来电，仅本窗口会话生效。该成员私聊中新的提问卡会响铃，30 秒后超时。拒接保留问题，接听打开 DS Bot 语音面板，均不会代答或授权。不拨电话号码。
