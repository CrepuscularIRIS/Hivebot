# Hivebot Demo 1 · 从 Windows 操作 Linux 桌面

**2026-12-27 · v0.4.15-demo.1**　[演示与连接](#三分钟演示) · [架构源图](architecture.svg) · [实测与限制](TEST.md) · [后续清单](TODO.md) · [迁移明细](../comparison/FEATURES.md)

先展示人能用的功能。Windows 电脑通过 SSH 打开 Linux 服务器上的 Hivebot，接管独立桌面，把一项任务从待办推进到完成。无需安卓模拟器、手机配对或模型密钥。展示 Bot 自动执行时，使用者还需自行配置模型并批准相应工具。

![Hivebot 与 Poteto Wish Coding 的分工和共用宿主](architecture.png)

## 三分钟演示

| 时间 | 操作 | 可以对观众说什么 |
|---|---|---|
| 0:00–0:30 | 保持下方隧道开启，浏览器输入本轮访问码。 | Windows 是操作端。应用和数据都在 Linux。 |
| 0:30–1:00 | 从 Chief 开场选「先试用本机桌面 Hive Desk」。若已进入，先看右上角状态。 | Chief 是 DS-Bot 的。Hivebot 接上独立桌面，开始时只能看。 |
| 1:00–1:45 | 点「接管桌面 → 新建任务」，输入 `windows acceptance`，保存，点「开始 → 完成」。 | 看板保存在 Linux 工作区。这里是人手动操作，模型没有参与。 |
| 1:45–2:15 | 点「结束接管」，确认「仅查看」。刷新浏览器，重新输入访问码。 | 可以断线再连。若刚才从空看板开始，应看到已完成 1/1。 |
| 2:15–3:00 | 打开上图与[阶段验收结果](bridge.txt)。 | 第二个项目把工程任务分给成员。工作卡需要结果与回报，才能支持阶段验收。这里展示独立宿主测试记录。 |

再次演示可将同一张卡「重开」或改用新标题。已有数据时看完成数的增量。别把 Hive Desk 的本地看板与 DS-Bot 群任务看板混为一谈。

## 服务器首次准备

使用自己的 Ubuntu 24.04 x64 **专用普通用户**，只授权可信操作者。使用者从上游自行取得 DS-Bot。按[构建说明](../phone-pairing/README.md#安装与回退)完成 `build.py --engine03` 后停下，远程展示无需执行该页最后一行图形启动命令。已安装同版的可直接从这里开始。主机需允许 bubblewrap 的用户与网络命名空间。若系统策略禁止，请换用允许该功能的演示机，保留沙箱。

在 Hivebot 仓库根目录执行。服务器需预先有可用的 SSH 登录和本地端口转发权限，请先核对主机指纹。启动器不会打开系统 SSH 服务。

```bash
set -eu
sudo apt-get install python3-venv x11vnc fluxbox
demo="$HOME/.local/share/hivebot-demo"
src=integrations/rakazo/demo
install -d -m 700 "$demo"
python3 -m venv "$demo/venv"
"$demo/venv/bin/pip" install --only-binary=:all: -r "$src/requirements.txt"
npm ci --prefix "$src" --ignore-scripts --no-audit --no-fund
"$demo/venv/bin/python" -B "$src/portal_test.py"
```

### 启动与停止

在仓库根目录执行，保持此终端打开。已部署独立副本的机器可把 `src` 设为 `"$demo/release"`，启停须使用同一份脚本。

```bash
demo="$HOME/.local/share/hivebot-demo"
src=integrations/rakazo/demo
app="$HOME/.local/opt/hivebot-phone-pairing-v3"
PATH="$demo/venv/bin:$PATH" bash "$src/start.sh" "$app"
```

服务器另开终端读取本轮访问码。只在自己的私密终端查看，投屏前收起。不要写入截图、URL、工单或仓库。

```bash
cat "$HOME/.local/share/hivebot-demo/access-code"
```

### Windows 接入

在 PowerShell 替换账户和服务器地址。验证主机指纹后保持窗口开启。浏览器打开 **http://127.0.0.1:16080/**，输入上一步的访问码。使用数字地址，`localhost` 不在允许的 Host 列表中。

```powershell
ssh.exe -NT -o ExitOnForwardFailure=yes -L 127.0.0.1:16080:127.0.0.1:16080 demo@your-server
```

- **连接失败**　先检查 SSH 登录是否正常，再在 Linux 运行 `ss -ltn | grep 16080`。应仅看到 `127.0.0.1:16080`。端口冲突时关闭上一轮自己的进程。无需给云安全组增加 5900 或 16080。
- **提示正在使用**　只允许一个控制连接，先关闭原标签。重启服务后请重新取码。遇到 `bwrap`、`Desktop unavailable` 或找不到依赖，请在前台检查错误和构建目录。
- **没有模型**　可直接用 Hive Desk。模型和 MCP 凭据在 DS-Bot 界面自填。演示服务隔离了 HOME、显示器与剪贴板，桌面仍具有服务器账户的用户权限。不要将自己的日常账户开放给陌生人。
- **退出与回退**　先结束接管、关闭网页，在 Windows 按 Ctrl+C 关隧道。Linux 同一目录运行 `bash "$src/stop.sh"`。访问码随服务停止而删除。任务保留在 `$HOME/.local/share/hivebot-demo/data/workspace/Hive Desk/`。需要清空时，先停服务并将整个演示目录改名备份，再重做首次准备。原版应用和已有的 Hivebot Local 用户资料保持独立。

## 两个项目各负责什么

| 来源 | 实现路径 | 生效条件 |
|---|---|---|
| DS-Bot + DSH | Chief、群聊、TEAM_TOOLS、插件设置、任务看板、模型和工具执行 | 沿用原生审批机制。此版本没有 SuperAgent 运行依赖。 |
| Hivebot 外观插件 | [Sand](../../../plugins/hivebot-sand) 的主题变量和 CSS 与 [Motion](../../../plugins/hivebot-motion/motion.mjs) 的消息动效通过清单安装 | 选用 Sand 并允许动效。动效尊重减少动态、安静模式和后台窗口。插件不执行桌面命令。 |
| Hivebot 的 Rakazo 功能适配 | [构建器](../../../integrations/rakazo/build.py) 将界面、预加载桥与宿主逻辑接入独立 DS-Bot 构建。[Hive Desk](../../../integrations/rakazo/workspace.py) 使用另一层 Xvfb 和受限工作区。另见[技能示教](../teach-skills/README.md)、[MCP 审批](../tool-approval/README.md)、[产物](../artifacts/README.md)。 | 这些能力需要适配版应用。单装主题包不会获得电脑操作。 |
| Hivebot 远程展示 | [入口](../../../integrations/rakazo/demo) 用 noVNC 接收浏览器输入。SSH 转发至本机 HTTP/WebSocket，认证后才连接私有 Unix 套接字。 | 可选。展示者手动控制桌面。没有部署 Rakazo 云服务。 |
| [Poteto Wish Coding](https://github.com/CrepuscularIRIS/poteto-wish-coding) | 团队模板生成六种角色和项目公告。Lead 拆分任务，Plan、Scout、Build、Expert 与 Verify 分工。项目流程由宿主的 goals、tasks 和 Pstack Flow 绑定到工作卡。 | 单独安装模板。只有以 `[DS Bot Dev]` 换行接 `Pstack Flow v1 ·` 开头的项目公告会触发该流程。普通群聊不变。 |

[engine03.py](../../../integrations/rakazo/engine03.py) 会在构建时校验已有 Pstack 文件并保留匹配的三个绑定。干净的原版不自带上述团队或账户。此次使用 Poteto 本地提交 `c230a27` 验证，与其公开分支的版本差异见[实测](TEST.md)。
