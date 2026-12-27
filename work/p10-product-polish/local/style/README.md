# Hive Desk · 原生外观适配

[19 秒简体中文实录](preview.mp4) · [改动前](../board.png) · [安装与回退](../README.md) · [PR #86](https://github.com/CrepuscularIRIS/Hivebot/pull/86)

![简体中文下的 Hivebot Sand](sand.png)

## 如何看到这一版

在 Linux 打开 Hivebot Local。点左下角设置，在「通用」选择简体中文，在「外观」选择 Hivebot Sand 或保留原主题。展开侧栏，点「电脑 → Hive Desk → 接管桌面」。按原来的方式设置底座即可。主题和语言的选择只在本次测试账号内进行，未改变用户默认值。

- 侧栏入口、接管、截图、收藏、输入框使用 DS-Bot 的配色变量和图标。内层仍运行在独立的 960 × 600 X11 桌面，GTK 3 负责看板、笔记、日历和编辑窗。去掉重复的窗口标题栏，保留原来的 board.json、Markdown 导出和人工接管方式。
- 打开实时画面期间，内层按一个只读字节同步明暗、简中或英文，以及是否减弱动效。其他语言使用英文。编辑时切换语言会等弹窗关闭后再切换，避免清掉没有提交的文字。内层按 Sand 的明暗色阶设计，不逐个复制第三方主题自定义颜色和字体。终端保留独立样式。
- 宽屏时桌面原始像素与显示像素一一对应。更窄时等比例缩小。侧栏抽屉排除桌面弹窗的点击，接管时不再误关。窗口从宽屏切换到抽屉模式时可能需要重新打开桌面。
- [侧栏](side.png) · [深色](dark.png) · [编辑](editor.png) · [笔记](notes.png) · [日历](calendar.png) · [深色日历](calendar-dark.png) · [680 × 730 抽屉](narrow.png) · [导出预览](preview.png)

## 可复核的结果

本轮使用 [原 Linux 基线](../../PLAN.md)，独立测试 HOME，无模型密钥。中文演示先用 CU 在测试账号准备四项任务，依次查看编辑弹窗、推进两项、切日历与笔记、导出、交还控制、在原生文件栏打开成品。[动作日志](actions.txt) 仅覆盖录像时段。深色截图来自同一轮人工走查。空 HOME 回归另见 [自动回放](replay.txt) 和 [安装目录文件摘要](runtime.txt)。

首轮回放发现新输入框坐标偏移，另一次新建任务后输入焦点不稳定。修正画面焦点处理和测试点击位置后重新核对任务、中文原文和导出。回放不是模型自主操作，也不证明 Windows 已适配。GTK 组件检查在 Xvfb 下切换八种组合，包含长标题、三页尺寸和编辑窗可见性，结果见 [gtk.txt](gtk.txt)。

```bash
xvfb-run -a /usr/bin/python3 integrations/rakazo/check_appearance.py
bash work/p10-product-polish/local/replay.sh "$HOME/.local/opt/hivebot-local" /tmp/hive-style-proof
(cd work/p10-product-polish/local/style && sha256sum -c SHA256SUMS)
```

在本机已安装的 Hivebot Local 上又跑了一次独立 [CU 回归](installed.txt)，空 HOME 重启、中文持久化、截图标注和收藏文件断言均通过。[实现提交的 CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/51918879869) 在 Linux 运行 GTK 组件检查，Windows 只做接口与语法验证。
