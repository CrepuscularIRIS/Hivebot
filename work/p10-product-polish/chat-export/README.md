# 从侧栏导出聊天记录

2026-12-26 · Linux x64 · [迁移计划](../comparison/PLAN.md) · [会话接口](../inbox/routes.tsv)

**要保存哪一段对话，就右击侧栏中的那一行。** 选择「导出聊天记录」（Export chat），在 DS-Bot 保存窗口核对文件名和路径，再点保存。可以导出未打开的私聊或群聊。导出本身不调用模型，不上传文件，不修改聊天记录。若只想临时复制已载入的文字，原有「复制对话为 Markdown」仍在同一菜单。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-chat-export/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-export"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 两分钟试用

用已有对话就能测试导出。若要发新消息，请使用自己的模型凭据，模型调用可能计费。下面的隔离回放不需要真实 Key。

| 时间 | 操作 | 预期结果 |
|---|---|---|
| 0:00–0:30 | 在 Nova 私聊中发送「发布记录」，附上非敏感的 [交付清单.txt](attachment.png)，再切到 Launch 群聊 | 等回复完成，确认两边历史不同 |
| 0:30–1:00 | 保持群聊打开，[右击 Nova](private-menu.png)，选择「导出聊天记录」，在[保存窗口](private-picker.png)选下载目录 | 打开 [nova-chat.md 示例](private.md)，最旧消息在前，含署名、UTC 时间与中文附件名 |
| 1:00–1:20 | 重新导出 Nova，点[取消](cancel-picker.png) | 原文件不变，聊天也未改变 |
| 1:20–2:00 | [右击 Launch](team-menu.png)，保存到同一目录 | [launch-chat.md 示例](team.md)中能看到发言成员，没有私聊中的发布记录和附件 |

**分享前请打开文件检查。** 文件是普通 UTF-8 文本，包含消息原文、可能敏感的链接及文件名。附件不随文件打包。DS-Bot 的凭据匹配和群聊保密规则不能识别所有私密内容。请使用有权限的本地目录并核对实际保存位置。

## 失败与回退

- 对话在导出过程中切换了所属会话、历史读取失败或分页游标重复时，本轮导出停止。重新打开目标聊天，等同步和正在进行的回复结束再试。
- 上游限制为 20,000 条消息及 16 MiB JSON 响应。这里按本机可见消息计数，并限制中间数据大小。超限会拒绝导出。旧记录缺少有效时间时也会中止，避免生成虚假时间。
- 若目录不可写，请检查 DS-Bot 的默认下载目录，再选有写权限的位置重试。取消保存不会替换已有文件。关闭新版后，运行 `"$HOME/.local/opt/hivebot-source-watch-v2/hivebot/integrations/rakazo/local-start.sh"` 回到 [#118](../source-watch/README.md)。[旧版菜单](rollback.png)仍可复制对话。该操作无需改动聊天存储，单独导出的文件会保留。

## 自动复查

按[桌面回放说明](../agent-cu/README.md)安装测试依赖，沿用安装段的 Node 环境。在仓库根目录运行。下列脚本使用临时 HOME、双 Xvfb、禁用登录总线和音频。Electron 和 DSH 真实运行，CuaDriver 点击，Playwright 输入及断言，模型使用本机 litellm/ui-replay。加 `rollback` 的命令需要保留上一版。上游对照需要在 `RAKAZO` 中指定含 ed5775f 的本地 Git 检出并可下载 Vitest。

```bash
set -eu
p=work/p10-product-polish
d="$p/chat-export"
app="$HOME/.local/opt/hivebot-chat-export"
old="$HOME/.local/opt/hivebot-source-watch-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
out=$(mktemp -d)
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/text" chat-export
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/attachment" chat-export file
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/roundtrip" chat-export file rollback "$old"
node "$d/verify.mjs" "$host/upstream/page-kit" "$host"
python -B "$d/reference.py" "$RAKAZO" "$host/upstream/page-kit"
(cd "$app" && sha256sum -c "$OLDPWD/$d/runtime.txt")
(cd "$d" && sha256sum -c SHA256SUMS)
```

## 来源与结论

- **基线**　Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K、DS-Bot 0.4.15、DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1。[安装指纹](runtime.txt) · [构建与回归](checks.txt)。
- **Rakazo**　固定 [ed5775f 的渲染与文件名规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/threads/chat-export.ts)，核对[侧栏触发方式](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/chat/chat-export.spec.ts)。[7 项上游测试](upstream.txt)检验安装版导出函数，排除了依赖 Prisma 的查询测试。未运行上游登录服务。
- **DS-Bot**　提供侧栏菜单、图标、消息分页与可见性、保存窗口、取消与文件移动。Hivebot 的[桌面入口](../../../integrations/rakazo/chat-export-ui.js)和[宿主适配](../../../integrations/rakazo/chat-export.mjs)限定操作范围、拼接历史并过滤非对话行。[模拟分页与边界](host.txt)覆盖三个分页、两个历史段、权限变化、跨会话拒绝、20,001 条消息超限和转义开销。
- **真实桌面**　[纯文本](text.txt) · [中文附件](file.txt) · [新旧版本往返](run.txt) · [重启后导出](reopened.md)。调试时保存窗口起始位置为临时主目录，自动化浏览器还重定向了下载。测试现显式选目录并将下载交还 Electron，直接核对文件字节。
- **未验范围**　`clear-export` 仅部分覆盖。DS-Bot 中特殊提问、卡片和实时工具视图未逐一映射。文件只含已提交的普通对话和关联文件名。远程空间、Windows 桌面与独立验收仍待核。[上游清空操作](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/threads.ts#L549-L584)涉及权限、取消运行、附件和记忆清理，尚未接入。

[私聊与群聊导出草稿 PR #119](https://github.com/CrepuscularIRIS/Hivebot/pull/119) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/119/checks) · [实现 2c764ec2](https://github.com/CrepuscularIRIS/Hivebot/commit/2c764ec22b479929d9834b73856f5a5f0251dbb1)
