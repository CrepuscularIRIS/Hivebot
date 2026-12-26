# 在 DS-Bot 中安排任务并找到回复

2026-12-26 · Linux x64 试用 · [安装基线](../PLAN.md) · [功能验收表](../comparison/FEATURES.md) · [11 条任务接口](routes.tsv)

从「电脑 → 定时任务（Schedule）」或「设置 → 团队 → 定时任务」进入。创建一个每日任务，选好接收方和时区，保存后可在日历查看。模型由接收方自行配置。**立即运行和到点触发都会向原会话发送真实任务，可能产生费用。** 请先在测试会话操作。未配置模型时可先看[日历和集合](../collection-calendar/README.md)。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-routines-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-routines-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 三分钟演示

| 时间 | 操作 | 现场核对 |
|---|---|---|
| 0:00–0:40 | 新建 Daily review，选 Chief、每天、09:00、Asia/Shanghai，内容填 `仅回复 HIVE REVIEW OK` | [保存前](new.png)核对接收方与时区 |
| 0:40–1:10 | 点标题展开，编辑任务，换成 America/New_York。选每天 10:45，或选择 Cron 并输入 `15 11 * * 1-5` | [深色编辑器](cron-dark.png)内接收方锁定。保存后仍是一条任务 |
| 1:10–2:00 | 点立即运行，先取消。再核对接收方、文本后确认一次 | [确认框](confirm.png)关闭后看[投递记录](received.png)。下一次计划不变。投递成功只说明已进入会话 |
| 2:00–2:30 | 等模型回复，从该条投递记录点「查看回复」 | [定位到同一轮回答](reply.png)。群聊用「打开会话」。真实模型可能需要更长时间，不要反复发送 |
| 2:30–3:00 | 在[月历](month.png)点该任务，再点「管理任务」，暂停后重启 | [暂停与记录保留](restart.png)，月历不再显示。演示后确认删除测试任务，避免继续调用模型 |

## 验收依据

- **DS-Bot 与 DSH** 提供[任务列表、原生表单](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/client/schedules.js)、Chief、会话、暂停恢复、删除、调度和投递。[上轮界面](baseline.png)供对照。Hivebot 在同一列表加入编辑、时区、Cron、二次确认、投递记录、回复定位和日历联动。保留审批、Pstack 与原会话归属，远程入口不开放新增操作。
- **Rakazo** 以 [RPC 定义](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/routines/routines-rpc.ts)、[运行历史](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/routines/RoutineRunHistory.tsx) 和[日历计算](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/calendar/occurrences.ts)为准。复用了日期计算，运行仍由 DSH 负责。对照测试在已安装包上执行 6 个上游用例，未运行 Rakazo 云端。
- **夏令时修正**　纽约 2027-03-14 不存在 02:30。[第一版](before-runtime.txt)沿用上游结果，[多列一次 03:00](before.txt)。DSH 当天跳过该时刻。修正后日历跟随实际调度器，另测了跨月 Cron、周日和高频过滤。[日期、主机与日历回归](storage.txt) · [当前构建指纹](runtime.txt)
- **隔离实走**　Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX、i9-14900K，DS-Bot 0.4.15、DSH 0.3.0-rc.5、Pstack v1、Node 24.24.0。本机 litellm/ui-replay 仅对匹配的计划请求返回标记。真实 Electron、DSH 和 CuaDriver 在 Xvfb 中运行，Playwright 填表和断言，临时 HOME 与登录桌面、音频和会话总线隔离。[浅色](run.txt) · [深色](dark.txt) · [日历回归](calendar.txt) · [版本往返](upgrade.txt) · [构建与测试](checks.txt)
- **边界**　11 条任务接口中 6 条有本机部分证据。投递记录不证明模型完成，私聊只能定位当前会话可见回复。手动请求去重限当前进程。日历按规则预览，最多读 200 个任务、列出 500 个时间点，略过脚本和高频规则。停止执行、错过补跑、完整失败记录、事件源、提及、页面触发和跨端同步仍待验证或实现。Windows 桌面、真实网关、陌生用户限时安装及交叉验收均未在本轮完成。

## 复现与回退

准备[回放依赖](../agent-cu/README.md)和[上一版](../collection-calendar/README.md)，将 `RAKAZO` 指向干净的 ed5775f 检出。沿用上面的 Node 路径。回放自动创建临时环境，按顺序运行。

```bash
set -eu
p=work/p10-product-polish
d="$p/routines"
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-routines-v2"
old="$HOME/.local/opt/hivebot-collection-calendar"
host="$app/resources/app/node_modules/ds-bot/src/host"
assets="$host/upstream/page-kit"
node "$d/compare.mjs" "$RAKAZO" "$assets"
node "$d/verify.mjs" "$assets" "$host"
node "$p/collection-calendar/verify.mjs" "$assets" "$host"
node --test integrations/rakazo/routines.test.mjs
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/day" routines
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/night" routines dark
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/versions" routine-upgrade "$old"
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/calendar" collection-calendar
(cd "$d" && sha256sum -c SHA256SUMS)
```

回退前暂停不希望继续执行的任务，完全退出新版，再运行 `"$HOME/.local/opt/hivebot-collection-calendar/hivebot/integrations/rakazo/local-start.sh"`。回退应用不会撤销已发送的消息或取消原调度。四次启动使用同一个临时目录，通过桌面接口验证旧版创建、新版改周计划并等待一次性任务到点、旧版读取并暂停、再次升级仍保留原投递编号且没有重发。

[定时任务草稿 PR #110](https://github.com/CrepuscularIRIS/Hivebot/pull/110) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/110/checks) · [实现 0234e30a](https://github.com/CrepuscularIRIS/Hivebot/commit/0234e30a308ca0890466bcb11c8db7904dd65660)
