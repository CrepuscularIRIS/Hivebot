# 在机器人私聊里跟进助手

2026-12-26 · [计划及环境](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [上一版](../chat-products/README.md) · [运行时校验](runtime.txt)

DSH 已创建本机子会话时，聊天底部会出现任务卡片。每页最多三张。展开看进度、工具调用次数和报告，点「打开子会话」进入 DS-Bot 原生查看器。主会话文字不能生成控制按钮。安装不会自动启用外部服务或更改审批策略。

| 进度与报告（模拟事件） | 重启后打开本地测试子会话 |
| --- | --- |
| ![浅色卡片](helpers.png) | ![原生子会话](lineage.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-chat-helpers/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-helpers"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 演示与退出

1. 0–30 秒。在支持 DSH 子任务的机器人私聊中，请它用一个本地助手将给定的三句测试文字整理成两条要点。是否调用工具由模型和权限决定。如果只有普通回答，请核对是否真的创建了子会话。不要把普通回答算作演示成功。
2. 30–60 秒。点任务名，看「进行中」和活动计数。完成后核对报告。点「打开子会话」查看原文，点左上角返回。摘要限最近一轮已加载的文本，最长 12000 个字符。计数限当前已加载的记录。
3. 60–90 秒。若有可继续、仍在运行的助手，方形停止按钮只向该子会话发请求。显示「正在停止」时等中止确认。若失败或超时，请先打开子会话确认状态再重试。断线后显示「待确认」，恢复连接后可点重试。失败、中止和正常完成分开显示。以上为建议用时，未计时实测。
4. 回退时退出应用，运行 `"$HOME/.local/opt/hivebot-chat-products-v3/hivebot/integrations/rakazo/local-start.sh"`。卡片只读原有记录，不新增数据库或配置。旧版仍能读取原聊天。回退不能撤销已中断的任务。

## 行为与证据

- 参考 [Rakazo Web](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/components/messages/SubagentCard.tsx)、[Exact](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/src/thread/rich-cards.contract) 和 [threads.stopHelper](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/threads/threads-rpc.ts#L199)。从固定源码编译 [helperCardState](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/runs/run-state.ts#L182)，遵循 Apache-2.0，保留 LICENSE 与 NOTICE。
- DS-Bot 提供会话目录、事件订阅、Markdown、按钮、查看器和 stop-subagent。Hivebot 将本地直接子会话映射为[原生卡片](../../../integrations/rakazo/chat-helpers.js)，[摘要](../../../integrations/rakazo/helper-state.mjs)核对标头、父会话和来源，过滤推理、工具输入及原始工具返回。错误文本不会被当作停止指令。未继承其他会话的操作权限。
- [构建](build.txt)通过 728 项，跳过 Windows kernel32 专项。空 HOME 和重启通过。[旧版](baseline.txt)在相同目录事件下[没有助手卡片](before.png)。[新版回放](run.txt)使用真实 Electron 和隔离前台点击，子流、停止回执由[测试脚本](frames.js)模拟。检查重复点击、拒绝、重试、[终止](stopped.png)、[深色主题](dark.png)、跨聊天隔离、继续发送、回退和重新升级。真实主机拒绝不存在的子会话。
- [落盘复测](saved.txt)在临时 HOME 两次启动间写入合成子会话。通过真实 DSH 目录、订阅和[报告](persisted.png)进入[子会话](lineage.png)，此模式不注入网页事件。首次样本把标头与正文放进同一压缩帧，被 DSH 拒绝，卡片显示「待确认」。改用独立标头帧并写入子会话描述后通过。[主机测试](host.mjs)用内存服务替身核对停止对象。[群聊商品回归](group.txt)检查草稿、指定成员与购物车隔离。
- 范围仍为部分覆盖。未实测真实模型创建与中断、断网重连、Windows 桌面或 Rakazo 在线客户端。群聊、Classic、外部助手、附件联动、逐消息侧栏、跨端与服务端 messageId 身份映射仍有差距。没有通过模拟回执认定真实中断成功。

## 复测

先按[隔离环境](../quiet-replay/README.md)准备测试依赖，Python 需 Playwright、Pillow、zstandard。仅在专用虚拟显示器运行。使用独立输出目录。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-chat-helpers"
old="$HOME/.local/opt/hivebot-chat-products-v3"
host="$app/resources/app/node_modules/ds-bot/src/host"
node "$p/chat-helpers/verify.mjs" "$host/upstream/page-kit"
node "$p/chat-helpers/host.mjs" "$host"
bash "$p/inbox/replay.sh" "$old" "$out/before" chat-helpers baseline
bash "$p/inbox/replay.sh" "$app" "$out/desktop" chat-helpers rollback "$old"
bash "$p/inbox/replay.sh" "$app" "$out/history" chat-helpers saved
bash "$p/inbox/replay.sh" "$app" "$out/group" chat-products group
(cd "$p/chat-helpers" && sha256sum -c SHA256SUMS)
```

[自动检查](checks.txt) · [证据摘要](SHA256SUMS)

[助手卡片草稿 PR #126](https://github.com/CrepuscularIRIS/Hivebot/pull/126) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/126/checks) · [实现 f93f5023](https://github.com/CrepuscularIRIS/Hivebot/commit/f93f5023d21531b25cfa21293bfcc7298a1ab719)
