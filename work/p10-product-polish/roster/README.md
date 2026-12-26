# 普通会话排序与拖动入群

2026-12-26 · [迁移清单](../comparison/FEATURES.md) · [基线](../PLAN.md) · [置顶与分组](../sidebar/README.md) · [群聊目录选择](../keyboard/README.md) · [会话提醒与审批](../inbox/README.md)

## 试用

接收方从上游获取自己的 DS-Bot 安装包，按[Linux 构建教程](../engine03/README.md#从-git-和自己的安装包构建)在本分支构建，输出目录取名 `hivebot-roster`。先完全退出其他版本。需要模型时只填写自己的凭据。

```bash
app="$HOME/.local/opt/hivebot-roster"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

1. **排列会话**　在聊天列表里把普通 Bot 拖到同组另一个 Bot 上方或下方。也可以先聚焦会话再按 Alt + ↑ 或 ↓。Ctrl + 数字按画面顺序打开。新消息不会冲掉手动位置。要撤销手动排序，右键普通会话，选择「本组按最近活动排序」。
2. **加入群聊**　把普通或置顶 Bot 拖到群聊行，看到「加入群聊」后松手。核对群名、人数和共享目录。群聊设置了统一权限时也会显示权限。点击「添加成员」才会提交。按 Esc 或点「取消」不会改变成员。要在列表中调整与群聊相邻的位置，可以使用 Alt + 方向键。
3. **不能加入时**　私密 Bot、已在群内或群已达拖入上限时，目标行会说明原因。拖入上限为 10 人。原版 DS-Bot 的群设置仍允许最多 12 人。没有缩减已有群的成员。若确认期间成员、目录或权限变化，关闭弹窗，核对最新信息后重新拖入。
4. **移除与回退**　右键群聊进入「群设置」，在目标成员旁点移除。演示请用专门的测试群，移除成员会影响相关任务和群内会话。切回旧版前可右键恢复按活动排序。退出后启动 [hivebot-sidebar](../sidebar/README.md)。旧版忽略手动位置字段 `hiveOrder`，不会撤销已经提交的成员变更。

## 对照依据

- Rakazo 的[拖放判定](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/bots/roster-drop.ts)区分排序、移组和入群。[群聊契约](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/spaces/groups.ts)限定人数。[网页端](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/sidebar/use-space-roster.ts#L792-L834)同时传入原成员列表，[存储层](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/spaces/groups.ts)拒绝过期变更。
- DS-Bot 提供群设置、群头像、私密 Bot 规则、成员校验、原生弹窗、提示和磁盘写入事务。Hivebot 复用这些控件，增加普通会话持久化排序、拖入确认、提交前名单及共享目录复查。拖入确认是对本地共享目录的额外保护。没有自动批准工具请求或更改群权限。
- [上游函数对照](origin.txt)直接运行固定提交中的排序与拖放判定。对照了 72 组 Bot 目标、72 组群目标、100 组前后移动。用例覆盖同一空间。DS-Bot 最近活动仍是首次手动排序前的默认顺序。Rakazo 的远端 `bots.reorder`、`groups.update` 与跨空间权限尚未联调。

## 运行证据

Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，i9-14900K，DS-Bot 0.4.15 e818174f，DSH 0.3.0-rc.5，Pstack v1，Node 24.24.0，Cua Driver 0.28.0。每次回放使用独立 HOME 和 X11 桌面。模型响应由本机 litellm/ui-replay 提供。DS 接口用于造数、模拟并发修改及核对最终状态，Cua Driver 前台操作与 Playwright 驱动真实 Electron 窗口。

| 验收操作 | 证据 |
|---|---|
| 未分组拖动、Alt 调序、Ctrl 打开、重启 | [排序](sorted.png) · [重启](restart.png) · [主回放日志](run.txt) |
| 恢复最近活动，只重排命名分组 | [菜单](reset.png) · [恢复后](activity.png) · [命名分组](section.png) |
| 悬停时提示，松手确认，Esc 取消 | [拖入](join.png) · [弹窗与目录](confirm.png) |
| 已有成员、私密 Bot 拒绝 | [重复](member.png) · [私密](private.png) |
| 另一个客户端先加人，旧确认失效，人数刷新为 3。重新拖入后四人均在 | [冲突](conflict.png) · [群设置](members.png) · [名单](list.png) |
| 置顶成员从第 9 人后加入，保留置顶，第 11 人被拒，移除后重启 | [确认](ninth.png) · [第 10 人](ten.png) · [达到上限](full.png) · [移除](removed.png) · [容量回放](capacity.txt) |
| 保存失败回滚、群权限或目录变化、旧版置顶、稍后提醒与审批回归 | [构建和测试摘录](checks.txt) · [安装文件校验](runtime.txt) |

## 复现

从仓库根目录执行。按[桌面测试说明](../agent-cu/README.md)准备依赖，RAKAZO 和 DSBOT 分别指向 ed5775f 和 e818174f 的干净检出。每个输出路径必须是新目录。安装文件校验用于核对此次留证的本机构建。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/roster/compare.mjs" "$RAKAZO" "$DSBOT"
node "$p/sidebar/compare.mjs" "$RAKAZO" "$DSBOT"
node --test integrations/rakazo/roster.test.mjs
bash "$p/inbox/replay.sh" "$app" "$out/order" roster
bash "$p/inbox/replay.sh" "$app" "$out/limit" roster capacity
bash "$p/inbox/replay.sh" "$app" "$out/pins" sidebar
bash "$p/inbox/replay.sh" "$app" "$out/approval" approval
bash "$p/inbox/replay.sh" "$app" "$out/chats"
(cd "$p/roster" && sha256sum -c SHA256SUMS)
(cd "$app" && sha256sum -c "$OLDPWD/$p/roster/runtime.txt")
```

本轮未验远端空间、真实外部模型、触摸、Windows 桌面安装或独立交叉签收。chat-organize、group-manage 仍为部分验证。

[草稿 PR #98](https://github.com/CrepuscularIRIS/Hivebot/pull/98) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/98/checks) · [实现 545a458a](https://github.com/CrepuscularIRIS/Hivebot/commit/545a458ae5752c193076845d6b7020f6523b196c)
