# Rakazo → DS-Bot · 用户功能验收表

[执行计划](PLAN.md) · [上游功能表](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/scripts/feature-map/feature-map.mjs) · [当前演示证据](../local/SCOPE.md)

另查[第 22 轮新增的 8 个 ID](routes/README.md)。原表保留 board 和 D01–20，新增项单独记录。

按上游 ID 逐项跟踪。M 为首轮归属，跨轮子项全部通过才能关闭。上游 Exact 的状态不沿用。待核表示还没有在目标 DSH 上复验，已有能力先测后补。通过时在证据栏填写本目录相对路径，附版本、正反例、截图或日志和复查记录。

**跨功能复验**　[连续 20 轮桌面派工](../soak/README.md) · [网关、密钥、断网、基座不符与恢复](../faults/README.md)。仅给相应 Linux 用例补证，逐项状态仍需跨端核验。

## Sign-in and account

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| sign-in-password | M5 | 账号页密码正确进入、输错保留地址、退出清会话 | 部分 | ../team-asks/README.md |
| server-address | M5 | 选择受信服务地址，切换时旧凭据不可发往新站 | 部分 | ../team-asks/README.md |
| local-server | M5 | 本机服务启停、忙碌保护、端口替换、手动重启保留文字草稿。退出后常驻、连续冲突和跨平台待核 | 部分 | ../local-server/README.md |
| phone-server-pairing | M5 | 桌面扫码、链接、过期拒绝、单台与全部撤销，隔离 LAN 与 HTTPS 实连。实体手机确认、跨机网络与移动登录待验 | 部分 | ../phone-pairing/README.md |
| sign-in-other | M5 | 分测社交登录、通行密钥和 SSO 的成功、取消、重试 | 待核 | — |
| sign-up | M5 | 开放注册、重复账号、验证后首次进入已测。真实投递与跨端验证待核 | 部分 | ../team-auth/README.md |
| password-reset | M5 | 重设申请、过期与重用拒绝、旧会话失效已测。浏览器过期提示待核 | 部分 | ../team-auth/README.md |
| onboarding | M1 | 首次进入、问卷、配置模型、创建首位成员、跳过后可继续 | 部分 | ../first-run/README.md |
| invites | M5 | 共享空间预览、兑换、重复打开、过期与撤权已测。另测组织邀请与撤销，真实邮件待核 | 部分 | ../team-members/README.md |
| referral | M7 | 复制链接、跨账号归属、取消与确认，模拟重复结算。真实回调与跨设备待核 | 部分 | ../team-referral/README.md |

## Chat list and Spaces

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| chat-list | M1 | 置顶优先，最近更新排序，切换时列表无残留 | 部分 | ../inbox/README.md |
| unread | M1 | 新消息、逐条标记、工作中、已读和结束后计数一致 | 部分 | ../unread-from/README.md |
| chat-organize | M1 | 置顶排序、分组、稍后、归档、重启再恢复 | 部分 | ../roster/README.md |
| switch-space | M5 | 切换空间时会话、目录与权限同步切换 | 部分 | ../spaces/README.md |
| spaces-manage | M5 | 创建、重命名、成员增删、退出与删除二次确认 | 部分 | ../spaces/README.md |
| search | M1 | 跨会话搜索中文、命中原消息、返回保留位置 | 部分 | ../inbox/README.md |
| command-menu | M1 | 命令面板可搜本机电脑、常用动作和快捷键 | 部分 | ../palette/README.md |

