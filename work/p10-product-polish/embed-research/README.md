# HiveBot · Windows 原生版派工结果与来源预览

2026-12-29 · [三轮交互复验](#三轮交互复验) · [#169](https://github.com/CrepuscularIRIS/Hivebot/pull/169) 与 [PR #170](https://github.com/CrepuscularIRIS/Hivebot/pull/170) · 初版代码 `3dcfc4a5e` · [基线](../PLAN.md) · [Windows 11 核对单](../windows-native/WIN11-CHECK.md)

## 三轮交互复验

界面代码与套件 **8b771b9cc**。下表为 Ubuntu 隔离桌面的实际 Electron 操作。使用本地测试模型。Windows 11 真机和外部模型另验。[分项日志](polish/receipts.txt) · [原生包](../../../downloads/Hivebot-Windows-Native.zip?raw=1)

| 场景 | 操作与验收结果 | 画面 |
|---|---|---|
| 长回复 | 把 PR #168 的 URL 拆到 #1 后暂停。滚回阅读前文，再补全。未完成的段落不生成卡片，同一回复中同址只展开一次，下一条消息独立处理。滚动位置保持，点原生新消息提示或底部箭头回到末尾。 | [阅读中](polish/reading.png) |
| 工作与交付 | 选「动态」。运行中显示角色、状态和当前群执行入口，打开可核对 Plan 的原始任务。完成后点 Build 1 的「查看结果」定位群回报。工作状态使用 DS-Bot 原生表情。只有当前群内有活动的成员才有执行入口。 | [执行](polish/live-turn.png) · [交付](polish/group-result.png) · [深色](polish/dark-activity.png) |
| 文档 | 「电脑 → 文档」打开 v2，切换到 v1 后点「对照版本」。两侧行号和增删来自 DS-Bot 自带 Myers 算法。只读对照不改原件。恢复 v1 后生成 v3，可再对照 v2 和 v3。对照涵盖已保存的文档正文和标题，未覆盖任意本机二进制文件。 | [逐行对照](polish/revision.png) |
| 成员模型 | 打开 Desktop 的详情，搜索 Build 1 找到 GLM，按 Esc 退出。HY 仍为原选择，探测计数不变。仅展示公开可见的已分配成员，未把默认模型、历史响应当作当前绑定。 | [按成员查找](polish/model-member.png) · [相同模型分线路展示](polish/dark-models.png) |
| 电脑操控 | 私聊拒绝后无图片或点击。群内待审批时打开合成预览，全屏返回原审批会先停止预览。只批本次后，隔离 X11 练习窗记录一次点击。标题回执 HIVE-062428 与群回复一致，任务后清除临时权限。 | [预览](polish/preview-pending.png) · [回报](polish/crew-reply.png) |

**发现并复查**　流式测试首次误点了被「新消息」替换的隐藏控件，改为点击当前可见入口复测。深色界面测试发现模型菜单漏引入语言函数，详情自动关闭。补齐导入后通过中文深色和英文浅色复验。电脑操控预览按当前成员及截图编号显示，本机预览不会授予操作权限。成功提示只对应工具返回的成功状态，目标窗口仍须独立确认实际操作。

**如何复跑**　下方原生回放命令再加 `python -X utf8 -IB integrations/windows-native/pages_smoke.py native-shots`。GitHub 托管的专用练习窗口使用 [Windows 工作流](../../../.github/workflows/windows-native.yml) 的 GroupReplay。不要在日用桌面上跑操控测试。

**历史对照**　[主线 #170 的 Windows Server 截图](polish/windows-170.png)来自 [Windows Server 2025 回放](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52669666815/job/162997589504)，只覆盖下方初版卡片与派工定位。原生套件安装和自检耗时 19 分 10 秒，不含前置环境。

## 从派工结果回到引用

[Windows x64 原生源码套件](../../../downloads/Hivebot-Windows-Native.zip?raw=1) · [安装与回退](../windows-native/START-HERE.md) · [回放日志](checks.txt) · [进行中](running.png) · [完成](group-result.png) · [窄窗](native-citation-narrow.png)

**已实现的演示路径**　群里的 Lead 派工后，打开 Activity（动态）。先看该群近期的完成、进行中、需关注、已停止数量，再点「最新结果」或成员旁的「查看结果」。界面回到原始群消息。将鼠标移到行内引用，或用 Tab 聚焦地球图标，查看目标仓库、文件和行范围。点击图标可固定，Esc 收起。点击原链接才会按客户端原有策略打开网站。

![由动态定位到 Build 1 的群回报，右侧预览引用的代码位置](group-citation.png)

**截图环境**　Ubuntu 24.04.5 x64 上的隔离 Electron 44.7.0，使用 Windows Native 的界面代码和同版 DS Bot 0.4.15、DSH 0.2.2-rc.5。工具派工和消息定位来自实际宿主，五路模型由本机测试服务应答。图中 GitHub 链接指向既有示例 PR #168，本轮的提交位于 #170。Windows 11 实机、真人操作和外部模型效果尚待复测。

### 一分钟试用

1. 使用 [Windows Native 教程](../windows-native/START-HERE.md)中的原生入口。完整解压新套件，退出旧版托盘后双击 `Hivebot-Native.cmd`。按 **I** 从上游重新构建，按 **D** 检查，再按 **S** 启动已配置的团队。只拉源码或只按 S 会沿用旧构建。首次使用需按教程用自己的凭据配置团队。耗时不含安装和模型响应。
2. 在有 Lead 和 Build 1 的测试群发送下列请求。请勿把指令放入代码块发给 Bot。不同模型的派工决定和输出格式可能不同。

> 请 Lead 派给 Build 1 整理下面两条来源，在群中直接回报。不要联网，不要操作电脑。第一段用 Markdown 写一句话，其中“看板权限”链接到 https://github.com/CrepuscularIRIS/Hivebot/blob/fbceeb84d/integrations/windows-native/board.py#L16-L22 。空一行，第二段单独放 https://github.com/CrepuscularIRIS/Hivebot/pull/168 。不要用代码块。

3. 在动态里核对真实成员回报。没有委派记录时先查群工具记录，普通回复不会产生派工进度。无可见结果序号的任务可以计为完成，不能据此点开结果。所示范围为当前群的近期可见记录，不能用作项目总进度或验收通过率。
4. 卡片复制保留原 URL，行内预览保留外链打开行为。需要退回上一版时退出托盘，用同一启动器按 **R** 回退程序。消息仍为原文，不迁移数据库。

### 本版边界与复查

- **本地 Rich Embed**　X 帖子，GitHub 仓库、PR、Issue、Commit、Actions 运行和代码文件，飞书/Lark 文档、Figma、arXiv、YouTube、哔哩哔哩的常用 HTTPS 链接。只对清洗后的顶层段落处理。独立链接展开，同一条 Markdown 回复内跨分块重复的完整地址也保留为行内引用。富文本标签、代码和未知地址沿用原版。示例见[卡片](native-sources.png)和[行内预览](native-citation.png)。
- **数据边界**　从 URL 和消息文字读取信息，未访问外站取标题、代码正文、实时 CI、互动量或头像。预览仅指来源位置。消息里的链接文字可能由模型生成。无第三方脚本、额外账户、发布、点赞或自动授权。站点规则见[识别测试](../../../integrations/rakazo/post-link.test.mjs)。
- **实现来源**　DS-Bot 提供 Markdown 清洗、原生群委派可见性和结果定位。HiveBot 补充卡片、预览和 Windows Native 侧栏摘要。参考先前调研的 Discourse Onebox 和行内引用交互，自行实现，无新增运行依赖。Local 套件同步打入共享聊天代码，派工摘要仅挂在 Native 的 Activity。新构建切换前检查四个界面标记，旧构建保留回退。
- **复查记录**　91 项 Node 测试及 10 项 Python 安装器测试通过。隔离回放覆盖悬停、键盘、复制、390 像素、五次派工、跳转 Build 1 结果、群记忆重启与模拟限流重试。第一次把运行时放在 /tmp 时未收到委派回执，按[临时宿主步骤](../windows-native/GOAL.md)改到 /tmp 外并从固定源码重新应用 pstack.stage 后通过。两套 ZIP 与打包输入一致。未将本地回放当作 Windows 11 通过。
- **复跑**　从仓库根目录运行 `python -IB integrations/windows-native/package.py --check` 和 `node --test integrations/rakazo/post-link.test.mjs integrations/windows-native/work-summary.test.mjs`。Windows 测试机已装候选套件且有 Python Playwright 时，运行 `python -X utf8 -IB integrations/windows-native/source_smoke.py native-shots` 和 `python -X utf8 -IB integrations/windows-native/project_smoke.py native-shots`。Linux 按[隔离回放](../quiet-replay/README.md)用 run.sh 包裹相同命令，在末尾另传临时宿主的 dsbot 路径。GitHub [Windows CI](../../../.github/workflows/windows-native.yml)在解压构建后执行两条回放。

---

**若使用已备好的电脑操控环境，今晚只展示一条能核对结果的链路。** 在 Windows 的 Hive Lab 群里，Lead 把任务交给 Desktop。用户批准后，Desktop 操作指定练习窗口，再把窗口生成的回执带回群里。后续优先缩短这条链路的等待时间、减少误操作，保留现有桌面布局。Android 已搁置，未列入交付或验收。

[今晚怎么讲](#今晚怎么讲) · [Windows 后续优先级](#windows-后续优先级) · [保留现有视觉](#保留现有视觉) · [Android 取舍](#android-取舍) · [多站点预览](#多站点预览怎么选) · [30 个 GitHub 仓库](#交互索引) · [11 段交互短片](#短片索引)

## 今晚怎么讲

> DS-Bot 提供会话、团队工具和审批。我们把 Pstack 的分工和参考 Rakazo 做的桌面交互接在一起。今天看两个问题。拒绝时，Bot 有没有碰电脑？批准后，怎么证明它真的点到了指定窗口？我们让窗口自己生成回执，再对照群回复和操作记录。

**会前只用已准备好的 Windows 环境。** 不在现场安装、换版或切换模型。按[练习窗说明](../windows-native/START-HERE.md#bot-practice)预演，使用隔离账户、测试成员和专用窗口。若未完整跑通，直接说明环境与限制，展示下列已留存的测试记录。截图和日志不能替代课程要求的三分钟无剪辑录屏。

| 时间 | 操作与讲解 | 可打开的历史证据 |
|---|---|---|
| 0–30 秒 | 在 Desktop 私聊拒绝一次查看。核对没有返回图像，目标窗口没有收到事件 | [拒绝画面](../windows-native/parallel/c046d4747/windows/direct-denied.png) · 日志第 164 行 |
| 30–75 秒 | 在 Hive Lab 另发群任务，核对 Lead 派给 Desktop。确认测试应用后只批本次会话 | [群内审批](../windows-native/parallel/c046d4747/windows/crew-consent.png) · 第 165–170 行 |
| 75–125 秒 | 操作者不碰 Verify。查看 Activity 中的取图、单次点击和操作后读窗，对照窗口标题、启动器、群回复里的同一组 `HIVE-` 加六位数字 | [群内回报](../windows-native/parallel/c046d4747/windows/crew-reply.png) · 第 171–172 行 |
| 125–150 秒 | 核对临时权限已清除，关闭电脑操控开关和练习窗。说明下一步如何定位等待时间 | [原始日志](../windows-native/parallel/c046d4747/hosted.txt#L161-L174) · 第 173–174 行 |

**判定边界。** 若出现超时、重复点击、人工补点、意外窗口或回执不符，保留现场，停止任务并撤权。报告本次未通过，另讲历史记录，不向原窗口补发。表内时间是讲解预算，没有用作产品性能数据。

**历史证据属于哪个版本。** 上述[托管记录](../windows-native/parallel/c046d4747/README.md)来自 `c046d4747`、Windows Server 2025、DS Bot 0.4.15 和 DSH 0.2.2-rc.5。Win32 测试窗确实收到点击，模型由本地协议替身提供，审批由脚本操作。团队曾反馈 Windows 11 跑通过，当前版本的真机、真模型及独立安装计时仍需各自留证。[Ubuntu 隔离回放](../ubuntu-first/README.md)单独记录。

## Windows 后续优先级

| 顺序 | 聚焦的问题 | 如何判断有改善 |
|---|---|---|
| P0 · 可重复演示 | 固定 Windows 11 构建、测试团队、目标窗口和模型。先走拒绝，再走独立群派工、单次授权、回执核对及撤权 | 同一构建连续三遍，记录每次结果和失败原因。无重复消息、误点、残留授权。与安装计时分开 |
| P0 · 交互速度 | 在同一台电脑分别记录冷启动到可输入、发送到首个可见反馈、批准到目标事件、目标事件到群回复 | 改动前后用相同模型、网络和任务各跑三遍，列出原始耗时和中位数。人工等待审批单列，超时与失败保留。先改最慢且可控的一段 |
| P1 · 状态与恢复 | 聚焦聊天、动态、电脑之间的定位，明确谁在执行、等谁批准、为何失败 | 切换页面保留任务和阅读位置。断线重连不重发，撤权后旧审批无效 |
| P1 · 显示与输入 | Windows 缩放、窗口焦点、中文输入与小屏审批 | 在演示机实际缩放下先测，后补多屏。目标变化时停止，取消后不留下截图或输入 |

首轮记录每次的构建号、系统、缩放、模型来源、任务号、各段耗时、结果和脱敏证据。真实模型和脚本回放分表。未测得基线前不承诺提速比例。

## 保留现有视觉

导航、聊天布局、字体、配色和卡片层级保持现状。优先用现有控件提示“已收到、等审批、执行中、已返回”，只在真实状态变化时更新，减少重复弹窗。上滚时保留阅读位置，新结果只提示数量。来源引用可在悬停或键盘聚焦时显示摘要，Esc 回原文。

多站点卡片已进入候选包。复杂动效与联动操作留作备选。在 Windows 11 上继续核对重复引用合并、原始网址复制、阅读位置、键盘和减少动效设置。主链路验证不依赖外站、手机或新插件。

## Android 取舍

**已搁置，不排期。** 团队试用反馈是移动端等待较长，现有工作流下用 T3 Code 等工具更顺手。这里记录的是使用感受，未做同设备、同网络的性能对测。当前需求集中在 Windows 上派工、审批和核对结果，维护第二套客户端还会增加打包、签名和跨端回归成本。停止 APK 定制、模拟器部署和手机专项测试，保留既有配对实现与研究记录，不计作版本缺口。

### 已有材料

- [上游发布页](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)列出了 `DS-Bot-0.4.15-android.apk`。按[移动端说明](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/mobile/README.md)，App 通过加密连接控制电脑上的 Bot 团队，模型和工具留在电脑。沿用主机模型路由和 Pstack 配置，手机无需再录入五套模型密钥。主机离线时应能看出连接中断。
- [DS-Bot 主机协议](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/host/mobile.js#L32-L69)已有群聊、动态、审批、工具步骤、文件下载等能力声明。手机端有独立的 [React Native 消息渲染](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/mobile/src/screens/chat/markdown.tsx)、[待处理列表](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/mobile/src/screens/NeedsYou.tsx)和[审批卡片](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/mobile/src/screens/chat/pending-cards.tsx#L242-L255)。已有桌面 CSS 和插件页面不会自动出现在官方 APK。
- HiveBot 参照 [Rakazo 手机配对](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/mobile/app/pair.tsx)，在 [Local 4 构建](../../../integrations/rakazo/build.py#L629-L630)里为 DS-Bot 增加了同网选址、HTTPS 地址校验、配对链接复制、到期提示及撤销。保留 DS-Bot 身份和配对协议。[现有桌面截图](../phone-pairing/zh-direct.png) · [移动协议回放](../phone-pairing/main.txt) · [隔离局域网](../phone-pairing/lan.txt) · [行为对照](../phone-pairing/behavior.tsv)
- 现有[配对记录](../phone-pairing/README.md)用通信库模拟手机，覆盖屏幕二维码、一次性配对、过期、重连和撤销。前期调研只复跑了 `node work/p10-product-polish/phone-pairing/verify.mjs` 的无参数检查（Node 22.23.4，地址、链接及设备列表校验通过），并在该目录运行 `sha256sum -c SHA256SUMS`，37 个历史文件一致。未安装 APK，未验证 Android 真机、真实 Wi-Fi 或 Windows 主机。

---

**以下为设计参考库。仅文首列明的功能进入本轮候选包。**

## 五分钟看完最有价值的参考

| 看什么 | 打开真实页面后怎么试 | 对 Hivebot 的启发 |
|---|---|---|
| [Atlassian Smart Links](https://support.atlassian.com/platform-experiences/docs/smart-link-view-options/) | 对照同一链接的行内、卡片、嵌入和网址视图 | 句子里放短标签，独立一段才给卡片。保留切回原网址的入口 |
| [GitHub × Slack](https://github.com/integrations/slack#link-previews) | 看哪些 PR、评论、带行号的文件会展开，再看哪些情况下不展开 | 按引用对象决定展示信息。代码行优先显示文件名和范围 |
| [Mattermost 社交预览前后对比](https://github.com/bed42/mattermost-social-previews-plugin#the-problem) | 同一条 Mastodon 消息，对照缩略图、正文、作者和引用关系 | 只给最重要的上文留一层。原始链接始终可打开 |
| [shadcn 行内引用](https://ui.shadcn.com/docs/ai-elements/base/inline-citation) | 看引文标记与多来源切换。设想一段回复有五条来源 | 先显示来源数量，展开后再读摘要或原文片段 |
| [Diffs](https://diffs.com/) | 对比统一视图和左右对照，观察行号、折叠与选区 | 宽屏对照，窄屏单列，能从结论回到具体改动 |
| [交互短片](#短片索引) | 先看 Grok Bot 表情、Grok 工具连接、Slack 未读摘要和 Linear 菜单，四段标注时长合计 32.6 秒 | 把动效留给状态变化，让用户知道哪里变了、下一步能点什么 |

**本地对照**　[Hivebot 现有 X 链接卡](../post-links/zh.png) · [深色](../post-links/dark.png) · [390 像素](../post-links/narrow.png) · [外链确认](../post-links/confirm.png) · [已有工具步骤](../tool-steps/expanded.png) · [已有文件预览](../chat-files/markdown.png)

此前的 [X 链接识别](../../../integrations/rakazo/post-link.mjs)从独立段落的地址读账号和帖子 ID，沿用 DS Bot 清洗和打开链接的方式。消息标题来自发言者，可能由模型生成。现有[回放说明](../post-links/README.md)记录了 Ubuntu 隔离环境与模拟响应。没有拉取原帖、验证身份或发布评论。这些截图来自既有测试，本轮新增的回放见文首。

## 飞书、Slack 和 X 各做了哪一步

- **飞书**的[消息概述](https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1)将 URL 预览分为文本和卡片。[回调文档](https://open.feishu.cn/document/event-subscription-guide/callback-subscription/callback-overview)分别描述拉取链接预览数据的 `url.preview.get` 和用户点击卡片的回调。由此可以设计“先看、再操作”。具体租户能否预览某个私有 GitHub 仓库，仍取决于应用和授权。
- **Slack** 的[链接展开机制](https://docs.slack.dev/messaging/unfurling-links-in-messages/)允许普通网页走 Open Graph 等元数据，特定域名交给相应应用。GitHub 可以进一步区分 PR、评论、代码行，见 [GitHub 官方说明](https://docs.github.com/en/integrations/how-tos/slack/use-github-in-slack)。
- **X** 的[官方嵌入](https://docs.x.com/x-for-websites/embedded-posts/overview)可以带上文。[Web Intents](https://docs.x.com/x-for-websites/web-intents/overview)能让用户去 X 自己完成回复。[应用内直接发帖](https://docs.x.com/x-api/posts/create-post)则需要单独的用户授权和发送流程。截图能证明画面有回复入口，无法判断 Grok Bot 点下去采用哪条路径。

## 多站点预览怎么选

| 目标 | 最值得读的仓库 | 能拿到什么，哪里需要另做 |
|---|---|---|
| 识别站点和链接形态 | [oEmbed 规范](https://oembed.com/) · [注册表](https://github.com/iamcal/oembed/tree/79737188a42f555d026adf8a467b27e96c1b997e/providers) | 421 份 YAML 描述匹配规则和端点。[Figma](https://github.com/iamcal/oembed/blob/79737188a42f555d026adf8a467b27e96c1b997e/providers/figma.yml)覆盖设计、白板、幻灯片等路径。[Twitter 条目](https://github.com/iamcal/oembed/blob/79737188a42f555d026adf8a467b27e96c1b997e/providers/twitter.yml)只列 twitter.com 系列，x.com 要单验 |
| 覆盖普通网页 | [Metascraper](https://github.com/microlinkhq/metascraper) · [Iframely](https://github.com/itteco/iframely/tree/99a68d1568060be073d0225e32f9502a7a766aec/plugins/domains) · [公开链接试验台](https://iframely.com/try) | 前者从已取得的 HTML 提取结构化字段，后者有站点规则。摘要缺失就留域名和原链接。试验台只用公共示例 |
| 选中粘贴后的表现 | [Editor.js Link 动图](https://github.com/editor-js/link) · [Embed 服务表](https://github.com/editor-js/embed#list-of-services-supported) | 对比带摘要的链接和可操作的嵌入。后者列到 GitHub Gist，不等于支持 PR |
| 开发协作 | [Discourse Onebox](https://github.com/discourse/discourse/tree/1e8656a18155e585799209e98c3ccc30b8407abb/lib/onebox/engine) | 有 8 个 GitHub 专用实现。先看 [PR 状态](https://github.com/discourse/discourse/blob/1e8656a18155e585799209e98c3ccc30b8407abb/lib/onebox/engine/github_pull_request_onebox.rb)、[文件](https://github.com/discourse/discourse/blob/1e8656a18155e585799209e98c3ccc30b8407abb/lib/onebox/engine/github_blob_onebox.rb)、[Actions](https://github.com/discourse/discourse/blob/1e8656a18155e585799209e98c3ccc30b8407abb/lib/onebox/engine/github_actions_onebox.rb)。PR 合并状态和 CI 结果各有来源 |
| 社交帖子 | [React Tweet](https://react-tweet.vercel.app/) · [七站点 Storybook](https://justinmahar.github.io/react-social-media-embed/) · [Mattermost 插件](https://github.com/bed42/mattermost-social-previews-plugin) | 看排版、配图与回复上下文。插件的 X 数据经第三方 FxTwitter，不能视作官方数据源。第三方组件也可能加载外部脚本 |
| 中文分享 | [希望解析器](https://github.com/xiaoxi2760/astrbot_plugin_denia_share) · [多平台内容解析器](https://github.com/Qfxaile/astrbot_plugin_multi_parser) | 前者有四种布局、同群去重和短时复用，后者列出 B 站、微信、知乎等链接形态与登录要求。适合借鉴分享体验，保留原站登录边界 |

### 一条链接在 Hivebot 里应该长什么样

以下为设计提议。沿用 DS Bot 的字体、面板底色、圆角、图标和键盘习惯，网站只占一个小图标和来源名。

| 用户贴入的内容 | 本地即可显示 | 获得可靠数据后才增加 |
|---|---|---|
| GitHub PR 或 Issue | 仓库、类型、编号、复制和打开 | 标题、真实状态、获取时间。只有匹配当前提交的检查才能显示为本次 CI 结果 |
| 文件永久链接带行号 | 路径、短提交号、行范围 | 对应版本的几行上下文和定位。分支地址标为可变化 |
| 飞书文档、Figma | 域名和可识别的对象类型 | 按当前查看者权限取得的文档名、预览图和更新时间 |
| X、B 站、YouTube | 站点、链接中明确给出的 ID 或时间点 | 已核实的作者、正文、封面、时长。没有统计数据就省略，不能填零 |
| 一段回复的多条引用 | 按首次出现顺序编号，重复地址复用编号 | 有真实摘录才显示引文，切换来源时保留原段位置 |

**默认路径**　普通句子保留行内引用。独立链接才占整行。同一回复多条来源先折叠成一行。保留原始消息、原网址和复制能力。链接确认与工具审批分别生效。仅本地识别时不下载图标、头像或缩略图。

**联网边界**　若以后开放预览，先由用户明确选择加载。只走允许的来源，限制重定向、目标地址、响应大小和超时，参考 [OWASP 的服务端请求防护说明](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)。私有链接、带签名的分享地址不发公共解析服务。私有摘要按查看者隔离，权限撤销后不可继续展示。外站 HTML、脚本和 iframe 不直接进入聊天正文。断网、删除或无权时仍能查看原链接。

## 链接以外，值得单独打磨的体验

[Open UI](https://github.com/21ar/open-ui) 的目录列出 2,177 段应用交互。适合按产品找动作。[AI UX Patterns](https://github.com/slb2248/ai-ux-patterns) 的 183 条模式适合按问题找方案。以下均为后续候选，按实际使用频率选取。

| 发生在哪一刻 | 建议的细节 | 参照与现有基础 |
|---|---|---|
| 在长回复中查证 | 悬停、键盘聚焦可看短摘录，点开固定。Esc 回到引用处，触屏也能点 | [Citation Hover](https://aiuxplayground.com/pattern/citation-hover) · [文件预览](../chat-files/README.md) |
| 上滚翻历史时队友交付 | 保持阅读行，底部用头像和“2 条新结果”提示。点一下跳到第一条未读，保留回看位置 | [Slack 片段](#短片索引) · [跟随输出示例](https://use-stick-to-bottom.samdenty.io/) · [现有滚动规则](../transcript/README.md) |
| 多个 Bot 引用同一资源 | 同条回复共用一张卡，其他位置保留短引用。跨消息可跳到上次讨论，不吞消息 | [Mattermost 去重思路](https://github.com/bed42/mattermost-social-previews-plugin#repost-shaming) · [消息定位](../message-pins/README.md) |
| 问 Bot 解释一段代码 | 选中几行就出现“带着这段追问”，输入框显示可移除的文件名和行号，发送前可检查范围 | [上下文标签](https://github.com/slb2248/ai-ux-patterns/blob/253cead09946053de5db3c3bd2c15e34dbcfbbab/patterns/input/context-chip-management.md) · [Diffs](https://diffs.com/) |
| Pstack 派工 | 一行显示谁接手、交付物和最后状态。点击回到真实工具结果。失败保留在外层，折叠成功步骤 | [进度步骤](https://github.com/slb2248/ai-ux-patterns/blob/253cead09946053de5db3c3bd2c15e34dbcfbbab/patterns/trust/status-steps.md) · [已有步骤](../tool-steps/README.md) |
| Computer Use 等待审批 | 明示将作用的窗口、目标动作、能否撤销。范围未知就写未知，保留原审批 | [影响范围预览](https://aiuxplayground.com/pattern/blast-radius-visualization) · [已有 MCP 授权](../tool-approval/README.md) |
| 模型流式输出表格或代码 | 尚未闭合的 Markdown 不反复撑高消息，代码复制按钮在流结束时稳定可用 | [Streamdown](https://streamdown.ai/) · [聊天表格](../chat-tables/README.md) |
| 交付物有第二版 | 原位给“查看变化”，并排看差异，窄窗改为单列。只在确有两个可读版本时出现 | [Chat Artifacts](https://aiuxplayground.com/pattern/chat-artifact) · [交付预览](../tool-steps/preview.png) |
| 复制、导出、连接工具 | 原控件短暂显示完成或失败，避免每次都弹全局提示。只有确有逆操作才出现撤销 | [Sonner](https://sonner.emilkowal.ski/) · [恢复发送](../send-recovery/README.md) |
| 从空会话进入工作 | Bot 第一次出现时短暂回应，开打后收起建议。审批和错误出现时停止装饰动效 | [Grok Bot 和 Claude 片段](#短片索引) · [列表过渡](https://auto-animate.formkit.com/) |

---

## GitHub 研究底稿

2026-12-29 · 30 个仓库。仓库名打开当次默认分支的提交快照。星数仅记录检索时的关注度。许可来自 GitHub 元数据，带 † 的两项补读了仓库 LICENSE。未识别、外部素材、依赖及第三方服务须单独核实。

## 交互索引

| 固定版本 | ★ | 许可 | 研究用途 |
|---|---:|---|---|
| [21ar/open-ui](https://github.com/21ar/open-ui/tree/0893fb620189901d166da397217be5c59f8223b1) | 6,402 | MIT | 从真实产品找短片，按应用和操作筛选。优先看下方片单 |
| [slb2248/ai-ux-patterns](https://github.com/slb2248/ai-ux-patterns/tree/253cead09946053de5db3c3bd2c15e34dbcfbbab) | 2 | MIT | 按任务找交互，核对反例、何时显示和何时收起 |
| [narrowin/awesome-generative-ui](https://github.com/narrowin/awesome-generative-ui/tree/3a8f2a9de6a76495a5ca8b0373aeb5512f8a3ddc) | 175 | CC-BY-4.0 | 追踪组件协议和研究，暂不让模型输出可执行界面 |
| [bennycode/awesome-ux-patterns](https://github.com/bennycode/awesome-ux-patterns/tree/cc434130b85d8125bf9dc01b8ff314e4257d0191) | 0 | 未识别 | 仅两个主题，可参考按住修饰键临时切换操作 |
| [niuben/awesome-motion-md](https://github.com/niuben/awesome-motion-md/tree/6bb1af0fc1eca31796a054798b5d729b6d2ced3f) | 2 | 未识别 | 动效规范的写作样本，先写触发条件、终态和禁用条件 |

## 多站点和内容来源

| 固定版本 | ★ | 许可 | 研究用途 |
|---|---:|---|---|
| [iamcal/oembed](https://github.com/iamcal/oembed/tree/79737188a42f555d026adf8a467b27e96c1b997e) | 1,463 | MIT | 查供应方、匹配规则和端点 |
| [itteco/iframely](https://github.com/itteco/iframely/tree/99a68d1568060be073d0225e32f9502a7a766aec) | 1,657 | [MIT†](https://github.com/itteco/iframely/blob/99a68d1568060be073d0225e32f9502a7a766aec/LICENSE) | 按域名插入特殊解析逻辑，服务与依赖另查条款 |
| [microlinkhq/metascraper](https://github.com/microlinkhq/metascraper/tree/c2bd8e8d7b02dc233d45e279fe1083e7c457e47d) | 2,761 | MIT | 已有 HTML 时提取标题、摘要、主图、作者等 |
| [mpratt/Embera](https://github.com/mpratt/Embera/tree/266779f2058faaa81331862bede1eaa9610f9458) | 354 | MIT | PHP 实现，参考按提供方匹配的设计 |
| [editor-js/link](https://github.com/editor-js/link/tree/aaa69d5408bad34027d6252a3892d40f9fa121be) | 103 | MIT | README 有粘贴链接生成卡片的动图，需要后端取数 |
| [editor-js/embed](https://github.com/editor-js/embed/tree/e3bd7d1a7c1b0e5549bc6d0b1a9d905ef860c8c7) | 160 | MIT | 匹配特定服务后插入嵌入内容，可对照链接卡 |
| [vercel/react-tweet](https://github.com/vercel/react-tweet/tree/cb5070e392fe707f43cdcfcddbd9e3972142eb43) | 1,896 | MIT | X 帖子排版，数据可用性另验 |
| [justinmahar/react-social-media-embed](https://github.com/justinmahar/react-social-media-embed/tree/0c878f17eeb8f33cfdaa39835b024abf100fab08) | 327 | MIT | 社交媒体组件对照，注意第三方脚本 |
| [discourse/discourse](https://github.com/discourse/discourse/tree/1e8656a18155e585799209e98c3ccc30b8407abb) | 48,239 | GPL-2.0 | 在 lib/onebox/engine 看 GitHub 类型分派 |
| [integrations/slack](https://github.com/integrations/slack/tree/64226aeb5321ad0e32730d6fe17873148210a044) | 3,462 | MIT | 有预览示例、权限及不显示预览的条件 |
| [bed42/mattermost-social-previews-plugin](https://github.com/bed42/mattermost-social-previews-plugin/tree/f7c23088e84b64b955583ef7e1631628c34a5411) | 2 | MIT | 社交预览前后对比、重复链接归并，涉及第三方 API |
| [xiaoxi2760/astrbot_plugin_denia_share](https://github.com/xiaoxi2760/astrbot_plugin_denia_share/tree/f0a60d77392f644c6bd5fa85ac2d6e9725a3edea) | 14 | MIT | 多种中文卡片布局和同群去重 |
| [Qfxaile/astrbot_plugin_multi_parser](https://github.com/Qfxaile/astrbot_plugin_multi_parser/tree/f951b5116fde0b4fbe2e67135729337e730add74) | 17 | MIT | 按站点区分链接形态、登录条件和失败处理 |

## 与聊天相关的组件

| 固定版本 | ★ | 许可 | 研究用途 |
|---|---:|---|---|
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui/tree/00d00f6a6c64c5854dcfa5be1351d9f00c57383c) | 131,995 | MIT | 当前 AI Elements 的行内引用和来源组件 |
| [assistant-ui/assistant-ui](https://github.com/assistant-ui/assistant-ui/tree/89174d11528ad4c55fe1bb469b1454d94fb605ad) | 13,834 | MIT | 消息操作、文件、工具结果与会话组件 |
| [vercel/streamdown](https://github.com/vercel/streamdown/tree/3cb4202e9ee92632a9b3e986fb8cfb0639403bd1) | 5,838 | [Apache-2.0†](https://github.com/vercel/streamdown/blob/3cb4202e9ee92632a9b3e986fb8cfb0639403bd1/LICENSE) | 流式生成时不完整的 Markdown |
| [stackblitz-labs/use-stick-to-bottom](https://github.com/stackblitz-labs/use-stick-to-bottom/tree/8d6a19a0ca6ab632830588073e6a29312a06a088) | 797 | MIT | 跟随输出、用户上滚脱离和尺寸变化 |
| [pierrecomputer/pierre](https://github.com/pierrecomputer/pierre/tree/c31665f42552237377efec6897d37cef8c83d812) | 6,797 | Apache-2.0 | Diffs 和 Trees，面向开发者的文件与代码审阅 |
| [dip/cmdk](https://github.com/dip/cmdk/tree/dd2250ed608443e8f32bafc5fa2d1d07a3746aa3) | 13,589 | MIT | 命令菜单和键盘导航，沿用 Hivebot 原有入口 |
| [emilkowalski/sonner](https://github.com/emilkowalski/sonner/tree/0d32cb4cdab9bba16d373bd2b73450c1ae4a321b) | 13,860 | MIT | 正在执行、成功、失败和带操作的短提示 |
| [formkit/auto-animate](https://github.com/formkit/auto-animate/tree/cdaef5660220f562770f84fec6733a13b97438e8) | 14,039 | MIT | 列表插入、移除、移动时保持空间位置感 |
| [ibelick/motion-primitives](https://github.com/ibelick/motion-primitives/tree/120f64f6ca60348e251f929e9c81f11ccbe45eda) | 7,368 | MIT | 单个控件如何过渡，仓库标注 beta |

## 仅看历史思路

| 固定版本 | ★ | 许可 | 研究用途 |
|---|---:|---|---|
| [microlinkhq/sdk](https://github.com/microlinkhq/sdk/tree/2ad0a4c6f128422ca0aeb4b4caa5b844d386de80) | 625 | MIT | 尺寸和预览布局可参考，仓库已归档 |
| [slack-samples/javascript-link-unfurls](https://github.com/slack-samples/javascript-link-unfurls/tree/8b2b610e4ad5a2e64d9dd0fae64deac43d9a1c26) | 46 | 未识别 | 事件到卡片的旧样例，仓库已归档 |
| [vercel/ai-elements](https://github.com/vercel/ai-elements/tree/3f8282d135ca36a51120a3400c9ff5e12bc1dc51) | 2,559 | 未识别 | README 指向 shadcn/ui，选型从新文档进入 |

## 短片索引

点片名进入对应条目，再点 Play video。时长按 Open UI 原页记录。只核对了目录、条目和链接，未逐帧评测。右列是 Hivebot 的设计建议。

| 片名 | 时长 | 可以观察或借鉴的细节 |
|---|---:|---|
| [Grok Bot 开场表情](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-75.md#entry-1316700653) | 9.6 s | 让我们的 Bot 在第一次空会话短暂回应，恢复历史时不重演 |
| [Grok 工具连接](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-33.md#entry-1256782441) | 3.3 s | 工具真的连上时改变一次图标，文字状态留下 |
| [Slack 未读摘要](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-25.md#entry-1439201877) | 5.3 s | 上滚时把新到的 Bot 头像和数量收进一个小按钮 |
| [Linear 问题操作菜单](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-23.md#entry-1379141033) | 14.4 s | 在选中的 PR 旁展开操作，关闭后焦点回原行 |
| [Perplexity 模型选择](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-10.md#entry-1898572494) | 16.6 s | 从当前模型标签展开选择，保留所选项的视觉位置 |
| [Claude Code 空状态](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-82.md#entry-1592732596) | 4.6 s | 空白页有角色，开始输入后让位给正文 |
| [ChatGPT 导出按钮](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-17.md#entry-1406669000) | 6.7 s | 导出结果留在原按钮内，失败时原地给出原因 |
| [Grok 新对话建议](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-66.md#entry-1318370325) | 7.0 s | 首次给两条能直接做的事，输入即收起 |
| [Slack 频道选项](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-10.md#entry-1622896589) | 3.5 s | 将次级操作放在所属对象旁，少开全屏面板 |
| [Perplexity 数字变化](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-70.md#entry-1317191534) | 5.7 s | 只更新计数的变化位，宽度稳定，减少动效时直接换字 |
| [ChatGPT 模型强度选择](https://github.com/21ar/open-ui/blob/0893fb620189901d166da397217be5c59f8223b1/browse/shots-86.md#entry-1226705455) | 11.7 s | 只在后端真实支持时显示可用档位 |

## 资料复核口径

- 用 GitHub API 记录仓库信息和默认分支 SHA，在固定 SHA 下读 README、目录或文件。Open UI 的 Shots、Apps、App Sites、Motion 分开统计。Grok Bot 对应一个开场条目，Grok 是另一页。
- 对 AI UX Patterns 的 README 提取所有指向 patterns/ 的 Markdown 文档路径，去重后在同一提交的 Git 树内命中 183/183。文档存在不代表每个在线示例可交互。
- oEmbed 的 providers/ 有 421 个 .yml 和一份 README。Iframely 的 plugins/domains/ 顶层有 56 个 .js 和 20 个子目录。Discourse 的 lib/onebox/engine/ 顶层有 73 个 .rb，其中 8 个以 github_ 开头。各项目结构不同，数字不能相加成支持的站点数。
- 对 Open UI 首页、AI UX Playground 的 citation-hover、blast-radius-visualization、chat-artifact，以及 use-stick-to-bottom、Motion Primitives 文档、shadcn Inline Citation、Diffs 首页发起 HTTP HEAD，跟随后均返回 200。只说明当次入口响应，未登录、播放或端到端验证。
