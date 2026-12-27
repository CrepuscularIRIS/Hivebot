# Hivebot Sand 1.0.0 · DS-Bot 0.4.15 团队窗口

[下载外观包](../../../downloads/hivebot-sand.zip) · [操作录像](preview.mp4) · [原始外观](before.png) · [浅色](light.png) · [深色](dark.png) · [搜索](search.png) · [成员详情](details.png) · [等待回复](typing.png) · [窄窗](narrow.png)

![浅色群聊](light.png)

## 安装

已有 DS-Bot 0.4.15 即可。外观包不更换应用、不安装引擎、不写模型配置。截图中的成员和消息是隔离回放数据，安装后继续显示你的团队。只看外观不需要 API key。

1. 在 DS-Bot 里记下原来的颜色模式和主题，完全退出应用。解压 ZIP，里面有两个文件夹。只想用配色、布局和控件动效，就只取 `hivebot-sand`。还要会话切换和消息入场，就一起取 `hivebot-motion`。
2. 把所选目录放进 DS-Bot 数据目录下的 `ui-plugins`。典型 Linux 路径是 `~/.ds-bot/ui-plugins/hivebot-sand/manifest.json`。Windows 默认数据目录可从资源管理器输入 `%USERPROFILE%\.ds-bot` 查找。若你选过别的数据目录，以含 `profiles/ds-bot` 的实际位置为准。没有 `ui-plugins` 就新建，不要额外套一层 ZIP 文件名。若有同名目录，先移到插件目录外备份。
3. 启动 DS-Bot，左下角账户菜单 → 设置（Settings）→ 外观（Appearance）→ 主题（Theme），选择 **Hivebot Sand**。消息布局选气泡（Bubble）。浅色、深色和跟随系统仍用原来的切换方式。
4. 动效扩展需在设置 → 插件（Plugins）→ 窗口插件（Window plugins）里找到 **Hivebot Motion**。核对[源码](../../../plugins/hivebot-motion/motion.mjs)后点批准（Approve），确认显示 Active。更新代码后 DS-Bot 可能再次请求批准。不要手工修改授权文件。仅主题用户跳过这一步。
5. 试试切换两个会话、悬停成员头像、按搜索、点群名打开详情、输入草稿后切走再切回。要看消息入场，用你原来的模型发送一条消息。系统减少动态效果、DS-Bot 安静或关闭特效时，不额外播放扩展动画。

Linux 默认路径用户也可以在退出 DS-Bot 后于仓库根目录执行以下命令。只装主题可将解压命令的末尾加上 `'hivebot-sand/*'`。仍须在应用内选主题并决定是否批准扩展。

```bash
dest="${DS_BOT_HOME:-$HOME/.ds-bot}"
test -f "$dest/profiles/ds-bot/package.json" &&
  unzip -n downloads/hivebot-sand.zip -d "$dest/ui-plugins"
```

**还原**　在设置里切回原主题和颜色模式。如果要移除，完全退出后仅移出这两个目录，再启动应用。此前有同名备份时放回原处。无需运行课程版 uninstall.sh。若只显示原主题，先检查目录层级、插件列表和当前配色。若只有对话动画缺失，核对 Motion 审批、系统和应用动效偏好。

## 对照与范围

[本轮需求](BRIEF.md) · [独立基线](../PLAN.md) · [桌面回放结果](result.txt)

2026-12-26 [官方 Linux x64 稳定通道](https://api2.cursor.sh/updates/api/download/stable/linux-x64/sand) 返回 [Grok Bot 1.15.1 安装包](https://downloads.cursor.com/grokbot/stable/09441e5c0e28313d0bb280cd4c7a2658e9d1916b/linux/x64/grok-bot_1.15.1_amd64.deb)，SHA-256 为 `b45cc135f86662a7bd56902135ed4c15b3183a482268bd23524ce1258609f740`。从 renderer 样式表 index-B0UZneY8.css 和配色定义 index.eager-common-1-ko56aJYA.js 核对数值。交付包只含自写主题和动效。

| 部位 | 1.15.1 对照项 | DS-Bot 中的处理 |
|---|---|---|
| 侧栏 | sidebar-width 280、agent-item-radius 12、avatar-gap 10 | 保留可拖拽侧栏和动态头像，主成员由大卡改为与成员等高的行。保留收件箱、职能和预览 |
| 气泡 | transcript-prose 的 22 px 行高、8 px 上下间距、38 px 单行高度、19 px 圆角 | 按默认 14 px 正文适配。保留群发件人、消息操作、时间和连续气泡连接处 |
| 输入 | chat-max-width 1040、composer-dock-inset-bottom 16 | 适配桌面气泡视图，保留 DS-Bot 加号、录音、发送、停止和审批 |
| 新消息 | rowContentEnter 的 12 px 位移和 240 ms 缓动，elevatedCard 的 .985 缩放和 320 ms | 普通行增加轻缩放，特定卡片沿用宿主进入标记。卡片未做逐种实测 |
| 点缀 | 按原生操作反馈节奏调整 | 头像悬停、输入框聚焦、三点等待、搜索和菜单弹出、详情滑入。Motion 在切换时整体移动 40 px，保留原生页面与焦点 |

这里的样式和时间参数有静态依据。未在同一账户、相同数据下取得最新版 Grok Bot 全界面逐像素、逐帧差异。原版专属页面、字体、头像、动画资源没有移植。DS-Bot 的启动页、Classic Agent、非气泡布局以及 Windows 实机表现不在本次通过范围。超长会话虚拟列表和打开后最初 260 ms 的消息可能只走宿主动效。主机更新改变 DOM 后需重新验证。

## 复现

本机 Linux x64 安装目录内 `resources/app/ui/dist/assets/` 的两个入口摘要如下。运行前后应使用相同的基座。

```text
e2b3b8b375c2dc234a18504cf316b6c0bbe47c261b162a4beb4e9b4702a24944  index-B138Q5Ag.css
3acf45aff564a35318b4b6aaba455a622ee60cbc953a55aef3c08e901b8869e5  index-Bpj9_mxc.js
```

从仓库根执行。需要 Python 3、playwright、websocket-client、Xvfb、xauth 和本地能正常启动的 DS-Bot 0.4.15。录制另需 FFmpeg 的 x11grab 和 libx264，去掉 HIVE_RECORD 可只跑回归。脚本创建临时 HOME 和回环模型服务，临时窗口内审批本包，完成后退出。不要连接日用窗口。证据内 UI 语言为英语。

```bash
python plugins/hivebot-sand/build.py
node --check plugins/hivebot-motion/motion.mjs
HIVE_RECORD=1 xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' \
  python -u work/p10-product-polish/grok-ui/replay.py \
  "$HOME/.local/opt/dsbot-0.4.15" "$(mktemp -d)"
(cd work/p10-product-polish/grok-ui && sha256sum -c SHA256SUMS)
```

[回归脚本](replay.py) 用桌面原生接口在临时空间准备 6 名成员和 1 个群；发送、搜索、审批、切换、还原走界面。浏览器动画采样只检查实际启动的动画及时长参数，不衡量掉帧或推理质量。截图中的中文回复来自固定回放。测试无外部模型调用，不代表生产会话验收。
