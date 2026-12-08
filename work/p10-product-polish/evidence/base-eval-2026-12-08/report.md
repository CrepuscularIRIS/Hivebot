# 基座差异评估：DS-Bot 0.3.8 → 0.4.7（2026-12-08，只读子代理 base-047-eval 的结题报告原文）

子代理的原始工作目录 /tmp/bot-demo-047（会被系统清，关键日志与截图已拷到本目录）。主会话复核过的点：0.4.7 AppImage 的大小与 sha256、host-port.json 的键、卸载后的 bundle 列表、provision / uninstall / health-check 日志尾部、三张截图（01、07、12）、上游仓库已迁到 Fei-Craft/DS-Bot 且许可证为 Apache-2.0（gh api）。

## 结论（三行）
1. v0.4.7（2026-12-04）仍是上游最新稳定版（latest.yml version 0.4.7；nightly 是 prerelease 且更旧）。安装器和插件在 0.4.7 上原样可用：provision --appimage / --app-dir 重跑 / uninstall 全部 exit 0，Chief 用我们的 LiteLLM 模型开场并回话，/orchestrator/api/state 200 且 masterId 正确，日志无 ValidationError / did not activate。0.3.8 的 home 不动配置直接换 0.4.7 启动也通过（原地升级）。
2. 真正会断的只有一处：dsh web: http://… 这行日志在 0.4.x 不再打印（打印它的 @deepseek-ai/dsh-web-app 已退出 bundle 列表），依赖它的三个脚本拿不到端口/URL：scripts/health-check.sh:14（实测 port= code=000，exit 1）、scripts/fresh-boot.sh:73-86、scripts/win-package/verify-overlay-linux.sh:63。端口可改读 ~/.config/DS Bot/host-port.json，已在活的 0.4.7 上验证可行。
3. 施工量主要是「脚本换取端口方式 + 版本钉死处改文案 + Windows 包重做」；产品代码（插件、模板、provision 逻辑）不用改。

## A. 0.3.8 → 0.4.7 上游差异 → 碰到我们哪条依赖点（ahead 4308 commits）
- v0.3.9：后台任务 task_*；记忆工具改名 bot_remember/bot_forget/bot_recall；MCP access 按客户端发 token。→ 无硬依赖（插件源码 grep 无引用）。
- v0.3.10：普通 Bot 不再带 create_bot/stop_bot/create_group/delete_group（只有 Main 带）；移除并行会话/会话切换（每 Bot 一条连续会话，自动换段）。→ 主 bot/TEAM_TOOLS 行为变了；插件读的 sessionId/openParts/segments 字段在 0.4.7 的 store 里仍在。
- v0.4.0（最大）：桌面改用自家前端 + 纯 host 引擎 dsbot-engine；bundle 列表 @deepseek-ai/dsh-web-app → dsbot-engine；DSH 0.2.2-rc.1 → rc.5；仓库迁到 Fei-Craft/DS-Bot；插件安全分级（env governance 等）。→ 碰骨架 bundles、install.ps1:72 手写骨架、dsh web 日志行、下载地址。env governance 没挡住 DSH_LITELLM_API_KEY（模型调用成功）。
- v0.4.2：修 DSH 插件 host 模式 uiSession.sessionStatus 注入崩溃。
- v0.4.3：Settings → Models 重做；插件列表挪到 Plugins → Advanced → Engine diagnostics。→ 只影响文档里的路径描述。
- v0.4.5：下线 task_* 与 /background；state.lock 收回前校验 pidStart；屏蔽 DSH subagent:identity（Bot 不再自称 lead）。→ bot/state.lock 路径未变；worker 自称行为需回归看一眼。
- v0.4.6：显出 Standard preset；Private Bot 隐藏 Make Main Bot。
- v0.4.7：团队默认 agent preset、/new-part；界面选模型不再改写 profile 默认值（#2939）→ 我们写的 agent-default-model 条目不会被 UI 覆盖，利好；Main Bot 协调规则更新；首次启动后弹 What's New。

## B. 骨架与运行时（0.3.8 实测基线 vs 0.4.7 解包）
- 资产：DS-Bot-0.4.7-linux-x86_64.AppImage，424,589,857 字节（0.3.8 为 389,242,876），sha256 9b6162a6e42b150586f9bb9537b7c0f0032bf5f5a753b024ce98cbf4f343cef0 与 release/SHA256SUMS 一致；下载 177 s，--appimage-extract 7 s，45076 项、1.4G。
- 首启骨架仍是同 4 个小文件、同形态（cordis.patch.yml 三行注释加 []，pnpm-workspace.yaml 逐字相同）。唯一差异：package.json 的 bundles 第 2 项 @deepseek-ai/dsh-web-app → dsbot-engine。
- node v24.21.0、pnpm 11.7.0（node_modules/pnpm/bin/pnpm.mjs）、yaml 2.9.1（resources/app/node_modules/yaml）、cordis 4.1.0：四者路径和版本都没变。@deepseek-ai/dsh 系 0.2.2-rc.1 → 0.2.2-rc.5，新增依赖 dsbot-engine@0.2.1。
- 新增物：首启弹「Help improve DS Bot」（匿名统计默认开）、.ds-bot/telemetry.json、profiles/office.patch.yml、main.log 不再有 [engine]/URL 行。

