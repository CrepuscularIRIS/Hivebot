# Hivebot 原生 Windows 桌面验证记录

[Windows 11 交叉验收核对单](WIN11-CHECK.md) · [PR #168](https://github.com/CrepuscularIRIS/Hivebot/pull/168)

[可选独立桌面与 V 自检](ISOLATED.md) · [本轮功能与证据](GOAL.md) · [从 68 文件的套件安装到真实点击](calls/full-kit.txt)。f2feb1e92 在 Windows Server 2025 托管机从 ZIP 安装、自检、单独测试、Bot 会话批准和撤权测试均通过。Windows 11 及真实模型仍需验收。

[全屏接管和会话权限](fullscreen/README.md) · [本机语音与 Windows 回放](speech/README.md)

## #166 初始套件记录

以下为历史记录，初版 ZIP 摘要见 windows.txt。SHA256SUMS 校验当前分支文件。

[安装、接回团队与回退](START-HERE.md) · [PR #166](https://github.com/CrepuscularIRIS/Hivebot/pull/166) · [工作流](../../../.github/workflows/windows-native.yml) · [文件校验](SHA256SUMS)

2026-12-27（美国东部时间），在 [Windows Server 2025 x64 托管机](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52221730872/job/161489001007)上通过空团队原生桌面测试。测试提交为 `dec0c1e90a205989ba73d2a8984e5d30eb8939b5`。用时以[日志摘录](windows.txt)的 UTC 时间为准。ZIP 解压、构建和自检步骤为 27 分 52 秒，工具链已就绪。此前有[依赖安装超时](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52216451278)及[桌面连接失败](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52218539399)。本次延长 CI 时限，按上游方式准备 Electron 目录，调整启动工作目录和测试环境后通过。未单独确定哪一项解决了连接问题。

## 验证范围

| 检查 | 结果与证据 |
|---|---|
| 交付物 | 17 个文件与源码一致。Windows 从解压包运行安装器和自检，按固定版本获取上游并检查 Electron、DSH、Office 技能、原生驱动包和界面标记。未模拟双击 CMD。 |
| 原生导航 | Playwright 连接独立 Electron，逐个点击 [Chats](chats.png)、[Activity](activity.png)、[Computer](local.png)。动态页为空，未测真实任务刷新。聊天截图中 Chief 动画与引导文字部分重叠，需在目标机核对停稳后的显示。 |
| 操控权限 | 从 Computer 点击 Control，打开 [DS Bot 原生权限页](permissions.png)。空团队开关为关，未启用键鼠控制。现有团队会保留原有授权。 |
| 接入与路由 | 3 项 Python 测试覆盖路径、锁、隔离和安装失败，1 项 Node 测试覆盖 Go 共用及 M4 独立路由。[合成配置](models.txt)五项匹配，错误 M4 端点被标记。启动原团队用模拟进程验证路径，未读取真实密钥。 |
| 兼容性 | [原有 CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52221730670) 的 Windows、Ubuntu 适配测试与桌面回归 3/3 通过。[Linux 隔离复验](linux.txt)仅验证组件与桌面交互。 |

## 如何复验

先在全新 Windows x64 测试账号按[教程](START-HERE.md)完成 I。要复现自动检查，在该提交的仓库根目录执行下列命令。最后一项使用独立临时数据目录和测试端口，生成四张 PNG。用户正常使用 P 或 S 无需 Python 的 Playwright 包。

```powershell
python -X utf8 -IB integrations/windows-native/native_test.py
node --test integrations/windows-native/models.test.cjs
python -X utf8 -IB integrations/windows-native/package.py --check
python -X utf8 -IB integrations/windows-native/native.py doctor
python -m pip install --only-binary=:all: playwright==1.62.0
python -X utf8 -IB integrations/windows-native/smoke.py native-shots
```

DS Bot 0.4.15 提供原生 Windows Host、Chief、消息、模型配置、电脑权限与驱动。Hivebot 复用 Local 4 的侧栏、动态与工作区入口，增加安装、预览、路径选择、自检与程序回退。程序安装在 `%LOCALAPPDATA%\HivebotNative`，只为新下载的 Electron 目录按上游脚本设置 Medium 完整性级别。原版程序和 WSL2 安装独立保留。原生版固定 DSH 0.2.2-rc.5，不含独立 Linux Hive Desk 和依赖 DSH 0.3 的 Pstack 增强。

[Windows 11 真机待验](../TODO.md)包括新用户限时首装、现有 Hive Dev 读写及重启、五模型真实调用、外部 API、电脑操控与撤权、程序回退与卸载。验收人 ______　机型 ______　版本 ______　用时 ______　证据 ______　结论 ______
