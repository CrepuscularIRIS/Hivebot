# 手机连接 DS-Bot 团队

Linux 试用版 `hivebot-phone-pairing-v3` · [固定基线](../comparison/PLAN.md) · [10 组上游行为](behavior.tsv) · [当前总表](../comparison/FEATURES.md)

**已测范围**　在 Linux 隔离桌面中，从屏幕实际读取二维码，用 DS-Bot 通信库作为手机端连接本机、模拟局域网和带证书校验的本地 HTTPS 代理。记录中没有实拍手机。真实 Wi-Fi、外网、手机系统登录确认和 Windows 桌面仍待交叉验收。

## 给演示者的两分钟流程

先安装下方桌面版。在另一台设备上自行获取与基座兼容的 [DS-Bot 手机端](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)。用不含私人数据的测试团队和可信网络。只有拿到对应设备的人才能签署真机验收。演示中不要将配对二维码或链接投屏、录制或贴入群聊。

| 时间 | 桌面操作 | 核对 |
|---|---|---|
| 0–30 秒 | 设置 → 连接 → 手机 → 直连。从「连接地址」选「同一网络」对应的电脑私网地址。 | [初始界面](zh-direct.png)默认关闭。选「仅此电脑」只能本机测试。没有私网地址时检查网络，重新打开应用再选。 |
| 30–60 秒 | 选「开启并配对」，用手机端扫码，核对目标电脑并按手机端提示操作。也可以复制配对链接交给自己的手机。 | [示例码已遮挡](code.png)。新设备须在五分钟内使用，取消、首次使用或[过期](expired.png)后请重新生成。持有有效链接的人可以获得团队访问权，请自行清理共享剪贴板。 |
| 60–90 秒 | 在手机端核对团队。桌面查看「已配对设备」和连接标记。 | [中文深色](zh-paired.png)和[多设备](two.png)。在某一行点「删除」会断开这一台，其他配对保留。 |
| 90–120 秒 | 关闭「手机访问」，先点「取消」，确认仍能使用。再次关闭并确认移除全部。 | [确认影响](zh-confirm.png)后，所有手机和配对浏览器都要重新配对。[关闭状态](zh-off.png)及[重启](restart.png)。 |

**远程使用**　选择 [HTTPS 地址](https.png)，填写自己控制的 HTTPS 源地址，例如 `https://desk.example.com`。需事先将该站点的 `/v1/link` 代理到电脑回环地址 `127.0.0.1:8789`，允许 WebSocket 升级，并使用手机信任的证书。保留路径。不要代理团队网页或打开外部 API。没有现成代理时使用同网模式。填入 HTTP、路径、用户名或查询参数会出现[错误提示](bad-https.png)，更正后再开启。

**连接不上时**　同网模式仅在选中的私网 IPv4 监听 TCP 8789。核对手机与电脑是否同网，网络是否隔离客户端，以及该端口是否已经被占用。HTTPS 模式仅在回环地址监听。桌面「就绪」仅表明本地监听成功，远端可达性请用手机确认。若撤销时磁盘写入失败，本次连接会被断开，保留待重试的设备行。先解决磁盘空间或写权限，再点「删除」，确认列表已清空后再退出。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-phone-pairing-v3/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-phone-pairing-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

