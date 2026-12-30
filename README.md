# Hivebot

[软件工程期末答辩](presentation/defense-2026/README.md) · [离线演示](presentation/defense-2026/index.html?raw=1) · [三分钟群聊审批与桌面回执](presentation/defense-2026/evidence/HiveBot-180.mp4?raw=1) · [主线回归记录](work/p10-product-polish/defense-2026/README.md)

[Ubuntu 桌面回归与演示](work/p10-product-polish/ubuntu-first/README.md) · [三轮点击、保存和重启回执](work/p10-product-polish/ubuntu-first/receipts.txt)。先在 Ubuntu 验证共用能力，再按平台复测 Windows 11。

[Local 4 两项 P0 实测与限制](work/p10-product-polish/local4-p0/README.md) · [后续 TODO](work/p10-product-polish/TODO.md)

Hivebot 在 DS-Bot 桌面上接入 Pstack 派工、Rakazo 工作流和独立的 Hive Desk。可以让 Chief 组建团队，在群里分配任务，再从动态页跟进交付。Linux 和 WSL2 的 Local 4 使用 DS-Bot 0.4.15 和 DSH 0.3.0-rc.5。Windows 原生试用版沿用同版 DS-Bot 自带的 DSH 0.2.2-rc.5。两者均已停用 SuperAgent。

[第 12 周交叉验收与简报](work/p10-product-polish/classroom/README.md) · [版本更新](CHANGELOG.md) · [DSH 开发规范](DSH.md)

[聊天、派工与版本对照](work/p10-product-polish/embed-research/README.md) · [深色界面](work/p10-product-polish/embed-research/polish/dark-activity.png)。Windows 原生版可从「动态」查看当前群成员的执行和交付结果，悬停代码引用查看行号，在「电脑 → 文档」对照版本。打开成员详情，在模型菜单按成员名查找已配置的模型。卡片只解析链接和消息文字。

## 先试用，再接入自己的模型

