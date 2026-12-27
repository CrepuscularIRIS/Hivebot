# 在 DS-Bot 里管理群任务

2026-12-26 · Linux x64 试用版 hivebot-tickets-v4 · [迁移计划](../comparison/PLAN.md) · [功能清单](../comparison/FEATURES.md) · [客户端操作](routes.tsv)

## 三分钟演示

需要一个至少有两名成员的测试群。使用你自己的模型账号。没有模型服务时可用文末的隔离回放。

1. **0:00–0:30**　打开「设置 → 通用 → 任务看板（实验）」。从「动态 → 打开看板」选择测试群，也可以在该群的详情中直接打开。该开关只影响本机。
2. **0:30–1:00**　点击「新建任务」，输入「校对发布说明」，负责人选 Nova，优先级选紧急。**先取消群消息勾选**，创建后在「待办」列找到任务。卡片上的 `t_…` 就是群任务 ID。
3. **1:00–1:30**　将卡片拖到「待审核」并撤销。切换到「表格」也能改状态。在小窗口中，点卡片进入详情，使用「状态」菜单。
4. **1:30–2:00**　打开卡片，修改标题并保存。添加一条评论。归档后切换到「已归档」，打开任务并恢复。归档仅改变看板视图，原生群任务继续保留，运行中的成员不会被停止。停止工作请用 DS-Bot 群内停止控件。
5. **2:00–3:00**　新建「列出两条发布检查项」，保留派发勾选。标题和说明会出现在群里，负责人会收到包含同一 ID 的请求。查看任务进度和结果。实际模型可能需要更长时间或不调用群工具。若未确认派发，先查群消息再决定是否提醒成员。

切换任务状态到「已完成」需填摘要。Pstack 当前阶段须由成员建卡并按原流程回报。系统阻塞需回到群内处理。关闭实验开关会隐藏看板入口，任务仍保留在原群里。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-tickets-v4/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-tickets-v4"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退前退出试用版，按[上一版说明](../team-asks/README.md)启动 `"$HOME/.local/opt/hivebot-team-asks-v2/hivebot/integrations/rakazo/local-start.sh"`。旧界面可以读取群任务和结果。待办在旧版按活动任务显示，优先级和看板归档没有对应入口。已发送的群消息与已执行的工作不会被撤回。

本机为节约空间用 `rsync -rlpc --link-dest` 复用 #142 内容和权限相同的文件。主进程、界面与启动脚本另行复制，独立普通文件 365 个，共 16,258,149 字节。比对无差异。请勿原地改写共享文件。新机器按上文构建新目录。

## 对照与边界

- [上游产品说明](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/docs/board.md)定义实验开关、六列任务状态、三种过滤范围、两种视图和分派行为。[Exact 看板用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/tests/board.test.contract)是交互对照。沿用其示例任务 Draft the launch post、Check the numbers 和紧急优先级。
- [上游 Exact 客户端](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/logic/board/board.ts)的卡片转换、表单验证和变更请求直接参与构建。[状态和优先级](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/src/board/shapes.contract)由固定提交生成。使用上游 [useColumnDrag](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/ui-web/src/hooks/use-column-drag.ts) 处理跨列移动，以 DS-Bot 的 Dialog、SelectMenu、Choice 和 SwitchRow 呈现。
- DS-Bot 提供 Chief、TEAM_TOOLS、群任务、成员身份、群消息、原生备注与状态文件。Hivebot 提供[本地适配](../../../integrations/rakazo/ticket-store.mjs)、[看板界面](../../../integrations/rakazo/tickets.js)和[打包接线](../../../integrations/rakazo/tickets.py)。原生活动任务按更新时间区分待办与进行中，成员更新后待办标记失效。看板评论使用本地任务备注，限 500 字符、最近 50 条，不会主动唤醒成员。
- 公开契约未列出[这七个客户端操作](routes.tsv)。本地列表、详情和评论从群快照读取，四项写操作走桌面宿主，保留条件保存和冲突检查。测试中的上游读请求使用内存数据。该表与 550 条公开 RPC 分别核对。没有部署云端任务 API。
- 仍需补齐上游独立后台执行、Bot 主动发起的完整操作、跨设备与服务器实验策略、跨群汇总、详情直达聊天、右键快捷操作、完整历史和移动端。尚未核验真实外部模型、Windows 桌面与独立小组验收。

### 公开契约以外的调用

[静态清点脚本](exact.mjs)用 TypeScript 5.9.3 读取固定 Git 对象。`apps/exact/logic` 下 113 份 TypeScript 文件有 491 处直接 `rpc(...)` 调用。展开三个条件分支和一处有枚举限制的钱包路径后，得到 [326 个不同路径与行号](exact.tsv)，其中 319 个能映射到公开契约，另 7 个都来自看板。范围限于上述命名调用，不含其他客户端、别名或封装调用。此清点不能说明 326 项都已移植。

