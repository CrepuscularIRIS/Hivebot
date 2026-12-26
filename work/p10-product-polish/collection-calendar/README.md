# 在日历里安排工作和跟踪任务

2026-12-26 · Linux x64 试用 · [基线](../PLAN.md) · [全量计划](../comparison/PLAN.md) · [日历接口](routes.tsv) · [集合接口](../collections/routes.tsv)

在「电脑 → 日历」添加日程，或在「电脑 → 集合」中为已有任务设置时间。工作区日历会显示两者。已安排的任务仍保存在原集合，点日历中的任务就能打开原记录。演示无需模型或密钥，外部服务默认关闭。聊天模型由接收方自行配置。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-collection-calendar/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-collection-calendar"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 三分钟演示

| 计时 | 操作 | 检查 |
|---|---|---|
| 0–1 分钟 | 进入「电脑 → 日历 → 新建日程」，标题填 Release window。开始选今天 21 点，结束选后天 00 点。保存。 | [月历](month.png)中今天、明天各显示一次，后天没有。可对照[深色截图](month-dark.png)。 |
| 1–2 分钟 | 点一条日程，编辑为全天，最后一天选明天，改名为 Launch review。保存后切换到议程。 | [全天表单](edit.png)填写实际最后一天。[两周议程](agenda.png)列出两天，前后箭头每次移动七天。重启后日程仍在。 |
| 2–3 分钟 | 打开已有的带日期集合。点击集合底部「日历」，点今天的任务，在「设置时间」里填 13:30 至 14:30。再从工作区日历点这项任务。 | [回到同一条记录](scheduled.png)，还能看到备注、关联和活动。若无数据，先按[集合教程](../collections/README.md)建一条今天的记录。 |

**如何撤销**　普通任务在「记录详情 → 设置时间」中选择「清除时间」，工作区日历随即移除这项排期，集合日历仍可按原日期展示。直接创建的日程可在工作区日历里点开，选「删除日程」并确认。删除采用软删除。仅取消计划且想日后查看时，编辑状态为「已取消」，勾选「显示已取消」即可找回。

## 适配边界

- DS-Bot 提供电脑面板、命令搜索、弹窗、图标、选择器和主题。Hivebot 接入独立日历入口、集合日历、记录详情与本机存储。沿用 Pstack、原审批及用户凭据策略。工作区日历与 DS-Bot 自带的定时任务入口独立。
- 直接复用 Rakazo ed5775f 的[本地日期算法](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/calendar/local-day.ts)、[日历输入和输出约束](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/artifacts/calendar.ts)和[系统集合定义](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/artifacts/collections.ts#L46-L59)。按[工作区日历](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/space/Calendar.tsx)组织六周月历和十四天议程。每格工作区最多四项，[集合日历](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/components/views/calendar-view.tsx)最多三项，在 Hivebot 中还可点[剩余数量](overflow.png)查看该日起的议程。
- [上游集合日历来源](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/artifacts/calendar.ts)按重叠区间读取，最多查询 186 天、扫描 2000 项、返回 500 项。到达上限时界面会提示。新日程使用独立的系统集合，禁止归档。其他集合记录须返回原记录修改。未排期的旧日期仅在所属集合中展示，设置时段后不会重复显示。时间独立保存，自定义页面拿不到起止时间。页面获授权后仍可按范围访问普通字段。
- 本轮覆盖 [D08、D10](../comparison/FEATURES.md) 的部分本机行为。日历四条接口仍缺多成员权限、服务端事件和跨端同步。范围查询还缺例行任务、会议、预订及其他来源。未验收移动端 D17、D18、Windows 桌面和独立交叉验收。未提供远程同步或会议提醒。

## 复验

[安装目录摘要](runtime.txt)和[构建与回归](checks.txt)对应 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K。回放使用空 HOME、[独立静音显示](../quiet-replay/README.md)和本机 litellm/ui-replay。

- [浅色含五条同日记录](run.txt)和[深色](dark.txt)使用真实 Electron、CuaDriver 点击、Playwright 填表与断言。直接创建、编辑、删除经界面完成。普通集合测试通过接口预置日期记录。另回归[原集合操作](collections.txt)与[双向关联](links.txt)。
- [原组件对照](reference.txt)在 Chromium 中运行固定提交的 React 集合月历，替换外围按钮、图标与翻译，核对 42 天、三项和余量、点记录、切月和返回今天。无上游服务及全站样式对照。
- [数据对照与回退](storage.txt)运行上游真实查询函数，以模拟 Prisma 行和本机 SQLite 比较排序、跨日及取消筛选，校验纽约、柏林、上海、UTC 的夏令时边界、闰日和跨年。另验失败回滚、陈旧编辑、上限和旧版兼容。

准备[桌面回放依赖](../agent-cu/README.md)并设置 `RAKAZO` 指向干净的 ed5775f 检出。`old` 指向[上轮版本](../record-links/README.md)，只在往返验证时需要。

```bash
set -eu
p=work/p10-product-polish
d="$p/collection-calendar"
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-collection-calendar"
old="$HOME/.local/opt/hivebot-record-links"
host="$app/resources/app/node_modules/ds-bot/src/host"
assets="$host/upstream/page-kit"
node "$d/verify.mjs" "$assets" "$host"
node "$d/compare.mjs" "$RAKAZO" "$assets"
node "$d/upgrade.mjs" "$old" "$app"
for suite in record-links collections page-kit; do node "$p/$suite/verify.mjs" "$assets" "$host"; done
mkdir "$out/deps"
cp integrations/rakazo/kit/package*.json "$out/deps/"
npm ci --prefix "$out/deps" --ignore-scripts --no-audit --no-fund
chrome=$(find "$HOME/.cache/ms-playwright" -name chrome-headless-shell -type f | head -1)
bash "$p/quiet-replay/run.sh" python -B "$d/reference.py" "$RAKAZO" "$out/deps" "$chrome"
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/light" collection-calendar overflow
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/dark" collection-calendar dark
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/collections" collections
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/links" record-links
(cd "$d" && sha256sum -c SHA256SUMS)
```

**回退**　退出试用版，执行 `"$HOME/.local/opt/hivebot-record-links/hivebot/integrations/rakazo/local-start.sh"`。旧版可读写普通记录，看不到时段，也不识别系统日历的归档限制。已在临时库验证升级、回退改标题、再次升级，原日期、两项时段和标题均保留，旧授权失效。

[工作区日历草稿 PR #109](https://github.com/CrepuscularIRIS/Hivebot/pull/109) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/109/checks) · [实现 ae95ca94](https://github.com/CrepuscularIRIS/Hivebot/commit/ae95ca944e0ed2770ec1b752d6cb86e1a8db63bc)
