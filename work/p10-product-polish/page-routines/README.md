# 在私聊动态页面上运行任务

2026-12-26 · Linux x64 试用 · [版本基线](../PLAN.md) · [页面接口](../reply-pages/routes.tsv) · [任务接口](../routines/routes.tsv)

在某个 Bot 的动态页面里添加任务按钮，读者就能在查看报告时让同一个 Bot 执行已保存的任务。**每次执行都需在 DS-Bot 桌面确认，可能产生模型费用。** 回复留在原会话。页面只能指定任务编号，无法替换接收方或提示词。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-page-routines-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-page-routines-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 三分钟试用

使用接收方自己的模型设置。以下以名为 Nova 的测试 Bot 为例，所有操作在它的私聊和桌面内完成。

| 时间 | 操作 | 预期 |
|---|---|---|
| 0:00–0:40 | 在[定时任务](../routines/README.md)创建每日任务 Prepare summary，接收方选 Nova，时间选未来，要求「只回复 HIVE PLAN COMPLETE」 | 任务处于活动状态。不要使用脚本或群聊任务 |
| 0:40–1:15 | 在 Nova 私聊里发送下方示例要求，打开回复中的页面卡片 | 页面出现一行说明。必须通过会话内的 `save_page` 创建，独立页面没有所属 Bot |
| 1:15–1:45 | 点「编辑」，在[添加任务按钮](dark-picker.png)里选 Prepare summary，保存 | [页面出现按钮](page.png)，目前没有执行任务。选择器只在含一个 `</Page>` 的页面源码中显示，需要至少一条本会话可用任务 |
| 1:45–2:15 | 点击页面按钮，在[桌面确认区](confirm.png)核实 Bot、当前任务名和指令。先取消，再点击和确认 | 取消无投递。确认后显示[已投递](delivered.png)，即使按钮仍显示旧名称，也应以确认区的实时信息为准 |
| 2:15–3:00 | 点「打开会话」，核对[真实会话位置](reply.png)和[投递记录](../routine-runs/README.md)，暂停演示任务 | 预期仅一次投递，原计划时间不变。使用真实模型时回复和等待时长会变化 |

```text
请用 save_page 在当前私聊创建一个名为 Weekly handover 的动态页面。使用以下完整源码，并在回复中给出页面卡片。
export default function App(){return <Page title="Weekly handover"><Text>Prepare a short status report.</Text></Page>}
```

## 故障与回退

- **页面或任务变化**　[旧确认被拒绝](changed.png)。返回页面后查看最新版本，重新确认。若已暂停、移除或变更所属会话，先在定时任务中核对。确认有效期五分钟，重启后未使用的确认失效。
- **连接丢失或回执不可读**　留在当前确认区，点一次「重试」。[断线](lost.png)和[损坏的回执](retry.png)都使用原有请求编号。关闭后不要盲目再次点击，先查看投递记录。若在调度和本机回执持久化之间退出，旧编号会保留为待核，不能据此推断任务未发生。
- **回退**　暂停不希望继续的计划，退出新版，运行 `"$HOME/.local/opt/hivebot-routine-runs-v2/hivebot/integrations/rakazo/local-start.sh"`。旧版能打开、编辑页面，运行按钮禁用。请勿同时启动两个版本。页面删除时本机操作记录随之删除，原任务、模型费用和会话消息保留。

## 实测和边界

| 核对项 | 证据 |
|---|---|
| Rakazo 原版交互约定 | 在独立 Chromium 中执行 ed5775f 的[原始确认逻辑](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/chat-ui/src/page-routine-action.ts)与错误分类，用测试控件和模拟传输验证取消、切换页面、两次错误重试复用同一请求。[记录](reference.txt) |
| DS-Bot 实走 | Linux Electron、真实 DSH、双层沙箱、CuaDriver 点击及 Playwright 断言。模型为本机 litellm/ui-replay。先经工具创建和编辑页面，再加入任务、取消、改名、确认、断开回执并重试。[浅色损坏 JSON](run.txt) · [深色断线](dark.txt) · [重启](restart.png) |
| 额外验证 | [主机与 SQLite](host.txt)用实际两版宿主、真实编译器和记录调用次数的调度替身，验证旧版本、群聊、无绑定页面、任意参数、并发、权限、重启与回退。[群聊问答回归](group.txt) · [构建及通用回归](checks.txt) |
| 基线 | Ubuntu 24.04.5 x64，Gigabyte Z790 EAGLE AX，i9-14900K。DS-Bot 0.4.15，DSH 0.3.0-rc.5，Pstack v1，Node 24.24.0。所有桌面测试使用临时 HOME、隔离 Xvfb，不接入登录会话音频、输入和辅助总线。[当前指纹](runtime.txt) · [加入原生网络错误分类前的构建](before-runtime.txt)与[普通成功流程](before.txt) |

**归属**　Rakazo 提供 [RunRoutineButton](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/page-kit/src/kit/controls.tsx#L135-L146)、查看器、请求校验和[授权逻辑参考](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/content/page-routine-action.ts)。DS-Bot 提供主界面、选择器、会话、错误分类和审批，DSH 负责调度。Hivebot 接入页面编辑、授权核对、原生确认区和本机重试记录。

**尚未覆盖**　多用户与跨设备授权、技能展开后的指令校验、DSH 接收请求同时发生配置修改的竞态、配对电脑任务和 Windows 桌面实测。本机数据库与 DSH 不共享事务。隔离回放不能代替真实模型、陌生用户限时安装和交叉签字。

## 复现

在仓库根目录准备[回放依赖](../agent-cu/README.md)、[上一版](../routine-runs/README.md)，并将 `RAKAZO` 指向干净的 ed5775f 检出。沿用安装时的 Node 环境。

```bash
set -eu
p=work/p10-product-polish
d="$p/page-routines"
app="$HOME/.local/opt/hivebot-page-routines-v2"
old="$HOME/.local/opt/hivebot-routine-runs-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
assets="$host/upstream/page-kit"
out=$(mktemp -d)
mkdir "$out/deps"
cp integrations/rakazo/kit/package*.json "$out/deps/"
npm ci --prefix "$out/deps" --ignore-scripts --no-fund --no-audit
chrome=$(find "$HOME/.cache/ms-playwright" -name chrome-headless-shell -type f | head -1)
nice -n 12 bash "$p/quiet-replay/run.sh" python -B "$d/reference.py" "$RAKAZO" "$out/deps" "$chrome"
node "$d/verify.mjs" "$assets" "$host" "$old/resources/app/node_modules/ds-bot/src/host"
node "$p/page-kit/verify.mjs" "$assets"
node "$p/routine-runs/verify.mjs" "$assets" "$host"
node --test integrations/rakazo/page-routines.test.mjs
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/light" page-routines damaged
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/dark" page-routines dark lost
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/group" kit group
(cd "$d" && sha256sum -c SHA256SUMS)
```

[页面运行任务草稿 PR #112](https://github.com/CrepuscularIRIS/Hivebot/pull/112) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/112/checks) · [实现 57bc2d20](https://github.com/CrepuscularIRIS/Hivebot/commit/57bc2d203ad5c80d6ae8c09eaeded891434df7f4)
