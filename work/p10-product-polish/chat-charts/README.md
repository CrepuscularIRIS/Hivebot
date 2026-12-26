# 在聊天里看交互图表

2026-12-26 · [基线与计划](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [上一版 #123](../chat-files/README.md) · [自动检查](checks.txt)

模型把结构化数据写进回复，桌面在本地绘制图表。可悬停读数、展开、查看原始数据和重试。此版本保留 #123 的文件预览、音频和图片标注。示例中的销售数字来自 Rakazo 示例库，仅供演示。

| 私聊 | 群聊 |
|---|---|
| ![浅色图表](inline.png) | ![深色图表](group.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-chat-charts-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-charts-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 两分钟演示

1. 0–30 秒，在本地私聊发送下面这段话。等机器人回复完毕，聊天中应显示四根柱子。若仅显示代码，先检查当前是否为桌面试用版、消息是否折叠、模型是否在代码块首行写了 `chart`。
2. 30–60 秒，鼠标移到第一根柱子上，核对 Q1 为 120。点「放大」，确认图随窗口宽度重绘，点右上角关闭。
3. 60–90 秒，点代码图标，核对 Q4 为 210。用 DS-Bot 的复制或换行按钮查看完整数据，点同一个图标返回图表。
4. 90–120 秒，在本地群聊试用另一组数据。东区使用上面的四个数，西区换成 90、132、166、158，要求用 region 作填充，并按季度堆叠。若图表暂时加载不出来，点「重试」。数据结构写错时，让机器人更正后重新发送。

> 使用 render_plot 画季度销售柱状图。按 Q1 到 Q4 依次是 120、185、143、210。用 barY，x 是 quarter，y 是 sales。请把工具返回的 markdown 原样放进最终回复，不要再嵌套代码块，也不要写文件。

以下为私聊预期的机器人消息格式。用户自己贴代码只会显示文本。计时为演示安排，未测外部模型响应时间。

````text
```chart
{"spec":{"title":"Sales by quarter","marks":[{"type":"barY","options":{"x":"quarter","y":"sales"}}]},"data":[{"quarter":"Q1","sales":120},{"quarter":"Q2","sales":185},{"quarter":"Q3","sales":143},{"quarter":"Q4","sales":210}]}
```
````

## 验收记录

[安装版校验值](runtime.txt) · [构建摘要](build.txt) · [对照日志](before.txt) · [私聊与回退](desktop.txt) · [群聊](group.txt) · [无效输入](error.txt)

- 真实 Linux Electron、DSH 和 DS-Bot 工具链。两个私有 Xvfb、临时 HOME、无登录总线、无音频服务。Computer Use 在隔离桌面点击，Playwright 负责文本输入、悬停、按键、截图和断言。模型响应由本机固定样本提供，测不到真实模型能否稳定选择工具。
- [#123 原样显示代码](before.png)。在本版私聊中点开[提示框](tip.png)、[放大](expanded.png)、[查看数据](source.png)。用同一临时 HOME 切回旧版[原文仍在](rollback.png)。再切回本版，拦截查看器请求，[点重试](retry.png)恢复图表。重启不重新请求模型。
- 深色群聊里验证两条图例、八段堆叠、[悬停](dark-tip.png)、[展开](dark-full.png)、在图内按 Esc、[查看数据](dark-source.png)和重启。[无效标记](invalid.png)仍能切回原始代码。
- [图表对照脚本](reference.py)在同一 Chromium 中将固定版原始文档与加了绘制状态报告的文档分别送入同一上游查看器。以 552 × 292 视口逐项比较 PNG，20 个示例按序交替浅色和深色。[逐项结果](reference.txt) · [原版柱状图](reference-0.png) · [原版堆叠图](reference-2.png)。两侧使用同一套已编译绘图库，该检查只验证适配对绘制的影响。
- [原附件功能回归](files.txt)覆盖文档预览、下载、音频播放进度与倍速、切走暂停和重启后重试。
- 首轮构建在 DSH 工具注册时出现 18 项失败。显式声明 spec 和每一行的对象属性规则后重测。桌面测试对单色圆角柱和多色矩形柱分别识别 SVG path、rect，并核对悬停数值。首轮截图发现侧栏展示 JSON，已改为图表标签。

## 功能来源和限制

- DS-Bot 负责本地聊天、工具权限、历史、主题、对话框、复制和换行。Hivebot 负责工具接入、完成回复里的图表显示、侧栏标签、加载失败和回退。只在本地桌面开放，未更改 Chief 权限或启用远程服务。
- Rakazo 的[卡片交互](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/src/thread/chart.contract)、[绘图和数据限制](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/plot/plot-spec.ts)、[查看器](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/computers/artifact-sandbox.ts)和[工具](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/tools/workspace-file-tools.ts)是本轮参照。保留上游许可声明，未分发基座文件。
- 当前工具最多返回四个匹配示例。图表支持内联 JSON、合计 5,000 行、最多 40 个标记、标题最多 240 字符、代码最多 200,000 字符。消息折叠、模型输出和工具上下文可能更早截断。工具返回 Markdown，模型需在最终回复中原样贴出，未实现上游自动发块、同轮替换、从文件取数、PNG 落盘或超限附件回退。数据随消息保留，请勿输入密钥或敏感样本。
- 商品、应用、助手等卡片仍需逐项验证。本轮没有新增经核验的 Rakazo RPC。Windows 安装版、真实网关、新手计时和独立验收未完成。

## 回退与自动复测

退出新版本后用[上一版安装说明](../chat-files/README.md)启动 #123，或运行 `"$HOME/.local/opt/hivebot-chat-files-v4/hivebot/integrations/rakazo/local-start.sh"`。不要同时打开两个版本。图表随普通 Markdown 消息保留，没有新建数据库。切回本版后再次打开原聊天即可。

开发复测使用已配齐 [Computer Use 隔离回放环境](../quiet-replay/README.md)的 Linux 机器和两份独立安装。安装版本和路径见上文。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-chat-charts-v2"
old="$HOME/.local/opt/hivebot-chat-files-v4"
assets="$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
node --test integrations/rakazo/chat-plot.test.mjs
node "$p/chat-charts/verify.mjs" "$assets"
chrome=$(find "$HOME/.cache/ms-playwright" -name chrome-headless-shell -type f | head -1)
bash "$p/quiet-replay/run.sh" python -B "$p/chat-charts/reference.py" "$assets" "$chrome" "$out/stock"
bash "$p/inbox/replay.sh" "$old" "$out/before" chat-charts baseline
bash "$p/inbox/replay.sh" "$app" "$out/desktop" chat-charts rollback "$old"
bash "$p/inbox/replay.sh" "$app" "$out/group" chat-charts group
bash "$p/inbox/replay.sh" "$app" "$out/error" chat-charts error
(cd "$p/chat-charts" && sha256sum -c SHA256SUMS)
```

[聊天图表草稿 PR #124](https://github.com/CrepuscularIRIS/Hivebot/pull/124) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/124/checks) · [实现 2e003bdf](https://github.com/CrepuscularIRIS/Hivebot/commit/2e003bdfb54fc2aa947407431011a4acd17f1dcb)
