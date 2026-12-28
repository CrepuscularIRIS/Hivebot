# DS-Bot 的 Rakazo 迁移台账

**2026-12-27 · 当前目标**　[全量实施与发布](../PLAN.md)覆盖全部三批，之前的演示范围作为历史记录保留。

**2026-12-27 · 历史演示范围**　本次先交付[基础远程演示](../demo-release/README.md)。移动端、外网和多媒体移入[后续计划](../demo-release/TODO.md)。保留下列全量对照与历史进度，演示通过不自动关闭全量条目。

2026-12-26 启动 · [逐项验收表](FEATURES.md) · [本轮实测与复现](RUN.md) · [原始接口及文件行号](../rakazo/rpc.tsv) · [总计划](../PLAN.md)

**M5 · [手机直连与配对](../phone-pairing/README.md)**　2026-12-27 Linux 试用版 hivebot-phone-pairing-v3。沿用 #155 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。[10 组配对行为](../phone-pairing/behavior.tsv)单独核对。59 项部分覆盖、29 项待核、0 项整体验收关闭。550 条公开 RPC、20 个补查项和 7 个 Exact 独有操作分别追踪。实体手机、真实外网、设备任务与 Windows 桌面待验。

**M5 · [本机服务](../local-server/README.md)**　Linux 试用版 hivebot-local-server-v2。沿用 #154 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。[9 组桌面行为](../local-server/behavior.tsv)单独核对，含待补差别。58 项部分覆盖、30 项待核、0 项整体验收关闭。550 条公开 RPC、20 个补查项和 7 个 Exact 独有操作分别追踪。退出后常驻、连续端口冲突、远程实例切换和 Windows 桌面待验。

**M4 · [技能搜索与参考文件](../skill-directory/README.md)**　Linux 试用版 hivebot-skill-directory-v2。沿用 #153 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。[本轮 5 项](../skill-directory/routes.tsv)补测 skills.sh 和技能附件，保留原 [#153 记录](../plugin-market/routes.tsv)。57 项部分覆盖、31 项待核、0 项整体验收关闭。550 条公开 RPC、20 个补查项和 7 个 Exact 独有操作分别追踪。远程设备同步、平台审核与 Windows 桌面待验。

**M4 · [插件市场](../plugin-market/README.md)**　Linux 试用版 hivebot-plugin-market-v2。沿用 #152 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。[本轮 10 项](../plugin-market/routes.tsv)含对既有共享能力的补测。57 项部分覆盖、31 项待核、0 项整体验收关闭。550 条公开 RPC、20 个补查项和 7 个 Exact 独有操作分别追踪。在线目录手动加载。平台审核、带附件技能和 Windows 桌面待验。

**M4 · [私聊审批与分配汇总](../tool-approval/README.md)**　Linux 试用版 hivebot-tool-approval-v2。沿用 #151 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。本轮对[已有 39 项](../tool-servers/routes.tsv)补查[6 项](../tool-approval/routes.tsv)，保留旧版证据。总表仍为 57 项部分覆盖、31 项待核、0 项整体验收关闭。550 条公开 RPC、20 个补查项和 7 个 Exact 独有操作分别追踪。群聊、正式远端、跨空间授权与 Windows 桌面待验。

**M4 · [按 Bot 授权工具](../tool-servers/README.md)**　Linux 试用版 hivebot-tool-servers-v2。沿用 #150 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。[39 项操作](../tool-servers/routes.tsv)跟踪共享能力、MCP 服务、组织、授权和外接客户端。57 项部分覆盖、31 项待核，尚未关闭任何整项。正式远端、跨空间、OAuth 和 Windows 桌面待核。保留 550 条公开 RPC、20 个补查项与 7 个 Exact 独有操作。

**M4 · [隐私 Bot 的记忆建议](../memory-review/README.md)**　Linux 试用版 hivebot-memory-review-v3。沿用 #149 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。在[上一轮 13 个记忆操作](../memory/routes.tsv)中补测[待审列表与决定](../memory-review/routes.tsv)，保留历史结果。56 项部分覆盖、32 项待核。多用户审批、服务商、跨端文档与 Windows 桌面仍待核。550 条公开 RPC、20 个补查项和 7 个 Exact 独有操作单列。

**M4 · [记忆条目和下载](../memory/README.md)**　Linux 试用版 hivebot-memory-v3。沿用 #148 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。88 项中 56 项部分覆盖、32 项待核。按[13 个记忆操作](../memory/routes.tsv)分别核对，建议审批、外部服务、文档同步与 Windows 桌面仍待核。550 条公开 RPC、20 个补查项和 7 个 Exact 独有操作单列。

**M4 · [桌面示教与技能库](../teach-skills/README.md)**　Linux 试用版 hivebot-teach-skills-v2。沿用 #147 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。88 项中 55 项部分覆盖、33 项待核。[19 个相关操作](../teach-skills/routes.tsv)分别追踪 10 个示教操作、5 个普通技能操作、3 个跨空间可用性操作和目录搜索。远端设备、跨空间共享、Windows 仍待核。550 条公开 RPC、20 个补查项与 7 个 Exact 独有操作保持单列。

