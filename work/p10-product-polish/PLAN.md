# PLAN · p10-product-polish

2026-12-30 · [期末答辩与回归复核](defense-2026/README.md)。应用基线为 main f1b25fc6b。DS-Bot 0.4.15，Native DSH 0.2.2-rc.5，模型为本机回环替身。Ubuntu 24.04.5 x64，Z790 EAGLE AX，i9-14900K。另核对 GitHub 托管 Windows Server 2025 x64，机器为临时虚机。Windows 11 真模型保留独立复测项。

2026-12-29 · [三轮桌面打磨](embed-research/README.md#三轮交互复验)。main 277b9bc65 已含 #169、#170。候选代码 8b771b9cc，基线沿用 DS-Bot 0.4.15（e818174f1）、Native DSH 0.2.2-rc.5、Electron 44.7.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、本机五路协议替身。Windows Server 托管回放和 Windows 11 真机验收分开记录。

2026-12-29 · [Windows Native 派工结果与来源预览](embed-research/README.md) · 3dcfc4a5e。沿用下方 Ubuntu 先验的 Native 基线，DS Bot 0.4.15 与 DSH 0.2.2-rc.5、五路回环响应。独立核对原生安装器、群派工定位、卡片和引用。Windows 11 实机待验。

2026-12-29 · [Windows 11 优先与汇报方案](embed-research/README.md)。先复测 Pstack 派工、单次审批和 Win32 回执，分段测量等待时间。保留现有视觉，Android APK 搁置，不作为交付条件。以下历史记录保留原环境和版本。

2026-12-29 · [Ubuntu 先验](ubuntu-first/README.md)。从 1ad645a73 取代码，Gigabyte Z790 EAGLE AX / i9-14900K、Ubuntu 24.04.5 LTS x64、DS Bot 0.4.15（e818174f1）、CUA 0.28.0、Electron 44.7.0。Local 4 固定 DSH 0.3.0-rc.5、litellm/ui-replay，原生版共用代码固定 DSH 0.2.2-rc.5、127.0.0.1 五路协议替身。两个版本分别回放，保留 Windows 11 专项复测，不变更基座。

2026-12-29 · [Windows Native 17 项并行开发复验](windows-native/parallel/README.md)。基于 main fbceeb84d，DS Bot 0.4.15（e818174f1）、DSH 0.2.2-rc.5。沿用原生基线，Linux 隔离验证用 Gigabyte Z790 EAGLE AX / i9-14900K、Ubuntu 24.04.5 x64、临时回环协议服务（litellm/ui-replay 及五路替身）。原生 Windows 11、外部模型和设备验收另记。

2026-12-28 · [隔离桌面对照](windows-native/ISOLATED.md)。沿用 #166 的 DS Bot 0.4.15 和原配 DSH 0.2.2-rc.5。对照 Rakazo e1279b9，来宾实测为本机 Gigabyte Z790 EAGLE AX / i9-14900K、Ubuntu 24.04.5 LTS x64，临时 litellm/ui-replay 回环服务。可选 Windows 后端目标为 WSL2 Ubuntu-24.04，保留 Windows 原生 CU 基线。

2026-12-28 · 按用户要求启动 [Windows Native P0 与 P1](windows-native/GOAL.md)，仅限七项 P0 和十项 P1。沿用 #166 的原生基座。Windows 11 跑通由项目方反馈，具体功能单独留证。真实外呼、付费和其他 P2 不在本轮。

2026-12-27 · 单独验证 [Windows Native](windows-native/README.md)，固定上游 DS Bot 0.4.15（e818174f1d48b06150989ee21239c2ed5bf05e66）、原配 DSH 0.2.2-rc.5、Electron 44.7.0、CUA Windows x64 0.28.0。使用 GitHub 托管 Windows Server 2025 x64 虚拟机（10.0.26100，windows-2025-vs2026 镜像 20261213.340.1，物理机型未披露），空数据目录，不接模型网关。复用 Local 4 的客户端补丁，不替换已签入的 WSL 基线。原开发计划保持暂停。

2026-12-27 · 本轮仅处理 [Windows 与模型派工两个 P0](local4-p0/README.md)。[P1、P2 和暂缓项](TODO.md)只列计划，完成记录后暂停。沿用 Local 4 固定基座。

2026-12-27 · 按项目方决定，将 PR #164 全部开发内容作为 [Local 4 主线](local-4/README.md)。Local 3 的 0177dd25f 留作回退。沿用 DS-Bot 0.4.15、DSH 0.3.0-rc.5、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K、litellm/ui-replay 回环网关和 Rakazo ed5775f。保留全部待验项，主线切换与正式产品签收分开。

2026-12-27 · 第 27 轮保留 Local 3 的主机、系统、网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 与 Rakazo ed5775f。核对 [e1279b9](dictation/drift.txt)，新增[按住说话与 Hive Desk 冷启动检查](dictation/README.md)。

2026-12-27 · 第 26 轮沿用 Local 3 的机器、系统、网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 和 Rakazo ed5775f。核查 [e67f959](team-mail/drift.txt)，以 13e476f 临时服务验证[空间邮件](team-mail/README.md)。服务测试仅启用临时数据库的应用角色和邮件模拟器。

2026-12-27 · 第 25 轮沿用第 24 轮机器、系统、模型网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 与 Rakazo ed5775f。核查 068c0ea，验证[指点提问](live-settings/README.md)。13e476f 仅作[邮件角色对照](team-mail/README.md)。

2026-12-27 · 第 24 轮沿用第 23 轮机器、系统、模型网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 与 Rakazo ed5775f。核查 2235b37，用 13e476f 临时服务验证[反馈提交](team-feedback/README.md)。两者仅用于对照和联测。

2026-12-27 · 第 23 轮沿用第 22 轮机器、系统、模型网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 与 Rakazo ed5775f。按 13f1b53 核对[侧边对话](side-chat/README.md)，不变更运行基线。

2026-12-27 · 第 22 轮沿用第 21 轮机器、系统、模型网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 与 Rakazo ed5775f。[核查 a6cd9c9](comparison/routes/README.md)仅更新对照表。保留原 88 项并跟进新增 8 项，先测[本机链接](deep-links/README.md)，再处理跨端和外部服务。

2026-12-27 · 第 21 轮保留 Local 3 机器、系统、模型网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 和 Rakazo ed5775f。核查 7803ac6，使用 13e476f 和上游模拟器核对[推荐归属](team-referral/README.md)。[88 项清单](comparison/TRIAGE.md)有 76 项局部证据，12 项待核，完整签收 0 项。

2026-12-27 · 第 20 轮保留 Local 3 的机器、系统、网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 和 Rakazo ed5775f，核查 1ae2526。使用临时 13e476f 服务测试[按空间管理 AI 数据共享](team-consent/README.md)。[88 项清单](comparison/TRIAGE.md)有 75 项局部证据，13 项待核，完整签收 0 项。

2026-12-27 · 第 19 轮沿用 Local 3 的机器、系统、模型网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 和 Rakazo ed5775f。对照 5336f2a，使用 13e476f 临时服务验证[服务端账号](team-account/README.md)。[88 项清单](comparison/TRIAGE.md)有 74 项局部证据，14 项待核，完整签收 0 项。

2026-12-27 · 第 18 轮保留 Local 3 的机器、系统、网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 和 Rakazo ed5775f。新增[团队服务注册和邮箱找回](team-auth/README.md)，核对 ed5775f、隔离服务 13e476f 和 bdad62e 的认证实现。[88 项清单](comparison/TRIAGE.md)有 73 项局部证据，15 项待核，完整签收 0 项。

2026-12-27 · 第 17 轮沿用 Local 3 机器、系统、网关、DS-Bot 0.4.15、DSH 0.3.0-rc.5 和 Rakazo ed5775f。对照 bdad62e，在隔离的 13e476f 测试服务复跑[模板分享与审核](template-share/README.md)。[88 项清单](comparison/TRIAGE.md)有 71 项局部证据，17 项待核，完整签收 0 项。

2026-12-27 · 第 16 轮沿用 Local 3 的机器、系统、网关、DS-Bot、DSH 和 Rakazo 基线。对照 bdad62e 的[无变化画面重复操作保护](visual-loop/README.md)，Linux 隔离桌面复现旧行为，核验点击、聚焦、改目标、接管与重启。真实 Windows、其他原生驱动、缺帧场景和跨端仍待验。

2026-12-27 · 第 15 轮沿用 Local 3 的 DS-Bot 0.4.15、DSH 0.3.0-rc.5、Rakazo ed5775f 和原机器、系统及网关。新增[组织共享登录、删除与审计](organization-vault/README.md)。独立测试为 13e476f、PostgreSQL 16.16、Chrome 156.0.8078.79 与合成站点，bdad62e 仅作[代码对照](organization-vault/upstream.txt)。24 个组织接口均有局部证据。仍需验证生产受保护浏览器、真实身份、移动端 D15 和 Windows 安装交互。

2026-12-27 · 第 14 轮沿用第 13 轮全部产品基线和独立测试环境。[组织管理](organization/README.md)补入 16 个组织接口的局部证据。另查 Rakazo bdad62e 的聚焦保护，仅作上游对照。组织凭据、删除、审计、真实邮件、Computer Use 重复聚焦保护与 Windows 交互继续待验。

2026-12-27 · 第 13 轮沿用 Local 3 冻结基线。新增[共享空间、邀请和权限](team-members/README.md)。兼容性对照单独使用 Rakazo 13e476f、PostgreSQL 16.16 和合成账号。产品仍构建于 ed5775f。下一步核验组织邀请、策略写入与跨端撤权。

2026-12-27 · 第 12 轮 Linux 基线不变。[网关显示和复制测试](gateway-privacy/README.md)覆盖不连接 Hive Desk 的聊天窗口，原有隔离桌面测试继续独立运行。

2026-12-27 · 第 11 轮沿用 Linux 基线，补测[网关超时与响应体冲突](gateway-status/README.md)和[旧检出的换行](windows-local/TEST.md)。

2026-12-27 · 第 10 轮保留 3a37da5b0 的安装源。[Responses 回归](model-probe/README.md)覆盖缺失调用 ID 和中断恢复，已在相同构建上[复跑三遍](demo-local/3a37da5b0/README.md)。

2026-12-27 · 第 9 轮沿用 Local 3 回归基线。新增[启动与图形恢复](desktop-recovery/README.md)。实测不加禁用 GPU 的启动参数，测试显示器为 Xvfb，窗口管理器为 Fluxbox。Linux 内核与 WSLg 驱动分别核验。

[第 12 周交叉验收](classroom/README.md)沿用 Local 3。自测与外组判定分别记录。正式发布前仍需完成未决项。

[集成版三遍复跑](demo-local/mvp1-demo-script.md)和[Windows Git 换行](windows-local/TEST.md)补测完成。上游 [fcdef28 退出与 GPU 恢复差异](comparison/routes/README.md)已补 Linux 实测，WSLg 和 Windows 更新仍待验，固定基线不变。

2026-12-27 · 维持 Local 3。新增[本地分享和浏览器入口](share-in/README.md)，后续需核对系统分享、跨空间和移动端。[两版路由](comparison/routes/README.md)与[上轮三遍演示](demo-local/dc96b9bb2/README.md)分别留证。

[三遍计时和回退步骤](demo-local/mvp1-demo-script.md) 已归档。Linux 本地回放与 Windows 真机、真实模型和外组验收分列。

### 2026-12-27 · Rakazo 全量对齐目标

以 main `0177dd25f` 为起点，沿用 Local 3 的基座、主机、网关、审批与自备密钥要求。当前工作在 `codex/hivebot-rakazo-parity` 集成，维持草稿 PR。以[功能验收表](comparison/FEATURES.md)、[最新范围](comparison/TRIAGE.md)和[接口对照](rakazo/rpc.tsv)为准。前期暂缓仅表示顺序。[用量归属](usage-routes/README.md)、[本机空间](spaces/README.md)、[连接器](connect-apps/README.md)和[密钥授权](vault/README.md)及[引擎崩溃恢复](recovery/rc5/README.md)已有 Linux 局部证据，Windows 真机与独立验收待做。

1. 先验证本地 37 项，继续覆盖所有 23 项扩展、28 项跨端与服务、20 条路由差异和后续上游新增接口。跟踪同一模型在不同线路上的用量、工作空间隔离、插件连接、密钥与权限、Pstack 派工、持续学习和 Computer Use。比对原版，优先复用已有功能。
2. 按用户原验收标准先 Linux 再真实 Windows。两端各一次独立 30 分钟安装实走，验证主路径、重启和引擎崩溃恢复、20 轮稳定性、四类故障、升级回滚与卸载。保留测试命令、运行记录、截图和第三方验收结论。模拟和 CI 分列。
3. 补齐规格、已知缺陷、测试验收、演示数据和计时脚本、AI 幻觉记录、更新说明及来源标注，连续演练 3 次。全量验收、许可证复核、审查及 CI 通过后统一合并 main，发布正式 GitHub Release，复核公开安装包、校验值与回退。

本轮回归基线固定为 DS-Bot 0.4.15 e818174f、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K。本机 OpenAI 兼容测试网关 litellm/ui-replay，回环地址或临时网络命名空间内的 192.0.2.1。仅作故障注入和[20 轮桌面测试](soak/README.md)，与日用五模型线路分开。[四类故障与复测](faults/README.md)覆盖 Linux，安装状态机使用模拟 WSL。CI 环境另列。

### 2026-12-27 · Windows Local 3

沿用 Local 1 的主机、基座、网关与 DSH，不变更上游固定提交。对照 [Rakazo 功能表](comparison/TRIAGE.md)补齐 [通知撤销、稍后提醒例外和独立版本检查](local-3/README.md)。基础 37 项已有局部证据，继续分项复验。优先核对真实 Windows 安装、通知回跳、Hive Desk 接管与恢复、Pstack 工作目录及重启后的记忆。

### 2026-12-27 · Windows Local 2

沿用下列 Local 1 全部基线。[仓库安装、旧版识别、窄窗导航和角色视线](windows-local/TEST.md)分别以 Windows 模拟入口和 Linux 桌面实测记录。Windows 真机、审批操控与首次计时仍待测。按 [Rakazo 逐项对照](comparison/TRIAGE.md)建议优先验证本地 37 项，23 项候选、28 项暂缓，未变更范围或升级基座。

### 2026-12-27 · Windows Local 1

[安装与配置](windows-local/START-HERE.md) · [分层证据](windows-local/TEST.md)。沿用 DS-Bot 0.4.15、DSH 0.3.0-rc.5、Node 24.24.0、Rakazo ed5775f、Poteto c230a27。直连 OpenCode Go（DS、HY）、Kimi Coding、智谱、MiniMax。主机验证基线 Ubuntu 24.04.5 x64 / Z790 EAGLE AX，模拟凭据。新增目标 Windows 11 x64 / Ubuntu-24.04 WSL2 + WSLg，机器型号与系统构建号待独立实测登记，尚未替换 Linux 验收基线。Windows 首装 30 分钟和原生操控均未签收。

### 2026-12-27 · v0.4.15-demo.1

[Windows 远程操作 Linux](demo-release/README.md) · [验证记录](demo-release/TEST.md) · [移至后续](demo-release/TODO.md)。本次发布优先基础展示。沿用 #156 的 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66、内嵌 DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1、Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。Linux 主机为 Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX / i9-14900K。原回放网关 litellm/ui-replay 本轮未启用，空用户资料、无模型、无密钥。另加 Windows 11 10.0.26200.9974 QEMU q35 x64 来宾作为操作端，Chrome for Testing 159.0.8154.112、OpenSSH、noVNC 1.7.0、aiohttp 3.14.5。未变更应用基座。

### 2026-12-26 · 全量目标归档

[Rakazo 全量迁移至 DS-Bot](comparison/PLAN.md) · [88 项行为表与路由补查](comparison/FEATURES.md) · [实测](comparison/RUN.md)。采用 DS-Bot 原生风格，含远程和平台能力。以下旧目标、SuperAgent 判据和本地限定仅供历史复查。

**当前 Linux 试用入口**　[手机直连与配对](phone-pairing/README.md) · [本机服务启停与端口恢复](local-server/README.md) · [技能搜索与参考文件](skill-directory/README.md) · [插件目录与组件安装](plugin-market/README.md) · [私聊审批和权限汇总](tool-approval/README.md) · [发现服务与按 Bot 授权](tool-servers/README.md) · [隐私 Bot 记忆建议审批](memory-review/README.md) · [记忆条目与分区下载](memory/README.md) · [桌面示教与技能库](teach-skills/README.md) · [成员导入](agent-import/README.md) · [内置 Bot 模板](bot-templates/README.md) · [Bot 待办与模型审批](open-work/README.md) · [已存文件、版本对比与恢复](artifacts/README.md) · [群任务看板](tickets/README.md) · [团队待答与独立登录](team-asks/README.md) · [查看工具步骤](tool-steps/README.md) · [失败回复与重试](failed-run/README.md) · [创建成员与下载头像](new-bot/README.md) · [提问卡与审批](chat-asks/README.md) · [链接确认与信任站点](chat-links/README.md) · [Mermaid 图示与多语言排版](chat-diagrams/README.md) · [聊天表格排序、复制与导出](chat-tables/README.md) · [发送恢复与回执核对](send-recovery/README.md) · [长回复、重连与历史定位](transcript/README.md) · [Bot 间会话、历史与取消](peer-chat/README.md) · [群聊副本、归档、恢复与删除影响](group-lifecycle/README.md) · [#130 单 Bot 归档记录](bot-lifecycle/README.md) · [Bot 资料、指令历史和回退](bot-instructions/README.md) · [私聊模型与思考强度](chat-model/README.md) · [助手侧栏和续聊](helper-panel/README.md) · [助手卡片](chat-helpers/README.md) · [商品卡片与购物车](chat-products/README.md) · [聊天图表](chat-charts/README.md) · [文档与音频附件](chat-files/README.md) · [聊天内播放 MP4](inline-video/README.md) · [相册、缩放与图片标注](image-markup/README.md) · [跳过已发图片](skip-image/README.md) · [私聊与群聊导出](chat-export/README.md) · [命令与只读工具](source-watch/README.md) · [网页与商品补货](web-watch/README.md) · [文件变化](file-watch/README.md) · [只按事件运行](event-only/README.md) · [旧版触发器兼容](routine-events/README.md) · [聊天框提及任务](routine-mentions/README.md) · [页面确认运行任务](page-routines/README.md) · [执行历史与停止本轮](routine-runs/README.md) · [定时任务、投递与回复定位](routines/README.md) · [工作区日历、议程与任务排期](collection-calendar/README.md) · [记录关联、详情与活动](record-links/README.md) · [集合、看板与页面授权](collections/README.md) · [动态页面与读者状态](page-kit/README.md) · [页面问答与旧卡片跳转](page-ask/README.md) · [会话页面、引用和双位置置顶](chat-pages/README.md) · [私有页面与本机链接](reply-pages/README.md) · [从消息标为未读](unread-from/README.md) · [选段与朗读](message-speech/README.md) · [消息置顶与原文定位](message-pins/README.md) · [普通会话排序与拖动入群](roster/README.md) · [跨分组置顶、拖放和键盘顺序](sidebar/README.md) · [会话管理、稍后提醒和搜索](inbox/README.md)。hivebot-page-routines-v2 采用同一 DS-Bot 0.4.15、DSH 0.3.0-rc.5 和 Pstack v1。测试用本机 litellm/ui-replay，试用时接收方自备模型。[hivebot-routine-runs-v2](routine-runs/README.md) 保留供回退。

**停止操作**　[群内停止、审批撤销与重启复验](stop/README.md)沿用同一 Linux 试用版。

**当前试验基线**　[rc.5 独立升级](rc5/README.md) · DS-Bot 0.4.15 e818174f，内嵌 DSH 0.3.0-rc.5，Node 24.24.0、Cordis 4.2.1、CU 0.28.0、Pstack v1。Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，i9-14900K。独立 HOME，桌面测试无网关，群聊恢复使用本机 litellm/ui-replay。前版 rc.4 供回退。

**M1 试用**　[原生搜索直达本机桌面与工具](palette/README.md) · [宿主恢复 PR #88](https://github.com/CrepuscularIRIS/Hivebot/pull/88)。沿用 M0 试验基线，暂未切换默认版本。

**M0 试验基线**　[独立构建与回退](engine03/README.md) · [异常退出恢复](recovery/README.md)。DS-Bot 0.4.15 e818174f，按上游 #3955 的 7b471ddb 和 beb216a1 适配，内嵌 DSH 0.3.0-rc.4、Node 24.24.0、Cordis 4.2.1、CU 0.28.0。Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，i9-14900K。空 HOME 本机 CU 不配置网关，团队与服务回放使用本机 litellm/ui-replay 和 Rakazo 测试服务。原 0.2.2-rc.5 演示副本保留。

> 长程 goal：goal-c519bdf0-6e5a-48a1-a2d6-facfcc7fc3b4（上限 457 轮；2026-12-11 换会话时重建——上一个 goal-9405d918-bdf7-454a-9201-799ef69a2f36 用掉了 43 轮，两个合起来还是 500 轮）。每轮开工先读 §6「现在做什么」和 work/LOG.md 最后 3 条；收尾更新这两处。需求原话见 BRIEF.md，完成标准原文见附录 A。

### 2026-12-26 · Hivebot Local · [PR #86](https://github.com/CrepuscularIRIS/Hivebot/pull/86)

外观复验沿用本节基线。独立桌面增加 GTK 3、PyGObject 和 Adwaita 图标，外层另测 680 × 730。见 [界面适配记录](local/style/README.md)。

锁定 DS-Bot 0.4.15（e818174f1d48b06150989ee21239c2ed5bf05e66）、内嵌 DSH 0.2.2-rc.5、@trycua/cua-driver 0.28.0、Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，i9-14900K。沿用 Pstack 输入。与上一轮的差异为 CU 演示不配置网关或 Key，外层 Xvfb 1320 × 860、内层 960 × 600。成员及旧 UI 回归仍用回环 litellm/ui-replay。没有切换日用基座。[复验记录](local/RESULTS.md)

### 2026-12-26 · Rakazo 第一轮原生适配

沿用下表的机器、系统和模型网关，Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，Xvfb 1320 × 860，回环 litellm/ui-replay。锁定 DS-Bot 0.4.15 e818174f1d48b06150989ee21239c2ed5bf05e66 和 DSH 0.2.2-rc.5。桌面以现有 Pstack 副本为输入，模板 c230a27f3505abf58652b5007e407fdeb2914feb。Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e，远端契约用独立回环 HTTP / SSE 回放。Node 24.21.0，npm 11.16.0。[范围和实测](rakazo/README.md) · [升级隔离试验](rakazo/DSH.md) · [PR #85](https://github.com/CrepuscularIRIS/Hivebot/pull/85)

后续依序验收真实任务落盘和自有测试账号、电脑接管与归还、Pstack 长流程与重复恢复、Windows 干净安装。云电脑、跨端共享和外部连接按[接口清单](rakazo/rpc.tsv)分批实现，逐项提供权限与失败恢复证据。DSH 新版在独立升级轮解决桌面认证和工具执行接口兼容问题。

### 2026-12-26 · 独立桌面外观 1.0.0

按用户当前桌面单独验证，课程版的安装、模型与验收记录仍使用下表原基线。[需求](grok-ui/BRIEF.md) · [安装与复验](grok-ui/README.md)

| 项目 | 本轮基线 |
|---|---|
| 桌面 | 本机已有 DS-Bot 0.4.15 Linux x64，内嵌 DSH 0.2.2-rc.5。主界面 CSS 与 JS 摘要见复验记录。无 SuperAgent 依赖 |
| 系统和机器 | Ubuntu 24.04 x64，Gigabyte Z790 EAGLE AX，Xvfb 1320 × 860。复验禁用 GPU |
| 模型网关 | 本机隔离的 HTTP 回放服务，仅监听 127.0.0.1 随机端口，litellm/ui-replay。无真实推理 |
| 视觉对照 | Grok Bot Linux x64 stable 1.15.1，提交 09441e5c0e28313d0bb280cd4c7a2658e9d1916b |
| 范围 | Hivebot Sand 主题和另行审批的 Hivebot Motion。侧栏、团队气泡视图、输入区、搜索和详情。暂不认定全界面逐帧一致或 Windows 实测通过 |

## 0. 基线对象（改任何一项都要单独留证；改了之后旧证据作废）

| 项 | 现值 |
|---|---|
| 基座 DS-Bot | 旧基线 0.3.8（AppImage sha256 16f83114624fade0e1e29f0d902d877938c7cbb9702441e0ada84d895cb7b6de）；新基线 0.4.7（2026-12-04 发布，AppImage 424,589,857 字节，sha256 9b6162a6e42b150586f9bb9537b7c0f0032bf5f5a753b024ce98cbf4f343cef0）。两份都存 ~/.cache/hivebot-demo/；M1 的技术项大多已打勾，出口里的独立审查那一项还没勾（第 6 节） |
| 内嵌 DSH | 0.3.8 里是 0.2.2-rc.1；0.4.7 里是 0.2.2-rc.5（cordis 4.1.0）。node v24.21.0、pnpm 11.7.0、yaml 2.9.1 两版相同 |
| 上游仓库 | Fei-Craft/DS-Bot（原 Fei2411/DS-Bot），Apache-2.0（2026-12-08 用 gh api 核实） |
| SuperAgent 依赖 | peerDependencies 全在 ^0.2.1-alpha.2 线（cordis 4.0.5-alpha.1） |
| AppImage 自带运行时 | node v24.21.0 / pnpm 11.7.0 |
| 模型网关 | 本机 OpenAI 兼容网关 http://127.0.0.1:4001/v1 + glm-5.3-flash（私有，不入库） |
| 实测机 | Linux：本机 Ubuntu 24.04.5 LTS x64（原装系统加 git，不预装我们自己的东西）；Windows：本机 QEMU/KVM 虚拟机（待建） |
| 仓库起点 | cbcb8dc2 |

## 1. 完成标准 → 可核查的验收项

每条都要有可重放的命令和退出码；截图只作辅助。

| 编号 | 验收项（通过的含义） | 怎么验 |
|---|---|---|
| AC-1 干净安装 | 从「空 home、还没下载 DS-Bot 安装包」起，到「主路径拿到结果」止，不超过 30 分钟；安装器每步打时间戳；key 由安装器或脚本写入，不靠人工 export | 空 home 实走脚本（M2 建），计时与各步耗时写进证据 |
| AC-2 主路径零回灌 | Chief 会话的持久化记录里，插件投进来的消息数 = 0（按消息 id 去重）；插件自己的库里，主会话每条 trigger 恰好 1 个判定且都是 ignore / watchOnly，工单 0、待投递 0。另：引擎重启后 Chief 最新一次请求实际用的系统提示仍是 DS-Bot 原生内容、原生工具在、没有 orchestrator_* 工具 | fresh-boot A6（会话 jsonl + 插件 sqlite 两头查）与 A7（读 system/message 与 request/header，不看界面）；旧版构建跑同一脚本 A6、A7 必红 |
| AC-3 插件看得见 | 界面上有三个锚点能做 DOM 加文本断言（候选：会话侧栏状态徽章、状态面板的 watch / eval / ticket 计数、权限提示文案）；改一次 /orchestrator/api/state，界面数值跟着变 | ego_verify 或 CDP 断言脚本（M2 查清客户端插槽在 DS-Bot 里能不能用之后定稿锚点） |
| AC-4 最小权限 | 插件不给任何会话设权限（主会话归 DS-Bot 和用户管，worker 跟 profile 默认）。运行时的沙箱模式与审批策略成对读，等于 profile 默认的这一对；旧版本留下的全权在升级后被收回。负向用例按变异做：把 permissionPresets.set 加回去，fresh-boot 的 A5 必须变红 | 读插件 /orchestrator/api/state 的实时值（活服务），不读配置文件，也不读界面文字 |
| AC-5 稳 | 主路径回归每次合并都跑且通过；20 个完整主路径单元（建 bot → 派活 → 落盘结果），跨至少 2 次会话段轮转和 1 次引擎重启，零退化；网关停、key 错、断网、基座版本不符四种故障各有界面反馈和恢复命令 | 回归脚本 + 故障注入脚本 |
| AC-6 卸载逐字节还原 | 空 home 首启 → 文件清单 A（路径 + sha256）→ 安装 → 操作 → 卸载 → 清单 B；A 等于 B（DS-Bot 自己的会话数据除外）；--purge-state 另测一条 | 清单比对脚本 |
| AC-7 Windows | 与 Linux 同一套安装、合并、卸载、回滚语义；虚拟机里干净安装实走留证 | 同 AC-1 的 Windows 版 |
| AC-8 演示 | 计时版演示脚本在全新 home 上连跑 3 遍，各自退出码 0，没有人工步骤（更新对话框要能禁用或由脚本关掉） | 演示脚本自带校验 |
| AC-9 文档 | 规格说明（含本表）、已知缺陷清单、测试与验收记录、演示脚本、AI 幻觉日志、更新说明齐备，版本号一致；来源标注可查（演示脚本每步标 [DS-Bot] 或 [Hivebot]，验收表有 source 列，README 有说明） | 文档清单逐项核对 |
| AC-10 独立复核 | 关键验收项至少一次由非执行者按脚本复跑并署名 | 独立子代理复跑记录 |

## 2. 里程碑与出口门

| 里程碑 | 做什么 | 出口门 |
|---|---|---|
| M0 清点定标（已完成 2026-12-08） | 实机走查（0.3.8）、基座差异评估；毛边清单和差异清单入库 | 两份清单已入库：evidence/product-audit-2026-12-08/REPORT.md、evidence/base-eval-2026-12-08/report.md |
| M1 基座更新与接口对齐 | DS-Bot 切到 0.4.7（安装器与插件实测原样可用，见 evidence/base-eval-2026-12-08/report.md）。清单（细目与状态见 §6）：①三个靠日志取端口的脚本改读 host-port.json——三个都已改完，单机起引擎走 scripts/engine-host.mjs；②版本文案、下载地址、首启弹窗说明——Linux 文档已改成 0.4.7，Windows 文档随 ③；③Windows 包换 0.4.7；④接口对齐矩阵逐项留结论；⑤三项与 dsh 版本强耦合的修复：AC-4 最小权限（已做）、AC-2 本地消息不回灌（已做，连同「重启后 Chief 被插件接管」一起修）、TEAM_TOOLS 派活的因果断言；⑥复核两个疑点（一条消息两个 PONG、worker 自称） | 新基线上 fresh-boot A1–A7、health-check 全过；对齐矩阵逐项有结论；三项断言全过。过不了就回退旧基线并写差异说明 |
| M2 Linux 主路径好用 | 安装一条命令（安装器自己生成骨架）、key 引导、预构建产物免联网构建、AC-3 可见性、清掉走查里的 P0 / P1 毛边；末尾做半天 Windows 预研（PowerShell 能否复现 Linux 的合并与卸载语义） | AC-1、AC-3 通过；主路径连跑 10 次零回灌 |
| M3 Linux 稳 | 可重放的主路径回归、四种故障注入、连续 20 单元、崩溃恢复、每轮健康趋势 | AC-5、AC-6 通过 |
| M4 Windows 适配 | 与 Linux 共用同一套语义；虚拟机实测 | AC-7 通过 |
| M5 拿得出手 | 演示脚本、演示数据、回滚；文档集；来源标注；独立预验收 | AC-8、AC-9、AC-10 通过 |
| M6 冻结与终验 | 冻结：不新增功能和文件；修回归必须重跑全套留证。对照全部验收项终验，打发布标签 | 全部验收项有当前基线上的证据 |

## 3. 每轮纪律

- 轮首读四样：本文件 §6、work/LOG.md 最后 3 条（重点看上次为什么没成）、git status 是否干净、本轮要跑的回归命令。
- 轮尾留五样：命令与退出码、证据文件与 sha256、基线四元组（AppImage sha256、内嵌 DSH 版本、pnpm 版本、系统与机器）、PR 链接、本文件与 LOG 的更新。
- 一轮只做一类结构性变更（基座版本、安装器语义、权限模型不同时动）；时间盒 90 分钟，超时就记下现状收尾。
- 停线（不再试，先弄清原因）：同一个根因假设被证伪两次；健康读数与实测矛盾（先改断言）；要换基线或动不可逆的操作；连续两轮没有新的证据；需要用户定范围或品味。
- 问用户只限：需求与范围、品味偏好、不可逆操作。
- 安全：起任何 DS-Bot 引擎前显式设 DSH_HOME。本会话 shell 继承的 DSH_HOME 指向真实数据目录，2026-12-08 出过一次事故（evidence/incident-2026-12-08-dsh-home-leak.md）。
- 变更走 PR：分支 → PR（写明验收项与证据）→ 独立审查 → 合并。

## 4. 证据与对外表述

- 证据放 work/p10-product-polish/evidence/，每条带基线四元组；基线一变，旧证据在 §0 标记作废。
- 对外只写「在某基线上实测……，证据在某处」，不写成能力承诺。
- 对外分发任何 DS-Bot 文件之前先核实它的许可证和 NOTICE；演示数据用合成 key，不含真实 key 和他人数据。
- README、验收表、演示口径逐项标来源：Chief、TEAM_TOOLS、界面主体是 DS-Bot 的；插件、安装器、Windows 包、健康检查是我们的。

## 5. 文档集（按软件工程模板自拟）

| 文档 | 位置 | 状态 |
|---|---|---|
| 规格说明（含验收项） | docs/product/SPEC.md，验收项以本文件 §1 为准 | 草稿（第 13 轮）：来源标注、功能与非功能需求、验收表摘录；AC-3 锚点等未定项列在 §10 |
| 已知缺陷清单 | docs/product/KNOWN-ISSUES.md | 草稿已建（第 6 轮 24 条，第 14 轮 39 条，第 16 轮 41 条，第 17 轮仍 41 条、K-040 转入已修，第 18 轮 43 条，第 19 轮 44 条，第 21 轮 45 条，第 23 轮 48 条：K-016、K-017 转已修，新增 K-047、K-048、K-049，第 24 轮 49 条：K-048 更新，新增 K-050（已修），第 25 轮 51 条：新增 K-051、K-052（0.4.9 的），第 26 轮 52 条：K-046 再修一份，新增 K-053（修了新写的那份判据，旧判据没改）；第 27 轮 52 条：K-049 转已修，新增 K-053（修了新写的那份判据，旧判据没改），第 29 轮返修后 55 条（按行数算；编号空过一处，最大编号是 K-056）：K-053 转已修，新增 K-054、K-055（归我们）、K-056（归 DS-Bot），第 29 轮合并后回测后 58 条（按行数算；编号空过一处，最大编号是 K-059）：新增 K-057（归 DS-Bot）、K-058、K-059（归我们）；第 32 轮 59 条（按行数算；最大编号是 K-060）：K-058、K-059 转已修，新增 K-060（当天就修了）；PR #61 只读审查之后条数不变、按 14 条意见改了五行；第 33 轮 60 条（最大编号是 K-061）：新增 K-061（健康检查行首的编号混用），第 34 轮 61 条（最大编号是 K-062）：新增 K-062（教程第 2 步的方法 A 把 key 写在命令行里）；第 35 轮 67 条（最大编号是 K-068）：新增 K-063、K-065、K-066（判据脚本自己的毛病，当天修了）、K-064（Chief 有时不在群里出声，归 DS-Bot）、K-067（20 单元判据的暖场会误判）、K-068（主路径判据读群名只读一次）；第 36 轮修掉 K-067、K-068（仍 67 条），只读审查之后新增 K-069 到 K-072（判据脚本的小毛病和没钉住的地方，未修），合并后回测之后新增 K-073（验收清单第 07 步读早了，未修），共 72 条（最大编号是 K-073）；第 37 轮 77 条（最大编号是 K-078）：K-069 到 K-073 转已修，新增 K-074（主路径走查的收尾等全机器的引擎，当天修了）、K-075（合并前的清单里第 11、12 步测的是公开仓库的主干，第 38 轮修了），只读审查之后又新增 K-076、K-077（当天修了）和 K-078（`soak-20.sh` 打印的引擎数是全机器口径，第 38 轮修了）；第 38 轮 83 条（最大编号是 K-084）：K-075、K-078 转已修，新增 K-079（未修）、K-080（当天修了）、K-081（归 DS-Bot 的行为，记着没修）、K-082（第六遍清单第 7 步不过之后记，判据脚本自己的毛病，当天修了）、K-083（第四次复核之后记，判据脚本里测试还没钉住的两处，没修）和 K-084（第六次复核之后记，文档守卫的范围测试没钉住「真的被查」，没修）；第 43 到 45 轮 85 条（最大编号是 K-086：K-085 第 40 轮修掉，K-086 第 45 轮落成文档守卫、第二个提交把范围放宽），随每轮更新） |
| 测试与验收记录 | docs/product/ACCEPTANCE.md（验收表：编号、命令、结果、证据、source、复跑人） | 草稿（第 13 轮建立，随每轮更新；第 18 轮核对过总数，第 20 轮更新）：十项里 4 项通过（AC-2、AC-4、AC-6、AC-8）、4 项部分通过（AC-1、AC-5、AC-7、AC-9），AC-3 最小版通过（第 28 轮，见 K-013），AC-10 部分通过（第 33 轮：整遍验收清单在第 29 轮由验收子代理从头复跑过两遍并署名；第 35 轮：清单以外的三个判据由另一个验收子代理从头跑过一遍，前两个通过；之后的版本还没有）；其余各项的复跑人仍是执行者本人 |
| 演示脚本（计时 + 回滚） | docs/product/DEMO-SCRIPT.md，配套脚本放 scripts/demo/ | 草稿（第 20 轮）：同一串步骤 S1 到 S8 的人工版和自动版、演示数据 A/B/C、回滚三层、出问题时怎么说、已知缺陷的说法或绕法，每一步标 [DS-Bot] 或 [Hivebot]；配套的 `scripts/demo/demo-run.sh` 在全新 home 上连跑 3 遍通过（AC-8，证据 `evidence/m5-demo-2026-12-09/`） |
| AI 幻觉日志 | docs/product/AI-HALLUCINATION-LOG.md（取材 work/LOG.md 的踩坑记录和两轮审查） | 草稿（第 13、14 轮）：21 条、五类，每条带出处；由犯错的同一个 AI 自行整理，不是独立审计 |
| 更新说明 | docs-public/RELEASE-NOTES.md | 已有，持续更新 |

## 6. 现在做什么

- [x] 核对上游功能表、路由偏差与 550 条 RPC，登记[分轮计划](comparison/PLAN.md)。
- [x] M0 Linux 独立副本完成内嵌启动、授权、注册表、审批与工具测试、Pstack 保留、CU 和切回旧版复测。
- [ ] M0 继续用接收方模型验证真实工具、审批拒绝与恢复、引擎崩溃恢复，再推进 M1–M8。以下为之前的分轮状态。

- [x] Local · 本机独立桌面、接管和产物 [CU 回放](local/README.md)。
- [ ] Local · [剩余场景](local/SCOPE.md) 优先查真实模型操控和归还后的屏幕状态，再做每 Bot 独立桌面与 Windows。

- [x] M0：实机走查（0.3.8）报告入库 evidence/product-audit-2026-12-08/REPORT.md。仍然有效的发现：F04 权限显示与实际不符、F03 装好了但进程没带 key 时零提示、F07 插件页描述写错了用途、F08 插件在主路径里零存在感（没出卡片，ticket 为 0）、F09 浏览器模式没文档。F01 更新框：换到 0.4.7 时没有，但上游 2026-12-08 发布 0.4.8 后同样每次启动都弹（KNOWN-ISSUES K-026）。
- [x] M0：基座差异评估入库 evidence/base-eval-2026-12-08/report.md，新基线定为 DS-Bot 0.4.7。
- [x] M1：health-check.sh 端口改读 host-port.json（0.4.7 上 7 项回归通过，日志 evidence/m1-health-check-2026-12-08.txt）。
- [x] M1：fresh-boot.sh 适配 0.4.x。新增 scripts/engine-host.mjs（按桌面壳的方式拉 host.mjs，带 token 的地址经 IPC 写进 <试验目录>/engine.url）和 scripts/lib/headless-engine.sh；0.4.7 上 exit 0（77 秒，A2 到 A4 全过）。证据 evidence/m1-headless-engine-2026-12-08/。
- [x] M1：verify-overlay-linux.sh 改用同一套库；0.4.7 上 exit 0（86 秒，W3 OK）。第 5 轮重写为 pwsh 等价验证（W0 到 W9，pass=81），见下面「Windows 包换 0.4.7」一项。
- [ ] M1 出口：独立审查没做成，本会话里也做不成了。第 4 轮三次没拿到结果（经过见 work/LOG.md 第 4 轮）；第 5 轮 Windows 包合入后再试，通道直接拒绝（final-review-already-attempted——把第 4 轮那次超时的调用算作已用过）。这个会话的审查台账上还挂着上一目标遗留的 12 条「未核实」（completionClaimAllowed=false）。出路：换一个新会话再派审查（范围缩到一次能审完的量），或由用户侧安排人复核。在此之前所有批次都如实标「未经独立审查」。
- [ ] M6 冻结前：审查台账里上一目标遗留的 C27–C37（锁回收代际复核、本地来源守卫、masterId 跟随主 bot 身份、换段补记、A3 成因拆分等，状态 unverified）逐条补证据或复审关闭；它们来自更早的会话，不是本批次的发现。
- [x] M3：先装后首启时插件最长 60 秒绑不到 Chief（第 6 轮修）。真实成因不是「靠巡检收敛」：README 的流程本来就是 Chief 出现后 0.3 秒绑上；问题是「没启动过就装」时 bot/ 目录晚于插件初始化出现，监听装不上只能等 60 秒巡检（实测 57.8 秒）。改成装不上时短间隔重试；health-check 的读数最多等 10 秒、按 Chief 当前会话段比（换段后不再误报）。回归 A2.5 加 10 秒上限并按「先装后首启」的时序跑，旧实现必红。证据 evidence/m3-startup-convergence-2026-12-08/README.md。
- [x] M1：版本文案、下载地址、首启弹窗说明改成 0.4.7（根 README、docs-public/README.md、docs-public/RELEASE-NOTES.md 新增 2026-12-08 一节、安装教程：首启隐私框、第 4 步首屏文案按截图 03a 核对、新增「升级 DS-Bot」一条）。下载地址与 sha256 用 gh api 对过 release 资产；Windows 文档等换包那一轮一起改，根 README 先标明增强包仍按 0.3.8 制作。
- [x] M1：AC-4 最小权限。插件不再给会话设权限；旧版本留下的全权在升级后收回；/orchestrator/api/state 给出成对的实时权限；fresh-boot A5 与变异 1（加回旧代码必红）通过；旧 home 升级实测通过。证据 evidence/m1-permissions-2026-12-08/。
- [x] M1：AC-2 本地消息不回灌 + Chief 首启装饰 → 实际改成了「Chief 会话归 DS-Bot 和用户管，插件只监听」。判定实验（读会话文件里的 system/message 与 request/header）发现：首启的 Chief 系统提示 19.8K 字、51 个工具，都是 DS-Bot 原生的；引擎一重启，插件把 Chief 当成自己的 orchestrator 装饰——系统提示换成 41.9K 字的插件提示（Chief / Main Bot / Bot team 出现 0 次）、tools.restrict 收走 bash / write / edit / web_search / schedule_* 等 16 个、挂上 14 个 orchestrator_*；首条人类消息还会让插件往 Chief 会话投一张 candidate 卡。所以「首启也带上装饰」是错的方向。改动：sessions.ts 的主会话只在「归插件管」（钉了 masterSessionId，或就是插件自建的兜底会话）时才装饰；被监听的 Chief 不换提示、不收工具、不种模型、不改预设、不建会话（ensure 只收回旧版本留下的全权）。policy.ts 的 gate 多一个「被监听的主会话」判断：本地消息只记账（ignore / watchOnly），不评估、不开工单、不投卡，与 eval.mode 无关。独立部署的行为不变（103 条旧单测全过）。新增 tests/b-chief-native.spec.ts 10 条。fresh-boot 新增 A6（会话文件 + 插件库两头查）与 A7（重启后读 Chief 实际用的系统提示和工具清单），A5 同时断言没装饰；DS-Bot 0.4.7 上 exit 0（104 秒）。变异：旧版构建 a6e2ed46 跑同一脚本 → A6 FAIL（投了 1 张卡）、A7 FAIL（重启后被接管），exit 1。旧 home 升级实测：两个曾被接管的 home 装新版、重启后 Chief 回到原生（19.8K 字、51 个工具）；升级前卡住的 explicit 评估在下一次运行超时后并入一条 watchOnly 判定，不再投卡。证据 evidence/m1-chief-native-2026-12-08/。方案顾问意见只收到前半段（输出被截断，原文存在证据目录）：主会话默认 0 个插件工具、0 段插件提示、不做 tools.restrict；「只记账」放来源级开关；断言要用库级计数和等值比较而不是关键词。已采纳前三条的精神（没有加开关，因为在 DS-Bot 里不存在「替 Chief 开工单」的合理默认）；断言用库级计数 + 关键词（等值哈希没做：原生提示里有随团队变化的动态内容）。
- [ ] M2（要用户拍板）：SuperAgent 在 DS-Bot 里的可见价值。**第 28 轮已做选项 A 的最小版**：按 DS-Bot 0.4.7 自己的约定（`dsBot.ui`）加了侧栏「SuperAgent 记账」+ 只读面板（24 小时内记下的条数、最近记下的），界面判据 `scripts/plugin-visibility-check.sh` 通过、fresh-boot 的 A10 守着声明。之前为 0 的原因：0.4.7 的窗口不加载 DSH Web 前端插件，我们给 DSH Web 写的面板整块没被加载过。**还没定的**：B 给 Chief 一小组兜底工具（route / read / reply），默认关、由用户打开；C 两者都要。
- [x] M3：升级或崩溃后，上一进程留下的进行中评估此前要等 120 秒截止时间才重判（第 6 轮修）。评估在内存里，重启后没人会给它结论，所以插件启动时直接重排。实测旧版 a6e2ed46 留下的评估：44 毫秒重判完；去掉这项改动的构建 105.9 秒。同目录证据。
- [x] M3：崩溃恢复这条路径实测清楚并写成判据（第 8 轮）：引擎被 SIGKILL 后启动窗口给失败页（The local engine stopped… Try again）；点 Try again 约 2 秒引擎重新起来（实测 1.9 秒），被打断的委派进「暂停的委派」（reason interrupted_tools），不点 Continue 不续跑；点 Continue 后 worker 接着做完并汇报（16 到 76 秒后结果落盘）；插件的绑定、权限、预设读数全对；`/new-part` 忙时被拒、空闲可用。见 evidence/m3-crash-recovery-2026-12-08/README.md。
- [x] M1（P1）：重跑安装器不更新已经装着的插件文件。pnpm 把 file: 依赖当成已满足、不重新拷贝；现在包文件由安装器整体换入并核对摘要，装好的文件被删改过也会重装，换目录被打断时放回旧目录。fresh-boot 新增 A1.6（旧安装器必红）；pnpm add 途中 Ctrl-C 实测旧包原样。安装器结尾先讲 DSH_LITELLM_API_KEY（走查 N03）。证据 evidence/m1-installer-upgrade-2026-12-08/。
- [x] M1：Windows 包换 0.4.7，并对齐语义。包里是 0.4.7 的官方安装器（sha256 d07bc293…）；install.ps1 重写：配置只并入安装器管的三项（与 Linux 同一个 patch-merge.mjs）、第一次接入时备份、运行中拒绝、插件目录先备好再换入、DS-Bot 没启动过时按 0.4.7 骨架逐字预建 profile（旧脚本写的是 0.3.8 的清单）；新增 uninstall.ps1（只摘安装器的、没改过配置时逐字节还原、-PurgeState / -PurgeKey）；patch-merge.mjs 新增 bundle-add / bundle-remove、标记行措辞改成安装器无关。验证：verify-overlay-linux.sh 在 Linux 上用 pwsh 跑包里的真脚本，pass=81 fail=0（含 DS-Bot 0.4.7 引擎首启激活、撤销后 404）；fresh-boot exit 0（98 秒）；pytest 52、fixtures 通过。证据 evidence/m1-win-package-2026-12-08/。
- [ ] M4：Windows 虚拟机里实测 0.4.7 增强包——setup.bat 一键全流程、注册表找安装目录、DS Bot.exe 以 Node 模式跑合并脚本（Windows 上没有独立的 node.exe）、Windows PowerShell 5.1 下的实际行为（等价测试用的是 7.4.6）、host-port.json 的位置、Chief 选模型开场、卸载还原。
- [x] M1：在 0.4.7 上重做一次实机走查。报告 evidence/product-audit-047-2026-12-08/REPORT.md（发现 N01 到 N12、给 README 用的事实、F01 到 F12 复核）。
- [ ] M2：走查发现逐条处置。N01 群里同时 @ 两个 bot 实际串行（先确认是不是上游可配置的）；N03 已做（安装器结尾先讲 DSH_LITELLM_API_KEY，当前终端没有这个变量时多一行提示）；N04 第 7 轮已做（插件启动时滤掉预设登记处列表里的两个内部预设；界面实测脚本 evidence/m2-ui-footprint-2026-12-08/，旧构建必红）；N05 是上游下拉自身的排版问题（Minimal mode 的说明文字也挤），与插件无关；N06 Chief 建 bot 要 85 秒；N11 第 7 轮已做（只数监听选中端口的进程）；N10 描述已改，「没有版本号」是上游列表的样式，所有插件都不显示；N12 Models 页扫的是真实机器的 PATH。
- [ ] M1：上游在 2026-12-08 发布了 DS-Bot 0.4.8（v0.4.8，19:19Z；更新框文案：统一的模型与本地 CLI Agent 切换器、配额探测）。按「用户可见收益对比升级成本」决定跟不跟；换基座单独一轮、可回退。换之前 0.4.7 每次启动都会弹更新框（演示脚本和走查脚本先点 Not now）。第 21 轮补：上游 2026-12-09 03:15Z 又发了 0.4.9（0.4.8 的紧急修复：去掉重启后挡住聊天区的暂停卡片，重启后给 Bot 发消息会自动恢复）。预评（只读，`evidence/m8-upstream-049-2026-12-09/`）：内嵌的 DSH 与全部 dsh-* 包和 0.4.7 相同；安装器门槛对 0.4.9 生效（退出码 2）；带 `--allow-unverified` 的首启回归在 0.4.9 上 `RESULT: PASS`。升不升要你定；升了之后崩溃恢复判据 C3 的口径要重写（暂停卡片没了）。第 25 轮评估了 0.4.9（只读，`evidence/m11-upstream-049-eval-2026-12-09/`）：首启回归 PASS；崩溃恢复一遍 PASS（自己续跑）、一遍 FAIL（暂停的委派界面上没有卡片，Chief 也不能原地续做，K-051）；主路径判据两次停在建成员（K-052：0.4.9 改完资料不再当场显示「Profile updated」）。**不建议现在升**，等用户定。第 25 轮评估了 0.4.9（只读，`evidence/m11-upstream-049-eval-2026-12-09/`）：首启回归 PASS；崩溃恢复一遍 PASS（自己续跑）、一遍 FAIL（暂停的委派界面上没有卡片，Chief 也不能原地续做，K-051）；主路径判据两次停在建成员（K-052：0.4.9 改完资料不再当场显示「Profile updated」）。**不建议现在升**，等用户定。
- [ ] M3：`fresh-boot.sh` 的 A4-worker 偶发 FAIL（2026-12-08 约 12 次里 1 次：marker 文件在，但会话记录里认不出是谁写的）。查清是判据漏认某种写入方式，还是时序；查清之前回归里看到 A4-worker FAIL 先重跑一次留现场。 **第 13、14 轮进展：没复现（0.4.7 上连跑 12 次全过，worker 每次都用 `write` 写）；回归加了现场保留和逐会话诊断（K-037），再出现时能直接定位；K-019 降为低频、未复现，不关闭。证据 evidence/m3-a4-flake-2026-12-08/。**
- [x] M3：图形界面里的 Paused delegation 卡片就是上面这条路径的正常结果（设计如此，记为 K-029）；恢复两步（Try again → Continue）写进安装器 README 第 7 步。
- [x] M3（AC-5 四种故障）：网关停、key 错、断网在 0.4.7 图形界面上实测并做成可重放判据（`evidence/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh`，断网用 `F3=1` 打开；最终一次 13 项通过）；基座版本不符实测一次（0.4.7 装好的目录用 0.3.8 引擎起，健康检查全绿）。新增 `scripts/model-check.sh` 一条命令分清原因，教程第 8 步。第 9 轮。
- [x] M3（AC-5 其余）：无界面引擎上连跑 20 个主路径单元（中间 1 次正常退出、2 次崩溃、3 次轮转）全部通过；正常退出后 worker 自己续跑、不要人点，崩溃后出暂停的委派要点 Continue；两种都是从头重做。判据 `evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh`，最终一次 632 秒。顺带记下 K-033（重做一遍）、K-034（/new-part 刚空下来会被拒，等 10 秒）。
- [x] M1：安装器的版本门槛（K-032，第 11 轮）。动手之前先读 DS-Bot 的版本；不在验证过的清单（`verified-versions.txt`：0.3.8、0.4.7）里就拒绝、什么都不动，放行开关 `--allow-unverified` / `-AllowUnverified`；「装的时候是哪个版本」记进 profile 的 `.hivebot-install.json`；health-check 第一行 `[0/5 版本]` 发现运行中的版本和它不一样就提醒；Windows 包同一套语义（W6b、W6c）。端到端判据 12 步全过（含 0.3.8 引擎跑 0.4.7 目录的真跨版本对照、旧安装器不打招呼照装的对照）。证据 evidence/m1-version-gate-2026-12-08/。
- [x] M3：AC-6 卸载逐字节还原——判据建好并跑通（第 16 轮）。安装器管的位置（`profiles/ds-bot`）A = B；查出并修掉 `package.json` 差一个空对象（pnpm remove 删掉空的 `dependencies` 键，K-041：第一次接入时备份原件、撤销时放回）。保留意见：撤销后 `.ds-bot` 里仍留着插件自建会话的文件（K-040，未修，不阻塞）。证据 evidence/m6-uninstall-restore-2026-12-09/。第 17 轮：K-040 修掉——插件不再在 Chief 出现前自建兜底会话，撤销后整个 `.ds-bot` 与接入前逐字节相同（12 = 12），保留意见解除；`fresh-boot.sh` 加 A9。
- [ ] M2：AC-1 干净安装——安装段（第 18 轮）和主路径段（第 19 轮：建成员 → 建群 → 提及 Chief 派活 → 拿到结果，判据 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh`，三次 PASS，启动到拿到结果 68 秒两遍、141 秒一遍；教程加了第 5b 节「界面怎么走」）都照文档走通了。安装加主路径加下载约 6 分半到 7 分半。第 33 轮：**没见过这个项目的子代理只照文档走了一遍**（`evidence/m19-newcomer-walk-2026-12-10/`）：从开始做算起（clone 和下载都在内）装好 10 分 43 秒、健康检查 14 分 20 秒、主路径 17 分 42 秒，没卡死；它提的 10 个卡点（11 条建议）都处理了（编号的统一记成 K-061）。另一个「新人」在改过的文档上又走了一遍（第 34 轮）：从开始做算起 14 分 49 秒装好并验证、26 分 08 秒拿到结果，它提的 10 条文档意见都改了（证据 m20）。还差：真新装的系统和带托盘的真实桌面；**真人**照文档走（现在只有子代理走过两次）；不在验收清单上的判据（20 单元、卸载还原）第 35 轮已有非执行者复跑一遍（都通过；修判据之后的重跑是作者做的；AC-10；整遍清单第 29 轮由验收子代理从头复跑过两遍）。K-043（Linux 没有发行包、clone 0.5 GB）要你拍板
- [x] AC-8 演示（第 20 轮）。`scripts/demo/demo-run.sh` 在全新 home 上连跑 3 遍：RESULT: PASS × 3 on DS-Bot 0.4.7（repo 62ac381），退出码 0，每遍 132 到 147 秒。三处保留意见见 ACCEPTANCE §2（没有独立复跑；自动版在 Xvfb 里跑，真桌面上的人工演练没做；仓库只 clone 一次，「首次安装含构建」只走了第 1 遍）。人工版怎么点、怎么说写在 `docs/product/DEMO-SCRIPT.md`。
- [x] AC-10（第 35 轮）：不在验收清单上的三个判据，由验收子代理在 `f6c84a93` 上从头复跑一遍（`evidence/m21-independent-rerun-2026-12-10/`）：连续 20 个主路径单元通过、卸载逐字节还原通过、演示 3 遍里 1 遍不过（那一遍 Chief 没有出声——回的是一句界面不显示的静默话「[PASS]」；当时的判据要求收尾带文件名，K-064）。顺带查出并修了判据脚本自己的毛病（`engine_pids` 在 0.4.7 上一直是空的、FAIL 计数少算、soak 的健康检查读错 home、clone 地址写死）；新记 K-067（暖场的时限在模型慢时会误报）、K-068（建群后读群名只读一次）。**作者修判据之后的重跑没有过**：演示 3 遍里 2 遍、20 单元两遍都停在暖场（K-067、K-068，都未修）——**这一轮的 PR 没有合并**。 还差：入库的验收清单（第 32 轮以后）、版本门槛、在设置里粘 key 那条路、插件可见性没有非执行者复跑。
- [x] K-067、K-068（第 36 轮）：查清是判据自己的两处竞态，不是环境差异；修掉之后重跑通过（`evidence/m22-criteria-race-fix-2026-12-10/`）：20 单元 20/20，612.2 秒，引擎启动 4 次、会话段轮转 3 次；暖场 17.2 秒回了 PONG；正常单元的结果文件 6.0 到 18.0 秒落盘、中位数 8.0 秒；单元总耗时 8.2 到 28.4 秒、中位数 14.3 秒（脚本自己印的「耗时中位数 12.3 秒」是按时间顺序取的中间一个，它的中位数不排序，K-069；这几个数是只读审查者用 `soak.json` 复算的）；正常退出后 worker 自己续跑，56.6 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（60.1 秒、52.0 秒文件落盘）；演示 3 遍 3 遍全过（189.5、157.5、155.5 秒，从开始到结束 516.8 秒）。重跑仍是作者做的；这一版（第 35、36 轮）经过只读审查一次（`m22-criteria-race-fix-2026-12-10/reviews/`），必改两条都是文字，已改；审查指出的残留记成 K-069 到 K-072。
- [x] K-069 到 K-073、K-074（第 37 轮）：判据脚本里只读审查留下的五处残留改完，又修一处收尾（PR #68）。20 单元重跑（作者，`9a737779`）：20/20，634.0 秒，引擎启动 4 次、会话段轮转 3 次；暖场 6.0 秒回了 PONG；正常单元的结果文件 5.0 到 34.0 秒落盘、中位数 7.0 秒；单元总耗时 6.2 到 40.3 秒、中位数 11.3 秒（现在是真中位数；前一半 14.8 秒、后一半 8.3 秒）；三次中断都在 worker 开工之后（3.0、9.7、7.2 秒）；正常退出后自动续跑，50.6 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（59.0 秒、65.1 秒文件落盘）。演示 3 遍全过（156.9、151.1、176.6 秒，从开始到结束 498.9 秒）。入库的验收清单在 `5127bdde` 上 14 步全部和期望一致；第 07 步那一处又改了（`61844b06`）之后单独重跑 3 遍全 OK。不同的变异 132 项全红（按被测提交分批重跑；同一个变异换个提交重跑只算一项，入库的 KILLED 共 388 行）。全量 393 passed, 4 subtests passed in 210.45s（`22ec65fa`，复核返修之后；到这里那一步是 385 passed, 4 subtests passed in 207.51s (0:03:27)，`61844b06`）。证据 `evidence/m24-criteria-residue-2026-12-11/`。重跑都是作者做的；合并前请了只读审查（结论见 `m24-criteria-residue-2026-12-11/reviews/`）。
- [x] K-075（第 37 轮记，第 38 轮修，PR #70，`3daccf77`）：合并前跑的验收清单里，第 11 步（干净安装实走）和第 12 步（演示）克隆的是公开仓库当时的主干，不是被测提交。改法：走查脚本加 `AC1_CLONE_URL`（默认还是教程写的公开地址），清单默认把被测的检出传给这两步（`ACCEPT_CLONE_URL` 可改成别的地址），汇总写明 clone 的来源（本机的路径、带令牌的地址不写）。结果（作者，`d22d100f`）：整遍清单 14 步一致，第 11、12 步克隆到的提交就是 `d22d100f`；这一遍 clone 的是本机的检出（1.7 到 1.9 秒），不是新人从 GitHub 克隆的用时。合并之后从 main（`6ba1f245`）的干净检出跑的那一遍（`m25-post-merge-regression-2026-12-11`）这两步克隆到的就是合并提交。证据 `work/p10-product-polish/evidence/m26-clone-source-2026-12-11/`。 同轮只读审查之后返修（`bbcce844` 起）：演示脚本的 D1 那一行原来原样写 clone 的地址（清单把被测的检出交给它之后，第 12 步的输出里就是本机的路径）；「输出里怎么称呼 clone 的地址」收成 `scripts/lib/clone-source.sh` 一份，三份脚本都从它取；地址后面带着 ? 或 # 的也不写；clone 失败而地址不进输出时不收 git 的报错；清单结尾自己核对第 11、12 步克隆到的提交，对不上多算一步不一致。返修之后（作者，`fa85326b`）整遍清单 和期望一致的步骤 14、不一致的步骤 0，清单自己核对的两步克隆到的提交就是 `fa85326b`，输出里没有被测检出的路径；老批里写法变了的 17 项变异按新写法重做进了新批（`work/p10-product-polish/evidence/m26-clone-source-2026-12-11`「返修」）。只读复核之后（`b9abbf4e`）又补了核对的两处和 scp 写法的地址说法；整遍清单第四遍 13 步一致、1 步不一致（第 5 步，是 K-081），改判据之后第五遍（`c246752e`）和期望一致的步骤 14、不一致的步骤 0（同页 rerun-accept-4/、rerun-accept-5/）。
- [x] K-078（第 37 轮只读审查之后记，第 38 轮修，PR #70，`3daccf77`）：`soak-20.sh` 收尾打印的引擎个数是全机器口径（本机当前用户的所有引擎，不是这一遍起的）。只是读数，不在 PASS 条件里。改法：`engine_pids` 可以带一个 home，只数 `DSH_HOME` 指向它的引擎；收之前、收之后各数一次，收之前数不到就打一行「注意」。结果（作者，`d22d100f`）：20 单元 20/20，621.4 秒，那一行是「收之前数到 1 个」、收后 0。清单里别的全机器口径的读数没动。证据同上一条。 返修（`bbcce844`）：收之前没数到时，RESULT 行后面也带上那句话；重跑 20/20，那一行是「launcher=2605075 alive=no state.lock=已清 engines=0（应为 no 已清 0；收之前数到 1 个，应不少于 1）」，RESULT 行后面没有带话（`work/p10-product-polish/evidence/m26-clone-source-2026-12-11`/rerun-soak-2/）。
- [x] K-079（第 38 轮返修时记，第 39 轮实测清楚、关掉，没改脚本）：判据脚本 clone 成功时 git 的输出原样收；远程地址（带令牌、带查询串）clone 成功时 git 会不会回显地址，没有实测。实测过的：本地检出、`file://` 不会；失败的两种（本地路径、查询串里的令牌）地址不进输出时不收 git 的报错。归我们。第 39 轮实测（作者；本机起 smart HTTP/HTTPS 服务器做 13 种，真 GitHub 上再对 3 种；`work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/`k079/）：clone 成功时 git 不回显地址里的令牌（输出里令牌 0 行）；失败时 git 自己去掉用户名和令牌，查询串和片段原样打印——判据脚本现在的处理（地址本身带着用户名、令牌、查询串或片段而 clone 失败时不收 git 的报错）是对的；地址本身不带令牌、令牌从别处来的情形里，现在没有防护的只有服务器重定向那一种，记成 K-085。没测的（四处写成一样的：这里、work/LOG.md、m28 的 README、KNOWN-ISSUES 的 K-079 行）：SSH 的地址；真 HTTPS 上认查询串令牌的网关；git 2.43.0 以外的版本；submodule；另有想到但没测、记在 K-085 的四种（服务器把不带令牌的地址重定向到带令牌的地址之后失败、令牌只在用户名位、用户级 gitconfig 的 insteadOf 改写、GIT_TRACE 一类环境变量开着）。
- [x] K-080（第 38 轮返修之后重跑清单时记、同轮修，PR #70，`fa85326b`）：开场判据 A3 把 Chief 回答里的「Chief of Staff」当成迟到的开场（开场写的是「首席管家」），入库的验收清单第 8 步假 FAIL。改成 Chief 先于人开过场就不算迟到；人先说话、开场迟到的仍然算不过。测试多 3 条（先红后绿），对着那一遍会话文件重判是 PASS，变异 4 项都变红；修掉之后整遍清单 和期望一致的步骤 14、不一致的步骤 0（`work/p10-product-polish/evidence/m26-clone-source-2026-12-11`/rerun-accept-2/）。复核指出角上的顺序比原来松，是有意的，拿一条测试钉住（`b9abbf4e`）。
- [x] K-081（第 38 轮只读复核之后、第 4 遍清单第 5 步不过时记，归 DS-Bot 的行为，没修；判据当天改掉，PR #70，`c246752e`）：worker 用 ask_user 提的问没人回答、应用又在它干活中途被关掉，这件委派一直停在 waiting，下一次启动不续跑，Chief 手动 New part 被拒（提示语是「等当前这一轮结束」）。第 2 步的判据以前在标记文件出现后就停引擎，会留下这个状态；现在等 W1 做完再停（A4.1），探针 newpart-idle 超时带最后一次返回；测试多 11 条（442）。诊断材料在 `work/p10-product-polish/evidence/m26-clone-source-2026-12-11/k081-diag/`；改判据之后第五遍清单 14 步一致（`work/p10-product-polish/evidence/m26-clone-source-2026-12-11`/rerun-accept-5/）。 第二次复核之后又改了出错时的两处说明并补 5 条测试（`27e718e3`，pytest 行 447），第六遍清单 13 步一致、第 7 步不过（K-082），修了之后第七遍在最终提交 a92f74d1 上 14 步一致（m26 的 rerun-accept-6/、rerun-accept-7/）。「带着没回答的提问时不续跑」这一句是推断（复核第 3 条补正）。
- [x] K-082（第 38 轮第六遍清单第 7 步不过时记、当场修，PR #70，`a92f74d1`）：验收清单第 7 步（界面三处核对）打开设置窗 Team 页的那一下用探针的「按文字点」，比不上整段文字时退到「包含」；成员 Bot 的名字里带着「Team」（那一遍 Chief 起的是 TeamTools）时点到的是侧栏里它的会话行，第 3 项误报不过。前面几遍成员叫 TEAM_TOOLS、Worker、Ops，没露出来。改成按「第一行正好是 Team」找左栏那一项的坐标再点，没切过去就再点（最多三次）；新测试 scripts/tests/ui_footprint_goto_team_test.py 3 条，先红后绿；同一个 home 上重跑 3 遍都过；最终提交上第七遍 14 步一致。 第三次复核第 6 条（`a592d613`）：同名的钮取页面顺序里最后一个，测试 3 → 8 条（钉住成功的条件、点的坐标、等的次数）；最终提交上第九遍 14 步一致（第八遍第 2 步不过，是 K-019 那一类偶发）。
- [x] K-083（第 38 轮第四次复核之后记，没修；第 43 轮修完）：验收清单第 7 步的 goto_team 里测试没钉住的两处（找钮时不看可见、找标题只看 h1）钉住；假探针的计数文件改放临时目录；设置窗重新开在 Team 页上且成员正好叫 Team 的那一种在第 43 轮真界面上实走到了——点错页（取到的是 Overview 上那个 Bot 的卡片），改成只到设置窗左栏里找、只认左栏的当前页（PR #77，`faa6dbdf`、`ae0bedae`；证据 `work/p10-product-polish/evidence/m34-k083-2026-12-12/`）。见 `docs/product/KNOWN-ISSUES.md`。
- [x] K-084（第 38 轮第六次复核之后记，没修；第 40 轮钉住，见下面那一条）：文档守卫新加的范围测试只钉住「PLAN 和更新说明在名单里」，没钉住「它们真的被查」——让真正查表的那条测试跳过 docs/product 以外的文档，或让 problems() 对这两个文件不读表，13 条照样全过。以后要钉：在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来。见 `docs/product/KNOWN-ISSUES.md`。
- [x] 合并 PR #70 之后，用公开仓库的地址把入库的验收清单另跑一遍（`ACCEPT_CLONE_URL` 指向公开仓库，第 11、12 步从公开仓库克隆；合并后回测的证据页 m27）。归我们。第一条只读审查者的笔记里提过（reviews/review-1-notes.md），复核第 8 条指出这里没有对应的未勾项。 第 38 轮的日志 PR 里做完：合并提交 5b536066 上 14 步一致、0 步不一致，克隆到的就是合并提交（`work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11`）。
- [x] 第 38 轮的日志 PR（PR #71，合并提交 `1f3f874c`）：日志提交请只读审查看了六次。第七次（`af556adb`）通过，必改 0 条、不阻塞 2 条；之后换人：第八次、第九次（同一位，`1fc01747`、`d70740c8`）、第十次（`69bdfc30`）、第十一次（`53a39d86`）都不通过，必改 1、3、2、1 条，都是日志提交自己漏写、放错、没改到的内容和说过头的话，各在下一个提交里处置、由下一次复核确认；第十二次（`9cc786c8`，只看第十一次那 3 条的处置）通过，必改 0 条、不阻塞 2 条（这两条在第 39 轮第一笔里处置，没有再请复核）。各次的结论、任务书和范围在 `work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/reviews/`（recheck-7 到 recheck-12）。PR #71 合并的就是第十二次审的那个提交。合并后主工作区重跑全量 457 passed、model_check 15/0（`work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/`）；入库的验收清单、20 单元没有重跑（代码没动）；演示 3 遍留到第 39 轮重跑（见下一条）。归我们。
- [x] 第 39 轮：(a) 演示 3 遍在合并后的主线 `1f3f874c` 的干净检出上重跑——两个 3 遍（默认的公开仓库 clone：三遍 162.7、147.1、132.9 秒；DEMO_CLONE_URL 指向被测检出：三遍 169.1、159.6、129.0 秒）都是 PASS × 3、退出码 0；(b) K-079 实测清楚，关掉。证据 `work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/`。归我们。
- [x] 第 39 轮的收尾：PR #72 请只读复核三次（第一次必改 2 条、不阻塞 7 条；第二次必改 3 条、不阻塞 5 条；第三次阻塞 2 条、不阻塞 6 条），各在下一笔里处置；第五笔的复查通过（阻塞 0 条、不阻塞 2 条）。PR #72 合并（合并提交 `ed3b560e`，五个提交）。合并后的回测在合并提交的干净检出上：全量 459 passed, 7 subtests passed in 214.76s (0:03:34)、`model_check` pass=15 fail=0、三个文档守卫 36 passed（`work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/`）；入库的验收清单、20 单元没有重跑（代码没动）。归我们。
- [ ] 主工作区快进到最新的合并提交（主线现在是 `1add7b5c`，PR #82 的合并提交；这一行原先写死某一个 PR 的合并提交，每合并一次就过时，第 46 轮改成「最新的」；写这一行的时候另一个会话的暂存区里还有 10 个文件，ff-main.py 按规矩停着，不动它们）。归我们。
- [x] K-083 已修（PR #77 的第二个、第三个提交 `faa6dbdf`、`ae0bedae`；证据 m34；合并前的只读审查（review-r43a，在 `a695af73` 上）通过，阻塞 0 条、不阻塞 7 条，处置在第五个提交；复查（review43-2，在 `a8f2b8ca` 上）通过，6 条不阻塞的处置在第六个提交；合并后的回测见 m35：478 passed, 11 subtests passed，验收清单 14 步一致）。归我们。
- [x] K-085（第 38 轮记，第 40 轮修掉，PR #74）：clone 失败时，git 的报错先过 `scripts/lib/clone-source.sh` 新加的 `clone_stderr_safe`——报错里同一串非空白字符里 :// 后面有 @、? 或 # 的不收，改收一句；地址本来可以写的那一支也要问。走查和演示两份脚本都接上，ac1-lib.sh 取库时三个函数都要认。先红后绿（`work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/tdd/`：red-20 9 failed——红的是 6 条新测试加 1 条改过的旧测试；green-21 39 passed）；用的报错是 K-079 留下的原样输出（近亲），原地址不带令牌、服务器重定向过去的那一种只读审查者用真 git 补造过。收不住的几种见 KNOWN-ISSUES 的 K-085 留档。
- [x] K-086（第 44 轮记，第 45 轮修掉，PR #80）：文档守卫多一条——证据页的入库脚本（patches/mk*.py）里写到的 /tmp 目录，README 的「复现」一节必须写到——落成的守卫只查写没写到，脚本对原件有回退（原件不在就只用树里入库的那一份）的页也要写（复查 review46-2 的 C5）。先红后绿；m35、m36 的入库脚本两处已经各改各的，两页的核对脚本（ext-test.py）到 PR #79 的第三个提交才不再读 /tmp 的原件（复查 review45-2 的 M1）。第 45 轮落成 `scripts/tests/evidence_readme_sources_test.py`（先红后绿）：能补的六页 m20、m29、m30、m32、m33、m34 的「复现」补齐；m23 到 m28 6 页的原件已清掉、生成脚本重不出来，缺的 47 处记在测试的 `KNOWN_GAPS` 表里（表和树逐项一样才过）；第二个提交按只读审查（review46-1 的 B1）把范围放宽——「复现」里点到的脚本也查（第三个提交补上只写文件名的写法，复查 review46-2 的 C7），表里六页 53 处。证据 m37。归我们。
- [x] K-084（第 38 轮记，第 40 轮钉住，PR #74）：文档守卫多一条——读 PLAN 和更新说明的时候各塞一张坏表，查一遍必须报出来，并钉住真正查表的那一条用的就是这一份范围；只读审查之后改成直接调那一条测试（它被 skip 也判不过）；四种变异都红（`work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/tdd/mut-21.txt`）。
- [x] 第 39 轮日志提交的收尾：第二个提交（3f4d5fab）的复查通过（阻塞 0 条、不阻塞 1 条）；PR #73 合并（合并提交 `c9c39f0e`）。
- [x] 第 40 轮的收尾：在 9cb10cef 的干净检出上全量 469 passed、model_check 15/0、入库的验收清单 14 步一致（证据 m30）；只读审查（review-r40a，在 9cb10cef 上）不通过，阻塞 4 条、不阻塞 6 条，第二个提交处置；第二个提交（`bf8fbe82`）的复查不通过，阻塞 2 条、不阻塞 4 条，第三个提交处置（ACCEPTANCE 那一行里第 40 轮的两条挪到 ed3b560e 那句后面、补上「证据」；连带改掉这里和更新说明里「都在第二个提交里改掉」）；bf8fbe82 的干净检出上全量 470 passed、model_check 15/0，文档脚本从 c9c39f0e 挨着重放逐字节相同；第三个提交的复查（review-r40a，在 1bcc33eb 上）不通过，阻塞 1 条、不阻塞 2 条，第四个提交处置；第四个提交的复查（在 8420f345 上）不通过，阻塞 1 条（入 m30 的 reviews/ 时盖掉了第 39 轮那份复查结论）、不阻塞 1 条，第五个提交处置（取回、改名、入库的脚本加两道自查）；第五个提交的复查通过（review-r40a，在 23f98d44 上：阻塞 0 条、不阻塞 1 条）；PR #74 合并（51523a64），合并后在它的干净检出上全量 470 passed, 11 subtests passed、model_check 15/0、入库的核对脚本 PASS（证据 m31）。
- [x] 第 41 轮：PR #74 的合并记录、合并后的回测和第 40 轮验收清单留下的 20 张界面截图入库（证据 m31）；m30 的 docs-r40f.py 的用法行改正；只读审查通过（0 条阻塞、6 条不阻塞），第一次复查不阻塞通过（4 条不阻塞），第二次复查不阻塞通过（2 条不阻塞：PR 正文的排法已改正，入库脚本里一行注释在第 42 轮第一笔改正）；PR #75 合并提交 f00298eb，合并后回测全量 470 passed、model_check 15/0、文档守卫 37 passed、入库的核对脚本 PASS（证据 m32）。
- [x] 运行目录归档（第 41 轮收尾打了第一份）：入库的文档脚本重放时要读的原件只在 /tmp/r39-run、/tmp/r41-run 下，机器重启就没了。第 41 轮起每轮收尾打包一份到 ~/bot-run-archive/（第一份在 2026-12-12-pr75/：r39-run.tar.gz 56M、r41-run.tar.gz 88K，带 SHA256SUMS 和 HEAD.txt）。
- [ ] 运行目录要不要常驻家目录（现在每轮收尾打包一次；重放旧提交的核对脚本要从包里取）：下一轮定。归我们。
- [x] 第 42 轮：PR #75 的合并记录、合并后的回测（证据 m32）；m31 的 build-41.sh 一行注释改正（d4dee199）；只读审查（review-r42a，在 0f8bbc7d 上）不阻塞通过，阻塞 0 条、不阻塞 5 条，第三个、第四个提交处置；入库的验收清单在 f00298eb 上重跑一遍：14 步一致、0 步不一致（08:21–08:44；第 1 步全量 470 passed），这一遍的 20 张界面截图入 m32；复查（review-r42b，在 2c286ca7 上）不阻塞通过，阻塞 0 条、不阻塞 6 条，第七个提交处置；第二次复查（review-r42b，在 aaaacc1e 上）通过，阻塞 0 条、不阻塞 5 条，第八个提交处置；第三次复查（在 a9c0ee39 上）通过，阻塞 0 条、不阻塞 3 条，记在第 43 轮；已合并：PR #76，合并提交 80aeb909，树和 a9c0ee39 的相同。
- [x] 第 43 轮（收尾）：PR #76 的合并记录、合并后的回测（证据 m33）；第三次复查 3 条不阻塞的处置；20 单元在合并提交上重跑；K-083 修完（PR #77 的第二个、第三个提交 `faa6dbdf`、`ae0bedae`；证据 m34）；只读审查（review-r43a，在 `a695af73` 上）通过，7 条不阻塞的处置（第五个提交）；复查通过，6 条不阻塞的处置（第六个提交）；PR #77 合并（`4eedec91`），合并后的回测和入库的验收清单整遍重跑通过（证据 m35）。PR #78 的只读审查（review44-1，在 `e7bf9ef2` 上）通过，阻塞 0 条、不阻塞 5 条，处置在第二个提交（m35 重出）。复查（review44-2，在 `b21575cf` 上）通过，阻塞 0 条、不阻塞 3 条，处置在第三个提交。归我们。
- [x] 第 44 轮：PR #78 的合并记录、合并后的回测（证据 m36）；只读审查（review45-1，在 `6db1ddb7` 上）通过，7 条不阻塞的处置在第二个提交；复查（review45-2，在 `038728a7` 上）通过，7 条不阻塞的处置在第三个提交。PR #79 已合并（合并提交 `f86ad56a`），合并后的回测通过（第 45 轮记进 m37）。归我们。
- [x] 第 45 轮：PR #79 的合并记录和合并后的回测、K-086 落成文档守卫（证据 m37）；阶段收尾——只读审查整段分支（review46-1：通过，九条不阻塞都已处置）、manager（任务 D）写阶段报告并更新 `work/HANDOFF.md`（第二个、第三个提交里；证据 m37）。PR #80 已合并（合并提交 `7ef6e23e`），合并后的回测通过（证据 m38，收尾这一笔 PR #81 记进文档）。第 46 轮（PR #82、PR #83）：PR #81 的合并记录和合并后的回测（证据 m39）、PR #82 的合并记录和合并后的回测（证据 m40），都只动证据和文档；第一个提交请了只读审查（review48-1：通过，七条不阻塞都在第二个提交里处置）。归我们。
- [x] K-076、K-077（第 37 轮只读审查指出，当天修了，`3a851ca0`）：界面核对的 R3 把「没等到」说成「页面出错」、等菜单只给 3 秒；20 单元判据在「没做成那一步」之后不起引擎、轮转前等 Chief 的结果没人接。复核之后：K-076 在调用处改完（`3a851ca0` 只改了库函数，1 仍被说成「页面出错」），并给调用处三处读、「先清后起」的顺序补了行为测试（`22ec65fa`）
- [ ] M2（要你拍板）：断网时多久判超时（K-031）。上游默认 5 分钟；可以把我们模型路由的 `streamIdleTimeoutMs` 调到 2 到 3 分钟，代价是慢加载或长静默的回答会被打断重发。默认不动。

## 附录 A：goal objective 全文（2026-12-08 第 2 版）

> 把 Hivebot（第三方开源基座 DS-Bot + 自研 SuperAgent 插件 + 安装器）当作一个完整项目，分轮打磨到用户说的「好用、稳、拿得出手」，并按软件工程标准交齐文档。用户原话（2026-12-08）：
> - 「问题就是围绕我们好用、稳、拿得出手的目标去打磨……估计是一个非常需要长时间打磨的。我们会考虑安装到Windows做适配。主要一整个完整的项目……现在是直接复用……模板都按照软件工程学的角度去处理即可。」
> - 同日追加：「先在Linux上面跑通过吧. 然后剩下的就以一个产品级别的去交付即可. ……可以把整个基座全部更新一下, 包括DS Bot和DSH SuperAgent等等一系列的行为.」
> - 同日更早：「打磨到一个产品的级别……我们会作为一个合理的产品直接去呈现就更好了。」
>
> 顺序：先把 Linux 上的「好用、稳」做到达标，再做其余（Windows、演示）；文档与演示材料可随 Linux 阶段并行起草。
>
> 完成标准（每条都要有可复核的证据，放在 work/p10-product-polish/ 下；DS-Bot 版本、内嵌 DSH 版本、模型网关、操作系统、机器型号这几项基线写死在 PLAN 里，换基线要单独留证）：
> 1. 好用：没用过这个项目的人，只照 README，在一台干净的 Linux x64 机器和一台 Windows 机器上各 30 分钟内装好（DS-Bot 安装包由使用者自己从上游获取），不需要我们在旁边；再独立走完主路径：启动 → 模型就绪 → Chief 开场 → 建 bot → 群聊派活 → 拿到结果。主路径上没有回灌卡片、重复消息、误导性报错，不需要手改配置文件；我们插件做的事在界面上看得见，观感与 DS-Bot 原生界面一致。
> 2. 稳：主路径有可重放的自动回归，每次合并都跑且通过；Linux 与 Windows 各有一份干净环境安装实走的证据；重启、引擎崩溃后能自动恢复；连续 20 轮主路径不卡死、不丢状态；默认最小权限、审批保留，不把 Chief 会话放宽成 danger-full-access；网关停、key 错、断网、基座版本不符四种故障各有可复现的界面反馈和恢复办法；安装、升级失败可安全重试，卸载后回到接入前的状态。
> 3. 拿得出手：计时版演示脚本、演示数据、回滚步骤齐备，照脚本连续跑 3 遍不需要人工干预；文档齐全且版本号一致：规格说明（含验收标准）、已知缺陷清单、测试与验收记录、演示脚本、AI 幻觉日志、更新说明；README、验收表、演示口径逐项标明来源——Chief、TEAM_TOOLS、界面主体是 DS-Bot 的，插件、安装器、Windows 包、健康检查是我们的。
>
> 范围与纪律：整个基座更新到上游当时的最新稳定版——DS Bot、它内嵌的 DSH、SuperAgent 的依赖与随之而来的一系列行为一起更新，更新后的版本作为新基线写进 PLAN，之后按「用户可见收益对比升级成本」跟进上游；换基座单独一轮、可回退，冻结期不做。实现以复用为先，不重做基座已有的功能；Windows 与 Linux 用同一套安装、合并、卸载、回滚语义；对外分发任何基座文件前先核实其许可证；全程用 PR 留下变更和审查记录；每轮收尾留下可复现证据（健康读数、空 home 回归结果、截图）并记进 work/LOG.md。行为有歧义时先按原版或上游查证再定；只有需求与范围、品味偏好、不可逆操作才问用户。

## 附录 B：方案顾问意见（2026-12-08，原文 evidence/advisor-plan-review-2026-12-08.json）

- 采纳：M1 不压成一轮，三项与 dsh 版本强耦合的修复并入 M1 出口门；验收项全部落成可执行断言（含负向用例）；界面判据用 DOM 加文本断言；证据带基线四元组；轮首轮尾纪律与停线条件；Windows 预研提前到 M2 末尾；关键验收项由非执行者复跑；演示里的人工步骤（更新框）要消除。
- 改写后采纳：「镜像预置 node / pnpm / FUSE 视为不合格」改写为「实测机是原装系统加 git，不预装我们自己的东西」（AppImage 解包运行本就不需要 FUSE）。
- 暂不定稿：界面三个锚点，等 M2 查清客户端插槽在 DS-Bot 里能不能用再定。
- [x] M3：Bot 在等后台任务时界面上像不像卡住（第 12 轮复核，第 10 轮顺带发现）。不像卡住：worker 等后台任务时侧栏那一行写「On it…」，它的会话页有带计时的状态行和停止键；Chief 派完活自己的页面是空闲的样子，留有委派标记和说明；活干完侧栏换回原样。状态接口的 `activity` 两种读数都见过（图形界面里是 working、无界面引擎上是空闲），不能当判据（记为 K-036）。判据 `evidence/m2-idle-look-2026-12-08/scripts/idle-look-check.sh` 在 0.4.7 图形界面上三次通过，留证 run14 带等待中的截图。判据脚本前 11 次运行都因为自己的毛病没成，原因记在该目录 README 里。
- [x] M5：演示脚本里不要在 worker 干活途中退出应用（K-033：恢复后从头重做）。第 20 轮：自动版等结果落盘、群安静之后才退出（主路径判据的 settle 一步），撤销和再次启动都在那之后；人工版在 DEMO-SCRIPT 第 4 节 S6 写成「别做的事」。
- [x] K-046（第 21 轮）：判据脚本前提不成立时可能退出码 0。独立调查（只读源码）指出 4 处，实测确认 2 处（`main-path-walk.sh` 缺 key、多一个参数）；新增共用判定库 `scripts/lib/verdict.sh`，三份判据脚本已接入，负向矩阵前后对照留证（`evidence/m7-verdict-2026-12-09/`）。`version-gate-check.sh` 带着空路径继续跑的问题先加了守卫。没有独立审查。
- [x] K-046（第 26 轮，再修一份）：故障注入判据接到判定库——`scripts/fault-injection.sh`，参数 / 工具 / key 逐项校验，空的隔离 home 也能跑（桌面壳自己首启 → 装插件 → 选模型），带断网整遍 13 项通过；`work/p10-product-polish/evidence/m12-fault-injection-verdict-2026-12-09/`。
- [ ] K-046 余下：把另外六份判据脚本（`idle-look`、`uninstall-restore`、`version-gate`、`ac1-walk`、20 单元、`a4-flake-hunt`）和 `fresh-boot.sh` 接入判定库（要你拍板）。
- [x] K-049（第 27 轮）：`scripts/stored-key-walk.sh` 从全新的 home 走通「在 DS-Bot 设置里粘 key」这条路；只在 0.4.7 上跑过，0.4.9 上没走。
- [x] K-053（第 29 轮）：等 DS-Bot 团队窗口的写法收成 `scripts/lib/wait-window.sh`，只认真正的团队窗口页；起图形界面的四份 `gui-up.sh`、干净安装实走和演示脚本都改用它，54 条测试守着；合并后经只读审查（12 条意见）、整改复查（11 条）和验收（12 步重跑）返修两轮，验收复验（通过，另提 9 条小问题）后再修一轮，返修后按入库的验收清单（`m15-wait-window-2026-12-09/scripts/accept.sh`，最后在 f5b9ed27 上）重跑全部通过；第二次验收复验通过（另提 6 条不阻塞的小问题，已处理）。只在 0.4.7、Ubuntu、Xvfb 上跑过。
- [ ] K-054（第 29 轮）：`fresh-boot.sh` 收尾前等 worker 空闲；在那之前，跑要求 worker 空闲的判据之前先安顿 home（`settle-home.sh`）；第 38 轮起（`c246752e`）`fresh-boot.sh` 的 A4.1 在停引擎之前先等 worker 接的第一件委派做完（最多 120 秒）；「整个 home 安静」这一件仍没做（只读审查 review46-1 的 B7 指出这一行没跟上）。
- [ ] K-055（第 29 轮）：清掉 `scripts/` 和 p10 各证据目录里写死的开发机路径（第 39 轮在 8996cd52 上按同一数法 61 行、59 个文件；第 45 轮第三次复查 review46-3 按同一数法数：`ba8a23b7` 上 70 行、67 个文件，`8ddf36e5` 上 71 行、68 个文件——每收一批证据脚本就多几行；它第一份报告里的 64 行、61 个文件数错了，作废）（其中 `scripts/bot-reap:20` 是有意的白名单，不用改）。
- [ ] K-056（第 29 轮）：归 DS-Bot 的行为（连续被打断两次后停下等人确认），演示和验收时要说明。
- [ ] K-057（第 29 轮合并后回测）：归 DS-Bot 的行为（派活的消息紧跟在记忆更新通知后面时，Chief 偶尔不执行），验收时要说明；要不要在我们这边绕，等用户定。第 32 轮的只读调查查清了机制（`work/p10-product-polish/evidence/m18-k057-research-2026-12-10`）：通知是记忆模块经 `agent/pre-step` 钩子排在用户消息前面的 user 角色消息，来源几乎都是记忆复盘，攒着等下一轮（「等一等再发」没有用）；报告列了七种办法。
- [x] K-058（第 29 轮合并后回测登记；第 32 轮修，PR #61）：清的那一下收成 `scripts/lib/xvfb.sh`，五处调用方（不止安顿脚本）都接上；清单结尾多数一个 Xvfb。第一版 10 条测试只钉写法（合并前的只读审查自己做了 6 项变异，全部存活），返修后 41 条：收尾函数、清单结尾、计数函数都是抽出来配替身执行的，启动器还在等的那一段也真的打断过；另修了「被打断时不关应用」（三份判据；收尾从调启动器之前就挂着，只认自己起的应用）、「启动器在仓库根目录下起 Xvfb」、启动器漏转的两个相对路径、判定库版自己起 Xvfb 的那一处、探针接线的测试。合并前经只读审查（14 条）、整改复查（11 条）、第二次整改复查（5 条）返修三轮；合并 f8dafa22。合并后从 main 的干净检出跑的那一遍：14 步一致、0 步不一致；结束时 app=0 engines=0、Xvfb `:96` 起跑 0 个结束 0 个，代理口和调试口都没有监听。
- [x] K-059（第 29 轮合并后回测登记；第 32 轮修，PR #61）：`accept.sh` 的 `step()` 按字符截。证据是那条测试和变异检查（只读审查 B6：两遍汇总能读，算不上证明）。
- [x] K-060（第 32 轮重跑清单时查出，当天修，PR #61）：故障注入判据的对照一步先等整个 home 安静（探针 `wait-quiet`），不再把 worker 的回报那一轮当成回答。探针的循环抽成 `waitQuiet`，有用假读数驱动的行为测试（只读审查返修）。
- [ ] 第 33 轮候选（PR #61 整改复查 N8）：把崩溃恢复、插件可见性、启动时序采样、带 key 实走四份脚本里各自写的清 Xvfb 换成 `scripts/lib/xvfb.sh`（现在能清，但清不掉时不出声）。
- [x] K-048（第 24 轮，修了一部分）：装了 FUSE 的机器照一键开始走原本会在第 ③ 步失败——第 ① 步首启后退出时 DS-Bot 的自动更新已经把 AppImage 换成 0.4.9。现在一条命令可以在第一次启动之前关掉它（`scripts/dsbot-provision/auto-update.sh status|off|on`），`--appimage` 指的文件被换掉时安装器说清原因并给两条出路；真机 13 项全过，`work/p10-product-polish/evidence/m10-auto-update-trap-2026-12-09/`。
- [ ] K-048 余下：安装器要不要默认替用户关掉自动更新（要你拍板）；真 FUSE 的机器上没有实测（现在用的是 `APPIMAGE_EXTRACT_AND_RUN=1` 模拟）。
- [x] M1：回归只认基线版本（第 11 轮顺带修，K-035）。`fresh-boot.sh` 第一行写明「base: DS-Bot x.y.z」，试验目录里不是 `verified-versions.txt` 的最后一个版本就直接判失败，最后一行 `RESULT: … on DS-Bot …`。起因：第 7 到 10 轮的合并后回测跑在默认试验目录的 0.3.8 引擎上、被标成 0.4.7；六份证据已改名 `-038.txt` 并更正。main=e6fb0872 在 0.4.7 上的 fresh-boot 完整通过（evidence/m1-version-gate-2026-12-08/fresh-boot-post-merge-047.txt）。
