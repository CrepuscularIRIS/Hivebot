# 监听命令输出和只读工具

2026-12-26 · Linux x64 · [总计划](../PLAN.md) · [任务接口](../routines/routes.tsv) · [六种变化来源](../file-watch/sources.tsv)

**场景**　每 5 分钟检查一次发布状态。第一次只记录现状。若产品由测试中变为可发布，给负责的私聊 Bot 一条通知。重复检查没有变化，不调用模型。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-source-watch-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-source-watch-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 三分钟试用

先在 DS-Bot 中准备一个私聊 Bot，使用你自己的模型凭据。保持桌面打开，通知会调用模型，可能产生费用。演示前请准备好独立的非敏感工作目录。只想看效果时，可用本文末尾的离线回放，无需接入外部模型。

| 时间 | 操作 | 可观察结果 |
|---|---|---|
| 0:00–0:30 | 在该 Bot 已获授权的工作目录中创建 `releases.json`，内容见下方 | 示例只有一项，初始状态为 `pending` |
| 0:30–1:00 | 「电脑 → 定时任务 → 新建任务」，模式选提示词，收件人选私聊 Bot，任务名填「发布通知」，指令填「告诉我哪个产品可以发布」。选「输出 → 选择来源」 | [新建任务](new.png)，无需另填执行时间 |
| 1:00–1:30 | 选「命令」，填 `cat releases.json`。JSON 字段填 `id, status`，匹配条件填 `{"where":{"status":["ready"]}}`，间隔填 5 分钟 | 点[核对](review.png)，检查来源、指令和时间。返回修改不会运行命令 |
| 1:30–2:00 | 点「开始监听」，展开任务，打开「输出监听」。将文件里的 `pending` 改成 `testing`，保存，点「立即检查」 | [已投递 0 次](quiet.png)。状态改变但未满足条件 |
| 2:00–2:30 | 再把 `testing` 改成 `ready`，保存后手动检查。演示自动模式时额外等待完整 5 分钟 | [只投递一次](changed.png)，显示变化的产品名称 |
| 2:30–3:00 | 「投递记录 → 查看回复」，重启后再次检查，随后暂停或删除演示任务 | [跳到原回复](reply.png)，没有重复投递。模型回复时间另计 |

```json
{"items":[{"id":"linux","name":"Hive Desktop","status":"pending"}]}
```

## 改用只读工具

在 DS-Bot「插件」里配置自己信任的 Streamable HTTP MCP 服务，给目标 Bot 启用。把密钥保留在插件配置里。点击「输出 → 选择来源 → 只读工具」，选择插件和工具。列表只显示 Bot 有权使用、明确标注只读且通过名称检查的工具。选择插件或核对时会读取工具清单，确认前不会执行工具。

![原生深色任务表单中的参数与筛选条件](tool-source.png)

- [测试插件](replay.py)提供 `list_releases`，参数为 `{"project":"hive"}`。另有两个故意不合规的工具，[选择器](tool-allowed.png)中都不应出现。实际使用时请依接入方提供的参数填写。
- 日期参数可以填 `{"since":"{{today-2d}}"}`。只有完整的日期标记才会被替换，按所填时区在每次检查时计算。也支持 `{{today}}` 和 `{{today+2d}}`。
- JSON 字段选填。第一个字段用于识别记录，可再加四个要比较的字段。设置条件后，只有新增或变化且符合条件的项目才触发，移除不触发。没有条件时可以报告已移除项目。超出 2,000 个跟踪项后，原版停止逐项记录，带条件的检查会等待重新建立有效基线。
- 不跟踪字段时比较全部输出，可能把最多 1,500 个字符和省略号交给模型。确认前请核对内容是否适合发送。**不要把密钥或敏感数据写入命令、参数和样例文件。** 任务设置、已跟踪字段的签名及最近摘要保存在本机。工具返回的文字属于外部数据。

## 权限、失败和回退

