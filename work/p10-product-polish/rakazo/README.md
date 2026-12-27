# HiveBot · Rakazo 首轮适配

[实录](native.mp4) · [四款产品动效对照](INVENTORY.md) · [接口清单](rpc.tsv) · [变更与审查](https://github.com/CrepuscularIRIS/Hivebot/pull/85) · [源代码](../../../integrations/rakazo)

本轮适用于 DS-Bot 0.4.15 原生团队窗口。可在本地管理团队目录、查看任务和电脑状态，可选连接 Rakazo。服务端仍由 Rakazo 提供。没有加入 SuperAgent。

![一个群正在工作，另一位成员有未读消息](activity.png)

## 第一次试用

本机已构建的 Linux 版本用 `~/.local/bin/hivebot-rakazo` 启动。首次打开是独立团队，日用窗口里的会话、密钥和模型不会自动导入。需要真实对话时，在窗口提示中添加自己的模型提供方。外观在「设置 → 外观」选择 Hivebot Sand 和气泡布局。可选的 Hivebot Motion 在「设置 → 插件 → 窗口插件」中审查和批准。

1. 左下角文件夹显示当前团队工作区。点开后选「浏览文件夹」，进入目标目录并选「使用此文件夹」。保留原生系统选择器和输入完整路径两种方式。改变目录只影响继承团队目录的后续工作，旧文件不搬迁。受保护数据目录会被拒绝。[浏览器实拍](picker.png)
2. 先准备两位 Bot。在「设置 → 团队 → 群聊 → 创建群聊」选管理员和成员，填群名并选工作文件夹。想让每个成员沿用自己的路径就保留默认。已有群在群详情修改。侧栏下方始终显示团队默认值，群设置显示该群的覆盖值。[创建时选目录](create-room.png) · [群聊](team.png)
3. 发一条消息，在「动态」查看待处理、执行中、任务板和未读。点击对应会话即可返回。阶段条来自群目标，任务按阻塞、待审、执行中排序，最多展开三条。只有实际有目标或任务时才显示。切换用 120 ms 淡出、60 ms 延迟、220 ms 上移 6 px，系统减少动态效果时直接切换。原生未读、审批、消息和 Pstack 不另建副本。
4. 点左下角「电脑操控 / Computer use」。它与浏览器是两个独立设置。默认关闭，需要时才开启，检查提供方和每个 Bot 的等级。只看状态不必开启。保留逐应用审批和接管，演示完关闭。Linux 驱动仍属实验功能，桌面控制可能影响前台，请只在专用测试桌面试运行。[提供方就绪](computer.png)
5. 需要 Rakazo 时选同名页签。核对服务地址，填自己在 Rakazo 签发的 API key。支持 HTTPS 站点及开发用本机 HTTP，填根地址，不带 API 路径。密钥能访问该账号下多个空间，请仅在可信窗口和可信插件环境中使用。点机器人，输入任务并派发。状态为等待输入时可追问，审批要在 Rakazo 内处理。[等待回答](question.png) · [完成](result.png)
6. 服务端返回任务 ID，可复制保留。返回机器人列表可查看最近 12 个任务或输入 ID 恢复。实时连接超时后点刷新，发送结果未知时先去 Rakazo 核实，避免重复派发。完成后追问可能产生新 ID，界面跟随响应切换。断开连接、重载或退出会清除本窗口连接，服务端任务继续运行。
7. 「打开工作空间」在独立临时窗口加载同一服务器的原版网页。需要单独登录。它不继承 DS-Bot 预加载接口、浏览器 Cookie 或 API 密钥。弹窗、下载、设备权限和跨站跳转受限，第三方登录、电话等可能不可用。此入口不计为原生迁移。主窗口不自动发送聊天记录、文件或目录给 Rakazo。

## 在另一台 Linux x64 上重建

从 [DS-Bot 0.4.15 上游](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15) 取得可正常启动、含 resources/app 的桌面目录。使用 Git、Python 3.10+、Node 24 和 npm 11。实测 Node 24.21.0、npm 11.16.0。需足够空间存放源码、依赖、桌面副本及 npm 缓存。以下命令在 Hivebot 仓库根执行。

```bash
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git /tmp/dsbot-src-0415
base="$HOME/.local/opt/dsbot-0.4.15"
app="$HOME/.local/opt/hivebot-rakazo"
python3 integrations/rakazo/build.py /tmp/dsbot-src-0415 "$base" "$app"
./integrations/rakazo/start.sh "$app"
```

把 base 指向自己的安装根。构建脚本从指定提交检出临时源码，用上游锁文件编译渲染层，然后在桌面副本中适配宿主。只接受新输出路径，失败后可重试。输入副本已有的 Pstack 宿主文件保留。原版安装没有这些文件时，构建不注入个人模板、团队或凭据。不要把自己的桌面副本当作分发包。源码中的上游适配片段来自 [DS-Bot Apache-2.0](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/LICENSE)，保留原版 [NOTICE](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/NOTICE)。Rakazo 只经[公开接口](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/docs/bot-api.md)与独立网页接入。

**回退**　先断开 Rakazo，关闭电脑操控，退出副本，从原快捷方式启动原 DS-Bot。测试数据在 `~/.local/share/hivebot-rakazo`，保留或备份后再清理。使用启动脚本以隔离目录，直接运行底层 dsbot 可读取日用配置。单独选在外部的工作文件夹、已提交给外部服务的任务及账号授权不会随删除副本消失。要撤销密钥请在 Rakazo 账号中撤销。此隔离仅分开配置，操作系统文件访问仍由当前用户和 DS-Bot 审批控制。

## 复验与已知缺口

| 复验 | 结果与边界 |
|---|---|
| 干净 HOME 的 Linux Electron | [通过](native.txt)。实际浏览含中文和空格的目录、表单建群、拒绝数据目录、发消息、切换动态、电脑开关、重启后读回。消息由本地模型替身返回。没有证明真实模型工具写文件的 cwd |
| Rakazo | [接口单测](adapter.txt)和[窗口回放](native.txt)。真实主进程、HTTP、SSE 和独立窗口，对端为本地契约夹具。没有连接生产账号或部署 Rakazo 后端 |
| Computer Use | [读数](health.txt)。设置 Off → Ready → Off。另用同一发行版驱动前台点击 Xvfb 下的独立 Tk 按钮，断言回调。没有实测 Bot 自主完成桌面任务、后台模式、Wayland 或远程电脑 |
| 兼容性 | [Sand 回归](sand.txt)含六人群、私聊、草稿、暗色、减少动效、窄屏与重启。[Pstack](health.txt) 宿主四文件逐字节一致，使用本地模板跑 37 项，均通过。阶段条只做了数据逻辑测试，未用真实 Pstack 长任务验收 |
| 合并检查 | [首次 Windows 检出失败](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/51910364943)。归档 21 个文件仅改路径，Git 对象未变。[修正后两平台通过](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/51910530512)。CI 只跑契约与语法，Windows 桌面尚未验收 |
| 最新 DSH | [独立试验](DSH.md) 桌面启动失败，保留 0.2.2-rc.5 |
| 全量迁移 | 仍缺共享与私有云电脑、多租户和组织权限、跨端身份、例程语义、连接器、电话会议、页面发布等。见[验收拆分](INVENTORY.md)。本轮未逐帧比对四款应用，未验证全部 550 个 RPC |

Linux 回放另需 Playwright Python、websocket-client、Xvfb、xauth。录制需 FFmpeg，桌面点击需 Fluxbox 和带 Tk 的 Python。只使用临时 HOME。回放中的本地服务只接受测试值，不提供真实账号。

```bash
app="$HOME/.local/opt/hivebot-rakazo"
w=work/p10-product-polish/rakazo
node --test integrations/rakazo/rakazo-host.test.mjs
HIVE_NATIVE_VIDEO=1 xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' python -u "$w/replay_native.py" "$app" "$(mktemp -d)"
xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' python -u "$w/../grok-ui/replay.py" "$app" "$(mktemp -d)"
node "$w/desktop-click.mjs" "$app"
# 已有配套 Autopilot Dev 模板的开发机可加测
TEST_DSBOT_APP="$app" node --test "$HOME"/Stock/Intent/autopilot-dev/dsbot/*.test.mjs
(cd "$w" && sha256sum -c SHA256SUMS)
```
