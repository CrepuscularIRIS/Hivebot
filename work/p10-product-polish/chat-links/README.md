# 在 DS-Bot 聊天中确认链接

2026-12-26 · Linux x64 试用版 hivebot-chat-links-v2 · [基线](../comparison/PLAN.md) · [功能验收表](../comparison/FEATURES.md) · [上一版](../chat-diagrams/README.md)

## 一分钟试用

1. 打开「设置 → 通用」，关闭「直接打开聊天链接」。首次使用默认开启，和 Rakazo 一致。该设置仅影响用户点选的聊天链接，不会替 Bot 同意工具调用。
2. 让 Bot 用 Markdown 回复一个你熟悉的网页链接。点击链接，核对完整地址和加粗的目标主机。点「取消」或按 Esc 不会访问目标。点「打开」只确认这一次。
3. 如果愿意让整个站点免确认，点「始终打开」并核对按钮上的域名。比如信任 docs.example.com 时，help.example.com 也会直接打开。同在 github.io 的不同租户独立判断。
4. 在「设置 → 通用 → 信任的站点」点「移除」。在直接打开已关闭时，下次点击会恢复询问。若保存失败，当前链接只打开一次，下次仍会询问。

开关和站点保存在本机 DS-Bot 桌面配置中。同一配置的使用者共用此列表。共用电脑建议使用独立系统账户。站点列表不存路径、查询参数和片段，原始消息仍在聊天中。外部网站交给系统浏览器，本地项目预览沿用 DS-Bot 的右侧浏览器面板。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-chat-links-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-links-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退时退出本版，运行 `"$HOME/.local/opt/hivebot-chat-diagrams-v3/hivebot/integrations/rakazo/local-start.sh"`。**上一版直接打开链接，不提供逐次询问。** 不必删团队目录或修改密钥。已经在同一个临时 HOME 复验[原消息与回退行为](rollback.png)。如需清空本版的信任记录，回退前先从列表逐项移除。

## 行为来源

- Rakazo ed5775f 的[偏好与撤销用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/settings/trusted-link-sites-settings.spec.ts)、[点击和弹窗](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/chat-ui/src/markdown.web.tsx)和[账号隔离用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/content/trusted-link-sites.test.ts)是对照依据。
- [构建器](../../../integrations/rakazo/kit/bundle.mjs)从固定提交编译链接确认、目标拆分与站点识别函数。Hivebot 提供[本地存储](../../../integrations/rakazo/link-policy.mjs)和[交互接入](../../../integrations/rakazo/chat-links.js)。DS-Bot 提供 Markdown、原生弹窗、焦点管理、通用设置、预览浏览器和 Electron 外链处理。
- [四条接口映射](routes.tsv)仅代表本地行为。未启用 Rakazo 云服务。账号同步、多设备并发、系统右键菜单、图表内链接和其他客户端仍需单独核验。

## 隔离复现

按[私有双层 Xvfb](../quiet-replay/README.md)和[电脑测试依赖](../agent-cu/README.md)准备 Python Playwright、Pillow、zstandard、Tk 和 Fluxbox。按 [#136 固定提交](https://github.com/CrepuscularIRIS/Hivebot/tree/c66a6463faf1face04cbb1f67fafcb043166488b) 的[说明](../chat-diagrams/README.md)准备上一版。测试使用临时 HOME、回环模拟模型与私有显示，不需要真实密钥。只通过下列入口运行，勿直接在登录桌面执行 Python 回放。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-chat-links-v2"
old="$HOME/.local/opt/hivebot-chat-diagrams-v3"
node "$p/chat-links/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
bash "$p/inbox/replay.sh" "$old" "$out/before" chat-links before
bash "$p/inbox/replay.sh" "$app" "$out/main" chat-links main "$old"
bash "$p/inbox/replay.sh" "$app" "$out/zh" chat-links zh
bash "$p/inbox/replay.sh" "$app" "$out/native" chat-links native
(cd "$p/chat-links" && sha256sum -c SHA256SUMS)
```

## 测试记录

| 场景 | 实际观察 | 截图 |
|---|---|---|
| [#136 旧版](before.txt) | 点击链接走系统默认导航，通用设置无此开关。回放拦截了跳转。 | [旧设置](before.png) |
| [桌面点击](run.txt) | 默认直接打开。禁用后核对完整地址、目标主机、取消和焦点恢复。测试过 Enter、Esc、中键、一次打开、行内代码网址和危险协议保留纯文本。 | [消息](links.png) · [询问模式](ask.png) · [确认](confirm.png) |
| [展开表格](run.txt) | 表头链接打开确认。第一次 Esc 回到链接，第二次关闭表格。不同共享托管租户分别询问。 | [叠层](nested.png) · [另一租户](tenant.png) |
| [设置与重启](run.txt) | 重启后开关和站点保留。移除后恢复询问。模拟储存写入失败，提示失败且下次仍询问。 | [列表](sites.png) · [提示](failure-notice.png) · [重启后](reopened.png) |
| [中文深色窄窗](zh.txt) | 390 px 下目标站点与端口可读，整段 URL 与标题左侧对齐，按钮能正常操作。 | [修正前](early.png) · [修正后](zh.png) |
| [Electron 与内置浏览器](native.txt) | 系统交接收到直接打开和确认打开各一个完整网址。取消没有交接。本机页面仅在确认后收到请求并出现在右侧。 | [预览](preview.png) |

[回放脚本](replay.py)用真实 Linux 客户端、DSH 和本地模拟模型。main 与 zh 在窗口层记录外链，native 在临时副本中保留 Electron 路由，只把系统浏览器调用替换为记录地址。临时副本额外占用约 2 GB，退出后删除。未打开个人浏览器，未验证系统默认浏览器加载外站、真实网关和 Windows 桌面。

[初次失败](initial.txt)记录 DS-Bot 样式提取时缺少 TransformStream 和测试窗口管理器未启动。构建只引入上游站点函数需要的文本模块后通过。测试机未全局安装 Fluxbox，回放使用本机已有的独立测试依赖目录。首次截图的地址贴边，修正后增加了标题与地址对齐的断言。

[构建与空 HOME 重启](build.txt)共 728 项通过，跳过 Windows 专用探测 1 项。[附加检查](checks.txt)包括[编译后的站点规则](verify.mjs)、145 项 Node、7 项 Python、42 项文档和 11 组隔离反例。[产物摘要](runtime.txt)相对于本机安装目录。

[链接确认草稿 PR #137](https://github.com/CrepuscularIRIS/Hivebot/pull/137) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/137/checks) · [实现 e3c4d8de](https://github.com/CrepuscularIRIS/Hivebot/commit/e3c4d8def0683f27b289caae61d53384d363f229)
