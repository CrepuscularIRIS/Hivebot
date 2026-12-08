# DS-Bot 0.4.7 + SuperAgent 插件 + 安装器：第一次上手实机走查报告

走查时间 2026-12-08 12:03–12:28（25 分钟，预算 40 分钟，剩余时间用于写报告和收尾），时区 America/New_York。全程只读：除 /tmp/bot-demo-047/audit047/ 外没写任何文件，没做 git 操作。

## 环境与基线
- 应用：DS-Bot 0.4.7 AppImage 已解包（/tmp/bot-demo-047/squashfs-root，AppRun 入口），--remote-debugging-port=9444 --no-sandbox，虚拟显示 Xvfb :96（1320x860）。
- 引擎/前端：DS-Bot 自家前端（title「Chief — DS Bot」），页面地址 http://127.0.0.1:<随机端口>/?token=…；dsh 0.2.2-rc.5（遥测 payload 里的 dsh_version）。
- 模型网关：本机 127.0.0.1:4001，模型 glm-5.3-flash；插件注册为供应商「LiteLLM (local)」。
- 隔离 home：/tmp/bot-demo-047/audit047/home（数据目录 home/.ds-bot，Chromium 数据在 home/.config/DS Bot）。
- 操作方式：全部经 CDP（Runtime.evaluate 读文本、Input.dispatchMouseEvent 真鼠标点 button.bt-model-chip、Input.insertText 输入、Enter 键 keyDown text="\r" 发送）。截图 Page.captureScreenshot。
- 时长：首启→首屏 3.4 秒；安装器 10.7 秒；选模型→Chief 开场 7–11 秒；Chief 建 bot 85 秒；群聊 @ 回复 2–4 秒；并行任务 1 分 49 秒；重启到可输入 3–4 秒；浏览器模式 1 秒。

## 1. 首次启动的完整弹窗序列
做了什么：空 home 起 AppRun，每 0.6 秒探一次页面（弹窗、按钮、焦点元素），逐个点掉。
- 0.5 秒：启动窗（file:///…/src/start/start.html，720x540），原文依次为「Prepare the data folder / Not started」→「Done / Start the l…」；主进程日志「start window: first start window shown (painted) 479 ms after launch」「team window shown (focused) at ready + 1686 ms」。
- 约 3.4 秒：团队窗口出现，**唯一一个弹窗**：
  - 标题「Help improve DS Bot」
  - 说明「Chats, memories, secrets, file paths, Bot names, private Bots, and IP addresses are never sent.」
  - 开关 1「Anonymous usage statistics」— 说明「Daily active count, versions, OS, and built-in feature toggles. Random ID rotates monthly.」**默认开**（aria-checked=true）
  - 开关 2「Anonymous error reports」— 说明「Error codes and DS Bot source line frames only — no messages, paths, or chats.」**默认关**
  - 「Change anytime in Settings → About DS Bot → Privacy.」链接「Privacy policy」
  - 按钮「Turn all off」「Continue」；焦点在弹窗容器本身（不是任何按钮），按回车不会误触。
  - 截图：01a-privacy-dialog.png
- 点「Continue」后 0.3 秒：无第二个弹窗、无更新框（0.4.7 已是最新）、没见到 What's New（前端包里有 release-notes-dialog，估计只在跨版本升级时弹，本次全新首启没弹）。
- 首屏（未装插件）：「Hi, I'm Chief. I don't have a model yet. How do you want to set one up?」+ 两个胶囊按钮「Sign in to DeepSeek」「Open settings to set up a custom model」；输入框禁用，占位符「Pick a model and Chief can start.」；Chief 头像上有「?」徽标和「Memory updated」文字。截图：01c-first-screen-no-plugin.png
- 遥测事实：点 Continue 当即发了一条匿名日活上报（home/.ds-bot/bot/telemetry.json 的 recentSent：type=daily，含 anon_id、app_version 0.4.7、dsh_version、os "linux 7"、bot_count_bucket、features_active=[bot_browser, memory_recall, plugins, voice_input]），usage=true、errors=false、noticeAccepted=true。
- **新用户最短路径**：双击 → 等 3 秒 → （想关统计就点「Turn all off」）→ 点「Continue」→ 此时还打不了字（没模型），装插件后再启动 → 点聊天里的「glm-5.3-flash」胶囊 → 等 10 秒。

