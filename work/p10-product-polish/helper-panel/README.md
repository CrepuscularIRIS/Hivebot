# 在主聊天旁查看助手，重启后继续交谈

2026-12-26 · [基线](../comparison/PLAN.md) · [逐项验收](../comparison/FEATURES.md) · [停止操作](../inbox/routes.tsv) · [上一版](../chat-helpers/README.md)

点助手名称，在 DS-Bot 原生右侧栏看任务、工作进度和报告。再点一次关闭。想留在聊天中就点右侧箭头。默认收起工具活动，点「工具活动」可看调用次数，偏好保存在此设备。助手名称来自 DSH 子会话目录，聊天文字不能创建助手按钮。

| 主聊天与助手并排 | 停止后 |
| --- | --- |
| ![实际 DSH 进度和模拟模型输出](active.png) | ![中断后停止](cancelled.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-helper-panel-v3/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-helper-panel-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 试用、异常和回退

1. 在已产生可继续助手的本机机器人私聊中，点助手名称。打开「工具活动」可核对工具名和次数。若模型没有创建子会话，界面不会添加虚构卡片。按需切换较早和较新的助手，每页最多跟随三个直接子会话。
2. 点「打开子会话」给它追加文字，按返回键回到主聊天。展开进度查看当前轮输出。存在当前轮文件交付事件时，点「在聊天中查看文件」可进入原生子会话定位文件。不会自动打开文件或调用外部应用。
3. 点助手旁的方块单独停止。以 DSH 的中止事件为准。请求失败时先检查子会话，确认任务仍在执行再重试。回到主聊天发一条消息，核对可正常回复。工具活动、推理内容和工具参数是不同的数据，卡片只展示工具名和计数。
4. 无法继续时，核对是否为当前私聊的可继续助手。普通文件请先移除或改从主聊天发送。一次性任务不能续聊。重启后主会话尚未载入时，首次追加消息会唤醒对应的原会话，以便 DSH 校验归属。
5. 回退先退出新窗口，运行 `"$HOME/.local/opt/hivebot-chat-helpers/hivebot/integrations/rakazo/local-start.sh"`。原聊天保留，回到 #126 的内联卡片。旧版存在下述续聊故障。回退不会恢复已取消的任务。重新启动本版可继续使用侧栏。

## 改动依据

- Rakazo 的 [助手侧栏](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/helper-details.tsx)支持卡片选中、切换、关闭和文件定位。[活动偏好](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/lib/chat/tool-activity-preference.ts)默认隐藏。固定源码编译其偏好解析函数与助手状态函数，保留 Apache-2.0 许可和 NOTICE。
- DS-Bot 提供侧栏注册、标签、拖动、主题、文件行、输入框、订阅、停止和发送确认。Hivebot [侧栏实现](../../../integrations/rakazo/chat-helpers.js)在内联和侧栏之间复用同一条数据流。[续聊适配](../../../integrations/rakazo/helper-delivery.mjs)仅对桌面本地机器人私聊启用，检查父会话所有权、助手目录、模式和 DSH 的地址校验。仍使用 DS-Bot 的请求串行化、重复请求核对与持久化确认。未修改 Chief 的权限、审批、密钥或登录桌面设置。
- [#126 故障](routing-error.png)可在重启后打开有可继续子会话的聊天，进入助手并输入一条消息复现。旧版把它送往普通聊天，DSH 拒绝。仅修改目标编号仍会失败，DSH 需要活动的父会话及专用的 subagents.prompt。测试中还发现目录缓存有机会晚于落盘事件，因此按父记录和 DSH 地址双向核对。

## 复核范围

- [构建](build.txt)、[安装摘要](runtime.txt)、[自动检查](checks.txt)、[文件校验](SHA256SUMS)。Linux 两套测试共 728 项通过，跳过 Windows 专用探测。空 HOME 重启通过。
- [真实 DSH 测试](live.txt)在临时 HOME 中准备合成历史和一份测试文件。随后由真实 DS-Bot、DSH 和本机流式模型处理输入，不拦截会话、停止或发送接口。[文件入口](files.png) → [会话定位](jump.png) → [子会话流式回复](stream.png) → [单独停止](cancelled.png) → [重启后记录](restored.png)。发送同一请求两次，检查落盘只有一份。停止前连接存在，停止后模型端观察到连接断开，主聊天可继续。
- [上版回归](regression.txt)另跑内联卡片，检查停止重试、主会话和旧版历史。
- [交互对照](panel.txt)另用 #126 的模拟事件与停止回执，核对[浅色](report.png)、[深色](night.png)、切换、关闭、隔离、回退到[上一版](before.png)和升级后偏好。两类回放均在临时 HOME、静音双 Xvfb 中用前台点击，不接入用户登录桌面。
- 仍待验证外部模型自主创建、图片续聊、超长记录的文件定位、群聊、嵌套助手、远端和 Windows 桌面。DSH 的助手身份按父子会话绑定，和 Rakazo 服务端 messageId 语义有差异。这里没有连接在线 Rakazo 做实机对照。D13 与 rich-cards 继续按部分覆盖记录。

## 复测命令

先准备[隔离回放环境](../quiet-replay/README.md)和上一版，Python 需 Playwright、Pillow、zstandard。无需模型密钥。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-helper-panel-v3"
old="$HOME/.local/opt/hivebot-chat-helpers"
host="$app/resources/app/node_modules/ds-bot/src/host"
node --test integrations/rakazo/helper-delivery.test.mjs
node "$p/helper-panel/verify.mjs" "$host/upstream/page-kit"
bash "$p/inbox/replay.sh" "$app" "$out/stream" helper-panel live
bash "$p/inbox/replay.sh" "$app" "$out/panel" helper-panel panel "$old"
# 如保留 #125 的独立安装，可再复测内联模式
bash "$p/inbox/replay.sh" "$app" "$out/inline" chat-helpers rollback "$HOME/.local/opt/hivebot-chat-products-v3"
(cd "$p/helper-panel" && sha256sum -c SHA256SUMS)
```

[助手侧栏草稿 PR #127](https://github.com/CrepuscularIRIS/Hivebot/pull/127) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/127/checks) · [实现 cebebb19](https://github.com/CrepuscularIRIS/Hivebot/commit/cebebb19714e54a6d7ad6c33a595d00913d616d8)
