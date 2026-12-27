# 先审阅，再写入 Bot 记忆

**Linux 试用版 hivebot-memory-review-v3**　[固定基线](../comparison/PLAN.md) · [进度](../comparison/FEATURES.md) · [本轮两项接口](routes.tsv) · [已保存条目的编辑和下载](../memory/README.md)

## 两分钟演示

1. **0:00–0:30**　准备一个单独的演示 Bot，例如 Nova。用 DS-Bot 的「编辑 Bot」选择它独占的工作目录，移除额外目录，打开「隐私」。主 Bot 和群成员不能打开该开关。请直接新建演示 Bot，保留已有团队设置。
2. **0:30–1:00**　进入 Nova 私聊，发送「请用 suggest_team_learning 分别提议两条通用做法，等待我审批。第一条是周报标注采样日期，第二条是报告沿用旧表格。不要直接写入记忆。」这一步使用你配置的模型。不同模型可能不调用工具，只有实际出现在[建议列表](zh-pending.png)里才算提交。不要放入真实隐私或凭据。
3. **1:00–1:30**　选中 Nova，点「电脑 → 记忆」。点「编辑」，改成「周报标注采样日期和站点」，再点「批准」。第二条点「拒绝」。只有批准的文案进入该 Bot 的记忆。直接批准会采用原文。
4. **1:30–2:00**　点右上角「⋯ → 全部记忆」，在 Nova 分区核对已保存内容。重开应用检查队列。清理时按[条目管理](../memory/README.md)删除演示用的已批准记录，拒绝剩余演示建议。建议审批与 DS-Bot 的自动回顾、其他直接记忆工具分别运行。打开记忆摘要时仍可能使用当前 Bot 的模型。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-memory-review-v3/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-memory-review-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

退出后切回 `"$HOME/.local/opt/hivebot-memory-v3/hivebot/integrations/rakazo/local-start.sh"`。上一版能打开已批准的原生条目，无法审阅待处理建议。程序回退不会撤销用户的审批。待处理内容存于 Bot 自己的记忆目录 `hive-suggestions.json`，外部服务保持关闭。

## 实现和边界

- 对照 Rakazo 固定提交的[工具调用](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/runs/tools/run-tools-memory.ts)、[队列规则](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/db/src/bots/memory-suggestions.ts)、[审核写入](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/memory/memory-suggestions.ts)和[网页操作](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/bots/memory-suggestions-section.tsx)。构建复用其长度和契约、敏感字串检查、重复和限额规则。DS-Bot 的本机写入队列负责串行处理。
- Hivebot 为隐私 Bot 的当前直接会话注册 `suggest_team_learning`。限制在用户发起的轮次。群聊、任务和其他 Bot 无权提议到该队列。工具只能产生建议。审核入口限桌面，手机和嵌入页面无权处理。每位提议者对每个 Bot 最多 10 条待审建议，去除首尾空白后相同的内容只记一次。
- 建议最多 1,000 字符。超出主机当前单条记忆限额的建议保留全文，需编辑成一条短句再批准。写入前重新检查敏感内容、目标和写权限。批准把原生条目和队列更新放在同一份 DS-Bot 待恢复记录里。已存在相同内容时只更新队列。拒绝只移除待审项。本机不保留拒绝历史。
- 本次只有单账户本机所有者。Rakazo 的成员私聊、创建者和空间所有者分权、多人推送以及跨设备同步仍须另验。本轮没有验证外部模型是否自主选对工具，也未限制 DS-Bot 独立的自动记忆路径。图中使用虚构数据。

## 隔离复现

按[隔离说明](../quiet-replay/README.md)和[依赖说明](../agent-cu/README.md)准备空 HOME、独立总线、静音和两个 Xvfb。回放脚本通过主机接口建演示数据，Playwright 填写表单和检查页面，Computer Use 在测试桌面前台实际点击。模型通过本机 SSE 返回固定工具调用，DSH、桌面、队列和磁盘写入为真实代码。

```bash
set -eu
app="$HOME/.local/opt/hivebot-memory-review-v3"
old="$HOME/.local/opt/hivebot-memory-v3"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/memory-review/verify.mjs" "$app/resources/app/node_modules/ds-bot/src/host"
bash "$p/inbox/replay.sh" "$old" "$out/before" memory-review before
bash "$p/inbox/replay.sh" "$app" "$out/main" memory-review main "$old"
for mode in zh conflict; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" memory-review "$mode"
done
python -B "$p/comparison/verify.py"
(cd "$p/memory-review" && sha256sum -c SHA256SUMS)
```

| 实测范围 | 证据 |
|---|---|
| #149 同样的隐私 Bot 没有提议工具 | [旧版](before.png) · [日志](before.txt) |
| 普通 Bot 无工具，隐私 Bot 发起 4 次调用，重复 1 条，只生成 3 条建议 | [队列](pending.png) · [英文浅色实走](main.txt) |
| 取消编辑、修改后批准、拒绝、重启检查 | [编辑](edit.png) · [拒绝](rejected.png) · [中文深色编辑](zh-edit.png) · [中文结果](zh-rejected.png) · [中文日志](zh.txt) |
| 第 3 条待审项重启后仍在，原文批准，回到上一版 | [重启](restart.png) · [最终条目](saved.png) · [回退](rollback.png) |
| 长句需编辑，另一处抢先拒绝，草稿保留，刷新后移除 | [长度限制](limit.png) · [冲突](conflict.png) · [日志](conflict.txt) |
| 重复、容量、凭据、权限、并发、写入中断后重开主机 | [测试源码](verify.mjs) · [回归记录](checks.txt) |
| 空 HOME 启动与重启、Pstack 和版本核对 | [构建](build.txt) · [三处绑定](bindings.txt) · [运行文件摘要](runtime.txt) · [材料校验](SHA256SUMS) |

第一版接入时构建发现原生新增与历史恢复两处都有相似调用，已将补丁定位到新增。第二版 DSH 调用和接口读取成功，但[真实桌面未显示列表](missing-list.png)。桌面用的延迟加载入口遗漏了隐私属性。第三版同时更新两个入口并重跑[交互脚本](replay.py)。构建 728 项通过，Windows 探针在 Linux 跳过。恢复测试在原生 MEMORY.md 写完后、队列文件更新前模拟写入权丢失，创建新主机恢复两份文件，再检查一次写入和并发审核结果。未执行真实断电或 Windows 桌面测试。

安装后重跑[上一轮编辑与导出回归](notes.txt)，检查两份 Markdown 实际内容、拒绝过期编辑、历史撤销及原版读取。复现使用 `bash "$p/inbox/replay.sh" "$app" "$out/notes" memory main "$HOME/.local/opt/hivebot-teach-skills-v2"`。

[记忆建议审批草稿 PR #150](https://github.com/CrepuscularIRIS/Hivebot/pull/150) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/150/checks) · [实现 799f662e](https://github.com/CrepuscularIRIS/Hivebot/commit/799f662e2b99547b2507e55426f5ac6164e033e9)
