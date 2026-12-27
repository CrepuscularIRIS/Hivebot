# Bot 待办与模型审批 · Linux 试用版

**hivebot-open-work-v4**　[基线与全量进度](../comparison/PLAN.md) · [四项操作和未验范围](routes.tsv) · [回退版本](../artifacts/README.md)

每个 Bot 有一份独立清单。勾选只记录状态，不会启动任务、派发群消息或修改长期记忆。要派活请用[群任务看板](../tickets/README.md)。模型读取默认关闭。

## 两分钟试用

使用测试成员 Nova 和不敏感的示例数据。前一分钟可以只用界面。后半段需要自己的模型支持工具调用，模型实际回复可能不同。

1. **0:00–0:30**　右键 Nova，点「编辑 Bot → 待办事项 → +」，输入标题「核对发布清单」，备注「对照蓝版与绿版」，保存。[英文输入示例](draft.png) · [中文深色界面](narrow.png)。
2. **0:30–1:00**　再添加「等发布后确认」，选「暂存」。点第一项标题查看备注。勾选完成，从「已完成」重新打开。收起清单后点 + 可以直接展开。[两种状态](items.png) · [收起](folded.png)。
3. **1:00–1:30**　在 Nova 的设置中开启[允许此 Bot 读取](enabled.png)，回到与 Nova 的私聊，发送「请列出我的待办和暂存事项，再添加一条检查团队摘要」。核对[新增审批](approval-add.png)中显示的内容，选择仅允许一次。
4. **1:30–2:00**　请 Nova 删除刚新增的项目，选择[拒绝](approval-deny.png)。刷新清单确认它仍在。关闭共享，在界面点垃圾桶并二次确认，清理这次演示的项目。

开启后，该 Bot 的私聊可收到待办标题、备注、暂存数量，以及最近手动完成的最多五个标题。工具还可查询暂存和已完成项的详情。所有模型增删改均需审批。关闭后停止分享新内容，先前已发给模型的信息仍可能存在于历史消息和服务方记录中。请勿填写密钥或敏感备注。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-open-work-v4/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-open-work-v4"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退前退出程序，备份本机 DS-Bot 数据目录（默认 `$HOME/.ds-bot`，内含私密数据，勿上传）。用[上一版 #144](../artifacts/README.md)的 `"$HOME/.local/opt/hivebot-artifacts-v2/hivebot/integrations/rakazo/local-start.sh"` 重新打开同一配置。[回退截图](rollback.png)验证成员与说明仍可访问，旧版本没有待办入口。待办按成员写入 `bot/state.json`。旧版再写入后的待办保留情况未验证。恢复时请先退出程序，保留当前目录，使用备份副本启动本版。

## 对照与差异

