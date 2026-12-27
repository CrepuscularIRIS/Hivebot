# 在会话内置顶消息

2026-12-26 · [总计划](../PLAN.md) · [逐项验收](../comparison/FEATURES.md) · [接口映射](../inbox/routes.tsv) · [上一版](../roster/README.md)

## 启动和演示

从上游自备 DS-Bot 0.4.15 安装包，按[构建教程](../engine03/README.md#从-git-和自己的安装包构建)在本分支构建独立 Linux 副本，输出目录取 `hivebot-message-pins`。先完全退出其他版本。已有消息可以离线置顶。发新消息请在模型设置里填自己的凭据。

```bash
app="$HOME/.local/opt/hivebot-message-pins"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

| 用时 | 操作 | 预期 |
|---|---|---|
| 0–30 秒 | 在一个测试私聊里连续发两次相同的短句。等回复结束，悬停第二条提问，点图钉 | 会话标题旁出现图钉和数字 1。侧栏顺序不变 |
| 30–50 秒 | 悬停最后一条回复，从[更多消息操作](menu.png)选「置顶消息」。点击标题旁的图钉 | [两条置顶](list.png)按置顶时间倒序显示。Esc 收起，内容不变 |
| 50–70 秒 | 再次打开，点击第二条预览 | [仅第二次提问高亮](match.png)。从回复菜单可取消置顶，再次置顶 |
| 70–100 秒 | 切换到测试群，给群里的一条回复置顶 | [群聊单独计数](group.png)。点击预览定位群内原文 |
| 100–150 秒 | 退出重开，再回私聊。从置顶列表点每条右边的 × | 数量减到零时入口消失，群里的置顶仍在。× 只移除置顶标记 |

**恢复**　每个会话最多 20 条。满额先取消一条。历史读取失败可重开会话后重试。原文已不可用时可直接从列表移除标记。要切回上一版，先在新版取消不需要的置顶，完全退出，再启动[上一构建](../roster/README.md)。旧版不显示 `hivePins`，此操作不会复原消息内容或删除会话。不要同时打开两个共享配置目录的副本。

## 实际验证

- 在 Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX / i9-14900K、DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Node 24.24.0 和 Pstack v1 上运行。隔离 HOME，Xvfb 外屏 1320×860，内屏 960×600。模型由本机 litellm/ui-replay 回放。DS 接口准备测试群和成员，Playwright 负责输入和断言，Cua Driver 0.28.0 在真实 Electron 窗口前台点击。见[操作记录](run.txt)和[本机构建摘要](runtime.txt)。
- DS-Bot 提供消息、菜单、图标、弹层、跳转和高亮。已复测原生[复制后粘贴、添加与撤销表情、引用回复后移除引用](actions.png)。Hivebot 新增置顶、持久化和分段精确匹配。按当前团队中的 Bot 或群分别保存会话分段、角色、消息编号和时间，置顶索引不复制正文。预览来自已挂载消息，通过 DS-Bot 脱敏。未加载内容显示原文入口。
- 首次实测发现桌面私聊走 `app/ui/src/session-chat.js`，只改插件渲染器时按钮未出现。改接实际入口后复测。群聊用独立渲染器。单条回复按群记录编号定位，用户按会话事件编号定位。合并了多个编号的回复不展示有歧义的按钮。
- 对照 Rakazo 的[操作菜单](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/message-hover-actions.tsx)、[置顶列表](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/message-pins.tsx)和[置顶事务](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/threads/thread-pins.ts)。[27 次操作](origin.txt)执行固定版本的读写函数，使用内存表和可见文本替身，覆盖同时间排序、重复请求、超限、移除、重新置顶。[宿主测试](checks.txt)另测 21 次并发操作、失败回滚、跨会话拒绝、同编号不同分段与非桌面拒绝。
- **仍待核**　真实 Rakazo 服务与远端权限同步、页面置顶、历史清除后自动清理、长历史翻页、合并消息、纯附件、选段引用、朗读和收藏。未验 Windows 桌面、接收方真实模型、独立交叉签收。两项均记为部分验证。

## 复现

在仓库根目录按[桌面测试说明](../agent-cu/README.md)准备依赖，`RAKAZO` 指向 ed5775f 的干净检出。回放自行造数，不读取开发者密钥。校验安装文件时使用同一留证构建。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/message-pins/compare.mjs" "$RAKAZO"
node --test integrations/rakazo/message-pins.test.mjs
bash "$p/inbox/replay.sh" "$app" "$out/chat" pins
bash "$p/inbox/replay.sh" "$app" "$out/approval" approval
(cd "$p/message-pins" && sha256sum -c SHA256SUMS)
(cd "$app" && sha256sum -c "$OLDPWD/$p/message-pins/runtime.txt")
```

[草稿 PR #99](https://github.com/CrepuscularIRIS/Hivebot/pull/99) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/99/checks) · [实现 9877b31d](https://github.com/CrepuscularIRIS/Hivebot/commit/9877b31df77a8c528ad47ebfdad5b195b26ede93)
