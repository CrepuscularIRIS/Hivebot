# 复制、归档与恢复群聊

2026-12-26 · Linux x64 试用版 · [版本基线](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [接口映射](../inbox/routes.tsv) · [上轮 Bot 归档](../bot-lifecycle/README.md) · [成员和目录](../roster/README.md)

**从 #130 升级请留意删除行为变化。** 删除 Bot 后，剩余未归档成员少于两名的群也会删除。确认前请核对群名与计划。想保留该群时，先取消，补足成员，重新预览。旧版「本机归档」仍然只整理列表。

## 试用流程

| 操作 | 界面与结果 |
| --- | --- |
| 右键群聊 → 复制 | 打开新群，只带入名称和成员。管理员按 DS-Bot 新群规则选择。旧对话、工作目录、群公告、计划、权限不随副本过去。 |
| 右键群聊 → 归档并停用群聊 | 核对并确认。停止本群工作，取消置顶，暂停群计划，保留历史和成员。私聊不随群停用。 |
| 展开「已归档」 | Bot 和群共用同一区域。悬停或用 Tab 聚焦显示恢复，也可右键选择恢复、删除。打开旧对话仍能查看历史。 |
| 恢复群聊 | 预览将一并恢复的 Bot 和计划。确认后重新启用归档时运行的计划，手动暂停的保持暂停。取消不会重启任务。 |
| 右键群聊 → 删除群聊 | 查看成员和计划。只移除群及其聊天和群计划，保留 Bot 和工作区文件。 |
| 右键 Bot → 删除 | 分开列出会解散的群、继续存在的群、管理员变化与关联计划。若成员或计划变化导致确认失效，点刷新预览再核对。删除无法撤销。 |

| [新群空白会话](copy.png) · [删除独立群](delete-group.png) | [归档预览](archive.png) · [键盘聚焦](paused.png) |
| --- | --- |
| ![在统一归档区右键打开操作](actions.png) | ![恢复时核对成员和计划](restore.png) |
| ![删除一群并保留另一群](cascade.png) | ![成员变化后重新读取影响](refresh.png) |

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-groups-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-groups-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 本轮复测

[桌面记录](run.txt)使用临时 HOME、双层 Xvfb、真实 Electron、DSH 和只回复固定文本的回环服务。脚本通过接口准备测试团队和并发修改，CuaDriver 点击，Playwright 输入、检查焦点和状态。未操作用户的登录桌面。[原收件箱回归](inbox.txt)另跑一次。

1. 创建 Launch 双人群和 Studio 三人群。两者都由 Nova 管理。先发送消息，再复制 Launch，核对新会话、空目录配置、独立管理员和成员。取消删除后再删除副本，原群保留。
2. 归档 Launch，核对私聊早报仍运行，群计划已暂停，发送和新建群计划被拒。再归档 Nova。检查同一归档区、Tab 焦点、右键菜单并取消恢复。
3. 重启。先取消再恢复 Launch。核对群与 Nova 的原 ID、历史消息和继续发送。早报与群报告恢复，手动暂停的任务未启用。Studio 的计划不受影响。
4. 打开删除 Nova 的预览。向 Launch 加入第三名 Bot，提交旧预览应被拒绝。刷新后两群都能保留。取消并移除新增成员，重新确认。只在新建的临时团队做这一步。核对[保留的 Studio](remaining.png)、两名成员及其计划，核对管理员已清空。
5. 退出新版，同一临时 HOME 启动 #130，核对保留的群、两名 Bot 和剩余计划。未测试包含未恢复归档项的降级。

先准备[隔离回放环境](../quiet-replay/README.md)、Python Playwright、Pillow、zstandard 和 #130。回放输出放到空目录。仓库内的证据可单独校验。

```bash
set -eu
app="$HOME/.local/opt/hivebot-groups-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
old="$HOME/.local/opt/hivebot-lifecycle"
p=work/p10-product-polish
out=$(mktemp -d)
node --test integrations/rakazo/bot-lifecycle.test.mjs
node "$p/group-lifecycle/verify.mjs" "$host/upstream/page-kit" "$host"
bash "$p/inbox/replay.sh" "$app" "$out/group" groups "$old"
bash "$p/inbox/replay.sh" "$app" "$out/inbox"
(cd "$p/group-lifecycle" && sha256sum -c SHA256SUMS)
```

**回退**　先在新版完成中断的操作，恢复已归档群与成员，检查活动计划并按需暂停。退出并备份团队数据。旧版无法识别群停用标记。运行 `"$HOME/.local/opt/hivebot-lifecycle/hivebot/integrations/rakazo/local-start.sh"`。切换程序不会复原删除的数据。

## 实现、风险与证据边界

- 对照 Rakazo 固定提交的[群操作](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/bots.ts#L767-L847)、[归档区](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/sidebar/archived-chats.tsx)、[群恢复](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/spaces/groups.ts#L628-L711)及[解散规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/bots/child-bots.ts#L676-L732)。构建抽取原函数，[自动检查](checks.txt)覆盖 15 种成员状态组合。未实跑上游在线服务。
- DS-Bot 提供原生列表、对话框、群会话、成员操作、停止和调度。Hivebot 提供[接入](../../../integrations/rakazo/lifecycle.py)、[预览和状态管理](../../../integrations/rakazo/bot-lifecycle.mjs)、[规则适配](../../../integrations/rakazo/group-rules.mjs)、[确认框](../../../integrations/rakazo/lifecycle-dialog.js)。副本按上游限制 2–10 名活跃非私有 Bot，名称适配 DS-Bot 的 60 个 UTF-16 码元上限和重名限制。新桌面入口保留审批和本机可写限制。其他原生接口未统一改动。
- [首轮故障](partial.png)出现群已删除但 Bot 仍在。[独立复现](before.txt)发现浏览器清理包装函数未转发内部确认标记。修复后验证清理顺序、失败拒绝和真实桌面删除。**多群清理按顺序提交**，若中间写入失败，已经删除的群无法自动恢复。先核对已删除数量并刷新剩余列表。任务变动会使旧预览失效。恢复中断时请重试，单个计划写入和整个团队存储没有跨服务事务。
- [单测](tests.txt)含中断、旧版指纹、预览冲突与部分删除。[构建](build.txt)共 728 项通过，Windows 专用探测跳过 1 项。[安装文件摘要](runtime.txt) · [证据清单](SHA256SUMS)。十条群 RPC 均有[本地能力与缺口映射](../inbox/routes.tsv)，未声称提供等效网络接口。活跃群轮次与脚本中断、服务端共享权限、云配额和租约、记忆共享或销毁、跨设备同步、中文界面和 Windows 实机仍待验。

[群聊生命周期草稿 PR #131](https://github.com/CrepuscularIRIS/Hivebot/pull/131) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/131/checks) · [实现 763d8a4c](https://github.com/CrepuscularIRIS/Hivebot/commit/763d8a4cfec6ef568b4c7309edbf447259245525)