| 情况 | 处理方式 |
|---|---|
| 命令无法执行 | Linux 通过 DS-Bot 的检查脚本策略后，使用 bubblewrap、`prlimit` 和 `/bin/sh`，工作目录以只读方式挂载为 `/work`。不继承登录环境、外网、用户主目录或密钥。可用系统程序和临时目录。只运行自己看过的命令，工作目录本身可能包含敏感文件 |
| 退出非零、超时、输出过大 | [检查失败后暂停](paused.png)。核对工作目录与相对路径，减少输出和耗时。标准输出上限 1 MiB，墙钟上限 30 秒，CPU 上限 10 秒。沙箱不可用时不改用宿主 Shell |
| 工具消失或被拒绝 | 检查 Bot 权限和插件。批处理、显式审批、可能写入或没有只读声明的工具不可用。暂时调用失败会重试一次，连续失败暂停。授权、工具定义或执行目录变动时需重新核对。工具提供者可能错误标注行为，只接入可信服务 |
| 投递不确定 | 先核对会话和回执。系统停止重发，重新确认来源前不继续触发 |
| 修改和回退 | 「更改」后重新核对并确认，新的首次结果建立基线，历史回执保留。退回 [#117](../web-watch/README.md) 前暂停全部输出任务，退出新版，再运行 `"$HOME/.local/opt/hivebot-web-watch/hivebot/integrations/rakazo/local-start.sh"`。旧版无法理解输出触发器，请保持暂停，切回新版后再核对并恢复 |

## 离线演示与复查

按[隔离环境教程](../agent-cu/README.md)准备依赖。在上面的 Node 环境下执行。桌面脚本使用临时 HOME、独立 Xvfb、真实 Electron、DSH、CuaDriver 点击与 Playwright 输入及断言。模型为本机 litellm/ui-replay，插件为本机回环服务。第一条演示约一分钟。第二条含完整五分钟等待，可去掉 `auto` 快速彩排。

```bash
set -eu
p=work/p10-product-polish
d="$p/source-watch"
app="$HOME/.local/opt/hivebot-source-watch-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
out=$(mktemp -d)
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/tool" source-watch tool
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/command" source-watch command auto
HIVE_SANDBOX_TEST=1 node --test integrations/rakazo/source-watch.test.mjs
HIVE_SANDBOX_TEST=1 node "$d/verify.mjs" "$host/upstream/page-kit" "$host"
# 若保留了上一版，在上一行末追加下方路径作为第三个参数验证回退
# "$HOME/.local/opt/hivebot-web-watch/resources/app/node_modules/ds-bot/src/host"
# 原版测试需要含固定提交的 Git 检出和 Vitest 下载环境
python -B "$d/reference.py" "$RAKAZO" "$host/upstream/page-kit"
(cd "$d" && sha256sum -c SHA256SUMS)
```

## 暂停状态复查

初次自动回放中，删除演示文件后详情提示命令失败并暂停，关闭详情后[旧列表](stale-list.png)仍显示暂停按钮。现已在关闭监听详情时刷新 DS-Bot 的任务列表。复查时先[核对错误提示](paused.png)，再关闭详情，检查[列表状态和恢复按钮](resume.png)与宿主任务状态一致。可对照[手动回放日志](manual.txt)和下方自动检查记录。

修改来源后，详情的投递次数从新基线开始计数。之前的回复仍可从该任务的投递记录打开。

## 证据和边界

- **基线**　Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，i9-14900K，DS-Bot 0.4.15，Node 24.24.0，DSH 0.3.0-rc.5，Pstack v1。[安装指纹](runtime.txt) · [构建与测试](checks.txt)。
- **上游**　Rakazo ed5775f 的[工具审批](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/runs/action-approval.ts#L81-L144)、[结果比较](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/routines/routine-watch-reading.ts)、[日期参数](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/routines/routine-watch-args.ts)。提取完整测试组，对安装版导出函数运行，[39 项通过](upstream.txt)。
- **适配**　DS-Bot 提供任务表单、动效、插件和会话工具权限。Hivebot 负责[来源选择](../../../integrations/rakazo/source-watch-ui.js)、[执行隔离和授权绑定](../../../integrations/rakazo/source-watch.mjs)、[接入原生检查流程](../../../integrations/rakazo/routines_patch.py)。[宿主检查](host.txt)使用真实 SQLite 与模拟工具、时钟、会话，另测实际命令子进程。
- **桌面**　[浅色自动检查](run.txt) · [截图时间](capture-times.txt) · [深色工具回放](tool.txt) · [工具结果](tool-changed.png) · [保留回执](tool-revised.png)。同包另测 [MCP 事件](event.txt)、[商品补货](stock.txt)、[文件变化](files.txt)。
- **剩余**　六类来源均仅在部分本机路径上验过。尚未覆盖远端主机、平台连接器、组织审批规则、密钥绑定和联网命令、完整系统通知、真实模型、Windows 桌面及交叉验收。

[命令与工具输出监听草稿 PR #118](https://github.com/CrepuscularIRIS/Hivebot/pull/118) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/118/checks) · [实现 b2ab21b8](https://github.com/CrepuscularIRIS/Hivebot/commit/b2ab21b82fdfec658e8e209c54dd2c60710c0297)