## C. 安装器逐项实测（隔离 home /tmp/bot-demo-047/home）
- 首启（Xvfb :98，CDP 9355，Browser.close 1 s 内正常退出）：通过（shots/01、02）。
- provision.sh <home> --appimage <0.4.7>：exit 0，识别「DS-Bot 自带 node v24.21.0 / pnpm 11.7.0」，装插件、注册 bundle、写 patch；profile 内无 profile-local 的 @deepseek-ai/dsh* 副本（workspace 里 autoInstallPeers: false），所以 0.4.7 新加的「shadowed bundles」检测不会触发。
- 重跑 --app-dir /tmp/bot-demo-047/squashfs-root：exit 0，up to date（幂等成立）。
- uninstall.sh --app-dir --purge-state：exit 0，骨架四文件复原、bundles 回到引擎 4 项。
- 仓库未被改动（安装器没有触发重建）。

## D. 插件存活（带 key）
- 模型按钮在：button.bt-model-chip，aria-label glm-5.3-flash · LiteLLM (local)（界面显示为分组「LiteLLM (local)」加芯片）。注意：JS .click() 选不上，真实鼠标事件才选上。
- 选上后 Chief 开场（11:01：「Hi! I'm your Main Bot — I'll run your Bot team…」）；发一句测试消息，Chief 回 PONG。
- fetch('/orchestrator/api/state', {headers:{'x-orchestrator-request':'1'}}) → 200，masterId: session-9c4c4b7d-…，health 全 ready；插件库 trigger=1 thread=1 decision=1，判定 ignore（监听 Chief 会话 → 评估链路通）。
- main.log 42 行，无 ValidationError / did not activate / superagent 报错；stdout 只有隔离环境导致的 DBus/GTK 噪声。
- health-check.sh 失败（原文）：[1/4 引擎] processes=2 / [2/4 web] port= code=000 / RESULT: 引擎/web 未就绪，exit 1。
- 原地升级模拟（home38：0.3.8 首启 → provision → Chief 开场 → 换 0.4.7 启动）：bundles 自动迁移为 [dsh-base, dsbot-engine, voice-input, ds-bot, dsh-superagent]，Chief 的 model: litellm/glm-5.3-flash 保留，masterId 不变，编排面 200。
- 待复核：一条消息出现两个 PONG 气泡，成因未定位（可能是合成的 Enter 键），需真人键盘再试。

## 升级施工清单
| # | 改哪里 | 做什么 | 估时 |
|---|---|---|---|
| 1 | scripts/health-check.sh:14 | 端口改读 $DSBOT_HOME/.config/DS Bot/host-port.json（已验证：GET / 401，带头取 state 200，不带 403）。升级来的 home 里 main.log 还留着 0.3.8 的旧行，tail -1 会误取 | 0.5 h |
| 2 | scripts/fresh-boot.sh:73-86、scripts/win-package/verify-overlay-linux.sh:63 | 单机起引擎不再打印 URL / token（host.mjs 只走 IPC）。可选：fork 加 IPC 接 {type:'ready',url}，或改用官方 ds-bot CLI / External API token。/api/bot 在页面上下文仍可用 | 2–4 h 含 A1–A4 重验 |
| 3 | scripts/win-package/install.ps1:72 | 手写骨架 bundles 的 @deepseek-ai/dsh-web-app 改 dsbot-engine | 10 min |
| 4 | scripts/win-package/build-win-package.sh:20-24、setup.bat:10,19、README.md | 换 DS-Bot-0.4.7-win-x64.exe（sha256 d07bc29336b4a44bc8578b01f1bf83d5cf8cac7ef3b362c44f97e4d880076e0e，363,747,294 字节）；仓库地址 Fei2411 → Fei-Craft | 0.5 h 加 Windows 机重验 1–2 h |
| 5 | README.md:20,28、scripts/dsbot-provision/README.md、runtime.sh、docs-public | 版本文案与报错提示里的 0.3.8；更新框一步改成 0.4.7 的首启弹窗（点 Turn all off、Got it） | 1 h |
| 6 | 回归 | 在 0.4.7 上重跑 fresh-boot A1–A4（TEAM_TOOLS 委派、worker 自称、双 PONG） | 2–3 h |

回退：安装器与版本无关（两版都通过）；升级前 cp -a 演示 home，回退 = 还原目录加换回 0.3.8 AppImage（旧 home 经 0.4.7 写过之后再回 0.3.8 未验证）。
