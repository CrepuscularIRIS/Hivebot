# 在 DS-Bot 中停止和重启本机服务

Linux 试用版 `hivebot-local-server-v2` · [固定基线](../comparison/PLAN.md) · [9 组上游行为与差距](behavior.tsv) · [总验收表](../comparison/FEATURES.md)

## 两分钟演示

| 用时 | 操作 | 应看到的结果 |
|---|---|---|
| 0–30 秒 | 用测试团队打开一段已有对话，在输入框留一句「第二版稍后发」，不要发送。打开「设置 → 通用」，向下滚动到「网络」之后。 | [本机服务](zh-running.png)显示 127.0.0.1 和当前端口。对照[上一版](before.png)。 |
| 30–60 秒 | 选「停止服务」，先取消一次。再点一次，在 30 秒内确认。 | [二次确认](zh-confirm.png)说明影响。取消保留窗口，确认后团队窗口关闭，计划任务暂停。[启动卡片](zh-stopped.png)会留下。 |
| 60–90 秒 | 点击「启动服务」。 | [同一团队重新打开](zh-returned.png)，核对历史只有一份，草稿留在输入框。若原端口不可用，查看[变更提示](changed.png)和[设置里的新地址](address.png)。 |
| 90–120 秒 | 正常退出应用后重新打开。 | [会话、草稿与端口保留](restarted.png)。若有任务未完，先看[忙碌提示](busy.png)，等任务结束或处理审批后重试。 |

不要在工作团队上演示停服。只检查启停无需发送模型请求。截图中的英文问答由本地测试服务生成。端口冲突由下方脚本在临时环境制造，无需占用日常端口。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-local-server-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-local-server-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退前确认已启动并保存需要保留的内容。退出本版，再运行[上一版 #154](../skill-directory/README.md)的 `"$HOME/.local/opt/hivebot-skill-directory-v2/hivebot/integrations/rakazo/local-start.sh"`。两版分目录安装，不要同时打开同一团队。[回退实测](rollback.png)使用同一临时 HOME，保留原端口、历史和未发送文字，旧版没有新增控制入口。无需删除团队数据。

## 实现与差距

- 对照固定提交的 [Rakazo 桌面用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/desktop/e2e/local-stack.spec.ts#L184-L581)和[退出逻辑](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/desktop/src/main/this-computer/stop-local-stack.ts#L12-L40)。本轮核对非 RPC 行为，依据为上游源码及本地两版桌面对比。没有运行 Rakazo 的 macOS Docker 栈。
- DS-Bot 提供本机 Host、端口选择、身份验证、启动动画、设置行与草稿存储。Hivebot 增加主窗口控制、子进程忙碌检查、停止卡片和冲突提示。单次确认绑定窗口、进程和启动轮次，超时或状态变化须重试。停服前再次检查任务和审批，无法核实则拒绝。两次探测之间或最后一次探测后仍可能出现新工作。
- 同一次应用内手动重启且端口改变时，只向同一数据目录的新主窗口交接已保存的会话文字。最多 2,048 条、序列化后 4 MB。不会自动发送。请先处理附件、引用、待发送内容和未保存的改动。跨应用冷启动换端口、布局偏好、所有草稿类型和目标端口已有草稿的合并尚无保证。首版换端口时草稿未出现，提示也不可见。修正后见[冲突回放](conflict.txt)和[恢复画面](rebased.png)。
- 普通退出应用也会结束本机 Host。Rakazo 的后台常驻、容器管理、连续端口冲突重试、远端切换、Windows 真机和跨组签收仍待验。手机连接和外部 API 保持默认关闭。

## 复现

参照[桌面依赖](../agent-cu/README.md)和[隔离说明](../quiet-replay/README.md)。回放使用临时 HOME、双层 Xvfb、独立会话总线环境和本地模型响应。Computer Use 在虚拟屏幕点击，Playwright 检查会话和界面，测试脚本检查实际子进程、端口、匿名请求 401、已登录状态和直达模型的用户请求次数。未接入个人桌面或真实模型密钥。

```bash
set -eu
app="$HOME/.local/opt/hivebot-local-server-v2"
old="$HOME/.local/opt/hivebot-skill-directory-v2"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/local-server/verify.mjs"
node "$p/local-server/verify.mjs" "$app"
bash "$p/inbox/replay.sh" "$old" "$out/before" local-server before
bash "$p/inbox/replay.sh" "$app" "$out/main" local-server main "$old"
for mode in busy conflict; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" local-server "$mode"
done
(cd "$p/local-server" && sha256sum -c SHA256SUMS)
```

[上一版](before.txt) · [启停、重启和回退](main.txt) · [中文深色和运行中拒绝](busy.txt) · [端口替换](conflict.txt) · [构建和空 HOME](build.txt) · [Pstack](bindings.txt) · [运行时](runtime.txt) · [回归](checks.txt) · [校验清单](SHA256SUMS)

[本机服务草稿 PR #155](https://github.com/CrepuscularIRIS/Hivebot/pull/155) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/155/checks) · [实现 17f6e32d](https://github.com/CrepuscularIRIS/Hivebot/commit/17f6e32d74d6fa8b1dbd6c2cc59fdd2e9bb64b88)
