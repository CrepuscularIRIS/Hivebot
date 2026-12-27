# 从聊天查看并接管 Hive Desk

第 16 轮补充[连续操作保护](../visual-loop/README.md)。使用同一隔离桌面额外对照旧版点击和新版聚焦，原有演示步骤保持可用。

2026-12-26 · Linux x64 验证版 · [全量清单](../comparison/FEATURES.md) · [键盘回归](../keyboard/README.md) · [引擎基线](../rc5/README.md)

这轮验证 DS-Bot 从聊天发起工具调用，经过应用审批，操作独立桌面并写出文件。模型由本机脚本按预定顺序请求工具，DSH 实际执行。未接外部模型，不能据此认定模型能自主规划、从群里接任务或纠正错误。

## 试用

本机已另装 `hivebot-agent-cu`。先退出其他 Hivebot 0.3 窗口。其他机器按[构建步骤](../engine03/README.md#从-git-和自己的安装包构建)使用本分支及自己取得的 DS-Bot 0.4.15，输出路径改为下方 app。本次依赖以 [rc.5](../rc5/README.md) 和本分支锁文件为准。普通基座不会凭空增加 Pstack。

```bash
app="$HOME/.local/opt/hivebot-agent-cu"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

1. 只看界面可以从 Chief 开场的 Explore Hive Desk 或侧栏 Computer → Hive Desk 打开。操作前确认窗口里显示的是本机独立桌面。
2. 让 Bot 操作时由接收方在 DS-Bot 配置自己的图像和工具调用模型。通过侧栏 Computer use 进入设置。打开开关后等待 Ready。Chief 保持后台权限。Linux 键盘输入可能需要前台权限，只给负责输入的成员选择 Foreground。不要选 Full access。
3. 对该成员发送“请在 Hive Desk 看板新建一项 Ship demo 并导出 Markdown”。展开电脑操作记录，点 View live desktop 查看当前画面。旧截图仍保留在原时间线上。查看不会替你批准，也不会自动接管。
4. 核对审批卡上的成员及应用。Deny 应阻止窗口读取。This time 按 DS-Bot 当前会话授权，可涵盖多次工具调用。演示无需 Always。只有实际看到卡片和导出文件才能判为成功。工作区默认在 `$HOME/.local/share/hivebot-local-03/workspace/Hive Desk`。
5. 点 Pause Bots & take control 接管。此时所有成员的电脑工具暂停。Return & resume Bot control 显式恢复。Shift+Esc 结束接管且保持暂停。演示后关掉 Computer use，把临时调整的 Bot 等级改回原值。

## 实测记录

| 动作 | 观测与证据 |
| --- | --- |
| 选择成员权限 | [设置](permissions.png)里 Lead 为 Background，只有 Scout 为 Foreground。Lead 请求前台输入被拒。[拒绝卡](denial.png)点 Deny 后无窗口图返回。 |
| 从聊天查看 | [待批记录](timeline-pending.png)打开只读桌面，关闭后仍须[审批](approval.png)。应用名为 Hive Desk。 |
| 操作独立窗口 | 只列出一个 960×600 窗口。Scout 获批后获得[操作前图](create-window.png)，通过点击、输入、回车、Ctrl+S 新建和导出。[时间线](timeline.png) · [桌面](desktop.png) · [实际导出](result.md) |
| 接管竞态 | Scout 列出窗口后，脚本暂缓返回快捷键。用户[接管](takeover.png)后才送出 Ctrl+S。真实宿主拒绝，导出仍只有一份。没有测试中止已经注入的按键。 |
| 归还与重启 | 显式归还后发起下一次请求，重新列窗并取得[新帧](resume-window.png)。[聊天记录](resumed.png)。关闭并重新启动 DS-Bot 桌面和宿主，独立 GTK 程序继续运行。成员等级不变，临时授权失效，重启后[再次询问](restart.png)，拒绝后未返回画面。见[逐步日志](run.txt) |

**行为来源**　Rakazo 的 [消息块](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/message-view.tsx#L899-L912)与[电脑卡片](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/components/computers/ComputerCard.tsx)区分待处理与已结束的操作。这里复用 DS-Bot 的时间线、应用审批、成员权限、工具注册、对话和窗口。Hivebot 增加实时入口、本机接管、应用名称、Linux 权限说明和前台级别校验。原生驱动请求使用 `delivery_mode`，构建时同时保留原 `foreground` 判断。只在本机入口突出 This time。

**范围**　当前为一个共享的本机桌面。没有证明各 Bot 私有桌面、远程租约、个人设备撤权或 Windows 实机一致。接管期间关闭的是电脑工具，不能据此推断所有文件、终端或网络工具都暂停。真实外部模型和 Windows 保留待验。

## 复核与回退

[构建与回归摘要](checks.txt) · [运行文件摘要](runtime.txt)。需要 Ubuntu 图形依赖及 Python 的 playwright 和 websocket-client。重放启动独立 HOME 和双 Xvfb，浏览器自动化只操作 DS-Bot 外窗。回环应答器使用占位密钥，内部桌面由 DSH 原生 CU 驱动操作。日志保留隔离环境的输入法提示。示例输出用随机文件名。存档的 result.md 仅裁去末尾空行，原文件摘要见 checks.txt。

```bash
set -eu
app="$HOME/.local/opt/hivebot-agent-cu"
p=work/p10-product-polish
out=$(mktemp -d)
bash "$p/agent-cu/replay.sh" "$app" "$out/chat"
bash "$p/first-run/cu.sh" "$app" "$out/first"
bash "$p/keyboard/cu.sh" "$app" "$out/keys"
(cd "$p/agent-cu" && sha256sum -c SHA256SUMS)
```

回退前先在设置中恢复成员权限并关闭 Computer use，退出程序。用 [hivebot-preview](../first-run/README.md) 启动同版本数据目录。不要同时运行两个副本，也不要删除共享数据。旧版没有本轮前台级别补充校验，回退时保持电脑工具关闭。测试的临时 HOME 与正常使用的目录相互独立。
