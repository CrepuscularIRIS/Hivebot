# 收起会话、归档 Bot 和删除预览

2026-12-26 · Linux x64 试用版 · [固定版本](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [接口映射](../inbox/routes.tsv) · [上一版](../bot-instructions/README.md)

| 我想做什么 | 从侧栏右键普通 Bot | 操作后的变化 |
| --- | --- | --- |
| 只整理聊天列表 | 本机归档 | 聊天收起，工作继续，仍能处理待审批项。从「本机归档」恢复。 |
| 暂时停用 | 归档并停用 Bot | 预览后确认。停止私聊、取消置顶并暂停个人计划，保留历史、文件和群成员关系。展开「已归档的 Bot」，点「恢复」，核对要重新启用的计划。原先暂停的计划保持暂停。 |
| 永久移除 | 删除 | 检查要退出的群、管理员和关联计划。选择取消可退出。确认后 DS-Bot 移除成员、归档记忆，工作区文件和群聊保留，群管理员可能需要重设。无法撤销。 |

Chief 和其他主 Bot 没有这两种停用、移除入口。若还有群工作，先在群里停止，再重试归档。归档过程中出错，右键该 Bot 可重试或恢复。若提示计划有变化，刷新预览再决定。DSH 计划服务没有就绪时不能确认，请先检查服务状态。请勿用归档代替撤销凭据或关闭外部系统。

| 归档前核对 | 重启后恢复 |
| --- | --- |
| ![列出会保留的群和将暂停的计划](archive.png) | ![只恢复早报](restore.png) |
| ![只读私聊和恢复入口](paused.png) | ![删除前查看管理员和关联计划](delete.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-lifecycle/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-lifecycle"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 现场演示与复验

1. 在临时团队创建 Nova，加入 Launch 群并设为管理员。为 Nova 建两个未来的每日计划，手动暂停其中一个。给 Lead 另建一个计划。向 Nova 发一条消息。
2. 打开归档预览，取消一次。再次归档，确认只暂停了 Nova 原本启用的任务，旧消息仍能阅读，输入框提示恢复。退出并重启，恢复后检查三个状态并继续原对话。
3. 打开删除预览，核对 Launch、管理员和两条计划，选择取消。演示到此结束。脚本只在一次性测试团队确认删除，核对[群和剩余成员](removed.png)，不对真实团队做破坏性验证。
4. 若在预览打开时从另一端暂停个人计划，提交旧预览会被[拒绝](changed.png)。重新读取后再确认。检查发生在进入原生删除流程前，底层清理过程中并发变化仍需验证。

[实走记录](run.txt)使用双层 Xvfb、空 HOME、真实 DS-Bot/Electron 和 DSH。CuaDriver 点击，Playwright 输入和断言，接口准备数据并模拟并发变化。模型是回环固定回复。自动化未连接真实账户或用户桌面。[原有收件箱回归](inbox.txt)另跑一次。[首轮失败](composer-guard.txt)来自额外的输入框容器。改用原生禁用状态和占位提示后保留原检查并通过。[构建](build.txt)共 728 项通过，Windows 专用探测跳过 1 项。

先装好[隔离桌面依赖](../quiet-replay/README.md)、Python Playwright 和 #129。在仓库根目录运行，输出目录须全新。

```bash
set -eu
p=work/p10-product-polish
app="$HOME/.local/opt/hivebot-lifecycle"
old="$HOME/.local/opt/hivebot-instructions-v3"
out=$(mktemp -d)
node --test integrations/rakazo/bot-lifecycle.test.mjs
node "$p/bot-lifecycle/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host"
bash "$p/inbox/replay.sh" "$app" "$out/cycle" lifecycle "$old"
bash "$p/inbox/replay.sh" "$app" "$out/inbox"
(cd "$p/bot-lifecycle" && sha256sum -c SHA256SUMS)
```

回退前先在新版完成中断的操作，恢复要继续使用的 Bot，检查计划，退出应用并备份团队数据。旧版不识别停用标记，请勿依赖它阻止发送。执行 `"$HOME/.local/opt/hivebot-instructions-v3/hivebot/integrations/rakazo/local-start.sh"`。实测在同一个临时 HOME 退回 #129，剩余群、Lead 和其计划仍在。切换版本无法撤销删除。

## 上游对照与缺口

- Rakazo 的[操作入口](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/bots.ts#L611-L657)、[停用与资源释放](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/bots/child-bots.ts#L309-L425)、[按拥有者恢复](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routines/routine-resume.ts#L47-L92)、[删除提示](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/create-delete-dialogs.tsx#L429-L530)来自固定源码。未实跑其在线服务。
- DS-Bot 提供聊天、调度、原生对话框和[成员移除](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/host/roster.js)。Hivebot 增加[预览、状态和恢复清单](../../../integrations/rakazo/bot-lifecycle.mjs)、[交互](../../../integrations/rakazo/lifecycle-dialog.js)和[桌面接入](../../../integrations/rakazo/lifecycle.py)。新接口仅允许本机可写桌面，原版调用路径和权限模型保留。上述预览只覆盖接入的桌面操作。
- 仍计部分覆盖。Rakazo 会[解散人数不足的群](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/bots/child-bots.ts#L680-L708)。此版保留群和工作区文件，未迁移共享或清除记忆选项。后台子任务、活跃群轮次、脚本与事件、过期的一次性计划、日历和机器资源释放、空间权限、跨端、中文界面和 Windows 桌面仍待复核。恢复清单通过任务与会话标识、标题、提示等匹配，不保证识别所有排期改动。

[单测与中断模拟](tests.txt) · [安装文件摘要](runtime.txt) · [回归](checks.txt) · [校验清单](SHA256SUMS)

[归档与恢复草稿 PR #130](https://github.com/CrepuscularIRIS/Hivebot/pull/130) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/130/checks) · [实现 700d97cf](https://github.com/CrepuscularIRIS/Hivebot/commit/700d97cfb18fc3f0ad46b6b6599357b950f25d69)
