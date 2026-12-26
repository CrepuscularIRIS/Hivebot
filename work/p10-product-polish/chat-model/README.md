# 在私聊输入框更换 Bot 模型

2026-12-26 · Linux x64 试用版 · [固定版本](../comparison/PLAN.md) · [功能验收](../comparison/FEATURES.md) · [接口对照](../inbox/routes.tsv) · [上一版](../helper-panel/README.md)

在「设置 → 常规」打开「在输入框显示模型」，回到 Bot 私聊，点击发送旁边的模型名称。切换影响这个 Bot 参与的所有聊天。其他 Bot 和新建 Bot 的默认模型保持独立。关闭显示开关只隐藏入口。

| 在设置中打开 | 选择模型和思考强度 |
| --- | --- |
| ![常规设置](settings.png) | ![模型菜单](thinking.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-chat-model/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-model"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 第一次配置与演示

1. 打开「设置 → 模型」。已有服务商就点名称，新服务商点「添加服务商」。按服务商提供的信息选择协议、端点和模型，使用接收方自己的 API Key。点击「保存」后点「测试」。测试可能向服务商发送请求。截图中的地址和模型仅在自动回放期间有效。
2. 看到 [Connected 和模型名](connected.png) 后打开[显示开关](settings.png)。如果搜不到模型，从菜单底部进入「模型和服务商」，检查[缺密钥提示](missing.png)、端点和模型名。不要把 .env、密钥、个人应用数据或未脱敏截图交给验收方。
3. 选一个空闲 Bot 私聊，点击输入框的模型名，搜索并选择另一款已配置的模型。有思考档位时可用滑块调整。若菜单关闭，重新点模型名。发送一条消息，再到另一个 Bot 核对选择。群聊和助手子会话没有这个入口。
4. 重启后回到原来的 Bot，核对[模型和强度](restored.png)。切换到另一款模型会重置旧档位。需要移除凭据时，先将使用它的 Bot 改到可用模型。进入该服务商，在 API Key 旁点「移除」并保存。使用命名密钥的本次模拟服务应[从搜索中消失](cleared.png)。外部环境提供的密钥由环境管理。
5. 两项新增命令 Choose chat model 和 Cycle thinking level 默认未绑定。需要时可到「常规 → 快捷键」自行设定。DS-Bot 原有 Ctrl+Shift+M 切模式、Ctrl+Shift+E 打开记忆保持原样。没有注册操作系统全局快捷键。

## 退出与回退

关闭试用窗口并退出托盘，启动保留的 [#127](../helper-panel/README.md) 独立安装目录。旧版可以[继续聊天](previous.png)，不显示新增入口。切换版本会保留已保存的 Bot 设置与服务商凭据。如要恢复原有选择，请先在设置里选回原模型和原强度，移除仅为测试添加的凭据。回放使用一次性目录，结束后自动清理。

## 依据与边界

- 旧验收表把「聊天模型」理解成按会话保存。Rakazo [输入框选项](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/composer/composer-model-picker.tsx#L54-L76)实际写入当前 Bot。[botModelPick](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/bots/bot-model.ts#L340-L350)同时清空思考档位。构建从固定提交提取 [normalizeComposerModelPicker](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/lib/models/composer-model-picker-preference.ts)，只有明确开启才显示。
- DS-Bot 提供模型目录、搜索、分组、滑块、动效、服务商编辑器、更新与持久化。Hivebot [在私聊中接入](../../../integrations/rakazo/chat_model.py)这些组件，[限定当前 Bot 和切换行为](../../../integrations/rakazo/chat-model.js)。使用 DS-Bot 的模型引用，不解析或传递 API Key。保留原版跨引擎确认流程，切换引擎请用 Bot 设置。
- 复测纠正了一处假设。DSH 0.3.0-rc.5 的 `dsh-llm-pi-ai/src/adapter.ts` 中，`listModels` 遇到 `MISSING_CREDENTIAL` 返回空数组。缺密钥提示在服务商设置里。没有为演示伪造可点的失效模型。
- 本轮覆盖本机私聊。未验证真实计费服务、错误密钥、运行中撤销密钥、多个同名账号、跨引擎迁移、空间强制模型、个人账号同步、移动端、Windows 桌面或其他人独立安装。快捷键仅验证命令分发与档位顺序，未实走用户绑定。上游目录中的模态标签、旧模型折叠、空间默认项和选择后菜单持续展开尚未完全对齐。

## 证据与复测

[构建摘要](build.txt) · [运行文件摘要](runtime.txt) · [空目录回放](run.txt) · [助手侧栏回归](helper.txt) · [自动检查](checks.txt) · [校验清单](SHA256SUMS)

Linux 构建 728 项通过、跳过一项 Windows 专用探测，空 HOME 重启通过。调试中有一次在设置页点击关闭后开关仍处于开启状态，未确认原因。后续[第一遍界面实走](first.txt)通过，第二遍等设置页稳定后再点，增加对每条带工具聊天请求的模拟凭据归属检查并通过。没有将这两遍算作课堂三遍演示或 20 轮稳定性验收。

在两层独立 Xvfb 中运行真实 Electron、DS-Bot、DSH 和本地模拟模型。测试预置两名 Bot、一个群和两个回环服务商。CuaDriver 在测试桌面点击，Playwright 完成输入、部分导航和断言。日志只统计有工具列表的聊天请求。服务商连接测试和后台请求不计入聊天次数。

| 操作 | 接收端观察 |
| --- | --- |
| Nova 首次发送 | ui-replay，无强度 |
| 保存临时密钥，测试并选择受限模型 | ui-locked，无强度 |
| 选择支持思考的模型并调整滑块 | ui-alternate，high |
| 切到 Lead | ui-replay，无强度 |
| 同一目录回退 #127，再切回试用版 | 两次均为 ui-alternate，high |
| 换回初始模型并隐藏快捷入口 | ui-replay，无强度 |

准备[隔离回放环境](../quiet-replay/README.md)和上一版，Python 需 Playwright、Pillow、zstandard。脚本不读取个人密钥。运行前从仓库根目录执行，确保输出目录是新建的。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-chat-model"
old="$HOME/.local/opt/hivebot-helper-panel-v3"
host="$app/resources/app/node_modules/ds-bot/src/host"
node --test integrations/rakazo/model-controls.test.mjs
node "$p/chat-model/verify.mjs" "$host/upstream/page-kit"
bash "$p/inbox/replay.sh" "$app" "$out/chat" chat-model rollback "$old"
bash "$p/inbox/replay.sh" "$app" "$out/helper" helper-panel live
(cd "$p/chat-model" && sha256sum -c SHA256SUMS)
```

[聊天模型草稿 PR #128](https://github.com/CrepuscularIRIS/Hivebot/pull/128) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/128/checks) · [实现 e2864f53](https://github.com/CrepuscularIRIS/Hivebot/commit/e2864f536d8126c80b2f45653cc51a0a15d46fae)
