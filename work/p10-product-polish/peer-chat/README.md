# 查看 Bot 间会话和任务结果

2026-12-26 · Linux x64 试用版 hivebot-peers-v2 · [版本基线](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [接口映射](../inbox/routes.tsv) · [上一版](../group-lifecycle/README.md)

## 从一次派活开始

1. 打开 Chief 私聊。团队中已有 Nova 时，可以试着发「请把整理一季度简报的工作委派给 Nova，请它先问我需要哪些数据」。按你的实际团队替换名字。没有成员时先用 DS-Bot 新建 Bot。模型是否调用工具取决于模型和上下文。
2. 看到已分派的提示后，点顶部 Chief 名称。详情中的「Bot 间会话」只列出有已送达记录的同事。最新联系的排在最上面，数字是记录总数。列表为空时不显示这一区域。
3. 点 Nova。按任务编号核对委派、追问、答复和结果。要取消还在执行的工作，先关闭记录，在原对话里要求 Chief 取消对应编号，再打开记录核对。已经完成的任务应保留，静默留言只出现在相应的两人之间。
4. 长文本可以展开。DS-Bot 把长留言存成文档时，可点「保存文本副本」，在保存框选择位置，默认文件名 `Conversation.txt`。读取不完整时不提供残缺下载。副本使用脱敏后的文本。
5. 读取出错时，保留最近一次完整记录。恢复服务后点「重试」。失败期间的列表可能过时，勿据此重复派活。

| [按最近联系排序](list.png) | [结果和只读商品](report.png) |
| --- | --- |
| ![在原生详情查看同事和记录数](list.png) | ![工作编号、原生气泡、图表和商品](report.png) |
| [取消后](cancel.png) · [刷新失败](retry.png) | [静默留言](note.png) · [保存位置](save.png) |
| ![刷新失败时保留历史和重试入口](retry.png) | ![深色模式下查看长文本](note.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-peers-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-peers-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

**回退**　退出新版并备份团队目录。保留原安装，运行 `"$HOME/.local/opt/hivebot-groups-v2/hivebot/integrations/rakazo/local-start.sh"`。本轮不改写送达记录格式，旧版仍可读取相同记录。回退不会撤销已发出的消息或已保存的副本。

## 复测

准备[隔离回放环境](../quiet-replay/README.md)、Python Playwright、Pillow、zstandard 和 #131。脚本使用临时 HOME 和两个私有 Xvfb。运行时不需要登录桌面、真实账户或外部模型。

```bash
set -eu
app="$HOME/.local/opt/hivebot-peers-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
old="$HOME/.local/opt/hivebot-groups-v2"
p=work/p10-product-polish
out=$(mktemp -d)
node --test integrations/rakazo/peer-history.test.mjs
node "$p/peer-chat/verify.mjs" "$host/upstream/page-kit" "$host"
bash "$p/inbox/replay.sh" "$app" "$out/chat" peers "$old"
bash "$p/inbox/replay.sh" "$app" "$out/group" chat-products group
(cd "$p/peer-chat" && sha256sum -c SHA256SUMS)
```

- [桌面回放](desktop.py)用接口准备三名 Bot。真实 Electron 和 DSH 接入固定响应的回环网关。CuaDriver 点击，Playwright 输入并核对。Lead 与 Nova 的 W1 有四条记录，执行 W2 期间取消后共六条，释放迟到响应后没有多出结果。Vega 的长留言独立一条。重启后，保存的 UTF-8 副本与 24,881 字节模拟数据一致。#131 在相同临时目录核对记录 ID、条数和任务归属。[日志](run.txt) · [另测普通群聊购物车隔离与草稿](products.txt)
- [初版反例](initial-error.png)中，模拟历史接口返回 503 时，提示随正文滚出视口。把重试入口移到对话底部，并增加视口断言。[修复后](retry.png)点击重试可恢复，旧内容仍在。
- [单测](tests.txt)检查游标、越界、跨会话、删除和读取中状态变化。[集成检查](checks.txt)使用 91 条合成记录验证三页顺序、取消及超时，在安装版拒绝手机与页面的三种新增读取请求。[构建](build.txt)通过 728 项，跳过 Windows 专用探测 1 项。[安装摘要](runtime.txt) · [证据校验](SHA256SUMS)

## 来源与未覆盖项

- Rakazo 的[会话浮层](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/settings/PeerMessagesOverlay.tsx)提供行为参照。构建直接引入[联系人排序](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/peers/peer-messages.ts)和[历史加载](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/peers/peer-history.ts)。未运行 Rakazo 云端。
- DS-Bot 提供 Chief、TEAM_TOOLS、送达记录、抽屉、气泡、会话窗口和原生保存框。Hivebot 提供[桌面接入](../../../integrations/rakazo/peer_chat.py)、[按双方取数](../../../integrations/rakazo/peer-history.mjs)和[展示与重试](../../../integrations/rakazo/peer-chat.js)。仅新增本机桌面读取，沿用原有审批。任一方为私有 Bot 时列表隐藏摘要。这项保护只涉及摘要。
- `threads.messages` 仅对照 `includePeerRuns` 相关行为。每页 40 条，全部取完再展示。记录变化导致翻页失败时请重试。商品只展示文本，不取远程图片或提供购物车。任意文件与图片、完整线程同步、跨设备权限、长历史负载、中文和窄屏实测、真实模型、Windows 桌面及独立验收仍待完成。

[Bot 间会话草稿 PR #132](https://github.com/CrepuscularIRIS/Hivebot/pull/132) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/132/checks) · [实现 17e3805e](https://github.com/CrepuscularIRIS/Hivebot/commit/17e3805e3d82ad79c2501228c483a788b492480f)
