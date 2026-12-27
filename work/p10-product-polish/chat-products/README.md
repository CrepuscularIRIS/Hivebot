# 从聊天比较商品并准备购买草稿

2026-12-26 · [基线与计划](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [上一版 #124](../chat-charts/README.md) · [自动检查](checks.txt)

私聊或群聊中可以查看机器人整理的商品，按需要显示图片，比较价格和评价，再把选中的商品交给机器人。**结算只生成一份可编辑的草稿。** 机器人给出的价格、库存、评分和订单地址需要自行核实。示例使用虚构商品、保留域名和程序绘制的图片。

| 私聊 | 群聊 |
|---|---|
| ![点击后加载示例图](photos.png) | ![购物车](dark-cart.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-chat-products-v3/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-chat-products-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 两分钟演示

1. 0–30 秒，打开本地聊天，发送下面的示例请求。等回复结束。若只看到代码，请确认使用本轮桌面版，消息已展开，且机器人返回的是首行标记为 `products` 的 Markdown 代码块。
2. 30–60 秒，核对标题、规格、价格和评分。点商品标题，会先显示完整的外部地址。点「取消」。示例没有真实商家图片。用真实商品时，确认愿意向图片服务器发出请求后再点「显示图片」。
3. 60–90 秒，把两件商品加入购物车。点击聊天顶部的购物车，先移除一件，再加回来。切到另一个聊天，确认购物车独立。
4. 90–120 秒，回原聊天，在输入框先写「预算 200 美元以内」。如在群里，请同时 @ 一位机器人。点「结算」，确认原草稿和两件商品都在，消息没有自动发送。清空草稿即可结束演示。

> 请用 show_products 整理两件示例商品，返回工具给出的完整 Markdown，别再套一层代码块。台灯 Orbit，规格 Sand，价格 $68，商家 Studio，链接 https://store.example.com/lamp ，评分 4.8，126 条评价。耳机 Echo，价格 $119，商家 Sound Lab，链接 https://audio.example.com/echo ，评分 4.6，1 条评价。两件的 images 都是空数组。不要访问商家或下单。

计时是建议安排。真实模型的工具选择和输出可能不同。按下方命令可不使用任何密钥重放固定示例。

## 看到什么就算通过

| 操作 | 可复核的结果 |
|---|---|
| 同一条回复打开 #124 再打开本版 | [旧版显示原始文本](before.png) · [新版卡片](products.png) · [回到旧版](rollback.png)。测试采用同一临时 HOME，旧版能读商品消息，回到新版购物车仍在。[旧版日志](before.txt) |
| 图片与链接 | [打开地址前先确认](confirm.png)。点取消无跳转。显示图片前没有请求，重复图片只显示一次，切换到第二张会请求对应图片。[图片失败后的重试](photo-retry.png) |
| 私聊 | [单件购买](buy.png)保留已有文字。[选两件](cart.png) → [移除一件](removed.png) → 清空后重启。另一组测试验证重启后恢复两件，结算写入[草稿](checkout.png)，没有调用模型。[私聊日志](desktop.txt) · [编辑日志](edit.txt) |
| 深色群聊 | [显示图片](dark-photos.png) → [缺少收件人提示](recipient.png) → 在输入框指定 @Nova → [商品和确认要求写入原草稿](dark-checkout.png)。购物车切换聊天后互不影响。[群聊日志](group.txt) |
| 缺货、酒店、订单 | [到货提醒](restock.png)填入移除片段的地址，没有创建后台监听。[酒店](booking.png)提示核实入住信息和收费，不能加入购物车。[订单](order.png)仅查看链接，不能再次购买。[分类日志](extras.txt) |
| 边界与恢复 | [自动检查](checks.txt)包含私有地址、超限图片、失效消息、重复加入、过期、50 件上限、旧选择无法误删重新加入的条目、待答问题和中文草稿。 |

[群聊图表回归](charts.txt)复验 #124 的悬停、展开、源码与重启。[安装文件校验](runtime.txt)记录本轮 Linux 构建的主程序模块和资源摘要。

## 来源与边界

- 复用 DS-Bot 的本地会话、消息可见性、工具权限、弹窗、输入框和外部链接入口。Hivebot 负责接入、查看原始数据、图片授权和读取、购物车存储与草稿交接。只在当前本地桌面可用。不会把图片 URL 直接插进聊天的外部图片标签。
- Rakazo 的[卡片定义](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/src/thread/product-cards.contract)、[商品规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/product-card.ts)、[购买提示](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/i18n/src/products/product-buy.prompt.ts)、[服务端购物车](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/threads/thread-cart.ts)和[两家店的验收场景](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/chat/cart.spec.ts)为对照。图像、按钮与购物车使用 DS-Bot 主题。本轮未分发基座。
- 每个代码块 1–10 件，每件至多 5 张图。购物车最多 50 件，保留 14 天，到期后访问时清理。购物车只记录会话、消息、商品位置、摘要、时间和条目标识。商品原文保留在聊天中。结算前重读可见消息，失效条目不再使用。结算成功追加草稿后只移除本次选择，删除草稿不会自动还原购物车。
- 照片限 HTTPS 443、单张 3 MiB，限 PNG、JPEG、WebP、GIF 或 AVIF。图片服务仍可得知请求来自你的网络。测试用隔离 Xvfb、临时 HOME、无音频与登录总线。Computer Use 点击，Playwright 输入、断言和截取界面。实际 DSH 连接本机模拟模型。照片界面使用拦截返回的 PNG，另以模拟 DNS 和 GET 测试真实上游读取器。
- 初版界面模拟图通过，但读取器的限长函数错误地从 http-response 导出。[错误与最终构建](build.txt)保留证据，现已改用 response-bytes。购物车弹窗补齐左右间距，同会话的卡片共享一次购物车查询。
- 与上游仍有差异。模型需原样回传商品 Markdown，工具不会直接发布消息。当前只支持可定位到当前会话原始回复的商品。已验证链接取消，未打开真实站点。跨端购物车同步、服务端身份和并发、真实商家图片、生产网关、Windows 安装与独立交叉验收待测。未发生真实购买、付款、预订或补货订阅。

## 回退与自动复测

退出本版后启动 `"$HOME/.local/opt/hivebot-chat-charts-v2/hivebot/integrations/rakazo/local-start.sh"`。不要同时打开两版。旧版忽略新增的本地购物车表，商品仍可作为普通消息阅读。需要移除条目时，先在新版购物车里点「清空购物车」。请勿删除共享的页面数据库。

以下命令需要已配置的 [Computer Use 隔离环境](../quiet-replay/README.md)及两份独立安装。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-chat-products-v3"
old="$HOME/.local/opt/hivebot-chat-charts-v2"
assets="$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
node --test integrations/rakazo/chat-products.test.mjs
node "$p/chat-products/verify.mjs" "$assets"
bash "$p/inbox/replay.sh" "$old" "$out/before" chat-products baseline
bash "$p/inbox/replay.sh" "$app" "$out/desktop" chat-products rollback "$old"
for case in group edit extras; do
  bash "$p/inbox/replay.sh" "$app" "$out/$case" chat-products "$case"
done
(cd "$p/chat-products" && sha256sum -c SHA256SUMS)
```

[商品与购物车草稿 PR #125](https://github.com/CrepuscularIRIS/Hivebot/pull/125) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/125/checks) · [实现 d2af84b5](https://github.com/CrepuscularIRIS/Hivebot/commit/d2af84b5d2d8ae437638a2478ce2e58946d1e5d3)
