# 在 DS-Bot 中打开交互报表

2026-12-26 · [总计划](../PLAN.md) · [功能表](../comparison/FEATURES.md) · [30 条页面接口](../reply-pages/routes.tsv) · [旧版问答](../page-ask/README.md)

## Linux 安装和第一次试用

已装好本轮版本时，先退出旧试用窗口，再执行下方的 `app=` 和最后一行。首次安装需要 Ubuntu x64、Git、patch、Python 3.12、npm 和可用的 X11 图形环境。接收方自行取得 [DS-Bot 0.4.15](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，依照[安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的原版目录。以下命令从 Hivebot 仓库根目录运行。输出目录必须全新，构建失败可以重试，保留原版和上个试用目录。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-page-kit"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

默认从 GitHub 取 Rakazo 固定提交。已经有本地 Git 仓库时，可在 `--engine03` 后加 `--rakazo "$RAKAZO"` 指向该仓库，仍需 npm 下载依赖。两条构建路径的 Page Kit 产物已[逐文件比对](origin.txt)。

**无密钥看报表**　打开 Computer → Pages → New page，标题填 Delivery，内容粘贴 [release.jsx](release.jsx) 全文，保存后切换 Week / Month 并填写测试备注。请等待「已在本机保存」再关闭。独立页面没有收件人，示例中的提问和回复按钮需使用会话版。请勿输入密钥或敏感数据，当前版本的页面代码能读取该页已保存的字段。

**从聊天演示**　接收方自己配置支持工具调用的模型。给 Bot 发送「请调用 save_page，标题为 Delivery，source 原样使用下面的代码，回复包含工具返回的 mention。随后收到页面问题时请读取该页回答。」并附上 [release.jsx](release.jsx) 全文。实际模型可能改写代码或回复，固定演示使用文末回放命令。

| 用时 | 动作 | 验收点 |
|---|---|---|
| 0–45 秒 | 打开卡片，切到 Month，填写测试备注和 Which day is the release? | [初始 43](initial.png) 切为 [156](form.png)，支持[深色主题](group-form.png) |
| 45–75 秒 | 点击 Ask about release，检查[私聊](consent.png)或[群聊](group-consent.png)收件人后取消 | 显示 Not sent，聊天无新增提问 |
| 75–120 秒 | 重新发问，确认发送 | [等待](working.png)后[页内显示回答](answer.png)，[群聊](group-answer.png)回复来自页面作者，聊天里只有一问一答 |
| 120–165 秒 | 重启并打开同一卡片，点 Copy date | [周期和表单恢复](restart.png)，临时回答不重放，复制反馈显示 Copied date |
| 165–195 秒 | 在输入栏留一条未发文字，重新进入页面点 Draft reply | [私聊](draft.png)和[群聊](group-draft.png)都保留原草稿，附上引用和新文字，等待本人发送 |

## 实现和证据边界

- Rakazo [固定源码](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/page-kit/src)提供校验、组件、运行时和[查看器外壳](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/public/html-viewer.html)。[构建](../../../integrations/rakazo/page_kit.py)提取 Git 对象，验证 LICENSE 和 NOTICE，按锁文件安装并应用原版 Zod 补丁。[打包脚本](../../../integrations/rakazo/kit/bundle.mjs)收录 35 份依赖许可。本仓库不随本轮变更分发 DS-Bot 安装包。
- DS-Bot 提供原生窗口、主题、对话框、会话、引用和审批。DSH 运行工具。Hivebot 的[主机](../../../integrations/rakazo/page-kit.mjs)和[界面](../../../integrations/rakazo/pages-ui.js)把新建或编辑的合规 JSX 交给隔离查看器。固定问答按钮继续走已有原生实现。旧文本和回复快照不自动执行。本机临时端口只送出空查看器，页面正文在沙箱中加载。动态页不提供分享链接。提问需要真实交互和单次确认，问题与页面标题会进入会话，群成员可见，回答也会返回给页面。
- [原版读者状态](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/content/page-collaboration.ts#L176-L203)按账号隔离。本版只覆盖本地单用户配置，按页保留最新版本的 `usePageState`，普通 `useState` 不落盘。更新保留字段，超过 100 键或 64 KiB 时按原版规则淘汰最久未更新的旧键，过大的单次写入拒绝。历史版本只预览，删除页面会清除读者状态。保存有延时，立即强退可能丢失最后一次修改。Bot 读取工具不返回本机表单值，用户确认发送的问题除外。
- [上游对照](origin.txt)含 105 组状态合并与淘汰测试。79 个组件标签通过语法校验，未逐一实测。首次试跑发现 Metrics 传入 items 无法呈现数据，已改为 metrics，并断言真实数值切换。引用栏带原生引号，回放按标题包含关系核对。日志保留本机 /api/bot 请求取消和关闭首个窗口后重启前的连接拒绝。后续读取与重启断言通过，尚未定位关窗时的请求来源。
- 当前缺口包括集合、实时数据源、例程、外部链接、多人授权、分享动态页、跨设备同步及不受信页面的资源消耗限制。仅试用可信内容。未做真实模型、Windows 桌面、新人计时、连续三遍演示或跨组签字验收。

## 回放与回退

基线沿用 [PLAN](../PLAN.md)。Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K、DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1。本机 litellm/ui-replay 提供脚本回复，Bot 和群预置。每次回放使用空 HOME 和[静音隔离桌面](../quiet-replay/README.md)，在实际 Electron 窗口用 Cua Driver 点击，Playwright 填写和检查。只通过隔离脚本运行，避免占用登录桌面。

[私聊](run.txt) · [群聊](group.txt) · [静态问答](static.txt) · [私有页面](private.txt) · [拒绝审批](approval.txt) · [存储和权限](storage.txt) · [升级回退](upgrade.txt) · [安装摘要](runtime.txt) · [构建与测试](checks.txt)

按照[桌面回放依赖](../agent-cu/README.md)准备测试环境。`RAKAZO` 指向固定提交的干净检出，对照脚本会执行其中的指定函数。`old` 是保留的[上一版](../page-ask/README.md)。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
old="$HOME/.local/opt/hivebot-page-ask"
assets="$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
node "$p/page-kit/verify.mjs" "$assets"
node "$p/page-kit/compare.mjs" "$RAKAZO" "$assets"
node "$p/page-kit/upgrade.mjs" "$old" "$app"
bash "$p/inbox/replay.sh" "$app" "$out/dm" kit
bash "$p/inbox/replay.sh" "$app" "$out/group" kit group
bash "$p/inbox/replay.sh" "$app" "$out/static" ask
bash "$p/inbox/replay.sh" "$app" "$out/private" pages group dark
bash "$p/inbox/replay.sh" "$app" "$out/approval" approval
(cd "$p/page-kit" && sha256sum -c SHA256SUMS)
```

回退时退出所有试用窗口，运行 `"$old/hivebot/integrations/rakazo/local-start.sh"`。上一版将动态正文显示为文本，请勿在旧版分享或修改这类页面。重新启动新版可恢复交互和原有字段。升级测试只对临时数据库执行，保留原有页面历史，未改动日用数据。

[动态页面草稿 PR #106](https://github.com/CrepuscularIRIS/Hivebot/pull/106) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/106/checks) · [实现 ff8a0597](https://github.com/CrepuscularIRIS/Hivebot/commit/ff8a0597fcecead6f8bbe64dfb581daf8cac300b)
