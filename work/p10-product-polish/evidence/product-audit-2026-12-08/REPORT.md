# Hivebot（DS-Bot 0.3.8 + superagent 插件）首上手走查报告

走查时间 2026-12-08 10:44–11:23（约 38 分钟），仓库 HEAD cbcb8dc2，隔离 home /tmp/dsbot-trial/audit/home，Xvfb :97。全程只读，未改仓库。

## 结论
- 能上台，但有三个前提：每次启动先点 Not now（千万别回车）；启动命令必须带 DSH_LITELLM_API_KEY；不要指望开场有可点的选项。
- 最伤的 3 个：① 每次启动都弹更新框且焦点在 Download（已落后到 0.4.7）；② 权限显示 Workspace、实际放宽且 worker 写工作区外文件无提示；③ 安装后没带 key 时界面零提示 + 浏览器模式启动方式没文档（缺 DSH_HOME 就落到空数据目录）。
- 核心流程（装好→选模型→Chief 建 bot→手建 bot→建群→@→真任务→重启）纯操作约 12 分钟，其中等模型约 5 分钟；安装一圈（首启→退出→装→再启动）3 分钟，安装器本身 9.9 秒。

回归冒烟：exit=0；evidence: A3=PASS A3-reason=judged A4-worker=PASS A4-chief=PASS（/tmp/dsbot-trial/audit/fresh-boot.out）。

## 发现
| 编号 | 严重度 | 环节 | 现象和复现 | 证据 |
|---|---|---|---|---|
| F01 | P0 | 首次上手 | 每次启动（5 次）都弹「DS Bot 0.4.7 is out」，document.activeElement 是 Download（有焦点圈），Not now 不记忆。回车＝去下载。README 写的 0.3.10 已过时 | [F01-update-dialog-first-launch.png](</tmp/dsbot-trial/audit/shots/F01-update-dialog-first-launch.png>) [F01b-update-dialog-relaunch.png](</tmp/dsbot-trial/audit/shots/F01b-update-dialog-relaunch.png>) [F01c-update-dialog-after-restart.png](</tmp/dsbot-trial/audit/shots/F01c-update-dialog-after-restart.png>) |
| F02 | P1 | 选模型到开场 | Chief 开场只有一段文字，没有 Create a bot / Start a project / Just a question 按钮（悬停也没有），新人只能自己打字 | [F02-chief-opening-no-option-chips.png](</tmp/dsbot-trial/audit/shots/F02-chief-opening-no-option-chips.png>) |
| F03 | P1 | 安装 | 安装成功但进程没带 key：首屏只剩 Sign in to DeepSeek 等三个按钮，没有任何「LiteLLM / 环境变量」提示，排障全靠 README 自检命令 | [F03-nokey-first-screen.png](</tmp/dsbot-trial/audit/shots/F03-nokey-first-screen.png>)（装前装后一样） |
| F04 | P1 | 插件副作用 | Chief 详情页 Permissions 接入前后都显示 Workspace；但 app/superagent/src/app/sessions.ts:168 对 Chief 会话设 danger-full-access。真任务里 Scout/Scribe 往 /tmp/dsbot-trial/audit/task/ 写文件，全程没有任何权限请求 | [F04a-chief-details-after-install.png](</tmp/dsbot-trial/audit/shots/F04a-chief-details-after-install.png>) [F04b-chief-details-before-install.png](</tmp/dsbot-trial/audit/shots/F04b-chief-details-before-install.png>) [F04d-worker-wrote-outside-workspace-no-prompt.png](</tmp/dsbot-trial/audit/shots/F04d-worker-wrote-outside-workspace-no-prompt.png>) |
| F05 | P2 | 建团队 | 手动建 bot 只有 Look / Name / Model / Create，没有「怎么表现 / 不该做什么 / 是否开场」字段；点 Create 立刻生成并先发一句泛化开场白，人设只能事后在 Settings → Instructions 补 | [F05-create-bot-form-no-persona-fields.png](</tmp/dsbot-trial/audit/shots/F05-create-bot-form-no-persona-fields.png>) |
| F06 | P2 | 群聊/观感 | 消息里的链接前面是破图图标（站点图标加载失败）；侧栏预览原样露出 [text](url)；侧栏用全角冒号「Chief：」；顶栏半透明，滚动内容从标题胶囊后面透出 | [F06a-broken-link-icons-and-handtyped-mention.png](</tmp/dsbot-trial/audit/shots/F06a-broken-link-icons-and-handtyped-mention.png>) [F06b-group-unnamed-and-fullwidth-colon.png](</tmp/dsbot-trial/audit/shots/F06b-group-unnamed-and-fullwidth-colon.png>) |
| F07 | P2 | 插件页 | 显示为「Superagent — Watch one GitHub repository…」，描述的是 GitHub 场景，和它在 Hivebot 里干的事对不上；无版本号 | [F07-plugins-page-superagent-description.png](</tmp/dsbot-trial/audit/shots/F07-plugins-page-superagent-description.png>) |
| F08 | P2 | 插件接口 | /orchestrator/api/state 回 200/1244 字节，只有 setup、load、masterId、paused、health（全 ready），没有记账 / ticket 字段。本次全程没出现 candidate / receipt 卡片，无重复，Chief 没说 duplicate delivery；库里 trigger=2、decision=2、disposition=2、ticket=0、effect=0 | /tmp/dsbot-trial/audit/orchestrator-state-1.json、-2.json，orchestrator-copy.sqlite |
| F09 | P1 | 纯浏览器 | 直接起 host.mjs 不带 DSH_HOME、cwd、DS_BOT_APP 时落到另一个空数据目录（没模型、没团队）；GUI 实际传的是 main.mjs:592 那套环境。README 没写浏览器模式怎么起 | [F09-browser-mode-with-dsh_home.png](</tmp/dsbot-trial/audit/shots/F09-browser-mode-with-dsh_home.png>) [F09b-browser-mode-chat-reply.png](</tmp/dsbot-trial/audit/shots/F09b-browser-mode-chat-reply.png>) |
| F10 | P2 | 建群 | 群聊没有名字（显示「You, Chief, Scout」），没有 #team；加完第一个成员选择列表就关了，第二个容易漏加 | [F06b-group-unnamed-and-fullwidth-colon.png](</tmp/dsbot-trial/audit/shots/F06b-group-unnamed-and-fullwidth-colon.png>) |
| F11 | P2 | 真任务 | Scribe 没拿到资料就编出具体日期，和 Scout 查到的事实矛盾，Chief 汇总时说「两份一致」；要求只回一行时回了两条气泡 | [F04d-worker-wrote-outside-workspace-no-prompt.png](</tmp/dsbot-trial/audit/shots/F04d-worker-wrote-outside-workspace-no-prompt.png>) [F09b-browser-mode-chat-reply.png](</tmp/dsbot-trial/audit/shots/F09b-browser-mode-chat-reply.png>) |
| F12 | P2 | 杂项 | Chief 名下「Memory updated」徽标首启起常驻；scripts/health-check.sh 的「引擎 processes=2」按全机计数，把别人的引擎算进去 | /tmp/dsbot-trial/audit/health-check.out |

