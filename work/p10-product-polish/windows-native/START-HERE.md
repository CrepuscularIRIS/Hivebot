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

可在 ZIP 所在目录打开 PowerShell，运行 `Get-FileHash .\Hivebot-Windows-Native.zip -Algorithm SHA256`。当前套件 SHA256 为 `3fb28b00b0aaf6c6d4741ec9e999bc28b5db9a4ecab718126a522391fa21dc13`。

## 1　先安装并预览

1. 在普通 Windows 终端检查 `git --version`、`node --version`、`npm --version`、`py --version`。需要 Git for Windows、Node.js 24 x64（含 npm）、Python 3.11 或更高版本。没有 py 时可使用 python。缺少工具可从 [Git](https://git-scm.com/downloads/win)、[Node.js](https://nodejs.org/en/download) 和 [Python](https://www.python.org/downloads/windows/) 安装。装好后重新打开终端。
2. 右键 ZIP → 全部解压到短路径，例如 `D:\HiveNative`。已检出对应 Git 分支也可直接使用仓库根目录。不要解压到现有 DS Bot 安装目录或团队目录。
3. 双击 **Hivebot-Native.cmd**，按 **I**。安装器向上游取固定版本源码，按锁文件下载依赖和 Windows 运行时，再在本机编译。需要联网及数 GB 的可用空间。首次构建请等到控制台显示 Ready。套件不含上游二进制文件、模型密钥、聊天记录。
4. 再双击，按 **P**。预览使用独立数据目录。左上角应有 Hivebot，展开侧栏依次点 **聊天 → 动态 → 电脑 → 操控权限**。无模型的新团队可能会显示 Chief 的模型设置提示。验收界面不需要打开电脑操控。
5. 用系统托盘菜单彻底退出。仅关闭窗口可能只是隐藏到托盘。

下图是 Windows 实测的 Computer 页。点击 **Control** 打开[原生权限页](permissions.png)。空白预览的 Computer use 为 Off，接入已有团队后请重新核对开关。

![Windows 原生 Computer 页](local.png)

## 2　选择团队

### 新建独立 Pstack 项目

要保留已配置好的团队，可跳过此节走 **T**。要从零体验七人分工，先安装新版 **I**，从托盘退出应用，再选 **G**。按顺序输入自己的 OpenCode Go、Kimi Coding、智谱 GLM 和 MiniMax M4 凭据，输入时不回显。DS 和 HY 共用 OpenCode Go，M4 只走自己的接口。取消用 Ctrl+C。安装器不读取聊天里的密钥。

- **G** 在本机用户目录的 `%LOCALAPPDATA%\HivebotNative\lab-*\profile` 新建 Hive Lab。模型凭据以本地明文保存在 `data\.credentials.yaml`。不要转发这一目录、提交 Git 或放在共享盘。只分发原始 ZIP。再次按 **G** 会选回同一团队。按 **T** 可重新选择原团队。两者都不合并历史。
- **D** 检查驱动和五条配置，**S** 开始使用。启动和提问可能产生模型费用。在 Hive Lab 群里发送「请 Plan 拟一份两步检查方案，Build 1 写一个最小测试，Verify 独立复核。分别在群里给出结果。」Lead 按项目通知派工。Scout 做查证，Expert 做复杂取舍，Desktop 在授权后操作电脑。电脑默认关闭。
- 若看到 CHECK，请先核对设置和凭据引用。MATCH 只证明配置。模型测试用接收者自己的订阅，检查群内成员回报和服务商用量，不要把 API Key 作为聊天内容。
- 记忆验收可在群记忆页写入一条测试约定，核对 Lead 私聊中不可见，重启后在群中回读，最后删除。自动学习质量、Windows 11 和实调状态请查[分项记录](GOAL.md)。


### 接回已有团队

先完全退出原 DS Bot 和预览版。**将原数据目录和工作目录完整备份到私有位置**。数据目录可能包含凭据，禁止上传、发到聊天或交给验收人员。

1. 重新双击，按 **T**。程序会尝试从 `%APPDATA%\DS Bot\locations.json` 显示原目录。如果显示为空或不是所需团队，以原版「设置」里记录的路径为准。
2. **Data directory** 是包含 `bot\state.json` 和 `profiles\ds-bot` 的目录。例如程序位于 `D:\DS-Bot-0.4.15\DS Bot.exe`，如果数据文件是 `D:\DS-Bot-0.4.15\data\bot\state.json`，就在此填 `D:\DS-Bot-0.4.15\data`。不要选择 exe、resources、.env 或单个 YAML 文件。
3. **Workspace** 填原来的团队工作区。两项可按回车接受提示中的默认值。核对后输入 **USE**。安装器只保存路径到 `%LOCALAPPDATA%\HivebotNative\team.json`。启动后，DS Bot 会在原目录正常读写消息、文件和设置，也会沿用已有授权。不要让两个程序同时打开同一份数据。
4. 保持两个桌面都退出，再按 **D** 核对构建、CU 和模型。模型检查只解析 `profiles\ds-bot\cordis.patch.yml`，核对模型 ID、端点和凭据引用名。若用自定义命名，可能显示 CHECK。请在原版设置中核对，无需为了消除提示覆盖现有配置。
5. 按 **S** 启动，确认原来的 **Hive Dev**、成员和模型仍在。预览和团队使用不同的 Electron 配置目录，窗口布局、浏览器登录态可能不同。需要时在应用内重新登录。**P** 随时回到预览。**S** 在没有选过团队时也只打开预览。

| 模型 | 预设线路 | 分工 |
|---|---|---|
| DeepSeek V4.1 Flash | OpenCode Go | 主持、查证与复验 |
| HY 4.1 Flash | OpenCode Go | 看图和电脑操作 |
| Kimi K3.1 Pro | Kimi Coding | 方案与拆解 |
| GLM-5.4 | 智谱直连 | 实现 |
| MiniMax M4 | MiniMax 直连 | 独立顾问 |

这里沿用已有成员和模型绑定。不会自动重建团队、代填密钥、打开端口 17830 或调整计费服务商。MATCH 仅证明本地字段匹配。没有团队的体验者可在预览版按 DS Bot 原生方式手动配置自己的模型。

<a id="computer-use"></a>

## 3　自动安装与验证 Windows Computer Use

**安装用 I，自检用 D，授权在应用内单独完成。** 两个操作都在普通 Windows x64 账户下进行。旧版安装器没有下述动态检查，请先换到新版套件。已安装本项目原生版的机器可先用新版 D 检查旧构建。

1. 完全退出 DS Bot 和 Hivebot，包括托盘。解压整个包并运行 **Hivebot-Native.cmd → I**。安装器从 [DS Bot 0.4.15 锁文件](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/app/package-lock.json) 自动安装 DSH 电脑操控注册组件和实验插件 `@deepseek-ai/dsh-experimental-computer-use-cua-driver-native@0.2.2-rc.5`，以及 CUA SDK 和 Windows x64 原生模块 0.28.0。无需另装全局 DSH、在插件市场重复挂载，或手改 YAML。不要混装 DSH 0.3 的 `dsh-cua-windows`。本入口只修复 Hivebot 原生构建。
2. 等到 **Ready**，再选 **D**。应出现 `PASS CU | DSH experimental 0.2.2-rc.5 | CUA 0.28.0 | Windows x64 | tool catalog only`。这一步使用同一 Electron 加载实验插件和驱动并读取工具清单，不截屏、不移动鼠标、不调用模型。即使没有团队也能检查。后续模型 CHECK 与 CU 检查分开判断。
3. 选 **S** 进入团队，打开 **电脑 → 选择成员 → 进入电脑 → 操控权限**，也可以从设置进入电脑操控。检查已有授权，先关掉暂时不用的成员。仅在隔离测试账户中开启总开关，确认驱动显示 **Ready / 就绪**，测试成员选 **后台 / Background**。窗口预览和内置浏览器都不能证明电脑操控已启用。
4. 在没有私人窗口的测试桌面上打开空白记事本，仅用自己的支持工具和识图的模型。发给测试成员「用电脑工具只查看空白记事本，先告诉我窗口标题，不要输入或保存」。只在卡片目标正确时点 **仅本次 / This time**。再请它「仅在刚才的空白记事本输入 HIVE-TEST，不保存」，检查窗口中实际文字。取图结果可能发给该成员使用的模型服务商。未弹出预期审批时先停止并检查已有授权。
5. 在成员电脑页接管、交还，再关闭总开关，检查未留下永久授权。丢弃测试文档。若先试了拒绝，请保留该决定，换新测试会话复测。

| 看到的状态 | 处理 |
|---|---|
| CU missing、CU_FAIL registry 或 experimental-provider | 记录缺包名称，确认 npm 可联网，按 I 在新目录完整重装，成功后再按 D。失败不切换当前构建。 |
| CU_FAIL native-binding、tool-catalog、host 或超时 | 检查 Windows x64、Node.js 24 x64 和安全软件的隔离记录。退出后重试 D，再用 I 重装。不要下载来历不明的 DLL 或关闭防护。 |
| 开关关闭 / 成员 Off | 默认不授权。只有开启总开关且该成员有权限时才可操控。 |
| occupied / 另一个提供程序正在运行 | 在 DSH 插件设置核对是否另外加载了 CU 提供程序。保留单一提供程序，重启后在权限页重试。不要反复安装。 |
| builtin-off | 先确认 DSH 内置开关，按需启用并重试。 |
| D 通过但应用未就绪 | 确认由本套件的 S 启动，在操控权限页点重试，查看错误信息。Ready 后仍无动作时，核对模型工具支持、成员权限、接管状态、拒绝记录与目标应用。不要将 Chief 放宽为全权限。 |

[驱动与审批测试证据](GOAL.md#主动来电和审批) · [DS Bot 挂载逻辑](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/ds-bot/src/host/computer/index.js)

## 4　排查及回退

- **找不到栏目**　确认使用本套件的 S 或 P，展开侧栏。若看到旧界面，先从托盘完全退出两个版本再重试。D 可核对当前启用的界面文件。
- **安装中断**　核对 GitHub、npm、Node.js 和上游运行时下载是否可达，检查磁盘空间，重试 I。只有候选程序通过构建校验才会切换当前版本。
- **提示锁占用**　从托盘退出程序，等待引擎结束。不要手动删除 state.lock 或同时运行两份团队。
- **看不到独立 Hive Desk**　原生版操作对象是 Windows 本机。原生操控入口由 DS Bot 提供。只在了解范围后对指定成员授权，保留审批，测试后撤销。不需要为此开启全盘权限。
- **回退**　退出应用，按 R 在最近两次成功安装之间切换。首次安装没有上一版时，直接打开原版 DS Bot.exe。回退程序不会撤销新消息。需要还原数据时使用自己的备份。
- **卸载**　退出原生版，先备份想保留的预览内容，确认外部团队不在安装目录内。只移除解压目录以及 `%LOCALAPPDATA%\HivebotNative`。保留原版、原数据目录和工作区。

应用内来电默认关闭。在「电脑」选中成员后开启来电，仅本窗口会话生效。该成员私聊中新的提问卡会响铃，30 秒后超时。拒接保留问题，接听打开 DS Bot 语音面板，均不会代答或授权。不拨电话号码。

## 5　查看派工与任务

已有群聊时，点 **动态 → 打开看板**。选择群组，新建任务并指定负责人。默认只存卡片，勾选「将标题和说明发到群里」才会触发派工，可能产生模型费用。可在表格改状态或在看板拖动，完成时需填结果。点「回到群聊」查看消息。Pstack 活动阶段由成员按阶段建卡。动态页下方沿用 DS Bot 的群内派工记录，显示成员、状态、耗时和结果入口。

## 6　成员工作区与指点提问

在「电脑」选择成员后，浏览器和记忆跟随成员。文件与终端仍对应打开的聊天。在「进入电脑 → 工作文件夹」切换成员或所在团队。选团队后，用 DS Bot 文件夹菜单选目录，先用空白目录试用。撤销时点「停止共享目录」并确认恢复为各成员自己的目录。已写入的文件不会被删除。浏览器按成员分区，不提供独立的 Windows 登录桌面。

聊天输入框旁的准星打开「指点提问」。选一台显示器后，点选问题所在位置，核对红圈和周围内容，点「加入草稿」再提问。取消不会附图。只截取一次，默认不发送，不授予 CU 权限。避免选有隐私信息的显示器。

### 文档与会议

在电脑栏点击 **文档**。可让 Bot 用 `save_page` 保存会话文档，再手动编辑。自己新建的文档默认不共享给 Bot。左右箭头查看版本，恢复时创建新版本。遇到冲突先复制自己的草稿再重新打开。选择本机共享并确认后，同一机器上拿到链接的人可阅读该版本。修改、撤销或退出服务都会使链接失效。

在电脑栏点击 **会议 → 新建会议**，填标题和本地时间，保存后按月份查找。会议记录支持手动输入。使用配置的语音服务前，先征得参会人同意，再勾选同意并点击麦克风。本机摘要从文字中摘录开场、决定和待办，务必对照原文。删除会同时删除全部历史版本。
