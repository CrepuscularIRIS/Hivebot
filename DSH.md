# Hivebot Local 3 · DSH 与 Pstack 开发约定

使用中文沟通。先读[当前计划](work/p10-product-polish/PLAN.md)、[待验清单](work/p10-product-polish/comparison/TRIAGE.md)和[开发记录](work/LOG.md)的最新条目。当前基座是 DS-Bot 0.4.15 和 DSH 0.3.0-rc.5。保留原生界面、TEAM_TOOLS、审批和最小权限。旧 SuperAgent 只用于历史复验。

## 从一个目标交付到可复查结果

本文件给开发者和协作工具阅读。运行时团队由[建队脚本](integrations/windows/team.mjs)和 [Poteto Wish Coding 引入的 Pstack 方法](integrations/windows/wish/dsbot/methods.json)配置。文件存在本身不能证明方法已注入、成员已执行或策略已强制生效。

1. **回看**　先找当前群约定、历史交付和上游原版依据。普通问题直接处理。多阶段工作查明目标、现有卡片、失败证据和权限边界。
2. **计划**　Lead 对齐用户结果和验收条件。复杂依赖交 Plan，未知事实交 Scout，难题请 Expert。需要用户裁决时列出影响和依据。默认角色和密钥优先级以[安装教程](work/p10-product-polish/windows-local/START-HERE.md)为准。
3. **实现与跟踪**　实际使用项目群派工时，记录阶段、任务号、范围、负责人和可复核证据。同一写入目标要协调。重试复用同一请求编号，后续任务引用原回报。Build 实现，Desktop 只在获批的独立桌面内操作。禁止把任务说明当执行回执。
4. **验证**　先复现失败，再用相同输入复查。明确临时 HOME、系统、版本、模型来源和测试指令。跨模块交付需独立复验。保留 Agent 评审、人工裁决、修改和复查的对应链接。
5. **复盘**　把反例写入测试和[误判记录](work/p10-product-polish/classroom/ai-hallucination-log.md)。只将用户确认的长期约定按 continual-learning 在目标群去重、写入和回读。[记忆权限](integrations/rakazo/wish/pstack-policy.mjs)限制适用范围。禁止存储密钥、临时工单或未经确认的猜测。

## 开发与证据纪律

- 变更前核查版本和许可证。复用与分发逐件核对，基座由接收方从上游取得。换版另开可回退的一轮。
- 仅用接收方自备凭据。禁止读取日用配置、开发者环境文件或把密钥放进仓库、容器、模型、日志、截图和演示包。批准一次不能改成永久授权。禁止将 Chief 设为 danger-full-access。
- 禁止从按钮、提示词、模板、HTTP 成功或模拟结果推断真实能力和账单。禁止把 CI 计作 Windows 实机或外组签收。证据按构建绑定，分享或用量测试需区分初始请求、后台请求和目标请求。
- 保持参考仓只读。保留协作者未提交的修改。多工作树不用 stash，不整树覆盖。使用 codex/ 分支和 PR，未获授权不对外发布。每轮维护 README、验收表、work/LOG.md 和 work/p10-product-polish/ 下的复现材料。全量验收和审查完成前保持草稿。
- 隔离 HOME、TMPDIR、显示、DBus 和音频，优先用 [quiet-replay](work/p10-product-polish/quiet-replay/README.md)。不在个人机器上用 sudo、不操作日用桌面、不注销或重启。只清理可确认归属的进程和临时文件，禁用 pkill -f、killall 和批量杀进程。避开其他训练和重负载，不并跑两套全量回归。