- Rakazo [接口](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/memory.ts#L310-L378)提供列出、创建、修改和移除。[原版工具](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/tasks/scratchpad-tools.ts)、[列表排序](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/bots/open-work-list.ts)与[上下文格式化](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/runtime/context/scratchpad-context.ts)从固定提交构建。对照[Web 交互测试](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/space/ScratchpadSection.test.tsx)与 [Exact](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/logic/knowledge/open-work.ts)，本轮未启动上游在线账号。
- [Hivebot 界面](../../../integrations/rakazo/open-work.js)沿用 DS-Bot 的设置分区、开关、折叠动画、选择控件与审批弹窗。空列表保留添加入口，默认展示前五条，展开后暂存排最后。可以单独查看已完成项。标题最多 200 个字符，备注最多 4000 个字符，每个 Bot 本地最多 250 项（含已完成）。保存失败时先保留草稿，刷新确认其他人是否改过。若有[冲突](conflict.png)，复制草稿、取消，再打开最新版本编辑。
- [本地适配](../../../integrations/rakazo/open-work.mjs)使用 DS-Bot 保存队列和版本校验，模型权限按成员和私聊限制。审批期间撤销授权，迟到的允许无法写入。私有模式变更关闭共享。界面入口限制在本机桌面。未覆盖跨设备刷新、服务器事务、多账号私有成员隔离、知识库全链路与 Windows 桌面。
- [时序记录](timing.txt)保留了最初失败的模型请求。桌面先组装提示，随后才收到用户事件。现在在提交私聊时记录待处理输入，成功回合才确认手动完成。取消后仍可提示。上下文限制为 4096 字节。已发送的历史仍可能再次出现在模型请求中。

## 复现与验收


按[隔离说明](../quiet-replay/README.md)和[回放环境](../agent-cu/README.md)准备依赖。每轮使用临时 HOME 和两个独立 Xvfb，隔离登录总线与音频。DS-Bot 的 Computer Use 负责前台点击，Playwright 负责输入、断言、延迟首个创建请求和调整窗口。真实 DSH 连接回环模型，后者按脚本生成指令。若没有[上版源码](https://github.com/CrepuscularIRIS/Hivebot/tree/7a7ff963416adb325dfd8232b81b132c6ccb0205)构建的桌面，可省略 main 命令末尾的 `"$old"`，此时不验证回退。

```bash
set -eu
app="$HOME/.local/opt/hivebot-open-work-v4"
old="$HOME/.local/opt/hivebot-artifacts-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/open-work/verify.mjs" "$host/upstream/page-kit" "$host"
bash "$p/inbox/replay.sh" "$app" "$out/main" open-work main "$old"
for mode in agent completed zh; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" open-work "$mode"
done
python -B "$p/comparison/verify.py"
(cd "$p/open-work" && sha256sum -c SHA256SUMS)
```

本机安装使用 `rsync -rlpc --link-dest` 复用 #144 中内容、权限相同的文件。主进程、界面和脚本独立复制，368 个独立普通文件共 17,081,212 字节。逐文件校验与构建输出一致。请勿原地改写共享文件。新机器按安装步骤构建独立目录。

[构建](build.txt)通过 728 项，跳过 1 项 Windows 专用探针。空 HOME 启动和重启通过。[Pstack 与 #144 对比](bindings.txt) · [回归](checks.txt) · [运行文件](runtime.txt) · [校验和](SHA256SUMS)。[本机测试](verify.mjs)的 20 次循环仅覆盖状态往返和序列化。完整主路径耐久、真实模型、上游双端和跨组验收待做。

| Linux 复核项 | 观察结果 | 证据 |
|---|---|---|
| 连续录入 | 延迟第一项提交，输入第二项标题与备注，响应后草稿仍在。另一处修改清单后，过期编辑不会覆盖新版本 | [回放](main.txt) · [冲突](conflict.png) |
| 状态与恢复 | 收起时只看前五条，展开显示七条且暂存排最后。删除前先取消，再确认。重启后保留六条与折叠偏好，可从 + 再展开 | [重启](restart.png) · [旧版重开](rollback.png) |
| 授权与审批 | 初始无工具，授权后仅 Nova 有四个工具，Lead 没有。试过允许添加、拒绝删除、允许完成与允许删除。撤销后新增标记未进入 DSH 请求 | [回放](agent.txt) · [完成审批](approval-done.png) · [删除审批](approval-delete.png) |
| 手动完成 | 首次私聊请求含完成标题，无该项备注与暂存标题。成功后重启检查磁盘，待发标记已清除，记录仍在 | [回放](completed.txt) |
| 中文窄窗 | 中文深色、390 px 宽、减弱动效，清单无横向溢出，重启后两项仍在 | [回放](zh.txt) · [界面](narrow.png) |

[Bot 待办草稿 PR #145](https://github.com/CrepuscularIRIS/Hivebot/pull/145) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/145/checks) · [实现 5210525f](https://github.com/CrepuscularIRIS/Hivebot/commit/5210525f3ffd96e315469518dd9d30033f3d658f)
