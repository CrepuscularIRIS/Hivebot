# Hivebot · MVP1 开发情况与交叉验收简报

**2026-12-09｜课堂汇报稿｜代码基准 b9d13f2a（PR #28）**
Linux 上，Chief 已能开场、创建成员并把工作交给 worker。团队能从会话记录和文件内容核对是谁完成了任务。当前适合请其他组实走 MVP1；“新手半小时装好”和“故障后无人恢复”仍是待验收的产品要求。

**后续进展。** Windows 11 已补实际桌面验证，最新交付状态见[交付清单](../DELIVERY.md)。下文保留 PR #28 时的课堂快照。

**发给验收组**：[Windows 自动配置与课堂交接单](START-HERE.md)。对方准备两份下载和网关账户，即可完成安装、操作和署名。

## Autopilot Dev 怎样参与了选型

| 时间 | 当时留下的记录 | 课堂上能据此说明什么 |
|---|---|---|
| 11 月 11 日 | Autopilot Dev 的历史 README 列出 manager 调研上游、补规格和拆单，开发 Agent 写测试及回执，另一模型重跑和评审。Hivebot 的主控文件和归档工单也保留了这种分工。[当时的开发模板](https://github.com/CrepuscularIRIS/autopilot-dev/blob/8572e559b8a88538140a50081be5ff03f46b58e1/README.md) · [当时的 Hivebot 团队规则](https://github.com/CrepuscularIRIS/Hivebot/blob/81cd7d48/CLAUDE.md) · [历史工单验收样本](../../tickets/receipts/T11c.acceptance.md) | 团队用这套方法开发。外组安装 Hivebot 时，DS-Bot 已自带 DSH。 |
| 11 月 20 日 | 旧 GrokBot 原型 B1–B45 封存。本地历史提交 `1c59b648` 记录两种候选的隔离试跑，`af7b5df1` 明确建议选 DS-Bot。公开集成快照 `4b922fde` 保留了两份原文。[试跑记录](https://github.com/CrepuscularIRIS/Hivebot/blob/4b922fde65374e8d3c83c549f266ae5697057bad/work/integration-rebuild/TRIAL-RESULT.md) · [选型建议和理由](https://github.com/CrepuscularIRIS/Hivebot/blob/4b922fde65374e8d3c83c549f266ae5697057bad/work/integration-rebuild/FEATURE-COMPARE.md) | 按团队回顾，继续逐项研究和重做原版行为成本较高；自动化调研提出了复用方案。可直接核对的依据是 DS-Bot 在当时环境跑通了桌面与真实模型，并已有 Chief 开场、成员和群聊；Tobs 的 Web 入口当时未能验证。 |
| 11 月 20–22 日 | 集成交接记有用户选择由原生 TEAM_TOOLS 主导。随后 `de19fee3` 修复 DSH profile 的 bundle 注册，增加插件激活断言。[交接记录](../../integration-rebuild/STATUS-2026-11-20.md) · [插件接入修复](https://github.com/CrepuscularIRIS/Hivebot/commit/de19fee3) | 工具给出候选和证据，团队采纳后修改 Spec。交付边界也随之明确，桌面和团队协作复用上游，团队负责插件、安装与验收。 |
| 11 月 26 日起 | Autopilot Dev 在 `58ea86f` 将早期模板替换为可移植的 DSH PTC 插件。[版本变化](https://github.com/CrepuscularIRIS/autopilot-dev/commit/58ea86f481aeb4ddfd8eef293a1fde2fa2aefb8c) | 讲 11 月 20 日的选型时引用历史模板与当日对照表。[现行 Hivebot 开发约定](../../../CLAUDE.md)随 DSH 工作流维护。现有记录给出了推荐内容，未附可定位到某次具体顾问调用的逐条对话。 |

## 我们为什么换了基座

| 阶段 | 当时做了什么 | 这段工作今天怎么用 |
|---|---|---|
| Grok Bot 行为研究与原型 | 参考 0.78.1、1.1.0 等版本，走过自建桌面界面、会话、权限与多 bot 协作。B1–B45 的版本保存在标签 `archive/grokbot-replica-final`（指向 `59ee9c86`）。归档说明记有 876/876 单测和 206/206 端到端测试。 | 留下工作流、功能对照和测试案例。这两组数字只属于旧原型。[旧版覆盖矩阵](../../b44-coverage-matrix/MATRIX.md) |
| 11 月 20 日，转向开源集成 | 比较 DS-Bot 与 Tobs 后，选择已有原生 Chief 开场、成员管理和群聊的 DS-Bot。首轮用 0.3.8 与内嵌 DSH 0.2.2-rc.1，SuperAgent 和基座共享 profile，先验证能否接入、重启后能否找回主会话。 | 产品入口改成 DS-Bot。11 月交接中关于插件参与规划、评估或兜底派单的描述有其历史版本。[选型对照](../../integration-rebuild/FEATURE-COMPARE.md) · [当时的交接](../../integration-rebuild/STATUS-2026-11-20.md) |
| 12 月，Linux 产品打磨 | 实测基线升到 DS-Bot 0.4.7、内嵌 DSH 0.2.2-rc.5。修复插件回灌、重启后接管 Chief、放宽权限，以及安装器报告升级成功但实际仍加载旧文件等问题。 | 目前展示安装、诊断和插件记账如何配合原生团队工作流。PR #28 已合入第 12 轮收尾；本次采样时第 13–14 轮诊断和文档仍在工作区。[计划](../PLAN.md) · [更新说明](../../../docs-public/RELEASE-NOTES.md) · [PR #28](https://github.com/CrepuscularIRIS/Hivebot/pull/28) |

**ACP、DSH 和 SuperAgent 各在哪一层？** DS-Bot 的本地 CLI Agent 驱动支持 ACP（Agent Client Protocol）。Hivebot 的安装器把 SuperAgent 注册成同一 DSH profile 的插件。这里验证的模型经 LiteLLM 接入；Chief 使用 DS-Bot 原生 TEAM_TOOLS 建 bot、派活，SuperAgent 跟随 Chief 会话，只在后台登记触发与判定。当前没有“SuperAgent 通过 ACP 接管 Chief”的实跑证据。[安装与注册](../../../scripts/dsbot-provision/README.md) · [基线核查摘录](verification.md)

**交付归属。** DS-Bot 提供桌面主体、Chief、成员、群聊与 TEAM_TOOLS，并随包提供 DSH。我们维护 SuperAgent 插件、配置合并、安装升级与撤销、Windows 增强包、模型和健康检查、验收脚本。课堂使用者自行从上游取得基座包；增强包的 Linux 等价验证与 Windows 桌面实走分列记录。[根 README](../../../README.md) · [Windows 包说明](../../../scripts/win-package/README.md)

## 到了哪一步

| 目标 | 已有证据 | 还要补什么 |
|---|---|---|
| 好用 | 0.4.7 空 home 回归记录了 Chief 开场、worker 写文件、插件回灌 0 条。重启前后 Chief 都保留原生工具；权限读数为 `workspace-write / ask`。[回归原始输出](../evidence/m1-version-gate-2026-12-08/fresh-boot-post-merge-047.txt) | 干净 Linux 上由新手从下载计时；亲自建 bot、从群聊派活、取回结果。核对重复消息与错误文案。插件的工作目前可用健康检查核对，主界面还缺能看到记账结果的入口。 |
| 稳 | 复用同一 worker，连续 20 次委派，20 份文件内容和作者核对通过。合并后复跑 557.5 秒，跨 3 次会话轮转、1 次正常退出及 2 次引擎崩溃。安装器也验证过升级重试和未知版本写入前拒绝。[20 轮日志](../evidence/m3-soak-20-2026-12-08/soak-20-post-merge.txt) · [升级对照](../evidence/m1-installer-upgrade-2026-12-08/README.md) | 20 轮用无界面驱动，崩溃后由驱动重启并确认继续。桌面恢复曾需 Try again、Continue；12 月 9 日 00:24 的带版本复跑在等暂停卡时超时。新手 GUI 全链、逐次合并的回归门禁、卸载逐字节还原、版本不符的 GUI 提示仍待验。[采样与限定](verification.md) |
| 拿得出手 | 已有 Linux 截图、故障演练、发布说明及本次课堂材料。Windows 增强包已在 Linux PowerShell 下核对安装、合并和撤销。[worker 工作中截图](../evidence/m2-idle-look-2026-12-08/shots/02-worker-page.png) · [Windows 等价验证](../evidence/m1-version-gate-2026-12-08/verify-overlay-linux.txt) | 干净 Windows 实走、演示无人干预连续 3 遍、外组签字和整改复查。规格、验收和幻觉总表已有第 13–14 轮本地草稿；课堂模板在下方。 |

**下一轮先做 Linux。** 由一位新手在干净系统只按 README 完成一遍，记录第一个需要人解释的步骤。同步复查崩溃恢复的实际落盘结果、补齐卸载前后清单和插件界面可见性。Linux 过门后，再用相同任务和计时标准验 Windows，最后录制三遍演示。0.4.8 已在计划中列为候选，插件依赖对齐与基座切换要单列比较、留回退证据。[基线和出口条件](../PLAN.md)

## 课堂怎么用

演示组拿[计时脚本和演示数据](mvp1-demo-script.md)，验收组拿[验收表](mvp1-acceptance.md)。规格歧义记在[功能边界与 Spec 坏点](spec-badpoints.md)，AI 误判记在[幻觉日志](ai-hallucination-log.md)，每一项整改回到[补丁表](mvp1-patch-list.md)。第 6 节结论留给外组签署。

**一分钟汇报参考（被验收组自述）**

> 我们先做过 Grok Bot 的自建原型。把它归档后，我们保留了对多 bot 工作流的理解，改用 DS-Bot 自带的 Chief 和团队工具，把开发时间放到安装、权限、插件和恢复上。Linux 上我们查到了 20 份由 worker 写出的正确结果，也用旧插件复现过重启后 Chief 被接管的问题。现在请验收组重点看两件事：第一次用的人照 README 能不能走完群聊派活，以及引擎崩溃后，能恢复的是数据、界面还是正在执行的任务。这两项会决定我们下一轮先修什么。
