# 在 DS-Bot 的聊天框里提及定时任务

2026-12-26 · Linux x64 试用 · [基线与整体进度](../PLAN.md) · [任务接口](../routines/routes.tsv) · [全部上游接口](../rakazo/rpc.tsv)

在聊天输入框输入 `@` 和任务名称前几个字，从「定时任务」区选中一个或多个任务。先核对接收方和指令，再决定是否运行。**确认会立即执行一次，使用接收方自己配置的模型，可能产生费用。** 下次计划时间不变。任务结果回到各自的 Bot，另外输入的文字留在当前聊天。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-routine-mentions/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-routine-mentions"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

## 两分钟演示

演示前先用自己的模型完成首次配置。准备两个测试 Bot，分别命名为 Lead 和 Nova。在「电脑 → [定时任务](../routines/README.md)」为每个 Bot 创建一个名为 `Weekly summary` 的每日任务。选未来时间，内容填「用一句话概括本周进展」。两个任务都保持启用。回放中使用英文测试指令和本地模拟回答。

| 时间 | 操作 | 应看到的结果 |
|---|---|---|
| 0:00–0:20 | 在 Lead 聊天框输入 `@wee` | [原生菜单](choices.png)列出同名任务，副标题显示 Bot 和下次运行的本地时间。可用方向键和 Tab 选择 |
| 0:20–0:45 | 选 Nova，接着输入 `@wee` 选 Lead，按发送 | [两个标签](chips.png)各出现一次。[确认弹窗](batch.png)显示每项的 Bot、名称和脱敏指令。此时尚未执行 |
| 0:45–1:10 | 点「取消」。点标签的 × 移除 Lead，也可在空输入框按退格键移除最后一项。输入「保留这句备注」，再按发送 | [核对本次执行](review.png)，确认仅列出 Nova。取消不会触发模型 |
| 1:10–1:45 | 点「运行任务并发送消息」，查看 Lead，然后打开 Nova | [Lead 只有备注](accepted.png)，[Nova 得到任务结果](result.png)。投递提示表示调度已接收，生成结果可能需要等待 |
| 1:45–2:00 | 打开[投递记录](../routine-runs/README.md)核对数量，暂停或删除演示任务 | 本次只给 Nova 新增一条投递记录，Lead 的计划未触发 |

单独演示另一条路径时，选择两项且不写正文，核对后点「运行任务」。[深色实测](dark.png)中两项各投递一次，没有空白用户消息。普通粘贴或键入任务名不会自动执行。只信任你自己核对过的任务内容。

## 出错时怎么办

- **没找到任务**　检查当前是本机桌面、对应 Bot 的私聊和定时任务均可用。输入任务名前缀，区分 Bot 和时间。已选项目不会重复显示。在中文里紧接上文输入 `请@` 时，菜单保留原有成员匹配。另起一段或在空格后输入 `@` 查任务。
- **任务已变更**　如果确认前改名、暂停、删除或更换目标，先对照[变更提示与保留的草稿](changed.png)，再从菜单重新选择。确认有效期五分钟。关闭程序后重新核对，未执行的任务标签和确认不会跨重启恢复。
- **断线**　保留[原弹窗](retry.png)，点「重试」复用同一个请求号。若弹窗已关闭或数量不符，先在各 Bot 的投递记录核对。已确认的任务不可撤回。中途失败时不自动补跑剩余项，正文保留在输入框。若任务已投递、仅正文发送失败，使用 DS-Bot 自带的消息重试，避免再次添加任务。
- **回退**　暂停演示任务，退出本版，启动[前一版](../page-routines/README.md)的 `"$HOME/.local/opt/hivebot-page-routines-v2/hivebot/integrations/rakazo/local-start.sh"`。两版不要同时运行。前一版可读取原资料库，保留历史和定时任务，没有聊天框任务菜单。回退不会撤销已经投递的内容和费用。

## 验收范围

| 行为与来源 | 本轮证据 |
|---|---|
| Rakazo [候选列表](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/routines.ts#L298) 和 [发送规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/composer/composer-mentions.ts#L534-L604) | 构建时从固定提交提取原版逻辑。实际调用候选构造函数，对比原版发送计划在纯任务、重复选择、带正文和带附件下的结果。[原版逻辑、实装宿主和两版 SQLite](host.txt)，此处调度用记录调用次数的替身 |
| DS-Bot 输入菜单、标签样式、原生弹窗、正文发送与提示栏，DSH 调度 | [浅色回放](run.txt)验证投递后断开回执并重试，正文一条。[深色回放](dark.txt)验证双任务、无正文。两种均重启并重放旧编号，检查 DSH 的投递记录和计时。另测[动态页面按钮](pages.txt)和[仅附文件](attachment.txt)。[发送前](file.png)有一项任务和 agenda.txt，断线重试后[原会话只有一个文件](sent-file.png) |
| Hivebot 跨 Bot 选择、授权、任务版本、去重和分流 | [群聊回放](group.txt)以浏览器输入法组合事件模拟[中文选词](ime.png)，Tab 选成员并[添加任务](group.png)。改名后两者均未发送，重启保留文字。[构建和回归](checks.txt)覆盖过期、取消、权限变化、部分投递等 |
| 测试环境 | Ubuntu 24.04.5 x64、Gigabyte Z790 EAGLE AX、i9-14900K。DS-Bot 0.4.15、DSH 0.3.0-rc.5、Pstack v1、Node 24.24.0。[运行指纹](runtime.txt)。真实 Electron 与 DSH，CuaDriver 点击，Playwright 输入与断言。本机 litellm/ui-replay 模拟模型。临时 HOME 和两层 Xvfb，无登录总线、音频或外部凭据 |

**与上游的差距**　`routines.listForMentions` 现取当前桌面团队可用的活动私聊任务，不包含脚本、配对电脑任务、群聊目标、多人空间可见范围或模型用量汇总。`threads.sendWithRoutines` 上游有[服务端事务](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/threads.ts#L431-L507)。本机先核对整批，再依次调用 DSH，最后交给原生发送流程。它们无法共享事务。投递瞬间的并发改写、跨设备、大文件中断恢复、Windows 桌面、真实外部模型和交叉验收仍待验证。

## 复现

按[隔离回放说明](../agent-cu/README.md)准备依赖，并保留前一版安装。使用上面的 Node 环境，在仓库根目录运行。每次回放都使用新的输出目录。

```bash
set -eu
p=work/p10-product-polish
d="$p/routine-mentions"
app="$HOME/.local/opt/hivebot-routine-mentions"
old="$HOME/.local/opt/hivebot-page-routines-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
out=$(mktemp -d)
node --test integrations/rakazo/routine-mentions.test.mjs
node "$d/verify.mjs" "$host/upstream/page-kit" "$host" "$old/resources/app/node_modules/ds-bot/src/host"
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/light" routine-mentions
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/dark" routine-mentions dark
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/group" routine-mentions group
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/file" routine-mentions attachment
nice -n 10 bash "$p/inbox/replay.sh" "$app" "$out/pages" page-routines damaged
(cd "$d" && sha256sum -c SHA256SUMS)
```

[聊天框任务提及草稿 PR #113](https://github.com/CrepuscularIRIS/Hivebot/pull/113) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/113/checks) · [实现 6ba02cca](https://github.com/CrepuscularIRIS/Hivebot/commit/6ba02ccae491a1c801e973d046fca6e0ff915311)
