# Ubuntu 先验，Windows 分项复测

2026-12-29（纽约） · [PR #169](https://github.com/CrepuscularIRIS/Hivebot/pull/169) · [两套基线](../PLAN.md) · [P0 / P1 清单](../windows-native/GOAL.md) · [Windows 11 复测单](../windows-native/WIN11-CHECK.md)

本轮从 1ad645a73 取代码，只新增测试和验收记录。没有安装到日用系统，未更换发布包。Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K、DS Bot 0.4.15、Electron 44.7.0、CUA 0.28.0。每个场景在临时 HOME 和隔离 Xvfb 内执行，禁用宿主总线和音频。DS Bot 提供会话、成员工具、权限和实际执行引擎，Hivebot 适配 Pstack、独立桌面、Rakazo 功能和回放。

## 建议展示的两件事

1. **Linux Local 4，DSH 0.3.0-rc.5**。从本轮 Local ZIP 提取代码，用缓存的固定版上游和依赖重新构建。[三栏入口及 Hive Desk](local4.png)可用。群里中文点名后，审批一次，DSH 通过原生 CUA 点击、输入、回车和保存，找到新文件并交付。[群里只有一张文件卡](delivery.png)，重启后[同一份 Markdown 仍可打开](reopened.png)。本场景含前一组双人同名文件测试，共 13 次工具调用，重启未重复执行。详见[构建、自检和实走记录](checks.txt)。
2. **原生版共用逻辑在 Linux 上运行，DSH 0.2.2-rc.5**。Pstack 的 Lead 派给 Desktop。由测试脚本在 Hive Lab 对截图、输入、再截图、[点击保存](approve-save.png)、[查看结果](saved.png)分别选择仅此一次。五个旧请求号重放都被拒绝。保存前磁盘没有该随机文本，保存后 notes.txt 与群里文本一致，[Activity 只有一条完成记录](team-result.png)。关闭并重开独立桌面后仍能读回文件。见[三轮记录](receipts.txt)。

桌面操作、文件读回、审批状态和 DSH 调用来自运行中的程序。模型由本机回环脚本指定工具和回复，审批按钮由 Playwright 代按。结论只覆盖确定性路径，未验证外部模型自行规划、实际收费或人工独立安装。

## 怎样判定 Computer Use 操作成功

[私聊拒绝](direct-denied.png)没有产生截图或目标事件。随后从群里另行派工，[确认群审批](crew-consent.png)后，CUA 在隔离 X11 前台执行一次点击。只有测试窗口在 (152,95) 收到鼠标左键释放时才生成随机码。Desktop 从新一次窗口列表读码，[群回复](crew-reply.png)必须与子进程独立报告一致，最后撤销临时权限。脚本只为临时 Desktop 选择前台，未修改 Chief、产品默认权限或 Windows 的后台路径。审批期间的全屏预览使用测试画布，真实窗口视频另由 smoke.py 核对。

[驱动对照](driver.txt)中 Tk 前台 5/5 收到事件，另一类单层 Xlib 窗口后台 0/3 收到事件。两者均可能返回 effect=unverifiable。窗口类型和投递模式同时变化，不能由此判断根因。保留后台输入未确认这一限制，不自动切换到前台。常规 crew_smoke.py 的 Linux 分支只改变窗口标题，新的 --x11-click 分支单独要求真实点击回执。

## P0 / P1 回归

| 编号 | 在 Ubuntu 核对的内容 |
|---|---|
| P0-01 至 03 | 拒绝、审批、预览、全屏、接管和交还、点击、撤权，11 组不安全环境在输入前被拒绝 |
| P0-04 至 05 | [五路本地模型用量](usage.png)、M4 模拟限流后单独重试、错绑拒绝、派工与重启记忆隔离 |
| P0-06 至 07 | 合成录音、打断、挂断后迟到结果、接听、拒绝、超时、键盘回答 |
| P1-01 至 03 | [两个并行会话](review.png)、错位审批拒绝、浏览器存储、剪贴板、共享目录、私有文件及过期写入 |
| P1-04 至 07 | 看板分配与评论、文档冲突、选窗取消与手动发送、子任务失败隔离和重启 |
| P1-08 至 10 | DSH 技能装卸、[补丁回退](rollback.png)、月历、纪要、静音、提醒定位和减少动效 |

[17 组 Electron 脚本](desktop.txt)均退出成功。组数与验收项没有一一对应关系。Local 4 构建测试 252 + 605 项通过，另跳过 Windows kernel32 一项。原生版 Node 79、Python 9、插件宿主 4 项通过。另有独立复核的 18 项策略与线路、7 项记忆检查，部分与主套件重叠，不累计。

**两个容易误判的地方**。上游连接探针对部分空流、空 JSON、拒答仍可返回成功，见[离线反例](probe-limits.txt)。需要另查目标会话的有效回答和成员用量。群任务完成提示也可能随下一条消息消失，现按 Activity 持久状态、群回复和实际文件共同验收。

## 复现和移交

沿用 [Local 4 构建说明](../../../integrations/windows/README.md)和[原生版临时宿主构建](../windows-native/parallel/README.md#复现)。本轮本机已有源码、npm 缓存、Fluxbox 和 xterm，未测试下载或系统安装时间。使用完整的 node-linux-x64@24.24.0 包，单独复制 node 可执行文件会缺失同包 LICENSE，首次临时构建因此失败，改回完整依赖后重建通过。

以下从仓库根目录运行。LOCAL_APP 指 Local 4 临时应用目录，NATIVE_EXE 指 Linux 原生测试副本的 dsbot，DS_SRC 指含 app/node_modules 的同版 DS Bot 源码目录。环境需已有 Playwright、Xvfb、Fluxbox、xdotool、Tk、bubblewrap 和来宾依赖。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
bash "$p/group-cu/replay.sh" "$LOCAL_APP" "$out/rooms"
bash "$p/quiet-replay/run.sh" python -IBu "$p/windows-local/navigation_test.py" "$LOCAL_APP" "$out/nav"
bash "$p/ubuntu-first/replay.sh" "$NATIVE_EXE" "$out/native"
bash "$p/ubuntu-first/probe-limits.sh" "$DS_SRC"
(cd "$p/ubuntu-first" && sha256sum -c SHA256SUMS)
```

[新入口](replay.sh)串行运行两个独立场景，用空输出目录避免复用旧截图。完整回归按 desktop.txt 中的脚本名和参数，逐项通过 quiet-replay/run.sh 运行。测试结束退出临时宿主即可，无生产数据迁移。后续保持共用逻辑和脚本，Windows 单测 Win32、WSL2 启停、混合 DPI 多屏、通知、麦克风及五模型真调用。两个 DSH 版本分别固定，升级需要独立复验。
