# 从一条消息继续读

2026-12-26 · [完整目标](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [会话与动态](../inbox/README.md) · [置顶](../message-pins/README.md) · [朗读](../message-speech/README.md)

## Linux 试用

按[基座与构建说明](../engine03/README.md#从-git-和自己的安装包构建)准备 DS-Bot 0.4.15、干净的上游源码和 Node 24 构建环境。安装包由使用者向上游获取。进入当前分支的仓库根，使用新的输出目录。以下复用教程的 `$scratch/base`。

```bash
app="$HOME/.local/opt/hivebot-unread"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

已有聊天可以直接试。要发送新提问，请在 DS-Bot 中使用自己的模型凭据。仅测试环境使用脚本模型。

| 时间 | 操作 | 预期结果 |
|---|---|---|
| 0–20 秒 | 私聊中连续两次问同一句话。移到第二条提问，点「从这条消息标为未读」 | [当前会话出现未读圆点](held.png)，不用先离开聊天 |
| 20–40 秒 | 切到其他 Bot，再回来 | 圆点清掉，[新消息分隔线](private.png)位于第二次提问之后的第一条回复前。再发消息时分隔线消失 |
| 40–60 秒 | 从任意回复的「更多」菜单标记，再右键侧栏会话点「标为已读」 | [原生侧栏菜单](clear.png)可以清除标记。对于后台到达的已完成回复，也可直接标为已读，审批保留 |
| 60–90 秒 | 在私聊和[群成员的回复菜单](menu.png)各标一条，切到第三个聊天，退出再打开 | [两处圆点](both.png)独立。进入[群聊](group.png)和[私聊](restart.png)各看到一次分隔线，再次进入不会重复 |

如果标记的是自己最后一条提问，还没有人回复，就没有可放分隔线的下一条消息。完整历史开头也不显示分隔线。起点未加载时先点「加载更早消息」，也可以从侧栏手动清掉标记。

## 依据与边界

- 上游 [标记与已读行为](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/use-chat-read.ts)、[消息起点](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/threads/thread-reads.ts#L269-L294)、[分隔线](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/unread-divider.ts)。[上游源码对照](origin.txt)用 6 条本人与 Bot 消息的全部 64 种次序、6 个起点和两种历史状态，分别比对私聊与群聊。没有用这个结果推断服务端同步。
- DS-Bot 提供菜单、未读点、动态列表、访问状态、已完成轮次和新消息分隔线。Hivebot 连接逐条标记、重新打开时定位和手动已读。沿用本机资料目录的 `ds-bot:unread`，保留原布尔标记，同一次写入另存分段、角色、消息编号和一次性标识。迟到的旧访问不能清除新标记。没有在标记里保存消息文本、路径或 API Key。
- [浅色](run.txt)、[深色](dark.txt)、[原有会话回归](inbox.txt)、[审批拒绝和重启](approval.txt)、[构建和测试](checks.txt)、[安装文件校验](runtime.txt)。在 Linux Electron 窗口中以 Cua Driver 0.28.0 前台点击，Playwright 填写、悬停和检查 DOM。使用临时 HOME 和本机 litellm/ui-replay。上游对照只执行相关纯函数。本次本地副本沿用上一轮校验过的语音程序和 X11 测试工具，未提交二进制文件。
- 待核范围包括全历史长列表、清理或切换分段、多条合并气泡、后台通知与托盘计数、多窗口同时写入、跨用户回执、远程空间权限、Windows 实机和外组复查。沿用 DS-Bot 的本机存储降级行为，存储不可用时不能保证重启留存。没有开启任何外部服务。
- **回退**　按需右键测试会话标为已读，退出，再启动[上一版](../message-speech/README.md)。旧版仍能识别普通未读标记，不能按消息定位。保留已有聊天和模型配置。

## 重放

沿用[基线](../PLAN.md)，Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K、DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1。使用[桌面环境准备](../agent-cu/README.md)中的 X11 依赖和隔离桌面，`RAKAZO` 指向干净的 ed5775f 检出。退出普通试用窗口后运行。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
node --test integrations/rakazo/unread-from.test.mjs
node "$p/unread-from/compare.mjs" "$RAKAZO" "$app"
bash "$p/inbox/replay.sh" "$app" "$out/light" unread
bash "$p/inbox/replay.sh" "$app" "$out/dark" unread dark
bash "$p/inbox/replay.sh" "$app" "$out/inbox"
bash "$p/inbox/replay.sh" "$app" "$out/approval" approval
(cd "$p/unread-from" && sha256sum -c SHA256SUMS)
```

[逐条未读草稿 PR #101](https://github.com/CrepuscularIRIS/Hivebot/pull/101) · [Ubuntu / Windows 自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/101/checks) · [实现 fa0dee46](https://github.com/CrepuscularIRIS/Hivebot/commit/fa0dee46d61387af0a7aa032302e3aae65a47876)