## 2. 首次启动并退出后接入插件
- 退出：node /tmp/bot-demo-047/cdp-close.mjs 9444 → 0.5 秒内 host.mjs=0、AppRun 进程消失。
- 接入：provision.sh $H --app-dir … --state-dir …/sa-state → exit 0，**10.7 秒**。输出原文：
  - 「runtime: DS-Bot 自带 node v24.21.0 / pnpm 11.7.0」
  - 「plugin:  installed dsh-superagent from /home/lingxufeng/bot/app/superagent (source cabbe609…）」
  - 「plugin:  source staged to …/home/.ds-bot/superagent-src」
  - 「bundle:  registered dsh-superagent into dsh.profile.bundles」
  - 「patch:   backed up the original to cordis.patch.yml.pre-hivebot」
  - 「patch:   written …/profiles/ds-bot/cordis.patch.yml（原来是首启的空骨架）」
  - 「provisioned: /tmp/bot-demo-047/audit047/home」
  - 「next: 启动 DS-Bot（home: …），在界面里给 Chief 选模型「glm-5.3-flash · LiteLLM (local)」；开发验收跑 scripts/fresh-boot.sh；撤销接入跑 scripts/dsbot-provision/uninstall.sh。」
- 会愣住的地方：(a) 没有任何一句说「启动时必须带 DSH_LITELLM_API_KEY 环境变量」，而这是模型能不能出现的唯一前提；(b) 没说「必须先启动过一次并完全退出」（旧报告里的 FAIL: skeleton missing 本次没复测）；(c) 没有版本号，只有一串 source hash。没发现误导性的话。

## 3. 接入后再启动：模型按钮、开场、不选模型
- 启动：「team window shown (focused) at ready + 786 ms」，进程起到团队窗口约 3.0–3.8 秒，无任何弹窗（隐私框不再出现）。
- 模型按钮原文：分组文字「LiteLLM (local)」，芯片「glm-5.3-flash」（button.bt-model-chip，aria-label「glm-5.3-flash · LiteLLM (local)」），旁边「Manage models」芯片。它们出现在聊天区底部 Chief 的话下面，不在输入框里。Chief 原话：「Hi, I'm Chief. Pick a model for me first. You can change it later in my details.」截图：03a-before-model-select.png
- 不选模型直接发消息：做不到——输入框 disabled，占位符「Pick a model and Chief can start.」。
- 选模型后：先显示「Weighing the options… · 1s … · 6s」，**6.7 秒时还没出、10.7 秒时已出**（约 7–11 秒）。开场原文（纯文字，无 A/B/C 卡）：「Hi! I'm your Main Bot — I'll run your Bot team, delegate work, and handle anything that needs a decision along the way. You can come to me for anything.\n\nWhat would you like the team to help with first?」截图：03b-model-menu-or-selected.png（点完芯片的瞬间）

## 4. 设置界面（入口：左下角齿轮 → 菜单「Usage / Models and API keys / Connectors / Scheduled tasks / Settings / Classic Agent mode / Sign in to DeepSeek」→ Settings；左栏 Overview / Account / General / Appearance / Models / Team / Connect / Tools / Plugins / Usage / Agent presets / About DS Bot）
- **Models**：标签页 Providers / Local agents / Bot models / DeepSeek services。「Model providers · 2」：「DeepSeek — Needs an API key」（红字）、「LiteLLM (local) litellm — 1 models — Key set」（鲸鱼图标）。「Local agents → Detected agents」列出本机 PATH 上的 Claude Code 2.1.316、Codex CLI 0.172.0、GitHub Copilot（未找到）、Gemini CLI 0.43.0、Antigravity 1.5.22、Kiro CLI 3.8.2，路径都是真实机器的 /home/lingxufeng/...（隔离 HOME 挡不住 PATH 扫描）。「Bot models · Bots · 1 / 0 of 1 selected / Select all / Choose a model / Chief glm-5.3-flash」。「DeepSeek services：API key Needs an API key；Providers DeepSeek Web Search Configure；Image and document reading；Read replies aloud；System DeepSeek；Speech recognition Providers Open Plugins」。截图：04b-models.png
- **Plugins**：「5 installed」，标签 All / Browser / Other / Engine plugins；「Browser control」6 项（Read-only Browser In use、Playwright (Refs/Script/Task) Use、Chrome DevTools MCP External window、Playwright MCP External window）；「Installed plugins」只有一条：**「Superagent — Watch one GitHub repository, turn authorized requests into Tickets, and execute each in its own DSH Session.」**，右侧蓝色开关（开），**没有版本号**，也没有「Hivebot / 本地模型 / 编排」字样。底部「Advanced → Engine diagnostics」。截图：04a-plugins.png
- **Advanced / Engine diagnostics**：标签 Shell / Agent loop / MCP manager / Speech to text / Plugin list。「Plugin list」：「Session plugins 27」（persona、agent-instructions、tool-bash、tool-fs、tool-web、tool-subagent、tool-workflow…），「Global plugins 139」。和插件有关的三条：「Superagent — Watch one GitHub repository, turn authorized requests into Tickets, and execute each in its own DSH Session.」「Superagent/feishu watch — Disabled — include:dsh-superagent-feishu」「Superagent/github watch — Disabled — include:dsh-superagent-github」。截图：04c-engine-diagnostics.png（展开后的顶部）、04d-engine-plugin-list-global.png（Global plugins 列表头，Superagent 条目在视口下方，原文取自 DOM）。
- **Permissions**：0.4.7 的 Bot 详情页**没有 Permissions 这一行了**，也没有「Workspace / Full access / Read only」字样；权限随「Agent preset」走。
  - Chief（Settings → Team → Chief，或聊天右上角胶囊 → 详情）：「Chief — Chief of Staff · Main Bot」；Profile：Name「Chief」、Label「Chief of Staff」；Engine：「Built-in engine」(Switch)、「Model glm-5.3-flash — LiteLLM (local) · Default」、「Agent preset — The standard agent preset — DS Bot default (Standard)」；Working folder「Team workspace」；Privacy「Private — A Main Bot cannot be private.」；Instructions；Capabilities（verified-work / blast-radius / bug-fix-goal / prove-it-works / sharpen-ask / test-first / verification-skill，全部 In catalog Off）；Control「Computer use Off」；Memory「1 entry」；Scheduled tasks；「Main Bot — The only Main Bot. To hand the role to another Bot, use Main Bot on the Bots page. Change」；Chat background；Manage「Duplicate」。截图：04g-chief-details.png
  - Chief 建的 Scout 和手建的 Scribe：详情页结构相同，Label 空、Privacy「Private — Choose a working folder of its own first.」、Main Bot 一栏写「Can create and change Bots, and runs every group chat.」，Agent preset 同样是「DS Bot default (Standard)」。三个 bot 的 Agent preset 下拉都列出：DS Bot default (Standard)、Standard mode、PTC mode、Minimal mode、Creator mode，以及插件塞进来的两条中文项「dsh-superagent 执行器」「dsh-superagent 主 Session」。截图：04h-agent-presets.png（Agent presets 页）、04e-scribe-agent-preset-dropdown.png（Scribe 详情里的下拉）
- **Agent presets 页**：Built-in 四卡：Standard mode（✓ New task default）「Work with code, files, and information. Suitable for most tasks, with search, editing, terminal commands, and other tools available as needed.」、PTC mode、Minimal mode、Creator mode；Custom 两卡：「dsh-superagent 执行器 — dsh-superagent 的执行器 Session 专用，不供手动选择。前台命令超 5 秒转入后台，只含执行工作所需的工具。」「dsh-superagent 主 Session — …只含路由所需的工具。」两张卡都带「Set as new task default」「View configuration」按钮。
- **Settings 首次打开有 5 步引导**：气泡「Search settings 1 / 5 — Click here to search any setting, Bot, or model. — Skip / Next」，引导在时点页面上的卡片没反应，要先 Skip。Overview 页显示「Bots · 3 Group chats · 1」「Models 1 models LiteLLM (local)」「Connect 0 connected」「Tools 7 capabilities」「Last 7 days 435K tokens」「Scheduled tasks 0 active」。截图：04f-settings-overview-tour.png

## 5. 建 bot、群聊 @、并行任务（每步耗时）
- 让 Chief 建 bot：发「Create a bot named Scout that researches topics on the web and writes short fact sheets. Use the same model as you.」→ 先「On it… · 52s」（52 秒里界面只有这一行和计时），64 秒出原生卡「Created Scout」，**85 秒** Chief 说完：「Scout is ready — it's a web researcher that will dig into topics, cross-check facts, and deliver short fact sheets with sources. It runs on the same model as me. What should Scout research first?」期间右下角一直「Creating a Bot… · 1m 4s」。Scout 自带开场「Hi! I'm Scout — I research topics on the web and turn them into short fact sheets with sources. What should I dig into first?」模型自动继承。截图：05d-chief-on-it-52s.png、05e-chief-after-create.png
- 手建 bot：左上「+」（New…）→「Create new Bot / Create group chat / Add DSH Agent / Chief / Scout」→ 表单「Built-in engine | Local agent」、Look（20 个头像 + 调色盘，Shuffle / Upload photo / Library）、Name（占位 New Bot）、Model「glm-5.3-flash — LiteLLM (local) · Default — The Bot runs on this model. You can change it later in its details.」、Agent preset「DS Bot default (Standard) — The Bot runs on the default agent preset.」、Back / Create。**仍没有人设/不该做什么/是否开场字段**。填 Scribe → Create → 2.5 秒内进入 Scribe 会话，右侧自动打开它的 Settings 面板，开场「Hey! I'm Scribe — ready to help. What should I focus on: coding, docs, research, or something else?」。截图：05f-new-menu.png、05g-create-bot-form.png、05h-scribe-created.png
- 建群：「+」→「Create group chat」→「To: Choose the group admin」，列表里 Chief 已预选且带「Make admin」，下面 Scout、Scribe。点「Make admin」后列表顺序变了（多出「Create group chat」项），我按旧坐标点结果先加了 Scribe；逐个加完点「Create group chat」。**群没有名字字段**，建好后标题就是「You, Chief, Scribe, Scout」，Chief 头衔「Admin」。Chief 5 秒开场：「Welcome to the team space! You've got Scribe and Scout here with me — Scout digs up facts from the web, and I'll bring in Scribe's writing work when you want drafts or documents. What would you like this group to work on?」截图：05i-create-group-form.png、05l-group-created.png、05m-group-chief-opening.png
- 群里 @：手打「@Scout What is 2+2? Reply with just the number.」回车 → 发送成功，@ 渲染成带头像的「Scout」胶囊；Scout **2 秒**回「4」。侧栏预览「Scout：4」（全角冒号）。截图：05n-group-typed-mention.png、05p-group-scout-reply.png
- 并行任务：群里发「Team task, please run the two parts in parallel: make a folder named audit-task in the team workspace. @Scout: look up when the AppImage format was first released and write 3 short bullet facts with their source URLs into audit-task/scout-facts.md. @Scribe: write a 5-line plain-language explanation of what an AppImage is into audit-task/scribe-explainer.md. When both files exist, combine them into audit-task/summary.md and reply here with one line listing the three file paths.」
  - 12:17:50 发出。Scout 12:18:07（17 秒）开始，搜了两次、核对维基百科，12:18:50 写完 scout-facts.md（原生卡「1 file changed +9 audit-task/scout-facts.md」）。
  - **Scribe 直到 12:19:09 才开始**（比 Scout 晚 80 秒，此时 Scout 已经做完），12:19:39 回「Done — all three files are in place: …」总 **1 分 49 秒**。
  - 结论：**同时 @ 两个 bot，实际是串行**；Chief（Admin）全程没发言、没有派活卡。原生卡只有「Scout started on it」「Scribe started on it」「1 file changed」「2 files changed」。文件落在 home/DS Bot/audit-task/（= Team workspace），三个文件内容属实（klik 2004 → AppImage 2013，Simon Peter）。没有让 Chief 自己派活的路径（没 @ 直接下任务）本次没测。截图：06a-task-sent.png、06b-task-60s.png、06f-task-end.png

## 6. 插件在主路径上的可见痕迹
- 主路径（选模型 → Chief 开场 → 建 bot → 建群 → @ → 任务）**没有出现任何来自插件的卡片、消息或文字**；上面所有卡都是 DS-Bot 原生卡。
- /orchestrator/api/state：选模型前（17:11:33）和任务结束后（17:20:00）都是 200，键完全相同：setup / load / masterId / paused / health；load 都是 running=0 queued=0 maxWorkers=3；masterId=session-cf7f90cd-2a54-4179-a876-9a0737caba72 不变；health 十项全 ready（runtime「Orchestrator is ready」、tools「Every worker session has its required tools」、evals「No unavailable Eval in the last hour」…）。**没有任何字段随建 bot / 群任务变化。**
- 插件库 sa-state/orchestrator.sqlite 在任务后仍是 trigger=1 decision=1 disposition=1 ticket=0 effect=0 thread=1（与装完那一刻相同）。main.log 0 条 error，无 ValidationError / did not activate。
- 唯一「看得见」的插件痕迹在设置里：Models 页的「LiteLLM (local)」供应商、Plugins 页的 Superagent 条、Agent presets 页两条中文卡、Engine diagnostics 三条。

## 7. 完全退出再启动
- Browser.close → 0.5 秒退净（host.mjs=0）。再启动：「team window shown at ready + 786 ms」，进程起到页面可操作约 3.0–3.8 秒，输入框立刻可用（disabled=false，占位「Message Chief」），无弹窗。
- 数据：Chief 对话（含「Created Scout」卡）、群「You, Chief, Scribe, Scout」及全部消息、Scribe、Scout、模型选择（不再出现模型芯片）、Scribe 的名字都在；/orchestrator/api/state masterId 不变；telemetry.json usage=true errors=false 保持。第 4 项各页没逐页重开核对（时间到），只确认了 Model 列与 Agent preset 没被重置。截图：07a-after-restart.png

## 8. 浏览器模式（无界面引擎 + google-chrome --headless=new，窗口 1320x860）
- 退出应用后用 scripts/engine-host.mjs 起：**2 秒**写出 engine.url（端口 46161，文件 0600）；Chrome 打开 **1 秒**内全部数据到位（Chief、群、Scribe、Scout 都在）。
- 第 3 项：模型已选，不再有「Pick a model」步骤；直接可输入。第 5 项：打开群 → 手打「@Scout What is 3+3? Reply with just the number.」→ 发送 → **3.5 秒**回「6」，@ 胶囊、原生卡、侧栏预览和桌面版一致。并行任务没在浏览器模式重跑。
- 差别：没有更新框/隐私框/引导；视口 1320x717，侧栏更窄；设置入口（左下齿轮、插头）和语音按钮都在。
- 注意：engine-host.mjs 启动时必须自己带 DSH_LITELLM_API_KEY，否则模型不会出现（本次带了）。health-check.sh 在这个状态下：exit 0，「[1/4 引擎] processes=2 / [2/4 web] port=46161 code=401 / [3/4 面板] chief=OK cf7f90cd / [4/4 SuperAgent] orchestrator=ready masterId=cf7f90cd bind=CONSISTENT / RESULT: 全链健康」。截图：08a-browser-group.png、08b-browser-mention-sent.png、08c-browser-reply.png

## 9. 整体观感
- 破图：没看到。
- 错位：Scribe 详情面板里的 Agent preset 下拉太窄，选项说明互相重叠、被裁掉（04e-scribe-agent-preset-dropdown.png）。
- 中英文混杂：只有插件带来的两条 Agent preset（「dsh-superagent 执行器 / 主 Session」），描述写「不供手动选择」却给了「Set as new task default」按钮，并且出现在每个 bot 的 preset 下拉里（04h-agent-presets.png）。
- 侧栏预览用全角冒号「Scribe：4」「Scribe：Done — all three files …」（05p、06f）。
- Chief 首次建 bot 的 52–85 秒里界面只有「On it… · 52s」和「Creating a Bot… · 1m 4s」，没有进度说明（05d）。
- 误导性报错：没有。app.out 只有隔离环境导致的 DBus 噪声。

## 发现清单
| 编号 | 严重度 | 现象 | 复现 | 证据 |
|---|---|---|---|---|
| N01 | P1 | 群里同时 @ 两个 bot 要求并行，实际串行：Scout 12:18:07 开始，Scribe 12:19:09 才开始（Scout 已完成）；Chief 作为 Admin 全程不发言 | 第 5 项任务原样发一次 | 06b-task-60s.png、06f-task-end.png |
| N02 | P1 | 首启隐私框「Anonymous usage statistics」默认开，点 Continue 当即发出匿名日活上报（含 anon_id、app_version、os、features_active、bot_count_bucket） | 全新 home 首启 → 点 Continue → 看 .ds-bot/bot/telemetry.json recentSent | 01a-privacy-dialog.png |
| N03 | P1 | 安装器 next 提示不提 DSH_LITELLM_API_KEY；没有它插件装了也没模型（本次没复测无 key 场景，旧报告 F03） | 读 provision 输出 | provision.out |
| N04 | P2 | 插件塞进两个中文 Agent preset 到用户可见的预设页和每个 bot 的下拉里，写着「不供手动选择」却有「Set as new task default」 | Settings → Agent presets；Bot 详情 → Agent preset | 04h-agent-presets.png、04e-scribe-agent-preset-dropdown.png |
| N05 | P2 | 详情面板里 Agent preset 下拉文字重叠/裁切 | Bot 详情 → 点 Agent preset | 04e-scribe-agent-preset-dropdown.png |
| N06 | P2 | Chief 建 bot 85 秒，中间 52 秒只有「On it…」计时 | 第 5 项 | 05d-chief-on-it-52s.png |
| N07 | P2 | 手建 bot 点 Create 后右侧直接弹出该 bot 的 Settings 面板，新人会以为自己误触 | + → Create new Bot → Create | 05h-scribe-created.png |
| N08 | P2 | 建群必须先「Make admin」，点完列表重排，容易点错成员；群没有名字 | + → Create group chat | 05i-create-group-form.png、05l-group-created.png |
| N09 | P2 | Settings 首次打开的 5 步引导气泡挡住页面点击，要先 Skip | 齿轮 → Settings | 04f-settings-overview-tour.png |
| N10 | P2 | Plugins 页 / Engine diagnostics 的 Superagent 条目都没有版本号；描述仍是 GitHub 场景（= 旧 F07） | Settings → Plugins | 04a-plugins.png |
| N11 | P2 | health-check「[1/4 引擎] processes=2」把别的会话的引擎算进来（本次机上有另一个 /tmp/bot-demo-047/t-first/home 的引擎） | 同时有别人引擎时跑 health-check | 第 8 项输出 |
| N12 | P2 | Models 页「Local agents」扫的是真实机器 PATH（列出 /home/lingxufeng/.npm-global/bin/…），隔离 HOME 下也这样 | Settings → Models | 04b-models.png |

## 给 README 用的事实
- 弹窗序列：启动窗（Prepare the data folder → Start the local engine）→「Help improve DS Bot」（Turn all off / Continue；统计默认开、错误报告默认关）→ 主界面。0.4.7 没有更新框、没有 What's New（全新首启）。
- 菜单路径：左下齿轮 → Settings；左下插头 → Plugins；Settings → Models / Plugins / Agent presets；Plugins 页底 Advanced → Engine diagnostics → Plugin list；Bot 详情 = Settings → Team → 点 bot，或聊天标题胶囊。
- 模型按钮：「LiteLLM (local)」分组下的「glm-5.3-flash」胶囊（aria-label「glm-5.3-flash · LiteLLM (local)」），在 Chief 第一句话下面；选完约 7–11 秒出开场。
- 建群：「+」→ Create group chat → Make admin → 选成员 → Create group chat；群名默认「You, Chief, Scribe, Scout」。
- 耗时：首启 3.4 秒；安装器 10.7 秒；重启 3–4 秒；Chief 建 bot 85 秒；@ 回复 2–4 秒；浏览器模式 1 秒可输入。
- Team workspace = ~/DS Bot/（隔离 home 下就是 home/DS Bot/）。
- 启动口令里必须带 DSH_LITELLM_API_KEY；浏览器模式用 scripts/engine-host.mjs 时同样要带。

## F01–F12 复核表
| 编号 | 旧版现象 | 0.4.7 结论 | 变成什么 |
|---|---|---|---|
| F01 | 每次启动弹更新框、焦点在 Download | **没了** | 0.4.7 是最新版；换成了只弹一次的「Help improve DS Bot」隐私框（默认统计开） |
| F02 | Chief 开场只有文字没有选项卡 | **还在** | 「Hi! I'm your Main Bot — … What would you like the team to help with first?」无按钮 |
| F03 | 没带 key 时界面零提示 | **未复测**（本次全程带 key） | 装插件前的首屏是「I don't have a model yet」+「Sign in to DeepSeek」「Open settings to set up a custom model」 |
| F04 | Permissions 显示 Workspace、实际 danger-full-access | **变样了** | 详情页没有 Permissions 行，改随「Agent preset」走（DS Bot default (Standard)）；本次写文件都在 Team workspace 内且无权限弹窗，工作区外写入没测 |
| F05 | 手建 bot 只有余 Look/Name/Model | **还在** | 多了 Agent preset 和「Local agent」引擎页签，仍无人设字段 |
| F06 | 破图图标、[text](url) 外露、全角冒号、顶栏透出 | **部分还在** | 侧栏全角冒号「Scribe：4」还在；本次没有链接消息，破图/外露没复现；顶栏透出没注意 |
| F07 | 插件页显示 GitHub 场景描述、无版本号 | **还在** | 原文一字不差；Engine diagnostics 里也没有版本 |
| F08 | /orchestrator/api/state 没记账字段、无卡片 | **还在** | 键、masterId、health 全程不变；库计数 trigger=1 ticket=0 effect=0 |
| F09 | 浏览器模式落到空数据目录、没文档 | **变样了（有解）** | scripts/engine-host.mjs 起的引擎落到同一 home，Chrome 1 秒可用；要自己带 key |
| F10 | 群没名字、加完一个成员列表就关 | **部分还在** | 群仍叫「You, Chief, Scribe, Scout」、没有 #team；选择列表现在不关了，但多了「Make admin」和列表重排 |
| F11 | Scribe 编日期、Chief 说一致、回两条 | **未复现** | 本次 Scout 查到的日期有来源、无矛盾；Scribe 按要求一行回完 |
| F12 | 「Memory updated」徽标常驻；health-check 全机计数 | **还在** | 首启头像上仍有「?」徽标 + 「Memory updated」，Chief 活跃后变成绿点，但 DOM 里文字一直有；processes=2 仍按全机数 |

## 没做完的
- 没测「不带 key 启动」「让 Chief 自己派活（不 @ 直接下任务）」「浏览器模式重跑并行任务」「重启后逐页重开设置」「Scribe 人设写入后重启」。
- 第 4 项 Permissions 只核对了界面原文，没读 app/superagent/src/app/sessions.ts 里现在给 Chief 会话设的权限级别（该文件此刻被别的会话改着，git status 显示 M）。

## 清理结果
- 我起的进程：Xvfb 1971522、AppRun 1971707 / 2022815 / 2180399、engine-host 2193487（子进程 host.mjs 2193502）、Chrome 2193924，全部用 kill 单个 pid 结束；应用三次都是 Browser.close 优雅退出（0.5 秒内 host.mjs=0）。
- 收尾核对（12:26:28）：host.mjs 进程数 0（机器上另一个会话的 /tmp/bot-demo-047/t-first/home 引擎那时也已自行退出，没动它）；Xvfb :96 已杀；我的 chrome-profile 进程 0。
- 12:29 复查：host.mjs=0、Xvfb :96=0、我的 Chrome=0；我的 7 个 pid（1971522、1971707、2022815、2180399、2193487、2193502、2193924）全为 0。12:28 那次数到的 1 个 host.mjs 是别的会话的瞬时引擎，随后自行退出，我没动它。
- 只读核对：/home/lingxufeng/bot 的 git status 里有 M app/superagent/src/app/{http,master-id,runtime,sessions}.ts 和 ?? app/superagent/tests/b-permissions.spec.ts，都不是我造成的（我没写过仓库）。
- 凭证：网关 key 没打印、没落盘。**token 说明**：07-restart.log 和 08-browser-start.log 两份日志里各出现过一次团队窗口地址（含 ?token=…），已在文件里就地打码成 token=<redacted>；它也在我自己的工具输出里出现过一次，对应引擎已停，token 失效。报告和截图里没有 token。
- 产物：/tmp/bot-demo-047/audit047/（REPORT.md、shots/ 33 张、home/、sa-state/、各种 .out/.log/.mjs），共约 95M。
