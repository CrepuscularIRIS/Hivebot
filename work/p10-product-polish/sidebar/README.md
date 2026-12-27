# 跨分组置顶和侧栏排序

2026-12-26 · Linux x64 试用 · [基线](../PLAN.md) · [全量清单](../comparison/FEATURES.md) · [会话管理与审批](../inbox/README.md)

## 启动与回退

接收方自行从上游获取 DS-Bot，按[构建步骤](../engine03/README.md#从-git-和自己的安装包构建)在本分支构建，输出目录选 `hivebot-sidebar`。仅使用自己的模型凭据。退出其他试用窗口后启动。

```bash
app="$HOME/.local/opt/hivebot-sidebar"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

1. 在普通 Bot 上右键选择「移至新分组」，为两个 Bot 各建一个分组。再分别右键置顶。两个 Bot 都应出现在 Chief 下方。折叠原组，置顶行仍然可见。
2. 按住一个置顶行，拖到另一个置顶行的上半部或下半部，看到插入线再松开。按 Esc 取消。也可以聚焦置顶行后按 Alt + ↑ 或 ↓。置顶行拖到分组标题不会移组。
3. 用 Ctrl + 2、3 切换置顶会话，Ctrl + 1 返回 Chief。重启后核对顺序。取消置顶时，该会话回到所属分组。若组处于折叠状态，先展开查看。
4. 要更换分组，取消置顶后拖到分组标题。要退出分组，拖到末尾的「未分组」区域。分组为空时仍可拖入。

**回退**　关闭试用版，启动[上一版 hivebot-inbox](../inbox/README.md)。两个版本共用 0.3 配置，均使用 DS-Bot 的 `sectionId` 和 `pinOrder`。旧版按组内顺序显示，切回不会自动撤销本次手动调整。需要保留旧顺序时，演示前使用独立测试账户或备份已退出的测试配置。无需覆盖原版程序。

## 行为与来源

[固定 Rakazo 的分组算法](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/bots/bot-sections.ts)决定置顶、命名分组、未分组的顺序。[网页端](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/sidebar/space-sidebar.ts#L63-L90)保留空分组。[拖放规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/bots/roster-drop.ts)允许跨原组重排置顶项。

DS-Bot 提供 Chief、行、菜单、分组标题、键盘事件、插入线、滑移动效和宿主保存事务。Hivebot 保留原生行和置顶图标，统一列表与快捷键顺序，分开处理置顶次序和分组归属。未手动排列的同类项仍按 DS-Bot 最近活动排序。没有引入第二份名单或开放新的权限。

[原版反例](../inbox/origin.txt)中 Recent 排在 Pinned 前面。[本次对照](origin.txt)直接运行固定 Rakazo 函数和经过适配的 DS-Bot 快捷键选择器。两个桌面入口各检查 128 组置顶与折叠组合，另查 50 组置顶前后插入。这里的双入口测试仅运行选择器。实机回放使用本机入口。

## 复验

使用独立 HOME、Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K、DS-Bot 0.4.15、DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1、Cua Driver 0.28.0。模型响应来自本机 litellm/ui-replay。使用 DS 接口准备四个测试 Bot 和两个分组，Cua Driver 在隔离窗口执行前台点击和拖放，Playwright 检查列表、键盘、取消和重启。未调用外部模型或远端服务。

首次回放发现，X11 下系统拖动出现 dragstart、dragover 和 dragend，却没有 drop。[修复前事件与失败断言](before.txt)保留了当时的前台操作记录。适配后用鼠标指针跟踪本窗口内的移动和松开，沿用原版的落点规则、提示和保存事务。离开目标、失去焦点或按 Esc 时不提交。

| 核对项 | 本地证据 |
|---|---|
| 含两个分组的原生列表，折叠后两条置顶仍可见 | [首次置顶](first.png) · [折叠](fold.png) |
| 前台拖动，反向拖动时按 Esc | [换位后](drag.png) · [松手前的插入线](indicator.png) |
| 快捷键跳过折叠项，重启保序，取消置顶回原组 | [Ctrl + 4](number.png) · [重启](restart.png) · [回原组](unpin.png) |
| 空组接收普通行，再移回未分组 | [完整回放日志](run.txt) |
| 宿主事务、审批拒绝、稍后提醒与重启 | [构建与回归摘要](checks.txt) · [安装文件校验](runtime.txt) |

按[测试依赖](../agent-cu/README.md)准备隔离桌面。RAKAZO 和 DSBOT 分别指向干净检出 ed5775f 和 e818174f。在 Hivebot 根目录运行。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/sidebar/compare.mjs" "$RAKAZO" "$DSBOT"
node --test integrations/rakazo/sidebar-groups.test.mjs
bash "$p/inbox/replay.sh" "$app" "$out/order" sidebar
bash "$p/inbox/replay.sh" "$app" "$out/chats"
bash "$p/inbox/replay.sh" "$app" "$out/approval" approval
(cd "$p/sidebar" && sha256sum -c SHA256SUMS)
(cd "$app" && sha256sum -c "$OLDPWD/$p/sidebar/runtime.txt")
```

**未覆盖**　普通行组内手动排序、拖 Bot 到群聊添加成员、远端 bots.reorder 与跨端冲突、触摸和 Windows 桌面。chat-organize 仍为部分验证。

[草稿 PR #97](https://github.com/CrepuscularIRIS/Hivebot/pull/97) · [实现 811afc38 的自动检查](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/51936611133)。Ubuntu 与 Windows 契约检查均通过，Windows 仍需干净机器安装和桌面复验。
