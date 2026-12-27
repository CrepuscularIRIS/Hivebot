# 新建 Bot 与下载头像

2026-12-26 · Linux x64 试用版 hivebot-new-bot-v3 · [基线](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [上一版](../chat-asks/README.md)

## 两分钟试用

1. 先试 Chief。在主成员的单聊里发送「请创建名叫 Finch 的 QA 成员，只负责检查安装说明」。看到工具结果后确认侧栏只新增一个 Finch。模型可能先提问，固定回放见下文。
2. 再手工创建。点侧栏上方的「＋」和「新建 Bot」。先留空，再输入 Finch，检查创建按钮和同名提示。改成 River，选择星星、绿色，填写职责和指令。需要指定目录时使用「工作文件夹」。核对模型与权限再创建。
3. 想先保存头像时，右键预览，或用 Tab 聚焦头像后按回车，选择「下载头像」。输入目录后点「前往」，确认当前位置正确再保存。内置角色导出为 512 × 512 透明背景 PNG。单击预览仍能逗动角色。
4. 创建后打开 River 的资料，再重启应用，核对 Finch 和 River。课堂演示请用独立团队，避免在实际团队重复创建成员。

## 安装和回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-new-bot-v3/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-new-bot-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

退出本版后可启动 [#138 对照版](../chat-asks/README.md) 的 `"$HOME/.local/opt/hivebot-chat-asks-v2/hivebot/integrations/rakazo/local-start.sh"`。同一临时团队的两位成员在[回退后](rollback.png)仍然可读。回退不会删除创建的成员或已导出的文件，旧版选择器也没有本轮的目录保护。

这台测试机磁盘余量有限。构建在私有 tmpfs 完成，持久化安装时用 `rsync -rlpc --link-dest` 复用 #138 中内容和权限一致的运行时文件。应用主进程目录、界面和启动脚本独立复制。校验后共 359 个独立普通文件，合计 16,001,987 字节。两版共用部分文件的硬链接，禁止原地改写共享文件。新安装请使用上面的全新目录构建步骤。

## 来源与边界

- Rakazo ed5775f 提供[创建对话框](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/bots/create-bot-dialog.tsx)、[外观选择](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/bots/bot-look.ts)、[头像导出](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/bots/avatar-download.ts)和[长名单测试](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/bots/new-bot-ux.spec.ts)。构建直接提取 `pickLeastUsed` 和 `avatarFileBase`。
- DS-Bot 负责 Chief、TEAM_TOOLS、成员创建与持久化、表单、角色动画、工作文件夹、模型和审批。Hivebot 在[原界面](../../../integrations/rakazo/new_bot.py)增加校验、重复提交保护、常驻入口和目录检查，用[团队已有外观](../../../integrations/rakazo/new-bot-look.mjs)选原生角色，用[下载菜单](../../../integrations/rakazo/bot-preview.js)导出头像。自定义图片与本机代理徽标尚未逐类实测。
- [接口表](routes.tsv)区分本地行为与远程协议。模板创建后续见[内置 Bot 模板](../bot-templates/README.md)。跨空间选择、成员配额、迟到的空间列表响应、账号同步、真实模型与 Windows 桌面待验。目录修复覆盖 Electron 原生选择器的未确认路径。文件落盘过程中目录被删除或写入失败时，仍沿用 DS-Bot 的下载回退逻辑。

## 隔离回放

按[隔离要求](../quiet-replay/README.md)和[图形依赖](../agent-cu/README.md)准备 Playwright、Pillow、Tk、zstandard、websocket-client 和 Xvfb。使用临时 HOME 与两个虚拟显示器。真实 Electron 和 DSH 连接本机模拟模型，无需个人 Key。先按 [#138 固定版本](https://github.com/CrepuscularIRIS/Hivebot/tree/327e7425f12b687742330140e3008f7a42130779)构建对照版。不要在工作桌面直接运行单个点击脚本。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-new-bot-v3"
old="$HOME/.local/opt/hivebot-chat-asks-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
# DS_SOURCE 指向安装时用的 DS-Bot Git 仓库，例如上面的 "$scratch/base"。
bash "$p/new-bot/native.sh" "$app" "${DS_SOURCE:-$scratch/base}"
node "$p/new-bot/verify.mjs" "$host/upstream/page-kit"
for mode in before oldlist; do
  bash "$p/inbox/replay.sh" "$old" "$out/$mode" new-bot "$mode"
done
bash "$p/inbox/replay.sh" "$app" "$out/main" new-bot main "$old"
for mode in long zh; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" new-bot "$mode"
done
(cd "$p/new-bot" && sha256sum -c SHA256SUMS)
```

## 实走结果

| 检查 | 观察 | 证据 |
|---|---|---|
| 对照版手工创建 | 留空可直接创建名为 New Bot 的成员。此轮随机预览还与 Finch 同色同形 | [记录](before.txt) · [空白表单](empty.png) · [意外创建](unintended.png) |
| Chief 与表单 | 模拟模型发起一次 `create_bot`，DS-Bot 创建 Finch。手工输入空白、同名或非法名称不能提交。River 改成绿色星星后提交 | [日志](run.txt) · [Chief](chief.png) · [同名](duplicate.png) · [预览](preview.png) |
| 延迟及重试 | 在测试窗口中暂缓首个提交，按 Esc 和回车后只有一个请求。模拟写入前拒绝，重试数据完全相同，经真实宿主只创建一位 River。重启和切回 #138 均保留两名成员 | [提交中](saving.png) · [重试](retry.png) · [结果](created.png) · [重启](restart.png) · [回退](rollback.png) |
| 头像与路径 | 早期版路径无效时点保存会写到临时 HOME。修复后保存与新建文件夹均禁用。取消后清除暂存文件。有效目录保存的 PNG 含透明和不透明像素 | [旧日志](oldpath.txt) · [旧选择器](before-missing.png) · [新选择器](missing.png) · [更正](cancel-picker.png) · [菜单](save-menu.png) · [保存](save-picker.png) · [文件](avatar.png) |
| 13 人名单滚到底 | 上版两个创建入口都滚出了视野。本版两个入口和最后一位成员同时可见，点建群可选管理员 | [旧日志](oldlist.txt) · [旧图](before-list.png) · [新日志](long.txt) · [1320 × 860](list-1320.png) · [900 × 360](list-900.png) · [建群](group.png) |
| 中文、深色、减少动效、390 px | 模拟组词回车不提交。键盘展开头像菜单，Esc 退出菜单并保留名字。返回未创建成员 | [日志](zh.txt) · [菜单](zh.png) · [关闭后](zh-closed.png) |

[初次失败](initial.txt)保留四项。临时 HOME 默认没有 Downloads，首次按预期路径读文件失败。用 `oldpath` 对照时仅按回车未复现误写，改为实际点击保存才复现。早期版和 #138 的[选择器摘要](picker.txt)相同。要复现，将本版独立副本的 `resources/app/src/preload.cjs` 替换为 #138 对应文件，使用隔离入口和 `new-bot oldpath` 参数。切勿修改已安装版本。新版初测还把 Electron 私有 `downloading` 暂存误计为落盘，现核对实际路径与取消后的清理。中文测试第一次在焦点滚动期间立即打开菜单，菜单[已经收起](early-zh.png)，按 Esc 会退出表单。第二版等待焦点稳定后通过。最终版把键盘开菜单安排在下一帧，去掉按键前的等待后复测通过。

[构建](build.txt)通过 728 项，跳过 1 项 Windows 专用测试，空 HOME 重启通过。[原版目录选择与下载回归](native.txt)通过 31 项，跳过 Windows 长路径用例。[附加检查](checks.txt)包括上游选择算法对比、100 组成员数据、148 项 Node、7 项 Python、42 项文档测试和 11 组隔离反例。另见[安装摘要](runtime.txt)与[证据校验和](SHA256SUMS)。

[新建成员草稿 PR #139](https://github.com/CrepuscularIRIS/Hivebot/pull/139) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/139/checks) · [实现 a91fc527](https://github.com/CrepuscularIRIS/Hivebot/commit/a91fc527128294bfa6cfd2ec5d1dca9828c150a7)