**M4 · [成员导入](../agent-import/README.md)**　Linux 试用版 hivebot-agent-import-v3。沿用 #146 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。88 项中 54 项部分覆盖、34 项待核。[5 个导入操作](../agent-import/routes.tsv)覆盖本机预览、创建、批量选择、群聊和设置。跨空间、完整文件恢复、外部事件与 Windows 仍待核。550 条公开 RPC、20 个补查项与 7 个 Exact 独有操作保持单列。

**M4 · [内置 Bot 模板](../bot-templates/README.md)**　Linux 试用版 hivebot-bot-templates-v3。沿用 #145 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。88 项中 53 项部分覆盖、35 项待核。[模板与设置的 8 个操作](../bot-templates/routes.tsv)覆盖本机预览、创建和初始设置，账号共享、发布和审核待核。550 条公开 RPC、20 个补查项与 7 个 Exact 独有操作保持单列。

**M4 · [Bot 待办与模型审批](../open-work/README.md)**　Linux 试用版 hivebot-open-work-v4。沿用 #144 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。88 项中 52 项部分覆盖、36 项待核。[4 条 scratchpad 操作](../open-work/routes.tsv)分开登记桌面行为和待验项。知识库、跨设备同步、私有成员账号权限仍待核。550 条公开 RPC、20 个补查项与 7 个 Exact 独有操作保持单列。

**M3 · [文件版本与本地图库](../artifacts/README.md)**　Linux 试用版 hivebot-artifacts-v2。沿用 #143 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。88 项中 51 项部分覆盖、37 项待核。按[9 条 artifacts 操作](../artifacts/routes.tsv)区分本机实测与远程缺口。550 条公开 RPC、20 个补查项与 7 个 Exact 独有操作保持单列。

**M3、M4 · [群任务看板与实验开关](../tickets/README.md)**　Linux 试用版 hivebot-tickets-v4。沿用 #142 的 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f。88 项中 50 项部分覆盖、38 项待核。固定上游 Exact 的[七项 tickets 操作](../tickets/routes.tsv)单列，未计入 packages/contracts 的 550 条公开 RPC。服务端未随当前公开契约交付，先接本地群任务，保留独立后台工作、跨设备与云权限验收。

**M1、M5 · [团队待答与会话登录](../team-asks/README.md)**　Linux 试用版 hivebot-team-asks-v2。沿用 #141 的 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f。团队待答显式登录独立的回环测试服务。88 项中 48 项部分覆盖、40 项待核。[读写两条 RPC](../team-asks/routes.tsv)已用测试服务走查，正式服务、平台账号和 Windows 待验。

**M1 · [查看工具步骤](../tool-steps/README.md)**　Linux 试用版 hivebot-tool-steps-v3。沿用 #140 的 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f。对比上游 React 折叠行为和 Linux 单聊实际工具步骤。88 项中 45 项部分覆盖、43 项待核。[接口表](../tool-steps/routes.tsv)分列本机记录、订阅和代码模式。

**M1 · [失败回复与重试](../failed-run/README.md)**　Linux 试用版 hivebot-failed-run-v2。沿用 #139 的 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay 和 Rakazo ed5775f。对照新消息后重放旧重试、错误摘要、凭据修复、重启与回退。88 项中 44 项部分覆盖、44 项待核。[接口表](../failed-run/routes.tsv)另列多端身份和事务缺口。

**M1 · [创建成员与下载头像](../new-bot/README.md)**　Linux 试用版 hivebot-new-bot-v3。沿用 #138 的 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K 与本机 litellm/ui-replay。核对 Chief 和原生表单两条路径，复测长名单、下载目录、失败重试与回退。[接口表](../new-bot/routes.tsv)保留空间与模板缺口。

**M1 · [提问卡、回执与应用审批](../chat-asks/README.md)**　Linux 试用版 hivebot-chat-asks-v2。沿用 #137 的 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。复用 DS-Bot 的问题、表单、审批和消息持久化，迁移 Rakazo 的多选与补充答案逻辑。[接口表](../chat-asks/routes.tsv)单列团队外部会话与工具表单缺口。88 项中 42 项部分覆盖、46 项待核。

**M1 · [聊天链接与偏好](../chat-links/README.md)**　Linux 试用版 hivebot-chat-links-v2。沿用 #136 的 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5（npm latest）、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。按原版保留点击后直接打开的默认值。逐次确认与站点列表仅限桌面配置。新增[四条接口映射](../chat-links/routes.tsv)，含 preferences.update 的一个字段。88 项中 41 项部分覆盖、47 项待核。账号、远程和其他客户端仍待验。

**M1 · [Mermaid 图示和多语言 Markdown](../chat-diagrams/README.md)**　Linux 试用版 hivebot-chat-diagrams-v3。沿用 #135 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。Mermaid 11.17.2 按 Rakazo 固定提交锁定，在隔离预览中按需绘图。88 项中 40 项部分覆盖、48 项待核。链接确认、完整公式、跨端仍待验。

