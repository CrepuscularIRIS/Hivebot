# 把 Bot 回复保存成私有页面

2026-12-26 · [目标](../comparison/PLAN.md) · [功能验收](../comparison/FEATURES.md) · [30 条接口逐项对照](routes.tsv)

## Linux 试用

使用者自行取得 DS-Bot 0.4.15 Linux x64 安装包。按[环境准备](../engine03/README.md#从-git-和自己的安装包构建)安装系统依赖、准备 Node 24 和干净的 `$scratch/base`，执行到 `git clone` 为止。在本分支仓库根执行以下命令。新构建用空的输出路径，已在本机装好此版本可直接运行最后一行（先设置 `app`）。

```bash
app="$HOME/.local/opt/hivebot-private-pages"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

1. 无需密钥即可在 Computer → Pages → New page 新建页面。标题填「交付 Roadmap」，内容粘贴下方示例，保存后用左上角搜索「交付」。[全局检索](palette.png)和[页面列表](list.png)都支持标题查找。
2. 若要从私聊或群聊创建，请自行配置模型，选择一条已有文字的 Bot 回复。[更多菜单](menu.png) → Create private page → [确认](confirm.png)。取消不会写入。确认后生成 v1 并打开[分享面板](private.png)，默认保持私有。[深色群聊](group.png)走相同流程。
3. 核对预览后才点 Enable local link。用本机浏览器打开复制的地址，撤销后刷新应得 404。再开启会换地址。仅同机持有完整链接者可读，链接内容不含源会话访问权。已被读者保存的副本不受撤销影响。
4. 完成后置顶、[编辑保存为 v2](edited.png)，退出并重启。点侧栏标题，选择 [v1 → Restore as new version](history.png)。应出现 v3，同时仍能读到 v2。删除需二次确认，会移除该页面的全部版本。

````text
Weekly signups
```chart
{"spec":{"title":"Launch report","marks":[{"type":"barY","options":{"x":"day","y":"total"}}]},"data":[{"day":"Mon","total":18},{"day":"Tue","total":27},{"day":"Wed","total":43}]}
```
Next review on Friday.
````

## 边界与回退

- DS-Bot 提供聊天投影、菜单、侧栏、搜索框、对话框、版本选择控件、主题和动效。Hivebot 增加[页面操作](../../../integrations/rakazo/pages-ui.js)、[来源校验](../../../integrations/rakazo/page-source.mjs)、[版本库](../../../integrations/rakazo/reply-pages.mjs)与[链接服务](../../../integrations/rakazo/page-links.mjs)。主机按会话和消息编号重新读取回复，拒绝远程通道和只读模式。不会自动复制用户提问、附件或内部思考。若回复自己复述了敏感内容，仍会进入正文。分享前请人工检查。
- 私有指当前 DS-Bot 本地资料目录。`hive-pages.sqlite` 是本机明文文件，无跨账号隔离承诺。首次明确授权才监听 `127.0.0.1` 随机端口。撤销立即移除链接，监听器随主机退出。编辑、恢复、删除或主机退出后需重新授权。链接勿写入日志、截图或聊天。
- 标题归一后最多 200 个 Unicode 码点。原文和序列化内容各限 256 KiB。支持文字及示例格式的单个 `barY` 标记，每张图至多 500 行。条长按绝对值展示，数字保留正负号。其他图形按文字保留。没有运行用户提供的 JSX 或脚本。
- #102 当时覆盖 7 条接口对应的部分本机行为。[会话页面](../chat-pages/README.md)后续补入会话内固定与页面引用，进展见[对照表](routes.tsv)。其他图表、远端身份与空间权限、审阅发布、页面应用和实时数据源待补。多窗口竞争、超长历史、Windows 桌面实走、真实网关与外组复查仍待验。
- **回退**　撤销测试链接，按需删除测试页，完全退出主机后启动[上一版 hivebot-unread](../unread-from/README.md)。旧版不显示页面。若保留数据，勿删除资料目录，切回本版可再查看。不要用旧版覆盖新目录。

## 对照与证据

固定 Rakazo ed5775f18219387c9f31d97cae4e241a1c96ea2e。[上游入口](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/message-hover-actions.tsx#L106-L136)与[创建逻辑](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/content/reply-page.ts#L47-L96)用于核对确认、初始版本和权限边界。按[产品用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/testkit/src/product/pages.postgres.test.ts#L144-L211)组合文本、图表和文件，执行[消息可见性](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/message-visibility.ts)及[标题规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/artifacts/pages.ts)相关源码片段。[原版对照](origin.txt)含 13 个标题样例。7 种上游排除条件仅在原函数执行。未跑上游 PostgreSQL 套件或双端同屏对比。

沿用[基线](../PLAN.md)，Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K、DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1。临时 HOME、脚本模型 litellm/ui-replay、隔离 X11 Electron 窗口、Cua Driver 前台点击，Playwright 填写、悬停和断言。沿用上版校验后的本机测试依赖，未提交二进制。查看[私聊](run.txt)、[群聊](group.txt)、[未读回归](unread.txt)、[拒绝电脑审批](approval.txt)、[构建与测试摘录](checks.txt)和[实测安装文件哈希](runtime.txt)。

## 重放

按[桌面测试说明](../agent-cu/README.md)准备环境。`RAKAZO` 指向上述固定提交的干净检出。退出普通试用窗口，在仓库根运行。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
npm install --ignore-scripts --no-fund --no-audit --prefix "$out/deps" zod@4.6.7
(cd "$out/deps/node_modules/zod" && patch -s -p1 < "$RAKAZO/patches/zod@4.6.7.patch")
node "$p/reply-pages/compare.mjs" "$RAKAZO" "$out/deps"
node --test integrations/rakazo/pages.test.mjs
bash "$p/inbox/replay.sh" "$app" "$out/light" pages
bash "$p/inbox/replay.sh" "$app" "$out/group" pages group dark
bash "$p/inbox/replay.sh" "$app" "$out/unread" unread
bash "$p/inbox/replay.sh" "$app" "$out/approval" approval
(cd "$p/reply-pages" && sha256sum -c SHA256SUMS)
```

[私有页面草稿 PR #102](https://github.com/CrepuscularIRIS/Hivebot/pull/102) · [Ubuntu / Windows 自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/102/checks) · [实现 8a646da3](https://github.com/CrepuscularIRIS/Hivebot/commit/8a646da3fd4ae0f94ab453b9a0d82645b81fd846)
