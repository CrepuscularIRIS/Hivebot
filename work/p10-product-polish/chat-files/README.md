# 从聊天预览文档和播放音频

2026-12-26 · [本轮计划](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [上一版 #122](../inline-video/README.md) · [自动检查](checks.txt)

打开自己发送的文件，或点击机器人交付行的眼睛按钮，即可在聊天上方预览文档。直接点击机器人交付的文件名仍然走 DS-Bot 原来的打开方式。**机器人交付的是工作区文件。再次预览时会读取磁盘上的最新内容。**

| 私聊文件卡片 | 机器人交付的原生文件行 |
|---|---|
| ![Markdown 和音频](cards.png) | ![保留打开、定位和保存](delivery.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-chat-files-v4/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-files-v4"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。


## 三分钟演示

使用无敏感信息的小文件。发送会把消息提交给当前会话和模型，测试群里其他成员也可能看到。只想检查界面时可直接用下方的隔离复测，不需要申请 API 密钥。

1. 0–40 秒。在私聊附加一个 UTF-8 的 `preview.md`，第一行写 `# Project preview`，另起一段写两条列表。发送后打开文档，按 Ctrl+A 检查仅选中正文，点复制获取 Markdown 源文，再按 Esc 确认焦点回到卡片。
2. 40–80 秒。打开一个不带敏感信息的音频样本。只有点击播放才会开始。点倍速可在 1、1.25、1.5、2 倍间循环。切到另一会话暂停。此偏好也用于聊天内朗读，不会启用自动朗读或改变系统快捷键。
3. 80–130 秒。在测试群打开一份两页 PDF。点放大、重置、下一页，再点下载，选择目标文件夹。用原文件比较内容。
4. 130–180 秒。打开自制 HTML，默认不运行脚本。仅对可信内容点「启用交互脚本」，关闭后再打开，确认恢复静态预览。未提供预览的二进制附件直接点击下载。

## 失败后怎么办

- 加载失败时，先检查当前会话和文件是否可用。文档点「重试」，音频重新点播放。无需重新发消息。机器人交付的文件若已移动或删除，需要先恢复原件。
- 看到 UTF-8 错误时，用右上角的下载键保存原件，另存为 UTF-8 后再发送。下载会保留原字节。加密或渲染失败的 PDF 请下载后用本机阅读器打开。
- 本地预览上限为 16 MiB。预览只通过 DS-Bot 会话内的附件 ID 或交付事件坐标读取。无需输入磁盘路径。PDF 在本地绘制当前页，不请求云转换服务。

## 实测和截图

本地实测基线见[计划](../comparison/PLAN.md)。使用 Linux 安装版，Computer Use 在隔离桌面点击，Playwright 选择附件、操作键盘、拦截失败请求并核对下载内容、焦点和像素。剪贴板读写在独立 Xvfb 中进行，未接入登录桌面或个人模型凭据。[构建摘要](build.txt)含空 HOME 健康检查、重启和跳过的 Windows 专项。

| 场景 | 证据 |
|---|---|
| #122 对照和回退 | [原先的普通卡片](before.png)与[对照日志](before.txt)。在同一个临时 HOME 启动旧版，[两条附件仍然可见](rollback.png)，无重发。 |
| 私聊 Markdown | [加载状态](loading.png)、[正文全选](selection.png)、[复制](markdown.png)、[文件缺失后的重试](retry.png)。[操作日志](desktop.txt)核对初始焦点、Tab 循环、Esc 返回、粘贴原文、一次读取以及下载的 86 个字节。 |
| MP4 回归 | [回放日志](video.txt)覆盖私聊、群聊、全屏、定位、下载和切换聊天暂停。采用[上轮同一份 2 秒无声样本](../inline-video/README.md)。 |
| WAV | [首次读取失败](audio-retry.png)后直接点播放，音频进度推进。[倍速切换](audio.png)实测 1 → 1.25 → 1.5 → 2 → 1 → 1.25。切走暂停，重启保留倍速，未自动播放。原始 240,044 字节一致。 |
| DSH 交付文件 | [操作日志](present.txt)记录模拟模型请求真实 present 工具。文件行展示时没有预读。首次打开[Markdown 预览](delivered.png)，本地图和远程图仅显示说明。覆盖原件后再次打开及重启后均显示新标题。 |
| 群聊 HTML | [群聊卡片](group.png) → [默认静态](static.png) → [用户主动开启交互](interactive.png)。脚本能修改测试页面，内部框架的来源为 null，读取 localStorage 失败，重开恢复静态。[日志](group.txt)含重启复查。 |
| 双页 PDF | [正文](pdf.png)、[放大](zoom.png)、复位、[第二页](page-two.png)、上一页、保存后原件校验。第一张画布需同时识别蓝色标题栏和绿色图表，下一页需出现橙色标题栏并消失绿色图表。 |
| 异常输入 | [非 UTF-8](utf8.png)、[损坏 PDF](invalid-pdf.png)提供反馈。[纯文本](text.png)支持中英文，未知二进制下载的字节不变。[边界日志](fallback.txt)含重启。 |

### 调试过程

- [初版失败记录](initial-failures.txt)保留三组输入框测试在模块加载时失败的记录。预览模块改在打开后初始化。规范检查曾把第三方库的表单元素算作桌面控件，现将 PDF.js 按原始静态模块随许可证打包，保留 DS-Bot 检查。
- 在旧试验版中打开包含本地和远程图片的 Markdown，隔离测试记录了两次自动图片请求。测试在发送前拦截示例域名。修复后计数为零。限制仅在附件预览中生效，不影响普通消息和相册。
- 仅检查 iframe 存在会漏掉[空白 PDF](empty-shell.png)。初版图表颜色匹配均为零。改用本地 PDF.js 绘制页面并保留 DS-Bot 缩放控件，测试按正文和翻页后的图形判断。
- HTML 的初版 srcdoc 继承桌面策略，开启交互后脚本仍不执行。现复用 Rakazo 的独立查看器和嵌套隔离框架，未放宽主窗口策略。附件没有页面问答、集合读写或启动任务权限。

### 来源和限制

[Rakazo 文件卡片](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/components/messages/ArtifactFileCard.tsx)和[测试用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/chat/artifact-preview.spec.ts)提供行为对照，复用类型推断、正文全选、音频加载、倍速规则和 HTML 查看器。DS-Bot 提供消息、文档行、权限、焦点管理、Markdown、HTML 静态处理、缩放与文件保存。Hivebot 负责接入、错误恢复和本地渲染。PDF.js 6.5.438 来自 Mozilla，使用 Apache-2.0 许可证。[资源校验](stage.txt)和[安装版摘要](runtime.txt)可核对版本。

本次对照上游源码和测试，未启动完整 Rakazo 服务。HTML 交互需要手动开启。PDF 按页绘制，未提供原生阅读器的全文搜索、文字选择、打印及表单编辑。没有验证全部字体、真实声音输出、音频的所有编码、在线模型、跨端权限和 Windows 安装版。WAV 为无声测试数据，未启用系统屏幕朗读。

## 自动复测

按[隔离说明](../quiet-replay/README.md)和[桌面依赖](../agent-cu/README.md)准备 Python、Playwright 和 Pillow。保留 #122 安装目录。以下脚本在本机回环模拟模型上运行，自行生成 Markdown、HTML、双页 PDF、静音 PCM WAV、无效 UTF-8 和二进制样本。每次使用新目录。

```bash
set -eu
p=work/p10-product-polish
d="$p/chat-files"
app="$HOME/.local/opt/hivebot-chat-files-v4"
old="$HOME/.local/opt/hivebot-inline-video-v2"
out=$(mktemp -d)
bash "$p/quiet-replay/test.sh"
nice -n 15 bash "$p/inbox/replay.sh" "$old" "$out/before" chat-files before
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/rollback" chat-files rollback "$old"
for mode in group fallback present; do
  nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/$mode" chat-files "$mode"
done
# 若本地已有固定提交的 Rakazo 仓库，补跑视频回归。
if [ -n "${RAKAZO:-}" ]; then
  git -C "$RAKAZO" show ed5775f18219387c9f31d97cae4e241a1c96ea2e:apps/web/e2e/fixtures/inline-video.mp4 > "$out/demo.mp4"
  nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/video" inline-video "$out/demo.mp4"
fi
node --test integrations/rakazo/video-bytes.test.mjs
node "$d/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit" "$app/resources/app/ui/dist/vendor/pdfjs-6.5.438"
(cd "$d" && sha256sum -c SHA256SUMS)
```

## 回退

退出当前试用窗口，启动 `"$HOME/.local/opt/hivebot-inline-video-v2/hivebot/integrations/rakazo/local-start.sh"`。旧版仍可看到原消息中的文件卡片。本轮没有转换历史数据格式。卸载本轮试用副本前先确认旧版可用，请保留个人配置和聊天目录。

[文档预览与音频草稿 PR #123](https://github.com/CrepuscularIRIS/Hivebot/pull/123) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/123/checks) · [实现 04eb454a](https://github.com/CrepuscularIRIS/Hivebot/commit/04eb454a9f6e9c9cd0e538a56f4e438947752ba6)
