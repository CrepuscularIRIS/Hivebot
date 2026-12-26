# 从页面问创建它的 Bot

2026-12-26 · [迁移计划](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [30 条页面接口](../reply-pages/routes.tsv) · [上一轮会话页面](../chat-pages/README.md)

## Linux 试用

先退出旧试用窗口。已有本轮安装时，只执行第一行和最后一行。在新机器上从使用者自己的 DS-Bot 安装包开始，按[构建教程](../engine03/README.md#从-git-和自己的安装包构建)准备固定检出、Node 24 和依赖。模型要支持工具调用，由接收方配置自己的凭据。

```bash
app="$HOME/.local/opt/hivebot-page-ask"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

在私聊或本机群聊中试用以下提示。模型可能改写源码，完整复现请用后面的隔离回放。

```text
请调用 save_page，标题填发布安排，source 原样使用下面两行。回复带上保存结果的 mention。之后收到页面提问时，读取该页，给出日期，再附上同一页面的链接。
const App = () => <Page title="发布安排"><Text>本周五发布。</Text><Button label="核对日期" onClick={() => askBot("我们哪天发布？")} /></Page>;
export default App;
```

| 建议用时 | 操作 | 预期结果 |
|---|---|---|
| 0–45 秒 | 在会话中创建页面并打开卡片 | 出现文字和按钮。打开页面不会发送问题。 |
| 45–75 秒 | 点击按钮，核对会话、Bot、模型和问题，先取消 | [私聊确认](consent.png)与[群聊确认](group-consent.png)会标明收件人和用途。取消后不发消息。 |
| 75–120 秒 | 再点按钮，选择发送到会话 | [等待](working.png)后显示[页面内回答](answer.png)。[群聊回答](group-answer.png)只取页面作者。停止等待仍可到会话查看。 |
| 120–150 秒 | 关闭页面，点击早一张卡片的「下方有更新」 | 焦点移到[最新卡片](newest.png)。[群聊截图](group-newest.png)中问题和回答各一条。只有同会话后来再次发卡才折叠，单独编辑不折叠。 |

## 谁提供了什么

- Rakazo 的[发问流程](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/content/page-ask.ts)、[页面端问答](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/page-kit/src/kit/ask.ts)与[卡片规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/page-links.ts#L157-L222)是行为依据。读取固定提交中的测试样例和辅助函数做[源码对照](origin.txt)。问答最多 2000 / 20000 个 UTF-16 单元。1001 个 emoji 通过上游 Zod 校验，但原版页面和本版均拒绝。
- DS-Bot 提供窗口、会话、群聊、原生按钮样式、引用、工具、审批和消息记录。DSH 执行 save_page。Hivebot 提供[声明解析](../../../integrations/rakazo/page-buttons.mjs)、[发问授权与回复核对](../../../integrations/rakazo/page-ask.mjs)和[界面](../../../integrations/rakazo/pages-ui.js)。沿用[页面引用函数及许可](../../../integrations/rakazo/upstream/page-reference.mjs)。
- 每次确认只对应一个问题，发送前再次比对版本、收件人、会话、模型和群成员。问题、标题、稳定页面引用进入原会话，群聊成员可见。使用 DS 的队列、请求编号和可见回复记录。群里的派发轮次可能先结束，成员仍在处理，需等成员和群聊都结束。多条指令混在同一轮时不猜测答案。超时 10 分钟可在会话查看。私有副本、历史版本和分享链接没有问答操作。

## 实测与回退

沿用[基线](../PLAN.md)，Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K、DS-Bot 0.4.15 e818174f、DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1。使用 [#104 的静音隔离环境](../quiet-replay/README.md)。每次单独建立空 HOME，在 Electron 窗口用 Cua Driver 点击，Playwright 填写、检查和截图。litellm/ui-replay 是本机脚本模型，建 Bot、群和私有对照页使用夹具。工具、聊天、落盘及重启用实际程序。

[私聊](run.txt) · [群聊](group.txt) · [停止等待](stop.txt) · [原有会话页面](cards.txt) · [私有页面](private.txt) · [拒绝审批](approval.txt) · [安装摘要](runtime.txt) · [构建与测试](checks.txt) · [升级回退](upgrade.txt)

使用[桌面回放依赖](../agent-cu/README.md)和固定版 Rakazo 干净检出。对照命令会执行检出内指定源码，请先核对来源。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
node --test integrations/rakazo/{page-ask,chat-pages,pages}.test.mjs
npm install --ignore-scripts --no-fund --no-audit --prefix "$out/deps" zod@4.6.7
(cd "$out/deps/node_modules/zod" && patch -s -p1 < "$RAKAZO/patches/zod@4.6.7.patch")
node "$p/page-ask/compare.mjs" "$RAKAZO" "$out/deps"
bash "$p/inbox/replay.sh" "$app" "$out/dm" ask
bash "$p/inbox/replay.sh" "$app" "$out/group" ask group
bash "$p/inbox/replay.sh" "$app" "$out/stop" ask stop
bash "$p/inbox/replay.sh" "$app" "$out/cards" chat-pages
bash "$p/inbox/replay.sh" "$app" "$out/private" pages group dark
bash "$p/inbox/replay.sh" "$app" "$out/approval" approval
old="$HOME/.local/opt/hivebot-chat-tools"
"$app/resources/primary-runtime/dependencies/node/bin/node" "$p/page-ask/upgrade.mjs" "$old" "$app"
(cd "$p/page-ask" && sha256sum -c SHA256SUMS)
```

回退时撤销分享链接并退出当前主机，启动上一版的 `"$old/hivebot/integrations/rakazo/local-start.sh"`。旧版按纯文本展示交互页，会显示源码。数据库结构不变，已发送的问题留在原会话。升级脚本以临时库核对两版存储模块和双位置置顶。

## 剩余缺口

仅支持示例中的固定 Page、Text 与 Button 写法。其他 JSX 以文本展示，未开放任意脚本、动态输入、Promise 回调、安装应用权限或通知。当前按次确认，重试去重限同一主机进程中的确认记录。超长会话分页、虚拟列表卸载后的旧卡片、跨窗口、账号授权、成员私聊、外部服务与远程客户端仍待验证。未实测 Windows 桌面或真实模型。页面 30 条接口中 9 条有部分本机证据，均未关闭。全部 88 项仍为 19 项部分验证、69 项待核。

### 调试记录

1. 初版只在父轮次结束时取一次聊天记录。群聊实走中记录只有该轮用户问题，页面先报无回复，随后同一 Bot 的回答才进入群聊。现在先查 DS 的群聊与成员活动状态，空结果额外等待落盘。用延迟、错误发言人和有效成员行依次复测，见[专项测试](../../../integrations/rakazo/page-ask.test.mjs)及[群聊重跑](group.txt)。
2. 私聊首轮截图已有问题，测试却按 Bot 的气泡查找用户消息，修正为 DS 的 prompt 角色。提取共享建页步骤时，原引用回放仍用了已移入函数内的输入框变量，重取输入框后从空 HOME 重跑。测试失败不计入通过。
3. 另测丢失页面绑定、模型变更、过期版本、并发重试、旁人消息、混合轮次、隐藏交流、未确认投递、脱离群聊及本机链接静态展示。审批和分享回归保留各自日志。此处不含跨设备与第三方验收结论。

[页面问答草稿 PR #105](https://github.com/CrepuscularIRIS/Hivebot/pull/105) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/105/checks) · [实现 b7089534](https://github.com/CrepuscularIRIS/Hivebot/commit/b7089534c0d756c89673f0f9de58027c12d5fa1f)