**回退**　先关闭手机访问并确认移除全部设备。如果已退出过，应用重开后直连默认关闭，但已配对设备仍可能保留。可逐行删除并确认列表清空，再退出应用。运行[上一版 #155](../local-server/README.md)的 `"$HOME/.local/opt/hivebot-local-server-v2/hivebot/integrations/rakazo/local-start.sh"`。[回退实测](rollback.png)打开同一临时团队，手机访问保持关闭。独立安装目录可并存，避免两版同时打开一个团队。回退不会恢复已经撤销的设备。

## 行为、来源和未验收项

- [Rakazo 桌面设置](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/components/computers/PhonePairingSettings.tsx#L67-L340)提供同网、HTTPS、复制链接与撤销设计。[移动端](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/mobile/app/pair.tsx#L83-L224)还包含账号登录、目标确认和失败返回。Rakazo 走认证 HTTP 接口。此轮按[10 组行为](behavior.tsv)追踪，不计入 550 条公开 RPC。`devices.phone/grant/claim/result` 是后续的设备任务协议。
- [DS-Bot 原生页面](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/client/phone-page.js)提供连接方式、设备行、二维码和删除。沿用 DS-Bot 的 DirectHostLink、一次性码、[手机输入解析](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/mobile/src/team/pair-input.ts)和设备身份。Hivebot 增加直连地址选择、HTTPS 校验、手机链接复制、过期提示、确认撤销全部和写入失败重试提示。直连用 `dsbot://pair`，不能直接在 Rakazo 客户端登录。
- 直连只选择本机现有 IPv4 私网接口，HTTPS 模式只监听回环。首次打开默认不联网。直连仅本次运行有效，重启不会自动开放端口。关闭开关前会核对设备列表，列表有变化时请重新确认。个人密钥、工作区地址列表和配对材料不写入本轮测试报告。
- [上版画面](before.png)与[本版画面](direct.png)来自两次真实桌面回放。上游 Rakazo 的参照来自固定源码。尚无实体手机确认、真实跨机重连、公网证书、平台账户或独立验收方签字。请勿将协议测试计为这些项目通过。

## 工程复测

需要[桌面依赖](../agent-cu/README.md)和[隔离运行器](../quiet-replay/README.md)。在仓库根目录使用 Node 24 和已具备 Playwright、Pillow、psutil 的 Python 环境。`base` 指向固定的 DS-Bot 源码检出。脚本使用临时 HOME 和两个 Xvfb，屏幕二维码在内存解码，证据截图在捕获时遮挡二维码。模型使用回环测试服务。局域网和代理回放还要求 Linux 提供非特权用户命名空间、iproute2、util-linux、OpenSSL 和 dummy 网卡。脚本仅在新网络命名空间创建虚拟网卡，无外网路由，不改工作网络。

```bash
set -eu
app="$HOME/.local/opt/hivebot-phone-pairing-v3"
old="$HOME/.local/opt/hivebot-local-server-v2"
base="$scratch/base"
p=work/p10-product-polish
out=$(mktemp -d)
python -m pip install --target "$out/qr" --no-deps zxing-cpp==2.3.0
node "$p/phone-pairing/verify.mjs"
node "$p/phone-pairing/verify.mjs" "$app" "$base"
python -X utf8 -B "$p/phone-pairing/host_test.py" "$base"
bash "$p/inbox/replay.sh" "$old" "$out/before" phone-pairing before "$out/qr"
bash "$p/inbox/replay.sh" "$app" "$out/main" phone-pairing main "$out/qr" "$old"
for mode in zh expiry; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" phone-pairing "$mode" "$out/qr"
done
for mode in lan https; do
  bash "$p/phone-pairing/lab.sh" "$app" "$out/$mode" "$mode" "$out/qr"
done
(cd "$p/phone-pairing" && sha256sum -c SHA256SUMS)
```

`host_test.py` 取固定提交中手机连接所需的文件，在临时目录应用同一套修改，并用真实回环连接检查访问限制、单次配对和撤销。该项运行于 Ubuntu 和 Windows CI。`expiry` 等完整五分钟。`peer.mjs` 每次配对和重新连接都会读团队状态，核对手机端不能管理配对和外部 API，检查远程状态未携带配对数据和直连地址列表。`verify.mjs` 另测首次身份写入失败、撤销写入失败后重试、混合设备列表及手机端解析。`https` 使用临时测试证书，信任范围仅限测试客户端进程。

上一个候选版本的[过期回放](expiry-v2.txt)单独保留。该版改正 HTTPS 输入后仍显示旧错误。最终版已补测错误随编辑清除，主表证据采用最终版。已查看[模拟同网连接](lan-paired.png)及[上一版回退](rollback.png)。

[上一版](before.txt) · [多设备、重连、撤销和回退](main.txt) · [中文](zh.txt) · [五分钟实测](expiry.txt) · [隔离同网](lan.txt) · [本地 HTTPS](https.txt) · [构建](build.txt) · [Pstack](bindings.txt) · [运行时](runtime.txt) · [回归](checks.txt) · [校验清单](SHA256SUMS)

[手机配对草稿 PR #156](https://github.com/CrepuscularIRIS/Hivebot/pull/156) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/156/checks) · [实现 f4e64596](https://github.com/CrepuscularIRIS/Hivebot/commit/f4e645966f1450dc9fa034749e88702bdd132a00)
