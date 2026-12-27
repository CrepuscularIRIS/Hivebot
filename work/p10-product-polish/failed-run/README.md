# 回复失败以后

2026-12-26 · Linux x64 试用版 hivebot-failed-run-v2 · [基线](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [上一版](../new-bot/README.md)

## 两分钟演示

1. 打开有失败记录的单聊。先看原因，再展开「技术详情」看状态码和请求编号。分享截图前请检查服务商原文是否包含个人信息。点 × 收起，输入框会重新获得焦点。点收起的提示可展开。
2. 服务中断时等连接恢复，再点一次「重试」。原问题应只有一份。密钥错误时先在卡片里保存自己的新密钥，再点重试。不要让别人把密钥发到聊天里。
3. 已有部分回答或工具执行记录时，先核对结果。例如侧栏已经出现 Finch，就不用再创建。需要继续时给出一条新指令。DS-Bot 主动暂停的「继续」单独处理。
4. 发送下一条消息，检查没有多余回复。下方回放能复现延迟到达的旧重试，演示无需让真实服务故障。

## 安装和回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-failed-run-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-failed-run-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

退出新版后运行 `"$HOME/.local/opt/hivebot-new-bot-v3/hivebot/integrations/rakazo/local-start.sh"` 可切回 [#139](../new-bot/README.md)。回退保留本机聊天和已完成的工具操作。旧版没有重试编号校验。请勿同时启动两版读写同一份数据。

本次测试机在私有 tmpfs 构建，用 `rsync -rlpc --link-dest` 复用 #139 内容与权限相同的文件，主进程目录、界面和启动脚本独立复制。比对无差异，独立普通文件 363 个，共 17,140,141 字节。不要原地改写共享硬链接。新机器按上文构建到独立目录。

## 来源和限制

- Rakazo 的[运行规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/runs/run-state.ts)、[重试条件](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/runs/run-error.ts)和[已读记录](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/lib/chat/run-error-storage.ts)直接进入构建。对照[错误提示](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/composer/composer-error.tsx)和[重试事务](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/threads/thread-retry.ts)。
- DS-Bot 提供 Chief、TEAM_TOOLS、模型设置、失败卡、技术详情、审批与实际续聊。Hivebot [接入原卡片](../../../integrations/rakazo/run_retry.py)，[检查可见性](../../../integrations/rakazo/failure-notice.js)后记录最多 100 个已读编号。使用浏览器本机存储。存储不可用或来源变化时可能重新展开。
- [桌面调度](../../../integrations/rakazo/run-retry.mjs)按本机 Bot 归属、会话、失败编号及群消息序号核对。并发重试共用一次投递。写入重试记录失败可再试。已写入后若进程中断，投递结果可能未知，请核对聊天后再发新指令。回执仅说明请求获准，最终以回复为准。
- [接口表](routes.tsv)记录本机映射。尚未验证云端账号、数据库原子性、多设备并发、真实网关、群聊端到端和 Windows 桌面。旧失败记录可能没有编号。无编号的聊天请求无法直接复用，原生收件箱另按当前阻塞时间核对。保留 Pstack 与原权限设置。

## 隔离回放

按[隔离要求](../quiet-replay/README.md)和[图形依赖](../agent-cu/README.md)准备 Playwright、Pillow、Tk、zstandard、websocket-client 和 Xvfb。先从 [#139 固定提交](https://github.com/CrepuscularIRIS/Hivebot/tree/d36d9c4f46e0c772dc519a85c1f31f26c6ea5530) 构建对照版。实际 Electron 和 DSH 使用临时 HOME、两层私有 Xvfb 和本机模拟模型。不需要真实密钥。不要在工作桌面单独运行点击脚本。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-failed-run-v2"
old="$HOME/.local/opt/hivebot-new-bot-v3"
host="$app/resources/app/node_modules/ds-bot/src/host"
node "$p/failed-run/verify.mjs" "$host/upstream/page-kit"
node "$p/failed-run/host.mjs" "$host"
bash "$p/inbox/replay.sh" "$old" "$out/before" failed-run before
bash "$p/inbox/replay.sh" "$app" "$out/main" failed-run main "$old"
for mode in resume auth network tool zh; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" failed-run "$mode"
done
(cd "$p/failed-run" && sha256sum -c SHA256SUMS)
```

## 实测记录

| 场景 | 观察 | 证据 |
|---|---|---|
| 上版缺陷 | 400 后重试成功，再问一个问题。旧请求重放导致第 4 次模型调用和额外回复。错误摘要带有模拟供应商原文 | [上版日志](before.txt) · [原文](before.png) · [多余回复](before-late.png) |
| 相同操作 | 错误摘要简化，展开可看原文。收起后输入框有焦点。旧请求返回 bot/stale，共 3 次模型调用。重启和切回 #139 均未多发 | [日志](main.txt) · [摘要](error.png) · [详情](details.png) · [收起](collapsed.png) · [恢复](retried.png) · [迟到](late.png) · [重启](restart.png) · [回退](rollback.png) |
| 先重启再恢复 | 重新展开原失败提示，点重试成功 | [日志](resume.txt) · [重启后](reopened.png) |
| 密钥被拒 | 401 不显示原文和重试。用原生表单保存虚构密钥，回环服务比对新值成功，收到一次恢复请求 | [日志](auth.txt) · [提示](auth.png) · [表单](repair.png) |
| 模型连接中断 | 仅关闭本机模拟服务的请求连接，首次加自动重试共 6 次。恢复后手动重试 1 次成功 | [日志](network.txt) · [提示](network.png) |
| 工具先成功 | 已执行 create_bot，随后模型报错。提示检查已有结果，无重试。重启后仍只有一个 Finch | [日志](tool.txt) · [界面](tool.png) |
| 简中、暗色、390 px | 卡片不横向溢出，减少动态效果时无入场动画。收起后焦点回到输入框 | [日志](zh.txt) · [截图](narrow.png) |

[构建和空 HOME 重启](build.txt)共 728 项通过、1 项 Windows 专用测试跳过。[调度测试](host.mjs)加载安装版处理程序，用内存成员表和计数器检查并发、群消息插队、忙碌、待审批和存储失败等分支。[附加回归](checks.txt) · [安装文件摘要](runtime.txt) · [证据校验](SHA256SUMS)。

[失败重试草稿 PR #140](https://github.com/CrepuscularIRIS/Hivebot/pull/140) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/140/checks) · [实现 754a4236](https://github.com/CrepuscularIRIS/Hivebot/commit/754a4236d55ca3791753cd78c0b8c586e704bef1)
