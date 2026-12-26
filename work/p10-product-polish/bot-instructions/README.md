# 编辑 Bot 资料，查看和恢复工作指令

2026-12-26 · Linux x64 试用版 · [固定版本](../comparison/PLAN.md) · [功能验收](../comparison/FEATURES.md) · [接口映射](../inbox/routes.tsv) · [上一版](../chat-model/README.md)

右键左侧聊天列表里的机器人，选「编辑 Bot」。把对同事展示的介绍填在「简介」，把工作要求写在「指令」。两项单独保存。选聊天顶部的名字可查看资料。

| 资料编辑 | 聊天详情 |
| --- | --- |
| ![名称、标签、简介](profile.png) | ![简介和当前工作要求](details.png) |
| ![按时间查看并预览恢复差异](diff.png) | ![保留冲突草稿和重新加载入口](conflict.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-instructions-v3/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-instructions-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 操作和复查

1. 选一个测试 Bot。名称和标签按 Enter 或点其他地方保存。还没离开输入框时按 Esc 放弃修改。简介可换行，点到其他位置保存，最多 4,000 个 UTF-16 单元。上传头像时选[上传](photo.png)，确认后点「移除照片」可以恢复角色造型。原生形状和颜色点选即保存。
2. 将指令改成「给每条回答加上编号」，点保存或离开输入框。到原聊天发送消息并查看结果。已有聊天仍有历史记录。修改只影响后续请求。
3. 重新进入设置，点「指令历史」。较早、较新按钮可翻看最近 20 版，查看时间、修改类型、差异或完整内容。预览中的减号表示将被移除的行，加号表示将被恢复的行。点「恢复」前核对全部约束。恢复后可立即点「撤销恢复」，也可从历史中找回上一版。当前版本与所选版本完全一致时不能重复恢复。
4. 遇到「指令已在别处修改」，先复制需要的草稿再点「重新加载」。对照新内容后手动合并，避免覆盖别人保存的版本。冲突草稿仅保留在当前编辑器内，离开设置前请自行保留。
5. 指令最多 20,000 个 UTF-16 单元，旧版超长内容在此编辑器只读。历史保存在本机团队的 state.json 内，可能含旧工作要求。不要写入 API Key 或将该文件提供给验收组。普通用户不需要手改文件。

## 回退和升级

完全退出试用窗口及托盘，再按 [#128 的说明](../chat-model/README.md)启动旧目录。旧版可读取[当前工作指令](previous.png)并继续聊天。退出旧版后，重新启动新目录，核对[历史与恢复按钮](restored.png)。两次启动共用测试目录，勿同时运行。旧版没有新增的简介和历史控件，旧版上做的编辑不会补记版本。切回旧程序会保留资料，若需要回到演示前的内容，请先恢复指令、名称、标签与头像。

## 验收依据与边界

- Rakazo [资料更新](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/lib/bots/bot-profile-patch.ts)将简介和指令分开。[编辑器](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/bots/instruction-settings.tsx)以预期文本检查冲突，[存储](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/bots/bot-instructions.ts)保留 20 版并限制撤销。构建提取固定提交的 botProfilePatch、sliceWellFormed、长度常量和[差异算法](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/bots/instruction-diff.ts)。
- DS-Bot 提供头像、名称、标签、详情抽屉、保存队列、权限、资料更新通知和会话分段。Hivebot [增加简介、历史与对照控件](../../../integrations/rakazo/instruction-editor.js)，[在团队存储内检查当前文本和最新版本编号](../../../integrations/rakazo/instruction-history.mjs)。桌面编辑和恢复使用分阶段保存，原生 updateBot 写入也留历史，沿用其原有持久化语义。历史不随普通 roster 返回。
- [实际请求记录](run.txt)来自临时 HOME 中的真实 Electron 和 DSH，回环服务只回复固定文本。用 CuaDriver 点击、Playwright 输入、上传合成图片和断言。测试通过本机接口准备角色、制造并发编辑、新建会话分段并测试容量。证明请求中的指令更新，真实模型遵从度仍待测。
- [调试摘录](prompt-debug.txt)来自第一份中间构建。末行是测试当时的错误结论。初次检查只读系统角色，误判为旧指令仍生效。DSH 0.3.0-rc.5 的 dsh-system-prompt/src/admission.ts 在历史中加入替换说明。dsh-llm-pi-ai/src/context.ts 在当前协议下用 system-reminder 传递。复测读取最后一个有效身份段，跳过普通通知，并检查草稿未进入请求。
- 资料与指令仍计部分覆盖。DS-Bot 名称限制 40，Rakazo 为 80。邮箱认领、生成头像、粘贴与拖放、空间权限、服务端锁、远程、多客户端同步、真人交叉验收和 Windows 桌面待验。并发测试覆盖模拟队列与真实过期请求，磁盘故障为注入模拟。

## 复测

[构建](build.txt)通过 728 项并跳过一个 Windows 专用探测，空 HOME 启动和重启通过。回退复测首次在列表刷新中点到了另一名成员，已在发消息前核对聊天标题。以下核对仅针对隔离桌面，不代表陌生用户安装验收。

[安装文件](runtime.txt) · [并发与模拟故障](history-tests.txt) · [模型回归](model.txt) · [检查](checks.txt) · [校验清单](SHA256SUMS)

先准备[隔离桌面](../quiet-replay/README.md)以及 #128。回放用 Python、Playwright、Pillow、zstandard。只使用脚本内置的模拟凭据。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-instructions-v3"
host="$app/resources/app/node_modules/ds-bot/src/host"
node --test integrations/rakazo/instruction-history.test.mjs
node "$p/bot-instructions/verify.mjs" "$host/upstream/page-kit"
node "$p/bot-instructions/channel.mjs" "$host"
bash "$p/inbox/replay.sh" "$app" "$out/edits" instructions "$HOME/.local/opt/hivebot-chat-model"
(cd "$p/bot-instructions" && sha256sum -c SHA256SUMS)
# 可选模型回归需要 #127，旧版必须还没有输入框模型菜单
bash "$p/inbox/replay.sh" "$app" "$out/models" chat-model rollback "$HOME/.local/opt/hivebot-helper-panel-v3"
```

[资料与指令历史草稿 PR #129](https://github.com/CrepuscularIRIS/Hivebot/pull/129) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/129/checks) · [实现 42e0eac6](https://github.com/CrepuscularIRIS/Hivebot/commit/42e0eac6d33f906b783ae008c6f067f063b9c068)
