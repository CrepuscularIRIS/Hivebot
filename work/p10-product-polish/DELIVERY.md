# Hivebot · 交付清单

**交付对象**　需要在桌面上管理一个 bot 团队的小组。当前验收基线为 DS-Bot 0.4.7、内嵌 DSH 0.2.2-rc.5、Hivebot SuperAgent 0.1.0。团队分别维护插件、安装器、Windows 增强包和健康检查。Chief、群聊、桌面界面及 TEAM_TOOLS 由 DS-Bot 提供。

课堂汇报可直接使用[开发简报和版本迭代史](classroom/README.md)。早期 GrokBot 自建原型 B1–B45 已归档，当前产品复用 DS-Bot 的原生团队与 ACP 驱动接口，并在其 DSH profile 中加载 SuperAgent。课堂简报保留每个阶段对应的提交和证据。

直接发给验收组的入口是[Windows 自动配置与课堂交接单](classroom/START-HERE.md)，其中有下载、安装命令、群聊作业、签字和联系原验收方复查的步骤。

## 安装与交接

| 使用者 | 需要的材料 | 完成时应看到 |
|---|---|---|
| Windows 使用者 | [增强包 ZIP](../../downloads/dsbot-superagent-0.4.7-win-x64.zip)、[SHA-256](../../downloads/SHA256SUMS)、[逐步教程](../../scripts/win-package/README.md)，另从[上游](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.7)获取对应 exe | 选模型后 Chief 开场，群聊成员回报生成的文件；运行 health-check.ps1 显示实际权限和 SuperAgent ready。 |
| Linux 使用者 | [逐步教程与排障](../../scripts/dsbot-provision/README.md)，包含首次启动、网关 key、安装、模型检查、重装和撤销 | health-check.sh 显示 SuperAgent 就绪，工作区中可核对 worker 的结果。 |
| 维护者 | [PLAN 基线](PLAN.md)、[规格说明](../../docs/product/SPEC.md)、[产品验收记录](../../docs/product/ACCEPTANCE.md)、[功能边界与 Spec 坏点](classroom/spec-badpoints.md)、[已知缺陷](../../docs/product/KNOWN-ISSUES.md)、[更新说明](../../docs-public/RELEASE-NOTES.md) | 上游版本、归属、故障表现和回滚方式有据可查。 |
| 验收组 | [Windows 实跑记录](evidence/m4-windows-2026-12-09/README.md)、[课堂验收表](classroom/mvp1-acceptance.md)、[30 分钟演示与数据](classroom/mvp1-demo-script.md)、[AI 幻觉总表](../../docs/product/AI-HALLUCINATION-LOG.md)及[课堂案例](classroom/ai-hallucination-log.md)、[修复及复查表](classroom/mvp1-patch-list.md) | 记录机器和提交，核对截图、文件、退出码；验收方在第 6 节签署结论。 |

## 谁可以签哪一项

Windows 11 上的自动实跑覆盖了从安装器到原生桌面、选择模型、Chief 开场、创建成员和群聊、群内发送任务、成员回报、内容核对及插件权限。模型使用真实网关。最终包从下载到安装记录用时 5 分 48 秒；测试通过桌面的产品接口建成员和群，通过可见群聊输入框派活，再从工作区读取文件。安装与撤销也有独立的 Windows PowerShell 回归。运行方式、包摘要和截图见[Windows 测试记录](evidence/m4-windows-2026-12-09/README.md)。

AC-1 的独立新手计时、AC-3 的主界面记账展示、AC-5 在 Windows 上的故障和长跑、AC-6 全文件清单还原、AC-8 三遍无人演示、AC-10 外组签名仍须另验。已核对原配置文件的 SHA-256；安装器保留的原生会话、插件状态以及用户 key 应按教程的撤销选项分别记录。

## 收到故障反馈时

先记录平台、DS-Bot 版本、增强包 SHA-256、失败步骤和退出码。使用临时测试会话截图，保留错误原文，去掉网关 key、配对码和带令牌的地址。复查者用同版本复现，修复提交与复跑结果写入[补丁表](classroom/mvp1-patch-list.md)。需要回滚时先导出现场证据，完全退出应用，用对应版本的卸载脚本撤销增强层，或恢复课前快照。