**M1 · [聊天表格与 Markdown](../chat-tables/README.md)**　Linux 试用版 hivebot-chat-tables-v3。沿用 #134 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。接入原版排序、方向判断与电子表格导出函数。Markdown 部分覆盖。88 项中 40 项部分覆盖、48 项待核。完整图表、链接行为与跨端仍待验。

**M1 / M4 · [发送恢复与任务回执](../send-recovery/README.md)**　Linux 试用版 hivebot-send-recovery-v2。沿用 #133 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。未确认的任务按版本恢复，投递待确认时只查原回执。普通消息沿用 DS-Bot 请求号、草稿和附件。send 部分覆盖。88 项中 39 项部分覆盖、49 项待核。跨设备与多窗口并发、系统输入法和真实断网待验。

**M1 · [长回复、重连和翻页](../transcript/README.md)**　Linux 试用版 hivebot-transcript-v2。沿用 #132 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。长回复停在开头，翻页以可见消息定位，按本地日期与 15 分钟间隔分隔。transcript、older-messages 部分覆盖。88 项中 38 项部分覆盖、50 项待核。真实服务长历史、跨段和跨端仍待验。

**M1 · [Bot 间会话、任务归属与历史重试](../peer-chat/README.md)**　Linux 试用版 hivebot-peers-v2。沿用 #131 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。复用 DS-Bot 送达记录，接入上游联系人排序和分页。bot-conversations 部分覆盖。88 项中 36 项部分覆盖、52 项待核。完整线程、通用附件、跨端授权和真实模型待核。

**M1 · [复制群聊、统一归档与删除影响](../group-lifecycle/README.md)**　Linux 试用版 hivebot-groups-v2。沿用 #130 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。删除 Bot 的群处理更新为上游规则。剩余未归档 Bot 少于两名会解散群，确认前明确列出。group-manage、bot-archive、archived-bots 部分覆盖。88 项中 35 项部分覆盖、53 项待核。多群清理的原子性、云资源、权限隔离和跨端待核。

**M1 · [归档、恢复与删除预览](../bot-lifecycle/README.md)**　Linux 试用版 hivebot-lifecycle。沿用 #129 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。区分收起聊天与停用 Bot，核对个人定时计划、重启、恢复和群管理员变动。删除沿用 DS-Bot 的保群语义。bot-archive 部分覆盖，88 项中 34 项部分覆盖、54 项待核。

**M1 · [资料与指令历史](../bot-instructions/README.md)**　Linux 试用版 hivebot-instructions-v3。沿用 #128 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。bot-profile、bot-instructions 部分覆盖。按上游分开保存简介和指令，核对同一会话中的替换提示与新分段的初始身份。邮箱、空间权限、真实模型和跨端仍待验。88 项中 33 项部分覆盖、55 项待核。

**M1 · 历史版本 #128 · [聊天模型与思考强度](../chat-model/README.md)**　Linux 试用版 hivebot-chat-model。沿用 #127 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。对照用例扩充同一回环服务的 litellm/ui-alternate 与 keyless/ui-locked，仅使用临时假凭据。按上游 bots.update 语义修正旧规格，同一 Bot 跨聊天共享选择。chat-model、bot-model、models 部分覆盖，尚缺真实服务商、空间权限、跨端与人工验收。88 项中 31 项部分覆盖、57 项待核。

**M3 · 历史版本 #127 · [助手侧栏和续聊](../helper-panel/README.md)**　Linux 试用版 hivebot-helper-panel-v3，沿用 #126 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。D13 复用 DS-Bot Side App，threads.stopHelper 验证冷启动续聊、流式请求中断和持久化。保持远程、外部助手和真实模型待验。88 项中 28 项部分覆盖、60 项待核。

**M3 · 历史版本 #126 · [助手卡片](../chat-helpers/README.md)**　Linux 试用版 hivebot-chat-helpers，沿用 #125 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。私聊中跟随 DSH 子会话，复用 DS-Bot 的单独停止和查看器。threads.stopHelper 追踪到本机操作，联机中止、独立侧栏和服务端仍待核。rich-cards 继续部分覆盖，88 项中 28 项部分覆盖、60 项待核。

**M3 · 历史版本 #125 · [商品卡片与购物车](../chat-products/README.md)**　Linux 试用版 hivebot-chat-products-v3，沿用 #124 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。核对图像授权、链接确认、订单、酒店、补货草稿、独立购物车与指定群成员。threads.cart、addCartItem、clearCart 追踪到本地行为，服务端和跨设备操作仍待验证。rich-cards 继续部分覆盖，88 项中 28 项部分覆盖、60 项待核。

**M3 · 历史版本 #124 · [聊天图表](../chat-charts/README.md)**　Linux 试用版 hivebot-chat-charts-v2，沿用 #123 的 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1 和 Rakazo ed5775f。先验私聊与群聊里的内联数据、悬停、放大、查看原文、重试和重启。rich-cards 进入部分覆盖，88 项中 28 项部分覆盖、60 项待核。图表文件读写、同轮替换、其余卡片及 Windows 安装版待验。

