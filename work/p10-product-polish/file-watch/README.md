# 只在工作文件变化时请 Bot 汇报

2026-12-26 · Linux x64 · [总计划](../PLAN.md) · [任务接口](../routines/routes.tsv) · [普通任务与时间计划](../routines/README.md) · [原定时任务升级记录](../routines/upgrade.txt)

打开 DS-Bot，在「电脑 → 定时任务」给私聊 Bot 选一组文件或文件夹。首次只记录现状。以后有变化时，Bot 会收到一条包含相对文件名和增删改类型的摘要。检查期间桌面需保持打开。选择私聊 Bot 并配置**你自己的**模型凭据，模型调用可能计费。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-file-watch-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-file-watch-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 约三分钟手动演示

使用可丢弃的 Bot 工作目录。在干净目录里准备下表中的文件，内容随意，不放个人信息或密钥。让演示用 Bot 只列出文件名。界面中的路径相对于这个 Bot 已获授权的工作目录。

| 用时 | 操作 | 对照 |
|---|---|---|
| 0:00–0:30 | 新建 `reports/old.txt`、`reports/plan.txt`、`readme.txt` 和 `unselected.txt` | 目录结构见[选择器](selection.png) |
| 0:30–1:00 | 打开「新建任务」，选提示词和私聊 Bot，名称填「汇报变动」，指令填「只列出本次变化的文件名，不读取文件」。运行条件选「文件」 | [原生表单](new.png)中出现「选择文件」 |
| 1:00–1:30 | 打开 `reports`，勾选[当前文件夹](folder.png)，回上一级再勾选 `readme.txt`。把 15 分钟改为 5 分钟，点「开始监听」 | 展开任务，打开「文件变化」。[3 个文件，0 次投递](watching.png) |
| 1:30–2:00 | 只改 `unselected.txt`，点「立即检查」。随后新增 `reports/today.txt`、给 `reports/plan.txt` 添加一行，删除演示文件 `reports/old.txt` | 第一次检查没有消息。在完成三项变化后再检查 |
| 2:00–2:30 | 点「立即检查」，或保持窗口打开、等待完整的 5 分钟自动检查 | [一次投递](changes.png)包含三类变化。自动方式需要额外等待 |
| 2:30–3:00 | 关闭弹窗，点「投递记录 → 查看回复」。重启，重新检查 | [定位到回复](reply.png)，无新变化就没有第二次投递。回复用时取决于模型 |

![文件变化的浅色界面](changes.png)

**选择与隐私**　每次可选 1–20 个相对路径，每 5–1440 分钟检查一次。勾选目录包括所有子目录和隐藏文件。文件名本身可能敏感，请选最小范围。检查器只查询名称、大小和修改时间，不打开普通文件。名称和签名会在本机保存，事件摘要交给模型前会经过 DS-Bot 脱敏。Bot 仍可依照原有权限和审批请求使用工具。不要将不可信目录的文件名当作指令。

## 异常与回退

- [选定路径消失](missing.png)时，恢复原路径再检查，或在「更改」中重新选择。系统保留上次有效记录，恢复原状不会再通知。整个工作目录被替换时需重新确认。如果选择页打开超过 5 分钟，重新进入后确认。
- [更改选择或间隔](revised.png)会重新建立基线，当前监听计数清零，历史回执保留。收到投递结果不明的提示时先核对聊天和回执，系统停止重试，避免重复发送。
- 最多保留 2,000 个文件的逐项记录。超过时只报汇总数量。若触及扫描预算、遇到不支持的路径或权限错误，请缩小目录，避免符号链接和其他挂载设备。内容变化但大小和修改时间都未变、或两次检查间改动后又还原时，无法检测。
- 演示后暂停并删除演示任务，确认列表不再显示，再清理演示文件。保留任务时先暂停，退出试用版，运行 `"$HOME/.local/opt/hivebot-event-only-v3/hivebot/integrations/rakazo/local-start.sh"` 返回[上一版](../event-only/README.md)。旧版无法解释文件触发器，请保持暂停，回新版检查路径后再恢复。这个流程不创建任何 DSH 定时器。

