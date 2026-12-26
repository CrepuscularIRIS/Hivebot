# M1 / M2 · 接管电脑时的键盘与焦点

2026-12-26 · [引擎基线与安装](../rc5/README.md) · [构建与健康](build.txt) · [本机副本](runtime.txt) · [组件测试](tests.txt)

## 本机演示

在本机运行下方命令打开独立安装的 Linux 验证版。沿用同一用户的 hivebot-local-03 资料目录，先退出其他 0.3 版本。其他机器按 rc.5 的说明从本次提交构建，将新输出目录命名为 hivebot-keyboard。接收方无需密钥即可手动使用桌面。

```bash
app="$HOME/.local/opt/hivebot-keyboard"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

1. 在 Computer → Hive Desk 先查看桌面。点 Take control，点 New task 或聚焦内屏按 Ctrl+N。
2. 输入任务名，Tab 到日期，Shift+Tab 返回任务名。日期格式为 YYYY-MM-DD。再按 Tab 到 Save，回车保存。Ctrl+S 在编辑器内保存，在看板导出。
3. 未保存时按 Esc，首按显示确认，再按丢弃。继续修改会重置确认。没有修改时直接返回。当前未保存的编辑不会被 Ctrl+N 覆盖。
4. Shift+Esc 释放接管，焦点回到接管按钮，不恢复 Bot 操控。此时 Esc 关闭窗口。60 秒无操作仍自动释放。点选提问时 Esc 先取消点选。只在内屏有焦点、已接管且未点选时转发编辑快捷键。

## 实测与范围

对照 Rakazo [输入和只读状态](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/infra/sandboxes/computer/embed.html)、[编辑按键](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/infra/sandboxes/computer/mobile-keyboard.js)和[外层 Esc 判断](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/computers/use-computer-controls.tsx)。Hivebot 保留 DS-Bot 对话框、原生按钮和焦点样式。Shift+Esc 与二次放弃是本机适配选择。没有启用远程服务或赋予模型新权限。

| 复验点 | 证据与观察 |
|---|---|
| [修改前](before.txt) | 同一 DSH rc.5，354abab6 上 Tab 跳到[外部输入框](before-tab.png)，随后 Esc [关闭整层](before-escape.png)。 |
| [修改后](actions.txt) | 外层 1320×860、内屏 960×600，空 HOME。CuaDriver 0.28.0 在 DS-Bot 前台逐键操作。焦点从[标题](draft.png)进入[日期](tab.png)，再[回到标题](reverse.png)，补写字符可见。 |
| E03 / E04 | [首次 Esc](warning.png)保留输入，[再次 Esc](cancel.png)仅取消内层。Ctrl+N [再建任务](new.png)，键入[截止日期](due.png)，[保存聚焦](save.png)后回车。[落盘](saved.png)核对 JSON 恰好一条 check，日期 2027-01-05。 |
| 控制权 | Shift+Esc [返回只读](released.png)，[点新建无响应](locked.png)，Esc [回到团队](closed.png)。测试脚本按屏幕焦点像素与 OCR 断言，不以驱动回执代替界面。组合键必须把修饰键与键名分开传入驱动。 |
| 主路径回归 | [窗口测试](native.txt)在临时 HOME 内验证[中文团队目录与建群](create-room.png)、拒绝受保护目录、重启保留、手动切换电脑权限、[任务事件和追问](result.png)。模型与 Rakazo 服务均为回环模拟。 |

[迁移表](../comparison/FEATURES.md)将 keyboard-shortcuts、computer-panel、group-manage 记为部分。还缺跨客户端帮助与冲突、远端电脑与断线接续、群成员增删与取消、Windows 及真模型端到端。当前测到的是人工接管，不能推断自主派活通过。

## 复验和回退

使用 rc.5 说明中的依赖，在仓库根执行。OLD 代表上述修改前版本。脚本仅在自建的临时显示器中输入。

```bash
root=work/p10-product-polish
proof=$(mktemp -d)
OLD="$HOME/.local/opt/hivebot-rc5"
BEFORE=1 bash "$root/keyboard/cu.sh" "$OLD" "$proof/before"
bash "$root/keyboard/cu.sh" "$app" "$proof/after"
xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' python -B "$root/rakazo/replay_native.py" "$app" "$proof/native"
node --test integrations/rakazo/*.test.mjs
xvfb-run -a /usr/bin/python3 -B integrations/rakazo/check_appearance.py
(cd "$root/keyboard" && sha256sum -c SHA256SUMS)
```

回退前保存编辑、释放控制、退出新副本，重新运行 hivebot-rc5 目录下的 local-start.sh。回退会恢复旧版快捷键行为。未改看板文件格式。
