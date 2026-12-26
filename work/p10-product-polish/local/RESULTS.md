# Linux 本机验收记录 · 2026-12-26

代码 [3c1d23ae](https://github.com/CrepuscularIRIS/Hivebot/commit/3c1d23ae8aa615f128b847219ea1969f267443f2) · [环境](../PLAN.md) · [范围和差距](SCOPE.md) · [复现步骤](README.md)

| 检查 | 证据 | 判据 |
|---|---|---|
| 独立 Linux 构建 | [运行文件摘要](runtime.txt) | 干净上游提交构建，安装在独立目录，原版保留 |
| 启动、建任务、写笔记、终端、导出、文件预览 | [录像](desktop.mp4) · [看板](board.png) · [原生预览](preview.png) | CU 驱动真实 Electron 窗口，最终 Markdown 包含待办、完成项和笔记 |
| 浏览器与原生开关 | [浏览器](browser.png) · [Ready](ready.png) · [接管](pause.png) · [归还](resume.png) | 仅检查打开、开关与状态显示，不登录 |
| 重启与非浏览器操作 | [重启](restart.png) · [新增第三项](direct.png) | 停止应用主进程后重新启动，CU 直接定位 Hive Desk 窗口并新建任务，读取磁盘数据核对三项顺序和状态 |
| 中文、指点提问、摘录 | [笔记](chinese.png) · [草稿](ask.png) · [本地收藏](clips.png) | 断言中文原文、红圈像素和摘录文件，目视确认问题停在草稿 |
| 聊天归档 | [自动复验](shelf.txt) · [稍后](snooze.png) · [归档](archived.png) · [恢复](restored.png) | 使用独立空 HOME、回环模型配置、Playwright 与 DS 原生成员列表，检查重启、恢复和可见性 |
| 回归 | [接口 10 项](unit.txt) · [显示协议与导出 2 项](python.txt) · [Pstack 37 项](pstack.txt) · [前一版团队、动效与目录](legacy.txt) · [文档 42 项](docs.txt) | 旧版回放使用回环测试响应，与 CU 无模型场景分开运行 |
| 平台 | [Ubuntu 与 Windows CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/51916308911) | 实现提交的接口与语法检查通过，Python 显示协议测试仅在 Linux 跑 |

## 回放边界与失败记录

1. 初版内层全屏窗口压住终端。去掉强制全屏、隐藏内层任务栏后，用终端执行 `cat board.json` 并确认内容可见。窗口管理器提供的标题栏会占用部分高度。
2. CU 的 Linux type_text 对中文返回成功，实际输入却缺失，逐键模拟也曾漏字。最终采用隔离显示器内的剪贴板传递非 ASCII 文本。外层测试只在 Xvfb 中准备剪贴板，粘贴时使用 xdotool。测试读取笔记数据，检查完整的“中文输入”。此操作会替换内层虚拟桌面的剪贴板。
3. 这些脚本使用固定分辨率和坐标，变更窗口布局需重新测量。动作成功只证明驱动接受了输入。文件断言以外的画面由人工查看，未引入截图相似度自动评分。
4. 桌面演示不使用模型。前一版模型交互是合成回放。两者都不能证明真实模型已独立完成群聊派活或控制电脑。此记录为开发自测，未代替验收组签字。

## 侧栏回放命令

在已经安装 Python Playwright 的仓库根目录执行。通过测试框架向 DS 的隔离进程传递另一个空白 Xvfb，仅验证收纳列表。真正的桌面操控由 [replay.sh](replay.sh) 验证。

```bash
xvfb-run -a -s '-screen 0 960x600x24 -nolisten tcp' bash -c '
  export INNER=$DISPLAY INNER_AUTH=$XAUTHORITY
  exec xvfb-run -a -s "-screen 0 1320x860x24 -nolisten tcp" python "$@"
' -- work/p10-product-polish/local/replay_shelf.py "$HOME/.local/opt/hivebot-local" /tmp/hive-shelf-proof
```

最终版本连续三次从空 HOME 启动，均通过文件、重启和中文等断言。每轮独立生成文件。录像取第一轮的主操作段，重启及补充用例在日志中。

[第一轮](run-1.txt) · [第二轮](run-2.txt) · [第三轮](run-3.txt)
