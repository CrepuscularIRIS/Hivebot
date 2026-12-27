# Hive Desk 前台输入 · 依赖缺失与恢复

2026-12-27 · [Linux 应用 aba4561b1](https://github.com/CrepuscularIRIS/Hivebot/commit/aba4561b1284aa40e9cde28d577c90d3d0c7e2c4) · DS-Bot 0.4.15、DSH 0.3.0-rc.5、Pstack v1、Node 24.24.0。Ubuntu 24.04.5 x64、Z790 EAGLE AX。每遍使用全新临时 HOME，两个私有 Xvfb 桌面，关闭音频和登录会话总线。模型为回环脚本，DSH、CU 驱动、GTK 桌面和 Electron 实际运行。测试不操作登录桌面。

1. 未安装 Fluxbox 时，窗口和预览可见，前台点击因 X11 无法确认焦点而被驱动拒绝。未发送输入。[失败摘录](missing.txt)
2. 保留同一应用，给测试副本加入本机已有的可选依赖目录，包含 [Fluxbox 和 xterm](deps.txt)，再按同一脚本执行。没有关闭焦点检查或改成后台输入。Windows 安装器原已包含这两个 Ubuntu 包。
3. [中文输入法组合及点名](mentions.png)选择同前缀的第二名成员，展开、收起、重开只显示一份[审批](consent.png)。预览保持待审批，点击仅本次允许后完成前台输入并导出 Markdown。[群内仅一张交付卡](delivery.png)，其他成员没有收到文件。[重启重开](reopened.png)仍能读取，未保留授权。双人并发产生各自的文件，重启没有重复执行。[13 次工具调用记录](run.txt)中还保留了隔离环境的 IBus 警告。
4. 新安装脚本的 Doctor 检查 Fluxbox 可执行文件，缺失时提示重跑安装器。现有应用符合要求时仅安装缺失依赖。Linux 本地启动脚本也会提示。检查文件存在无法证明 X11 实际聚焦成功。[安装器测试](installer.txt)模拟了 WSLg 与 apt，未在 Windows 真机安装。

仓库根目录运行以下命令。需要受信任的测试构建、独立桌面依赖与 [Python 测试环境](../README.md)。请勿为重现缺包问题卸载日用机器的窗口管理器。

```bash
app="$HOME/.local/share/hivebot-win/current"
out="$(mktemp -d)"
bash work/p10-product-polish/group-cu/replay.sh "$app" "$out/rooms"
xvfb-run -a python3 -B work/p10-product-polish/local-3/upgrade.py "$app"
(cd work/p10-product-polish/group-cu/focus && sha256sum -c SHA256SUMS)
```
