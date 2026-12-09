# Windows 11 安装、群聊与回滚实测

## 测试对象

| 项目 | 本次取值 |
|---|---|
| Windows | Windows 11 Pro x64 build 26100、Windows PowerShell 5.1.26100.1。从安装 ISO 启动，安装到空白 72 GiB 磁盘。QEMU/KVM q35、6 vCPU、8 GiB 内存。 |
| 宿主 | Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，Intel Core i9-14900K。 |
| 上游 | DS-Bot 0.4.7，内嵌 DSH 0.2.2-rc.5。Windows exe 的 SHA-256 为 d07bc29336b4a44bc8578b01f1bf83d5cf8cac7ef3b362c44f97e4d880076e0e，由[上游提供](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.7)。 |
| 增强层 | Hivebot SuperAgent 0.1.0。最终 ZIP 的 SHA-256 为 e6ed475f65dc9d35182a8c310f4183a566eb437c3845f963db728a0db9abc9f3。[下载清单](../../../../downloads/SHA256SUMS) |
| 模型 | LiteLLM / glm-5.3-flash，客机通过仅供本次测试的宿主代理连接真实模型。个人凭据独立于安装包和记录。 |

## 第一台空盘 Windows 11

1. 首次运行时原生可执行文件及用户数据目录均不存在。实测带缓存的上游 exe、静默安装、预先提供测试 key 的路径，从取测试包到生成 verified 安装记录用时 **136.7 秒**。此轮增强包为开发构建 2d20755f…，最终 ZIP 单独复验。[安装摘要](first-install.txt)
2. 在实际桌面选模型，观察 Chief 自主开场，通过桌面产品接口建立 Recorder 和群聊、发送带唯一编号的任务。成员在群里回复文件名，磁盘文件 classroom-be73ea.txt 内容与 HIVEBOT-be73ea 匹配。健康检查读到正在运行的主会话和 workspace-write / ask。[桌面与健康读数](first-desktop.txt) · [群聊截图](win11-group-result.png)
3. 用额外的隔离数据目录保留一份原始配置，安装两次、卸载，重新计算配置文件 SHA-256。另在真实桌面使用过的目录撤销增强层并检查原生数据仍在。[撤销与摘要](first-lifecycle.txt)

## 自动回归与复跑方法

[GitHub Windows runner](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/48242794007) 使用 windows-2022 和 Windows PowerShell，从上游获取 exe，校验真实 ZIP 及内含脚本，安装两次再撤销。该任务在 PR 和合入 main 时触发。它覆盖安装生命周期，桌面群聊使用独立的 Windows 11 实验记录。[CI 步骤与结果](github-windows-job.json) · [Linux 等价回归](linux-equivalence.txt)

人工复跑请按[详细安装教程](../../../../scripts/win-package/README.md)从空白 Windows 用户或虚拟机开始。使用新的测试用 key 和会话编号，拍下模型选择、Chief 首条消息、群里成员的回复，并保存文件内容和 health-check.ps1 输出。上游的自动更新会改变下一次启动时的版本；固定基线时应在设置 → About 确认 Automatic updates 状态。工程排障客机上实际出现过 0.4.9 的提示。[现场截图](update-prompt.png)

要复跑自动桌面测试，从仓库根目录打开当前用户的 PowerShell。在专用测试账户中运行安装教程，完成安装后保留首次模型选择页给脚本操作。完全退出 DS Bot，在能读取已保存网关 key 的新 PowerShell 窗口运行：

```powershell
$install = Join-Path $env:LOCALAPPDATA 'Programs\DS Bot'
Start-Process "$install\DS Bot.exe" -ArgumentList '--remote-debugging-port=9325'
& "$install\resources\primary-runtime\dependencies\node\bin\node.exe" .\scripts\win-package\tests\desktop-smoke.mjs
if ($LASTEXITCODE) { throw "Desktop probe failed ($LASTEXITCODE)" }
```

测试向真实模型发请求并创建一名成员、一个群和一个文件。默认模型为 glm-5.3-flash；用其他模型时提前设置 HIVEBOT_TEST_MODEL 并在记录中注明更换。通过后检查群聊里只有一条该编号的任务，成员已回复指定文件名，且工作区磁盘内容与请求一致。运行健康检查后从系统托盘退出原生应用。在同一个仓库根目录窗口执行安装生命周期测试，将路径换成实际的增强包解压目录：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\win-package\tests\lifecycle-smoke.ps1 -Package "$env:USERPROFILE\Downloads\Hivebot QA"
```

独立新手的 30 分钟测试由外组自行计时；Windows 长跑 20 轮、四种故障的界面与恢复、完整文件清单还原和三遍无人演示分别保留在[验收表](../../classroom/mvp1-acceptance.md)。这里的秒数和自动运行记录均属开发自测。