**M3 · 历史版本 #123 · [文档预览、下载和音频倍速](../chat-files/README.md)**　Linux 试用版 hivebot-chat-files-v4。DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1。沿用 Rakazo ed5775f，新增 PDF.js 6.5.438，详见[锁定依赖](../../../integrations/rakazo/kit/package-lock.json)。沿用 #122 的附件通道。原 iframe 只有外框的故障按双页正文重新验收。HTML 默认静态，手动授权后进入隔离查看器。属于 pictures-files 追验，88 项仍为 27 项部分覆盖、61 项待核。音频输出、完整文件库、跨端和 Windows 安装版待验。

**M3 · 历史版本 #122 · [聊天内播放 MP4](../inline-video/README.md)**　Linux 试用版 hivebot-inline-video-v2。沿用 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay、Pstack v1。以 Rakazo ed5775f 的播放组件、附件合同和无声 MP4 为对照。已验证私聊、群聊、DSH 交付、异常重试和回退到 #121。88 项中 27 项部分覆盖、61 项待核。跨端、其他编码和 Windows 桌面仍待验。播放走 DS-Bot 文件通道，未新增上游 RPC 完成项。

**M3 · 历史版本 #121 · [相册、缩放和图片标注](../image-markup/README.md)**　Linux 试用版 hivebot-image-markup-v3，DS-Bot 0.4.15、DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay。沿用 Pstack v1。标注复用 Rakazo ed5775f，绘制依赖 DS-Bot 安装树的 sharp 0.35.5（上游项目声明 0.35.6）。在 #120 后追加验证，仍为 26 项部分覆盖、62 项待核。跨设备权限、完整文件库、群聊原消息回复关系、Windows 桌面继续跟踪。

**M3 · 历史版本 #120 · [跳过已发图片与附件预览](../skip-image/README.md)**　Linux 试用版 hivebot-skip-image-v3 沿用下方基线。DS-Bot 0.4.15、DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、回环 litellm/ui-replay。私聊和群聊可以跳过一张图片，保留原图。跟踪预览、保存、取消和超限反馈。旧版 #119 无法执行跳过。88 项中 26 项部分覆盖、62 项待核。真实网关、跨端与 Windows 桌面仍待验。

**M3 · 历史版本 #119 · [导出私聊和群聊](../chat-export/README.md)**　在 DS-Bot 原生侧栏菜单中保存本地聊天记录，复用 Rakazo 的文件名与 Markdown 渲染。检查导出其他聊天、取消、重启与中文附件名。清空历史、旧版特殊卡片、外部账号权限与跨端仍待核。88 项中 23 项部分覆盖、65 项待核，前轮统计按当时记录保留。

**M4 · 历史版本 #118 · [命令输出和只读工具](../source-watch/README.md)**　[六类变化来源](../file-watch/sources.tsv)均有部分 Linux 实测。DS-Bot 任务表单增加输出监听，使用工作目录的隔离命令或当前私聊 Bot 已授权的只读 MCP 工具。跨端权限、组织规则、其他连接器、完整系统通知和 Windows 仍需核对。

**M4 · 历史版本 #117 · [网页变化和商品补货](../web-watch/README.md)**　DS-Bot 原生表单增加公开 HTTPS 与商品规格。隔离站点实测 TLS、JSON 字段过滤、指定规格补货、一次投递和重启。六种监听来源中，四种有部分 Linux 证据，命令输出与只读工具尚待接入。外部服务默认关闭，未做跨端和 Windows 桌面验收。

**M4 · 历史版本 #116 · [文件变化](../file-watch/README.md)**　在私聊任务选择已有工作目录的文件或文件夹，复用 Rakazo 的变化判定，按用户设置的间隔检查，经 DSH 投递变更摘要。[上游六种监听来源](../file-watch/sources.tsv)中，文件与 MCP 有部分 Linux 证据，命令输出、只读工具、HTTPS 与商品补货待迁移。跨端任务与平台服务另验。

**M4 · [只按事件运行](../event-only/README.md)**　从 DS-Bot 新建任务表单选择 MCP 事件，确认后保存独立私聊任务。用 DSH 会话接收匹配结果，支持暂停、恢复、改动后重新确认和按回执查找回复。[11 条任务接口](../routines/routes.tsv)仍为本机部分覆盖。未接入其他事件源、共享权限和跨设备调度。整体仍为 22 部分、66 待核。

**M4 · 历史版本 #114 · [MCP 事件触发](../routine-events/README.md)**　[任务接口](../routines/routes.tsv) 11/11 条已有部分本机证据。本轮覆盖 `routines.mcpEventServers`、`routines.mcpEventTypes`。从已授权的 DS-Bot 插件选服务和事件，给现有私聊定时任务加筛选，命中后交给 DSH。独立事件任务见上方新一轮，企业权限、外部服务和跨端行为仍待核。总表仍为 22 项部分、66 项待核。

**M1 / M4 · [聊天框提及任务](../routine-mentions/README.md)**　[任务接口](../routines/routes.tsv) 9/11 条有部分本机证据。接入 `routines.listForMentions` 和 `threads.sendWithRoutines` 的本机路径。已实测同名任务、双 Bot 单次运行、正文分流、丢回执重试与重启。分步投递与聊天正文无法组成跨服务事务。剩余两个任务接口涉及 MCP 事件服务器和事件类型。完整产品仍有未验项。

