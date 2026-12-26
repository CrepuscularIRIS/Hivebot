# 已发的图片，如何让模型在下一轮跳过

2026-12-26 · Linux x64 试用 · [迁移计划](../comparison/PLAN.md) · [会话接口](../inbox/routes.tsv)

同一条消息发了两张图片，后面只想让模型看其中一张时，点原消息旁的「模型可见图片」，选择「对模型跳过」和对应文件名。看到「已跳过 1 / 2」再继续发消息。图片仍可打开。要让模型再看这张图，请重新上传。

**这项操作不能撤回已经发送的数据。** 文件名仍会出现在跳过标记里。已经在执行的请求、回复里引用的内容、已有摘要和工具获准读取的本地文件不受影响。请使用非敏感的演示图片。[回退前先读这里](#回退)。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-skip-image-v3/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-skip-image-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加支持看图的模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 两分钟演示

| 时间 | 操作 | 预期 |
|---|---|---|
| 0–30 秒 | 在私聊中选一张竖图，打开缩略图，再按 Esc | [缩略图](chip.png)打开后[整图预览](preview.png)不裁切，焦点回到缩略图。可再次打开，点[保存](image-save.png)另存原图 |
| 30–60 秒 | 在一个已有 Bot 的私聊里发送琥珀色和蓝色两张小图，等回复结束 | [打开选择框](private-menu.png)，按 Esc 可取消。重开后只跳过琥珀色图片 |
| 60–90 秒 | 打开[聊天中的原图](private-original.png)，再发一条文字 | 原图还在，后续请求带一张蓝图和一条跳过标记。模型可能还记得早先内容，用日志验证 |
| 90–120 秒 | 在有成员的群聊中重复，另发一次相同图片 | [群聊选择框](team-menu.png)与[已跳过状态](team-skipped.png)跟随 DS-Bot 深色主题。新上传按新消息处理，[私聊重发示例](resend.png) |

## 核对请求

[旧版 #119](baseline.txt)和[本版](run.txt)各从空 HOME 起跑。对本机模型收到的带 tools 请求，按出现顺序记录每个 image_url.url 的 SHA-256 前 12 位。9c334dd0c37b 是琥珀图，c8a9447fc091 是蓝图。日志不写图片内容、提示词或密钥。

| 请求 | #119 | 本版 |
|---|---|---|
| 首次发送，两种聊天 | 琥珀、蓝 | 琥珀、蓝 |
| 跳过后追问与重启后追问，两种聊天 | 两图都在 | 只有蓝图，琥珀图有一个跳过标记 |
| 私聊再传相同琥珀图 | 琥珀、蓝、琥珀 | 蓝、琥珀 |
| 群聊成员收到的图片说明头 | 两个 | 仅蓝图，未见琥珀图的原路径指纹 |

[同名文件测试](../../../integrations/rakazo/skip-image.test.mjs)分别用 Windows 和 Linux 路径检查保留另一张同名图片和说明。它只替换标记函数，真实 Rakazo 标记由另一组测试验证。[主机测试](host.txt)还覆盖文件冒充图片、其他会话、角色错误、重复请求、群聊转述、同一批转述中有相同图片和原消息不变。[构建测试](checks.txt)含远程调用拒绝、磁盘写入失败后重试。用[升级日志](upgrade.txt)核对 #119 既有会话。

## 附件交互

对照 Rakazo 的[输入框测试](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/chat/composer-image-preview.spec.ts)生成相同的蓝底黄圆 PNG。DS-Bot [旧版回放](media-before.txt)中 Esc 关闭预览后焦点丢失。打开前记录缩略图，关闭后仅在页面没有其他焦点时恢复，[本版回放](media.txt)检查缩略图与整图原高 1200、可见比例至少 99%、焦点、保存前后逐字节相同、移除附件、[超限提示](limit.png)和重启。

文件输入由 Playwright 设置，粘贴与拖放用合成浏览器事件触发，未操作系统剪贴板或真实文件管理器。这里核对的是 DS-Bot 拒绝 17 MiB 图片，Rakazo [默认上限](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/threads/attachments.ts)为每份 10 MiB、每条 4 份。尺寸处理、上限对齐、标注、缩放、多类型文件预览和失效恢复仍待验。

## 自动复测

只通过下方入口运行。先做[桌面隔离检查](../quiet-replay/README.md)，[本次记录](quiet.txt)显示 11 组异常配置均在发送输入前被拒绝。不要在当前工作桌面单独运行鼠标或快捷键步骤。

从项目根目录执行。按[电脑测试依赖](../agent-cu/README.md)准备 Python Playwright、Fluxbox、Xvfb 和 Node 24，另备 [#119 独立安装](../chat-export/README.md)。两个版本运行于临时 HOME、双层 Xvfb 和本地模拟模型 litellm/ui-replay。前台点击来自 CuaDriver，辅助操作及断言由 Playwright 完成。Bot、群和样本由脚本创建，未运行 Rakazo 账号服务。

```bash
set -eu
p=work/p10-product-polish
d="$p/skip-image"
app="$HOME/.local/opt/hivebot-skip-image-v3"
old="$HOME/.local/opt/hivebot-chat-export"
host="$app/resources/app/node_modules/ds-bot/src/host"
out=$(mktemp -d)
bash "$p/quiet-replay/test.sh"
nice -n 15 bash "$p/inbox/replay.sh" "$old" "$out/baseline" skip-image baseline
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/live" skip-image
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/upgrade" skip-image upgrade "$old"
nice -n 15 bash "$p/inbox/replay.sh" "$old" "$out/old-media" media-check baseline
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/media" media-check
node "$d/verify.mjs" "$host/upstream/page-kit" "$host"
(cd "$app" && sha256sum -c "$OLDPWD/$d/runtime.txt")
(cd "$d" && sha256sum -c SHA256SUMS)
```

## 来源与适用范围

- **Rakazo ed5775f**　复用[发送者与图片筛选](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/attachments.ts#L110-L115)和[跳过标记](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/attachments.prompt.ts)，核对[消息操作](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/message-hover-actions.tsx#L279-L290)与[服务端写入](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/threads/thread-images.ts)。
- **DS-Bot 0.4.15**　私聊、群聊、输入区、预览、保存框、菜单控件和主题。**Hivebot** 负责构建、图片操作入口、会话与发送者校验、持久化、模型请求过滤、预览焦点修复和回归。DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1，见[本机指纹](runtime.txt)。
- **仍为部分覆盖**　适用本地标准聊天中带本机发送标识的图片。无来源的旧群聊、旧版混合转述、同条消息重复同一个附件、长历史压缩、外部 IM、第三方模型、跨设备身份和权限同步、Windows 桌面均未完成验收。不要把此功能当作访问控制。

## 回退

退出新版，保留数据和安装目录。注意多个 0.3 试用版在同一账户下默认共用 `$HOME/.local/share/hivebot-local-03`。**#119 不识别跳过标记，继续聊天或自动运行可能重新发送图片。** 如需试用旧版，用单独的系统测试账户或隔离 HOME，禁用外部连接和自动任务，仅用测试数据。不要让旧版连接含敏感历史的真实账户。自动升级用例只在隔离环境打开旧记录，不在回退期间发消息。重新启动新版，核对两类聊天的跳过状态再继续。

[跳过已发送图片草稿 PR #120](https://github.com/CrepuscularIRIS/Hivebot/pull/120) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/120/checks) · [实现 6658b0d5](https://github.com/CrepuscularIRIS/Hivebot/commit/6658b0d5e9ae1a783c2ab084651da4fad92f08c0)
