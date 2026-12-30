# Windows Native · P0 与 P1 跟踪

[Ubuntu 两条完整操作链路复测](../ubuntu-first/README.md) · [三轮独立回执](../ubuntu-first/receipts.txt)。先验共用逻辑，Win32 与 WSL2 单独计。

2026-12-29 · [安装与回退](START-HERE.md) · [原生基线](../PLAN.md) · [对照表](../comparison/TRIAGE.md)

[c046d4747 的 Windows 原始回执和追加验证](parallel/c046d4747/README.md) · [本轮 17 项变更、回归和待验项](parallel/README.md) · [Windows 11 复测单](WIN11-CHECK.md)。下表保留此前各版的证据，不能替代本轮验证。

项目方反馈 Windows 11 初版已跑通。保留 DS Bot 0.4.15、原配 DSH 0.2.2-rc.5 和默认审批。先验证单项，跨环境结果分列。范围只含下列 17 项。电话指应用内语音，排除真实号码外呼。

[f2feb1e92 套件实测摘录](calls/full-kit.txt) · [Windows 原生两项](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52353437279) · [双平台适配与 20 轮回归](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52353437288)。这份 ZIP 的五项 CI 检查均通过。托管机使用 Windows Server 2025。模型、识别服务为本地替身，输入音频由测试生成。按下表单独核对 Windows 11 设备和外部账号。

