# Hivebot

Hivebot 是一个桌面多 bot 工作台。你可以让 Chief 创建成员，在群聊里指派任务，再打开团队工作区核对成员交回的文件。当前验收基线为 **DS-Bot 0.4.7、内嵌 DSH 0.2.2-rc.5、Hivebot SuperAgent 0.1.0**。[版本、平台与验收条件](work/p10-product-polish/PLAN.md)

## 安装并完成第一个任务

准备一个你有权使用的 OpenAI 兼容模型账户，向提供方取得**网关地址、模型 ID、你自己的 API key**。Hivebot 不提供模型账户。每位接收者在自己的设备上填 key。

| 平台 | 怎么开始 |
|---|---|
| Windows 11 x64 | [下载增强包](downloads/dsbot-superagent-0.4.7-win-x64.zip)并解压，从[上游发布页](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.7)下载同版本 x64 exe，放在 setup.bat 旁。双击 setup.bat，按提示填写自己的网关、模型和 key，key 隐藏输入。打开 DS Bot，在 Chief 页面选择刚配置的模型。[外组自动配置与体验单](work/p10-product-polish/classroom/START-HERE.md) · [完整安装、排障与卸载](scripts/win-package/README.md) |
| Linux x64 | 从上游获取 0.4.7 AppImage，首启并完全退出。在 Bash 中隐藏输入自己的 key 并导出为 `DSH_LITELLM_API_KEY`，运行 provision.sh 时用 `--base-url` 和 `--model` 指向自己的账户，再从同一终端启动 AppImage。[含完整命令的 Linux 教程](scripts/dsbot-provision/README.md) |

首次体验可以建一名 Recorder，在群里请它将一行指定文本写到团队工作区，并回报文件名。核对群里是谁回复、文件里实际写了什么，再运行健康检查确认 SuperAgent 已绑定 Chief，审批为 `workspace-write / ask`。Windows 11 已留存开发侧的安装计时、群聊回执和文件摘要。新手计时与课堂署名由验收组现场完成。[实跑证据](work/p10-product-polish/evidence/m4-windows-2026-12-09/README.md) · [验收表](work/p10-product-polish/classroom/mvp1-acceptance.md)

## 插件和产品各做什么

| 组件 | 贡献与可见结果 |
|---|---|
| DS-Bot 与其内嵌 DSH（上游） | 提供桌面、Chief、成员、群聊与原生 TEAM_TOOLS。Chief 通过这些工具组织团队。DS-Bot 也提供本地 Agent 的 ACP 接口。 |
| SuperAgent（Hivebot） | 作为 DSH 插件注册在 DS-Bot 的 profile，发现并跟随 Chief 会话，记录触发和处理结果。该集成保留原生 Chief 的工具、对话和审批。当前可通过健康检查核对绑定，主界面展示记账结果仍是开放验收项。[插件源码](app/superagent/src/) |
| 安装器、Windows 增强包和诊断（Hivebot） | 合并模型路由和插件配置，记录基座版本，支持重装、卸载和健康检查。用户自行从上游获取基座。[交付文档](work/p10-product-polish/DELIVERY.md) |

## 这个产品怎样开发出来

早期团队做过 GrokBot 行为研究和自建原型。为判断是否值得继续逐项重做，自动化开发流程调研了可复用项目。2026 年 11 月 20 日的隔离试跑和对照表推荐 DS-Bot：它在当时环境跑通了桌面和真实模型，已有我们需要的 Chief 开场与群聊。团队采纳建议，归档旧原型，把开发投入转到 SuperAgent、安装体验和稳定性。[选型原文](work/integration-rebuild/FEATURE-COMPARE.md) · [迭代简报](work/p10-product-polish/classroom/README.md)

**今天的开发流程运行在开发者自己的 DSH 原生 PTC 中。** Autopilot Dev 的 Wish 会替提出需求的人补充可能遗漏的目标和验收问题；异步顾问在实现过程中提醒风险、提出下一步；长期 Goal 顾问在达到触发条件后核对进度。Worker 负责实现和测试，独立审查员在非平凡代码任务末尾检查实际改动。团队决定需求取舍，外组根据证据给出课堂结论。开发者可在 DSH 的 Wish 顾问面板查看哪些建议真正触发、如何回复。安装产品只需上表列出的基座、增强层和自己的模型账户。[Autopilot Dev](https://github.com/CrepuscularIRIS/autopilot-dev) · [本项目的 DSH 开发与验收约定](CLAUDE.md)

[已知缺陷](docs/product/KNOWN-ISSUES.md) · [更新说明](docs-public/RELEASE-NOTES.md) · [演示与回滚](work/p10-product-polish/classroom/mvp1-demo-script.md)