## 清单 1–10
1. 首次上手：启动窗 0.47 秒出现，引擎 1.9 秒，冷启 7 秒 / 热启 3 秒弹更新框，焦点 Download，Not now 不记忆；不带 key 首屏是「I don't have a model yet」+ 三个 DeepSeek 按钮。
2. 安装别扭处：必须先启动再完全退出才能装（否则 FAIL: skeleton missing）；key 要在进程环境里；无 FUSE 的机器得先解包；实测一圈 3 分钟，安装器 9.9 秒（构建已被回归预热，冷 clone 的 pnpm install 没测）。
3. 选模型：点 glm-5.3-flash 后先显示「Deep diving / Working out a plan…」，约 7 秒出开场，无报错。
4. 建团队：Chief 26 秒建好 Scout（原生「Created Scout」卡，模型自动继承 glm-5.3-flash），Scout 首屏有 A/B/C 选项卡；手动建的 Scribe 首屏正常，但见 F05。
5. 群聊：选择器 @Scout 能发出去、Scout 约 40 秒回答；手打 @Scout 发送后也发出去了并 10 秒得到「4」。上个月的静默丢弃没有复现。
6. 真任务：2 分 07 秒。Chief 用原生 Messaged Scout / Messaged Scribe 并行派活，自己核对两个文件后汇总，结果正确；没有插件卡片、没有重复；没有权限请求（见 F04）。
7. 插件副作用：权限显示接入前后都是 Workspace；插件页见 F07；state 接口见 F08；health-check 末行 RESULT: SuperAgent 就绪。
8. 重启：4 秒能输入；bot 列表、群聊、对话、模型选择、Scribe 人设都在；masterId 不变。更新框照弹。
9. 浏览器模式：带对环境后 1.6 秒可输入，聊天正常（约 5 秒回）；没有更新框。环境没带对见 F09。
10. 观感：布局干净、速度快、全程 main.log 无报错；界面英文，Chief/Scout 回英文，Scribe 按人设回中文。愿意当日常工具试用，但 F01、F04 不解决不敢放开用。

## 做得好
- 启动快：热启 2–4 秒可输入，浏览器模式 1.6 秒。
- 建团队顺：Chief 一句话建 bot、模型自动继承、新 bot 自带选项卡开场。
- 群聊 @ 两条路都通，手打 @ 的老问题已修。
- 真任务分工清楚：并行派活、逐个回报、最后核对文件再汇总，过程在 bot 会话里可展开回看。
- 持久化完整，退出干净（Browser.close 后无残留引擎）。

## 环境收尾
- 我起的引擎剩余 0，Chrome 已关，Xvfb :97 已清（bot-reap 按 pid）。
- /tmp/dsbot-trial 占 1.6G（squashfs-root 1.3G）。
- git status：?? work/phone-link/pair-qr.png 仍在；另有两处不是我造成的变动：HEAD 在 11:04 被别的会话从 cbcb8dc2 推到 fb3d4a88（reflog：p10/plan 上 commit 后 pull --ff-only，差异只有 work/p10-product-polish 文档）；11:22 多出 ?? work/p10-product-polish/evidence/base-eval-2026-12-08/（另一个评估任务在写）。我没跑任何 git 写命令。
- 事故（需你知悉）：我的 shell 继承了 DSH_HOME=/home/lingxufeng/.dsh，第一次裸起 headless 引擎（pid 1311434，11:12:29）把它带进去，往真实 ~/.dsh 写了东西。已停进程，并把 4 处新建路径挪到 /tmp/dsbot-trial/audit/leak-moved/（可原路挪回）：profiles/ds-bot、bot、sessions/--home-lingxufeng-.dsh-bot-workspace--、storages/session_projcache/sessions/session-2afc0ecb-….json。三个被原地重写的旧文件没动：~/.dsh/profiles/app-onboarding.patch.yml、goal.patch.yml、storages/workspace.json（后者还留一行指向已挪走的 ~/.dsh/bot/workspace）。明细见 /tmp/dsbot-trial/audit/leak-inventory.txt。Electron 的几次启动没受影响。
- 凭证：audit 产物里没有网关 key；三份原始日志里的 token= 已就地打码。
