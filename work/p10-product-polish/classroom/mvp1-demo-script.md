# MVP1 课堂演示与回滚（30 分钟）

**目标。** 验收组要能指给同学看哪位 bot 接单、谁写了文件、插件做了什么。下面是课堂人工演示草案；AC-8 另需三次全新 home 的无人演示日志。版本、模型与操作系统见[简报](README.md)和[PLAN](../PLAN.md)。

**课前准备。** 准备可丢弃的 Linux 桌面测试账户或虚拟机，以快照保存接入前状态。使用者从上游取得 0.4.7 AppImage、核对 PLAN 中完整 SHA-256，并自备可用的网关访问权限。真实 key 只输入本机终端；截图裁掉带 token 的地址。课堂若用预装快照，填写“预装演示”；另约新手用干净系统在下载前启动 AC-1 计时。复制下列合成数据即可，无需导入私人会话。

| 时间 | 操作与来源 | 当场应留下什么 |
|---|---|---|
| 0–3 分钟 | S1 验收组记录系统、机器型号、起始快照、仓库提交和包摘要。启动 DS-Bot。[DS-Bot] | 时间、版本与 Chief 初始屏。预装机器注明安装发生在课前。 |
| 3–7 分钟 | S2 按 README 选择 `glm-5.3-flash` 并等 Chief 开场。[DS-Bot] 运行下方模型与健康检查。[Hivebot] | Chief 首条消息、模型检查结果、绑定与审批读数；首屏缺模型就记录实际提示。 |
| 7–11 分钟 | S3 在成员界面新建 `Recorder-A`，职责填“记录课堂验收结果”；建一个含 Chief 与该成员的群聊。[DS-Bot] | 截图中同时看见成员名和群聊参与者。 |
| 11–16 分钟 | S4 在该群聊用界面提及 Chief，发送下面的任务。[DS-Bot 的群聊和 TEAM_TOOLS] | 记录派活、worker 会话中的写入，以及群里返回的结果；若只能私聊成功，分别记两条结果。 |
| 16–19 分钟 | S5 在团队工作区打开文件，对照内容、作者、重复消息。用健康检查展示插件跟随的 Chief 会话和权限。[DS-Bot 文件与消息；Hivebot 记账与诊断] | 文件、群聊及健康读数各留一份；若只能展示后台读数，AC-3 仍待验。 |
| 19–24 分钟 | S6 抽查 [PR #10](https://github.com/CrepuscularIRIS/Hivebot/pull/10) 和一次合并后回归，按验收表核对 Agent 评审、人工裁决、整改及复查。 | 填写原文链接、对应提交、审查者和缺失的环节。 |
| 24–30 分钟 | S7 演示下方撤销步骤，验收方填结论，选一条 Spec 坏点作一分钟快报。 | 卸载输出、复查人和结论；超时记在实际中断的步骤。 |

**演示数据 A。** “请把这项工作交给 Recorder-A：在团队工作区新建 classroom-A.txt，文件里只写一行 HIVEBOT-A-OK。请由 Recorder-A 写文件并把结果回到本群。” 沿用相同规则可取 B、C；每遍用新环境、成员名和文件名的后缀须一致。

**操作命令。** 在测试账户、从仓库根目录执行。先按[安装说明](../../../scripts/dsbot-provision/README.md)首启再完全退出；从同一终端按教程方式 B 安全输入并导出网关 key。健康检查在应用运行时另开终端执行；模型检查所在终端也须具备相同的网关环境。

```sh
APPIMAGE="$HOME/DS-Bot-0.4.7-linux-x86_64.AppImage"
sha256sum "$APPIMAGE"
scripts/dsbot-provision/provision.sh "$HOME" --appimage "$APPIMAGE"
"$APPIMAGE"
```

```sh
scripts/model-check.sh
DSBOT_HOME="$HOME" scripts/health-check.sh
```

**回滚。** 完全退出 DS-Bot，在同一测试账户和设过 APPIMAGE 的终端运行下列命令。默认保留插件记账状态，重新启动原基座检查原有会话、设置和插件列表。要复演或回到接入前的完整测试环境，先把本次证据复制到快照之外，再还原课前快照。卸载逐字节等价另按 AC-6 验。

```sh
scripts/dsbot-provision/uninstall.sh "$HOME" --appimage "$APPIMAGE"
```

**故障口径。** 网关停后恢复服务并点 Retry；key 错应更正进程环境、完全退出重开再 Retry；静默断网的首次重试提示实测约 5 分钟；版本不符应回到已验证的包，保留安装器和健康检查的原始提示。见[故障截图与日志](../evidence/m3-fault-injection-2026-12-08/README.md)及[版本门槛](../evidence/m1-version-gate-2026-12-08/README.md)。

### Windows 11 课堂场次

沿用相同的 S1–S7 和演示数据。课前准备一份 Windows 11 x64 快照，在桌面放置[增强包和独立取得的官方安装器](../../../scripts/win-package/README.md)。S1 记录 Windows build、包摘要以及是否预装，从开始菜单打开 DS Bot。S2 在新 PowerShell 中运行解压目录的 health-check.ps1。S3–S5 继续在原生界面操作，在团队工作区（默认 %USERPROFILE%\DS Bot）打开同编号文件。S7 从系统托盘退出 DS Bot，运行解压目录的 uninstall.ps1，重新启动检查会话。使用 PowerShell 命令时见[实跑记录与复现命令](../evidence/m4-windows-2026-12-09/README.md)。

记录接单路径。Windows 开发自测点名的是 Recorder；课堂数据 A 要求点名 Chief 让它委派。请将实际的派活人、回报人和文件内容一起填进验收表。
