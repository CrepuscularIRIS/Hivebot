# 从聊天保存交付物并恢复旧版

2026-12-26 · Linux x64 试用版 hivebot-artifacts-v2 · [基线和计划](../comparison/PLAN.md) · [9 个接口与差距](routes.tsv) · [全量清单](../comparison/FEATURES.md)

## 两分钟演示

准备一个空白工作目录，用自己的模型账号进入私聊。现场模型生成时间另计。想复现固定内容可运行下方隔离回放。

1. **0:00–0:30**　请 Bot 在工作目录创建 `release.md`，写入「第一版，检查安装」，用 `present` 工具交付。普通文字链接没有文件版本入口。在[交付卡片](delivery.png)点预览旁的归档图标「文件版本 → 保存当前文件」。
2. **0:30–1:00**　让 Bot 把同一个文件更新为「第二版，检查重启」。再点一次「保存当前文件」。在版本菜单选 v1，点「与最新版本对比」，[并排查看](compare.png)两个版本。
3. **1:00–1:30**　点「恢复副本 → 恢复」。确认[新版本 v3](restored.png)内容与 v1 相同。v2 仍可选，工作目录仍是第二版。用「下载」把选中的版本另存到空目录。
4. **1:30–2:00**　打开「动态 → 已存文件」，按成员、类型、日期筛选或搜索文件名和说明。切换「列表」，重启后检查视图与副本。清理演示数据时只勾选这次保存的文件，先看[删除提示](confirm.png)。永久删除会移除所选文件的全部本地版本，保留聊天与源文件。

**保存时机**　DS-Bot 会按交付记录重新读取磁盘文件。首次点击保存时如果文件已更新，保存的是此刻的内容。每次改写前请先存一版。副本留在本机，聊天删除后也可能留存。敏感文件请勿保存。单文件上限 2 MiB，总计 64 MiB、500 个版本，每次最多批量删除 100 组。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-artifacts-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-artifacts-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退时退出试用版，用[上一版 #143](../tickets/README.md)的 `"$HOME/.local/opt/hivebot-tickets-v4/hivebot/integrations/rakazo/local-start.sh"` 重新打开同一配置。旧版没有版本库入口。副本独立存放在 DS-Bot 数据目录的 `hive-artifacts.sqlite`，不会写进群任务或聊天正文。若要清理，请在删除成员或会话前先从本版移除对应文件。已失去会话归属的副本可能隐藏并继续占用容量。回退本身不会清空版本库。

本机采用 `rsync -rlpc --link-dest` 复用 #143 字节、权限相同的文件，主进程、界面和启动脚本另行复制。安装目录逐文件复核无差异，361 个独立普通文件共 16,271,965 字节。请勿原地改写共享文件。新机器按上述流程构建独立目录。

## 依据、实现与缺口

- [Rakazo 公开契约](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/artifacts/artifacts-rpc.ts#L89-L148)有 9 个操作。[Exact 测试](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/tests/artifacts.test.contract)涵盖文件列表、版本、删除与媒体导航。构建时从[原版文件工具](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/attachments.ts#L425-L502)提取类型、Unicode 搜索与本地日历筛选。本轮对照固定源码和测试定义，未运行上游在线账号。
- [DS-Bot 原有文件读取](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/host/mobile.js)负责会话归属、私有路径拒绝和分块版本校验。Hivebot 只传会话、事件和文件序号，保留原预览、打开、定位与下载动作。复用 DS-Bot 的对话框、选择菜单和分段控件。[桌面适配](../../../integrations/rakazo/artifacts.py)拒绝远程和页面调用。
- [本机版本库](../../../integrations/rakazo/artifact-store.mjs)按同一会话和文件名归组，因此不同目录的同名文件也可能在同一组。相同交付项重复保存相同最新内容会复用版本。文件读取期间版本改变、归档、写锁丢失、旧版操作碰到新提交时拒绝。批量删除在同一事务内执行。出错时保留已打开的版本，检查源文件、权限和容量后刷新。错误提示还没有区分各个原因。
- [界面](../../../integrations/rakazo/artifacts.js)支持文本源码、常见图片、MP4 控件，其他文件可下载。未验 MP4 播放、触屏滑动、实时跨设备刷新、群聊各入口、账号权限、云端版本族与用户上传。尚未对接上游服务进行双端验收。Windows 桌面、真实模型和独立交叉验收待做。

## 复现与验收

按[隔离说明](../quiet-replay/README.md)和[回放环境](../agent-cu/README.md)准备依赖。在临时 HOME 与双层 Xvfb 里运行，隔离登录总线和音频。使用 DS-Bot 的 Computer Use 驱动点击，Playwright 负责输入、窗口尺寸和断言。DSH 实际调用 `present`，回环模型按固定脚本返回工具指令。若没有[上一版源代码](https://github.com/CrepuscularIRIS/Hivebot/tree/06b7fbe6ef69d8da6814fedcddd243a5d11ca80a)构建的桌面，可省略 main 命令末尾的 `"$old"`，此时不验证回退。

```bash
set -eu
app="$HOME/.local/opt/hivebot-artifacts-v2"
old="$HOME/.local/opt/hivebot-tickets-v4"
host="$app/resources/app/node_modules/ds-bot/src/host"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/artifacts/verify.mjs" "$host/upstream/page-kit" "$host"
bash "$p/inbox/replay.sh" "$app" "$out/main" artifacts main "$old"
for mode in media zh; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" artifacts "$mode"
done
python -B "$p/comparison/verify.py"
(cd "$p/artifacts" && sha256sum -c SHA256SUMS)
```

| Linux 复核项 | 观察结果 | 证据 |
|---|---|---|
| 保存与恢复 | v1、v2 并排，恢复生成 v3。下载的 release.md 与 v1 逐字节相同，原件保持 v2 | [回放](main.txt) · [对比](compare.png) |
| 失败与恢复 | 移走源文件后保存失败，v3 仍可读。放回原件后刷新，无新增版本 | [提示](unavailable.png) |
| 查找与删除 | 按说明查找，筛选成员和今天，重启保留列表。取消批删后文件仍在，确认后只删除副本 | [网格](grid.png) · [重启](restart.png) · [删除后](removed.png) · [旧版重开](rollback.png) |
| 中文与窄窗 | 中文深色桌面保存和恢复，390 px 宽度、减弱动效下检查网格和列表 | [回放](zh.txt) · [网格](narrow.png) · [列表](narrow-list.png) |
| 图片 | 两张图片之间插入文本，图库前后翻页跳过文本。单删后重启不再显示已删邻图 | [回放](media.txt) · [交付](pictures.png) · [翻页](gallery.png) · [重启](remaining.png) |

[构建](build.txt)通过 728 项，跳过 1 项 Windows 专用探针，空 HOME 启动和重启通过。[Pstack 与 #143 对比](bindings.txt) · [回归](checks.txt) · [运行文件](runtime.txt) · [校验和](SHA256SUMS)。

[安装版入口复验](guards.txt)使用内存会话替身，分别调用手机、页面和非桌面通道的五个操作，检查只读保存拒绝。首次下载测试同时匹配到聊天和保存窗口的按钮，回放脚本现限定原生下载窗口的按钮，并核对下载后的文件名与字节。

[文件版本库草稿 PR #144](https://github.com/CrepuscularIRIS/Hivebot/pull/144) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/144/checks) · [实现 67f9f067](https://github.com/CrepuscularIRIS/Hivebot/commit/67f9f067073fa87e356573c9c5630f0d5e68eec8)
