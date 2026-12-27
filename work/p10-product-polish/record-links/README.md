# 从任务找到负责人，再看他负责的任务

2026-12-26 · Linux x64 试用 · [项目基线](../PLAN.md) · [迁移计划](../comparison/PLAN.md) · [集合接口](../collections/routes.tsv) · [页面接口](../reply-pages/routes.tsv)

在「电脑 → 集合」里，给一条任务选负责人。打开记录详情，可以从任务跳到人，也可以从人找到相关任务。两边共用同一条关联。演示使用本机数据，无需 API Key。外部服务默认关闭，需要对话时由接收方自行配置模型。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-record-links/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-record-links"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 三分钟试用

| 时间 | 你来操作 | 应看到的结果 |
|---|---|---|
| 0–1 分钟 | 在「电脑 → 集合」分别新建 Launch 和 People。前者添加 Prepare，后者添加 Robin。返回 Launch。 | 两份集合各一条记录。也可先看[集合演示](../collections/README.md)。 |
| 1–2 分钟 | 选「关联集合」，指定 People，输入 Owner，添加字段。打开 Prepare，选择 Robin 并保存。 | [选目标](field.png) 后出现[负责人标签](choose.png)。编辑期间「记录详情」暂不可用，保存后重新打开即可。 |
| 2–3 分钟 | 再点 Prepare → 记录详情 → Robin，把名字改为 Robin 2，保存、返回。 | [任务详情和活动](outgoing.png)可跳到[负责人的反向链接](incoming-dark.png)，返回任务可见新名字。 |

**清理演示**　重启后再打开任务核对关联。回到集合，选「关联集合 → 移除」，[确认移除](remove.png)会删除这个字段下的全部关联，保留两边的记录。只想解除一个人的关联时，在记录编辑器中点该人的标签并保存。演示集合可单独归档。

## 实现来源与边界

- DS-Bot 提供电脑面板、主题、对话框、按钮样式、图标及选择菜单。Hivebot 接入集合入口、详情导航、编辑与确认、SQLite 关联和活动记录。沿用 Pstack v1、原审批及凭据策略。
- Rakazo 固定在 [ed5775f](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e)。沿用 [Page Kit 关联选择器](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/page-kit/src/kit/records.tsx)、记录标题与校验。按[详情交互](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/space/collection-dialogs.tsx#L330-L510)展示最近 10 条活动，按[查询实现](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/artifacts/collections.ts#L855-L990)最多取 100 条。升级后本机创建、编辑、删除和恢复会记入活动，没有补造旧数据的历史。
- 每个集合最多 7 个关联字段，每个目标只能选一次。允许指向同一集合的其他记录。内置模板只读取其他目标集合的标题。只有内置模板能在用户点击后请求打开外层详情，详情和反向链接不回传给页面。自定义页面须在声明中包含关联目标并取得本次授权，写入还要有对应字段和动作权限。归档使旧授权失效，恢复后重新打开并授权。
- 仍缺多人空间隔离、真实远端服务事件、跨端同步、移动端与 Windows 桌面实走。当前 [D10](../comparison/FEATURES.md) 为部分覆盖。没有将本机活动等同于服务端审计日志。

## 如何复验

[安装目录摘要](runtime.txt)和[构建与回归](checks.txt)对应 DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K。桌面回放用本机 litellm/ui-replay、空 HOME 和[独立静音显示](../quiet-replay/README.md)，无需操作登录桌面。

- [浅色](run.txt)和[深色](dark.txt)均用本机接口预置两份集合和两条记录。CuaDriver 点击、Playwright 填表选项并断言，覆盖关联、跳转、改名、取消删除、重启和确认移除。[上一轮回归](collections.txt)另测手动建集合、看板拖放、授权断开和归档恢复。
- [数据与对照](storage.txt)含真实 SQLite 的事务、重试、权限、归档、冲突、503 条分页以及安装版本往返。对照脚本从固定提交取原函数，使用模拟 Prisma 行检查出入方向、隐藏行筛选和活动投影。此项未启动上游服务。
- 按[桌面回放说明](../agent-cu/README.md)准备依赖，`RAKAZO` 指向干净的固定提交。`old` 是[上轮安装](../collections/README.md)，只在版本切换测试中需要。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-record-links"
old="$HOME/.local/opt/hivebot-collections-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
assets="$host/upstream/page-kit"
node "$p/record-links/verify.mjs" "$assets" "$host"
node "$p/record-links/compare.mjs" "$RAKAZO" "$assets"
node "$p/record-links/upgrade.mjs" "$old" "$app"
node "$p/collections/verify.mjs" "$assets" "$host"
node "$p/page-kit/verify.mjs" "$assets"
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/light" record-links
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/dark" record-links dark
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/previous" collections
(cd "$p/record-links" && sha256sum -c SHA256SUMS)
```

**回退**　退出新版，运行 `"$HOME/.local/opt/hivebot-collections-v2/hivebot/integrations/rakazo/local-start.sh"`。已在临时库验证旧版 → 新版 → 旧版修改标题 → 再升级。两版的旧授权均失效，原关联和新标题保留。旧版不提供详情和关联编辑。版本回退不会撤销已确认的字段删除。

[记录关联草稿 PR #108](https://github.com/CrepuscularIRIS/Hivebot/pull/108) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/108/checks) · [实现 205dba02](https://github.com/CrepuscularIRIS/Hivebot/commit/205dba0255a3be9b257ca83f7b54ea4bd36aaebb)