## Chat

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| transcript | M1 | 流式消息、跨日分隔、断线重连只显示一份 | 部分 | ../transcript/README.md |
| older-messages | M1 | 上翻分页无跳动，返回最新无重叠遗漏 | 部分 | ../transcript/README.md |
| markdown | M1 | [表格](../chat-tables/README.md)、图示、代码、[链接确认与本地预览](../chat-links/README.md)和长行在窄窗、深色可读 | 部分 | ../chat-diagrams/README.md |
| send | M1 | 输入法、草稿隔离、断线重发不重复派发 | 部分 | ../send-recovery/README.md |
| stop | M1 | 停止生成后父会话可继续，迟到片段不改结果 | 部分 | ../stop/README.md |
| asks | M1 | 单选、多选、自填、允许与拒绝、旧卡片失效和等待时继续对话。工具表单、超时与账号归属待核 | 部分 | ../chat-asks/README.md |
| team-chat-asks | M1 | [外部团队会话](../team-asks/routes.tsv)提问转交到正确负责人，重复答复不重跑 | 部分 | ../team-asks/README.md |
| tool-steps | M1 | 单聊实时步骤、错误、用时、展开与交付预览。跨端及脚本实走待验 | 部分 | ../tool-steps/README.md |
| failed-run | M1 | 失败原因准确，修复后原地重试且可追溯 | 部分 | ../failed-run/README.md |
| attachments | M3 | 拖放、粘贴、选择文件、取消和超限提示 | 部分 | ../skip-image/README.md |
| pictures-files | M3 | [图片缩放标注](../image-markup/README.md)、文档预览、音频倍速、下载与失效恢复 | 部分 | ../chat-files/README.md |
| skip-image | M3 | 图片仍可见，后续模型请求不含跳过的图片 | 部分 | ../skip-image/README.md |
| inline-video | M3 | MP4 播放、暂停、跳转、切走停止及失败提示 | 部分 | ../inline-video/README.md |
| rich-cards | M3 | [图表](../chat-charts/README.md)、商品与购物车、应用、[助手侧栏](../helper-panel/README.md)、页面卡片逐类交互与降级 | 部分 | ../chat-products/README.md |
| message-actions | M1 | 复制、选段引用、回复、表情、朗读和收藏逐项重开核对 | 部分 | ../message-speech/README.md |
| message-pins | M1 | 置顶消息、定位原文、取消后两处同步 | 部分 | ../message-pins/README.md |
| chat-model | M1 | 私聊切换当前 Bot 的模型，重置思考强度，检查实际请求与其他 Bot 不变 | 部分 | ../chat-model/README.md |
| clear-export | M3 | 导出 Markdown 可读，取消清空保留，确认后重开核对 | 部分 | ../chat-export/README.md |

## Bots

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| new-bot | M1 | 从 Chief 和原生表单建 Bot、预览与导出头像、重名、失败恢复和长名单。内置模板见 M4，跨空间待核 | 部分 | ../new-bot/README.md |
| bot-profile | M1 | 编辑名称、头像、简介，保存和取消后跨页核对，核验邮箱地址 | 部分 | ../bot-instructions/README.md |
| bot-instructions | M1 | 指令生效、冲突、20 版历史、恢复、旧会话与新会话边界 | 部分 | ../bot-instructions/README.md |
| bot-model | M1 | Bot 独立模型实调，缺凭据时不静默换账号 | 部分 | ../chat-model/README.md |
| bot-options | M2 | 通知、独立电脑、简报、朗读、签到、访问其他 Bot 逐项撤销 | 部分 | ../message-speech/README.md |
| bot-knowledge | M4 | 知识、工具、说明、便笺各自保存并检查跨成员隔离 | 部分 | ../open-work/README.md |
| bot-archive | M1 | 归档、删除前预览影响、取消操作、核对解散与保留的群 | 部分 | ../group-lifecycle/README.md |
| archived-bots | M1 | 从归档列表恢复，历史与身份不丢 | 部分 | ../group-lifecycle/README.md |
| bot-conversations | M1 | Bot 间会话、分派、取消与迟到结果归属 | 部分 | ../peer-chat/README.md |

## Groups

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| group-chat | M1 | 群内多 Bot 同时回复，身份、顺序和文件归属正确 | 部分 | ../group-cu/README.md |
| mentions | M1 | 中文输入法选择同名前缀成员，只通知目标 | 部分 | ../group-cu/README.md |
| group-manage | M1 | 创建、修改成员、选目录、取消变更、复制、归档与删除、重启核对 | 部分 | ../group-lifecycle/README.md |

## Computer

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| computer-panel | M2 | 唤醒、停止、实时画面、接管交还、终端、文件、浏览器、恢复和重复操作保护 | 部分 | ../visual-loop/README.md |
| computer-settings | M2 | 私有与共享切换、设备管理、超时、宿主授权撤销 | 部分 | ../agent-cu/README.md |

## Routines

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| routine-list | M4 | 按 Bot 过滤计划、启停与重启一致，[聊天框任务提及](../routine-mentions/README.md)及批量试跑 | 部分 | ../routines/run.txt |
| routine-editor | M4 | 时间、[旧版触发器](../routine-events/README.md)、[独立事件](../event-only/README.md)、[文件变化](../file-watch/README.md)、[网页与补货](../web-watch/README.md)、[命令和工具输出](../source-watch/README.md)、时区、试跑、页面触发、编辑和删除 | 部分 | ../routines/dark.txt |
| routine-runs | M4 | 执行历史、停止、错过补跑、去重并跳到结果、[恢复投递回执](../send-recovery/README.md) | 部分 | ../routine-runs/README.md |

