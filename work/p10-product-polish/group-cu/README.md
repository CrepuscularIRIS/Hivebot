# 群里派活、看桌面、收文件

新增[前台输入、审批和重启复验](focus/README.md)，包括缺少 Fluxbox 造成的失败。

Linux x64 · 2026-12-26 · [迁移清单](../comparison/FEATURES.md) · [电脑权限](../agent-cu/README.md) · [构建与版本](../rc5/README.md)

DS-Bot 0.4.15，内嵌 DSH 0.3.0-rc.5，Node 24.24.0，Pstack v1，原生 Cua Driver 0.28.0。Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，i9-14900K。双 Xvfb，外层 1320×860，内层 960×600。

## 试用步骤

本机启动独立的 hivebot-group-cu 副本。先退出其他 0.3 版窗口。新机器按[安装教程](../engine03/README.md#从-git-和自己的安装包构建)用本分支构建，输出名换成 hivebot-group-cu。基座安装包由使用者获取。本轮和上轮共用个人的 0.3 数据目录，以下测试脚本另建空 HOME。

```bash
app="$HOME/.local/opt/hivebot-group-cu"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

1. 接收方自行配好支持图像和工具调用的模型。创建两名 Bot，分别叫“小禾二号”和“小禾”。新建群，加入 Chief 和两名成员，把群工作目录选为初始工作区的 `Hive Desk` 子目录。默认位置为 `$HOME/.local/share/hivebot-local-03/workspace/Hive Desk`。
2. 在 Computer use 打开开关，等待 Ready。只给小禾选 Foreground 用于独立桌面打字。Chief 保持原权限。不要选 Full access。
3. 在群里输入 `请@小`。候选里用方向键选“小禾”，按 Tab 补齐。补上“在 Hive Desk 新建 Ship demo，导出 Markdown 并交到群里。”，回车发送。
4. 收到应用审批时，核对群、成员和 Hive Desk。展开顶部提示，点 View live desktop 查看独立画面，关闭后仍要明确回答。演示可选 This time。拒绝或超时不得计为交付。
5. 从小禾的消息打开 Markdown，确认预览里有 Ship demo。切到小禾二号私聊应没有这张卡。重启后回到原群再开一次。演示结束恢复成员原权限，关闭 Computer use。

## 实测与对照

测试建群用 DS-Bot 原生 API，提交、审批与开文件通过 Electron 界面操作。本机 `litellm/ui-replay` 仅按脚本返回模型选择和文字。审批、群成员调度、工具返回、看板及预览都来自运行中的程序。未测真实模型自主规划。测试用例的两轮任务独立，第二轮不依赖第一轮的文件。

| 检查 | 结果与证据 |
|---|---|
| 两人同时收到请求 | 在 Review lab 点名两人。两个模型请求都到达后才允许响应。两人分别读 Blue/brief.md 和 Green/brief.md 并调用 present，Green 先返回。[群内顺序](pair.png)与工具结果一致。 |
| 同名文件 | 两张卡均叫 brief.md。分别打开 [Blue](pair-Blue.png)、[Green](pair-Green.png)。重启后[群内顺序](pair-restart.png)和署名不变，重新打开 [Blue](pair-restart-Blue.png)、[Green](pair-restart-Green.png) 内容仍匹配。两个文件为预置数据。 |
| 单独点名 | Launch lab 用 Chromium IME 接口合成 xiao 并提交“小”。[选择前](mentions.png) · [选择后](selected.png)。仅小禾建立群成员会话。未使用操作系统的实体输入法。 |
| 群审批 | [修复前](before.png)同一审批同时出现在两处。修复后[详情区](drawer.png)与[顶部面板](consent.png)只保留一套可见的本群电脑授权按钮。[查看桌面](preview.png)不作答，明确同意后工具才返回[窗口图](create-window.png)。 |
| 实际交付 | DSH 列出窗口、读图、点击、打字、回车、Ctrl+S，接着 glob 找到随机文件名、read 核对任务、present 交付。[原群](delivery.png)出现一张卡。[打开](opened.png) · [重启](restart.png) · [再打开](reopened.png)。本轮两群共 13 次调用，无重放。 |
| 动画和代码约束 | 上游检查发现侧栏的旧自定义曲线，新版复用 DS-Bot 的 SPRING_GLIDE。观察到列表切换为 290 ms，减少动效时未触发该动画。[运行记录](run.txt) · [构建和回归](checks.txt) · [安装文件摘要](runtime.txt) |

**功能来源**　以 Rakazo 的[群聊与点名定义](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/scripts/feature-map/feature-map.mjs#L420-L435)和[输入匹配逻辑](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/composer/composer-mentions.ts#L145-L236)为参考。直接跑固定提交的匹配函数对照。DS-Bot 负责分派、审批、文件卡和阅读器，DSH 提供工具。Hivebot 适配句中点名、候选排序、实时入口、重复审批显示及独立 Linux 桌面。未运行 Rakazo 在线服务，未验证所有目标种类、移动端、群内取消、私有电脑或 Windows 桌面。

## 复核和回退

仓库根目录执行。需要 Node 24、Python 3.12 以上及 playwright、websocket-client。`compare.sh` 要求两个可信的干净检出目录，使用临时 npm 依赖构建上游匹配函数，结束后删除临时包。`replay.sh` 只连本机测试应答器，无需真实凭据。隔离桌面缺少系统 D-Bus 时可能出现 IBus 警告，打字以实际文件内容为准。

```bash
p=work/p10-product-polish/group-cu
out=$(mktemp -d)
bash "$p/compare.sh" "$RAKAZO" "$DSBOT"
node --test integrations/rakazo/group-picker.test.mjs
bash "$p/replay.sh" "$app" "$out/rooms"
(cd "$p" && sha256sum -c SHA256SUMS)
```

回退前先关电脑工具，退出程序，改用 [hivebot-agent-cu](../agent-cu/README.md)。无需清空数据。旧版群聊点名需在 @ 前留空格，查看桌面从侧栏进入。
