# 阅读长回复与翻看历史

2026-12-26 · Linux x64 试用版 hivebot-transcript-v2 · [版本基线](../comparison/PLAN.md) · [功能验收表](../comparison/FEATURES.md) · [接口映射](../inbox/routes.tsv) · [上一版](../peer-chat/README.md)

## 试用

1. 进入 Bot 私聊，发「写一份 36 站的野外调查记录，每站独立一段，标清编号」。实际长度取决于你的模型。能放进一屏的短答仍会跟随到底。
2. 长回复超过可视区域后，从标题栏下方第一行开始读。想看结尾时，点输入框上方的向下箭头。手动滚动后，后续文字应留在下方等你阅读。
3. 向上滚动看历史。旧消息在上方补齐时，当前阅读行应保持原位。加载失败时，已显示的内容仍在，恢复连接后点「重试」。切换到新的一天，或间隔达到 15 分钟，聊天中会按本地时间显示分隔标签。

| #132 | 本版 |
| --- | --- |
| ![旧版自动跟到长回复结尾](before.png) | ![本版在标题栏下保留长回复开头](complete.png) |
| ![旧版跨午夜没有居中分隔](midnight-before.png) | ![午夜和间隔满 15 分钟时的原生时间分隔](connected.png) |

[流式生成中](stream.png) · [手动滚动并重连](resumed.png) · [回到底部](latest.png) · [历史加载失败](retry.png) · [重试中](loading.png) · [补齐后](earlier.png)

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-transcript-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-transcript-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

**回退**　退出窗口，先备份团队目录，保留本版安装。运行 `"$HOME/.local/opt/hivebot-peers-v2/hivebot/integrations/rakazo/local-start.sh"` 回到 #132。阅读位置与时间标签在界面计算，未修改聊天存储结构。回退不撤销已发送的消息。已分别以空 HOME 运行两版，未验证本轮带生产数据降级。

## 复测和证据

使用[双层私有 Xvfb](../quiet-replay/README.md)、临时 HOME 和真实 Electron。CuaDriver 点击重试、跳转等原生控件，Playwright 输入、滚动并测量视口。准备 Python Playwright、Pillow、zstandard，按[上一版](../peer-chat/README.md)另建 #132。每次运行使用新的输出目录。

```bash
set -eu
app="$HOME/.local/opt/hivebot-transcript-v2"
old="$HOME/.local/opt/hivebot-peers-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/transcript/verify.mjs" "$host/upstream/page-kit"
bash "$p/inbox/replay.sh" "$old" "$out/before" transcript baseline
bash "$p/inbox/replay.sh" "$app" "$out/after" transcript
bash "$p/inbox/replay.sh" "$app" "$out/drop" transcript reconnect
bash "$p/inbox/replay.sh" "$old" "$out/old-pages" scrollback baseline
bash "$p/inbox/replay.sh" "$app" "$out/pages" scrollback
bash "$p/inbox/replay.sh" "$app" "$out/pins" pins
(cd "$p/transcript" && sha256sum -c SHA256SUMS)
```

| 检查 | 输入与结果 |
| --- | --- |
| [旧版](before.txt)与[新版](run.txt) | [脚本](desktop.py)通过真实 DSH 接入固定回环模型。36 段文本在第 20 段暂停。日志每组数字依次为距底部、回复顶部相对视口的位置、是否跟随。旧版标题从 −564 px 移至 −1,634 px，两次都在屏外。新版两次均为 80 px。点击回到底部后距离为 0，短回复和重启后仍在底部。 |
| [流式输出时重连](reconnect.txt) | 在测试页面向下滚动 225 px，发送离线与上线事件中断并重开原生会话流，等待新的会话接口返回 200。重连前后和输出完成时相对位置均为 −145 px，36 个编号各出现一次。未切断系统网络。 |
| [原生分页](page-before.txt)与[本版分页](history.txt) | [脚本](scrollback.py)在桌面窗口拦截会话流和分页请求。快照 17–35 后断开，再发 17–36。请求旧页第一次返回 503，点重试，页在途时追加第 37 条，再补入 1–16。第 19 条始终位于 283 px。返回最新后 37 条按序各一份。两版在这个样例中都通过。 |
| 本地时间 | 同一批模拟消息，旧版只有首条分隔。本版在第 28 条跨午夜和第 32 条相隔 15 分钟时各增加一次分隔。 |
| 失败与修正 | [初次回放](coach.png)被设置引导遮挡，随后又出现重复跳过。回放脚本现在只用一个处理器点击「跳过」，没有更改产品引导。 |

## 实现与限制

- 对照 Rakazo 的[回复跟随](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/transcript.tsx#L615-L672)和[前插历史](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/use-thread-sync.ts#L442-L490)。从固定提交编译[滚动计算](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/lib/chat/transcript-scroll.ts)和[时间分隔](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/time-separators.ts)。未运行上游云服务。
- DS-Bot 提供消息气泡、流式会话、去重、时间标签、重试和滚动控件。Hivebot 的[接入](../../../integrations/rakazo/transcript.py)与[定位逻辑](../../../integrations/rakazo/transcript.mjs)识别发送后的新回复，按原生标题栏留白停靠。加载历史时记录仍在屏幕上的消息及其相对位置。找不到原消息时使用基座原有高度估计。用[合成几何测试](verify.mjs)单独覆盖同次布局中上方和下方一起增高的情况。
- 本轮重点为普通私聊。重连使用真实 DSH 与回环模型，分页使用模拟的接口数据，不能证明真实服务上持续跨段翻页的可靠性。长历史虚拟列表、动态图片、多人连续派活、跨端游标、完整断网恢复、中文窄窗、真实模型和 Windows 实机仍待验。
- [构建](build.txt)728 项通过，跳过 1 项 Windows 专用探测。[回归](checks.txt) · [安装摘要](runtime.txt) · [证据校验](SHA256SUMS)
- [置顶跳转回归](pins.txt)验证相同提问的定位、复制、表情、引用、私聊与群聊的置顶以及重启后返回原消息。

[长回复与翻页草稿 PR #133](https://github.com/CrepuscularIRIS/Hivebot/pull/133) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/133/checks) · [实现 87beb05f](https://github.com/CrepuscularIRIS/Hivebot/commit/87beb05f9f74740813ebc106700c32b8aecd747b)
