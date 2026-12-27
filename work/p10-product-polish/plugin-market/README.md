# 在 DS-Bot 中预览、安装和移除 Rakazo 插件

**Linux 试用版 hivebot-plugin-market-v2**　[基线](../comparison/PLAN.md) · [10 项接口对照](routes.tsv) · [全量进度](../comparison/FEATURES.md)

## 两分钟离线演示

使用测试团队。示例随应用提供，浏览、安装和移除均不需要密钥。新组件默认不分配给 Bot。

1. **0:00–0:25**　打开「设置 → 插件 → 插件市场」。对比[上一版插件页](before.png)和[中文深色目录](zh-catalog.png)。搜索 `mc serv`，找到 `Mcp Server`。也可以搜 `hello` 试用只有技能的示例。
2. **0:25–0:55**　点「预览」，核对[来源、版本、提交、摘要和组件](preview.png)。示例提供 `search-docs` 技能和 `docs` 连接器。保留两项，点「安装」，在[已安装](installed.png)检查结果。连接器使用示例地址，不能查询实际文档。
3. **0:55–1:25**　点开已安装插件，取消勾选 MCP 连接器并保存。重启后应[只剩下技能](restart.png)。使用自备模型时，在「设置 → 工具 → 能力」核实技能并给测试 Bot 分配，再要求它用 `skill` 读取 `search-docs` 指令。[实际读取](loaded.png)使用本地测试模型和真实 DSH，未连接示例服务器。
4. **1:25–2:00**　在「已安装」点「移除」，再点[确认移除](zh-confirm.png)。确认[条目消失](zh-removed.png)。移除会清理该组件的 Bot 和能力包关联。需要保留原分配时，请先记下选择。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-plugin-market-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-plugin-market-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退前用本版移除新装的插件并退出。若已保留 [#152](../tool-approval/README.md)，运行 `"$HOME/.local/opt/hivebot-tool-approval-v2/hivebot/integrations/rakazo/local-start.sh"`。[回退实测](rollback.png)使用同一个测试 HOME。旧版没有市场入口和组件保护。本轮没有改系统快捷键、默认启动器或桌面设置。

## 来源、权限和故障处理

- DS-Bot 提供插件页、共享能力、分配与写盘。Hivebot 在插件页复用原生搜索栏、卡片、按钮和主题。目录分类、搜索、解析和预览来自固定版 Rakazo 的[市场](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/integrations/plugin-marketplace.ts)、[解析器](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/integrations/plugin-connectors.ts)和[预览](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/integrations/plugin-preview.ts)。
- 四个离线条目包括两个上游示例及两个精选技能。点「加载公开目录」会匿名从 GitHub 读取 Cursor、xAI 目录，可能产生数百次请求。也可在「从 GitHub 添加」预览 `https://github.com/elie222/rakazo@ed5775f18219387c9f31d97cae4e241a1c96ea2e#examples/plugins/hello-world`。远端条目再次预览时仍需网络。只使用公开地址，不要粘贴密钥。
- 首次测试中两份目录可读，但[子请求超时 302 次](initial.txt)。改为浏览时按索引显示名称，预览时再取独立清单，保留分类所需的 MCP 配置读取。[同一主机模块复测](public.txt)用时 10.684 秒，目录请求 483 次，错误 0 次。Cursor 447 条、xAI 31 条，另有 66 条被上游规则筛除或资料不全。数字会随网络和目录变化。仅验证在线目录与一个固定提交预览，未安装远端条目。出现网络提示时检查 GitHub 连通性后重新加载，离线条目仍可用。
- 只安装可信来源。预览绑定团队、共享库版本、来源和摘要，最多保留最近 8 次，10 分钟内有效。过期后重新预览。更换版本前先移除旧版。[同名冲突](conflict.png)时不覆盖原记录，去掉冲突组件后重试。安装不会自动运行命令或为成员授权。连接自备的可信服务时，沿用[分配与审批流程](../tool-approval/README.md)。
- 只接入可独立使用的文本技能和符合条件的 HTTPS Streamable HTTP 连接器。技能附件、SSE、命令服务、静态头、查询参数与需要凭据的连接器尚未迁移。不能用目录条目数推算可安装数。跨组织投稿审核、技能目录服务、远程身份、真实模型、Windows 桌面仍待核验。

## 隔离复现

按[桌面依赖](../agent-cu/README.md)和[隔离说明](../quiet-replay/README.md)准备。每个场景使用单独 HOME、Xvfb、总线和静音环境。Computer Use 操作原生界面。主场景通过 DS-Bot 接口给测试 Bot 分配保留的技能，回环 SSE 指示 DSH 调用，检查真实工具返回。冲突场景通过接口预置同名技能。

```bash
set -eu
app="$HOME/.local/opt/hivebot-plugin-market-v2"
old="$HOME/.local/opt/hivebot-tool-approval-v2"
p=work/p10-product-polish
host="$app/resources/app/node_modules/ds-bot/src/host"
out=$(mktemp -d)
node "$p/plugin-market/verify.mjs" "$host"
bash "$p/inbox/replay.sh" "$old" "$out/before" plugin-market before
bash "$p/inbox/replay.sh" "$app" "$out/main" plugin-market main "$old"
for mode in zh conflict; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" plugin-market "$mode"
done
(cd "$p/plugin-market" && sha256sum -c SHA256SUMS)
```

需要独立联网复核时，运行 `env -i PATH="$PATH" node "$p/plugin-market/public.mjs" "$host" --catalog`。省略 `--catalog` 只预览固定示例。CI 不访问公开目录。

[原版对照](before.txt) · [英文与回退](main.txt) · [中文深色](zh.txt) · [冲突与重试](conflict.txt) · [构建和空 HOME](build.txt) · [Pstack](bindings.txt) · [运行时摘要](runtime.txt) · [回归记录](checks.txt) · [校验清单](SHA256SUMS)

[插件市场草稿 PR #153](https://github.com/CrepuscularIRIS/Hivebot/pull/153) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/153/checks) · [实现 d0f9e2a6](https://github.com/CrepuscularIRIS/Hivebot/commit/d0f9e2a6867f6ab7667d340b9c9aff6828c9ae91)
