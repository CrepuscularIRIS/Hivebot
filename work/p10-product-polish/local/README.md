# Hivebot Local · 课堂演示与复验

[19 秒中文实录](style/preview.mp4) · [新版界面与复验](style/README.md) · [功能对照与未完成项](SCOPE.md) · [草稿 PR #86](https://github.com/CrepuscularIRIS/Hivebot/pull/86) · [版本基线](../PLAN.md)

## 本机直接展示

在 Linux 应用菜单打开 **Hivebot Local**，或运行 `~/.local/bin/hivebot-local`。从本仓库根目录也可以执行 `./integrations/rakazo/local-start.sh`。首次启动看到 Chief 提示配置模型是预期行为。可跳过，直接点左侧 **Computer（电脑）→ Hive Desk → Take control（接管桌面）**。窗口过窄时先展开侧栏。正常 DS Bot 和 Hivebot Rakazo 是另外两个入口。

| 演示时间 | 操作 | 现场核验 |
|---|---|---|
| 0–15 秒 | 打开桌面，先看只读状态，再接管 | 绿色圆点旁显示「由你操控」或 You control |
| 15–40 秒 | 新建 Release check，点开始、完成，再建 Prepare slides | [进度为 1/2](board.png) |
| 40–60 秒 | 看日历，切到笔记，输入 Verified via CU。中文可用底部输入框粘贴后回车 | [笔记保存](notes.png) · [中文](chinese.png) |
| 60–80 秒 | 导出 Markdown，点顶部 Screenshot。在桌面内的终端输入 `cat board.json`，用 `exit` 退出 | [独立终端读到任务和笔记](terminal.png) |
| 80–100 秒 | 结束接管，关掉画面，在 Computer → Files 展开 Hive Desk，点刚导出的 Markdown | [成品可预览](preview.png) |
| 加演 | Point & ask → 点想问的位置。在输入框查看截图路径和问题，按需编辑 | [只生成草稿](ask.png)，不会自行发给模型 |

![DS-Bot 内的独立桌面](style/sand.png)

**口径**　DS-Bot 提供 Chief、群聊、TEAM_TOOLS、文件、外层终端、浏览器、审批和原生电脑驱动。Hivebot 通过独立启动器、IPC 和原生侧栏接入本机桌面、人工接管、截图、提问草稿、收纳及摘录。Hive Desk 看板和笔记是本项目的演示应用，任务要手动推进，和模型分派记录分开保存。Rakazo 用于功能对照，演示不登录 Rakazo。

## 在另一台 Ubuntu x64 构建

1. 从 [上游 0.4.15](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15) 自行获取 Linux 桌面，准备好含 `dsbot` 和 `resources/app` 的可启动目录。准备 Git、Node 24、npm 11 和 Python 3.12。在 Hivebot 仓库根目录运行以下命令。构建时需要下载源码和 npm 依赖。
2. 选未使用过的输出目录。脚本锁定上游 Git 提交和运行时版本，保留输入目录，构建失败后可重试。已有 Pstack 的输入会保留它，普通上游输入不会凭空获得自定义的 Pstack 配置。

```bash
sudo apt-get install bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk fluxbox xterm
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git /tmp/dsbot-src-0415
base="$HOME/.local/opt/dsbot-0.4.15"
app="$HOME/.local/opt/hivebot-local"
python3 integrations/rakazo/build.py /tmp/dsbot-src-0415 "$base" "$app"
./integrations/rakazo/local-start.sh "$app"
```

启动需要有图形会话并支持 X11 或 XWayland、Xvfb、用户命名空间和 Electron 沙箱。本次机器用用户目录下的 Fluxbox 和 xterm 依赖副本，未将依赖或基座二进制提交到 Git。缺少窗口管理器或 xterm 时桌面内不显示终端按钮。若系统禁止 bubblewrap，请使用支持用户命名空间的测试环境，勿关闭沙箱。模型对话另需在 DS-Bot 界面填写使用者自己的提供方和密钥。

## 接管、数据与回退

- 只在需要时启用 **Control → Let Bots use the computer**。开启后先核对 [Ready](ready.png) 和每个 Bot 权限。接管会请求暂停本机 Bot 操控，点 [Return & resume](pause.png) 后才[恢复](resume.png)。空闲 60 秒、隐藏或关窗会释放人工输入。若本次曾暂停 Bot，超时或直接关闭后请到 Control 手动恢复。审批保持原设置。
- 这个版本共用一块 960 × 600 桌面，适合同一人和同一信任范围的 Bot。看板与内层 xterm 在 bubblewrap 内运行，只有工作目录持久可写。内层终端可以修改这些文件。外层终端、DS-Bot、模型工具沿用本机权限。不要将此环境当作不可信代码的安全运行场所。
- 初始工作区在 `~/.local/share/hivebot-local/workspace/Hive Desk/`。看板写入 board.json，导出和截图独立成文件。切换团队目录不会迁移这些数据。若看不到文件，回到初始目录查看。提问草稿引用本机路径，发送前确认内容和模型访问范围。
- 收藏与归档分别保存在独立用户目录下的 saved-excerpts.json 和 chat-shelf.json。均为本地明文，不要收藏密钥。重演前可在退出应用后将 `~/.local/share/hivebot-local` 改名为未占用的备份目录。恢复时将旧目录改回原名。回退到原产品只需退出 Local 并重新打开原 DS-Bot，无需修改日用数据。
- 卸载只移走本次输出目录、对应的本地快捷方式及独立用户目录，先备份笔记。系统包可能被其他应用共用，保留即可。

初版截图和 [23 秒实录](desktop.mp4) 保留为历史证据。桌面布局以[当前实录](style/preview.mp4)为准。新版新增 GTK 3 和 Python GObject 绑定，依赖已列入上方安装命令。

## 自动复验

额外准备 ffmpeg（含 x11grab 和 libx264）。输出应使用新目录。回放脚本启动两层独立 Xvfb，外层固定 1320 × 860、英文 UI，使用 DS-Bot 内置的 @trycua/cua-driver 0.28.0。外层完成导航、键鼠、接管、导出和重启，内层直接操作看板新建 After restart。中文样例使用隔离剪贴板和 xdotool 粘贴，CU 负责聚焦与确认。文件断言见 [verify.py](verify.py)。

```bash
app="$HOME/.local/opt/hivebot-local"
w=work/p10-product-polish/local
node --test integrations/rakazo/*.test.mjs
/usr/bin/python3 integrations/rakazo/local_test.py
bash "$w/replay.sh" "$app" /tmp/hive-local-proof-01
(cd "$w" && sha256sum -c SHA256SUMS)
```

[测试记录与限制](RESULTS.md) · [CU 动作记录](run-1.txt) · [重启后](restart.png) · [内层 CU 操作后](direct.png)