| 编号 | 验收目标 | 进度 |
|---|---|---|
| P0-01 | 指定成员操作 Windows 测试应用，目标读回与请求一致 | [独立测试](calls/win32.txt)和[成员获批后的实际点击](calls/bot-receipt.txt)均由目标窗确认。[成员练习与回执](START-HERE.md#bot-practice)待 Windows 11 用户机复核 |
| P0-02 | 从成员打开电脑，选择窗口，实时预览、全屏与结束 | [随时结束预览](fullscreen/README.md#随时结束预览)、[Windows 入口](desktop/windows.txt)及[双平台实时画面](media/README.md)与[全屏接管](fullscreen/README.md)通过，菜单选择由测试代按 |
| P0-03 | 授权、拒绝、接管暂停、交还和撤权后阻止操作 | [小窗口接管](fullscreen/README.md#小窗口接管)、[按成员清除临时授权](fullscreen/README.md#清除一个成员的临时授权)、[Linux 隔离回放](calls/control.txt)及 [Windows 托管机](calls/bot-receipt.txt)通过 |
| P0-04 | Windows 五模型实调，Pstack 分派和复验交付 | [按群核对分工](pstack/ledger-linux.txt)、[分线路重试与群聊用量](pstack/route-linux.txt)、[Windows 五路检测](pstack/windows-model-check.png)、[本地派工](pstack/isolated.txt)和[群内派发到 Desktop 的审批回放](crew/README.md)通过，供应商未实调 |
| P0-05 | continual-learning、记忆确认、隔离和重启恢复 | [20 轮后首次自动复核、隔离和重启](pstack/burst-fixed.txt)通过，真实项目待验 |
| P0-06 | 语音聊天能转写、回答、朗读、打断和结束 | [合成音频及通话第二轮](calls/conversation.txt)与[本机识别](speech/README.md)通过，真实设备待验 |
| P0-07 | Bot 应用内来电，接听、拒绝、超时、挂断和记录 | [通话内追问](calls/followup.txt)、[来电回答及未接](#通话内回答提问)，[Windows 托管机来电与拒接通过](calls/windows-host.txt)，未验双向音频 |
| P1-01 | 每个成员有独立工作画面和浏览器 | [每成员一块离线 Linux 桌面](ISOLATED.md)，Windows 11 跨端启动待验 |
| P1-02 | Team / Private 切换及工作区共享与撤销 | [Windows 群目录](calls/bot-receipt.txt)、[来宾共享、冲突保护和恢复](activity/desks.txt)通过 |
| P1-03 | 两个 Bot 并行，窗口、权限与剪贴板互不干扰 | [两个 DSH 会话同时请求、审批隔离与文件读回](ISOLATED.md#双成员审批)及[并行复制与保存](activity/desks.txt)在 Linux 通过。原生 Windows 应用共用登录桌面 |
| P1-04 | Dashboard 创建、分配、更新、回到会话 | Windows 托管机通过 |
| P1-05 | Pages 协作、版本、冲突处理和共享撤回 | [隔离回放](pages/replay.txt)和 Windows 托管机通过，另验[跨语言编辑](pages/zh-replay.txt)与[刷新时退出](pages/exit-replay.txt)，[Windows 复验](pages/windows-exit.txt)。新增[私有纪要与版本独立保存](pages/minutes-linux.txt) |
| P1-06 | 全局屏幕指点提问，支持多屏缩放与取消 | [单窗口、托盘与草稿回放](media/README.md#单窗口指点提问)、双平台单屏及多屏选择单测通过，物理多屏待验 |
| P1-07 | 子 Agent 实时进度、异常归属与跳转 | 群派工与[DSH 子任务](children/README.md)分开显示。隔离桌面与 [Windows 托管机](children/windows.txt)的运行、失败、跳转和重启均通过 |
| P1-08 | 插件市场、授权、撤销、自动更新、失败回退 | [市场装卸、逐成员授权和真实 DSH 技能读取](market/README.md)已在 Linux 隔离桌面和 Windows 托管机回放，[真实 DSH 的安装、补丁失败恢复和重试](market/README.md#普通-dsh-包的补丁回放)在 Linux 隔离桌面和 [Windows 托管机](market/patch-windows.txt)通过。另验证固定的 [Rakazo 公开文本技能](parallel/c046d4747/public-preview.png)授权、撤销与移除。可执行包来自临时仓库，外部 DSH 包升级待验 |
| P1-09 | 会议日历、转写、总结与删除 | [月历](pages/zh-calendar.png)、[原文核对与独立纪要](pages/minutes-linux.txt)、删除与[本机听写保存和重启](speech/README.md)通过，真实会议待验 |
| P1-10 | 通知定位、动效和减少动态效果 | [前台提醒、来电去重、静音与后台回跳](notify/README.md)通过，Windows 11 横幅待验 |

## P1-01 至 P1-03 · 可选离线桌面

[准备和操作](ISOLATED.md) · [启动界面](activity/desk-optional.png) · [截图审批](activity/desk-ask.png) · [保存结果](activity/desk-save.png) · [成员 A](activity/guest-0.png) · [成员 B](activity/guest-1.png) · [日志](activity/desks.txt)

对照 Rakazo e1279b9 的 PRODUCT.md 第 56–69 行。Windows 原生入口继续保留，另由 WSL2 提供每成员一块独立的离线 Linux 屏幕、剪贴板、工作目录、VTE 终端和 WebKit 文件浏览。团队模式只共享 /work。没有共享在线登录态或各自独立的 Windows 系统。命令执行和原生浏览器仍属 DS Bot 另外的权限域。未把此项计为全量等价。

解压当前 ZIP 后按下文的临时宿主流程构建，运行 host/desk-probe.mjs 三遍，再在双 Xvfb 中用 desk_smoke.py 替换 smoke.py，去掉 --window-fixture。测试从成员面板启动，使用真实 DSH 和本地脚本模型请求截图、再请求输入，分别批准，保存后读取文件。随后通过两个并发请求同时启动两个独立进程，检查实际复制、粘贴、团队共享、过期写入拒绝和重开后的私有文件。断开和撤权另跑 node --test integrations/windows-native/desk-pool.test.mjs。V 的 Windows 调用层仍需在装好 Ubuntu-24.04 的测试机上复查。

## 套件复测

[原生版 11 组隔离回放](activity/kit-replay.txt)使用 f2feb1e92 的 ZIP 与 Linux 临时 Electron。首次预览已确认视频轨道关闭，测试用 Fluxbox 进程随后退出超时。限定清理本次进程后，按下文的双 Xvfb 方法重跑 smoke、control、team、voice、board、workspace、窄屏 workspace、pages、point、project 和 same-team --burst。协议替身和合成音频只用于测试，不写入发布配置。

## 成员电脑

- [中文接管回放](fullscreen/README.md#中文接管回放)。按中文版按钮核对权限、弹卡、接管、交还和撤权。

- [全屏、暂停和撤权](fullscreen/README.md)。预览和驱动权限分开。原生版「本次会话」沿用上游 once 的会话范围。停成员任务或关闭成员及全局访问会重置相应的临时允许。

- [打开面板](desktop/member.png) · [测试窗口](desktop/window.png) · [回放日志](desktop/isolated.txt)
- 在固定版上运行 `integrations/windows-native/renderer.py` 的 apply 后执行 app 的 npm run build。隔离测试使用同版本 Linux Electron 临时副本，放入构建的 ui/dist 和修改的 src/main.mjs、src/native-view.mjs。需在 PATH 提供 Fluxbox、wish、xdotool、Playwright 和 Xvfb。
- 执行 `bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/smoke.py /tmp/native-shots /path/to/isolated/dsbot --window-fixture`。在双 Xvfb 测试取消、重新选择、画面由红转蓝、结束后轨道关闭，另验麦克风拒绝时能打开并关闭语音界面。此测试没有 Windows 桌面、真实麦克风、模型或远程服务。
- 在仓库根目录运行 `node --test integrations/windows-native/native-view.test.mjs integrations/windows-native/models.test.cjs` 和 `python -IB integrations/windows-native/native_test.py`。检查来源、手势、禁止声音与并发选择、窗口变更和权限隔离。

## CU 插件缺失和恢复

[缺包提示](calls/cu-missing.png) · [同版插件恢复后](calls/cu-ready.png) · [Linux 回放](calls/candidates.txt)

Linux 隔离桌面，使用上面的临时宿主流程，在额外复制的一次性副本里移出应用 node_modules 下的 @deepseek-ai/dsh-experimental-computer-use-cua-driver-native 目录。将 smoke.py 换成 cu_availability_smoke.py，去掉 --window-fixture，在可执行文件路径后追加 missing。恢复该目录后以 ready 重跑。每次使用全新测试团队，开启开关，核对宿主状态与成员面板一致，最后关闭开关。未对真实工作目录做故障注入。

Windows 仅在一次性 GitHub 托管机安装 ZIP 后自动执行同一用例，同时在缺包和恢复两种情况下分别调用 D 的驱动检测。用例将插件原样放回，未在故障中重新联网安装。使用者遇到缺包请用 **I** 重建，不要自行移动或拷贝依赖。

## 通话内回答提问

[如何演示](START-HERE.md#演示应用内来电) · [来电回答](calls/call-review.png) · [朗读阶段](calls/call-spoken.png) · [30 秒未接](calls/call-missed.png) · [回放结果](calls/conversation.txt)

[Windows Server 2025 追问](calls/windows-followup.png) · [b6c1cd1c7 日志](calls/windows-followup.txt) · [托管任务](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52433440412/job/162198484129) · [Linux 连续追问截图](calls/call-followup.png) · [修复前后及回放命令](calls/followup.txt)。同一私聊中，新问题按编号进入原通话，选项或键盘回答时不录音。若上一条转写仍在路上，取消后丢弃晚到的结果。原问题被撤回时保留失效提示，不把已有草稿自动转给新问题。其他成员通话中来电仍记为忙线。

原有测试分别验证来电能进入语音，以及普通语音消息可请求朗读。DS Bot 0.4.15 中，普通消息使用 send，原问题的选项和自填答复使用 answer-question。此次将接听时的会话与问题编号传给语音面板，复用 QuestionView 和 answerQuestion。编辑后核对提交次数、原问题编号、模型收到的结构化答案和来电记录。提问与审批各走原生接口，来电不处理审批。此功能沿用停顿后整句识别和轮流说话，不提供双向同时开麦。

按上文和下文隔离测试步骤，在解压的当前 ZIP 构建 UI 后，分别运行 team_smoke.py 和 voice_smoke.py。后者会实等 30 秒，收到原问题后改写转写，核对单次答复、下一轮正常发言、无麦克风选项、撤回、延迟识别后挂断和未接记录。Windows 工作流直接使用安装后的同一套件。两侧使用临时团队、脚本模型、模拟识别和系统朗读回调，不涉及个人设备、付费模型或真实声音。

## 主动来电和审批

[Windows 审批卡](calls/windows-denial.png) · [接管状态](calls/windows-takeover.png) · [点击与撤权回执](calls/bot-receipt.txt)。5efc15438 在启动 Electron 与测试窗口前将测试进程自身的权限限定为普通完整性。Chief 被拒后没有图像和操作。Desktop 获旧版「仅本次」会话授权后，WinForms 确认收到点击。人工接管及关闭总开关后再次请求窗口均被拦截。审批卡里的 powershell.exe 是 CI 临时 WinForms 目标，接收者请只选自己打开的空白记事本。此轮独立 C 入口仍失败，后续改用 Win32 测试窗。

- [来电](calls/incoming.png) · [拒绝前](calls/denial.png) · [人工接管](calls/takeover.png)。在上述隔离桌面将 smoke.py 换为 team_smoke.py 或 control_smoke.py，去掉 --window-fixture。临时团队、脚本模型、实际 DS Bot 和 DSH。前者检验两次 ask_user、拒接后保留问题、接听进入语音、挂断和记录。后者验证 Chief 被拒后无图、另一成员获单次授权后取图、接管、交还、关闭，不在 Linux 测试点击。
- [Windows 驱动对照](calls/win32.txt)使用托管机自建 WinForms 和套件自建 Win32 两种窗口，分别确认目标接收点击。单独的驱动探针没有经过模型和授权界面。两种回放均未测试 Windows 11 用户机。

## Pstack 七人项目

[运行记录](pstack/isolated.txt) · [群聊回执](pstack/project.png)。固定版 DS Bot、配套 DSH、实际 Host API 和本地 OpenAI / Anthropic 协议测试服务。G 初始化独立团队，保留成员工作区限制，关闭电脑操控。测试模拟 Lead 决策，实际执行 PTC 的 delegate_work，逐一收到 Plan、Build 1、Desktop、Expert、Verify 的派工回执，检查五个模型和四个凭据归属。人工明确写入的群记忆在私聊查不到，重启引擎后群内可读。追加[自动记忆回放](pstack/learning.txt)，观察到群聊结束后发出的复核请求含 continual-learning 规则，测试服务返回一条长期偏好，群内实际存储、私聊不可见、重启仍可回读。未验证云端模型的自主决策、配额或提炼质量。

Linux 回放使用同版 Electron 临时副本，将固定源码的 host 恢复到 node_modules/ds-bot/src/host 后执行 pstack.stage(app,node,change)。程序目录应位于 /tmp 以外，否则工作区沙箱会隐藏运行时。按成员电脑步骤运行 project_smoke.py，去掉 --window-fixture。Windows 托管机在安装完 ZIP 后执行 python -X utf8 -IB integrations/windows-native/project_smoke.py native-shots。fixture 在新建目录将全部六个服务地址换成 loopback，只传测试占位值。可另运行 node --test integrations/rakazo/pstack-policy.test.mjs 检查写入范围与非项目群兼容。

## 动态与看板

- Windows Server 2025，第一版 [成员电脑](desktop/windows-member.png) 和 [操控权限](desktop/windows-control.png)，详见 [CI 摘录](desktop/windows.txt)。后续功能分开验证。
- Linux 双 Xvfb 和独立团队按上节方法回放 project_smoke.py 和 board_smoke.py。[运行中](activity/running.png) · [五个回执与跳转](activity/project.png) · [群任务看板](activity/board.png) · [结果](activity/replay.txt)。验证了实际工具回执、从其他私聊跳回结果群、减少动效、指定负责人、拖动、过期写入拒绝、评论及群聊导航。模拟模型没有验证自主判断。没有向真实用户发消息。
- [上游单测摘录](activity/upstream.txt)。在 0.4.15 的 app 下分别执行 node --test test/notifications.test.mjs 和 node --test test/bot-browser.test.mjs。临时副本的 ds-bot 使用 app/node_modules 解析依赖，运行 node --test test/voice.test.js test/speech.test.js test/speech-playback.test.js test/bot-browsers.test.js。共 83 项，使用模拟接口验证事件、语音处理和浏览器分区，无真实系统通知和麦克风。

## 屏幕选点与团队目录

- [共享目录](activity/shared.png) · [选择局部](activity/point.png) · [未发送草稿](activity/draft.png) · [隔离回放](activity/desktop-replay.txt)。在成员电脑的测试环境执行 workspace_smoke.py 和 point_smoke.py，不加 --window-fixture。分组试验在两个独立原生浏览器对同一 loopback 源持续读写 localStorage，检查每个页面只读回自己的标记。此项不代表 Windows 登录会话或系统剪贴板隔离。显示器选择另用 point.test.mjs 模拟缩放、负偏移、拔出与不明确的屏幕 ID。
- [Windows 托管机 b8221abf9](calls/windows-host.txt)。安装与 Doctor 在真实 Windows 加载实验插件和原生工具目录。私聊拒接、接听、结束以及拒绝访问的分支通过。会话授权后确实取到截图，点击未在五秒内得到目标回执，整项失败。另在隔离 Xvfb 追加 --x11-delivery，出现 SDK 报告点击成功但 Tk 测试窗无回执。不要自动重试点击。需进一步区分坐标、窗口遮挡、会话或提供程序拒绝。

## 文档和会议

- [版本恢复](pages/page.png) · [会议摘要](pages/meeting.png) · [实测](pages/replay.txt)。按成员电脑的隔离方法运行 pages_smoke.py。临时团队里的脚本模型实际调用 save_page 创建文档，用户修订后回读。另测旧版本写入拒绝、恢复成新版本、分享与撤销后 404、日程创建、文本摘录和删除。没有访问外部用户或开启麦克风。
- 复用 Rakazo 适配层的本地 Pages SQLite 与会话绑定，用户新建的独立文档不向 Bot 自动开放。此版支持文本协作，不执行 JSX。会议按本地时间排期，转写依赖原生语音服务，摘要仅摘录原文。

- [月历与纪要的隔离回放](pages/minutes-linux.txt)覆盖跨年、按日筛选、长文本定位、未保存放弃、重启后版本分离与慢刷新删除。按[安装教程](START-HERE.md#文档与会议)核对原文。合成语音通过内嵌识别器生成转写，未采集真实会议音频。

## 音频、插件和宿主回归

- [本机试说与来电答复](speech/README.md)用合成英语调用 DSH 内嵌识别，阻止团队设置变更后继续采集或转写。与下列固定文本回放分别记录。

- [语音面板](calls/speech.png) · [音频回放](calls/audio.txt)。依上文隔离环境运行 voice_smoke.py。拒绝物理麦克风，Web Audio 信号经真实录音、停顿检测和 WAV 编码，替换 ASR 并经本地模型回答，拦截系统朗读请求，验证打断、恢复和挂断后轨道释放。会议另测先同意再听写。未核对真人语音识别和扬声器输出。
- [DS Bot 0.4.15 测试摘录](activity/host-suite.txt)。Linux 临时源码树应用 renderer.apply 和已安装的 pstack.stage 宿主改动，在 ds-bot 下安装 dev/harness 锁定依赖。使用临时 HOME、断网、Node 24 和不预装 /usr/bin/npx 的测试环境，执行下列命令。791 通过，Finder 图标一项限 macOS 跳过。第一次直接跑缺少 testkit、jsdom，且测试假设 /usr/bin 无 npx，本次按项目 harness 方式重跑。自动记忆复核、重试与恢复、子代理状态、插件授权与回退均为单测。
- Hivebot 的自动补丁只在用户明确选择时调用原有插件更新事务，针对未启用的普通 DSH 包，同系列补丁且不自动启用。策略测试覆盖版本变更、启用竞态和离线拒绝。没有安装实际第三方插件或授权外部账号。
- C 测试窗口和 D 的区别见[自动安装与验证](START-HERE.md#computer-use)。Python 单测检查取消不启动驱动、没有目标确认时拒绝通过。

```bash
# DS Bot 临时测试树，ds-bot/ 下
npm run harness
DSH_HARNESS="$PWD/dev/harness" node --import ./test/harness-resolve.mjs --test --test-force-exit --test-timeout=120000 --test-concurrency=3 test/memory*.test.js test/computer*.test.js test/*plugin*.test.js test/*agent-activity*.test.js
# Hivebot 仓库根目录
node --test integrations/windows-native/*.test.mjs integrations/windows-native/*.test.cjs integrations/rakazo/pstack-policy.test.mjs
python -IB integrations/windows-native/native_test.py
```

## Windows CI 诊断

[前一轮失败摘录](calls/uipi.txt)。c3271869f 的安装、DSH 自检、拒绝和看板通过。目标窗以高完整性启动，普通权限 DSH 的后台点击被 Windows UIPI 拒绝。保留权限边界，托管机仅将专用 WinForms 测试窗降至 Medium，驱动和应用保持原样。夹具启动脚本 fixture-standard.ps1 不进 ZIP。目录页已显示所选目录，两个严格路径字符串检查未通过。改以实际文件身份和 Windows 规范路径核对，分开报告项目失败原因。

## 附加验证

- [Windows 普通权限测试窗口](calls/standard.txt)显示目标以 Medium 启动，独立驱动取得截图并收到点击回执。完整的 DS Bot 审批链路另记。
- [操作回放](activity/native-regression.txt)涵盖空 home 八个独立场景。接管期间和关闭总开关后再次调用窗口工具，确认无法取得画面。选择成员同步切换到其聊天，团队工作区的打开文件按钮切换至群，文件树出现仅在群目录存在的标记。两个成员浏览器都拒绝读取系统剪贴板、摄像头和麦克风的权限查询，未读取真实剪贴板。
- [五模型检测界面](pstack/model-check.png) · [协议回放](pstack/probe.txt)。收到用户确认后通过 DS Bot 的 provider-test 检测五条已配置路线。project_smoke.py 中的 HTTP 服务只监听 127.0.0.1，确认五种模型各收到一次 Hi，未使用云端服务。19 项 Node 测试包含改址、取消与限流回执。

## Windows 端到端验证与连续派工

[4df6ce25a 托管机日志](calls/native-applied.txt) · [群内五路派工](activity/windows-project.png) · [群任务](activity/windows-board.png) · [目录](activity/windows-shared.png) · [语音](calls/windows-speech.png) · [文档](pages/windows-page.png) · [会议](pages/windows-meeting.png)。Windows Server 2025 上 Pstack 建队、模拟模型、记忆和重启、看板、文档、合成音频与模拟语音识别通过。该轮独立 C 检查未收到点击、授权后目标访问被拒，窄屏展开浏览器后成员选择器折叠，故整轮失败。改用随安装版提供的 Node 运行 C，D 继续使用实际 Electron。测试进程在创建窗口前降至普通完整性，目录测试主动展开折叠栏。

- [20 份空团队](pstack/fresh20.txt)。4035dce74 套件解压打补丁，Linux 双 Xvfb 按上文步骤顺序执行 20 次 project_smoke.py。每个临时团队均为 7 人，五个真实 delegate_work 回执，五个本机模拟服务探针结果，一次宿主重启及记忆回读。
- [同一团队 20 轮](pstack/continuous.txt)。将 project_smoke.py 换为 [same-team.py](same-team.py)，沿用 quiet-replay 启动器及相同两个入参。首轮确认自动复核已写入，再轮流分配给五个成员。20 个不同的 resultSeq，每轮检查成员和群记忆，末尾重启验证。此处使用合成服务，不是 Windows 11 真人验收。
- [另一次快速连续发送](pstack/burst.txt)收回 20 条结果，未等到首轮偏好进入群记忆。该次测试服务只提交一次偏好，不会在复核中断后再次提议，不能从 20 条结果推断自动学习成功。
- [复现](pstack/burst-recheck.txt)与[修复后复验](pstack/burst-fixed.txt)。同一脚本加 `--burst`，首轮不等待写入。未修复时服务允许再次提议，仍未见该偏好。0.4.15 的 memory-review.js 在群内首个游标尚未写入时默认取末尾 6 行并覆盖最近一条用户消息。仅对受管 Pstack 项目群扩大到 120 行，原有外部消息过滤、敏感信息遮盖、禁用期间界线及请求预算均保留。修复后 20 轮快速连发收齐不同结果，空闲后一次复核，偏好进入群记忆，私聊不可见，重启后保留。模型仍为协议替身。

[1024 × 720 侧栏回放](activity/narrow.txt)验证两个折叠点均可重新打开成员选择器。[5efc15438 的两种驱动入口](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52352801585/job/161924535881)中独立 WinForms 点击成功，安装器环境停在 CU_STEP launch。改用 Python 创建带单一标准按钮的 Win32 窗口，关闭窗口不算成功。仅确认 [BN_CLICKED](https://learn.microsoft.com/en-us/windows/win32/controls/bn-clicked) 且控件句柄和 ID 匹配时返回回执。PowerShell 窗口仅用于托管机的第二套对照。

## P0-04 · 模型测试、分工与限流

[Windows 1024×720 切群失败](pstack/short-windows-before.png) · [隔离复现与修复日志](pstack/short-window.txt) · [同尺寸 Linux 修复后](pstack/short-linux-after.png) · [Windows 复验](pstack/short-win.txt)和[修复后截图](pstack/short-windows-after.png)。复制用量后返回选择器，外层滚动导致 DS Bot 自动关闭选项。现在只有成员列表滚动，选择器和底部操作保留。测试滚到 Verify，再复制、切换三个范围并核对记录。

本轮增加[单群筛选](pstack/ledger-scope.png)与[改用其他模型后的记录](pstack/ledger-other.png)。在 DS Bot 账本按小时汇总前，用当前群及历史分段的会话筛选。宿主未确认群 ID 时不展示单群数据。默认设置页和所有群聊汇总仍走原有逻辑。复制的记录只保留预设角色、已知线路、时间、范围类型及次数。[本机回放](pstack/ledger-linux.txt)在临时团队把 Expert 从 M4 切至 DS，第二个群调用一次，切回首群仍只见原来的 M4。两条线路均使用本地测试服务。

[检测与重试](START-HERE.md#可选的五模型在线检查) · [本地结果](pstack/route-linux.txt) · [派工用量](pstack/route-usage.png) · [M4 限流](pstack/route-limit.png) · [重试结果](pstack/route-check.png) · [凭据引用错误](pstack/route-blocked.png)

[4ffcf445c 的托管回放](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52428467350/job/162181741357) · [Windows 日志](pstack/route-windows.txt) · [群用量](pstack/windows-route-usage.png) · [限流](pstack/windows-route-limit.png) · [仅重试 M4](pstack/windows-route-check.png) · [错绑拦截](pstack/windows-route-blocked.png)。Windows Server 2025 使用本地脚本服务和临时凭据。

DS Bot 0.4.15 的 usageView 把群内会话记到成员 ID，小时记录按模型和用途区分。本次空团队中 Lead 发起任务，Plan、Build 1、Desktop、Expert 和 Verify 收到分派。Lead 与 Verify 分开统计，Scout 未参与。连接测试与记忆复核没有计入群聊。当时的面板汇总当天所有群，不声称单次任务成本，也不能验证服务商实际扣费。

初次注入 HTTP 429 时，内嵌 DSH 流式检测返回 RATE_LIMIT，未单列 status。现按结构化分类提示。先测五路，再单独重试 M4 一次。检查复制的六行结果均标 LOCAL，没有测试用密钥、原始错误、端口或对话。第二个空团队故意把 Expert 的凭据引用配给 Go，M4 和整批检查在发出前被拦截，HY 可单测。检查仅约束此面板，其他聊天仍按 DS Bot 当前配置运行。

在隔离的临时构建上按以下命令回放。模型服务只监听 127.0.0.1，测试在独立目录创建两个团队。使用真实 DSH 与 Pstack 工具，分派决定由脚本模型生成，真实自主派工和五条外部模型线路仍需接收者配置后核对。

```bash
node --test integrations/windows-native/models.test.cjs integrations/windows-native/route-check.test.mjs
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/project_smoke.py /tmp/pstack-shots /path/to/desktop/dsbot
```

Windows 托管测试从 Native 安装路径加载，执行 `python -X utf8 -IB integrations/windows-native/project_smoke.py native-shots`。真实服务请使用面板自测并在 [Windows 11 验收单](WIN11-CHECK.md) 中单列。

[Windows 609c35dfb 记录](pages/minutes-win-before.txt)覆盖[月历](pages/win-zh-calendar.png)、[摘要分组](pages/win-zh-minutes-review.png)与[核对原文](pages/win-zh-minutes-source.png)。首次跨进程回放在查找中文入口时超时。[dc41fa797 重启截图](pages/win-restart-en.png)为英文。[Windows 复测](pages/minutes-win.txt)中两次重启均成功读回文档，首次语音用例的应用启动超时，重跑通过。
