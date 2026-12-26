# 在 DS-Bot 聊天中查看 Mermaid 图示

2026-12-26 · Linux x64 试用版 hivebot-chat-diagrams-v3 · [基线](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [上一版](../chat-tables/README.md)

## 一分钟试用

请 Bot 用 Mermaid 流程图展示「克隆代码 → 创建分支 → 测试 → 提交 PR」。如果希望严格对照，请让 Bot 只回复下面的代码块，保留首尾的三枚反引号。模型可能改写内容，精确验收用下方脚本。

````text
```mermaid
graph LR
  A[Clone repo] --> B[Branch] --> C[Tests] --> D[Pull request]
```
````

- 回复还没写完时先显示文字。代码块闭合且进入可视区附近后，应用才在本机加载绘图组件。语法无法解析时可直接阅读或复制原文。加载失败时点「重试绘图」。
- 在图示右上方点代码按钮查看源码，再点一次返回图示。复制按钮复制的是 Mermaid 源码。宽图可在卡片内横向滚动。
- 在 DS-Bot 设置中切换浅色或深色，重新检查节点、连线和标签。示例可以全程在本机回放，不需要把聊天记录上传到第三方绘图网站。
- `text`、`txt`、`plaintext` 里的段落默认自动换行。程序和字符画保持等宽字体，仍可用原生换行按钮。不同语言的段落按各自内容确定阅读方向。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-chat-diagrams-v3/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-diagrams-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 依据和复现

对照 Rakazo 固定提交的[图示用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/chat/markdown-diagram.spec.ts)和[演示数据](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/fixtures/markdown-diagram.tsx)。[打包](../../../integrations/rakazo/kit/diagram-bundle.mjs)采用上游图示配置、渲染队列、缓存、闭合检查、纯文本识别和段落方向函数。[桌面组件](../../../integrations/rakazo/chat-diagrams.js)复用 DS-Bot 的颜色、图标、代码块和剪贴板。[预览服务](../../../integrations/rakazo/page-kit.mjs)仅在本机回环接口提供固定脚本，绘图使用无同源权限的独立框架，收到就绪通知后通过一次性消息通道发送图示文本与颜色。聊天页显示图像，不直接插入 SVG 节点。

按[私有双层 Xvfb](../quiet-replay/README.md)和[电脑测试依赖](../agent-cu/README.md)准备 Python Playwright、Pillow、zstandard、Tk 和 Fluxbox。按 [#135](https://github.com/CrepuscularIRIS/Hivebot/tree/238fa35bf096eeb840635c74bff0551e094bf37c) 的[说明](../chat-tables/README.md)独立构建对照版。始终通过下方入口运行[桌面脚本](replay.py)，不要在登录桌面直接运行 Python 脚本。

```bash
set -eu
app="$HOME/.local/opt/hivebot-chat-diagrams-v3"
old="$HOME/.local/opt/hivebot-chat-tables-v3"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/chat-diagrams/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
bash "$p/inbox/replay.sh" "$old" "$out/before" chat-diagrams before
bash "$p/inbox/replay.sh" "$app" "$out/flow" chat-diagrams flow "$old"
for mode in gallery retry stream prose; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" chat-diagrams "$mode"
done
bash "$p/inbox/replay.sh" "$app" "$out/tables" chat-tables fixture
(cd "$p/chat-diagrams" && sha256sum -c SHA256SUMS)
```

## 对照记录

[旧版](before.txt)在相同问题下[显示源码](before.png)。[第一轮失败](initial.txt)包括[绘图脚本被拒](early-diagram.png)和[列表序号、引用边框位置错误](early-bidi.png)。前者沿用 DS-Bot 主窗口原安全策略，改由本机预览服务提供受限脚本。后者源于构建器把 `:dir` 转成 `:lang`，现按首个可见段落的方向设置样式。复验还将 SVG 标签与文字分开检查，以免同一标签分成多个文本节点时误报缺字。

| Linux 桌面场景 | 实测结果 | 对照截图 |
|---|---|---|
| [流程图与主题](run.txt) | 图中四个节点均可读。切换深色后填充色变化，复制得到原始 Mermaid 文本。 | [浅色](flow.png) · [深色](dark.png) · [源码](source.png) |
| [流式回复](stream.txt) | 代码块未闭合时未请求绘图组件。闭合后无需等到整条回复结束。 | [未闭合](open.png) · [闭合](closed.png) · [完成](stream.png) |
| [时序图、错误语法与宽图](gallery.txt) | 保留错误代码及后续 TypeScript。390 px 窗口内仅图示横向滚动。 | [时序图](sequence.png) · [宽图](wide.png) · [滚至右侧](right.png) |
| [首次请求失败](retry.txt) | 测试脚本拦截第一次本机绘图页面请求。点击重试恢复，重新打开没有重复回复。 | [失败](unavailable.png) · [恢复](retry.png) |
| [段落与阅读方向](prose.txt) | 长文本自动换行。程序和字符画保留等宽字体。列表、引用、正文和代码按内容排版。 | [段落](prose.png) · [双向文字](bidi.png) |
| [表格回归](tables.txt) | 12 行表格、横滚到第 12 列、复制失败后的可选文本与关闭后焦点均通过。 | [表格](tables.png) |

[构建记录](build.txt)包含 728 项通过、1 项 Windows 专用跳过及空 HOME 重启。[检查记录](checks.txt)包括 145 项 Node、7 项 Python、42 项文档测试和隔离检查。[专项脚本](verify.mjs)检查编译产物、授权文件、脚本摘要、内容安全策略和本机服务的请求范围。[产物摘要](runtime.txt)相对于本机试用版安装目录。

本轮使用真实 Linux Electron 窗口与 DSH，模型响应由本机回放服务提供。网络观察只覆盖测试页面。超出 50,000 字符的图示保留源码。尚未覆盖全部 Mermaid 图种、真实模型、整机断网、Windows 桌面和跨端同步。链接确认、复杂嵌套和数学排版仍需单独验证。

## 回退

退出当前试用版，运行 `"$HOME/.local/opt/hivebot-chat-tables-v3/hivebot/integrations/rakazo/local-start.sh"`。保留团队目录，不必改配置。测试在同一临时 HOME 下先[冷启动本版](reopened.png)，再[用上一版打开](rollback.png)，原始消息与 Mermaid 文本仍在。详见[重启与回退记录](run.txt)。

[聊天图示草稿 PR #136](https://github.com/CrepuscularIRIS/Hivebot/pull/136) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/136/checks) · [实现 7adac683](https://github.com/CrepuscularIRIS/Hivebot/commit/7adac683bcf03b8faaae1d233d3e1c80acd64961)
