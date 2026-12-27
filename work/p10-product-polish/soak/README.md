# Linux 桌面连续 20 轮交付

2026-12-27 · [测试代码 ca3d430f6](https://github.com/CrepuscularIRIS/Hivebot/commit/ca3d430f6) · [原始读数](run.txt) · [校验值](SHA256SUMS)

在 Ubuntu 24.04.5 x64、Z790 EAGLE AX、i9-14900K 上使用 [aba4561b1 的独立桌面构建](../connect-apps/README.md)。DS-Bot 0.4.15、DSH 0.3.0-rc.5、Node 24.24.0，含 Pstack。使用临时 HOME 和私有 Xvfb，真实 Electron、Host、DSH 与 TEAM_TOOLS。模型为本机回环的 OpenAI 兼容测试服务，固定回复和工具请求。没有调用外部模型，也没有通过五模型自主派工验收。

1. 空 HOME 启动后退出。测试脚本装入回环提供方配置和外观包，重开后在界面选模型，等待 [Chief 开场](chief.png)。核对模型、空团队和会话权限。计时包含启动和末次复查，不包含安装。
2. 逐轮在私聊要求 Chief [建成员、建群](created.png)，群里点名新成员写 Markdown 并交付。DS-Bot 执行 create_bot、create_group、write、present。Hivebot 通过 Playwright 连接测试应用自有的本机 CDP，核对消息、[首轮](delivery-01.png)和[末轮](delivery-20.png)的交付卡、原生会话归属、文件字节及工具调用序列。
3. 在第 6、13 轮后调用 DS-Bot 的 new-part 接口，核实切换前后会话 ID 与历史。第 10 轮交付后只终止经进程树、路径、pidfd 确认的测试 Host，[自动恢复](returned.png)到重新核对历史和截图用时 5.57 秒。未测试写入中途断电。
4. 完整退出再启动，[依次重开 20 个群](reopened.png)，各有一条派工、一条对应成员回复、一张交付卡。再次核对所有文件与会话 ID，在界面[打开第 20 份文件](document.png)。80 次工具调用，无重复，Chief 每轮会话权限均为 workspace-write。全程 145.68 秒。Host 常驻内存按轮采样为 491.2 至 535.4 MiB，不能由此推断长期内存趋势。

## 复跑

仓库根目录操作，使用受信任的 Linux Pstack 测试构建。依赖 Python、Xvfb、xauth、中文字体及可用的 Electron 沙箱。输出目录必须尚不存在。

```bash
set -e
p=work/p10-product-polish/soak
out=$(mktemp -d)
python3 -m venv "$out/env"
"$out/env/bin/python" -m pip install --only-binary=:all: -r "$p/requirements.txt"
app="$HOME/.local/share/hivebot-win/current"
PATH="$out/env/bin:$PATH" bash "$p/run.sh" "$app" "$out/soak" 20
(cd "$p" && sha256sum -c SHA256SUMS)
```

[CI](../../../.github/workflows/rakazo-contract.yml) 在 PR 和推送到 main 时从收件人的 ZIP 构建 Linux 应用并运行同一脚本。首次[构建成功但导入 psutil 失败](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52140490920)，因默认用户级安装在临时 HOME 下不可见。后续使用专用虚拟环境。Windows 启动器测试、Windows 真机、真实模型和外组验收单列。

[2f4ec8459 的 Ubuntu 24.04 云端桌面任务](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52143477889/job/161237615128) 通过。[逐轮读数摘录](ci-2f4ec8459.txt) 显示 122.16 秒完成 20 轮，Host 在第 10 轮重启，4.73 秒后通过历史检查。CI 在临时测试机上为本次构建的 dsbot 路径配置 userns，结束卸载。未关闭 Electron 沙箱。该次 Windows 任务在拉取代码时达到 6 分钟上限，未执行适配测试，后续超时调为 15 分钟。
