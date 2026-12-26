# 在 DS-Bot 聊天中播放 MP4

2026-12-26 · [计划与基线](../comparison/PLAN.md) · [功能验收表](../comparison/FEATURES.md) · [上一版](../image-markup/README.md)

本地 Linux 试用版可以在聊天中直接看 MP4。自己发的视频停在首帧，点中间的播放键才开始播放。机器人交付的文件可以在磁盘上变化，要点击后才读取。使用原生播放条暂停或定位，切到其他聊天会暂停。用右上角的下载键保存，避免重复发送消息。

| 私聊 · 浅色 | 群聊 · 深色 |
|---|---|
| ![首帧](poster-Nova.png) | ![定位后暂停](controls-Launch.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-inline-video-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-inline-video-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 两分钟演示

1. 0–30 秒。在已配置模型的私聊附加一个小型、非敏感的 H.264 MP4，输入「请确认收到了文件」并发送。**发送会将消息交给当前会话和模型处理**。等待发送完成，确认画面没有自己播放。
2. 30–60 秒。点中间的播放键，暂停，再拖到另一时间点。移动鼠标到画面上方，点下载，选择位置。核对文件名及大小。
3. 60–90 秒。在测试群发送同一份视频。把鼠标移到首帧，点右上角全屏，再按 Esc 退出。播放时切换聊天，确认停止。
4. 90–120 秒。回到原聊天，再次点播放。若出现错误，先检查原件是否可用，再点播放重试。损坏或编码不支持时可尝试下载，用本机其他播放器打开。无需重新发消息。

## 验收记录

| 检查 | 结果与原始记录 |
|---|---|
| 同一夹具，新旧版本对照 | [#121 私聊](before-Nova.png)和[群聊](before-Launch.png)仅有文件卡片。[旧版日志](before.txt)含重启。 |
| 本轮安装版 | [操作日志](desktop.txt)记录播放时间推进、暂停、定位至 0.65 秒、[私聊控制条](controls-Nova.png)、[群聊首帧](poster-Launch.png)、[全屏](fullscreen.png)及退出。两次切走都在视频结束前暂停。私聊保存 demo.mp4 的 20,654 字节全部一致，各聊天读取偏移均为单次 0。 |
| 入库前误报 | [首轮摘录](race.txt)记录刚发送时文件未找到，随后手动重试成功。私聊待发送行尚无 seq，群聊待发送行标为 live。修复后待发送行沿用普通卡片，已入库才挂载播放器。 |
| 失败与恢复 | 在临时桌面拦截文件读取，返回 bot/not-found。[缺失提示](missing.png)后撤销拦截，点[播放重试](retry.png)，无新模型调用。损坏视频仍能[下载原件](corrupt.png)。[边界日志](limits.txt)含 1,069,230 字节三块读取、保存校验与重启。 |
| DSH 交付 | 模拟模型请求真实的 present 工具交付临时工作区内的 sample.mp4。[点击前](delivery.png)零读取，[播放后](delivered.png)一次读取。保留原生文件行。[记录](present.txt)含重启后的入口检查。 |
| 相册回归 | [本轮安装版实测](gallery.txt)私聊和群聊仍可切图、缩放、标注、发送和重启后查看。 |
| 合同与回归 | [自动检查](checks.txt)包含固定版本功能表、RPC、DSH 版本和隔离环境检查。 |
| 构建 | [构建摘要](build.txt)共 728 通过，Linux 跳过 1 项 Windows 内核专用检查。空 HOME 启动和重启通过。[版本与文件摘要](runtime.txt)供核对本次构建。 |

## 自动复测

先按[静音隔离](../quiet-replay/README.md)和[桌面测试环境](../agent-cu/README.md)准备依赖，保留 #121 的安装目录。RAKAZO 指向含指定提交的本地 Git 仓库。下列命令在仓库根目录执行。视频从上游 Git 对象提取，仅供临时测试，未随本仓库分发。

```bash
set -eu
p=work/p10-product-polish
d="$p/inline-video"
app="$HOME/.local/opt/hivebot-inline-video-v2"
old="$HOME/.local/opt/hivebot-image-markup-v3"
out=$(mktemp -d)
v="$out/original.mp4"
git -C "$RAKAZO" show ed5775f18219387c9f31d97cae4e241a1c96ea2e:apps/web/e2e/fixtures/inline-video.mp4 > "$v"
echo "721ca53a1511175a7eb792ce7bc273e2102c165702e62376955d96de25991956  $v" | sha256sum -c -
bash "$p/quiet-replay/test.sh"
nice -n 15 bash "$p/inbox/replay.sh" "$old" "$out/old" inline-video "$v" baseline
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/chat" inline-video "$v" rollback "$old"
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/delivery" inline-video "$v" present
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/limits" inline-video "$v" limits
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/gallery" image-markup
node --test integrations/rakazo/video-bytes.test.mjs
node "$d/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
(cd "$d" && sha256sum -c SHA256SUMS)
```

## 来源、限制与回退

- Rakazo 的[原始组件](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/components/messages/ArtifactFileCard.tsx)提供播放生命周期。[上游验收](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/chat/artifact-preview.spec.ts#L146)和附件类型规则作为对照。本次没有启动完整 Rakazo 服务。上游经 HTTP 获取原件，此处不增加 550 个 RPC 的完成数。
- DS-Bot 提供会话、文件授权、分块通道、保存窗口和主题。Hivebot 将播放逻辑接入消息、控制延迟加载和离开时的清理。仅在本地桌面启用，预览上限 16 MiB。其他类型沿用原卡片。播放后下载使用已载入的副本，若工作区文件已更新，请用文件行的保存操作取得当前版本。
- Linux 安装版、临时 HOME、隔离 Xvfb、模拟模型、无声音轨。Computer Use 执行按钮和会话点击，Playwright 填表、设置附件、读进度并调用播放器暂停与定位。没有人工拖动进度条的验收记录。没有验证真实网关、Windows 桌面、其他编码、跨设备权限和音频输出。
- 退出本版，运行 `"$HOME/.local/opt/hivebot-image-markup-v3/hivebot/integrations/rakazo/local-start.sh"`。在同一临时 HOME 上，旧版能再看到两条附件的[原文件卡片](rollback.png)，无重发。切回新版重启可再次加载首帧。此功能未增加持久化格式，无需删除历史或改写配置。

[聊天内播放草稿 PR #122](https://github.com/CrepuscularIRIS/Hivebot/pull/122) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/122/checks) · [实现 00fff8f9](https://github.com/CrepuscularIRIS/Hivebot/commit/00fff8f91b9ba1923ac7edfc10f4de97491e5056)
