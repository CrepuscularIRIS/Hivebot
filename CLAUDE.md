# Hivebot 开发约定

本仓库使用 DSH 原生 PTC 和 Autopilot Dev 进行开发。工作流、角色路由与触发条件由开发者 DSH profile 中启用的插件负责。本文保留 Hivebot 的产品约束和交付要求。接手先读 [README](README.md)、[当前 PLAN](work/p10-product-polish/PLAN.md) 和对应轮次的证据。`work/tickets/` 与 `.claude/agents/` 留存了早期工单和角色定义，仅供查历史。

## 开发者的 DSH 配置

在独立的**开发 profile** 中，按 Autopilot Dev 上游说明安装 Wish Specializer 插件，启用原生 PTC、Wish 和所需顾问。从已在自己 DSH 中配置的 provider/model 选择解释器、顾问、调查和审查模型；主会话使用当前选中的模型。开发者自己在本机 provider 中填写自己的 API key。产品安装器面向 DS-Bot 的独立 profile，只接入 Hivebot SuperAgent 和用户选择的模型。两种 profile 用途不同。[上游安装说明](https://github.com/CrepuscularIRIS/autopilot-dev/blob/a1a36020b667ff6af759b0d19b834e6a2e0ba2b1/README.md) · [角色配置示例](https://github.com/CrepuscularIRIS/autopilot-dev/blob/a1a36020b667ff6af759b0d19b834e6a2e0ba2b1/examples/profile.patch.yml)

## 一次变更怎样推进

1. **Wish 补充需求。** 保留用户原话，另列使用场景、成功条件和仍需确认的选择。顾问可以代用户提出值得考虑的需求；新增范围、品味选择和不可逆操作仍由用户决定，需确认时走 DSH 原生确认入口。
2. **Worker 实现并验证。** 先查原版、上游和现有实现，优先复用。遇到故障先复现，再做能区分原因的最小实验。异步提议顾问随任务进展提出遗漏、风险和检验方法；Worker 用代码、运行结果或用户决定核实建议。
3. **长任务用 Goal 校准。** 当前上游的原生 Goal 满 10 小时后才可能触发自动长程顾问。重大分歧或反复失败也可以显式请求只读调查。实际触发、建议与投递情况可在 Wish 顾问面板核对。
4. **完成非平凡代码任务后做一次独立 Lite 审查。** 审查员读需求、diff 和受影响的代码，给出问题、位置及证据。Worker 核实、整改、复测并记录 Goal 状态。PR 留实际审查和复验结果；课堂的人工裁决、外组复查与签字分别留给相应人员。

上游规范基准为 Autopilot Dev `0.9.1-autopilot.4`（`a1a3602`）。变更角色或触发条件时先核对所用版本。[顾问契约](https://github.com/CrepuscularIRIS/autopilot-dev/blob/a1a36020b667ff6af759b0d19b834e6a2e0ba2b1/po06/ADVISOR.md) · [异步与长程触发](https://github.com/CrepuscularIRIS/autopilot-dev/blob/a1a36020b667ff6af759b0d19b834e6a2e0ba2b1/po06/META-SUPERVISOR.md)

## Hivebot 的交付边界

- DS-Bot 提供桌面、Chief、TEAM_TOOLS 和内嵌 DSH；Hivebot 提供 SuperAgent、安装器、Windows 增强包和健康检查。保持 Chief 的 `workspace-write / ask`，保留审批。使用者从上游取得基座；分发第三方文件前核对许可证。
- 产品与开发凭据由各自使用者填写。模型用例从显式环境或用户自己的配置取 key。禁止用团队网关的 master key 兜底，禁止将凭据、配对码、个人会话或带 token 的链接写入提交、截图、日志或交付包。
- 用隔离的 HOME、测试用户或虚拟机验证，保留用户真实数据、会话及机器上其他任务；只清理本次启动的进程和产生的文件。宿主保持运行和登录；服务故障注入限定在测试实例，系统重启验证使用隔离虚拟机。基座更新单独一轮，记录版本、网关、系统、机器及回滚方法。
- 每轮通过 PR 留痕。将命令、平台、退出码、健康读数及相关截图放在 `work/p10-product-polish/`，在 [开发日志](work/LOG.md) 记录。区分历史原型、无界面回归、Linux 等价测试、Windows 桌面自测和独立用户实走。检查同一时刻的界面与文件，以实际回执判断完成；界面等待、进程重启和在途任务恢复分别验证。
- PR 的绿色 CI 只作为对应自动检查的证据。缺少独立审查、人工裁决或外组签字时如实留空；修复后联系原验收方复查。[团队 AI 误判案例](work/p10-product-polish/classroom/ai-hallucination-log.md) · [验收表](work/p10-product-polish/classroom/mvp1-acceptance.md)
