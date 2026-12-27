# Local 3 规格与边界

本轮依据[计划](../PLAN.md)及[逐项验收表](../comparison/FEATURES.md)。保留 DS-Bot 0.4.15、DSH 0.3.0-rc.5 和 Pstack v1。上游换版另轮留证，禁止把历史演示计时套用到新版本。

| 用户目标 | 成功条件 | 来源与约束 |
|---|---|---|
| 安装和更新 | 干净 Linux x64 与 Windows 11 各有首次使用者仅按 README 在 30 分钟内完成安装。另测断点重试、更新失败、回滚和卸载后数据对比 | Hivebot 提供安装器、检查与 Windows 源码包，使用者从 DS-Bot 上游获取基座。当前 Windows 入口依赖 WSL2、Ubuntu 24.04、WSLg。 |
| 从空团队交付 | 选择模型，Chief 开场，创建 Bot 和群，派工后得到一次回复、一张卡、可重开的正确文件。无重复或回灌 | 会话、Chief、TEAM_TOOLS、审批和界面主体来自 DS-Bot，DSH 运行模型与工具。Hivebot 补充导航、派工和文件归属等适配。 |
| 自主协作 | 在 T 模式 Hive Lab 提一个混合需求，保留实际任务、模型线路和验收结果。Lead 统筹，Plan 用 Kimi，Scout、Verify 和 Lead 用 DeepSeek，Build 用 GLM，Expert 用 MiniMax，Desktop 用 HY | [模型与密钥](../windows-local/START-HERE.md)由使用者自备。HY、DeepSeek 走 OpenCode Go。其余按各自供应商。Hive Dev 是单独的建队入口。 |
| 审批和记忆 | 取消授权后不能操作，单次审批不能变成长效授权。当前群的长期偏好不得写进相邻群 | [Pstack](../../../integrations/windows/wish/dsbot/methods.json)负责协作方法，Hivebot [策略](../../../integrations/rakazo/wish/pstack-policy.mjs)限制写入范围。验证候选、确认、回读和撤销。 |
| 恢复 | 20 轮不丢状态，正常退出和 Host 异常后都可继续，网关停、凭据错、断网和基座不符各有界面与恢复步骤 | [实测范围](../faults/README.md)只覆盖列出的场景。独立桌面不代表 Windows 原生应用控制。 |
| 分享 | 预览时无新增推理，按会话追加草稿，取消不影响原文，发出后不串台 | Hivebot 提供[右键扩展和分享选择器](../share-in/README.md)，DS-Bot 负责附件与草稿。系统分享、移动端和跨空间仍待核。 |

发布还要求演示连续三遍无人干预、审查闭环、独立签收、基座和各分发文件许可复核、公开下载与安装回退复验。课堂展示的时间不计作新手安装用时。
