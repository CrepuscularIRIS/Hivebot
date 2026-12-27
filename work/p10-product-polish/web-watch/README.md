# 监听网页变化与商品补货

2026-12-26 · Linux x64 · [总计划](../PLAN.md) · [六种变化来源](../file-watch/sources.tsv) · [任务接口](../routines/routes.tsv) · [普通任务升级](../routines/upgrade.txt) · [文件监听](../file-watch/README.md)

**试用入口**　在 DS-Bot 选择「电脑 → 定时任务 → 新建任务」。选提示词和私聊 Bot，写好任务名、指令，再选「网页 → 设置监听」。桌面须保持打开。使用自己的模型凭据，触发后调用模型可能计费。仅演示时可直接运行下方的隔离脚本，无需外部模型或真实商店。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-web-watch/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-web-watch"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 如何选择

| 场景 | 设置 | 触发规则 |
|---|---|---|
| 发现发布状态变化 | 选「HTTPS 变化」，填你有权查询的公开 HTTPS 地址。响应如 `[{"id":"linux","status":"pending","time":"10:00"}]` 时，可填 `id, status` | 只跟踪标识和状态。仅时间改变不会启动 Bot。最多填一个标识和四个字段。留空比较全部内容，JSON 对象键排序变化不会触发 |
| 等一件蓝色商品补货 | 选「商品补货」，填商品页公开地址，规格填 `Blue`。指令示例为「告诉我蓝色款补货的商品和价格，不下单」 | 首次有货保持安静。已知缺货后变为有货才提醒。同一规格一直有货也只报一次。再次缺货后可重新触发。仅能读取结构化商品信息 |

[新建任务](new.png) · [选择字段](source.png) · [选择规格](stock-source.png) · [补货前](stock-quiet.png) · [定位聊天回复](stock-reply.png)

![深色界面中的指定规格补货通知](stock-changed.png)

1. 设定检查间隔，默认 15 分钟，最短 5 分钟，最长 1440 分钟。
2. 点「核对」，检查接收 Bot、任务指令、地址和跳转范围。[核对页](review.png)允许返回修改。此时未请求页面，也未保存新任务。
3. 点「开始监听」授权定期 GET。首次建立基线。展开任务，点「网页监听」查看检查时间、最近变化和投递次数。可「立即检查」或等待定期检查。点击「投递记录 → 查看回复」定位消息。
4. 「更改」后需重新核对并开始，按新来源建立基线。监听计数清零，历史投递保留。暂停可停止后续访问。对已暂停的监听重新点「开始监听」会重新启用。

**数据边界**　只填写非敏感公开链接。地址保存在本机，查询参数也可能包含秘密。不要填私密链接、签名 URL 或 API Key。监听不接受自定义请求头、Cookie 或请求体。普通检查只告诉模型内容已变。补货会把网页提取的商品名、规格、价格、卖家作为外部数据交给 Bot，原始页面不会附带。网页文字不可信，保留现有工具审批。

## 故障与恢复

| 现象 | 如何处理 |
|---|---|
| [地址被拒](private.png) | 核对 HTTPS 地址，去掉凭据、非标准端口和片段。不能请求本机或私网。普通检查[不跟随跳转](paused.png)，请[改填最终地址](corrected.png)。商品页最多允许 5 次同站 HTTPS 跳转，按公共后缀和私有托管域划分站点 |
| [临时故障](retry.png) | 已保存的任务收到 408、429 或 5xx 会保留原记录，隔一个周期重试。创建时若请求失败，请在服务恢复后重新核对 |
| 暂停或看不到变化 | HTTPS 响应上限 1,000,000 字节。字段模式需要 JSON。检查格式、字段和地址。补货只读前 2,000,000 字节，依赖 JSON-LD、商品 JSON、Open Graph 或微数据。连续三次从未识别到库存时暂停。已读过库存则保留最近确切结果。更正后重新核对或恢复 |
| 投递不确定 | 暂停后先检查会话与投递记录，确认是否已收到。自动检查与手动重发会停止，防止重复 |
| 回退 | 先暂停全部网页监听，退出窗口，再启动 `"$HOME/.local/opt/hivebot-file-watch-v2/hivebot/integrations/rakazo/local-start.sh"`。旧版不了解网页触发器，不要在旧版编辑或恢复这些任务。重新运行新版并核对地址后再恢复。演示任务也可在新版直接删除 |

## 隔离演示与复现

