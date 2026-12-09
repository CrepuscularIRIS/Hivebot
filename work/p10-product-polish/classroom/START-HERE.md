# 外组从这里开始：在 Windows 上体验 Hivebot

你将让 Chief 带领一名叫 Recorder 的成员，在群里完成一个写文件的任务。请用 Windows 11 x64 测试账户。若要测“新手 30 分钟”，在首次下载前开计时器，按下面的步骤独立操作。课前已经装好的机器在记录上写“预装演示”。

## 1. 让安装器自动配好 DSH 和 SuperAgent

1. 从模型网关提供方取得**这台 Windows 能访问的网关地址、模型 ID 和自己的 key**。地址形如 `https://你的网关/v1`。只有网关运行在这台 Windows 上时，才使用默认的 `127.0.0.1`。key 在安装窗口隐藏输入，保存在当前 Windows 用户下。交给外组时请用接收者自己的 Windows 账户或干净虚拟机，让对方自行输入；预装快照在录入凭据之前制作。
2. 下载 [Hivebot Windows 增强包 ZIP](https://raw.githubusercontent.com/CrepuscularIRIS/Hivebot/0a0d833cada8893c68c6398985a53c44811377e8/downloads/dsbot-superagent-0.4.7-win-x64.zip)，右键选“全部解压”。自行从[上游 0.4.7 发布页](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.7)下载 **DS-Bot-0.4.7-win-x64.exe**，将它放在解压目录的 **setup.bat** 旁。若已有其他版本或个人会话，先按[完整教程](../../../scripts/win-package/README.md)备份并核对版本。
3. 打开解压目录，在资源管理器地址栏输入 `powershell` 并回车，粘贴下方这一行。官方基座在当前用户下静默安装，Hivebot 向导接着询问网关地址、模型 ID 和 key。它会核对上游安装包、合并 DSH 配置、注册 SuperAgent 并写安装记录。验收机只需准备上述两份下载和模型账户。想看上游图形向导时可直接双击 setup.bat。

   ```powershell
   .\setup.bat -SilentBaseInstall
   ```

4. 看到安装完成后，从开始菜单打开 **DS Bot**。通过首次隐私选项，在 Chief 首屏选择你配置的模型，等它先开口。回到解压目录的 PowerShell，运行下方健康检查。末行应为 `RESULT: SuperAgent ready`，权限应为 `workspace-write / ask`。模型是否能完成任务在下一步确认。

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\health-check.ps1
   ```

模型没出现或没有回复时，核对网关是否能从 Windows 访问、模型 ID 和 key 是否属于同一账户。从系统托盘完全退出应用，重跑 setup.bat 更正输入，再从开始菜单打开。课堂固定 0.4.7 时，在应用设置 → About 核对版本及自动更新。[完整排障和撤销教程](../../../scripts/win-package/README.md)

**教师预装多次复演时**，若当前使用者已经在自己的 Windows 账户中通过向导保存了自己的 key，可以在解压目录执行下面这段，按提示输入实际网关和模型；随后安装阶段自动运行。请先完全退出 DS Bot。这里的计时归入“预装演示”。

```powershell
$gateway = Read-Host '请输入这台 Windows 可访问的网关地址（含 /v1）'
$modelId = Read-Host '请输入网关上的模型 ID'
$priorPause = $env:HIVEBOT_NO_PAUSE
$env:HIVEBOT_NO_PAUSE = '1'
try {
    .\setup.bat -SilentBaseInstall -UseSavedKey -BaseUrl $gateway -Model $modelId
    if ($LASTEXITCODE -ne 0) { throw "Hivebot 安装退出码 $LASTEXITCODE" }
} finally {
    $env:HIVEBOT_NO_PAUSE = $priorPause
}
```

## 2. 看效果，留下自己的证据

在原生界面新建成员 **Recorder-A**，职责填“记录验收结果”。新建一个含 Chief 和 Recorder-A 的群。在群聊输入框用成员选择器提及 **Chief**，发送：

> 请派 Recorder-A 在团队工作区创建 classroom-A.txt，文件只写一行 HIVEBOT-A-OK。完成后请 Recorder-A 在本群回复文件名。

打开默认团队工作区 `%USERPROFILE%\DS Bot`，核对文件内容、群内回报人和文件名。当场保存群聊截图、结果文件、健康读数、用时和需要别人解释的步骤。若只在直接点名 Recorder 时成功，把两次操作分开填。仓库已有 Windows 实测展示了直接点名 Recorder 的路径。[对照截图](../evidence/m4-windows-2026-12-09/receipt-group.png)

桌面、Chief、成员、群聊及 TEAM_TOOLS 来自 DS-Bot。Hivebot 团队交付 SuperAgent、增强包、安装与撤销脚本、健康检查。目前可以从健康检查核对插件绑定；验收表单列了“主界面能否看到插件记账”。

**结束或回滚**：保存证据，从系统托盘选择 Exit，再在解压目录运行下方命令。默认保留原生会话与当前用户的 key。课堂机若用一次性凭据，可按完整教程的选项清除。需要恢复整个课前环境时，先把证据另存，再还原测试机快照。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\uninstall.ps1
```

## 3. 按课程要求交回什么

| 课堂上的词 | 外组实际要做的事 |
|---|---|
| MVP1、Spec、AC | MVP1 是这次交付的可运行版本。Spec 写它应当怎么工作，AC 是能逐条判定的验收标准。例如 AC-4 要看实际权限读数。按[验收表](mvp1-acceptance.md)记录操作、证据和结论；缺截图或日志就标待证。 |
| Spec 坏点、AI 幻觉 | “崩溃后自动恢复”如果没有说明是恢复界面、会话还是在途任务，就把歧义记入[Spec 坏点](spec-badpoints.md)。AI 曾按 Linux 目录推断 Windows 安装结构，官方 exe 显示实际使用 app.asar，这类可举反证的误判记入[幻觉日志](ai-hallucination-log.md)。 |
| PR 闭环 | 打开[交付 PR #29](https://github.com/CrepuscularIRIS/Hivebot/pull/29)，分别记录 Agent 评审原文、人工裁决、整改提交及复查证据。绿色 CI 可证明自动检查通过；人工审查和外组签字另填。 |
| 结论与复查 | 验收组在验收表第 6 节勾“通过 / 整改 / 阻塞”并署名。一分钟汇报用“我们验了什么、证据是什么、结论是什么、最值得改的一条是什么”。有问题就进[补丁表](mvp1-patch-list.md)，演示组修完后**联系原验收方复查**，回填修复提交、复查证据、签字与日期。 |

按课程排班选组，顺序为「演示组 → 验收组」。0–5 分钟说明规则；5–35 分钟为 1→4、2→8、3→7、6→5；35–65 分钟为 4→2、8→1、7→6、5→3；65–85 分钟由验收组快报；85–90 分钟登记补丁和复查安排。每场 30 分钟的 S1–S7、演示数据和现场分工见[计时脚本](mvp1-demo-script.md)。课后将复核过的 AI 误判写入[团队规则](../../../CLAUDE.md)，再用补丁表梳理 MVP2 需求。