## Pages and files

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| pages | M3 | 创建、查找、引用、更新、交互、问答、确认运行任务、恢复读者状态、固定和删除页面 | 部分 | ../page-kit/README.md |
| page-sharing | M5 | 分享、评论、要求修改、解决、发布、撤权立即生效 | 部分 | ../reply-pages/README.md |
| artifacts | M3 | 从交付卡保存文件、按成员查找、比较历史、恢复旧版为新版本。云端版本和权限待核 | 部分 | ../artifacts/README.md |
| board | M3 | 群任务同 ID、跨列、撤销、详情、归档与重启。独立云任务和跨端待核 | 部分 | ../tickets/README.md |

## Voice, calls and meetings

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| dictation | M6 | 听写开关、缺少模型、重启已测。实际授权、转写、取消及撤销后设备状态待验 | 部分 | ../dictation/README.md |
| calls | M6 | 呼入、接听、拒绝、通话中断、结束和记录 | 待核 | — |
| meetings | M6 | 关联日历、单次及系列入会、离开、转写、分享和删除 | 待核 | — |
| voice-settings | M6 | 选择输入输出、模型和音色，试听失败可回退 | 待核 | — |

## Apps and tools

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| connect-apps | M5 | 连接、重连、多账号切换、工具授权、断开 | 部分 | ../connect-apps/README.md |
| tool-servers | M4 | 发现、审批、分配与撤销，插件目录、预览与组件管理。[文本附件](../skill-directory/README.md)已测，远程账号、群聊、组织治理与外接客户端待核 | 部分 | ../plugin-market/README.md |
| skills | M4 | [示教与原生技能库](../teach-skills/README.md)、skills.sh 搜索与预览、安装文本附件、DSH 实读和回收。跨空间、远端设备及平台治理待核 | 部分 | ../skill-directory/README.md |
| bot-templates | M4 | 四套内置模板预览、创建、技能冲突与回退。服务端模板另见 M5，跨端同步待核 | 部分 | ../bot-templates/README.md |
| bot-template-sharing | M5 | 服务端草稿核对、审核与下架、创建暂停副本、撤回。跨端同步、Windows 和独立复验待核 | 部分 | ../template-share/README.md |
| agent-import | M4 | 五类来源本地预览、选择、群聊、冲突和中断重试。外部连接、完整工作区与远程恢复待核 | 部分 | ../agent-import/README.md |
| oauth-returns | M5 | 工具与消息渠道登录返回、取消、过期、错账号拒绝 | 待核 | — |

## Settings

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| account | M5 | 名称、密码、其他会话、已有通行密钥、导出、自助删除前核对。注册通行密钥、导入及跨端待核 | 部分 | ../team-account/README.md |
| preferences | M1 | 主题、语言、减少动效、聊天偏好重启保持。已验本机链接开关与站点，账号同步待核 | 部分 | ../chat-links/README.md |
| space-settings | M5 | 成员权限、规则与覆盖来源只读、移除后访问被拒。策略写入和跨端待核 | 部分 | ../team-members/README.md |
| models | M1 | 仅用接收方凭据，配置、测试、切换、清除与重启 | 部分 | ../chat-model/README.md |
| memory | M4 | 查看、分区增改、搜索、删除撤销、字符预算与 Markdown 导出。隐私 Bot 待审建议可编辑、批准、拒绝。多人空间、外部服务、远端文档待核 | 部分 | ../memory-review/README.md |
| approvals | M1 | 最小权限、准确显示审批、撤权即时生效、[过期请求与重启](../chat-asks/README.md)不提权 | 部分 | ../agent-cu/README.md |
| vault | M5 | 凭据导入、分配、吊销、脱敏审计、跨空间拒绝 | 部分 | ../vault/README.md |
| messaging | M6 | 渠道接入、外部提问、身份绑定、重复事件去重与撤销 | 待核 | — |
| labs | M4 | 任务看板独立启停、关闭恢复原入口。账号同步、服务端策略与其他实验待核 | 部分 | ../tickets/README.md |
| ai-data-sharing | M5 | 核对空间和接收方，允许、拒绝可选服务、撤销与重置。语音权限已验，实际外发、模型和记忆待核 | 部分 | ../team-consent/README.md |

