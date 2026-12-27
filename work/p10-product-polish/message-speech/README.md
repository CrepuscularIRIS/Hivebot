# 选段引用、收藏和朗读

2026-12-26 · [迁移总表](../comparison/FEATURES.md) · [安装基线](../PLAN.md) · [上一轮的复制、表情、引用整条消息和置顶](../message-pins/README.md)

## 试用

在 Ubuntu x64 上先按[从 Git 和自己的安装包构建](../engine03/README.md#从-git-和自己的安装包构建)准备上游 DS-Bot 0.4.15 和构建环境。使用本分支，构建教程里的输出目录 `app` 改为 `$HOME/.local/opt/hivebot-message-speech`。本机离线朗读需要安装 eSpeak NG，已经装过可以跳过第一条命令。退出其他版本后再启动。

```bash
sudo apt-get install espeak-ng
app="$HOME/.local/opt/hivebot-message-speech"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

可以直接使用已有的文字回复。需要新回复时，在设置里添加自己的模型。自动朗读默认关闭。每个 Bot 分别保存开关。

| 用时 | 操作 | 看哪里 |
|---|---|---|
| 0–20 秒 | 拖选回复里的几个字，按 Ctrl+L 或点「引用」 | [选段工具栏](selection.png)与[输入框引用](quote.png)。只引用选中的部分。点 × 删除，未选文字时快捷键不插入 |
| 20–40 秒 | 选中文字点「收藏」，到「电脑 → 本机收藏」查找 | [收藏架](saved.png)可放入草稿或移除。收藏跨本机当前资料目录内的聊天共用，退出重开后仍保留。放入草稿不会发送 |
| 40–70 秒 | 已结束的回复 → [更多 → 朗读](menu.png) | [正在朗读](speaking.png)时，消息旁和会话标题旁都可停止。切换聊天也会停止。[中文群消息](group.png)按句播放 |
| 70–110 秒 | [右键 Bot → 自动在本机朗读新回复](option.png)，再发一条消息 | [只读新回复](automatic.png)。重开该聊天不补读。在同一菜单选「关闭自动朗读」后，新回复保持静音 |

**语音来源**　本机自动朗读始终使用本机合成。单条手动朗读遵循 DS-Bot 的系统或 DeepSeek 语音选择。选择 DeepSeek 时菜单会标注服务商，朗读文本将发送到该服务，费用和凭据由接收方管理。没有自动转用付费服务。不要在共享场合朗读或收藏敏感信息。收藏摘录保存在本机 `saved-excerpts.json`，没有加密。

**故障与回退**　[本机朗读失败](missing.png)时检查 `espeak-ng --version` 和声音输出。点提示中的「语音设置」可到 [DS-Bot 原生设置](settings.png)检查语音选项。切回旧版前按需关闭每个 Bot 的自动朗读、移除测试收藏，再退出并启动[上一版](../message-pins/README.md)。旧版本忽略 `hiveReadReplies`。不要删除原有用户目录。

## 核对与边界

- [Rakazo 选段快捷键](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/shell-shortcuts.ts)、[朗读条件](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/message-view.tsx)、[自动朗读](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/use-read-aloud.ts)和[文本处理](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/calls/speech-text.ts)来自固定提交。[直接执行源码对照](origin.txt)覆盖桌面快捷键 384 组组合与 29 个文本样例。另一个表格样例在上游把两行读成 PriceCup，本地保留行间停顿，记为差异。
- DS-Bot 提供选段工具栏、引用和标注、原生消息控件、通知、语音设置、语音分句与播放器。Hivebot 复用上述能力，补了快捷键、朗读动作、按 Bot 的持久开关、本机合成和停止联动。收藏使用已有的 Hivebot 本机摘录。Rakazo 的「从回复创建私有页面」另归 `threads.createReplyPage`，没有用摘录替代该功能。
- [回归记录](checks.txt)含桌面构建、空 HOME、审批与消息测试。上游引用测试暴露了群分段缺成员列表时的异常。恢复原生输入路径后复验通过。首次测试并发执行时 `ask_user` 超时，保留原断言和超时，限制到同时运行 4 个测试文件后复跑。首次离线合成生成音频但被页面策略拦截，桌面页面仅补充 `media-src 'self' blob:`，没有放开脚本和网络来源。
- [浅色回放](run.txt)、[深色回放](dark.txt)、[中文群聊](group.txt)、[语音组件缺失](missing.txt)使用 Linux 真实 Electron 窗口。Cua Driver 0.28.0 负责前台点击，Playwright 选择文本和输入。脚本记录 Chromium 实际媒体事件，播放和暂停委托给原生实现。只验证音频生成、播放进度及停止，不评价物理扬声器和音质。
- 尚待真实通话、后台消息与回执时序、跨端自动朗读、语音模型选择、接收方凭据、Windows 实机和独立验收。只对前台私聊开启自动朗读，群聊可手动读单条。工具、合并的多条群消息以及 Rakazo 专有商品卡片等未纳入文字朗读验收。

## 复现

沿用 Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX / i9-14900K，DS-Bot 0.4.15 e818174f，内嵌 DSH 0.3.0-rc.5，Node 24.24.0，Pstack v1。按[桌面测试准备](../agent-cu/README.md)提供 X11、隔离桌面和驱动依赖。模型为回环 litellm/ui-replay，测试无需外部凭据。`RAKAZO` 指向干净的 ed5775f 检出。每次使用全新输出目录。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/message-speech/compare.mjs" "$RAKAZO"
node --test integrations/rakazo/speech.test.mjs
bash "$p/inbox/replay.sh" "$app" "$out/light" speech
bash "$p/inbox/replay.sh" "$app" "$out/dark" speech dark
bash "$p/inbox/replay.sh" "$app" "$out/group" speech group
bash "$p/inbox/replay.sh" "$app" "$out/pins" pins
(cd "$p/message-speech" && sha256sum -c SHA256SUMS)
```

在没有 `/usr/bin/espeak-ng` 且没有附加语音程序的隔离副本中执行 `bash "$p/inbox/replay.sh" "$app" "$out/missing" speech missing`。本次先验证缺失情形，再将本机 Ubuntu noble 的 espeak-ng 1.51+dfsg-12build1 amd64 包校验后提取至独立试用副本 `hive-deps/bin`。没有更改系统安装或随仓库分发二进制文件。[本次安装文件摘要](runtime.txt)包含可选程序与本机构建产物。

[消息朗读草稿 PR #100](https://github.com/CrepuscularIRIS/Hivebot/pull/100) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/100/checks) · [实现 2e19b3ea](https://github.com/CrepuscularIRIS/Hivebot/commit/2e19b3ea6838759f41ad9648f4fccc64a45122e4)
