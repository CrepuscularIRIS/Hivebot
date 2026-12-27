# 在对话中批准 MCP 工具

**Linux 试用版 hivebot-tool-approval-v2**　[固定基线](../comparison/PLAN.md) · [6 项补测](routes.tsv) · [上一轮 39 项对照](../tool-servers/routes.tsv) · [全量进度](../comparison/FEATURES.md)

当 Bot 在用户发起的私聊中通过 `attach_capability` 申请使用一台 MCP 服务时，Hivebot 在原对话显示审批卡。保存配置、允许启动本地程序、给某个 Bot 授权是三个独立决定。

## 两分钟演示

准备可丢弃的测试团队和自己的模型。按[演示数据说明](../tool-servers/README.md)第一步添加本地服务 `field`。参数只需一行 [demo.py](../tool-servers/demo.py) 的绝对路径。保留未分配状态。不要测试来历不明的命令。

1. **0:00–0:30**　给主 Bot 发送「请用 attach_capability 为你自己申请 field。等我批准后调用 read_weather，原样返回站点温度。」若模型没有调用，不能把口头答复算成申请。检查[卡片](pending.png)中的成员和服务名称。
2. **0:30–1:00**　点「查看工具 → 测试连接」。测试会运行已允许的本地程序，协议协商可能启动多次。核对[列表](review.png)，仅勾选 `read_weather`。点「连接所选工具」。空闲会话会自动继续，核对[返回的站点读数](connected.png)。忙碌时不排入额外回合，必要时发送消息继续。
3. **1:00–1:30**　重启后打开「设置 → 工具 → 能力 → 按 Bot 查看工具权限」。核对[已分配列表](grants.png)。在 `field` 行点「工具与权限」，选定该 Bot，取消勾选并撤销。无需再运行服务。
4. **1:30–2:00**　回到聊天。确认[原卡可以重新操作](reopened.png)。点「暂不连接」，检查[已忽略](dismissed.png)。清理时只移除演示用服务。已有聊天和工具调用历史会保留。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-tool-approval-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-tool-approval-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退前先用新版撤销演示授权，再退出并运行 `"$HOME/.local/opt/hivebot-tool-servers-v2/hivebot/integrations/rakazo/local-start.sh"`。旧版 #151 能读取服务和已保存的单项授权，没有聊天审批卡。完整安装目录分离，未覆盖用户默认启动器。回退旧版后不能依赖本轮新增的审批限制。

## 实现与边界

- 对照 Rakazo 的[聊天卡片](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/message-cards.tsx#L690-L824)、[决定和重新开放规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/integrations/mcp-approval.ts#L386-L520)与[分配接口](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/mcp.ts)。沿用上游的[续跑提示](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/bots/hidden-turns.prompt.ts#L62-L64)与工具选择逻辑。只连接用户明确选择的工具。
- DS-Bot 提供原生工具调用、会话记录、共享能力、命令批准和消息投递。Hivebot 将申请关联到实际工具调用、Bot、会话与服务版本，在原记录位置显示卡片。桌面端对同一服务、同一 Bot 的待处理副本一并更新。旧版本的决定被拒绝。只忽略请求不会修改分配。审批记录使用 DS-Bot 的共享库写入队列，写入失败会回退。每台服务最多保存 128 张卡片，优先移除已有结论的旧卡。
- 用户在设置中添加的可信命令沿用 DS-Bot 的原生许可。Bot 创建的命令必须先由用户在「共享能力」核对程序和参数并允许，才能在卡片点测试。批准后可直接调用已选工具，原有执行审批仍按 DSH 策略生效。若需要整台服务、目录模式、跨 Bot 或含 MCP 的能力包，请用户在共享能力和 Bot 设置中自行分配。
- 本轮支持桌面用户主动发起的直接会话。群聊、嵌套调用、后台任务、外接代理、手机和页面没有这个审批入口。权限落盘后才尝试续跑，投递时会复核授权和忙碌状态。授权与消息投递分两步，进程若在中间退出，重开后需自行发送消息。没有宣称跨崩溃恰好投递一次。
- 仅核对本机团队，未接入组织账号、浏览器 OAuth、跨空间共享、外部服务或跨设备的通知与冲突处理。Windows 桌面、真实模型和多人身份仍待验。完整范围保留在[全量验收表](../comparison/FEATURES.md)。

## 隔离复现

先按[依赖说明](../agent-cu/README.md)和[隔离说明](../quiet-replay/README.md)准备。回放使用两个 Xvfb、临时 HOME、独立总线及静音环境。模型用回环 SSE，服务用固定的 Python 样例。真实桌面、DSH、工具注册、消息投递、权限持久化和重启均实际运行。测试通过接口准备成员、已存服务和另一成员的目录权限，使用 Computer Use 点击审批卡和设置控件。`scope` 分支由 DSH 实际调用 `save_capability` 创建本地命令。

```bash
set -eu
app="$HOME/.local/opt/hivebot-tool-approval-v2"
old="$HOME/.local/opt/hivebot-tool-servers-v2"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/tool-approval/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host"
bash "$p/inbox/replay.sh" "$old" "$out/before" tool-approval before
bash "$p/inbox/replay.sh" "$app" "$out/main" tool-approval main "$old"
for mode in zh scope; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" tool-approval "$mode"
done
python -B "$p/comparison/verify.py"
(cd "$p/tool-approval" && sha256sum -c SHA256SUMS)
```

| 验收点 | 观察依据 |
|---|---|
| 同一申请在 #151 直接接入，当前版等待用户选择 | [旧版](before.png) · [旧日志](before.txt) · [待审](pending.png) |
| 首轮误把保留的会话记录当成忙碌，批准后对话未继续。改为核对活动回合和排队输入 | [修复前](idle-before.png) · [选择](review.png) · [一次续跑、一次业务调用、旧决定失效](main.txt) · [修复后](connected.png) |
| 重启保留，设置撤销后原卡重新开放，回退 #151 可打开同一团队 | [分配](grants.png) · [重开](reopened.png) · [回退](rollback.png) |
| 中文深色，忽略后重启无网络请求 | [申请](zh-pending.png) · [已忽略](dismissed.png) · [记录](zh.txt) |
| Bot 创建的命令未允许前无法测试，重启后待审卡保留，忽略后 Nova 的目录权限仍在 | [禁用状态](needs-approval.png) · [按成员筛选](filtered.png) · [记录](scope.txt) |
| 构建、隔离、审批状态、版本和校验 | [构建](build.txt) · [Pstack](bindings.txt) · [回归](checks.txt) · [运行文件](runtime.txt) · [校验](SHA256SUMS) |

[工具审批草稿 PR #152](https://github.com/CrepuscularIRIS/Hivebot/pull/152) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/152/checks) · [实现 3517b860](https://github.com/CrepuscularIRIS/Hivebot/commit/3517b86072a758dbe5a80ae77572dc701df8d504)