**M3 / M4 · [页面确认运行任务](../page-routines/README.md)**　[页面接口](../reply-pages/routes.tsv) 14/30 条、[任务接口](../routines/routes.tsv) 8/11 条有本机部分证据。已接入同一私聊确认、任务与页面变更拦截、重试及重启去重。88 个功能仍为 22 个部分、66 个待核，另跟踪 20 项差异和 550 条 RPC。接下来补任务提及、MCP 事件、多人授权和跨端恢复。以下为各轮记录。

**M4 · [执行历史与停止本轮](../routine-runs/README.md)**　[任务接口](../routines/routes.tsv) 7/11 条有本机部分证据。新增私聊独立运行的取消、已完成和失败分类、鉴权恢复入口、离线一次补跑与回退复验。仍有 22 项功能部分覆盖、66 项待核，另列 20 项差异及 550 条 RPC。继续核对多任务共用回合、子任务、页面触发、事件源、提及和跨端授权。以下记录各轮当时范围。

**M4 · [定时任务](../routines/README.md)**　[任务接口](../routines/routes.tsv) 6/11 条有本机部分证据。DSH 到点投递、手动确认、私聊回复定位、重启及版本往返已测。日历也可查看定时任务。88 个功能中 22 个部分覆盖、66 个待核，另有 20 项差异和 550 条 RPC 分开跟踪。下一步核对运行状态、停止、错过补跑、事件与页面触发。以下保留各轮当时结果。

**M3 / M4 · [工作区日历与集合排期](../collection-calendar/README.md)**　[日历接口](../collection-calendar/routes.tsv) 4/4 条有本机部分证据，覆盖工作区日程、集合记录起止时间、月历和两周议程。D08、D10 仍为部分。待接入例行任务、会议及预订、额外来源、成员权限与服务端通知。移动端 D17、D18 独立验收。

**M3 · [记录关联与详情](../record-links/README.md)**　[集合接口](../collections/routes.tsv) 10/10 条、[页面接口](../reply-pages/routes.tsv) 13/30 条有部分本机证据。新覆盖双向关联、详情编辑和活动记录。D10 在该轮仍为部分，日历时段、跨账号权限、远端事件和同步未验收。移动端 D18 单列。以下按轮保留当时结果。

**M3 · [本机集合](../collections/README.md)**　接入表格、列表、看板和按日期标记的日历。页面按声明和本次授权读写，断开或版本改变后重新授权。当轮[集合接口](../collections/routes.tsv) 8/10 条和[页面接口](../reply-pages/routes.tsv) 13/30 条有部分本机证据。继续补关系、活动、日历时段、跨账号权限与同步。D09、D10 对应的移动端 D18 独立验收。

**M3 · [动态页面与本机读者状态](../page-kit/README.md)**　接入 Rakazo 固定提交的校验器、运行时和双层查看器。私聊与群聊覆盖表单、同意后问答、引用草稿、复制和重启。该轮 [30 条页面接口](../reply-pages/routes.tsv) 有 10 条具备部分本机证据。接下来补集合、实时数据源、组件逐项实走、多人授权与跨设备恢复。

**M3 · [页面问答与卡片更新](../page-ask/README.md)**　按版本核对问答按钮、目标会话和同意范围。覆盖私聊、群聊、异步回复、取消、重启和同页新卡片。仍待完整 Page Kit 运行环境、跨账号授权、离线重试和长历史加载。该轮页面接口 9/30 有部分本机证据，每条仍保留缺项。

**M3 · [会话页面](../chat-pages/README.md)**　用 DSH 的工具注册机制接入 save_page，Bot 可创建、查找、读取、改版和返回引用。核对 DS-Bot 聊天气泡、会话范围、侧栏、置顶消息菜单和原生引用栏。后续需补多人审批、可交互页面和跨端权限。跨会话的 Bot 可见性比上游更窄，见[18 个权限组合的差异](../chat-pages/origin.txt)。

**M1 · 未读起点**　[私聊与群聊逐条标记](../unread-from/README.md)。聊天中标记后本次访问保留未读，重新进入时使用 DS-Bot 的新消息分隔线。继续核对长历史、跨端、托盘计数和隐藏消息。

