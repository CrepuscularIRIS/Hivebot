# 在 Windows 11 上运行 Hivebot 本地桌面（WSL2）

已有原生 DS Bot 或不使用 WSL，请看[原生 Windows 安装与配置](../windows-native/START-HERE.md)。

**[下载 Windows 本地试用包](../../../downloads/Hivebot-Windows-Local.zip?raw=1)** · [验证记录与真机验收表](TEST.md) · [安装脚本](../../../integrations/windows/) · [回到首页](../../../README.md)

想快速看看效果？先完成第 1 步，解压后双击 `Install-Hivebot.cmd`，按回车选 **P**，打开 **电脑 → Hive Desk → 接管桌面**。要复现开发机上的分工，退出应用，再双击同一入口选 **T**。已有团队时直接双击 `Start-Hivebot.cmd`。

> **适用范围**　Windows 11 x64，Ubuntu-24.04、WSL2、WSLg。本机运行与 Linux 相同的 Electron 桌面，不需要远程服务器、SSH 或安卓模拟器。这里的“一键”指准备好 WSL 后双击一个入口完成依赖安装、构建和启动。首次启用 WSL 可能需要管理员权限、重启和创建用户。本文截图来自 Linux 隔离测试，Windows 真机安装耗时、WSLg 显示和驱动仍待验收。需要直接操作 Windows 原生应用的场景尚未验证。

## 1　准备 Windows 环境

1. 在 Windows **设置 → 系统 → 系统信息** 确认处理器为 x64。准备稳定网络，建议给 WSL 所在磁盘预留 15 GB 可用空间。首次构建要访问 Ubuntu 软件源、GitHub 和 npm。课堂展示请提前装好。
2. 打开 PowerShell，检查已有发行版。若 `Ubuntu-24.04` 这一行显示 `VERSION 2`，跳到第 4 步。`Stopped` 也可以。

   ```powershell
   wsl --list --verbose
   ```

3. 如果没有该发行版，**以管理员身份**打开 PowerShell，执行下面一条命令。按提示重启。第一次从开始菜单打开 **Ubuntu 24.04**，创建一个普通 Linux 用户、设置密码并保存。输入 Linux 密码时没有星号属正常现象。以后用这个 Windows 账号启动。

   ```powershell
   wsl --install -d Ubuntu-24.04
   ```

4. 回到普通 PowerShell 检查图形环境。应看到非 root 的 Linux 用户名、显示编号和 `WSLg OK`。若缺少 GUI，按微软文档更新 WSL。若只有 WSL1，先备份发行版再按文档转换，安装器不改现有发行版的版本或默认用户。

   ```powershell
   wsl -d Ubuntu-24.04 --exec bash -c 'whoami; printenv DISPLAY; test -d /mnt/wslg && echo "WSLg OK"'
   ```

