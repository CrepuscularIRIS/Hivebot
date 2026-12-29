# 成员电脑全屏与临时应用权限

[安装及操作指南](../START-HERE.md#全屏预览和接管) · [Linux 回放摘录](linux.txt) · [Windows 11 真机核对单](../WIN11-CHECK.md) · [独立窗口捕获证据](../media/README.md)

## 先看两条路径

1. 关闭电脑操控。进入成员电脑，取消一次选窗，再选一个自建的红色窗口，双击进入[全屏](window-expanded.png)。目标变蓝时预览必须同步变蓝。按 Esc，预览保留。再次全屏，点「结束预览」，原视频轨道必须变为 ended。
2. 在隔离测试团队启用原生 CU。检查[应用审批卡](denial.png)上的成员名、应用名和选项。选择「本次会话」并确认无永久授权。打开预览，测试[接管](preview-taken.png)、[交还](preview-returned.png)和[群内待审批](preview-pending.png)。跳转群聊后原视频轨道应结束，原问题仍待本人确认。查看或退出预览本身不会同意应用访问。

## 中文接管回放

[设置](zh-permissions.png) · [应用审批](zh-denial.png) · [等待首帧](zh-starting.png) · [正常预览](zh-live.png) · [接管后](zh-blue.png) · [隔离实测](zh-linux.txt)

| 在哪里看 | 应有的内容 |
|---|---|
| 设置 → 工具 → 电脑操控 | 「允许 Bot 使用电脑」默认关闭。仅在空白测试桌面开启，测试成员选「后台操作」。 |
| 电脑 → 选择成员 → 进入电脑 | 状态为「就绪 · 后台操作」。临时授权数按会话计算。 |
| 访问应用前 | 核对成员和应用，选择「拒绝」或「本次会话」。勿点「一直允许」「完全权限」。 |
| 自己接管 | 点「我来操作」后状态为「你在操作」。本机预览持续，Bot 不能读取目标。 |
| 结束 | 「交还」恢复原权限。「清除」撤销成员临时允许。最后关总开关。 |

[2cc856420 Windows 托管机](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52450688714/job/162255788498)的英文与中文操控步骤均通过。[点击回执及接管记录](win-zh.txt) · [接管前](win-zh-live.png) · [接管后](win-zh-blue.png)。同一作业后续的文档刷新测试失败，见[修复记录](../pages/exit-replay.txt)。

Linux 在下方 control_smoke.py 命令末尾追加 `--zh`。Windows 托管机另启 `-ChineseReplay`。仅测试团队设置简体中文并重新加载界面。两种语言各用一个空白配置。测试不点击长期授权和完全权限。

同一轮还查到[文档和会议入口固定为英文](../pages/zh-before.png)。用下方隔离方式运行 pages_smoke.py，不加其他选项，先在英文界面保存，再切换到中文。复验[会话文档第 3 版](../pages/zh-page.png)与[会议摘录](../pages/zh-meeting.png)，对照[回放日志](../pages/zh-replay.txt)。日期输入控件沿用操作系统格式，会议按本地时间核对。

## 随时结束预览

[旧版 Windows 截图](windows-compact-live.png) · [Linux 复现](dock-before.png) · [修复后](dock-live.png) · [历史末尾](dock-handoff.png) · [接管后画面变化](dock-blue.png) · [全屏](dock-full.png) · [Linux 日志](dock-linux.txt)

2591ca11b 的 [Windows Server 2025 回放](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52444498975/job/162235374819)中，原生操控按钮已固定，预览按钮仍随内容滚动。1024 × 600 时「结束预览」只露出上缘。Linux 在 1024 × 540 复现。按钮边界在视口内，但四角向内 6 像素的命中测试失败。上轮[托管机日志](windows-compact.txt)、[交还](windows-compact-handoff.png)和[群审批](windows-compact-pending.png)使用合成视频，点击由 Win32 窗口确认。

1. 开始采集后，固定栏显示「结束预览」。加载时可直接停止，画面就绪后可全屏。测试人为推迟播放完成，停止后核对旧轨道结束，再开新流，放行上一次播放，核对新轨道不受影响。
2. 滚到记录末尾，检查预览与操控的四个按钮都可点击。接管后让目标窗口从红色变成蓝色，确认是同一条视频轨道。交还后结束预览，验证原生 CU 审批仍有效。
3. 关闭操控总开关，在全屏预览期间关掉选中的窗口。Linux 真实选窗测试要求退出全屏、释放视频并恢复选窗入口。
4. Windows 的单成员回放在一次性托管机启动已安装程序。测试入口仅匹配子进程 PID 对应的唯一标题，代按选窗菜单。真实 WinForms 按钮先接收一次获批的后台点击，再由测试进程自行变色。测试模型走本地回环。群审批仍用合成预览。自动选窗入口不进安装包，Windows 11 的人工选窗、系统缩放及多屏仍需另验。

## 小窗口接管

[修复前](compact-before.png) · [实时预览](compact-live.png) · [滚动到底后接管](compact-handoff.png) · [全屏状态](compact-full.png) · [回归结果](compact-linux.txt)

在 1498e0a48 的 Windows 托管机[成员截图](windows-access-member.png)里，停止和接管按钮下半部被截断。Linux 隔离环境重现了 1024 × 600 下打开预览后按钮完全不可见的情况。此时两个按钮的上边缘都在第 826 个像素。普通点击自动化会先滚动到按钮，所以旧用例仍能通过。

成员电脑现在把 DS Bot 的控制状态和按钮放在固定底栏，预览、文件夹与操作历史独立滚动。仍由原生 ComputerView 处理停止、接管和交还。测试先检查按钮边界及四角向内 6 像素处的命中结果，再点击，核对接管状态、滚动位置和视频轨道。群审批和全屏也复用同一检查。

在下方 control_smoke.py 命令后加 `--live-preview --guest-switch` 可在双 Xvfb 上使用真实选窗。两块测试屏与日用桌面隔离。Electron 菜单由脚本选择自建窗口，接管期间窗口进程把红色改为蓝色，测试读取视频像素并核对轨道身份。2591ca11b 的 Windows 托管机成员控制用例使用合成预览和实际 Win32 点击，另由[媒体组件用例](../media/README.md)核对真实捕获。窗口尺寸由 Chromium 模拟，需另测物理屏幕、系统缩放和人工选窗。

## 清除一个成员的临时授权

[1498e0a48 Windows 托管机](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52439084531/job/162217369841) · [Windows 日志](windows-access.txt) · [Windows 全屏](windows-access-full.png) · [成员侧栏](access-member.png) · [全屏入口](access-full.png) · [双成员回放与宿主测试](access-linux.txt)

1. 在测试团队为 Desktop 和 Observer 分别审批同一应用，均选「本次会话」。打开 Desktop 的电脑。临时授权旁的数字是有临时允许的会话数，一个会话允许两个应用仍计为 1。
2. 点「清除」。Desktop 当前电脑操作和待审批请求取消，旧卡不能再批准。它在私聊和群聊里的临时应用授权都被清掉。聊天任务没有收到停止指令，预览可以继续，若已接管仍需手动交还。
3. 分别让两个成员再读同一窗口。没有长期授权时 Desktop 应重新弹卡，Observer 可以沿用自己原会话的授权。长期允许、拒绝记录、原有权限级别保留。若要禁止后续操作，请在操控权限中关闭成员访问。
4. 将 Desktop 切换到独立桌面时，成功启动后清掉该成员的 Windows 临时授权。停止独立桌面不会恢复旧授权。启动失败或重复启动不会触发清理。

[DS Bot 的电脑控制](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/ds-bot/src/host/computer/index.js)负责审批、取消已放行的操作和释放输入。Hivebot 在本机成员页加入计数与清除入口，经桌面专用接口调用取消逻辑，跳过停止聊天的步骤。已经发生的点击、输入或已交给模型的截图无法撤回。

## 为什么需要改文案

在同一会话内授权、接管、交还后，第二次读取同一应用没有出现新的审批卡。核对 [DS Bot 0.4.15 的原生授权逻辑](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/ds-bot/src/host/computer/index.js) 和 [上游的会话持续性测试](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/ds-bot/test/computer.test.js)，确认 once 按成员、会话和应用记忆。中文旧标签「仅本次」容易被理解为只允许下一次点击。Windows 原生版将此选项显示为「本次会话」，用主按钮突出它。「一直允许」「完全权限」仍需用户显式选择。

| 操作 | 自动核对 |
|---|---|
| 拒绝 | 模型收不到截图，目标没有点击回执 |
| 结束预览 | 视频轨道关闭，电脑操控总开关和成员权限不变 |
| 我来操作 → 交还 | 接管时新读取被拒，交还后原会话可继续使用同一应用 |
| 成员关闭再开启 | 本成员重新请求时必须再次出现原生审批，授权前无新截图 |
| 全局关闭再开启 | 旧的临时允许失效，同一应用再次弹卡 |
| 停止成员任务 | 清除该成员的临时允许。再请求时出现审批，等待审批时停止任务会取消请求并保留本机预览 |
| 从全屏前往审批或操控权限 | 退出全屏，停止视频。审批仍由原会话裁决 |

实现保留 DS Bot 的 ComputerView、原生权限级别、控制按钮事件及工具调用。Hivebot 扩展全屏范围、处理视频释放、解释授权时限，并在原生宿主的停止、关闭及驱动撤回逻辑中移除临时允许。该清理只匹配 once，保留 deny 与长期授权。需要撤销长期授权时，另到成员设置逐项撤销。

## 宿主回归

在隔离的 DS Bot 0.4.15 源码测试副本中，使用本轮安装套件处理过的 `ds-bot/src/host`。准备上游测试 harness，从该副本的 `ds-bot` 目录用 Node 24 运行以下命令，将最后一个参数改为 Hivebot 仓库中的测试文件绝对路径。该用例用临时团队和模拟提供程序，检查旧卡、拒绝、接管和已保存的应用权限。另在下方 control_smoke.py 命令末尾加 `--guest-switch` 可实测 Linux 来宾桌面切换，需已具备[来宾环境](../ISOLATED.md)。

```sh
node --import ./test/harness-resolve.mjs --test /path/to/Hivebot/integrations/windows-native/access_host_smoke.mjs
```

## 复现与边界

DS Bot 0.4.15、DSH 0.2.2-rc.5、Electron 44.7.0 和 CUA 0.28.0。Linux 隔离测试构建的界面中 Windows 指原生套件。下面前两条命令使用真实单窗口捕获，第三条用合成预览。测试团队使用回环模型，实际执行 DS Bot 宿主、原生 CU 审批、工具和状态切换。Linux 检查获批窗口图，Windows 托管作业另要求 Win32 目标确认收到后台点击。

在仓库根目录运行。前两项需要已应用当前 Windows 原生适配的 Linux 隔离测试构建，第三项另需启用测试用 PTC 运行时。只使用独立测试环境。无头 Linux 需装 Xvfb、Fluxbox、xdotool、Tk 和 Playwright。

```sh
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/smoke.py /tmp/native-shots /path/to/test/dsbot --window-fixture
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/control_smoke.py /tmp/native-shots /path/to/test/dsbot --live-preview --guest-switch
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/crew_smoke.py /tmp/native-shots /path/to/ptc-test/dsbot
```

Windows 由 [Native 工作流](../../../../.github/workflows/windows-native.yml) 在托管机以普通权限运行两套操控回放。退出前停止测试任务、撤销测试授权并关总开关，确认旧构建的临时授权语义后再用 R 回退。

## Windows 托管机上的结果

[ce617a20e 运行记录](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52412214543/job/162126814909) · [关键日志](windows.txt) · [应用审批](windows-denial.png) · [接管](windows-taken.png) · [交还](windows-returned.png) · [待审批](windows-pending.png)

Windows Server 2025 上运行实际桌面程序和 DSH。模型由回环服务驱动，预览视频用合成画面。接管期间读窗被拒，交还后仍限本次会话，关闭再开启成员或总权限后都需重新审批。群内返回审批卡没有提前截图或授权。获准后成员和群各收到一次 Win32 测试窗口的实际点击回执。[独立选窗测试](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52412214577/job/162126816970)另验实时画面。Windows 11 用户桌面仍待复验。
