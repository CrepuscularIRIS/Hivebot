# Hivebot Local 3 · 第 12 周交叉验收简报

[3a37da5b0 最新演示计时](../demo-local/3a37da5b0/README.md) · [图形故障](../desktop-recovery/README.md) · [模型试连反例](../model-probe/README.md)

2026-12-27 · [PR #164](https://github.com/CrepuscularIRIS/Hivebot/pull/164) · [基线与验收范围](../PLAN.md) · [30 分钟记录表](mvp1-acceptance.md) · [演示和回滚](../demo-local/mvp1-demo-script.md)

## 一分钟汇报

我们把早期复现 Grok Bot 的方向调整为在 DS-Bot 上接入 Rakazo 的工作流。现场可展示 Chief 建成员、群聊交付、单次审批后在隔离桌面操作、重启后找回同一份文件。还可以从浏览器选中文字，放入某个 Bot 的已有草稿。团队自己的工作集中在模型分工、权限衔接、文件归属、桌面恢复、安装和回归。

Linux 用脚本提供模型回复，真实运行桌面、引擎和工具。三遍自动演示用时 117、115、114 秒（应用 3a37da5b0）。最值得核查的误判是把 Windows CI 的绿色状态当成 WSLg 实机可用。我们按 Windows Git 配置重新检出后，发现安装器校验能通过，验收脚本却会卡在第一条 Bash 设置。已修换行并加入回归。真实 Windows 安装、真实分工和外组签字仍缺证，暂不作交叉验收结论。

## 开发沿革与边界

| 里程碑 | 可追溯记录 |
|---|---|
| 从逆向研究转向复用 | 早期方向来自项目组回顾。公开仓库首个[集成快照](https://github.com/CrepuscularIRIS/Hivebot/commit/4b922fde65374e8d3c83c549f266ae5697057bad)已经是 DS-Bot 和 SuperAgent，不能用它证明更早的选型过程或自动推荐。 |
| 原生桌面适配 | [Sand 外观和动效](https://github.com/CrepuscularIRIS/Hivebot/commit/edb9c22c109178856fdb1ed54635e60e46de3e2a)复用 DS-Bot。当前集成版使用 DS-Bot 0.4.15、DSH 0.3.0-rc.5，已退出 SuperAgent 路径。 |
| Pstack 与 Windows | [派工、记忆和配额](https://github.com/CrepuscularIRIS/Hivebot/commit/f0c7c094d0b3ee8a644ab20ed6a9c54e6165f04a)及 [WSLg 单机入口](https://github.com/CrepuscularIRIS/Hivebot/commit/b1ad9fc05a2df454dc25bcc61a04e4cb93301894)将 Poteto Wish Coding 的方法接入 Hivebot。 |
| 可靠性 | [20 轮回归](../soak/README.md)、[故障恢复](../faults/README.md)、[计时演示](../demo-local/timing.txt)都有相应构建和测试条件。 |
| Rakazo 对齐 | [88 项](../comparison/TRIAGE.md)中 70 项有局部证据，18 项待核，跨端完整签收 0 项。另列[路由差异和接口变化](../comparison/routes/README.md)。 |

[84869fcfa 云端回放摘录](ci-84869fcfa.txt)记录了 20 轮 Linux 桌面交付、回环模型、模拟团队服务及分享文件导入。浏览器右键菜单另见[本机实测](../share-in/README.md)。

按顺序阅读[规格边界](spec-boundpoints.md)、[规格坏点](spec-badpoints.md)、[误判日志](ai-hallucination-log.md)和[补丁跟踪](mvp1-patch-list.md)。交叉验收前先由另一组确定演示人、记录人和提问人。验收方只在看到证据后签字。
