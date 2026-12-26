# 聊天表格 · 排序、复制与下载

2026-12-26 · Linux x64 试用版 hivebot-chat-tables-v3 · [版本基线](../comparison/PLAN.md) · [全量验收表](../comparison/FEATURES.md) · [上一版](../send-recovery/README.md)

## 一分钟试用

向 Bot 发送下面这段话，等回复中出现表格。模型可能改写数据。精确验收使用下方回环脚本。

> 请用 Markdown 表格展示这四行观测，列名为地点、数量、备注。第一行是北站，2，晴。第二行是东站，12，雨。第三行是南站，-4，校正。第四行是西站，数量留空，仪表离线。不要用代码块。

1. 点「数量」列，南站在第一行。再点一次，东站在第一行。第三次还原北站开头的原文。空值在升降序下都排在末尾。如果表头本身是链接，请用旁边的箭头排序。
2. 点表格工具栏的复制按钮，再粘贴到空白电子表格。首行包含列名，行序跟随当前排序。若系统拒绝复制，提示下方提供可选中的文本。
3. 点展开箭头，在弹窗中点下载。选定位置保存 `table.csv`。用 Esc 返回聊天。表格排序只改变本次查看，原始回复保持不变。

复制使用制表符分列，CSV 带 UTF-8 BOM。两者沿用 Rakazo 对公式开头的处理，例如 `=2+3` 前会补一个单引号。普通负数保持数值。导出的文件和复制内容由使用者保管。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-chat-tables-v3/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-tables-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 依据和复现

对照 Rakazo 的[网页用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/chat/markdown-table.spec.ts)、[样例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/fixtures/markdown-table.tsx)与[组件](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/chat-ui/src/markdown-table.tsx)。[构建脚本](../../../integrations/rakazo/kit/bundle.mjs)从固定提交提取原始表格解析、方向判断、列名消歧、排序和导出函数。[Hivebot 适配](../../../integrations/rakazo/chat-tables.js)保留 DS-Bot 已处理的富文本节点、文件引用、剪贴板和弹窗。只在本机桌面启用。排序和展开状态在流式消息提交时短暂交接，受当前滚动区、会话、轮次、表格位置和表头约束，不落盘。

按[隔离桌面说明](../quiet-replay/README.md)和[电脑测试依赖](../agent-cu/README.md)准备 Python Playwright、Pillow、zstandard、Tk 和 Fluxbox。需要可用的 tkinter 模块来读取临时 X 剪贴板。按 [#134](https://github.com/CrepuscularIRIS/Hivebot/tree/3e10e4889afb192d0019644a4e198fe17f9b2294) 的[说明](../send-recovery/README.md)另建旧版。从本版仓库根目录运行，始终使用统一入口启动[回放](desktop.py)。

```bash
set -eu
app="$HOME/.local/opt/hivebot-chat-tables-v3"
old="$HOME/.local/opt/hivebot-send-recovery-v2"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/chat-tables/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
bash "$p/inbox/replay.sh" "$old" "$out/before" chat-tables before
bash "$p/inbox/replay.sh" "$app" "$out/light" chat-tables light "$old"
for mode in zh dark stream fixture; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" chat-tables "$mode"
done
(cd "$p/chat-tables" && sha256sum -c SHA256SUMS)
```

## 实测记录

[旧版截图](before.png)与[旧版日志](before.txt)可见 DS-Bot 能显示相同的两张表，缺少按列排序及复制整表的入口。新版本用临时 HOME、双层 Xvfb 和回环模拟模型运行真实 Electron 与 DSH。CuaDriver 点击排序、复制、展开和保存，Playwright 检查焦点、缩窄视口并模拟剪贴板拒绝。没有向登录桌面发送键盘或鼠标输入。

| 核对项 | 结果和证据 |
|---|---|
| 排序和富文本 | [原顺序](table.png)与[降序复制](copied.png)保留表头链接、正文链接和行内代码。检查实际 X 剪贴板，含空值、中文、负数与公式文本。[浅色日志](run.txt) |
| 导出和取消 | [展开](expanded.png)后才出现下载按钮。[原生另存窗口](picker.png)取消不创建文件。保存后逐字节核对文件头、逗号、行序与公式转义。 |
| 中文界面 | 在 DS-Bot 通用设置选简体中文，检查[排序与展开控件](chinese.png)并用关闭按钮返回。重启后仍显示中文标签。[切换记录](zh.txt) |
| 暗色与窄窗 | 620 像素宽的[聊天](narrow.png)和[弹窗](narrow-expanded.png)下长字符串能换行，聊天区未横向溢出。Esc 或点击遮罩后，焦点回到展开按钮。[深色日志](dark.txt) |
| 后续回复 | 在[已排序的弹窗](stream.png)中新增第五行。回复结束后保持降序，数量 22 排在第一行。[流式日志](stream.txt) |
| 其他 Markdown | 同一回复包含[阿拉伯文表格、代码与公式](rtl.png)。检查了 RTL 方向、代码文本与 KaTeX 渲染。 |
| 原版样例 | [12 行样例](twelve.png)按原版生成公式重放，逐格核对复制内容。窄窗下[第 12 列](wide.png)可达，横向滚动留在表内。拒绝两种剪贴板写入后显示[手动复制入口](manual.png)。[样例日志](fixture.txt) |

[首轮失败摘录](initial.txt)保留三处回归。直接导入样式文件导致引用批注测试构建失败，改为合入 DS-Bot 主样式表。点击遮罩失焦且[短表留白较大](early-dark.png)，现按内容高度展开并在关闭后恢复焦点。流式结果转为持久消息时排序和焦点丢失，现改为在同一视图内交接显示状态。另一次看图发现[数量列标题被拆行](early-header.png)，增加短列名单行检查。样例的数量按 `(i * 7) % 13` 生成，独立测试也已校正，12 个值含 0、不含 6。

[构建记录](build.txt)通过 728 项，跳过 Windows 专用探测 1 项。[检查](checks.txt)覆盖[原版辅助函数](verify.mjs)、88 项功能和 550 条 RPC 清单、145 项 Node、7 项 Python、42 项文档检查及隔离反例。[摘要](runtime.txt)记录本轮运行时文件。GitHub Windows 检查不覆盖桌面实走。

## 范围与回退

本轮覆盖本机消息中的表格。保留 DS-Bot 的链接与文件处理方式。只检查测试链接节点和行对应关系，未访问外部网站。还要对照链接确认、嵌套弹窗、表头结构变化的完整界面行为、图示、更多数学公式、远程客户端、真实模型与 Windows 桌面。当前不宣称 Markdown 全部通过。

关闭新版，运行 `"$HOME/.local/opt/hivebot-send-recovery-v2/hivebot/integrations/rakazo/local-start.sh"`。本次无需迁移存储。已保存的 CSV 仍在原位置。对同一临时团队先[重启](reopened.png)，再[回退到 #134](rollback.png)，两张原表恢复原有顺序，只有一条测试回复。

[聊天表格草稿 PR #135](https://github.com/CrepuscularIRIS/Hivebot/pull/135) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/135/checks) · [实现 6b3bfcc3](https://github.com/CrepuscularIRIS/Hivebot/commit/6b3bfcc36330f3629af22a5d425d0d8b7664988a)
