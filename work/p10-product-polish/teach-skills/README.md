# Hive Desk 桌面示教与技能库

**Linux 试用版 hivebot-teach-skills-v2**　[基线](../comparison/PLAN.md) · [19 个相关操作](routes.tsv) · [完整进度](../comparison/FEATURES.md) · [上一版](../agent-import/README.md)

想让某位 Bot 跟着你做一次，在「电脑 → Hive Desk → 示教技能」中演示。想写一份可分配给多个 Bot 的说明，在「电脑 → 技能」中使用 DS-Bot 原生共享能力库。示教不会自动安装全团队工具，也不会开启电脑操控。

## 三分钟演示

1. **0:00–0:30**　打开[示教技能](goal.png)。选一位 Bot，目标填 `Weekly board check`。点「接管桌面」后才能点「开始录制」。已有 Bot 操控时，先用上方按钮暂停并接管。
2. **0:30–1:00**　[在独立桌面中](record.png)点击「新任务」，输入虚构标题 `Field check`，按回车。在[检查点说明](snapshot.png)写「新卡片可见」，点「添加快照」。本步骤会实际在演示看板上新增卡片。请勿在演示中使用真实密钥。
3. **1:00–1:45**　点「停止录制」。[检查草稿](draft.png)中的点击、隐藏的输入、回车和检查方法。点[编辑](edit.png)，将步骤改成下方三行，点「保存草稿」。可选「撤销修改」恢复上次内容。核对后[保存技能](saved.png)。同一 Bot 可重新打开编辑。
4. **1:45–2:45**　如需让 Bot 实际操作，先在「电脑 → 操控权限」为演示 Bot 开启操作所需的最小级别。示例点击和键盘输入需要前台权限。回到示教列表，点「试跑」。确认[审批卡](approval.png)指向正确的 Bot 和 Hive Desk，再点「仅本次」。查看[结果](tested.png)及工作区的 Markdown 文件。试跑会向你配置的模型发送步骤，可能产生费用。试跑提示要求避免发送、付款、删除和发布，实际操作仍受 DS-Bot 审批约束。
5. **2:45–3:00**　恢复演示前的电脑操控设置。要删技能，在详情中点「移除 → 确认移除」，检查[列表](removed.png)。只清理专用演示工作区中新建的样例卡片和导出文件。删除技能不会撤销已执行的动作。

```text
Click the New button on the board.
Type Ship demo.
Press Return and export Markdown.
```

「执行技能」使用正式提示。在该 Bot 的本地直接聊天中，`Please use Weekly board check` 也能调用唯一匹配的已保存技能。原版要求英文动词和完整技能名，单独提及名字不触发。中文可使用详情页按钮。模型的实际动作取决于模型、可见工具和你的授权。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-teach-skills-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-teach-skills-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

