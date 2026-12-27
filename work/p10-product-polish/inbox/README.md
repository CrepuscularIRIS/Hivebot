# 会话的稍后提醒、置顶和查找

2026-12-26 · [全量清单](../comparison/FEATURES.md) · [本轮基线](../PLAN.md) · [群内交付](../group-cu/README.md) · [停止与重启](../stop/README.md)

Linux x64，Ubuntu 24.04.5，Gigabyte Z790 EAGLE AX，i9-14900K。DS-Bot 0.4.15，内嵌 DSH 0.3.0-rc.5，Node 24.24.0，Pstack v1。测试使用临时 HOME、DS-Bot 原生窗口、本机 litellm/ui-replay 脚本响应和 Cua Driver 0.28.0。没有访问开发者模型或外部账户。

## 在试用版操作

本机先退出旧的试用窗口。新机器使用自己的 DS-Bot 安装包，按[构建教程](../engine03/README.md#从-git-和自己的安装包构建)构建本分支，将输出目录命名为 hivebot-inbox。按下方命令启动。需要模型的操作由接收方填写自己的 Key。

```bash
app="$HOME/.local/opt/hivebot-inbox"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

1. 进入聊天列表。在 Chief 以外的普通 Bot 或群上点右键。可以沿用原生置顶、分组和标为未读，也可以选择“稍后提醒…”。
2. 选 1 小时、3 小时、明天上午 9 点或下周一上午 9 点。按 Esc 可以不保存退出。到时会话按原来的置顶和分组规则返回，打开后清除“已到时”。电脑页保留旧版 24 小时快捷操作。
3. 提前查看时，展开“稍后提醒”或按名称搜索。查看不会更改时间。要立即放回列表，点击“取消提醒”。
4. 等待审批时，收件箱仍可处理授权。稍后提醒期间不在动态中重复显示。**稍后提醒不会停止正在运行的任务。** 需要停止时用[原生停止](../stop/README.md)。
5. 右键选择“本机归档”，展开同名分组可恢复。此操作只整理这个试用配置的侧栏。不会删除消息、暂停计划、撤销授权或归档服务器上的 Bot。有待处理请求的本机归档会话临时保留在主列表。

## 本轮核对

| 行为 | 实际检查 | 证据 |
|---|---|---|
| 置顶与稍后提醒 | 置顶在 Chief 下方，取消弹窗不改状态。点 3 小时后核对实际写入的截止时刻。 | [置顶](pin.png) · [原生右键菜单](context.png) · [选择时间](choices.png) |
| 管理会话 | 一个 Bot 和一个群分别稍后提醒，另一个 Bot 本机归档。重启后分别恢复，未覆盖仍有效的时间。 | [分组](shelves.png) · [重启](reopened.png) · [提前查找](find-held.png) |
| 到期与已读 | 临时配置中预置一个约 3 秒后到期的记录。真实计时器唤醒，置顶保留，打开后清除标记。未等待实际 3 小时。 | [到时](woke.png) · [打开后](read.png) |
| 读写失败 | 测试配置中写入截断的 JSON。尝试恢复时保留上次成功的状态，损坏文件未被覆盖。恢复原文件后点击重试。 | [错误和重试](retry.png) |
| 搜索与草稿 | 从 Chief 搜索“侧栏布局”，点击命中后核对 Nova 的原文高亮，切回 Chief 核对未发草稿。 | [搜索结果](found.png) · [定位原文](jump.png) |
| 未读与分组 | 手动标为未读，动态里只有一行，打开后清除。把群移入新分组“交付”，折叠再展开。 | [未读](unread.png) · [分组](section.png) |
| 真实电脑请求 | River 等待取图授权时选择稍后提醒。动态页提供收件箱入口，计数由 1 变 0，拒绝后工具未返回窗口图。重启无旧审批，取消提醒恢复会话。 | [动态](quiet.png) · [收件箱](approval.png) · [恢复](unsnooze.png) |

[聊天日志](run.txt)和[审批日志](approval.txt)中 CU 行为由驱动向临时桌面上的 DS-Bot 发送前台鼠标输入。Playwright 负责辅助操作、取控件位置和断言。首位成员、群和应答器由脚本准备。用真实模型自主规划、Windows 安装、系统托盘通知、远程同步和多人共享权限仍待验。

**来源**　时间语义对照 Rakazo [chat-snooze.ts](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/threads/chat-snooze.ts)、[侧栏](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/sidebar/space-sidebar.ts#L35-L63)和[动态](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/runs/activity-sections.ts#L25-L53)。三时区直接运行上游函数核对 84 个时间样例。DS-Bot 提供原生列表、折叠、头像、菜单、弹窗、审批、搜索高亮和草稿。Hivebot 实现本机存储、撤销、提醒和状态联动。Rakazo 服务端的归档还会处理[运行任务和定时计划](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/bots/child-bots.ts#L309-L358)，仍在迁移范围内。当前搜索复验仅覆盖已加载消息和会话名称，完整历史、链接、文件和跨空间搜索尚未验收。

## 接口范围和差异

[20 个相关 RPC](routes.tsv) 对应[全量 550 个 RPC](../rakazo/rpc.tsv)中的会话管理操作。证据列表示本地对应行为，短横线表示待验证。以上均未在远端执行。

[排序反例](origin.txt)给出两个会话。Recent 最近更新且未分组，Pinned 属于 Projects 且已置顶。[Rakazo](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/bots/bot-sections.ts#L13-L55) 会先列 Pinned。[DS-Bot](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/client/shortcuts-model.js#L844-L879) 先列未分组的 Recent。本轮筛掉稍后提醒和本机归档项，其余沿用原生顺序。后续 [hivebot-sidebar](../sidebar/README.md) 单独处理跨分组置顶、拖拽和快捷键。

## 复现与回退

按[电脑测试依赖](../agent-cu/README.md)准备 Linux 桌面环境、Fluxbox、Node 24 与 Python Playwright。RAKAZO 和 DSBOT 分别指向固定版本 ed5775f 和 e818174f 的干净检出。两个回放各用一个全新的输出目录。

```bash
p=work/p10-product-polish/inbox
out=$(mktemp -d)
node "$p/compare.mjs" "$RAKAZO" "$DSBOT"
node --test integrations/rakazo/{hive-local,inbox}.test.mjs
bash "$p/replay.sh" "$app" "$out/chats"
bash "$p/replay.sh" "$app" "$out/approval" approval
(cd "$p" && sha256sum -c SHA256SUMS)
```

[构建与回归](checks.txt) · [安装文件校验](runtime.txt)。CI 运行契约、单元测试和脚本检查。Linux 桌面另跑。试用版复用同一 0.3 配置目录，停用前可先恢复本机归档并取消稍后提醒。退出后改用 [hivebot-group-cu](../group-cu/README.md)。旧版从电脑页管理收纳，不显示到时标签。仅收纳文件 chat-shelf.json 存储会话标识及时间或归档状态，不含消息或 Key。
