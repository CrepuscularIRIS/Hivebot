# 在 DS-Bot 内用集合跟踪交付

2026-12-26 · [迁移计划](../comparison/PLAN.md) · [集合接口](routes.tsv) · [页面接口](../reply-pages/routes.tsv) · [上轮 Page Kit](../page-kit/README.md)

**试用入口**　打开「电脑 → 集合」，建立一个带状态和日期的清单。表格、列表、看板、日历共用同一份本机记录。演示不需要模型密钥。当前只面向 Linux x64，外部服务默认关闭，聊天模型用接收方自己的凭据。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-collections-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-collections-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 三分钟演示

| 时间 | 操作 | 预期 |
|---|---|---|
| 0–25 秒 | Computer → Collections → New list，输入 Delivery，保留两个选项 | [创建](create.png)后显示四种视图 |
| 25–50 秒 | Add，输入 Prepare release、今天日期和 Check screenshots，点 Add | [表单](form.png)保存到[表格](table.png)，搜索 SCREENSHOTS 能找到它 |
| 50–80 秒 | Board，把卡片拖到 Done 列标题，再点开改为 Ready to ship | [已完成](board.png)，日历[当天](calendar.png)显示新标题。拖动困难时可打开卡片改状态 |
| 80–120 秒 | Pin，再点 Copy read-only page，关闭弹窗。到 Pages → New page，标题填 Release checklist，在正文粘贴并保存 | [授权前](consent.png)可核对集合名和字段。选择 Read only 后[读取](reader.png)，没有新增按钮。Disconnect 立即断开 |
| 120–155 秒 | 重启试用窗口，在聊天侧栏点 Delivery。打开记录，删除后点 Undo | [重启](restart.png)后保留 Done 状态，[撤销](undo.png)后恢复记录 |
| 155–180 秒 | Rename，Archive，回到 Archived 打开集合并恢复 | 置顶已取消，原记录完整。再次打开 Release checklist 时重新授权 |

上表为排练时长。自动回放使用隔离桌面里的真实窗口、前台 Cua Driver 点击和拖放，Playwright 填表及断言。浅色、深色各跑一遍，未计入新人安装或连续三遍展示验收。另一个客户端通过同一台机器上的宿主接口改备注，已打开的只读页从 Check screenshots 刷新为 [Follow received](live.png)。没有把它计作两台设备或两个真实窗口。

## 行为、授权与来源