退出前先结束接管，检查试跑生成的文件，备份本地团队数据（默认 `$HOME/.ds-bot`，含凭据，勿上传）和工作区。回退时启动[上一版 #147](https://github.com/CrepuscularIRIS/Hivebot/commit/30644b5aa12814da713c7df71c352396c01631f1)的 `"$HOME/.local/opt/hivebot-agent-import-v3/hivebot/integrations/rakazo/local-start.sh"`。[回退验证](rollback.png)检查了原生桌面和两条看板数据。旧版无法管理示教技能，本次未验证旧版改写数据后能否保留新技能。必要时退出程序，另存当前数据，从备份副本恢复。

本机在新目录安装。`rsync -rlpc --link-dest` 只复用与 #147 相同的文件，主进程、界面与启动脚本另行复制。364 个独立普通文件共 17,193,049 字节，逐文件校验构建目录无差异。请勿就地编辑共享文件。

## 行为边界和证据来源

- 固定 Rakazo [示教流程](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/bots/taught-skills.ts)、[原版场景](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/computers/teach-task.spec.ts)、[原版步骤生成、试跑和显式调用条件](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/skills/teach-playbook.ts)。构建时复用原版函数与结构校验，未连接线上账户。DS-Bot 负责原生聊天、设置、审批、会话和共享能力库，DSH 负责工具调用。
- Hivebot 的[示教界面](../../../integrations/rakazo/teach-ui.js)和[主机适配](../../../integrations/rakazo/teach-skills.mjs)只处理经接管后送达 Hive Desk 的操作。没有系统键盘监听。桌面截图处理限[独立显示器](../../../integrations/rakazo/hive-local.mjs)。检查点仅保存指纹、说明和已整理的步骤，不保存画面或原始按键序列。演示时画面内仍能看到输入内容，显式截图或授权 Bot 查看屏幕可能包含可见信息。取消「隐藏输入」会把输入写进步骤。过滤无法识别所有敏感信息。
- 60 秒没有输入会结束接管，录制最长 10 分钟。Shift+Esc 可在录制界面交还控制。「放弃」丢弃当前草稿和恢复副本。手动检查点可恢复当时的草稿，未到检查点的步骤、未提交的编辑可能丢失。建议分段录制，每次控制在 300 个事件和 32 个快照以内。每位 Bot 最多 100 个本机示教条目，草稿和已保存技能分别按 Bot 及私有状态筛选。支持撤销上次内容修改。
- 录制步骤来自点击、拖动、按键、文字和滚动事件。坐标基于 960×600 独立桌面。生成的英文步骤需要核对。试跑使用模型和真实工具，仍需人确认可见目标、文件位置与操作权限。当前在 Hive Desk 面板查看草稿，聊天内原生草稿卡、共享录制、在线目录、跨空间可用性以及 Windows 桌面待补。

## 复现

按[隔离说明](../quiet-replay/README.md)和[回放依赖](../agent-cu/README.md)准备环境。[脚本](replay.py)使用临时 HOME、两个 Xvfb、独立总线和静音设置。外层前台点击经真实 Computer Use 驱动，表单输入与断言用 Playwright。内层真实运行 Hive Desk 和 DSH。回环模型按固定脚本请求工具，验证提示、权限和结果，未测真实模型自主规划。对照基于原版源码、上游测试和上一版 Hivebot。

```bash
set -eu
app="$HOME/.local/opt/hivebot-teach-skills-v2"
old="$HOME/.local/opt/hivebot-agent-import-v3"
host="$app/resources/app/node_modules/ds-bot/src/host"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/teach-skills/verify.mjs" "$host"
bash "$p/inbox/replay.sh" "$old" "$out/before" teach-skills before
bash "$p/inbox/replay.sh" "$app" "$out/main" teach-skills main "$old"
for mode in checkpoint zh library direct; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" teach-skills "$mode"
done
python -B "$p/comparison/verify.py"
(cd "$p/teach-skills" && sha256sum -c SHA256SUMS)
```

| 复核范围 | 实测证据 |
|---|---|
| 旧版入口和录制、编辑、试跑、移除、回退 | [旧版](before.png) · [旧版日志](before.txt) · [主流程](main.txt) · [重启](restart.png) · [审批后读取的窗口](create-window.png) |
| 用户添加检查点，不按停止直接关闭测试应用 | [检查点](checkpoint.png) · [重新打开](recovered.png) · [日志](checkpoint.txt) |
| 中文深色，放弃、再次录制、Shift+Esc、保留草稿和重启 | [入口](zh-start.png) · [录制](zh-record.png) · [结束接管](zh-release.png) · [日志](zh.txt) |
| 原生技能库创建、重读、修改、重启和二次确认删除 | [创建](create.png) · [列表](library.png) · [日志](library.txt) |
| 用本机接口准备一条技能，从真实聊天框发送普通提及与明确调用，分别检查模型收到的文本 | [聊天](direct.png) · [日志](direct.txt) |
| 主机替身模拟写入失败、计时、隐私模式变化、过期编辑、恢复及手势，安装后验证手机和嵌入页禁止访问 | [测试源码](verify.mjs) · [综合回归](checks.txt) |

隔离环境中的 IBus 警告来自未连接系统总线的测试桌面。未加载登录桌面的输入法或辅助功能服务。测试检查了演示用英文输入和回车，未验收桌面中文输入法。[构建](build.txt)728 项通过，Windows 专用探针跳过，空 HOME 启动及重启通过。[Pstack](bindings.txt) · [运行文件](runtime.txt) · [校验和](SHA256SUMS)。干净机器独立安装计时、连续 20 轮主流程和交叉验收仍需实测。

[桌面示教草稿 PR #148](https://github.com/CrepuscularIRIS/Hivebot/pull/148) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/148/checks) · [实现 69e28a38](https://github.com/CrepuscularIRIS/Hivebot/commit/69e28a38baba94072121d9aaf2b65f9529d34abf)
