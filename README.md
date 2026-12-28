# Hivebot

**在同一个桌面里给 AI 团队派任务、看进度、验收结果。** Hivebot 基于 [DS-Bot](https://github.com/Fei-Craft/DS-Bot) 和 DSH，保留原生聊天、团队和审批，把常用操作集中到聊天、动态和电脑三个入口。

[下载 Windows 原生版](downloads/Hivebot-Windows-Native.zip?raw=1) · [安装与接入已有团队](work/p10-product-polish/windows-native/START-HERE.md) · [Linux 演示录像](work/p10-product-polish/local/style/preview.mp4) · [更新记录](CHANGELOG.md)

![Windows 原生版的电脑页。左侧可切换聊天、动态与电脑，右侧保留 Chief 会话。](work/p10-product-polish/windows-native/local.png)

| 入口 | 可以做什么 |
|---|---|
| [Chats · 聊天](work/p10-product-polish/windows-native/chats.png) | 与 Chief 对话，创建成员和群聊，给指定成员分配任务。 |
| [Activity · 动态](work/p10-product-polish/windows-native/activity.png) | 集中查看待处理、进行中和未读的事项，回到相关会话跟进。刚创建的团队可能显示空列表。 |
| [Computer · 电脑](work/p10-product-polish/windows-native/permissions.png) | 打开文件、终端和浏览器，查看记忆、技能与插件，按成员管理电脑操控权限。 |

## 选哪个版本

| 使用场景 | 安装入口 | 桌面和引擎 |
|---|---|---|
| **Windows x64，优先体验三栏或接回已有 DS Bot 团队** | [Native 套件](downloads/Hivebot-Windows-Native.zip?raw=1) · [原生教程](work/p10-product-polish/windows-native/START-HERE.md) · `Hivebot-Native.cmd` | 原生 Windows，DSH 0.2.2-rc.5，无需 WSL |
| Windows 11 x64，需要独立 Hive Desk 和 Pstack 派工增强 | [Local 4 套件](downloads/Hivebot-Windows-Local.zip?raw=1) · [WSL2 教程](work/p10-product-polish/windows-local/START-HERE.md) · `Install-Hivebot.cmd` | Ubuntu 24.04、WSL2、WSLg，DSH 0.3.0-rc.5 |
| Linux x64，需要在本机构建 Local 4 | [准备上游安装包并构建](work/p10-product-polish/engine03/README.md#从-git-和自己的安装包构建) · [当前基线](work/p10-product-polish/local4-p0/README.md) | Linux 独立桌面，DSH 0.3.0-rc.5 |

三个入口都基于 DS-Bot 0.4.15。**原生版的 Computer 指向 Windows 本机**。如需在独立桌面观察 Bot 操作、接管鼠标或演示任务看板，请选 Local 4。

## Windows 原生版快速开始

准备 Git for Windows、Node.js 24 x64（含 npm）和 Python 3.11 或更高版本。用普通用户运行，预览无需 API Key。

1. 将 Native ZIP 完整解压到独立目录，例如 `D:\HiveNative`。双击 **Hivebot-Native.cmd**，按 **I** 联网下载固定版本的上游源码和依赖，在本机编译。看到 **Ready** 后再继续。
2. 再次打开同一入口，按 **P**。在独立预览里点 **Chats → Activity → Computer → Control**。确认能打开操控权限页即可，保持开关关闭。
3. 想让 Chief 回答时，在应用中配置自己的模型。已有团队的用户可按下节接回数据，无需从头建队。

首次解压、构建和自检在预装工具链的 Windows Server 2025 上耗时 **27 分 52 秒**。演示前请提前安装。打开原版 `DS Bot.exe` 仍会看到原版界面。

<details>
<summary>用 Git 安装或更新 Windows 原生版</summary>

在 PowerShell 中首次安装可运行以下命令。使用 Git 时无需再下载 ZIP。

```powershell
git clone --depth 1 --branch main https://github.com/CrepuscularIRIS/Hivebot.git Hivebot-Native
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location -LiteralPath .\Hivebot-Native -ErrorAction Stop
.\Hivebot-Native.cmd
```

已有干净的 `main` 副本时，先从托盘退出应用并备份数据。在仓库根目录运行 `git pull --ff-only origin main`，成功后运行 `.\Hivebot-Native.cmd` 并按 **I** 更新。只拉取代码不会更新已安装的桌面。

</details>

### 接回已有的 Windows 团队

**先从托盘彻底退出原版和预览版，备份原数据目录及工作区。** 启动后会直接读写原团队，沿用已有授权。请勿同时打开两份程序。

| 在原生启动器中选择 | 作用 |
|---|---|
| **T** · 选择团队 | 选择包含 `bot\state.json` 和 `profiles\ds-bot` 的数据目录，再选原工作区。核对路径后输入 `USE`。 |
| **D** · 自检 | 检查程序和五模型配置引用。`MATCH` 表示本地字段匹配，不会调用模型或核验额度。 |
| **S** · 启动 | 核对原来的群、成员、历史消息和权限。未选过团队时会打开预览。 |
| **R** · 回退 | 退出后切回上次成功安装的程序版本。数据需另从备份恢复。首次安装可直接退出并打开原版。 |

注意两个安装器的 **T** 含义不同。原生版接入现有团队，WSL2 版创建 Hive Lab 团队，配置 Pstack 派工和 continual-learning 记忆规则。[原生版排障与卸载](work/p10-product-polish/windows-native/START-HERE.md) · [WSL2 模型配置与回退](work/p10-product-polish/windows-local/START-HERE.md)

## 试一次团队协作

模型就绪后，在有两名以上执行成员的群里，用 @ 选择 Chief（Hive Lab 中选 Lead），试一项无需电脑操控的小任务。

> 请安排一位成员为“团队还没有动态”写两条空状态文案，每条不超过 15 个字。再请另一位成员检查字数和语气，最后告诉我推荐哪条、为什么。只在群里回复，不操作电脑。

从动态页跟进，再回到群聊核对两份候选、复核意见和最终建议。使用自己的服务商凭据，真实请求可能计费。请勿上传密钥、`.env` 或团队数据目录。

**已有团队保留原来的模型绑定。** 下表是 Local 4 [Pstack 七人团队](work/p10-product-polish/windows-local/START-HERE.md)的五模型配置。原生版可以检查这五条线路，接入时不会自动重建成员或改变服务商。

| 模型 | 服务商 | 分工 |
|---|---|---|
| DeepSeek V4.1 Flash | OpenCode Go | Lead 统筹、Scout 查证、Verify 复验 |
| Kimi K3.1 Pro | Kimi Coding | Plan 拆解需求、编写方案 |
| GLM-5.4 | 智谱 | Build 1 实现和测试 |
| HY 4.1 Flash | OpenCode Go | Desktop 看图、执行获准的电脑操作 |
| MiniMax M4 | MiniMax 直连 | Expert 独立评估和复核复杂决策 |

## 已验证到哪一步

- **Windows Native** 已在 Windows Server 2025 上从 ZIP 构建，自动点击三栏和原生权限页，空团队操控默认关闭。[截图与日志](work/p10-product-polish/windows-native/README.md) · [主线 CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52226195519)
- **Local 4** 已在 Linux 上验证独立桌面、五模型私聊和 Pstack 群派工。[实测与限制](work/p10-product-polish/local4-p0/README.md) · [两分钟演示](work/p10-product-polish/demo-local/mvp1-demo-script.md) · [功能索引](work/p10-product-polish/LOCAL-4-GUIDE.md)
- **仍待验证** 包括 Windows 11 新用户限时首装、原生版真实团队和模型调用、Windows 键鼠操控与撤权，以及 WSLg 整机体验。[待验清单](work/p10-product-polish/TODO.md)

## 项目分工与资料

[DS-Bot](https://github.com/Fei-Craft/DS-Bot) 提供界面主体、Chief、TEAM_TOOLS、群聊和原生审批。Hivebot 在此基础上适配 [Rakazo](https://github.com/elie222/rakazo) 的交互，提供三栏导航、工作区入口、安装器和自检。Local 4 还集成了独立 Hive Desk 和来自 Poteto Wish Coding 的 Pstack 派工方法。[Rakazo 逐项对照](work/p10-product-polish/comparison/TRIAGE.md)记录了已验证的部分和缺口。

当前版本已停用 SuperAgent。[早期课程包](work/p10-product-polish/README-0.4.7.md)仅供复盘。

[开发约定](DSH.md) · [版本基线](work/p10-product-polish/PLAN.md) · [测试与验收](docs/product/ACCEPTANCE.md) · [课程交叉验收](work/p10-product-polish/classroom/README.md) · [许可证](LICENSE)
