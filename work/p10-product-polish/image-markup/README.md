# 在聊天里看图、标注并发回修改意见

2026-12-26 · [当前计划](../comparison/PLAN.md) · [功能表](../comparison/FEATURES.md) · [接口核对](../inbox/routes.tsv)

在私聊或群聊中打开已发送的 PNG、JPEG 或 WebP，选「标注」，再用画笔、框选或标点指出要改的地方。每个标记都有编号，至少写一条说明才能发送。**发送会再次把原图、带标记的副本和说明发给当前聊天**，包括你之前选择过[后续跳过](../skip-image/README.md)的图片。发送前请检查面板下方的接收方，敏感图片请取消。

[私聊相册](gallery-private.png) · [群聊相册](gallery-team.png) · [标注示例](marks-private.png) · [群聊发送结果](sent-team.png)

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-image-markup-v3/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-image-markup-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加支持看图的模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。


## 两分钟演示

| 时间 | 操作 | 应看到的结果 |
|---|---|---|
| 0–25 秒 | 准备四张不同的非敏感图片，在私聊中一次发送。打开第三张，按右方向键 | [第三张显示 +2](four-Nova.png)，[第四张](fourth-Nova.png)能从相册打开。首尾循环，点缩略图也能跳转 |
| 25–45 秒 | 点加号，拖动画面，再点百分比 | 缩放到 150%，可以平移。点百分比回到 100%。复制、保存和关闭仍用 DS-Bot 原有入口 |
| 45–75 秒 | 点「标注」，画一条线，反向框选一块区域，放一个点。只填写第 1 和第 3 条 | 新编号自动聚焦说明框。撤销删除最后一个标记及其说明。选中图片标注区域后也能用方向键移动位置，空格或 Enter 放点 |
| 75–100 秒 | 在[深色群聊](marks-team.png)重复，确认接收方后发送 | 原图未被覆盖。一条新消息内有两张图，文字仍是第 1 和第 3 条。未填说明的第 2 个标记留在图里 |
| 100–120 秒 | 重新打开标注副本，再按 Esc 退出。再次打开编辑器试用取消 | [副本可以直接查看](restart-Nova.png)。取消或编辑时按 Esc 会丢弃未发送的标注并返回当前图片 |

单张最多 20 个标记，每条说明最多 500 个字符。GIF 不显示标注入口，动画图片不能生成副本。只读会话不能提交。相册只遍历当前已载入的聊天图片，按首次出现的顺序去重。

## 实测与异常恢复

