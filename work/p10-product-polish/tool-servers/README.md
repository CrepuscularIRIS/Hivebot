# 给一个 Bot 开放一个工具

**Linux 试用版 hivebot-tool-servers-v2**　[固定基线](../comparison/PLAN.md) · [88 项功能表](../comparison/FEATURES.md) · [本组 39 项操作](routes.tsv)

DS-Bot 的共享能力里，每台 MCP 服务现在有「工具与权限」。可以先看服务提供什么，再选定一个 Bot，只开放完成任务需要的工具。其他 Bot 的授权独立保存。请使用可信服务。测试本地命令会运行程序，协议协商时可能多次启动。保存后 Bot 可以调用已授权的工具，部分调用不会另弹确认。

## 两分钟演示

准备好模型和一个可丢弃的演示团队。从仓库根目录执行 `realpath work/p10-product-polish/tool-servers/demo.py`，复制输出。这个示例只提供两项固定文本工具，不需要访问外网。

1. **0:00–0:30**　打开「设置 → 工具 → 能力 → 共享能力」，点「添加能力」，名称填 `field`，选 MCP 本地命令。命令填 `/usr/bin/python3`，参数第一行粘贴上一步的绝对路径，保存。无需填写服务密钥。
2. **0:30–1:00**　点「工具与权限」，选目标 Bot，点「测试连接」。核对[两个工具](retry.png)，只勾 `read_weather`，保存选择。重新打开应显示[已选择一项](restart.png)。
3. **1:00–1:30**　在该 Bot 私聊中发「请调用 mcp__field__read_weather，原样返回站点读数」。检查工具记录中出现 `Station A · 19 C`。真实模型有可能不调用，只有看到调用和结果才能记为成功。
4. **1:30–2:00**　回到同一服务，取消勾选并点「撤销授权」。离线也能撤销。重启核对后，仅删除演示用的 `field` 服务，按界面二次确认。已完成的调用和聊天记录保留。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-tool-servers-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-tool-servers-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

退出后用 [#150](../memory-review/README.md) 的 `"$HOME/.local/opt/hivebot-memory-review-v3/hivebot/integrations/rakazo/local-start.sh"` 重新打开同一团队。旧版可读服务配置，不识别单工具授权。实测回退后 `field` 无工具发送给模型。不要在旧版另行启用整台服务。若希望长期回退，先用新版撤销选择。安装目录分离，未改默认启动器。

## 来源、权限和边界

- [Rakazo 操作定义](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/integrations/integrations-rpc.ts#L277-L325)和[工具选择逻辑](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/integrations/mcp-server-update.ts)提供名称校验、可读标签、选择和离线撤销。Hivebot 复用这些规则，把选择保存到共享服务的每个 Bot 名下。此处没有组织管理员角色。
- [DS-Bot](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/host/capabilities.js)负责共享库、表单、命令批准、凭据作用域、存储事务和挂载。DSH 负责协议协商、列表和执行。Hivebot 按精确名称过滤注册，在执行前复核权限。已发送给服务的调用不能通过撤销追回。
- 只测试已保存且已允许的配置。新入口限定桌面，HTTP 明文只允许本机回环，远端要求 HTTPS。探测预算 10 秒，最多 16 页和 512 个名称。探测不调用业务工具，错误不直接回显诊断。成功列表绑定 Bot 和服务版本，新增选择有效期 10 分钟，单次最多 500 项。服务离线也能取消已选项。
- 仅允许 DSH 可原样表示的名称。含特殊字符、会被截断或可能冲突的哈希后缀不开放单独选择。已有整台服务直连或目录授权会在保存时被替换。服务如已加入能力包，先从包中移除。更改连接前需撤销所有单项授权。对其他成员既有的整台服务授权不作修改。
- [接口核对表](routes.tsv)中 12 项有本机行为证据，27 项待核。正式外部服务、OAuth、管理员规则、分配卡审批、插件源、跨空间、外接客户端和 Windows 桌面均未验收。独立插件设置与共享能力属于不同入口。此轮未改 Pstack、团队审批和默认访问级别。

## 隔离复现

按[桌面依赖](../agent-cu/README.md)与[隔离说明](../quiet-replay/README.md)准备环境。双 Xvfb、临时 HOME、独立总线和禁用音频。模型是回环 SSE 回放，MCP 是 [Python 固定数据服务](demo.py)，桌面、DSH、共享能力、工具往返和持久化实际运行。脚本用主机接口准备 Bot、语言及 HTTP 服务，用桌面操作创建本地服务、授权和删除，检查模型真实收到的工具名称与服务端访问记录。回放模型将服务端返回的文本原样发回，测试要求桌面消息中显示 `Station A · 19 C`。

```bash
set -eu
app="$HOME/.local/opt/hivebot-tool-servers-v2"
old="$HOME/.local/opt/hivebot-memory-review-v3"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/tool-servers/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host"
bash "$p/inbox/replay.sh" "$old" "$out/before" tool-servers before
bash "$p/inbox/replay.sh" "$app" "$out/main" tool-servers main "$old"
for mode in zh scope; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" tool-servers "$mode"
done
python -B "$p/comparison/verify.py"
(cd "$p/tool-servers" && sha256sum -c SHA256SUMS)
```

| 实测 | 证据 |
|---|---|
| #150 添加同一服务，旧版无工具选择 | [界面](before.png) · [记录](before.txt) |
| 本地命令分两页列出，调用一个工具，重启和回退 | [选择](discovery.png) · [调用](called.png) · [重启](restart.png) · [回退](rollback.png) · [记录](main.txt) |
| 中文深色，HTTP 列表失败、重试、离线撤销、删除后重启 | [失败](failed.png) · [重试](retry.png) · [撤销](revoked.png) · [记录](zh.txt) |
| Nova 收到零项，Lead 一项，撤销后同一会话及重启均零项 | [会话](removed.png) · [记录](scope.txt) |
| 主机、隔离和回归 | [构建](build.txt) · [Pstack](bindings.txt) · [运行文件](runtime.txt) · [检查](checks.txt) · [校验和](SHA256SUMS) |

[工具服务草稿 PR #151](https://github.com/CrepuscularIRIS/Hivebot/pull/151) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/151/checks) · [实现 91d95fc9](https://github.com/CrepuscularIRIS/Hivebot/commit/91d95fc9c62dff3962ef4745e4039b359c833dcc)
