# 在 DS-Bot 对话里回答问题

2026-12-26 · Linux x64 试用版 hivebot-chat-asks-v2 · [基线](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [上一版](../chat-links/README.md)

## 一分钟试用

1. 打开和 Lead 的单聊，发送「请用 ask_user 发一张多选问题卡，问我这次验收哪些功能。给出安装、重启、升级三项，允许我补充其他答案。」
2. 勾选「重启」和「安装」。如果 Bot 允许补充，点「其他答案」输入「回退验证」。输入框只有空格时不能提交。取消勾选会暂时收起草稿，再勾选可继续编辑。输入框中按 Esc 清空补充内容，保留已选项目。
3. 点「提交」。在提问原位核对一张回执。已选项目按原选项顺序展示，自填内容排在最后。单选题点选后直接发送。点右上角关闭可放弃当前问题。
4. 如果还没回答就发了新消息，旧卡片可能由 DS-Bot 标记为已通过消息回答。确认未答新卡仍可用。模型自行选择工具时内容可能不同，精确对照请用下方脚本。

普通问答不会授予电脑权限。允许或拒绝访问应用仍需单独操作 DS-Bot 的审批卡。重启后旧的单次授权不能代替新决定。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-chat-asks-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-asks-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退前处理未答问题并退出本版，启动 `"$HOME/.local/opt/hivebot-chat-links-v2/hivebot/integrations/rakazo/local-start.sh"`。旧版能[读取同一临时团队的回答](rollback.png)，展示顺序仍是点击顺序。旧版缺少关闭操作的卡片编号检查，请勿在旧版重复提交延迟的操作。本版桌面服务会拒绝不带编号的关闭请求，未更新的客户端可能需要在本机桌面关闭卡片。

## 来源与边界

- 对照 Rakazo ed5775f 的[问题卡](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/components/messages/AskCard.tsx)、[回答归属与选项](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/asks/answerable-ask.ts)和[消息、运行与审批编号](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/threads/threads-rpc.ts)。[构建](../../../integrations/rakazo/kit/bundle.mjs)直接采用其 askSelection 和 toggleAskChoice。
- DS-Bot 的 ask_user、show_view、DeepView 选项、键盘操作、收折动画、审批和消息持久化继续工作。Hivebot 负责[补充答案与草稿](../../../integrations/rakazo/ask-choices.js)、[服务端校验](../../../integrations/rakazo/ask-policy.mjs)和[卡片编号传递](../../../integrations/rakazo/chat_asks.py)。只有提问者允许自填的单聊问题才增加「其他答案」。
- [接口表](routes.tsv)保留外部团队会话和工具表单的差距。这里只核对本地会话、卡片与读写权限。Rakazo 的登录用户与运行归属、MCP 工具结构化字段、超时、语音通话问答和跨端重放仍待验。过期测试覆盖卡片被替换、取消或已经回答。应用授权验证限于 DS-Bot 的 Computer Use 路径。

## 隔离回放

按[私有 Xvfb](../quiet-replay/README.md)和[电脑操作回放说明](../agent-cu/README.md)准备 Playwright、Pillow、Tk、zstandard、websocket-client 及图形依赖。按 [#137 的固定提交](https://github.com/CrepuscularIRIS/Hivebot/tree/156e4bfb921149bcb86fcc4252e1001546dde28a)和[上一版说明](../chat-links/README.md)另建对照版。只用下面的入口运行测试，避免向工作桌面发送输入。脚本在临时 HOME 和双层 Xvfb 中运行真实 Electron、DSH 与本机模拟模型，使用虚构团队，无需个人 API Key。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-chat-asks-v2"
old="$HOME/.local/opt/hivebot-chat-links-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
node --test integrations/rakazo/ask-policy.test.mjs
node "$p/chat-asks/verify.mjs" "$host/upstream/page-kit"
node "$p/chat-asks/host.mjs" "$host"
bash "$p/inbox/replay.sh" "$old" "$out/before" chat-asks before
bash "$p/inbox/replay.sh" "$app" "$out/main" chat-asks main "$old"
for mode in typed resume zh; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" chat-asks "$mode"
done
mkdir "$out/approval"
bash "$p/quiet-replay/run.sh" python -uB "$p/chat-asks/approvals.py" "$app" "$out/approval"
(cd "$p/chat-asks" && sha256sum -c SHA256SUMS)
```

## 验收记录

| 操作 | 看到了什么 | 证据 |
|---|---|---|
| 在第二张卡片出现后重放第一张的关闭请求 | #137 会把新问题和新表单一起误判为可关闭。本版两次均返回 `bot/stale`，保留新卡 | [旧日志](before.txt) · [旧问题](before-question.png) · [旧表单](before-view.png) · [新日志](run.txt) · [新问题](question-late.png) · [新表单](view-late.png) |
| 依次选择 B、A 并补充 D，再提交、关闭表单、重启，最后切回 #137 | 只出现一张 A、B、D 回执。重启无待答卡，回退后原答案仍在 | [勾选](selection.png) · [回执](receipt.png) · [关闭](dismissed.png) · [重启](restart.png) · [回退](rollback.png) |
| 单选自填后按 Esc，重新填写并回车。再并发回答另一问题 | 焦点返回，空白不能提交。未允许自填的问题拒收自填内容。并发只接收一次 | [键盘和并发](typed.txt) · [自填](typed.png) |
| 保持未答状态重启，关闭后重放旧回答 | 重启恢复待答问题，关闭后拒收迟到回答 | [日志](resume.txt) · [退出前](pending.png) · [重启后](reopened.png) · [跳过](skipped.png) |
| 中文深色窄窗，390 px，减少动效 | 模拟 `isComposing` 时回车不会提交，Esc 保留勾选项。未操作系统输入法 | [日志](zh.txt) · [中文](zh.png) · [中文回执](zh-receipt.png) |
| Scout 请求控制隔离的 Hive Desk | 拒绝后没有截图。过期授权无法替代当前决定。允许后创建待办并导出一次。用户接管时阻止导出，重启保留任务并重新询问 | [日志](approval.txt) · [权限](permissions.png) · [拒绝](denial.png) · [询问](approval.png) · [创建](create-window.png) · [导出（去掉文件末尾两个空行）](result.md) · [接管](takeover.png) · [再次请求](renew.png) |

首轮[回执](early.png)沿用点击顺序，第二版按原题顺序排列。[脚本初次失败](initial.txt)涉及误读普通审批列表和切换语言时控件尚未稳定。改为读取 `computerLive.asks` 并等待语言选项稳定后，重新执行以上检查。

[构建](build.txt)通过 728 项，跳过 1 项 Windows 专用测试，空 HOME 重启通过。[附加检查](checks.txt)通过 148 项 Node、7 项 Python、42 项文档测试和 11 组隔离反例。另见[安装文件摘要](runtime.txt)与[证据校验和](SHA256SUMS)。本轮尚未验证真实模型、系统输入法和 Windows 桌面。

[提问卡草稿 PR #138](https://github.com/CrepuscularIRIS/Hivebot/pull/138) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/138/checks) · [实现 0783ad54](https://github.com/CrepuscularIRIS/Hivebot/commit/0783ad54fa38aafdfcbf90e75c328430a549ed54)