- **同一组图片对比**　[#120 原预览](before-private.png)与[旧版记录](baseline.txt)没有相册切换和标注按钮。新版使用[包含回退的桌面回放](run.txt)，核对左右循环、修饰键不误切、拖动、缩放、撤销、键盘放点和重启。缩略图切换时节点保持不变，位移和透明度过渡为 300 ms，开启减少动态效果后为 0 ms。[四图回放](stack.txt)还验证了上限、取消和重启。
- **模型实收**　私聊与群聊均用临时本地模型。图像字段按请求中 image_url.url 计算 SHA-256 前 12 位，前两张为蓝图 `82a4022afd20` 和黄图 `03fed99f0ac2`。本次新消息是同一个蓝图和一张不同的 640×400 PNG。群聊说明中的 @ 后插入零宽空格，避免将说明识别为提及。重启后相册只列三张不同图片。日志不存密钥、图片正文或完整请求。
- **发送后没收到回执**　[错误提示](retry-team.png)保留标记和说明。先检查聊天，未确认时用原内容重试。测试在主机接受请求后断开响应，[两次发送](retry.txt)沿用相同请求编号与临时附件，只出现一条标注消息。改动说明或标记会创建新的发送请求。
- **原图加载失败**　[重新加载图片](load-error.png)后再试。回放模拟图片找不到的响应，恢复后读取原图，期间不发起模型请求。永久丢失的文件不能靠重试重建。
- **兼容性**　[#120 可以查看新版标注图](old-Launch.png)。[回退再升级](run.txt)在临时账户读两类聊天，核对消息数量、预览和模型请求。[上一轮跳过图片回归](skip.txt)独立核对原图可见、追问过滤、重启和重新上传。
- **渲染与边界**　[原版 7 项绘制用例](upstream.txt)覆盖 EXIF 转正、编号遮挡、像素、尺寸限制、动画及损坏输入。[坐标、并发和已安装渲染器](renderer.txt)核对反向框选、范围、排队取消、PNG 像素与原图一致性。[构建及其他回归](checks.txt) · [安装文件指纹](runtime.txt)。

## 自动复测

从仓库根目录执行，先按[隔离说明](../quiet-replay/README.md)和[桌面测试依赖](../agent-cu/README.md)准备 Python Playwright 及 Linux 图形依赖。旧包请从 [#120 的代码](https://github.com/CrepuscularIRIS/Hivebot/tree/0624d6968f610ec5c8d5e4d5ba0948d2c2360948)独立构建。使用前面的 Node 24 环境。RAKAZO 指向固定提交的 Git 检出，原版测试只读取该提交。

```bash
set -eu
p=work/p10-product-polish
d="$p/image-markup"
app="$HOME/.local/opt/hivebot-image-markup-v3"
old="$HOME/.local/opt/hivebot-skip-image-v3"
host="$app/resources/app/node_modules/ds-bot/src/host"
out=$(mktemp -d)
bash "$p/quiet-replay/test.sh"
nice -n 15 bash "$p/inbox/replay.sh" "$old" "$out/before" image-markup baseline
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/normal" image-markup
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/stack" image-markup stack
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/retry" image-markup lost
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/rollback" image-markup rollback "$old"
nice -n 15 bash "$p/inbox/replay.sh" "$app" "$out/skip" skip-image
node --test integrations/rakazo/image-markup.test.mjs
node "$d/verify.mjs" "$host/upstream/page-kit" "$host"
python -B "$d/reference.py" "$RAKAZO" "$app"
(cd "$app" && sha256sum -c "$OLDPWD/$d/runtime.txt")
(cd "$d" && sha256sum -c SHA256SUMS)
```

## 来源与未验范围

- **Rakazo**　固定 ed5775f，按[相册](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/image-gallery.tsx)及[编辑器](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/chat/image-markup.tsx)适配。直接构建[标记规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/artifacts/image-markup.ts)、[编辑状态与重试](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/chat-ui/src/use-image-markup.ts)、[绘制器](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/media/image-markup.ts)和[并发控制](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/content/artifact-markup.ts)。
- **DS-Bot 0.4.15**　原生聊天、图片读取、预览、保存、弹窗、按键、附件暂存与消息投递。使用安装树内 sharp 0.35.5，Rakazo 声明 0.35.6。**Hivebot** 连接两套聊天渲染、图片切换、缩放、控件、标注输入、主机受众校验及暂存清理。保留 Pstack v1 和 DSH 0.3.0-rc.5。
- **证据范围**　Ubuntu 24.04.5 x64、Z790 EAGLE AX、i9-14900K、本地 litellm/ui-replay。CuaDriver 在临时虚拟桌面点击，Playwright 负责定位、绘制、键盘、故障注入和断言。Bot、群和演示数据由脚本创建。未运行 Rakazo 账号服务，也未用外部模型。群聊以同一会话内的新消息发送，尚未实现按原消息绑定回复并定向路由到制图 Bot。完整产物库、跨设备同步、历史分段、所有文件类型及 Windows 桌面未验收。

## 回退

退出新版，保留安装与账户数据，启动 #120 的 `hivebot/integrations/rakazo/local-start.sh`。两个 0.3 版默认共用 `$HOME/.local/share/hivebot-local-03`。旧版可读普通 PNG 标注副本，无法继续编辑尚未发送的标记。建议先用独立测试账户复现。继续回退到 #119 或更早版本会失去图片跳过功能，请遵守[旧版安全回退步骤](../skip-image/README.md#回退)。

[相册和标注草稿 PR #121](https://github.com/CrepuscularIRIS/Hivebot/pull/121) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/121/checks) · [实现 f3a01cdd](https://github.com/CrepuscularIRIS/Hivebot/commit/f3a01cdd2aa42a86ff533270edf63b5dd331bab3)
