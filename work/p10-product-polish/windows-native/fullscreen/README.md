# 成员电脑全屏与临时应用权限

[安装及操作指南](../START-HERE.md#全屏预览和接管) · [Linux 回放摘录](linux.txt) · [Windows 11 真机核对单](../WIN11-CHECK.md) · [独立窗口捕获证据](../media/README.md)

## 先看两条路径

1. 关闭电脑操控。进入成员电脑，取消一次选窗，再选一个自建的红色窗口，双击进入[全屏](window-expanded.png)。目标变蓝时预览必须同步变蓝。按 Esc，预览保留。再次全屏，点「结束预览」，原视频轨道必须变为 ended。
2. 在隔离测试团队启用原生 CU。检查[应用审批卡](denial.png)上的成员名、应用名和选项。选择「本次会话」并确认无永久授权。打开预览，测试[接管](preview-taken.png)、[交还](preview-returned.png)和[群内待审批](preview-pending.png)。跳转群聊后原视频轨道应结束，原问题仍待本人确认。查看或退出预览本身不会同意应用访问。

## 为什么需要改文案

在同一会话内授权、接管、交还后，第二次读取同一应用没有出现新的审批卡。核对 [DS Bot 0.4.15 的原生授权逻辑](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/ds-bot/src/host/computer/index.js) 和 [上游的会话持续性测试](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/ds-bot/test/computer.test.js)，确认 once 按成员、会话和应用记忆。中文旧标签「仅本次」容易被理解为只允许下一次点击。Windows 原生版将此选项显示为「本次会话」，用主按钮突出它。始终允许、完全访问仍需用户显式选择。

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

## 复现与边界

DS Bot 0.4.15、DSH 0.2.2-rc.5、Electron 44.7.0 和 CUA 0.28.0。图来自 Linux 隔离测试构建。界面中的 Windows 指原生套件。第一条路径是实际单窗口捕获，颜色由测试进程切换。第二条路径用标注 Synthetic preview 的画布提供预览视频，模型走本机回环，真正执行 DS Bot 宿主、原生 CU 审批、工具和状态切换。Linux 检查获批窗口图。Windows 托管作业另要求 Win32 目标回报确实收到后台点击。两条路径分开复验，仍需 Windows 11 硬件实测。

在仓库根目录运行。前两项需要已应用当前 Windows 原生适配的 Linux 隔离测试构建，第三项另需启用测试用 PTC 运行时。只使用独立测试环境。无头 Linux 需装 Xvfb、Fluxbox、xdotool、Tk 和 Playwright。

```sh
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/smoke.py /tmp/native-shots /path/to/test/dsbot --window-fixture
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/control_smoke.py /tmp/native-shots /path/to/test/dsbot
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/crew_smoke.py /tmp/native-shots /path/to/ptc-test/dsbot
```

Windows 由 [Native 工作流](../../../../.github/workflows/windows-native.yml) 在托管机以普通权限运行两套操控回放。退出前停止测试任务、撤销测试授权并关总开关，确认旧构建的临时授权语义后再用 R 回退。

## Windows 托管机上的结果

[ce617a20e 运行记录](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52412214543/job/162126814909) · [关键日志](windows.txt) · [应用审批](windows-denial.png) · [接管](windows-taken.png) · [交还](windows-returned.png) · [待审批](windows-pending.png)

Windows Server 2025 上运行实际桌面程序和 DSH。模型由回环服务驱动，预览视频用合成画面。接管期间读窗被拒，交还后仍限本次会话，关闭再开启成员或总权限后都需重新审批。群内返回审批卡没有提前截图或授权。获准后成员和群各收到一次 Win32 测试窗口的实际点击回执。[独立选窗测试](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52412214577/job/162126816970)另验实时画面。Windows 11 用户桌面仍待复验。