参考微软的 [WSL 安装说明](https://learn.microsoft.com/zh-cn/windows/wsl/install)、[运行 Linux GUI 应用](https://learn.microsoft.com/zh-cn/windows/wsl/tutorials/gui-apps)和[基本命令](https://learn.microsoft.com/zh-cn/windows/wsl/basic-commands)。

## 2　安装 Windows Local 4

### 从 GitHub 首次安装或从 PR 分支切回主线

先完全退出旧桌面和托盘进程，按第 6 节备份。用同一 Windows 账号、同一 Ubuntu 用户在新目录克隆 main。即使之前只克隆过 PR 分支，也无需删除旧仓库或迁移数据。切勿同时启动两套桌面。新目录名不能已被占用。

```powershell
git clone --branch main https://github.com/CrepuscularIRIS/Hivebot.git Hivebot-Local4
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location -LiteralPath .\Hivebot-Local4 -ErrorAction Stop
.\Install-Hivebot.cmd
```

之后只使用这个 main 目录的启动入口。已有团队时安装器沿用原数据，新用户按下文选 P 或 T。Git 和本页 ZIP 均使用仓库中的 `downloads/Hivebot-Windows-Local.zip`。Local 3 及更早的桌面只供回退。旧版 Demo 1 远程演示与此安装路径分开。

### 使用 main 的已有仓库

先退出 Hivebot。在 Windows 仓库根目录打开 PowerShell，确认当前分支是 `main` 且没有未提交的修改，依次执行。若拉取失败，先保留改动并处理 Git 提示，暂停安装。

```powershell
if ((git branch --show-current) -ne 'main') { throw 'Expected the main branch' }
$changes = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $changes) { throw 'Check local changes before updating' }
git pull --ff-only origin main
if ($LASTEXITCODE -ne 0) { throw 'Update stopped' }
.\Install-Hivebot.cmd
```

首次安装按下文第 3–5 步操作。仓库入口自动使用当前提交的安装包。只拉代码或只启动，现有桌面不会升级。已有 Local 团队时跳过建队，原生 DS-Bot 及历史课程版数据不自动导入。以后运行 `.\Start-Hivebot.cmd`。

**如何识别版本**　宽窗口看[左上角 Hivebot 和三个标签](../local-4/wide.png)。拖窄侧栏后看[头像列的图标](../local-4/rail.png)，侧栏隐藏或窗口宽度不超过 768 像素时看[底部导航](../local-4/narrow.png)。英文对应 Chats、Activity、Computer。鼠标移到侧栏动态角色头像上，眼睛跟随移动。照片、静态缩略图和减少动效模式不强制跟随。

若仍找不到三个入口，退出窗口，在仓库根目录执行下列检查。程序会核对当前加载的界面包和本地桌面桥接文件，正常时打印 `Hivebot Local 4 | Chats / Activity / Computer`。同时应看到 `Source matches kit` 和 `DS-Bot 0.4.15 + DSH 0.3.0-rc.5`。若没有这个标记，重新运行本目录的安装入口。若有标记，核对窗口是否从同一仓库启动，避免打开原生 DS-Bot 快捷方式。

```powershell
wsl -d Ubuntu-24.04 --exec /bin/bash ./integrations/windows/checkout.sh doctor
```

Git 启动器会在解压前核对同一提交里的 ZIP 和校验清单。若提示 `inconsistent`，重新拉取完整仓库并确认没有混用不同分支的文件。Doctor 应列出 `Pstack sandbox: Node v24.24.0`。若 Node 在沙箱内不可见，使用正常 Ubuntu 用户主目录重新安装，勿把运行时放进 /dev/shm，也不要放宽 Chief 的审批。

### 下载 ZIP 的用户

1. 下载上方的 `Hivebot-Windows-Local.zip`。在下载目录打开 PowerShell，执行 `Get-FileHash .\Hivebot-Windows-Local.zip -Algorithm SHA256`，与[本版校验值](SHA256SUMS)第一行对照。
2. 右键**全部解压**到例如 `C:\Hivebot`。应直接看到 `Install-Hivebot.cmd`、`Start-Hivebot.cmd`、`integrations` 和 `downloads`。保留整个文件夹。只运行来自可信仓库的脚本，受组织策略限制时请联系管理员。
3. 双击 **Install-Hivebot.cmd**。用 Ubuntu 密码完成 `sudo` 提示，等待 `[1/4]` 到 `[4/4]`。请保留终端窗口。步骤 3 编译时可能长时间没有新输出，可另开 PowerShell 运行 `wsl -d Ubuntu-24.04 -- bash -c 'tail -f ~/.local/share/hivebot-win/build.log'`。按 Ctrl+C 仅退出这个查看日志的窗口。
4. 安装器在使用者机器上直接从 [DS-Bot 官方 v0.4.15](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15) 取得 Linux amd64 包，校验 SHA-256 后解包到私有目录。也可以自己下载 `DS-Bot-0.4.15-linux-amd64.deb` 放在 `Install-Hivebot.cmd` 旁，**保留原文件名**。源码和依赖仍需联网。无需另装 DS-Bot Windows 版。
5. 选择一种使用方式。系统窗口标题可能仍显示 **DS Bot**，展开侧栏后顶部应为 **Hivebot**。看到「聊天、动态、电脑」三个入口才是这套桌面。若只看到网页看板，检查是否打开了旧版远程演示。

| 输入 | 首次启动得到什么 | 下次怎么开 |
|---|---|---|
| **P** 或直接回车 | 独立的预览团队。可先体验看板、笔记、手动接管。可能看到 Chief 的模型配置提示，暂不发消息即可 | `Preview.cmd` 始终打开预览。尚未建正式团队时 `Start-Hivebot.cmd` 也会打开预览 |
| **T** | 用自己的凭据创建 **Hive Lab**，Lead 为主 Bot，自动装好七个成员、五个模型、Pstack 与 continual-learning | `Start-Hivebot.cmd`。重复安装会沿用已有团队，避免重复建组 |

**从 P 切换到 T**　先完全退出 DS Bot，包括托盘进程。再次运行 `Install-Hivebot.cmd`，选 T。预览里的聊天、文件和密钥不会迁入正式团队。两种方式都不加载 SuperAgent，也不会读取开发者的 `.env`。

## 3　按开发机分工配置五个模型

当不同服务商的主密钥或备用密钥重复时，安装器会提示 `cannot share a key` 并保留上次配置。核对提示中的两家服务商，再运行原入口。OpenCode Go 的 DeepSeek 与 HY 允许共用。不同但填反的密钥无法靠本地比对识别，仍需分别试发并核对服务商用量。

已保存的 OpenAI 兼容模型可在设置 → 模型 → 提供方中点对应行的闪电，[区分工具调用和仅回复](../model-probe/README.md)。使用该连接的凭据，可能产生费用。上方 Test 只检查连接。其他协议沿用原版行为。

选择 T 后，依次在终端输入下列四家服务的**个人**密钥。输入不回显，逐项按回车确认。首次每家的 `#1` 必填，标有 `optional` 的可以直接回车。只有部分密钥时可先选 P。密钥不足或服务未开通时，不应把配置成功当作模型调用成功。

| 输入顺序 | 密钥来源与接口 | 成员、模型与职责 |
|---|---|---|
| 1 | OpenCode Go，`opencode.ai/zen/go/v1`，1–2 个 | Lead 统筹、Scout 查证、Verify 复验，均用 DeepSeek V4.1 Flash。Desktop 用 Hy4.1 Flash，模型 ID 为 `hy4-flash` |
| 2 | Kimi Coding，`api.kimi.com/coding`，1–2 个 | Plan 用 K3.1 Pro 写方案和拆解依赖 |
| 3 | 智谱，`open.bigmodel.cn/api/anthropic`，1–3 个 | Build 1 用 GLM-5.4 实现和测试 |
| 4 | MiniMax，`api.minimax.cn/anthropic`，1 个 | Expert 用独立的 MiniMax M4 做复杂决策和第二意见 |

- DS 与 HY 共用 OpenCode Go。只填一个时 Scout 也使用这一把，填两把时 Scout 优先用第二把。M4 使用独立订阅。确认服务商、区域和模型权限后再填，发送消息、截图和首次开场可能产生费用。
- 打开 **设置 → 模型 → Pstack · 当前项目分工**，核对名单及模型。这里按职责复用开发机规则，预建一个空项目和一个 Build 工位。开发机的其他项目、成员副本、聊天、历史记忆和授权目录均不复制。无需再创建 Hive Dev 团队。
- 要换密钥，退出应用后双击 `Change-Keys.cmd`。回车保留，备用位输入 `-` 清除独立备用值。未单独配置 DS 备用时它随主值更新。重新打开后逐个私聊，用“只回复你的角色名”检查服务可用性，再在设置中核对实际模型。模型自述不能证明路由。
- 密钥存放在 WSL 用户私有的 `team/.ds-bot/.credentials.yaml`，权限 `0600`，属于本地明文。不要上传文件、分享整个安装目录或把密钥发进聊天。交付时只发原始 ZIP 和本教程。

### Local 4 · 本机空间

若只有三个导航入口、空间名称没有下拉箭头，请先退出旧版，按第 2 节更新 main 并重新运行安装器。Windows 实际操作待验。

1. 展开侧栏，点击左上角「Hivebot」或当前空间名 → 新建私有空间 → 输入名称 → 保存。
2. 点击空间名，确认「切换空间」。桌面会重启。请等任务完成并处理待审批事项，先保存未发送的附件。
3. 新空间默认没有模型。可在设置中使用自己的凭据配置，或直接试用只读 Hive Desk。Pstack 和五模型预设仍在最初创建的 T 团队。更换 T 团队密钥前要先切回初始空间并退出程序。
4. 切回后可归档其他空间，在「已归档」中恢复。归档保留本机文件。预览和正式团队各自记住上次使用的空间。详见[截图和限制](../spaces/README.md)。

### Local 4 · 连接器与工具密钥

- **设置 → 连接 → 自定义 → 命令**。只输入可信的本机 MCP 程序。这里在 WSL 中执行，使用 Linux 路径，带空格的路径请加引号。请勿输入密钥或需要管道的命令。显示待处理时打开该项检查错误，修正后重试。
- **设置 → 团队 → 全部 Bot → 选择成员 → 连接器**。连接服务后，只给需要的成员打开开关。新增自定义服务默认不向 Bot 提供工具。连接时程序已在运行，请先确认其来源。
- **设置 → 工具 → 密钥**。手动添加时默认没有 Bot 可用，按需点选成员。普通聊天卡新请求默认只给发起者。换值请展开原条目。删除前先撤权并核对使用方，外部密钥仍须到原服务商吊销。这里的工具密钥与 T 团队的模型订阅分开，模型换钥仍用 `Change-Keys.cmd`。不要用截图、聊天消息或 Git 传递密钥。

## 4　逐页对照和演示

### 4.1　Activity / 动态

点左栏 **动态**，可看到等你处理、正在工作、任务看板和未读动态。空团队显示「暂无动态」属正常。回到聊天，打开 **Hive Lab**，发送下面这段话后立即切回动态。点正在运行的条目应回到原会话。

> 请在当前项目中给出一个待办计数函数的方案，请 Plan 拆解，Build 1 实现，Verify 独立复测。0 显示空串，1 到 99 显示数字，100 以上显示 99+。请给我结果文件和测试记录。

点开成员回报，核对实际执行人、文件和测试输出。短任务可能直接结束。想验证群记忆，可明确说“请记住本群的验收摘要以蓝舟开头”，重启后在同群询问约定。临时演示数据不用写入长期记忆。详见[派工与记忆实测](../dispatch/README.md)。

![动态空态与侧栏入口](activity.png)

### 4.2　Computer / 电脑

1. 选 **电脑**。上半区是 Hive Desk、文件、终端、浏览器、操控权限。团队区可打开定时任务、记忆、技能、插件、页面、集合和日历。浏览器与记忆跟随当前选中的 Bot。
2. 点 **Hive Desk → 接管桌面**，等左上状态由「仅查看」变成「由你操控」。在看板新建 `Release check`，依次点开始、完成。再建 `Prepare slides`，核对进度为 1/2。
3. 在笔记里输入 `Verified via Hivebot`，导出 Markdown，点**截屏**。点**结束接管**或 Shift+Esc，关闭预览。打开 **电脑 → 文件 → Hive Desk**，核对导出文件。重启后应能找到原任务和笔记。
4. 更换项目时点侧栏底部的团队目录选择器。选 WSL 内的项目，或在可访问时选择 Windows 目录对应的 `/mnt/c/Users/你的用户名/Projects/项目名`。只选需要的目录。团队目录、项目群工作目录和初始 Hive Desk 保存位置各自独立，改团队目录不会搬迁旧文件。

![电脑入口和团队工具](computer.png)
![手动接管 Hive Desk](desk.png)

### 4.3　Computer Use / 电脑操控

手动接管无需开启 Bot 操控。若需要让 Desktop 使用工具，请在一次性测试环境里完成以下步骤。

1. 点 **电脑 → 操控权限**，也可以从左下角 **电脑操控** 或 **设置 → 工具 → 电脑操控** 进入。默认总开关关闭。
2. 将无需操作的成员设为**关**。若关闭总开关时无法编辑成员，打开后先调整权限再派活。打开 **允许 Bot 使用电脑**，等提供方显示 **就绪**。没有就绪时不要继续派操作任务。
3. Desktop 先选**仅查看**，给它发“只查看 Hive Desk，报告两张卡片的标题，不点击、不输入”。确认目标应用、模型和截图内容后再批准。需要输入时只将 Desktop 调为**前台操作**，只批准本次访问 Hive Desk。保留命令审批，避免给全员完全访问。
4. 人工接管期间 Bot 可能暂停。若要继续，选择 **交还并恢复** 或在操控页检查暂停状态。完成演示就关闭总开关，再看左下角是否为「关」。

![电脑操控默认关闭](control.png)
![在 Linux 测试机上开启后提供方就绪](provider.png)

**权限边界**　Hive Desk 使用单独的 Xvfb 画面和 bubblewrap 看板。DS-Bot 的原生 Computer Use、外层终端和浏览器另有权限，不能把整个应用当作隔离沙箱。不要授权敏感窗口。这里展示的是 Linux 图形应用和 Hive Desk，尚未验证直接操控 Windows 的资源管理器、微信或系统设置。浏览器能打开也不能证明 Computer Use 能执行操作。

**可选的 Windows 单窗口截图**　从 Git 仓库根目录或完整解压目录双击 `Window-Hivebot.cmd`。恢复要看的窗口，在下拉框中选中它，点 Preview。看清预览内容后点 Copy，回 Hivebot 的 Desktop 会话按 Ctrl+V，检查附件再发送。按 Esc 取消。复制会覆盖系统剪贴板，可能进入历史或同步。避免复制敏感内容。受保护的窗口可能黑屏，脚本被系统策略阻止时请保留策略。该工具独立于 Hive Desk，不启用自动键鼠输入。

### 4.4　可选功能

<details>
<summary>按住说话、指点提问、侧聊、分享、团队和邮件</summary>

**可选的语音输入**　进入 **设置 → 模型 → DeepSeek 服务**。在 **语音识别** 中核对自己的输入服务和权限。未配置时可跳过。打开 **[按住说话](../dictation/README.md)**，在聊天里长按麦克风，看到录音条后再说话。松开加入草稿，上滑锁定，Esc 取消。检查文本后手动发送。语音可能交给所选服务处理。关闭此开关可恢复原生点击操作。

**可选的空间邮件**　在 **设置 → 通用 → 打开团队待答** 登录自备的 Rakazo 测试服务，选择 **[空间邮件](../team-mail/README.md)** 和 Bot 邮箱。新建邮件需要主题，[收件人地址与抄送](../mail-review/README.md)会在提交前列出。选择一封测试邮件，点 **回复 → 核对邮件 → 返回编辑**。展示时停在这里，点击确认发送可能发出真实邮件。只读演示可直接打开会话，邮件保持未读。关闭团队窗口会清空草稿。未启用或无权限时联系该服务管理员，纯本地演示不需要这一步。

**指点提问**　在私聊选好模型，点 **电脑 → 操控权限** 或 **设置 → 工具 → 电脑操控**。可选 Alt+P 或 Alt+J，默认关闭。打开 **电脑 → Hive Desk**，单击 **指点提问** 或在面板内按所选组合键，再点击目标。检查[附件和草稿](../live-settings/README.md)，确认后自行发送。画面仅限独立 Linux 桌面。

**可选的服务反馈**　登录已获授权的测试服务，进入 **设置 → 通用 → 打开团队待答 → 服务端账号 → [发送反馈](../team-feedback/README.md)**。检查接收地址和账号。纯本地演示跳过此项。

**从聊天链接返回**　拉取 main 或完整解压本版 ZIP，退出旧桌面并双击 Install-Hivebot.cmd。右键 Bot 或群聊 → 复制本机链接。点左上角空间名 → 打开本机链接，或双击同目录 Open-Link.cmd，在提示后粘贴并回车。先看目标再确认。切换空间会重启并再次确认。链接只限同机同环境，不能用于邀请他人。[图解与排错](../deep-links/README.md)

**在原消息旁追问**　用自己的模型完成一次 Bot 私聊，点回复上的 **更多操作 → [新建侧边对话](../side-chat/README.md)**。关闭右侧面板，再点原消息旁的入口恢复。标签 × 会删除该条侧边对话。

若要管理 Rakazo 的 AI 共享授权，登录后进入 **服务端账号 → [AI 数据共享](../team-consent/README.md)**。核对上方服务、邮箱和空间。只允许你需要的接收方。纯本地安装无需此步。需要推荐链接的组织所有者可在同一账号页进入[推荐链接](../team-referral/README.md)。

登录后点[服务端账号](../team-account/README.md)，核对邮箱、登录会话与设备。导出 ZIP 未加密，请保存到私人目录，勿提交到 Git。只想退出时点 **退出登录**。删除账号不可通过本机版本回退恢复。

纯本地版跳过账号步骤。使用 Rakazo 服务时，先核对 **设置 → 通用 → 打开团队待答** 中的地址并点 **继续**。已有账号直接登录，也可选[注册或重设密码](../team-auth/README.md)。无需提供本机模型密钥。

使用[服务端模板](../template-share/README.md)时，在 **设置 → 通用 → 打开团队待答** 登录自己的测试服务，选择 **服务端模板** 并核对目标空间。上架后服务上所有用户都能看到。副本只在服务端创建，停止分享不会删除副本。纯本地使用跳过这步。

看到电脑操作记录中的 **已拦截** 时，请核对目标窗口，必要时接管。见[判定条件](../visual-loop/README.md)。Windows 真机交互仍待验。

要试[组织管理](../organization/README.md)，请在下述团队入口登录后选择 **组织管理**。可用姓名、邮箱或角色筛选，管理员可以展开本月用量。组织邀请粘贴到这里。展示时可在核对页取消，确认发送可能发出真实邮件。请使用自己的测试账号，勿提交凭据。

在 **组织管理** 中可试[共享登录和审计](../organization-vault/README.md)。演示建议在授权核对页取消。不要提供日用站点密码。若菜单不全，先核对当前分支与安装来源，重新运行本版安装器并从同一入口启动。

可选功能 · 安装集成版后，在 **设置 → 通用 → 打开团队待答** 登录自备的 Rakazo 测试服务，再点 **空间成员**。见[双账号教程和撤权步骤](../team-members/README.md)。日常本机使用可以跳过。Windows 交互待验。

如果旧克隆升级后复验脚本提示 pipefail 或日志校验不符，请在新目录克隆同一分支或重新下载试用包，保留原目录里的本地更改。[换行复核](TEST.md)有详细说明。

**重复打开和图形恢复**　最小化后再次双击同一启动入口。若正在退出，最多等待约 15 秒。更新、换密钥和回滚前先完整退出。若图形进程异常，受管桌面可切到软件渲染，点左上角空间名查看[状态和恢复步骤](../desktop-recovery/README.md)。安装旧版本的用户需从新包重新运行安装程序。

Local 4 支持[从浏览器分享到会话](../share-in/README.md)。安装后可直接在侧栏点 ＋ 添加本地文件。右键菜单需另行加载扩展。Windows 文件选择器和 Edge 的实机步骤待验证。

[可选的团队工作台](../team-board/README.md) 需要支持新接口的独立 Rakazo 服务和自己的账号。本地聊天、模型与 Computer Use 不依赖这项服务。

</details>

## 5　常见问题

**看得到 Hive Desk，点击却报 foreground_unavailable。** 退出后运行 `Doctor.cmd`。若提示缺少 Fluxbox，从同版安装目录重新运行 `Install-Hivebot.cmd` 修复。若依赖齐全，检查独立桌面上目标窗口是否仍可见且处于前台，再重新发起并审批。切勿取消焦点保护。见[实测](../group-cu/focus/README.md)。

| 现象 | 怎么处理 |
|---|---|
| 找不到发行版、没有图形窗口 | 复查 `wsl -l -v`、`wsl --version` 和第 1 步，核对精确名称和版本。必要时运行 `wsl --update`。保存其他 WSL 工作后再重启 WSL |
| `User namespaces unavailable`、`bubblewrap`、`Private Xvfb socket unavailable` | 在 Ubuntu 核对 `unshare -Ur true`、`ls -ld /tmp/.X11-unix` 和 WSLg 状态。记录首条错误，联系环境管理员。不要关闭沙箱或强改系统目录权限 |
| 校验失败、GitHub 或 npm 下载中断 | 对照官方版本和[哈希](SHA256SUMS)，移走不匹配的本地 deb，恢复网络后再双击安装。编译日志在 `~/.local/share/hivebot-win/build.log` |
| 看不到 Hive Lab、七人名单或动态为空 | 先确认选择 T 并打开正式团队，核对设置里的分工。动态仅展示有进展或待处理的会话 |
| 401、403、429 或套餐用尽 | 先查失败成员对应的服务商。检查密钥、地区、订阅和模型授权，限流时等待恢复。MiniMax 额度请查看 MiniMax 订阅页。无需把 M4 的密钥填进 DS |
| 网关不可用、断网或模型超时 | 先用 `Preview.cmd` 检查本地桌面。检查 WSL 内的 DNS 和提供商服务，恢复后先发一条短消息。重派前确认原任务是否已写文件 |
| 提供方未就绪、只能看到浏览器 | 先结束手动接管，检查操控总开关、成员级别、提供方提示和审批。若有重试按钮，修复后再点。保留诊断信息，手动看板和自动操控分项验收 |
| 提示已运行、建队中断 | 完全退出应用。正常失败会保留 `incomplete-*` 目录，视作含凭据处理。如果断电留下未完成的 `team` 或 `preview`，先确认无 `.hive-ready` 并将其移到私有备份，再重试 |

## 6　检查、更新和安全退回

Local 1、2 或 3 用户按第 2 节重新安装一次。用「设置 → 通用 → 基础 → 测试通知」检查桌面提醒。Windows 的 WSLg 可能没有通知服务。系统报告失败时，窗口内仍可显示提示。开启「稍后提醒」不会压住待确认请求。

在「设置 → 关于 DS Bot → 更新」找到 **Hivebot Local 4**，手动检查 GitHub 上的版本。失败时检查网络再点「重试」。有新版本时点「升级指南」，完全退出，按第 2 节重新拉取或解压新包再安装。DS Bot、DSH 更新与本地版分开管理。[截图与验证范围](../local-3/README.md)

下表的 `.cmd` 文件在 ZIP 解压目录。Git 用户在仓库根目录用第 2 节的 `doctor` 命令，将末尾参数换成 `preview`、`keys`、`update` 或 `rollback` 执行对应操作。操作前先退出应用。数据根目录是 Ubuntu 下的 `~/.local/share/hivebot-win/`。

| 入口或目录 | 用途 |
|---|---|
| `Doctor.cmd` | 检查显示、用户命名空间、Xvfb、Fluxbox、bubblewrap 和版本。看到 `pstack: true` 代表程序支持 Pstack，仍需核对成员和实际回复 |
| `team/DS Bot/Hive Lab/`、`team/DS Bot/Hive Desk/` | 正式项目和桌面文件。预览文件在 `preview/DS Bot/Hive Desk/` |
| `team/.ds-bot/`、`team/.config/DS Bot/` | 团队状态、凭据及界面数据。更新前退出并将整个 `team` 私下备份 |
| `.hive-spaces-team/`、`.hive-spaces-preview/` | 新增空间及其索引。退出后连同对应主目录一起私下备份，保留原路径 |
| `Update.cmd` | 解压新版到新目录，再从新目录运行。重新构建并切换程序，保留已有团队及密钥。不会重新套用新成员模板 |
| `Rollback.cmd` | 在当前版本和上一个成功安装的程序间切换。首次安装没有旧版。数据单独恢复，先保留现状，再将备份恢复到原路径 |

要停用本版，退出后在 Ubuntu 执行下面的命令。它将本版改名保留，原有 Windows 版 DS-Bot 和其他 WSL 应用不受这一步影响。确认不再需要数据后再处理备份和下载目录。安装时加入的共享依赖、中文 locale 和 WSL 会保留。无需注销整个发行版。

```bash
cd ~/.local/share && mv -T hivebot-win "hivebot-win.backup-$(date +%Y%m%d-%H%M%S)"
```

## 7　功能来源与交接

- **DS-Bot** 提供 Chief、TEAM_TOOLS、聊天、成员、工具审批和 Computer Use。**DSH** 负责模型和工具执行。
- **Poteto Wish Coding** 提供 Pstack 团队方法、技能和项目规则。**Hivebot** 提供 Windows 启动包、建队与模型路由适配、健康检查、动态与电脑入口、独立 Hive Desk 以及 Rakazo 交互适配。完整上游来源见[构建说明](../../../integrations/windows/README.md)。
- 请接收人在[验收表](TEST.md)填写机器型号、版本、耗时、截图、故障和署名。不要转交开发者账号、私人团队目录或带凭证日志。
