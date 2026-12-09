# Hivebot Windows 安装教程

适用于 Windows 11 x64、DS-Bot **0.4.7**（内嵌 DSH **0.2.2-rc.5**）和 Hivebot SuperAgent **0.1.0**。你会用 DS-Bot 的原生 Chief 和群聊完成一件小任务，并用 Hivebot 的工具确认插件已经就绪。

## 1. 准备两份下载和一个模型账户

1. 从 Hivebot 交付目录下载 [Windows 增强包](../../downloads/dsbot-superagent-0.4.7-win-x64.zip)，在资源管理器选“全部解压”。请在解压后的文件夹操作。若你在读包内的 README，此步已完成。
2. 到[DS-Bot 上游 v0.4.7 下载页](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.7)获取 **DS-Bot-0.4.7-win-x64.exe**，原文件名放在 **setup.bat** 旁。该目录里还应有 setup.ps1、install.ps1、health-check.ps1、uninstall.ps1 和 overlay 文件夹。已装同版本的用户可直接运行增强包。
3. 准备一个能从这台 Windows 访问的 OpenAI 兼容模型网关，向提供方索取 **Base URL、模型 ID 和 key**。本机网关的示例为 `http://127.0.0.1:4001/v1`、`glm-5.3-flash`。如果网关在另一台机器，填写提供方给你的地址；Windows 上的 127.0.0.1 指 Windows 自己。传输真实 key 时优先使用 HTTPS 或受信任的本地连接。
4. 如有旧会话，先完全退出 DS-Bot，将数据目录（默认 `%USERPROFILE%\.ds-bot`）复制到单独的备份目录，记下原基座版本。初次使用可直接继续。安装增强包不需要单独安装 Git、Node、npm 或 pnpm。

可在解压目录的 PowerShell 窗口用下列命令核对上游 exe。setup.bat 也会在首次运行安装向导前自动校验。

```powershell
Get-FileHash .\DS-Bot-0.4.7-win-x64.exe -Algorithm SHA256
# D07BC29336B4A44BC8578B01F1BF83D5CF8CAC7EF3B362C44F97E4D880076E0E
```

## 2. 双击安装

1. 双击 **setup.bat**。若还没装 DS-Bot，按上游安装向导操作。若向导结束时启动了程序，在系统托盘找到 DS-Bot，选择 **Exit**。回安装窗口按回车。
2. 按提示依次填网关地址、模型 ID、key。前两项可以按回车采用上述默认值。key 采用隐藏输入，已保存到当前 Windows 用户环境时可直接回车。增强包把 key 保存为当前用户的环境变量 `DSH_LITELLM_API_KEY`；同一用户的其他程序可能读取它。
3. 等到窗口显示“安装完成”，记下其打印的数据目录和安装记录路径。从开始菜单重新打开 **DS Bot**。首次隐私设置按个人意愿选择，再进入团队窗口。课堂需固定 0.4.7 时，在 DS-Bot 的设置 → About 中关闭 Automatic updates，再核对版本。Windows 可在后台下载新版并在退出时安装；“稍后”只会关闭这次弹窗。
4. 在 Chief 首屏找到 **LiteLLM (local)** 下的模型，点击你配置的模型 ID，等 Chief 先开口。选择模型后长时间没回复时，按第 5 节排查。
5. 回到解压目录，地址栏输入 `powershell` 并回车，然后运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\health-check.ps1
```

末行为 `RESULT: SuperAgent ready` 表示本机插件状态接口有就绪的主会话，权限匹配默认的 `workspace-write / ask`。模型是否能回复，须由实际对话验证。这里的 ExecutionPolicy 参数只作用于新启动的 PowerShell 进程。

## 3. 用群聊完成第一个任务

在原生团队界面选择添加成员，取名 **Recorder**，职责填“记录验收结果”。新建群聊，将 Chief 和 Recorder 都加入。在群聊中通过成员选择器提及 Recorder，发送“请在团队工作区写一份 classroom-A.txt，内容为 HIVEBOT-A-OK，写完后在本群回复文件名”。在团队工作区（Windows 默认位置为 `%USERPROFILE%\DS Bot`）打开文件核对内容，在群里核对回复。需由 Chief 协调时，在群里点名 Chief，让它指派 Recorder，记录实际接单人。

桌面、Chief、群聊、成员和工具调用来自 DS-Bot。Hivebot 的插件在后台跟随 Chief 记账，安装器负责配置合并，健康检查读取插件状态。以上任务可用于课堂计时，结果与截图应由验收者自己保存。

## 4. 升级、撤销与回滚

- **重装或升级同一基座的增强包**。完全退出应用。解压新的增强包，重新运行 setup.bat，用原来的网关地址与模型，key 可沿用。安装器检查插件摘要，保留其他配置，更新安装记录。
- **撤销增强包**。先退出 DS-Bot，然后在解压目录运行下方命令。默认保留会话、记账状态和用户 key；重新打开 DS-Bot 可继续使用原生界面。卸载 DS-Bot 本体可另从 Windows“已安装的应用”操作。
- **回滚基座或整个测试环境**。使用升级前保留的对应版本和数据备份；在虚拟机演示里可恢复课前快照。先把本次作业与证据另存，再恢复快照。仅在确定要删除插件状态或已弃用的用户 key 时，才分别给卸载脚本加 `-PurgeState` 或 `-PurgeKey`。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\uninstall.ps1
```

## 5. 常见现场问题

| 看到的情况 | 处理方法 |
|---|---|
| 找不到官方 exe、摘要不符或安装版本不对 | 从第 1 节的上游链接重新核对文件名和版本。准备好 0.4.7 后重跑。 |
| 报 DS-Bot 正在运行 | 从托盘 Exit，等退出完成再重试。仅关闭团队窗口可能还留有后台进程。 |
| Chief 看不到模型 | 核对地址、模型 ID 和 key。重跑 setup.bat 录入，然后完全退出并从开始菜单重开。模型按钮出现后再做首条对话。 |
| 网关停、网络无响应、key 错误 | 先核实网关在线、该 key 有权限且模型在账户内。网关恢复后点 Retry；换 key 后重开应用。无响应时界面的首次重试提示可能需要数分钟。 |
| 健康检查失败 | 按错误提示区分缺安装记录、引擎未启动与主会话尚未就绪。核对自定义数据目录、等待 Chief 开场再查。遇到权限差异保留读数，保持审批开启。 |
| 数据放在自定义目录 | 完全退出后用 install.ps1 的 `-DataRoot` 指向实际目录；health-check.ps1 和 uninstall.ps1 同样传入该路径。非默认安装目录用 `-InstallDir` 指向含 DS Bot.exe 的目录。 |

团队复查可从仓库的 `work/p10-product-polish/` 查看版本基线、Windows 证据和课堂署名表。分发的 zip 仅含 Hivebot 增强层及其运行依赖；基座安装器由使用者自行从上游获取。