**M3 / M5 · [从回复创建私有页面](../reply-pages/README.md)**　[上游入口与确认框](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/message-hover-actions.tsx#L106-L136)要求确认后建立私有页面并打开分享面板。[上游存储](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/content/reply-page.ts#L47-L96)以读者为所有者，复制可读的文字和图表，保留 v1，隔离源会话。按此验收取消、不可见回复、无有效内容、超限处理、重启和权限。收藏摘录不计入页面验收。已按 [30 条页面接口](../reply-pages/routes.tsv)分别追踪本机行为与缺项。独立副本不继承会话归属。跨用户授权和审阅另测。

**M1 / M2 · 选段、收藏和朗读**　[操作、测试与回退](../message-speech/README.md)。选段按 Ctrl+L 放入原生引用栏，支持本机收藏。支持单条朗读和私聊按 Bot 开启自动朗读。企业语音配置、真实通话争用、后台送达和跨设备同步待核。

**M1 · 消息置顶**　[私聊与群聊原文定位](../message-pins/README.md)。每个会话最多 20 条，复用 DS-Bot 菜单和历史高亮。按会话分段和消息编号定位。远端事件、多条合并回复与全历史仍待核。

**M1 · 侧栏排序**　[全局置顶、分组和快捷键](../sidebar/README.md)。已纳入 chat-organize。[普通会话手动排序、恢复按活动排序和拖动入群](../roster/README.md)接入现有原生控件。需要继续核对跨空间权限、远端并发与同步。

**M1 · 会话管理**　[聊天列表、稍后提醒、未读与搜索](../inbox/README.md)沿用 DS-Bot 的原生分组、首席入口、置顶和审批。新增长短提醒、定时返回、快捷键与动态过滤。部分复验覆盖 4 个条目。还需全历史、跨空间、后台通知和服务端归档。

**M1 · 停止任务**　[单独停止、全组停止、审批撤销、重新申请与重启](../stop/README.md)。保留 DS-Bot 原生实现。Linux 桌面回放验证了迟到的模型响应未出现在群里，仍需核查后台助手、远程会话和跨端同步。

**M1 · 群聊与点名**　[两名成员同时接单、单人使用电脑、文件归属与重启](../group-cu/README.md)。已与固定 Rakazo 源码对照候选和光标行为，补齐中文句中点名。桌面执行与审批在本机实跑，模型选择由脚本给定。

**M1 / M2 · 电脑审批**　[从聊天查看操作并接管](../agent-cu/README.md)。在固定 DSH 上重放本机 litellm/ui-replay 的工具请求，真实 DS-Bot 宿主拒绝越级输入和接管后的迟到快捷键。成员获得会话授权后成功创建看板任务、导出并重新取图。审批、电脑面板、设置均只覆盖部分。仍须接收方模型验证群聊分派与跨设备行为。

**E01 首屏**　[本机开场与回退](../first-run/README.md)已验证从未配置模型的 Chief 直接打开只读桌面。E01 至 E04 均已在 Linux 复测，各项只代表对应窗口行为。

**M1 / M2**　[rc.5 接管与编辑](../keyboard/README.md)已复验 E03、E04，同版重跑了团队目录和群聊。未覆盖的权限与跨平台路径保留待验。

**当前基线**　[DSH rc.5 独立升级](../rc5/README.md)已完成 Linux 构建、恢复回放和真实 CU，rc.4 保留用于回退。

**M0 更新**　[Linux 内嵌 0.3.0-rc.4 验证版](../engine03/README.md)完成真实宿主授权与重启、桌面 CU 和原生团队回环测试。[宿主恢复实测](../recovery/README.md)验证了 SIGKILL 后自动重启及二次退出时的手动重试。原安装可切回。目标版的真模型与完整验收仍待补齐。

用户最新指令覆盖此前的本地限定。所有远程、平台、组织、通信和商业能力都登记，默认关闭外部服务，按授权接入。验收目标是用户在 DS-Bot 中完成对应操作。保留 DS-Bot 的布局、主题、控件、动效与权限，复用 Chief、TEAM_TOOLS、群聊、浏览器、审批和 Pstack。无需恢复 SuperAgent、另造客户端或改变默认主题。Grok Bot 仅留作先期体验对比。SkyDive 不属于本任务。

**M1 进展**　[命令面板](../palette/README.md)已有 7 个本机动作和过滤后成员序号键，E02 已复验。原表 command-menu 部分完成，页面搜索、远端及相关动作仍有缺口。

## 核对结果

| 核对对象 | 当前读数 | 怎样使用 |
|---|---|---|
| [上游功能表](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/scripts/feature-map/feature-map.mjs) | 13 类 88 项，目标 DSH 下尚无完整验收 | 保留 ID，先测 DS 原生行为，再补实现。Exact 一列只描述上游另一客户端 |
| [上游路由检查](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/scripts/feature-map/parity.mjs) | 20 处偏差，6 个旧引用不匹配，14 个实际入口未登记 | [D01–D20](FEATURES.md) 单独复核。多个入口会对应同一能力 |
| 接口清单 | 74 个前缀，550 条操作，归入下方 12 组 | 逐条查请求、权限、成功、失败、重试、事件和 UI 归属。一个功能可用多个接口 |
| [历史 Linux 抽样](../local/SCOPE.md) | 20 项中 10 项在限定范围跑通、6 项部分完成、2 项未实现、2 项未验收 | 仍有 10 项未闭环。与上面三行重叠，不相加，不估整体百分比 |
| [本轮 CU](RUN.md) | 两项入口体验差距，两项键盘行为差距 | 进入 M1、M2。只读点击没有产生任务，草稿重开仍在 |

**最大差距**　群内点名、成员获批后操作 [GTK 看板](../../../integrations/rakazo/notebook.py)、导出并送回群里的路径已在脚本指定工具时走通。下一步核对接收方模型自主执行、真实任务 ID、文件写入中途取消和后台助手的状态、私有及远程设备、Windows 桌面。[旧连接器](../../../integrations/rakazo/rakazo-host.mjs) 只覆盖部分远程任务操作。

## 固定输入与替换边界

- [Rakazo](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e) ed5775f18219387c9f31d97cae4e241a1c96ea2e，核对时 HEAD。按 [产品定义](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/PRODUCT.md)、功能表、代码和实际行为交叉验证。固定提交后的变化单独评估。
- [DS-Bot v0.4.15](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15) e818174f1d48b06150989ee21239c2ed5bf05e66。现有可回退 Hivebot Local 1341e9cb，内嵌 DSH 0.2.2-rc.5，CU 驱动 0.28.0。Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX / i9-14900K。外屏 1320×860，内屏 960×600。此次无网关、无 Key。旧回环 litellm/ui-replay 仅用于模拟。
- 目标用 [npm latest 读数](../rc5/npm.txt) 的 @deepseek-ai/dsh 0.3.0-rc.5，Node 24.24.0。latest 当前为候选版，next 和 alpha 不自动混入。每次切换版本单独 PR、单独目录、保存版本和回退证据，冻结期不换。真模型、外部服务和 Windows 先登记具体网关、模型、系统、机器与版本，再跑验收。凭据由接收方提供，无开发者环境回退。

## 分轮实施与退出条件

先在 Linux 做 M0–M7，再做 M8 的 Windows 实走和最终交付。各轮可拆多份 PR。M1 起新功能均对 M0 的目标引擎验证。缺少外部测试环境时保留待验并推进独立项。每项先查原版，确认复用、适配或缺失，再实现最小可操作路径。服务能力可以复用上游并通过适配层连接，只有跳转或占位按钮不能通过。

| 轮次 | 工作与依赖 | 本轮退出证据 |
|---|---|---|
| M0 引擎 | 单独副本迁移 Node、Cordis、认证、工具注册和平台依赖。按[兼容检查](RUN.md)逐步推进 | 空 HOME 启动、匿名拒绝、合法会话可用、内嵌工具实调与审批、重启、失败回退。先保住现有可运行版本 |
| M1 主路径 | 先做首次引导、命令搜索、团队与目录、消息、审批、Bot 和群，再串联 Chief → 建成员 → 群派活 → 可打开产物 | 同一任务关联会话、成员、事件和文件。重连不重复，取消后不回灌，父会话可用。原生与新增入口对照截图 |
| M2 电脑 | 接 M1。补键盘、私有与共享桌面、设备授权、真实模型 CU、指点、宿主与云机、浏览器工作区 | 两 Bot 同时执行不串屏；接管期间真实工具拒绝；显式归还后重看屏幕；超时、断连、回收、撤权有记录 |
| M3 产物 | 接 M1/M2。看板连真实任务。补文件、图片、视频、页面、批注、集合、导出与版本 | 群任务从派发到文件可追溯；并发编辑冲突可见；恢复保留新版；越权读取被拒 |
| M4 自动化 | 接 M1。统一计划、日历、触发、技能、记忆、导入、模板、插件、MCP 和子任务 | 时间与事件各执行一次；错过补跑去重；停止与迟到结果、权限撤销、导入失败回滚分别验证 |
| M5 身份与服务 | 接 M0/M1。支持本地服务、自托管和远程账号、设备配对、空间、凭据、连接器与分享。补 M2 云机和 M3 共享线上验收 | 双账号、双空间正反例，配对失效、跨域凭据隔离、分享撤销、服务离线与重连。仅使用测试账号 |
| M6 通信与跨端 | 接 M5。语音、电话、会议、邮件、消息渠道、通知、深链、扩展、移动入口与 CLI 对应动作 | 同一事件多端只处理一次；撤权后停止采集；取消、断线、转写删除与回跳可验证 |
| M7 组织与平台 | 接 M5。组织、管理员、审计、公开页、商店、计费、用量、钱包与限额 | 分角色拒绝错权，沙盒订单与回调幂等、限额、撤回及账单核对。不得用实际扣款或对外发送充当测试 |
| M8 交付 | Linux 先达标，再适配 Windows 原生目录、权限、显示、输入与生命周期。按同一行为表复跑 | 下面的交付标准全部有当前版本证据，遗留项清零，独立复核签字 |

### 旧样本剩余 10 项如何复查

| 项目 | 状态 | 下一步验收 |
|---|---|---|
| 11 指点 | 部分 | M2/M3 红圈截图经明确发送后，模型识别区域、连续追问并保留原图 |
| 12 收藏与检索 | 部分 | M1/M3 媒体收藏、跨会话定位、原消息删除和本地命令检索 |
| 13 浏览器 | 部分 | M2/M5 登录状态按空间隔离，快照恢复不覆盖同时编辑 |
| 14 能力 | 部分 | M1/M4 按账号、空间、Bot 检查允许、拒绝和撤销后的真实请求 |
| 15 日历 | 部分 | M4 合并日历视图与调度源，断线补跑、时区转换不重复 |
| 16 子代理 | 部分 | M1/M4 串并行、父会话继续、取消、迟到结果只归正确任务 |
| 17 真实模型操控 | 待验 | M2 用接收方模型完成非浏览器任务，录制人工接管期间拒绝与交回后新帧 |
| 18 私有电脑 | 未实现 | M2 两个私有桌面和一个显式共享桌面交叉读写、回收与重建 |
| 19 版本 | 部分 | M3 [本地文件对比和追加恢复](../artifacts/README.md)已实测，继续核对页面比较、跨设备冲突和历史归属 |
| 20 Windows 与宿主 | 待验 | M2/M8 Linux 专用显示器不证明宿主能力。分别验证显式授权、收回及 Windows 实机操作 |

## 接口归属与补查

下表对 [RPC 索引](../rakazo/rpc.tsv) 做无遗漏分组。每轮以操作名追踪 DS-Bot 复用点、差异、权限、结果和证据。组别只表示检查责任，不表示已实现。

| 组 | 领域 | 接口前缀 | 核对内容 |
|---|---|---|---|
| A | 会话与导航 | threads pins search groups botSections | 聊天、分组、消息动作、通话状态和购物车 |
| B | 成员与团队 | bots botAvatars export availability spaces spacePolicy spaceSettings | 建成员、模板、导入、设置、成员空间、导出 |
| C | 电脑与浏览器 | computer browserSync computerProvider credentialProviders trustedLinkSites cloudAccounts cloudComputers | 本机与云机、浏览器身份、终端、文件、接管与恢复 |
| D | 产物与本地数据 | artifacts pages pageApps pageReviews collections scratchpad | 页面、应用、产物、集合、评审、分享、版本 |
| E | 自动化与提醒 | calendar routines runs notifications | 日历、触发、提醒、推送、历史和取消 |
| F | 技能、工具与记忆 | agentSkills capabilities skills memory mcp mcpClients mcpConsent | 技能、记忆、MCP、授权范围与撤销 |
| G | 权限与审计 | agentSecrets botSecrets aiConsent approvalRules audit autoReview security vault | 凭据、审计、审批和数据授权 |
| H | 设置、模型、语音 | models onboarding preferences usage voice | 偏好、引导、模型、语音与用量 |
| I | 安装与恢复 | bootstrap health releaseFreshness updater | 健康、更新、引导与故障恢复 |
| J | 平台与身份 | accessGrants analytics apiKeys connections deployment devices feedback integrationSetup links marketplace me | 登录、授权、设备配对、第三方连接、自托管、遥测与反馈 |
| K | 通信 | externalConversations mail meetingCalendar meetings messaging phoneCalls | 邮件、电话、会议、外部消息 |
| L | 组织与支付 | billing organizations paymentWallet spendingLimit | 组织、商业、支付与管理 |

另外逐项核查非 RPC 行为，尤其是 [桌面壳](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/desktop/src/main) 的托盘、离线、窗口、全局快捷键、实时语音控制与屏幕选区，[客户端](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps) 的浏览器扩展、移动分享、Exact、网页与 CLI，还有 API 的 HTTP、SSE、Webhook、后台 worker、迁移与数据删除。发现未列行为就新增子项。禁止仅按清单行数宣称全量。

## 全程验收与回退

1. **DS-Bot 原生风格**　新增入口优先使用现有侧栏、命令面板、成员页、右栏、设置和审批卡。沿用字体、图标、颜色变量、焦点顺序及过渡。对比原生和适配版相同操作的起始、中间、完成、失败状态。中英文、明暗、减少动效、680×730 与宽屏均须可操作。内嵌远程页面不能代替原生适配。
2. **可追溯**　每项记录原版路径、输入、预期与实际、权限反例、版本、脚本、截图或日志。接口、驱动、真模型、Windows 桌面各自标明。现有 [CI](../../../.github/workflows/rakazo-contract.yml) 仅覆盖部分契约与组件。补每次合并的完整主路径、连续 20 轮、至少两次会话轮转、引擎崩溃和重启恢复、网关停、错 Key、断网和版本不符的 UI 与恢复命令。Chief 禁用全权放宽，保留审批。
3. **交付**　沿用[总计划](../PLAN.md) AC-1 至 AC-10 的用户结果。旧 AC-2/3 插件专用字段改以真实消息 ID 去重和界面动作回执复验。两平台新人自备上游包及 Key，按 README 30 分钟内拿结果。安装、升级中断可重试，卸载校验原文件摘要并保留用户产物。三次计时演示无需人工补救。
4. **发布**　每轮独立记录健康读数、空 HOME、截图、失败与恢复，写入 [LOG](../../LOG.md)。补齐同版本规格、缺陷、验收、演示、AI 幻觉和更新说明。核实上游许可证与署名再分发，区分 DS-Bot、Rakazo、Hivebot 来源。PR 记录 Agent 审查、人工裁决和复查，课程交叉验收第 6 节由验收方签字。切换失败关闭本轮入口，恢复备份的运行目录、配置和数据快照，回跑上一版，保留失败证据。
