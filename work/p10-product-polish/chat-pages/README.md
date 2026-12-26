# 让 Bot 制作页面，回到原会话继续讨论

2026-12-26 · [迁移计划](../comparison/PLAN.md) · [全量验收表](../comparison/FEATURES.md) · [30 条页面接口](../reply-pages/routes.tsv) · [私有副本](../reply-pages/README.md)

## Linux 试用

已在本机构建到独立目录。若使用别的机器，从自己的 DS-Bot 0.4.15 Linux x64 安装包开始，按[构建环境说明](../engine03/README.md#从-git-和自己的安装包构建)准备 Node 24、X11 工具和 `$scratch/base`，在本分支根目录执行。已有这个版本只需第一行和最后一行。

```bash
app="$HOME/.local/opt/hivebot-chat-tools"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

在 DS-Bot 中配置自己的模型。模型需支持工具调用。以下建议用 3 分钟试走，结果取决于实际模型。课堂可用下方隔离脚本复现固定数据。

| 时间 | 操作 | 核对 |
|---|---|---|
| 0–45 秒 | 在私聊或群聊发「请调用 save_page，标题填发布安排，正文写周三上线。再读取并将日期改成周五，回复时带上工具返回的 mention。」 | 聊天气泡内有[可打开的页面卡片](card.png)，改版后显示 v2。 |
| 45–90 秒 | 打开页面，分别选择 In chat 和 In sidebar，再关闭弹窗。 | [两处固定互相独立](destinations.png)。点会话标题旁文件图标，[列表](filtered.png)只显示当前会话的页面。All pages 返回本机完整列表。 |
| 90–135 秒 | 在同一条回复的「更多」菜单置顶消息，点会话标题旁的图钉。 | [混合菜单](mixed.png)先列页面，再列消息。前者打开页面，后者定位原文。切到另一会话，聊天内固定不跟过去。 |
| 135–180 秒 | 点卡片旁的回复箭头，问「读取引用页面，确认最终上线日」。 | [原生引用栏](quote.png)显示标题，发送后 Bot 可按页面 ID 读回最新内容。[示例回复](answered.png)为周五。 |

想让信息只留给本机使用者，请从「更多 → 创建私有页面」保存独立副本。**会话页可以由本会话的 Bot 读取**，群聊内其他成员 Bot 也能读取。不要把密钥放进页面。独立副本不向 `save_page` 暴露，不支持会话内固定。两种页面均无默认发布，启用本机链接需要本人操作，链接有效时 Bot 无法改写该页。

## 谁提供了什么

- DS-Bot 提供会话、消息、群成员与后台任务身份、TEAM_TOOLS、原生引用栏、主题、图标、弹窗和审批机制。DSH 执行工具。Hivebot 接入[工具与会话范围](../../../integrations/rakazo/chat-pages.mjs)、[SQLite 版本与关联存储](../../../integrations/rakazo/reply-pages.mjs)、[页面界面](../../../integrations/rakazo/pages-ui.js)及[置顶菜单](../../../integrations/rakazo/message-pin-ui.js)。接入点见[构建补丁](../../../integrations/rakazo/pages_patch.py)。
- 复用 Rakazo 固定提交 ed5775f18219387c9f31d97cae4e241a1c96ea2e 的[页面引用解析和生成](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/page-links.ts)。仅取 pageLinksAsTitles、pageLink 和所需辅助函数，TypeScript 5.9.3 转成 ES2022 模块，[源文件](../../../integrations/rakazo/upstream/page-reference.mjs)标明修改。[Apache-2.0](../../../integrations/rakazo/upstream/LICENSE)和 [NOTICE](../../../integrations/rakazo/upstream/NOTICE)随构建放进 hivebot/integrations/rakazo/upstream。未分发基座安装包。
- 核对了[页面工具](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/runs/tools/run-tools-pages.ts)、[会话与侧栏固定](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/content/pages.ts#L383-L468)、[混合菜单](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/message-pins.tsx)和[访问范围](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/runs/assembly/run-context.ts#L755-L774)。[源码对照](origin.txt)含 189 个查询条件组合、14 个引用输入和上游解析器测试。查询对照截取上游构造的过滤条件，未连接 PostgreSQL。

## 已知差距

1. 18 组身份与页面归属组合中 4 组更严格。上游允许同一 Bot 在多个会话访问自己的页面。当前桌面版按会话隔离，拒绝后台任务、外部 IM 群和无效成员。跨会话授权、成员私聊、远端账号与撤权仍待实现。工具不能通过自填用户、群、权限或审批参数改变范围。
2. 支持创建、列出、读取、整页更新、改名与侧栏固定。仅支持文字和单标记 barY 图表。可执行页面、集合、图片资源、增量编辑、嵌入式页面问答、共享修改审批、评论和发布仍有差距。卡片依据回复里的有效页面链接生成，模型漏写链接时可在「电脑 → 页面」查找。跨多条回复的旧卡片折叠、长历史、跨窗口刷新和全局混排仍待验证。
3. 页面相关 30 条 RPC 中有 8 条具备部分本机证据。`save_page` 单列为 Bot 工具，未增加 550 条 RPC 的分母。原 88 项功能仍为 19 项部分验证、69 项待核。没有使用真实网关或 Windows 桌面，也没有替代外组签字。

## 验证和回退

沿用[基线](../PLAN.md)，Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K、DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1。隔离 HOME 与 X11 桌面，Electron 窗口中由 Cua Driver 前台点击，Playwright 填写、悬停和断言。litellm/ui-replay 只替代模型响应，工具调用走实际注册、执行和 SQLite 持久化路径。建 Bot、群及私有对照页使用测试夹具。

[私聊](run.txt) · [群聊](group.txt) · [私有副本与撤权](private.txt) · [消息置顶回归](pins.txt) · [审批拒绝](approval.txt) · [安装文件哈希](runtime.txt) · [构建和测试摘录](checks.txt) · [升级回退](upgrade.txt)

退出当前主机，按[桌面回放环境说明](../agent-cu/README.md)准备测试依赖。`RAKAZO` 指向固定提交的干净检出。比较脚本会执行该检出的指定代码，先核对来源。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
node --test integrations/rakazo/{chat-pages,pages}.test.mjs
node "$p/chat-pages/compare.mjs" "$RAKAZO"
bash "$p/inbox/replay.sh" "$app" "$out/dm" chat-pages
bash "$p/inbox/replay.sh" "$app" "$out/room" chat-pages group
bash "$p/inbox/replay.sh" "$app" "$out/private" pages group dark
bash "$p/inbox/replay.sh" "$app" "$out/pins" pins
bash "$p/inbox/replay.sh" "$app" "$out/approval" approval
(cd "$p/chat-pages" && sha256sum -c SHA256SUMS)
```

回退前撤销链接，退出主机。保留资料目录，启动[上一版](../reply-pages/README.md)。旧版可以打开会话页面，但**旧版会把未开启链接的会话页也标成私有**。不要在旧版向这些页面追加私人内容，重新升级后 Bot 仍能读取其会话页面。恢复本版时退出旧主机并启动新目录，不要同时运行。下方命令用两个安装目录的存储模块和临时数据库实测升级、回退和再次升级，不触碰日用数据。

```bash
old="$HOME/.local/opt/hivebot-private-pages"
"$app/resources/primary-runtime/dependencies/node/bin/node" "$p/chat-pages/upgrade.mjs" "$old" "$app"
```

[会话页面草稿 PR #103](https://github.com/CrepuscularIRIS/Hivebot/pull/103) · [Ubuntu / Windows 自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/103/checks) · [实现 4d5624c2](https://github.com/CrepuscularIRIS/Hivebot/commit/4d5624c27f9b072402a45c2ed5b68b45cab69763)
