# 定时任务执行历史与停止本轮

2026-12-26 · Linux x64 试用 · [基线](../PLAN.md) · [11 条任务接口](../routines/routes.tsv) · [全量计划](../comparison/PLAN.md)

在「电脑 → 定时任务」展开任务，点「投递记录」。先看状态，再决定是否重试。**已投递**表示会话收到任务，**已完成**表示该轮正常结束并有可见回答。点击「查看回复」核对结果。模型提供方和密钥由使用者自己填写。立即运行、到点和离线补跑都可能计费。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-routine-runs-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-routine-runs-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 三分钟检查

| 时间 | 操作 | 预期和证据 |
|---|---|---|
| 0:00–0:40 | 按[上一轮说明](../routines/README.md)为测试用的 Chief 建每日任务，内容可用「列出十条报告检查项」 | 记录下次执行时间。建议在测试会话演示，保留默认审批 |
| 0:40–1:30 | 立即运行并确认。展开投递记录，在模型回答前点「停止本轮」，先选「继续运行」，再确认停止 | [运行中](running.png) → [确认](confirm.png) → [已停止](stopped.png)。短任务可能已经完成，可用下方慢响应回放复现。单次停止保留后续计划，已发生的操作不会撤销 |
| 1:30–2:10 | 打开原会话发新消息，重启后复查 | 新对话可以继续。[旧记录仍为已停止](restart.png)，不会误停后续回合 |
| 2:10–3:00 | 查看一条已完成记录，跳到原回复。演示结束后暂停或删除测试任务 | [完成状态与耗时](recovered.png) → [定位原文](reply.png)。要取消未来的触发请使用暂停，而非停止本轮 |

**故障恢复**　遇到[模型鉴权失败](unauthorized.png)可点「模型设置」进入 [DS-Bot 提供方列表](settings.png)。核实当前提供方、密钥和模型权限，先在原聊天发一条测试消息，再决定是否重新运行。先核对之前是否已产生外部操作。失败行只给出分类提示，不复制服务端原始报错。401 由隔离回放服务模拟，未用真实账号更换密钥。

## 结果与依据

- [浅色实走](run.txt)与[深色实走](dark.txt)（[截图](dark.png)）在独立 Xvfb、临时 HOME 和无登录总线的环境运行。CuaDriver 点击 DS-Bot 原生窗口，Playwright 填写消息与核对状态。模型为本机 litellm/ui-replay。慢请求在确认前保持连接，确认后连接断开，DSH 将结束原因记为用户取消。错误轮次、错误回执、未确认和停止后重放都被拒绝。
- [离线与版本往返](missed.txt)使用真实时钟。旧版退出时距每日任务触发还有 19.8 秒。新版补投时间为 14:44:27.865 UTC，对应 14:44:19 的计划，下一次推进至次日。旧版可读并暂停，重新升级后仍为同一回执，仅一次模型请求。
- [首次失败](before.txt) · [修复前截图](before.png) · [旧指纹](before-runtime.txt)。同一回合出现的任务变更通知被当成第二个任务，导致 401 显示为合并处理。现复用 DS-Bot 的[变更通知识别](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/host/schedules.js#L67-L76)和上下文分类。真实多条输入仍禁止单独停止。
- [上游与本机测试](host.txt)在已构建模块上执行 Rakazo [原始测试](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/routines/routine-runs.test.ts)中与四个复用函数相关的 14 例。另用 27 条合成回执验证分页、失效游标、时长和隐私。首屏 5 条，此后每次 20 条。依照[上游迟到判定](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/routines/routine-lateness.ts)，只有周期任务相对最近一次应执行时间至少晚 15 分钟才显示延迟。
- **归属与限制**　DS-Bot 提供主界面、Chief、任务表单和设置。DSH 提供调度、持久化回执、会话事件及取消。Hivebot 将[上游执行历史](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/routines/RoutineRunHistory.tsx)与[停止语义](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/routines.ts#L353-L377)适配到原生任务行，按回执和会话事件推导状态。仅允许停止当前私聊独立执行的一轮，保留排队消息。群聊、合并处理、子任务级联、跨端停止和远端授权仍待补齐。未验证长时间离线跨多次触发、崩溃时严格去重、Windows 桌面或外部交叉验收。
- [Cron、回复定位和删除回归](cron.txt) · [构建检查](checks.txt) · [试用版指纹](runtime.txt) · [独立重建比对](rebuild.txt)。Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，i9-14900K，DS-Bot 0.4.15，DSH 0.3.0-rc.5，Pstack v1，Node 24.24.0。试用目录在构建后同步了迟到判断的主机文件，独立重建目录与试用目录的 34 个记录项逐项一致。

## 复现与回退

准备[隔离回放依赖](../agent-cu/README.md)，`RAKAZO` 指向固定提交 ed5775f 的干净 Git 工作区。需要验证版本往返时，先准备[上一版](../routines/README.md)。以下命令在仓库根目录使用上面的 Node 路径，测试只使用本机回放模型。

```bash
set -eu
p=work/p10-product-polish
d="$p/routine-runs"
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-routine-runs-v2"
old="$HOME/.local/opt/hivebot-routines-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
assets="$host/upstream/page-kit"
node "$d/compare.mjs" "$RAKAZO" "$assets"
node "$d/verify.mjs" "$assets" "$host"
node "$p/routines/verify.mjs" "$assets" "$host"
node --test integrations/rakazo/routine*.test.mjs
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/light" routine-runs
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/night" routine-runs dark
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/offline" routine-missed "$old"
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/calendar" routines dark
(cd "$d" && sha256sum -c SHA256SUMS)
```

回退时先暂停无需继续运行的计划，退出当前版本，启动 `"$HOME/.local/opt/hivebot-routines-v2/hivebot/integrations/rakazo/local-start.sh"`。旧版可查看回执与暂停任务，不显示新增执行状态。不要同时运行两个版本或删除会话目录。

[任务执行历史草稿 PR #111](https://github.com/CrepuscularIRIS/Hivebot/pull/111) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/111/checks) · [实现 b3ca77ce](https://github.com/CrepuscularIRIS/Hivebot/commit/b3ca77ce7c03aeefd4767f05b3b2f8a095e1d74f)
