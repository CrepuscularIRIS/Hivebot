# Windows Native · P0 与 P1 跟踪

2026-12-28 · [安装与回退](START-HERE.md) · [原生基线](../PLAN.md) · [对照表](../comparison/TRIAGE.md)

项目方反馈 Windows 11 已跑通。保留 DS Bot 0.4.15、原配 DSH 0.2.2-rc.5 和默认审批。先验证单项，跨环境结果分列。范围只含下列 17 项。电话指应用内语音，排除真实号码外呼。

| 编号 | 验收目标 | 进度 |
|---|---|---|
| P0-01 | 指定成员操作 Windows 测试应用，目标读回与请求一致 | [Windows 测试窗确认点击](calls/windows-driver.txt)，Bot 在 Windows 待验 |
| P0-02 | 从成员打开电脑，选择窗口，实时预览、全屏与结束 | [Windows 入口](desktop/windows.txt)及 Linux 画面回放通过 |
| P0-03 | 授权、拒绝、接管暂停、交还和撤权后阻止操作 | [Linux 隔离回放](calls/control.txt)，Windows 待验 |
| P0-04 | Windows 五模型实调，Pstack 分派和复验交付 | [五路本地回放](pstack/isolated.txt)，未实调 |
| P0-05 | continual-learning、记忆确认、隔离和重启恢复 | 群记忆写入、隔离与重启回读已回放，自动学习待验 |
| P0-06 | 语音聊天能转写、回答、朗读、打断和结束 | 已接原生入口，未验音频 |
| P0-07 | Bot 应用内来电，接听、拒绝、超时、挂断和记录 | [Linux 来电回放](calls/team.txt)，未验双向音频 |
| P1-01 | 每个成员有独立工作画面和浏览器 | 待做 |
| P1-02 | Team / Private 切换及工作区共享与撤销 | 待做 |
| P1-03 | 两个 Bot 并行，窗口、权限与剪贴板互不干扰 | 待做 |
| P1-04 | Dashboard 创建、分配、更新、回到会话 | 隔离桌面通过，Windows 待验 |
| P1-05 | Pages 协作、版本、冲突处理和共享撤回 | 待做 |
| P1-06 | 全局屏幕指点提问，支持多屏缩放与取消 | 待做 |
| P1-07 | 子 Agent 实时进度、异常归属与跳转 | 群内派工实时状态和跳转回放通过，独立子代理待验 |
| P1-08 | 插件市场、授权、撤销、自动更新、失败回退 | 待做 |
| P1-09 | 会议日历、转写、总结与删除 | 待做 |
| P1-10 | 通知定位、动效和减少动态效果 | 原生通知单测与减少动效回放通过，系统通知待验 |

## 成员电脑

- [打开面板](desktop/member.png) · [测试窗口](desktop/window.png) · [回放日志](desktop/isolated.txt)
- 在固定版上运行 `integrations/windows-native/renderer.py` 的 apply 后执行 app 的 npm run build。隔离测试使用同版本 Linux Electron 临时副本，放入构建的 ui/dist 和修改的 src/main.mjs、src/native-view.mjs。需在 PATH 提供 Fluxbox、wish、xdotool、Playwright 和 Xvfb。
- 执行 `bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/smoke.py /tmp/native-shots /path/to/isolated/dsbot --window-fixture`。在双 Xvfb 测试取消、重新选择、画面由红转蓝、结束后轨道关闭，另验麦克风拒绝时能打开并关闭语音界面。此测试没有 Windows 桌面、真实麦克风、模型或远程服务。
- 在仓库根目录运行 `node --test integrations/windows-native/native-view.test.mjs integrations/windows-native/models.test.cjs` 和 `python -IB integrations/windows-native/native_test.py`。检查来源、手势、禁止声音与并发选择、窗口变更和权限隔离。

## 主动来电和审批

- [来电](calls/incoming.png) · [拒绝前](calls/denial.png) · [人工接管](calls/takeover.png)。在上述隔离桌面将 smoke.py 换为 team_smoke.py 或 control_smoke.py，去掉 --window-fixture。临时团队、脚本模型、实际 DS Bot 和 DSH。前者检验两次 ask_user、拒接后保留问题、接听进入语音、挂断和记录。后者验证 Chief 被拒后无图、另一成员获单次授权后取图、接管、交还、关闭，不在 Linux 测试点击。
- Windows 驱动探针限定 GitHub 托管机自建的 WinForms 测试窗，确认目标接收点击。单独的驱动探针没有经过模型和授权界面。两种回放均未测试 Windows 11 用户机。

## Pstack 七人项目

[运行记录](pstack/isolated.txt) · [群聊回执](pstack/project.png)。固定版 DS Bot、配套 DSH、实际 Host API 和本地 OpenAI / Anthropic 协议测试服务。G 初始化独立团队，保留成员工作区限制，关闭电脑操控。测试模拟 Lead 决策，实际执行 PTC 的 delegate_work，逐一收到 Plan、Build 1、Desktop、Expert、Verify 的派工回执，检查五个模型和四个凭据归属。人工明确写入的群记忆在私聊查不到，重启引擎后群内可读。未验证云端模型的自主决策、真实配额或自动记忆提炼。

Linux 回放使用同版 Electron 临时副本，将固定源码的 host 恢复到 node_modules/ds-bot/src/host 后执行 pstack.stage(app,node,change)。程序目录应位于 /tmp 以外，否则工作区沙箱会隐藏运行时。按成员电脑步骤运行 project_smoke.py，去掉 --window-fixture。Windows 托管机在安装完 ZIP 后执行 python -X utf8 -IB integrations/windows-native/project_smoke.py native-shots。fixture 在新建目录将全部六个服务地址换成 loopback，只传测试占位值。可另运行 node --test integrations/rakazo/pstack-policy.test.mjs 检查写入范围与非项目群兼容。

## 动态与看板

- Windows Server 2025，第一版 [成员电脑](desktop/windows-member.png) 和 [操控权限](desktop/windows-control.png)，详见 [CI 摘录](desktop/windows.txt)。后续功能分开验证。
- Linux 双 Xvfb 和独立团队按上节方法回放 project_smoke.py 和 board_smoke.py。[运行中](activity/running.png) · [五个回执与跳转](activity/project.png) · [群任务看板](activity/board.png) · [结果](activity/replay.txt)。验证了实际工具回执、从其他私聊跳回结果群、减少动效、指定负责人、拖动、过期写入拒绝、评论及群聊导航。模拟模型没有验证自主判断。没有向真实用户发消息。
- [上游单测摘录](activity/upstream.txt)。在 0.4.15 的 app 下分别执行 node --test test/notifications.test.mjs 和 node --test test/bot-browser.test.mjs。临时副本的 ds-bot 使用 app/node_modules 解析依赖，运行 node --test test/voice.test.js test/speech.test.js test/speech-playback.test.js test/bot-browsers.test.js。共 83 项，使用模拟接口验证事件、语音处理和浏览器分区，无真实系统通知和麦克风。