如需复核，准备固定提交的 `RAKAZO` 检出目录后运行下列命令。

```bash
ts=$(mktemp -d)
npm install --prefix "$ts" --ignore-scripts --no-audit --no-fund typescript@5.9.3
NODE_PATH="$ts/node_modules" python -B work/p10-product-polish/comparison/verify.py "$RAKAZO"
```

## 如何复现

先按[双层隔离说明](../quiet-replay/README.md)和[回放环境](../agent-cu/README.md)准备 Xvfb、Playwright、Pillow、Tk、zstandard 与 websocket-client。脚本用临时 HOME，不连接登录桌面的显示、总线、朗读服务或输入法。若未安装上一版，可省略 main 命令末尾的 `"$old"`，此时不会检查回退。上一版源代码为 [a1486504](https://github.com/CrepuscularIRIS/Hivebot/tree/a148650450e52d58ace50d5b56e7f62705c45ac3)。

```bash
set -eu
app="$HOME/.local/opt/hivebot-tickets-v4"
old="$HOME/.local/opt/hivebot-team-asks-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/tickets/verify.mjs" "$host/upstream/page-kit" "$host"
bash "$p/inbox/replay.sh" "$app" "$out/main" tickets main "$old"
for mode in dispatch guard zh edge; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" tickets "$mode"
done
python -B "$p/comparison/verify.py"
(cd "$p/tickets" && sha256sum -c SHA256SUMS)
```

[桌面回放](replay.py)通过宿主接口准备成员和群，使用 DS-Bot 的 Computer Use 驱动点击、拖动，Playwright 操作其余控件并核对状态。dispatch 采用本地脚本模型，执行工具的 DSH 和群状态写入均为实际安装版本。[逻辑复验](verify.mjs)通过内存存储模拟落盘出错、并发变更、派发确认丢失和越权请求。

## Linux 验收记录

| 场景 | 核对结果 | 证据 |
|---|---|---|
| 实验开关 | 首次进入无入口。开启后能新建，重启保持，关闭后入口消失 | [启用](enabled.png) · [空列表](empty.png) · [禁用](disabled.png) |
| 建卡与移动 | 手动排期保留同一原生 ID。将卡片拖至待审核的列标题，再撤销回待办。表格中可改为受阻 | [主日志](main.txt) · [表单](new.png) · [六列](board.png) · [移动](moved.png) · [表格](table.png) |
| 编辑与恢复 | 改标题、评论、优先级、改派、归档、恢复，附完成摘要。未完成过滤隐藏已完成卡片。重启和同 HOME 回退仍读到原 ID 与结果 | [详情](detail.png) · [过滤](open.png) · [重启](restart.png) · [上一版](rollback.png) |
| 派发 | Nova 用 group_task 更新为待审核，再提交结果。两个工具调用指向同一张卡。重启读到完成状态 | [派发日志](dispatch.txt) · [结果](result.png) |
| 并发和范围 | 编辑期间通过原生 task-cancel 取消任务，旧标题写入被拒。Esc 先确认丢弃草稿。另一群为空，原群详情看到已取消卡片 | [日志](guard.txt) · [冲突](stale.png) · [群入口](group.png) |
| 中文深色 | 从宽窗缩至 390 × 844、减少动效，弹窗保留。内容宽度和滚动宽度均为 340 px。菜单修改状态后重启仍为待审核 | [修复前](before-resize.png) · [修复后](narrow.png) · [详情](narrow-detail.png) · [日志](zh.txt) |

[构建记录](build.txt)包含空 HOME 启动与重启，728 项通过，跳过 Windows 专用测试 1 项。[回归](checks.txt) · [安装文件](runtime.txt) · [校验和](SHA256SUMS)。

[开发复盘](iterations.txt)记录了原生控件检查和 Pstack 完整性检查拦下的两次错误。已改用 DS-Bot 控件，原样保留 Pstack 三个文件。上游拖动钩子在原样接入后，列顶部距边缘 6 px 的落点仍有[漏接记录](missed-drop.txt)。鼠标从标题移动到列背景时收到 dragleave，缺少 drop。一度将所有列的子控件都排除在命中范围外，结果连起点的拖动也被取消。最终仅处理列标题和当前目标列的子元素。[边缘复测](edge.txt)核对 drop 事件、群任务状态、撤销及重启。

另用安装版 group_task 在内存中连续建卡 20 次，交替指定两名负责人。每次拒绝一次重复建卡、一次非负责人完成和一次过期状态修改，然后由负责人提交结果并从 JSON 重读。仅这一组逻辑跑了 20 轮，产品主路径的 20 轮端到端验收仍待执行。

[群任务看板草稿 PR #143](https://github.com/CrepuscularIRIS/Hivebot/pull/143) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/143/checks) · [实现 53450b8b](https://github.com/CrepuscularIRIS/Hivebot/commit/53450b8b1ccf087b343ef5dfb80b1afe84a9b4a7)