## Organization and billing

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| usage | M7 | 分成员用量、时间范围、上限与明细一致 | 部分 | ../usage-routes/README.md |
| billing | M7 | 测试环境套餐、购买、取消、退款、回调重放不重复记账 | 待核 | — |
| wallet | M7 | 测试钱包连接、限额拒绝、断开和账单一致 | 待核 | — |
| organization | M7 | 组织生命周期、权限、邀请、域名、预算、策略、集成、共享登录和审计已局部联测。真实身份与跨端待核 | 部分 | ../organization-vault/README.md |
| admin | M7 | 服务管理员授权、越权拒绝、配置变更与审计 | 待核 | — |

## Platform

| ID | 轮次 | 最少核对的行为 | 状态 | 证据 |
|---|---|---|---|---|
| notifications | M6 | 前后台消息、工作提醒、静音、点击定位、撤销 | 部分 | ../local-3/README.md |
| keyboard-shortcuts | M1 | 快捷键帮助、焦点、Esc 层级、冲突与减少动效 | 部分 | ../keyboard/README.md |
| share-in | M6 | 从系统、扩展分享文字与文件，预览确认后再送到指定聊天 | 部分 | ../share-in/README.md |
| links | M6 | 本机链接冷启动、已有窗口、换空间及无效目标已测。跨端登录、外部链接与系统关联待核 | 部分 | ../deep-links/README.md |
| client-updates | M8 | 版本提示、失败重试、更新后保留数据与回退。已验[运行期升级互斥与图形恢复](../desktop-recovery/README.md)，WSLg 待验 | 部分 | ../local-3/README.md |
| public-pages | M7 | 公开页面、匿名权限、链接失效和撤回 | 待核 | — |

## 上游清单与实际路由的差异

D01–D06 要追查更名、移动和删除。D07–D20 要补查入口，并关联到已有 ID 或新增验收。这里登记的是上游差异，不能直接计作 Hivebot 缺陷。

| ID | 上游检查输出 | 关联 |
|---|---|---|
| D01 | board: mobile has no board | board |
| D02 | connect-apps: web has no overlay:integrations | connect-apps |
| D03 | tool-servers: web has no overlay:mcp | tool-servers |
| D04 | skills: web has no overlay:skills | skills |
| D05 | bot-templates: web has no overlay:templates | bot-templates |
| D06 | agent-import: web has no overlay:import | agent-import |
| D07 | Not in the feature map: web /app/mail | [空间邮件](../team-mail/README.md) · 桌面已测标签与模拟回复，外部投递待验 |
| D08 | Not in the feature map: web /app/calendar | [工作区月历、议程、增改删](../collection-calendar/README.md) · [定时任务](../routines/README.md) · 部分 |
| D09 | Not in the feature map: web /app/collections | [本机集合](../collections/README.md) · 部分 |
| D10 | Not in the feature map: web /app/collections/:collectionId | [集合详情](../collections/routes.tsv) · [双向关联与本机活动](../record-links/README.md) · [跨日排期和日期跳转](../collection-calendar/README.md) · 部分 |
| D11 | Not in the feature map: web settings:live | [指点提问与面板快捷键](../live-settings/README.md) · 部分，实时语音和托盘待核 |
| D12 | Not in the feature map: web panel:side-chat | [原消息入口、私聊独立草稿与重启](../side-chat/README.md) · 部分 |
| D13 | Not in the feature map: web panel:helper | [本机助手侧栏](../helper-panel/README.md)、[卡片](../chat-helpers/README.md)、冷启动续聊与单独停止，跨端待核 |
| D14 | Not in the feature map: mobile (settings)/feedback/index | [核对收件服务和正文、确认、服务端落库](../team-feedback/README.md) · 部分 |
| D15 | Not in the feature map: mobile (settings)/organization/activity | 组织动态 |
| D16 | Not in the feature map: mobile (settings)/organization/integrations | 组织集成 |
| D17 | Not in the feature map: mobile calendar/index | 日历 |
| D18 | Not in the feature map: mobile collections/index | 集合 |
| D19 | Not in the feature map: mobile mail/index | [邮件服务](../team-mail/README.md) · 移动入口与跨端同步待验 |
| D20 | Not in the feature map: mobile new-section | 会话分组 |