按[隔离回放环境](../agent-cu/README.md)准备依赖，另需 Linux 的 `unshare`、`setpriv`、`ip` 和 `openssl`，且允许非特权用户命名空间。使用上面的 Node 环境。演示脚本创建临时 HOME、双 Xvfb 和没有外网路由的网络命名空间，在其回环设备上启动 HTTPS 站点。临时证书只给被测子进程信任，测试完成自动清理。不要在普通桌面浏览器输入截图中的测试地址。

```bash
set -eu
p=work/p10-product-polish
d="$p/web-watch"
app="$HOME/.local/opt/hivebot-web-watch"
host="$app/resources/app/node_modules/ds-bot/src/host"
out=$(mktemp -d)
nice -n 12 bash "$d/replay.sh" "$app" "$out/stock" stock
nice -n 12 bash "$d/replay.sh" "$app" "$out/http" http auto
nice -n 12 bash "$d/replay.sh" "$app" "$out/faults" faults
```

第一段约 1 分钟。自动选蓝色规格，模拟红色先补、蓝色再补，打开回复，重启，修改间隔，暂停并删除。第二段约 6 分钟。改未跟踪字段后再改状态，等待一次真实 5 分钟检查。第三段约 1 分钟，[模拟 503 和 302 后重新授权](faults.txt)，重启后用新地址检查。报告保存在 `"$out"`。去掉 `auto` 可手动触发检查以便快速彩排。

```bash
node --test integrations/rakazo/web-watch.test.mjs
node "$d/verify.mjs" "$host/upstream/page-kit" "$host"
# 已有上一版时追加回退验证
node "$d/verify.mjs" "$host/upstream/page-kit" "$host" "$HOME/.local/opt/hivebot-file-watch-v2/resources/app/node_modules/ds-bot/src/host"
# RAKAZO 为含固定提交的本地 Git 检出，以下原版测试需安装 Vitest
python -B "$d/reference.py" "$RAKAZO" "$host/upstream/page-kit"
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/files" file-watch dark
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/event" event-only dark
(cd "$d" && sha256sum -c SHA256SUMS)
```

## 验收记录与来源

| 范围 | 实测或边界 |
|---|---|
| 构建 | Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX、i9-14900K，DS-Bot 0.4.15，Node 24.24.0，DSH 0.3.0-rc.5，Pstack v1。[构建检查](checks.txt) · [安装指纹](runtime.txt) |
| 上游 | Rakazo ed5775f 的 [HTTPS 读取](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/routines/routine-http-watch.ts)、[商品解析](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/routines/routine-restock-page.ts)、[库存比较](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/routines/routine-restock-watch.ts)和网络限制。用原版解析测试文件及原版比较器测试组验证已安装代码，[49 项通过](upstream.txt) |
| 本地适配 | DS-Bot 提供任务表单、分段选择、主题、对话框、Bot 和聊天。Hivebot 负责[原生入口](../../../integrations/rakazo/web-watch-ui.js)、[核对与错误反馈](../../../integrations/rakazo/web-watch.mjs)、[调度和 DSH 投递](../../../integrations/rakazo/routine-events.mjs)。[构建替换](../../../integrations/rakazo/kit/web-bundle.mjs)省略上游服务端日志及远端审计库，网络校验保留 |
| 桌面 | 真实 Electron、DSH 和隔离 TLS。CuaDriver 点击，Playwright 填写和断言，模型为本机 litellm/ui-replay。[浅色自动](run.txt) · [检查前](quiet.png) · [状态变化](changed.png) · [截图时间](capture-times.txt) · [深色补货](stock.txt) · [改为 10 分钟](stock-revised.png) |
| 回归 | [宿主和回退](host.txt)用真实 SQLite 和模拟的 DNS、HTTP 响应、时钟及会话。另有空 HOME 的[文件监听](files.txt)与 [MCP 事件](event.txt)桌面回归 |
| 尚待验收 | 真实公网商家、代理配置、线上模型、Windows 桌面、跨端权限与历史、可选的无变化聊天提示、系统消息和平台审计。[命令输出与只读工具](../source-watch/README.md)见后续版本。此轮没有登录外部服务，也没有发起购买 |

[网页与补货监听草稿 PR #117](https://github.com/CrepuscularIRIS/Hivebot/pull/117) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/117/checks) · [实现 7d088aee](https://github.com/CrepuscularIRIS/Hivebot/commit/7d088aeec4d87cb07da518455b43c2be50fc0dfa)