## 来源与验证边界

| 项目 | 可复核范围 |
|---|---|
| Rakazo ed5775f | 沿用[规则与间隔](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/routines/routine-watch.ts)、[变化判定](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/routines/routine-watch-reading.ts)。[参考测试](reference.mjs)从锁定提交取出[原扫描脚本](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/routines/routine-watch.ts#L290-L320)，以相同文件对照两边的结果。产品扫描器用 Linux 文件描述符遍历，未执行 Shell |
| DS-Bot 与 Hivebot | DS-Bot 提供任务表单、弹窗、图标、主题、工作目录、聊天和权限。Hivebot 增加[选择与状态](../../../integrations/rakazo/file-watch-ui.js)、[元数据检查](../../../integrations/rakazo/file-watch.mjs)、本机调度与 DSH 投递衔接 |
| 环境 | Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，i9-14900K，Node 24.24.0，DS-Bot 0.4.15，DSH 0.3.0-rc.5，Pstack v1。隔离 Xvfb、空 HOME、真实 Electron 与 DSH。CuaDriver 点击，Playwright 输入与断言，本机 litellm/ui-replay 替代公网模型 |
| 证据 | [自动触发](run.txt) · [截图时间（UTC）](capture-times.txt) · [深色手动检查](dark.txt) · [深色选择器](dark.png) · [MCP 事件回归](event.txt) · [回退、权限与上游对照](host.txt) · [构建与测试](checks.txt) · [安装指纹](runtime.txt) |
| 未覆盖 | 尚未复现原版所有检查失败后的暂停策略、无变化时可选的系统消息、所有任务来源、跨设备同步、平台服务和 Windows 桌面。只对照了上游脚本与判定函数，没有登录 Rakazo 线上服务。模型回放不能证明真实模型的回复质量 |

## 复验记录

首次深色回放中，检测到三个变化后出现“重新打开任务”的错误提示，计数仍为零。投递完成后写回状态时引用了作用域外的间隔变量。修正后使用本轮检查返回的间隔。相同操作下界面显示已投递一次，打开回执可到达对应回复，重启后未重复。详见[失败截图](before.png)、[修复后相同位置](after.png)、[断言与修正差异](delivery-fix.txt)。

## 剩余的变化来源

[六种来源及各自验收要求](sources.tsv)由测试逐项对照 Rakazo 的 `ROUTINE_WATCH_KINDS`。文件、MCP 事件、[公开 HTTPS 内容和商品补货](../web-watch/README.md)、[命令输出和只读工具](../source-watch/README.md)均已有部分 Linux 实测。DS-Bot 原有的定时执行脚本不计入输出变化监听。对照[上游失败与通知处理](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/routines/routine-watch.ts#L729-L905)，后续还需验证不同错误的重试、暂停和聊天提示。

## 复现

按照[隔离回放说明](../agent-cu/README.md)准备依赖。使用上面的 Node 环境。`RAKAZO` 指向包含固定提交的 Git 检出，回退验证还需预先保留上一版。

```bash
set -eu
p=work/p10-product-polish
d="$p/file-watch"
app="$HOME/.local/opt/hivebot-file-watch-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
old="$HOME/.local/opt/hivebot-event-only-v3/resources/app/node_modules/ds-bot/src/host"
out=$(mktemp -d)
node --test integrations/rakazo/file-watch.test.mjs
node "$d/reference.mjs" "$RAKAZO" "$host"
node "$d/verify.mjs" "$host/upstream/page-kit" "$host" "$old"
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/auto" file-watch auto
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/dark" file-watch dark
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/event" event-only dark
(cd "$d" && sha256sum -c SHA256SUMS)
```

[文件变化监听草稿 PR #116](https://github.com/CrepuscularIRIS/Hivebot/pull/116) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/116/checks) · [实现 b177a7ef](https://github.com/CrepuscularIRIS/Hivebot/commit/b177a7ef8d4152799fed0928431e5829709964c1)
