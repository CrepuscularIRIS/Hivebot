# 团队待答 · 在 DS-Bot 中回答关联会话的问题

2026-12-26 · Linux x64 试用版 hivebot-team-asks-v2 · [基线](../comparison/PLAN.md) · [功能清单](../comparison/FEATURES.md) · [RPC 对照](routes.tsv)

## 两分钟试用

需要支持邮箱密码登录的可信 Rakazo 测试服务，以及由自己账号绑定的会话。没有服务时，可按下文回放，脚本会创建一次性账号和演示数据。外部连接默认关闭。

1. 打开「设置 → 通用 → 打开团队待答」。单独核对服务地址，例如 `https://team.example.org`。仅本机回环地址可以使用 HTTP。请勿直接把别人发来的链接当作登录地址。
2. 点击「继续」。核对面板上方的主机，再输入自己的 Rakazo 邮箱和密码。不要填写模型密钥。输错密码后地址会保留，点「继续」重试。换站先退出登录。
3. 粘贴同一主机发给你的完整会话链接，格式为 `/app/c/会话编号?space=空间编号`。点击「查看问题」。单选点选即发送，多选可以附上「其他答案」，文字题填完再提交。答复将写入所选服务，演示请用测试会话。
4. 每次提交前重新核对问题。焦点回到窗口或可见页面每隔 15 秒刷新。遇到问题变更或发送结果未确认，请先点「刷新」查结果。不要连续重发。
5. 点「退出登录」或关闭面板。退出后不保留本次账号会话。断网或程序异常退出时，服务端会话有可能仍然有效，请在原服务的账号设置中核对并撤销。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-team-asks-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-team-asks-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

本机试用目录用 `rsync -rlpc --link-dest` 复用 #141 中字节和权限相同的文件，界面、主进程与启动脚本独立复制。复核无差异，独立文件 363 个，共 16,164,839 字节。不要原地改写共享文件。回退时先退出登录和应用，再启动[上一版](../tool-steps/README.md)的 `"$HOME/.local/opt/hivebot-tool-steps-v3/hivebot/integrations/rakazo/local-start.sh"`。本机回退不会撤销服务端已接收的答复。

## Linux 复验

| 场景 | 结果 | 证据 |
|---|---|---|
| 绑定人登录 | 只列 4 张待答卡。勾选安装、重启并附 Rollback，单选 Linux，保留另一张卡的 QA 草稿并提交，拒绝唯一凭据请求。服务收到 4 次答复，退出后会话数归零 | [日志](main.txt) · [问题](questions.png) · [选择与草稿](selected.png) · [凭据保护](protected.png) · [答完](empty.png) |
| 登录、主机、权限 | 密码错误后地址保留。不同主机的链接在客户端拦截。错误账号和错误空间各被服务拒绝一次，读到 0 组问题，提交 0 次。Esc 关闭后会话数为 0 | [日志](guard.txt) · [错误提示](denied.png) |
| 问题被替换、会话过期 | 保留同一消息号修改题目，旧选择未写入。刷新后看到新题，过期后回到服务入口 | [日志](stale.txt) · [拦截](stale.png) |
| 中文深色窄窗 | 390 × 844、系统减少动效。内容容器与滚动宽度均为 328 px，刷新保留勾选 | [日志](zh.txt) · [界面](narrow.png) |
| 重启与回退 | 重启后服务地址为空，没有新请求。同一临时 HOME 运行 #141，新增入口消失 | [重启](restart.png) · [回退](rollback.png) · [日志](main.txt) |

[构建](build.txt)包含空 HOME 启动和重启，728 项通过，Windows 专用 1 项跳过。[回归](checks.txt) · [本机运行文件](runtime.txt) · [证据校验和](SHA256SUMS)。

## 复现命令

按[隔离说明](../quiet-replay/README.md)和[桌面依赖](../agent-cu/README.md)准备 Playwright、Pillow、Tk、zstandard、websocket-client 和 Xvfb。`RAKAZO` 指向固定提交的可信 Git 仓库。回放从该仓库读取并执行固定源文件。双 Xvfb、临时 HOME、无登录总线和音频服务。回退对照可从 [#141 源码](https://github.com/CrepuscularIRIS/Hivebot/tree/2a62cc65b6e77a90fe6ef906a3aa2835dae90f93) 构建。缺少上一版时可省去 main 命令最后一个参数，这会跳过回退检查。

```bash
set -eu
p=work/p10-product-polish
app="$HOME/.local/opt/hivebot-team-asks-v2"
old="$HOME/.local/opt/hivebot-tool-steps-v3"
out=$(mktemp -d)
test "$(git -C "$RAKAZO" rev-parse HEAD)" = ed5775f18219387c9f31d97cae4e241a1c96ea2e
npm install --prefix "$out/test" --ignore-scripts --no-fund --no-audit --save-exact @orpc/server@1.17.4 @orpc/client@1.17.4 better-auth@1.7.30 esbuild@0.28.2 zod@4.6.7
node "$p/team-asks/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
bash "$p/inbox/replay.sh" "$app" "$out/main" team-asks main "$RAKAZO" "$out/test" "$old"
for mode in guard stale zh; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" team-asks "$mode" "$RAKAZO" "$out/test"
done
(cd "$p/team-asks" && sha256sum -c SHA256SUMS)
```

## 来源与缺口

- DS-Bot 提供设置行、弹窗、原生提问卡、主题、Chief 和 TEAM_TOOLS。Hivebot 新增[面板](../../../integrations/rakazo/team-asks.js)、[主进程会话](../../../integrations/rakazo/team-session.mjs)与安装接线。仅在本机 Linux 桌面模式提供入口。密码仅用于向核对过的主机登录，Cookie 留在独立内存分区。未改 Chief 权限、DSH 或审批策略。
- Rakazo 固定提交提供[链接](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/threads/external-conversations.ts)、[提问分类](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/asks/ask-kind.ts)、[多选规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/asks/answerable-ask.ts)和[空间与用户标头](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/lib/query/rpc.ts)。与[上游客户端](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/logic/thread/conversation-requests.ts)对照，保留读取及提交前复核。未执行上游完整客户端的视觉对照。
- [回放](replay.py)使用真实 Electron 界面、CU 点击和 Playwright 控件操作。[回环服务](server.mjs)运行 Better Auth、oRPC、上游[查询和回答路由](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/threads.ts#L917)、[绑定人检查](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/spaces/external-conversations.ts)及等待消息筛选。数据库、成员上下文、消息转换、提交后唤醒均用测试实现。密码随机生成，经管道传递。未使用开发者账号或线上模型。[无网络测试](verify.mjs)另覆盖跨窗口、重复提交、响应丢失、未知字段与导航清理。
- 本轮限普通问题。付款、审批、登录、共享凭据、邮件和策略修改请在原服务处理。单张凭据请求可拒绝，多张无法区分时禁止就地拒绝。待补完整账号页、其他登录方式、实际 IM 转交、跨端并发与持久化、服务端运行恢复、Windows 桌面和第三方验收。

[团队待答草稿 PR #142](https://github.com/CrepuscularIRIS/Hivebot/pull/142) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/142/checks) · [实现 5982bbc5](https://github.com/CrepuscularIRIS/Hivebot/commit/5982bbc58a0b2630f4aeacd3a072c2353e0a1611)