- **Rakazo** 提供[字段和默认选项](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/artifacts/collections.ts)、[值校验](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/collections/record-values.ts)、[表格、看板与编辑器](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/page-kit/src/kit/records.tsx)和页面运行时。[原版表格](stock-table.png)与[原版看板](stock-board.png)由未叠加 DS 主题的原版查看器运行同一模板，宿主返回测试数据。原版和移植版均核对拖动改为 done。对照未启动整套 Rakazo 网站或 PostgreSQL。
- **DS-Bot** 提供原生电脑入口、命令面板、对话框、侧栏、主题与宿主写入权限。**Hivebot** 实现[集合管理](../../../integrations/rakazo/collections-ui.js)、[视图模板](../../../integrations/rakazo/collection-view.jsx)、[页面授权](../../../integrations/rakazo/pages-ui.js)和[本机 SQLite 存储](../../../integrations/rakazo/collections.mjs)。按[上游服务](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/content/page-collections.ts)核对字段投影、可写操作、只读和创建重试。按[原版分页](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/artifacts/collection-reads.ts#L10-L79)每批读取 500 条，游标由创建时间和记录 ID 组成，原版客户端最多载入 5000 条。每页每分钟限读 600 次、写 120 次。本机通过变更序号轮询，约每 1.5 秒核对一次，关闭后停止。
- 集合入口只运行内置模板。自定义页面必须先声明源，使用者在查看器外授权后才能读数据。只读模板仅含集合 ID 和页面代码。需要自定义写入时，可在可信私有页面内将复制来的声明改为 `{"items":{"collection":"原有ID","fields":["title","status"],"allow":["update"]}}`，保留外层 `/* page-sources … */` 注释与正文。重新打开时可仅授权读取。编辑必须来自真实手势，不能借此新增、删除或读写备注。请勿在不可信页面连接敏感集合。页面可处理获准的内容，断开无法收回已展示的数据。
- 授权仅在本次查看中有效，不能转给远端或 Bot。关闭页面、断开、页面改版、集合归档或重启后，旧凭据不能再读写。未触及 Chief、系统快捷键、模型密钥和原生审批策略。

## 实测、回退和缺口

[浅色回放](run.txt) · [深色回放](dark.txt) · [深色看板](dark-board.png) · [深色表单](dark-form.png) · [深色更新](dark-live.png) · [既有群聊页面](kit.txt) · [上游对照](origin.txt) · [存储与授权](storage.txt) · [升级回退](upgrade.txt) · [安装摘要](runtime.txt) · [构建与回归](checks.txt)

**分页修正**　初版按 100 条和单 ID 游标分页。[首次浅色实走](first.txt)、深色和群聊回放对应[初版摘要](prior-runtime.txt)。复查上游数据库层后改为每批 500 条和时间加 ID 游标。两次安装摘要中只有宿主 collections.mjs 变化。新版实走见浅色记录。安装版存储测试写入 503 条不同记录，按 500 和 3 返回，模拟推进限流时钟验证第 121 次写入会被拒绝。另用上游 pageOf 处理 501 条同一时刻的夹具，核对 afterCursor 的并列排序和本机对原版游标的兼容性。

基线见 [PLAN](../PLAN.md)。DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Pstack v1、Node 24.24.0、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K。空 HOME、静音隔离显示，模型为本机 litellm/ui-replay。首次拖动落到列顶部边缘，卡片未移动，后续明确投到列标题，记录可信 drop 事件并复核持久化状态。列边缘命中范围仍需打磨。群聊页面重启回放仍记录到首次窗口关闭时的本机 /api/bot 连接拒绝，重启与状态恢复断言通过，来源待定位。

按[桌面回放说明](../agent-cu/README.md)准备依赖。`RAKAZO` 指向干净的 ed5775f 检出，对照脚本执行该提交里的字段投影、去重和分页函数。`chrome` 指向 Playwright 自带的 Chromium headless shell。运行桌面脚本请使用下列隔离入口。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-collections-v2"
old="$HOME/.local/opt/hivebot-page-kit"
assets="$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
node "$p/collections/verify.mjs" "$assets" "$app/resources/app/node_modules/ds-bot/src/host"
node "$p/collections/compare.mjs" "$RAKAZO" "$assets"
node "$p/collections/upgrade.mjs" "$old" "$app"
chrome=$(find "$HOME/.cache/ms-playwright" -name chrome-headless-shell -type f | head -1)
bash "$p/quiet-replay/run.sh" python -B "$p/collections/reference.py" "$assets" "$chrome" "$out/stock"
bash "$p/inbox/replay.sh" "$app" "$out/light" collections
bash "$p/inbox/replay.sh" "$app" "$out/dark" collections dark
bash "$p/inbox/replay.sh" "$app" "$out/kit" kit group
(cd "$p/collections" && sha256sum -c SHA256SUMS)
```

**回退**　退出当前试用窗口，执行 `"$old/hivebot/integrations/rakazo/local-start.sh"`。旧版能编辑普通页面，不能管理集合。切回新版即可再次读取集合。临时库完成了旧版 → 新版 → 旧版 → 新版实测。归档保留数据，不等于彻底删除。

**仍待验收**　关系、活动、复杂字段编辑、真实远端账号和权限、移动端、跨端同步、断线补发、Windows 桌面及独立验收。列表使用紧凑表格呈现，日历按本机日期字段标记，尚未实现上游跨日时段和日历内直接编辑。集合的十条接口中八条有本机部分证据，页面三十条中十三条有本机部分证据，均未判定为完整接口通过。

[本机集合草稿 PR #107](https://github.com/CrepuscularIRIS/Hivebot/pull/107) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/107/checks) · [实现 0fa1cd17](https://github.com/CrepuscularIRIS/Hivebot/commit/0fa1cd1707b51787a034cf66349dde758ac11913)

[分页修正 41e91925](https://github.com/CrepuscularIRIS/Hivebot/commit/41e919257c8d218f5a64d181a101584f743c7406)