| 想做什么 | 从这里开始 |
|---|---|
| 先看效果 | [Linux 实录](work/p10-product-polish/local/style/preview.mp4) · [演示脚本](work/p10-product-polish/demo-local/mvp1-demo-script.md) |
| 已有 Windows 版 DS Bot 或不装 WSL | [原生 Windows x64 教程](work/p10-product-polish/windows-native/START-HERE.md) |
| 在 Windows 11 上使用 WSL2 | [准备 WSL2、Ubuntu 24.04 和 WSLg](work/p10-product-polish/windows-local/START-HERE.md)，安装后选 **P** 预览，无需模型密钥。真实 Windows 首装仍待验。 |
| 在 Linux x64 上构建 | [准备固定版 DS-Bot 和安装环境](work/p10-product-polish/engine03/README.md#从-git-和自己的安装包构建) · [验收记录](work/p10-product-polish/comparison/TRIAGE.md) |
| 使用自己的五模型团队 | [配置模型与回退](work/p10-product-polish/windows-local/START-HERE.md)。只填自己的凭据，不要把密钥发到聊天或提交到 Git。 |

## Windows 安装与更新

[原生版 17 项开发与验证记录](work/p10-product-polish/windows-native/parallel/README.md) · [Windows 11 真机复测单](work/p10-product-polish/windows-native/WIN11-CHECK.md)。演示时可先用「仅查看」核对拒绝，再用「群聊用量 → 记录起点」对照派工前后的成员调用。

**原生 Windows x64 试用**　[下载 Hivebot-Windows-Native.zip](downloads/Hivebot-Windows-Native.zip?raw=1) · [原生安装与接入已有团队](work/p10-product-polish/windows-native/START-HERE.md)。解压后打开 **Hivebot-Native.cmd**，按 **I** 构建，按 **P** 预览。已有原生 DS Bot 0.4.15 的用户备份并退出后可按 **T** 选择团队，按 **D** 核对模型，按 **S** 启动。原生版复用聊天、动态、电脑和 DS Bot 原有权限页，沿用 DSH 0.2.2-rc.5。也可按 **G** 用自备凭据新建独立 Pstack 七人团队。独立 Linux Hive Desk 和 DSH 0.3 仍使用下方 WSL 版。

**从派工查看结果和引用**　[Windows Native 候选版实测与示例](work/p10-product-polish/embed-research/README.md)。在「动态」查看近期派工并跳回群消息，悬停引用核对文件和行号。卡片只使用链接和消息已有文字。更新代码后用原生启动器按 **I** 重新构建。

**原生电脑操控**　用解压后的 **Hivebot-Native.cmd** 按 **I** 自动安装或修复 DSH 实验版 CU 和 Windows 驱动，无需另装全局 DSH。按 **D** 查找 `PASS CU`，在隔离测试账户中按 **C**、输入 `TEST` 验证测试窗收到一次后台点击。进入「电脑 → 选择成员 → 进入电脑 → 操控权限」，在隔离测试账户开启「允许 Bot 使用电脑」，成员选「后台操作」。确认[审批卡](work/p10-product-polish/windows-native/fullscreen/zh-denial.png)中的应用和成员后，测试只选「本次会话」。[安装、自检与故障处理](work/p10-product-polish/windows-native/START-HERE.md#computer-use)

**让 Bot 自己验证点击**　在隔离测试账户里保持团队运行，重新打开启动器按 **B**。到「电脑 → Desktop → 进入电脑 → 验证方法」填入练习窗标题，复制任务后自行发送。核对会话审批、工具记录、窗口和回复中的同一组六位回执。[练习步骤和通过条件](work/p10-product-polish/windows-native/START-HERE.md#bot-practice)

**只问一个窗口**　先打开要提问的聊天，点输入框旁的准星，或从系统托盘选「指点提问」。选择窗口后点出问题位置，检查红圈附近的内容，加入草稿再发送。无需打开电脑操控。[选窗与取消](work/p10-product-polish/windows-native/START-HERE.md#point-ask)

**从会议到纪要**　在「电脑 → 会议」点选日期，保存文字记录后点「本机摘要」。点击句子核对原文，再起草纪要。保存后在「文档」中独立修订，删除原会议会保留纪要。[月历、听写与版本管理](work/p10-product-polish/windows-native/START-HERE.md#文档与会议)

**先试说再通话**　在「电脑」点击「语音通话」右侧的调节图标，可以预先下载 DSH 本机语音模型、选择普通话等语言，并检查听写效果。试说文字不会发到聊天。同一个 Bot 在通话里追问时，可在原窗口选答或打字，麦克风会暂停。[语音准备、试说和来电](work/p10-product-polish/windows-native/START-HERE.md#先检查本机语音)

**按成员清除临时授权**　在成员电脑或全屏预览中点「临时授权 → 清除」。下次访问没有长期授权的应用需要重新审批，其他成员的权限保留。[双成员演示与复验](work/p10-product-polish/windows-native/fullscreen/README.md#清除一个成员的临时授权)

**全屏接管**　选「电脑 → 成员 → 进入电脑 → 预览窗口」。选窗后可从[底栏](work/p10-product-polish/windows-native/fullscreen/README.md#随时结束预览)结束预览，画面还在加载时也能关闭。开启电脑操控后，底栏另有「停止成员任务」和「我来操作」。双击画面放大，按 Esc 缩回侧栏。应用审批的「本次会话」允许重复访问同一应用。结束预览只关闭画面，停止成员任务才会同时清除该成员的临时允许。[查看权限范围和操作区别](work/p10-product-polish/windows-native/START-HERE.md#全屏预览和接管)

**核对模型分工**　Hive Lab 中打开「电脑 → 五模型测试」。可按角色单独检测、重试和复制记录。「群聊用量」可选一个群或所有群聊，分别查看七位成员当前绑定的模型和当天实际调用的线路。[五模型检查与故障处理](work/p10-product-polish/windows-native/START-HERE.md#可选的五模型在线检查)

**群里派给 Desktop**　Hive Lab 群内派出的电脑任务，在群聊顶部审批。也可以从「电脑 → Desktop → 进入电脑」返回原群核对请求。跳转不会授权。[派工与会话授权](work/p10-product-polish/windows-native/START-HERE.md#在群里派给-desktop)

**原生插件市场**　按 **I** 构建后，在「设置 → 插件 → 插件市场」离线预览并安装。到「已安装」选成员，再进入原生权限页逐项授权。[离线试用、撤权与更新](work/p10-product-polish/windows-native/START-HERE.md#插件市场与成员权限)。实验版 CU 随 **I** 配套安装。普通第三方 DSH 包另见[停用安装、补丁更新和故障恢复](work/p10-product-polish/windows-native/START-HERE.md#可选插件更新)。

**在动态页看子任务**　左上角「＋」添加 DSH Agent。它派出子任务后，可从「动态」查看各自的用时和状态，点任务打开原会话。普通 Bot 的群聊派工仍按群查看。[操作与回放](work/p10-product-polish/windows-native/children/README.md)

**可选的并行桌面**　原生版也可通过 WSL2 为各成员启动独立的离线 Linux 桌面，按 **V** 检查审批隔离、剪贴板和保存。多个成员同时请求操作时，在侧栏「桌面审批」按成员逐条处理。[配置与双成员演示](work/p10-product-polish/windows-native/ISOLATED.md)。普通 Windows CU 无需安装此项。

**Windows 11 WSL2 桌面试用**　[下载一键安装包](downloads/Hivebot-Windows-Local.zip?raw=1) · [图文配置教程](work/p10-product-polish/windows-local/START-HERE.md) · [验证范围](work/p10-product-polish/windows-local/TEST.md)

### 以下命令适用于 WSL2 版 Local 4

Git 和 Hivebot-Windows-Local.zip 使用同一套 WSL2 桌面。原 Local 3（`0177dd25f`）仅作历史回退，旧 Demo 1 远程演示包不再作为安装入口。安装后打开「设置 → 关于 DS Bot → 更新」，核对 **Hivebot Local 4**。

首次安装可在普通 PowerShell 中执行。请先按教程准备 WSL2、Ubuntu-24.04 和 WSLg。

```powershell
git clone --branch main https://github.com/CrepuscularIRIS/Hivebot.git Hivebot-Local4
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location -LiteralPath .\Hivebot-Local4 -ErrorAction Stop
.\Install-Hivebot.cmd
```

**已安装旧版**　完全退出桌面，按教程备份。已有 main 克隆时在仓库根目录执行以下命令。原来单独下载 PR 分支的用户可直接按上面步骤另建 main 目录，使用原来的 Windows 账号和 Ubuntu 用户。

```powershell
$branch = git branch --show-current
if ($LASTEXITCODE -ne 0 -or $branch -ne 'main') { throw 'Check the Hivebot branch' }
$changes = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $changes) { throw 'Check local changes before updating' }
git pull --ff-only origin main
if ($LASTEXITCODE -ne 0) { throw 'Update stopped. Keep the current installation.' }
.\Install-Hivebot.cmd
```

拉取代码后请运行一次安装入口，才能升级已安装的旧桌面。同一 WSL 用户下已有的 Local 团队和密钥会保留。日常用 `.\Start-Hivebot.cmd`。旧课程脚本和单独的外观包不提供这套桌面。

看到左上角 **Hivebot** 后，宽窗口从左侧选 **聊天 / 动态 / 电脑**，窄窗口从底部选。鼠标移到动态 Bot 头像上可以看到眼睛跟随。[界面实测](work/p10-product-polish/windows-local/TEST.md) · [Rakazo 96 项对照与待验清单](work/p10-product-polish/comparison/TRIAGE.md)

[Local 4 三项导航与升级验证](work/p10-product-polish/local-4/README.md) · [第 27 轮历史简报](work/p10-product-polish/STAGE-REPORT-2026-12-27.pdf)

**Local 4**　「设置 → 通用 → 基础」可测试通知。「设置 → 关于 DS Bot」可手动检查 Hivebot 版本。先退出再用安装器升级。[通知与版本检查实测](work/p10-product-polish/local-3/README.md)

**使用 ZIP 的用户**　准备好 WSL2、Ubuntu-24.04 和 WSLg 后，完整解压，双击 `Install-Hivebot.cmd`。按回车选 **P** 预览「动态 → 电脑 → Hive Desk」。选 **T** 用自己的密钥自动创建 Pstack 七人团队。日常双击 `Start-Hivebot.cmd`。电脑操控默认关闭，保留审批。Windows 启动脚本已通过模拟测试，真机安装和 WSLg 操控待验。

本地试用版沿用 DS-Bot 的聊天、Chief、TEAM_TOOLS 和原生操控。Hivebot 集成 Rakazo 交互、独立桌面、安装器与健康检查。Poteto Wish 提供 Pstack 方法。下方的 Hive Dev 是另一种新建团队模板，试用包选 T 后无需重复创建。

**新建团队 · [Hive Dev 团队模型分工](work/p10-product-polish/model-routing/README.md)**　设置 → 模型 → Bot 模型。Kimi K3.1 Pro 写方案与派工，DeepSeek V4.1 Flash 和 GLM-5.4 分担代码，OpenCode 的 Hy4.1 Flash 负责电脑操作，MiniMax M4 独立出案与复核。可使用自己的 OpenCode Go 密钥。当前 DS-Bot 0.4.15 + DSH 0.3.0-rc.5 不加载 SuperAgent。下方 Demo 1 标签早于本次模型分工。
**[已有 Pstack 团队](work/p10-product-polish/live-team/README.md)**　设置 → 模型 → Pstack · 当前项目分工。保留 Lead、Plan 和现有项目成员，Desktop 使用 OpenCode Go 的 Hy4.1 Flash。电脑操控按原生审批单独开启。 [自主派工、记忆与截图验收](work/p10-product-polish/dispatch/README.md)。

## Local 4 功能与演示

[指点提问](work/p10-product-polish/live-settings/README.md) · [按住说话](work/p10-product-polish/dictation/README.md) · [空间邮件](work/p10-product-polish/mail-review/README.md) · [完整对照和缺口](work/p10-product-polish/comparison/TRIAGE.md)

<details>
<summary>查看新交互、团队服务、模型检查与演示步骤</summary>

**按住说话**　在 **设置 → 模型 → DeepSeek 服务** 打开 **[按住说话](work/p10-product-polish/dictation/README.md)**。需自行配置语音模型。按住麦克风说话，松开后转写到草稿，上滑锁定，Esc 取消。不开启时仍用原生点击模式。

**查看 Bot 邮件**　已有启用邮件的 Rakazo 测试空间时，在 **设置 → 通用 → 打开团队待答** 登录，点 **[空间邮件](work/p10-product-polish/team-mail/README.md)**。打开会话保留未读状态。[新邮件需填写主题，发送前核对收件人和抄送](work/p10-product-polish/mail-review/README.md)。演示到核对页即可，确认发送会向所选服务提交邮件。纯本地使用可跳过。

**指着画面提问**　选好私聊模型后，打开 **电脑 → Hive Desk → [指点提问](work/p10-product-polish/live-settings/README.md)**。点选独立桌面中的位置，截图与问题会进入草稿，核对后再发送。可在 **电脑 → 操控权限** 选配快捷键，默认关闭。

**围绕一条消息追问**　在 Bot 私聊里，点某条回复的 **更多操作 → [新建侧边对话](work/p10-product-polish/side-chat/README.md)**。在右侧继续提问，主聊天草稿保持原样。侧边回答参考当前会话进展，入口留在原消息旁。

**回到指定聊天**　在本机空间中右键 Bot 或群聊，选 **复制本机链接**。点左上角空间名 → **打开本机链接**，粘贴后核对空间和会话。Windows 仓库与解压包也提供 **Open-Link.cmd**，先安装本轮版本。[图解与适用范围](work/p10-product-polish/deep-links/README.md) · [Rakazo 新增功能清单](work/p10-product-polish/comparison/routes/README.md)

[团队账号](work/p10-product-polish/team-auth/README.md)　仅连接 Rakazo 服务时需要。在 **设置 → 通用 → 打开团队待答** 核对服务地址，点 **继续** 登录或注册。进入[服务端账号](work/p10-product-polish/team-account/README.md)可以改名、改密、退出其他会话和导出个人数据。点 [AI 数据共享](work/p10-product-polish/team-consent/README.md) 逐个核对空间、服务和发送内容。组织所有者可以[查看推荐链接](work/p10-product-polish/team-referral/README.md)。在支持反馈的托管服务上可[核对并发送反馈](work/p10-product-polish/team-feedback/README.md)。纯本地使用可跳过。

[分享 Bot 模板](work/p10-product-polish/template-share/README.md)　在 **设置 → 通用 → 打开团队待答** 登录自己信任的 Rakazo 服务，选择 **服务端模板**。管理员批准后，服务上的所有用户都能看到模板。只分享可公开的内容。本机 Bot 留在本机。

[电脑操作保护](work/p10-product-polish/visual-loop/README.md)　当 Bot 连续 3 次执行同一操作且每次前后画面相同，集成版会拦下第 4 次。展开聊天里的电脑操作记录查看原因，再核对目标或接管。需要有前后截图，审批权限保持不变。

[共享登录和审计](work/p10-product-polish/organization-vault/README.md)　Local 4 可在 **组织管理** 核对 Bot 授权，撤销共享会话并筛选、导出审计记录。网站账号和密码会发给选定的团队服务，仅在信任该服务时使用。单机使用无需配置。

[组织管理与邀请](work/p10-product-polish/organization/README.md)　在 **设置 → 通用 → 打开团队待答** 登录自备 Rakazo 服务，点 **组织管理**。可筛选成员和查看本月用量。Hivebot 负责预览和核对，服务端处理成员、邀请、预算与策略。单机可跳过。Linux 隔离联测通过，Windows 实机待验。

[恢复最小化的窗口与图形故障处理](work/p10-product-polish/desktop-recovery/README.md)　集成版双击原启动入口可唤回同一窗口。GPU 异常后，点左上角空间名查看软件渲染提示。已在 Linux 隔离桌面验证，Windows 实机待验。

[分享到会话](work/p10-product-polish/share-in/README.md)　在集成版侧栏点 **＋ → 分享到会话**，粘贴文字或添加文件，选择 Bot 或群聊。新内容会追加到原草稿，发送前可以核对。可选浏览器扩展支持保存选中文字和链接。

[空间成员与一次性邀请](work/p10-product-polish/team-members/README.md)　在 **设置 → 通用 → 打开团队待答** 登录自备 Rakazo 服务，点 **空间成员**。Hivebot 复用 DS-Bot 控件，接入 Rakazo 的成员和权限接口。本机文件夹保持私有。Linux 已联测，Windows 真机待验。

[团队工作台与回复链](work/p10-product-polish/team-board/README.md)　在团队待答中可选接入 Rakazo 服务，按 Bot 查看待处理和已处理卡片。工作台只读，本地使用无需注册。

[指定模型测试](work/p10-product-polish/model-probe/README.md)　在设置里点已保存的 OpenAI 兼容模型旁的闪电，查看模型能否按要求返回工具调用。支持 Chat Completions 和 Responses。测试会使用你保存的凭据发出请求，服务商可能计费。遇到 502 或 504，请[检查网络和网关](work/p10-product-polish/gateway-status/README.md)，恢复后在原消息上重试。反馈问题时可查看[状态码和请求编号](work/p10-product-polish/gateway-privacy/README.md)。

[两分钟演示与复跑](work/p10-product-polish/demo-local/mvp1-demo-script.md)　Linux 桌面连续三遍交付，用时 [117、115、114 秒](work/p10-product-polish/demo-local/3a37da5b0/README.md)。另有 30 秒浏览器分享讲解。可离线逐图查看，模型回复来自本机测试脚本。

**Local 4 工作区**　点击左上角空间名可[创建和切换本机空间](work/p10-product-polish/spaces/README.md)。新空间从空配置开始，未复制原团队密钥。[用量页可按成员、模型线路与日期联合筛选](work/p10-product-polish/usage-routes/README.md)。模拟账本演示只说明本机记录归属。[新增自定义连接器](work/p10-product-polish/connect-apps/README.md)和[手动保存的工具密钥](work/p10-product-polish/vault/README.md)默认不分配给 Bot。正式版发布进度见[验收表](work/p10-product-polish/comparison/TRIAGE.md)。

</details>

**历史存档 · v0.4.15-demo.1 远程演示**　[从这里开始](work/p10-product-polish/demo-release/README.md) · [实测截图](work/p10-product-polish/demo-release/TEST.md) · [后续计划](work/p10-product-polish/demo-release/TODO.md)

Windows 上用浏览器和 SSH 接入 Linux，打开 Hive Desk，接管桌面并完成第一张任务卡。无需安卓模拟器或模型密钥。需要 Bot 工作时请自行配置模型。DS-Bot 提供 Chief、TEAM_TOOLS 和界面主体，Hivebot 增强桌面与工具交互，Poteto Wish Coding 单独提供工程团队模板。

![Hivebot 和 Poteto Wish Coding 架构](work/p10-product-polish/demo-release/architecture.png)

<details>
<summary>展开 Linux 各功能的用法、截图和版本记录</summary>

**Linux 当前试用版**　[手机配对、安装与回退](work/p10-product-polish/phone-pairing/README.md)。从「设置 → 连接 → 手机 → 直连」选择可信网络或自备 HTTPS 地址，再点「开启并配对」。默认选中的「仅此电脑」用于本机测试。配对链接能授予访问权，请勿转发。DS-Bot 提供手机客户端和配对协议，Hivebot 增加地址选择、链接复制与关闭时的批量撤销。实体手机和 Windows 真机仍待验证。

[本机服务演示](work/p10-product-polish/local-server/README.md)。打开「设置 → 通用 → 本机服务」可查看 DS-Bot 本机服务的地址。Hivebot 增加了停止确认和重新启动入口。停服会关闭团队窗口并暂停计划任务，等任务和审批处理完再试。使用模型时请填写自己的密钥。

[技能搜索演示](work/p10-product-polish/skill-directory/README.md)。在「设置 → 插件 → 插件市场 → 技能」勾选「搜索 skills.sh」后，搜索词会发到公开目录，切换分类即关闭。先核对仓库和文件清单，再决定是否安装。Hivebot 接入 Rakazo 的搜索与解析，DS-Bot 负责成员分配，DSH 读取技能参考文件。

[两分钟离线插件演示](work/p10-product-polish/plugin-market/README.md)。打开「设置 → 插件 → 插件市场」，搜索 `hello`，预览并安装示例。新增技能和连接器默认不分配给 Bot。DS-Bot 提供插件页面和共享能力，Hivebot 接入 Rakazo 的目录和预览。离线示例无需密钥，公开目录仅在手动加载时访问 GitHub。使用模型时请填写自己的密钥。

[私聊审批演示](work/p10-product-polish/tool-approval/README.md)。Bot 申请使用 MCP 服务时，在聊天卡片点「查看工具」，测试可信服务并勾选需要的工具。连接后，空闲的 Bot 会继续原任务。「暂不连接」只结束申请。点「设置 → 工具 → 能力 → 按 Bot 查看工具权限」核对各成员权限。DS-Bot 提供会话与共享能力，Hivebot 将 Rakazo 的授权流程接入 DSH，保留原生的命令批准。

[服务配置与离线撤销](work/p10-product-polish/tool-servers/README.md)。在「设置 → 工具 → 能力」添加可信的 MCP 服务，打开「工具与权限」，选定 Bot 后点「测试连接」。勾选要用的工具并保存。服务离线也能撤销授权。DS-Bot 提供共享能力和连接配置，DSH 负责列出与调用工具，Hivebot 将 Rakazo 的工具选择逻辑接入桌面。模型和服务凭据由使用者自行填写。

[记忆建议审批](work/p10-product-polish/memory-review/README.md)。隐私 Bot 在私聊中提议一条通用做法后，选中它，打开「电脑 → 记忆」核对内容。可以直接批准、编辑后批准或拒绝。批准的内容写入这个 Bot 自己的记忆。Hivebot 提供待审队列，DS-Bot 负责保存和恢复。

[管理已保存的记忆](work/p10-product-polish/memory/README.md)。点「电脑 → 记忆 → ⋯ → 全部记忆」。用分区旁的加号直接记录，悬停可编辑，下载按钮按分区导出 Markdown。团队记忆对所有成员可见。DS-Bot 提供原生存储、摘要、历史与撤销，Hivebot 增加桌面直接编辑、搜索和分区下载。

[示教技能](work/p10-product-polish/teach-skills/README.md)。点「电脑 → Hive Desk → 示教技能」，选择 Bot、填写目标，接管后在独立桌面演示。默认隐藏输入，点「添加快照」可保存检查点。停止后核对草稿并替换隐藏内容，再保存或试跑。试跑会使用已配置的模型，电脑操控需另行开启并审批。

[安装与导入成员](work/p10-product-polish/agent-import/README.md)。点「＋ → 新建 Bot → 导入 Bot」，选择来源，粘贴 Grok Bot 导出回复或选择文件。预览后勾选成员和内容。技能、文件和群聊需手动选择，定时任务先暂停。请先移除密钥，在 DS-Bot 中自行配置模型和连接。

[安装与使用四套 Bot 模板](work/p10-product-polish/bot-templates/README.md)。点侧栏「＋ → 新建 Bot → Bot 模板」，可以试用晨间简报、收件箱整理、PR 审查员或话题追踪。创建前先看示例、技能和任务内容。定时任务默认暂停，外部应用需自行连接，模型密钥由使用者提供。

[安装和使用 Bot 待办](work/p10-product-polish/open-work/README.md)。右键 Bot，点「编辑 Bot → 待办事项 → +」。可以写备注、暂存、勾选完成。默认仅自己可见，开启「允许此 Bot 读取」后可在私聊中查询，模型修改需要逐次审批。请使用自己的模型服务和密钥。

[安装和使用文件版本](work/p10-product-polish/artifacts/README.md)。在 Bot 交付卡片上点「文件版本 → 保存当前文件」。从「动态 → 已存文件」按成员查找，打开旧版后可与最新版并排对比。恢复时会追加一版，磁盘原件保持不变。请使用自己的模型服务和密钥。

[安装和使用任务看板](work/p10-product-polish/tickets/README.md)。在「设置 → 通用」开启「任务看板（实验）」，从「动态 → 打开看板」或群详情进入。勾选派发时会在群里公开标题和说明并提醒负责人。只想排期可取消勾选。默认关闭。

[安装与测试团队待答](work/p10-product-polish/team-asks/README.md)。在「设置 → 通用 → 打开团队待答」核对服务地址，用自己的 Rakazo 测试账号登录并粘贴带空间编号的会话链接。关闭面板即退出。默认不连接，未部署服务可用文档中的隔离回放。真实外部团队和 Windows 桌面待验。

[查看工具步骤](work/p10-product-polish/tool-steps/README.md)。在「设置 → 通用」开启「显示工具步骤」，即可在单聊里查看工具名称、失败原因和用时，或预览交付的文档。默认关闭。

[恢复失败回复](work/p10-product-polish/failed-run/README.md)。遇到密钥错误，先在原卡片里更新自己的密钥。看到「重试」时可以原地继续。若 Bot 已经调用工具，请先核对结果，避免重复执行。

[创建 Bot](work/p10-product-polish/new-bot/README.md)。点「＋」新建成员，或直接请 Chief 帮你创建。右键预览可下载头像。新成员会优先使用团队里少见的形象和颜色。

[聊天提问卡](work/p10-product-polish/chat-asks/README.md)。多选题可以勾选几项再补充「其他答案」。关闭旧问题或表单的请求即使迟到，也不会关闭新卡片。应用权限仍由 DS-Bot 单独询问。

[聊天链接设置](work/p10-product-polish/chat-links/README.md)。在「设置 → 通用」关闭「直接打开聊天链接」，可以先看清目标地址，再选择取消、仅打开这次或始终打开该站点。站点列表保存在本机，可随时移除。

[查看 Mermaid 图示](work/p10-product-polish/chat-diagrams/README.md)。聊天回复里的流程图与时序图可直接查看、切换源码和复制。语法错误时保留原文。宽图在图内横向滚动。

[使用聊天表格](work/p10-product-polish/chat-tables/README.md)。点列名可依次升序、降序、还原。用表格右上角复制按钮粘贴到电子表格。要保存 CSV，先点展开，再点下载。

[恢复发送](work/p10-product-polish/send-recovery/README.md)。重启后，未运行的定时任务可点「恢复任务」重新确认。若运行时断线，先点「核对投递」。它只查已有记录，正文请在原聊天里另行核对。

[聊天记录](work/p10-product-polish/transcript/README.md)。长回复超过一屏时，开头会留在标题栏下方。想直接看结果可点底部向下箭头。向上翻看历史遇到加载失败时，点「重试」即可继续。

[查看 Bot 间会话](work/p10-product-polish/peer-chat/README.md)。在私聊顶部点 Bot 名称，打开详情。若有已送达的协作记录，「Bot 间会话」会按最近联系时间列出同事。点头像旁的名称看原文，按任务编号核对追问、答复和取消状态。

[复制群聊、归档和恢复](work/p10-product-polish/group-lifecycle/README.md)。右键群聊可复制出一段空白会话。选「本机归档」只收起会话，选「归档并停用」会暂停对应计划。展开「已归档」，悬停或用 Tab 键选择恢复。恢复群聊也会恢复其中已归档的 Bot，请先核对计划。

**删除前请留意**　移除 Bot 后，如果群里剩余的未归档 Bot 少于两名，群聊和群计划会一起删除。确认框分别列出删除和保留的群。删除无法撤销。

[编辑 Bot 资料与恢复指令](work/p10-product-polish/bot-instructions/README.md)。右键机器人，选「编辑 Bot」。简介显示在聊天详情里，工作要求写在「指令」。修改后点「指令历史」预览差异、恢复或撤销恢复。历史会随团队保存在本机，请勿在指令里粘贴密钥。

[切换聊天模型](work/p10-product-polish/chat-model/README.md)。在「设置 → 常规」开启「在输入框显示模型」，再到机器人私聊，点发送旁边的模型名。切换对这个 Bot 的所有聊天生效，其他 Bot 保持原样。模型搜不到时，从菜单进入模型设置，检查服务商和自己的密钥。

[助手侧栏与续聊](work/p10-product-polish/helper-panel/README.md)。在机器人私聊里，点助手名称并排看进度和报告，点箭头在原地展开。工具活动默认收起。点「打开子会话」可给支持续聊的助手追加消息。在主聊天点助手旁的方形按钮可单独停止，等状态变成「已停止」再确认。

[商品卡片与购物车](work/p10-product-polish/chat-products/README.md)。请机器人用 `show_products` 整理商品并在回复中原样贴出返回的 Markdown。图片由你选择是否加载。点「购买」「预订」「到货提醒」或购物车里的「结算」会填写草稿，请先核对再发送。这些按钮不会下单、扣款或启动监听。

[交互图表](work/p10-product-polish/chat-charts/README.md)。让机器人用 `render_plot` 生成图表并在回复中贴出返回的 Markdown。鼠标移到柱子上看数值，点「放大」看全图。代码按钮可核对原始数据。

[文件预览与音频](work/p10-product-polish/chat-files/README.md)。点击聊天里的文档可预览和下载，机器人交付的文件用眼睛按钮预览。HTML 默认禁用脚本。音频只有点播放后才会读取，倍速设置与消息朗读共用。请使用自己的模型和密钥。

**[聊天内播放 MP4](work/p10-product-polish/inline-video/README.md)**　发到私聊或群聊的 MP4 默认停在首帧。点播放后可暂停、拖动进度、全屏或保存。机器人交付的工作区视频需点击后才读取，切换聊天会暂停。

**[相册与图片标注](work/p10-product-polish/image-markup/README.md)**　打开私聊或群聊里的图片，用方向键切换，点「标注」画线、框选或标点。写下修改意见后点「发送」，会把**原图和标注副本**一起发回当前聊天。即使此前跳过了原图，这次也会重新发送。

**[后续对话跳过图片](work/p10-product-polish/skip-image/README.md)**　在私聊或群聊中，点自己已发图片旁的「模型可见图片」，选择要在后续请求里跳过的图片。原图留在聊天里，已发送的内容无法撤回。旧版本不会执行跳过。

**[导出私聊与群聊](work/p10-product-polish/chat-export/README.md)**　右击侧栏里的 Bot 或群聊，选「导出聊天记录」，在 DS-Bot 保存窗口选择位置。Markdown 包含消息、发送者、UTC 时间和附件名。导出前请确认目标目录适合存放对话内容。

**[命令与只读工具](work/p10-product-polish/source-watch/README.md)**　在「电脑 → 定时任务 → 新建任务」选私聊 Bot，再选「输出」，可以监听工作目录里的只读命令或已授权的 MCP 工具。先核对具体操作和检查间隔，再点「开始监听」。结果可能发送给模型，请使用自己的凭据和非敏感数据。

**[网页变化和商品补货](work/p10-product-polish/web-watch/README.md)**　在「电脑 → 定时任务 → 新建任务」选私聊 Bot，再选「网页」，可以监听公开 HTTPS 内容变化或某个商品规格补货。核对后点「开始监听」才会发出请求。请使用非敏感的公开地址和你自己的模型凭据，模型调用可能计费。

**[文件变化](work/p10-product-polish/file-watch/README.md)**　在「电脑 → 定时任务 → 新建任务」选私聊 Bot，选择「文件」，勾选工作目录里的文件或文件夹。首轮只记录现状，之后有变化才交给 Bot。桌面需保持打开，模型由你配置，调用可能计费。

**[按事件运行](work/p10-product-polish/event-only/README.md)**　想让 Bot 只在构建失败时提醒你，在「电脑 → 定时任务 → 新建任务」选择私聊 Bot，把运行条件设为「MCP 事件」。只要桌面开着，就会按授权检查事件，无需填写执行时间。

上一版已配置的[定时任务附加触发器](work/p10-product-polish/routine-events/README.md)仍可管理。新任务按 Rakazo 规则在定时和监听之间二选一。

**[聊天框提及任务](work/p10-product-polish/routine-mentions/README.md)**　在 DS-Bot 聊天框输入 `@` 和任务名前几个字，选中一项或多项定时任务，按发送后核对接收方和指令。只选任务时不会发空消息。附带的正文留在当前会话，任务结果回到各自的 Bot。

**[页面运行任务](work/p10-product-polish/page-routines/README.md)**　在私聊动态页面点「编辑 → 添加任务按钮」，可选择同一 Bot 的定时任务。保存后每次运行都需要在桌面确认，回复留在原会话。

**[执行历史](work/p10-product-polish/routine-runs/README.md)**　在「电脑 → 定时任务」展开任务，可[修改时区与计划](work/p10-product-polish/routines/README.md)、确认立即运行。在「投递记录」查看执行结果、停止单独运行的私聊任务或跳到对应回复。运行会调用你自己配置的模型，可能计费。

**[日历和集合](work/p10-product-polish/collection-calendar/README.md)**　在「电脑 → 日历」创建跨日安排，切到「议程」查看两周计划。已有任务可从「电脑 → 集合」打开[记录详情](work/p10-product-polish/record-links/README.md)，设置时间后会出现在日历里。还可以在[表格、列表和看板](work/p10-product-polish/collections/README.md)中跟踪进度。此流程不需要模型密钥。

**动态页面**　[动态页面安装、试用和回退](work/p10-product-polish/page-kit/README.md)。可切换报表周期、填写表单、确认后提问、把页面引用放进草稿。只在可信页面填写非敏感数据。

**会话页面**　[页面内提问和查看最新卡片](work/p10-product-polish/page-ask/README.md) · [让 Bot 创建和更新会话页面](work/p10-product-polish/chat-pages/README.md)。让 Bot 用 `save_page` 保存内容，点击回复卡片打开，点卡片旁的箭头引用。会话和侧栏可分别置顶。会话页可由本会话的 Bot 读取，勿填入密钥。

**个人留存**　[把回复存成私有页面](work/p10-product-polish/reply-pages/README.md)。在私聊或群聊的 Bot 回复旁选「更多 → 创建私有页面」。可编辑、固定到侧栏、搜索标题和恢复旧版。分享需单独开启，链接仅限本机，退出主机后失效。

**未读**　[从指定消息标为未读](work/p10-product-polish/unread-from/README.md)。在回复的「更多」菜单选择起点，切回会话时从「新消息」分隔线继续读。右键侧栏会话可直接标为已读。

**引用与朗读**　[选段引用、收藏和朗读](work/p10-product-polish/message-speech/README.md)。选中原文按 Ctrl+L 插入引用。Bot 回复的「更多」菜单可朗读，右键 Bot 可选自动朗读新回复。Ubuntu 本机朗读需要 espeak-ng。

**消息**　[消息置顶与原文定位](work/p10-product-polish/message-pins/README.md)。把鼠标移到自己的消息旁点图钉，或从回复的「更多」菜单置顶。点会话标题旁的图钉回到原文。

**会话管理**　[普通会话排序和拖动入群](work/p10-product-polish/roster/README.md)。拖到群聊后先确认成员和共享目录。右键可恢复按最近活动排序。

**侧栏**　[跨分组置顶](work/p10-product-polish/sidebar/README.md)后可拖动排序，取消置顶会回到原分组。[稍后提醒与本机归档](work/p10-product-polish/inbox/README.md)继续可用。右键普通 Bot 或群可设置稍后提醒，提前查看不会改动提醒时间。收件箱仍可处理审批。本机归档只整理当前侧栏。

**群里派活**　[点名成员、查看审批、打开交付文件](work/p10-product-polish/group-cu/README.md)。试用版在群内输入 `请@小` 可以直接选人。Linux 实测包括两名成员交回同名文件后重启核对。

**聊天中的电脑操作**　[本机试用、审批、接管和复现](work/p10-product-polish/agent-cu/README.md)。展开电脑操作时间线，点 View live desktop 查看实时桌面。Linux 下已用脚本请求验证真实工具执行，外部模型需自行配置。

**Linux 试用**　[从 Chief 开场卡打开本机桌面](work/p10-product-polish/first-run/README.md) · DS-Bot 0.4.15，内嵌 DSH 0.3.0-rc.5。点击 Explore Hive Desk 可免密钥查看。Bot 执行任务需要使用者自己的模型。见[引擎升级与回退](work/p10-product-polish/rc5/README.md)和[Rakazo 全量迁移计划](work/p10-product-polish/comparison/PLAN.md)。下方旧演示版仍使用原引擎。

**接管键盘试用**　[本机演示与复验](work/p10-product-polish/keyboard/README.md) · Ctrl+N 新建，Tab 切到日期，Shift+Esc 释放控制。

</details>

## 现场展示 · Hivebot Local（Linux x64）

[19 秒中文实录](work/p10-product-polish/local/style/preview.mp4) · [原生外观适配](work/p10-product-polish/local/style/README.md) · [安装、演示与回退](work/p10-product-polish/local/README.md) · [功能对照和未完成项](work/p10-product-polish/local/SCOPE.md)

已构建的机器打开 **Hivebot Local → Computer → Hive Desk → Take control**。可直接演示本机接管、看板、笔记、终端、截屏和 Markdown 导出，无需 Rakazo 服务或 API Key。DS-Bot 提供原生团队、浏览器、电脑驱动与审批。Hivebot 新增独立桌面及交互。真实模型由接收方另行配置，Windows 桌面尚未验证。

## 历史 Linux 预览 · 旧版 DSH 录屏

[安装、试用和回退](work/p10-product-polish/rakazo/README.md) · [26 秒实录](work/p10-product-polish/rakazo/native.mp4) · [功能差距与动效清单](work/p10-product-polish/rakazo/INVENTORY.md)

基于 DS-Bot 0.4.15 和内嵌 DSH 0.2.2-rc.5。HiveBot 新增动态列表、任务进度、团队目录入口、建群时选目录和电脑状态，复用 DS-Bot 的群聊、文件夹管理、电脑驱动及审批。已有 Pstack 保留。可选的 Rakazo 任务面板使用你自己的服务与密钥。Linux 已做隔离回放，云端服务使用本地测试响应，Windows 只验证了接口与语法。此版本需独立构建。

## 当前桌面外观 · DS-Bot 0.4.15

已在使用原生团队的同学，直接[下载 Hivebot Sand](downloads/hivebot-sand.zip)，按[图文步骤](work/p10-product-polish/grok-ui/README.md)装到 DS-Bot 的窗口插件目录。外观包独立运行，无需 SuperAgent、重新配置模型或更换基座。支持浅色、深色，另含可选的 Hivebot Motion，需在「设置 → 插件」批准。[桌面实录](work/p10-product-polish/grok-ui/preview.mp4)

## 课程交付存档 · DS-Bot 0.4.7

<details>
<summary>历史课程包，含已停用的 SuperAgent 路线。当前版请勿执行本节安装命令。</summary>


**给第一次来的人：Hivebot 是什么、装了能干什么。** Hivebot 是给开源桌面应用 [DS-Bot](https://github.com/Fei-Craft/DS-Bot) 配上的一套东西：一条命令把 DS-Bot 配好、接到你自己的模型网关上（安装器）；一个跟在它的助手 Chief 身后记账、不插话的插件（DSH SuperAgent）；还有几条命令告诉你装没装对、模型通不通（健康检查）。装好以后你跟 Chief 说要做什么，它把活派给 Bot、把结果报回来——建 Bot、建群、@Chief 派活、在团队工作区拿到文件，这些是 DS-Bot 本来的能力。

**想装**：照下面「一键开始」做，卡住了看[逐步教程](scripts/dsbot-provision/README.md)。2026-12-10 让一个没见过这个项目的人只照文档走了一遍：从开始做算起（clone 和下载都在内），装好并验证大约 15 分钟，再走一遍主路径约 3 分钟。

下面几段是技术上的说法。DS-Bot AppImage + DSH SuperAgent 双插件产品形态。内部代号 pbots。

```
┌────────────────────────── Hivebot ──────────────────────────┐
│  app/superagent            DSH SuperAgent 插件（watch 记账）
│  scripts/dsbot-provision/  安装器（provision.sh / uninstall.sh）
│  scripts/                  健康检查 / 验收回归 / Windows 增强包
└──────────────────────────────────────────────────────────────┘
```

基底：[DS-Bot](https://github.com/Fei-Craft/DS-Bot)（独立 Electron AppImage，自带 pinned DSH）。
SuperAgent 作为 dsh 插件与其同 profile 共存：Chief 仍是 DS-Bot 原生主 bot，多 bot 编排由 ds-bot 原生 TEAM_TOOLS 提供；SuperAgent 盯住 Chief 会话（masterId 自动发现）做 watch 记账——只记账，不替 Chief 派活，不往 Chief 的对话里插话。

## 一键开始（Linux 桌面）

```sh
git clone https://github.com/CrepuscularIRIS/Hivebot && cd Hivebot
APPIMAGE="$HOME/DS-Bot-0.4.7-linux-x86_64.AppImage"   # 换成你的 AppImage 路径，记得 chmod +x；下载地址与 sha256 见教程
bash scripts/dsbot-provision/auto-update.sh off   # ⓪ 关掉 DS-Bot 的自动更新（否则它第一次退出时会把 AppImage 换成没验证过的版本，第 ③ 步的文件就没了）
"$APPIMAGE"                    # ① 首启一次（弹出 Help improve DS Bot 就点 Continue），窗口出来后完全退出。没出窗口、终端报 libfuse.so.2 就是系统缺 FUSE：照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）
# ② key 交给 DS-Bot 的办法见 scripts/dsbot-provision/README.md 第 2 步——最省事是在 DS-Bot 的 Settings → Models → LiteLLM (local) 里粘进去（第 ④ 步启动后做）
scripts/dsbot-provision/provision.sh "$HOME" --appimage "$APPIMAGE"   # ③ 安装
"$APPIMAGE"                    # ④ 启动，给 Chief 选「glm-5.3-flash · LiteLLM (local)」
DSBOT_HOME="$HOME" scripts/health-check.sh            # ⑤ 期望末行 RESULT: SuperAgent 就绪（绑定一致性未核对）
scripts/model-check.sh                               # ⑥ 没回话时用它分清：网关停 / key 不对 / 没有这个模型
# 装完、验证完，再照教程第 5b 步走一遍主路径（建成员 → 建群 → @Chief 派活 → 拿到结果）
```

需要：Linux x64、DS-Bot 0.4.7 AppImage（0.3.8 也实证过）、一个 OpenAI 兼容网关及其 key（默认 `http://127.0.0.1:4001/v1` + `glm-5.3-flash`）、能访问 npm registry。用 `--appimage` 不用另装 Node / pnpm。② 做漏了（DS-Bot 还不知道 key），首屏就没有模型按钮。

逐步教程与排障：`scripts/dsbot-provision/README.md`。Windows：`scripts/win-package/README.md`（增强包按 DS-Bot 0.4.7 制作：`setup.bat` 一键，`uninstall.ps1` 撤销；Windows 真机实测还没做，目前只在 Linux 上等价验证）。

## 结构速览

| 目录 | 内容 |
|---|---|
| `app/superagent/src/` | Runtime（master 发现/重绑/锁自愈）、engine（eval→decide→ticket）、executor（worker 会话） |
| `scripts/dsbot-provision/` | `provision.sh` 安装（模板化 patch yml + 插件安装 + bundle 注册）、`uninstall.sh` 撤销，失败可安全重试 |
| `scripts/fresh-boot.sh` | 干净 home 回归（A1 引擎→A1.5 预配置→A1.6 升级→A2 Chief→A5 权限→A3 kickoff→A4 编排） |
| `scripts/health-check.sh` | 健康读数（引擎/web/Chief/orchestrator；桌面安装走到编排面） |
| `scripts/model-check.sh` | 模型链路自检：一条命令分清网关停、key 不对、网关上没有这个模型 |
| `scripts/win-package/` | Windows 增强包（官方安装器 + SuperAgent overlay，`setup.bat` 一键） |
| `work/integration-rebuild/` | 状态汇总（STATUS-2026-11-20.md）、试跑记录、功能对照 |

## 文档

- 安装教程（Linux 桌面）：`scripts/dsbot-provision/README.md`
- Windows：`scripts/win-package/README.md`
- 更新说明：`docs-public/RELEASE-NOTES.md`
- 配置指南：`docs/CONFIG-GUIDE.md`
- 公开 README（发布树）：`docs-public/README.md`

给维护者（内部资料：打磨计划、验收标准和证据；不看也能装用）：

- 当前状态与证据：`work/integration-rebuild/STATUS-2026-11-20.md`
- 打磨计划、验收标准与证据：`work/p10-product-polish/PLAN.md`

</details>
