# Rakazo 对齐清单 · 2026-12-27

**原表 88 项，加上[新列 8 项](routes/README.md)，并集 96 项。** 先完成本地版 37 项，再补扩展与跨端能力。分组只表示实施顺序。以下从[逐项台账](FEATURES.md)按使用场景重新分组，每个 ID 只出现一次。点击 ID 可看已有证据。加粗的待核项缺少对应验收记录，可能有原生实现。

| 实施批次 | 总计 | 有局部证据 | 待核 | 建议先验什么 |
|---|---:|---:|---:|---|
| 基础 | 37 | 37 | 0 | 导航可达、模型接通、群派工、Computer Use 授权与恢复。系统通知与版本检查已有[局部证据](../local-3/README.md)，Windows 实机待核 |
| 扩展 | 23 | 23 | 0 | 工作台、计划任务、多空间、模板、成本与凭据管理 |
| 跨端与服务 | 28 | 18 | 10 | 远端账号、计费、组织、移动端、音视频和跨端发布 |
| 合计 | 88 | 78 | 10 | 严格按原表，完整验收通过 0 项 |

**如何理解缺口**　原表将多端行为、失败分支、恢复和审查合在同一项。78 项已有局部证据仍需补验，不能据此计算开发完成率。10 项待核也不能直接记作缺失。Windows 真机、托管服务、用户实单和本地模拟分别记录。20 条[上游路由差异](FEATURES.md#上游清单与实际路由的差异)另列，其中日历、集合、侧聊等已有本地工作，不能再加成 20 个未做功能。

[两版路由复核与脚本](routes/README.md)逐项列出 D01–D20 和新增 D21–D22。D02–D06 在上游已有界面分支，原提取脚本提前截断了类型声明。这五项仍需在 Hivebot 实测。

### 建议优先复核的三条路径

1. **Windows 交付**　从 main 拉取，仓库根目录安装。空配置、旧环境升级各一次。最大化、窗口缩放、头像列和隐藏侧栏均能切换聊天、动态、电脑；测试机上重启、输入法、通知定位和回滚。见[本地安装](../windows-local/START-HERE.md)。
2. **派工与交付**　用自己的密钥核对五个模型的真实请求。建 Bot → 选择群工作目录 → 分派 → 退回重做 → 独立复验 → 重启查群记忆。重点检查切换、重复投递、失败归属和会话隔离。见[已有验证](../dispatch/README.md)。
3. **电脑操控**　手动接管、Bot 获批、拒绝、前后台权限、断开恢复分别留证。WSLg 的 Hive Desk 只证明独立 Linux 画面，访问 Windows 原生窗口需单独决定范围并实测。见[工具链路](../agent-cu/README.md)。

### 对照上游源码

第 27 轮[按住说话](../dictation/README.md)核对 [e1279b9](../dictation/drift.txt)。原表 78 项与增量表 8 项有局部证据。两版并集 **96 项，86 项有局部证据，10 项待核，完整签收 0 项**。上游新增的集合字段和邮件规格需继续逐项对照。

第 26 轮[空间邮件](../team-mail/README.md)验证了本地服务、桌面交互和模拟投递。核查 [e67f959](../team-mail/drift.txt) 后，增量表 8 项均有局部证据。并集 96 项中 **85 项局部证据、11 项待核、0 项完整签收**。语音设置等上游规格仍有变化。

第 25 轮[指点提问](../live-settings/README.md)核对 [068c0ea](../live-settings/drift.txt)。增量表 7 项局部证据、1 项待核。并集 96 项中 **84 项局部证据、12 项待核、0 项完整签收**。[邮件服务端对照](../team-mail/README.md)只验证上游，未计入 Hivebot 覆盖。

第 24 轮[反馈](../team-feedback/README.md)已在本地隔离的 Rakazo 服务落库。按 [2235b37](../team-feedback/drift.txt) 核对，新增项 6 项有局部证据、2 项待核。两版并集 96 项中 83 项有局部证据、13 项待核，完整签收 0 项。

第 23 轮[侧边对话](../side-chat/README.md)补齐 D12 本机入口。按 [13f1b53](../side-chat/drift.txt) 核对，增量表 5 项有局部证据、3 项待核。合计 96 项中 82 项有局部证据、14 项待核，完整签收 0 项。

第 22 轮对照 [a6cd9c9](../deep-links/drift.txt)。[本机链接](../deep-links/README.md)已测冷启动、已有窗口与跨空间确认。新增 8 项列在[增量清单](routes/README.md)，4 项有局部证据，4 项待核。

第 21 轮以 [7803ac6](../team-referral/drift.txt) 复核 bdad62e，接口和清单不变。[推荐归属](../team-referral/README.md)已在隔离 13e476f 服务联测，未接入真实支付。上游新增的模型检查不代表 Hivebot 已跑过同样的验证。

第 20 轮以 [1ae2526](../team-consent/drift.txt) 复核 bdad62e，接口名与清单未变。图像和视频生成计费行为有变，仍需单独验证。[AI 数据共享](../team-consent/README.md)在临时 13e476f 服务复跑。

第 19 轮以 [5336f2a](../team-account/drift.txt) 复核 bdad62e，功能、路由、接口数未变。新增远端电脑创建恢复与页面保存行为待复核。账号联测使用临时 13e476f 服务。

第 14 轮以 [bdad62e](../organization/upstream.txt) 复核 13e476f，功能、路由与接口数均未变。新增的无变化画面重复聚焦保护已在上游测试，Hivebot 的实测见第 16 轮。[组织管理](../organization/README.md)覆盖 16 个接口的局部行为。

第 13 轮以 [13e476f](../team-members/upstream.txt) 复核 fcdef28，88 项、22 条路由差异和 553 个接口名相同。[共享空间联测](../team-members/README.md)另测实际行为。

早期同时核对 [Rakazo 固定提交 ed5775f](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e) 和 [核查时的 HEAD 6e903f5](https://github.com/elie222/rakazo/tree/6e903f56568364c10c73b846440f2476b17683dc)。两版 `scripts/feature-map/feature-map.mjs` Git 对象均为 `45099dad5275cde985d5c348d751f74b2aab57b6`。功能清单相同，接口名称从 550 个变为 553 个，新增如下。安装仍用固定版本。

| 新接口 | 上游行为 | Hivebot 可复用和需复验 |
|---|---|---|
| [dashboard.list](https://github.com/elie222/rakazo/blob/6e903f56568364c10c73b846440f2476b17683dc/packages/contracts/src/threads/threads-rpc.ts#L488) | 按可见会话、成员、状态筛选问题与审批，默认待处理 50 条 | [工作台筛选与历史](../team-board/README.md) 已测桌面回环。在线授权、回原会话和直接操作待核 |
| [models.testCompatibleModel](https://github.com/elie222/rakazo/blob/6e903f56568364c10c73b846440f2476b17683dc/packages/contracts/src/models/models-rpc.ts#L222) | 按凭据和模型 ID 试连，区分完整工具调用与仅回复 | [已测行级工具调用、仅回复与错误凭据恢复](../model-probe/README.md)，Chat Completions 和 Responses 桌面回环已测。托管与移动端待核 |
| [threads.replies](https://github.com/elie222/rakazo/blob/6e903f56568364c10c73b846440f2476b17683dc/packages/contracts/src/threads/threads-rpc.ts#L159) | 在同一会话按显式引用或 Bot 运行来源双向递归，按序号向前每页 50 条 | [两页 52 条有序回复](../team-board/chain.png) 已测桌面回环。数据库递归、任意消息入口、非文字内容待核 |

复核时在仓库根目录运行 `python3 work/p10-product-polish/comparison/verify.py`。另在空临时目录复制 [contracts.cjs](../rakazo/contracts.cjs)，安装 TypeScript 5.9.3，执行 `node contracts.cjs <Rakazo-6e903f5-目录>`，按第一列与[固定接口表](../rakazo/rpc.tsv)比较。工具输出为脚本同目录的 `rpc.tsv`，勿覆盖旧表。

第 15 轮补测组织删除、七个共享登录接口和审计查询与导出。[24 个组织接口](../organization/routes.tsv)都有局部证据，D15 移动端组织动态仍待验。没有新增整项通过。

第 16 轮在 [Linux 隔离桌面](../visual-loop/README.md)复测有截图的重复点击与聚焦。Windows、无截图动作、远端交还和断线恢复待验。

## 基础 · 37 项，部分 37，待核 0

**进入团队与导航（8）**　核对干净安装、侧栏三入口、搜索返回、置顶、未读状态及重启。

[onboarding](../first-run/README.md) · [chat-list](../inbox/README.md) · [unread](../unread-from/README.md) · [chat-organize](../roster/README.md) · [search](../inbox/README.md) · [command-menu](../palette/README.md) · [preferences](../chat-links/README.md) · [keyboard-shortcuts](../keyboard/README.md)

**聊天不中断（11）**　逐项核对中文输入、流式续接、长记录翻页、文件交付、审批过期、停止及重试不重复。

[transcript](../transcript/README.md) · [older-messages](../transcript/README.md) · [markdown](../chat-diagrams/README.md) · [send](../send-recovery/README.md) · [stop](../stop/README.md) · [asks](../chat-asks/README.md) · [tool-steps](../tool-steps/README.md) · [failed-run](../failed-run/README.md) · [attachments](../skip-image/README.md) · [pictures-files](../chat-files/README.md) · [message-actions](../message-speech/README.md)

**Bot 与派工（9）**　同名成员、工作目录、头像、指令及模型独立生效。核对单聊与群聊中的回报、取消和文件归属。

[new-bot](../new-bot/README.md) · [bot-profile](../bot-instructions/README.md) · [bot-instructions](../bot-instructions/README.md) · [bot-model](../chat-model/README.md) · [bot-conversations](../peer-chat/README.md) · [group-chat](../group-cu/README.md) · [mentions](../group-cu/README.md) · [group-manage](../group-lifecycle/README.md) · [chat-model](../chat-model/README.md)

**本地 Computer Use（2）**　确认图形驱动就绪、只读与前台、访问审批、接管交还、超时撤销和重启。独立桌面与 Windows 原生应用分开测。

[computer-panel](../visual-loop/README.md) · [computer-settings](../agent-cu/README.md)

**插件、记忆和模型（5）**　检查接收人凭据、单模型试连、工具最小授权、技能分配、项目记忆隔离和撤权。

[tool-servers](../plugin-market/README.md) · [skills](../skill-directory/README.md) · [models](../chat-model/README.md) · [memory](../memory-review/README.md) · [approvals](../agent-cu/README.md)

**系统集成（2）**　Windows 点击通知回原会话，更新失败可重试和回退。手动脚本升级不等于应用内更新。

[notifications](../local-3/README.md) · [client-updates](../local-3/README.md)

## 扩展 · 23 项，部分 23，待核 0

**个人效率（8）**　优先保留已有本地功能。按展示需求决定补哪些富卡片、导出、知识与生命周期边界。

[skip-image](../skip-image/README.md) · [rich-cards](../chat-products/README.md) · [message-pins](../message-pins/README.md) · [clear-export](../chat-export/README.md) · [bot-options](../message-speech/README.md) · [bot-knowledge](../open-work/README.md) · [bot-archive](../group-lifecycle/README.md) · [archived-bots](../group-lifecycle/README.md)

**项目工作台（9）**　先用项目目录、群看板、集合和日历验证单人流程。本地空间已可切换、归档与恢复。成员、邀请、跨组织跳转和删除待补。

[switch-space](../spaces/README.md) · [spaces-manage](../spaces/README.md) · [routine-list](../routines/run.txt) · [routine-editor](../routines/dark.txt) · [routine-runs](../routine-runs/README.md) · [pages](../page-kit/README.md) · [artifacts](../artifacts/README.md) · [board](../tickets/README.md) · [labs](../tickets/README.md)

**本地扩展与成本（6）**　保留原生凭据、插件、导入和用量入口。自定义连接器与本机密钥已有局部验证。外部账号、多空间凭据和完整用量审计待补。

[local-server](../local-server/README.md) · [connect-apps](../connect-apps/README.md) · [bot-templates](../bot-templates/README.md) · [agent-import](../agent-import/README.md) · [vault](../vault/README.md) · [usage](../usage-routes/README.md)

## 跨端与服务 · 28 项，部分 18，待核 10

**云账号和组织运营（14）**　当前以自备密钥、本地工作区为目标。暂缓仿制托管平台；现有隐私与审批保护继续保留。

[sign-in-password](../team-asks/README.md) · [server-address](../team-asks/README.md) · **sign-in-other（待核）** · [sign-up](../team-auth/README.md) · [password-reset](../team-auth/README.md) · [invites](../team-members/README.md) · [referral](../team-referral/README.md) · [account](../team-account/README.md) · [space-settings](../team-members/README.md) · [ai-data-sharing](../team-consent/README.md) · **billing（待核）** · **wallet（待核）** · [organization](../organization-vault/README.md) · **admin（待核）**

**跨设备与对外协作（9）**　暂缓跨端账号绑定、外部渠道、深链与公开发布。已有局部实现继续保留。

[phone-server-pairing](../phone-pairing/README.md) · [team-chat-asks](../team-asks/README.md) · [page-sharing](../reply-pages/README.md) · [bot-template-sharing](../template-share/README.md) · **oauth-returns（待核）** · **messaging（待核）** · [share-in](../share-in/README.md) · [links](../deep-links/README.md) · **public-pages（待核）**

**音视频（5）**　推迟通话、会议、设备适配及完整媒体体验，不影响现有文件预览。

[inline-video](../inline-video/README.md) · [dictation](../dictation/README.md) · **calls（待核）** · **meetings（待核）** · **voice-settings（待核）**
