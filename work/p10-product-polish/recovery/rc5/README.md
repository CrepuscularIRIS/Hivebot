# 引擎退出恢复 · DSH 0.3.0-rc.5 复验

2026-12-27 · [被测提交 aba4561b1](https://github.com/CrepuscularIRIS/Hivebot/commit/aba4561b1284aa40e9cde28d577c90d3d0c7e2c4) · Ubuntu 24.04.5 x64、Z790 EAGLE AX、DS-Bot 0.4.15。沿用[上一轮脚本](../recover.py)，使用独立临时 HOME 和回环模型。直接启动该构建的 Electron，未载入 Windows 启动器。建 Bot、建群用原生 API，发消息、确认权限状态、恢复和重试用桌面 UI。只向受测试进程管理的临时 Host 发送退出信号，未操作日用实例。

| 验收动作 | 现象 |
|---|---|
| 建 Studio 群，发送一次，保留另一条未发送草稿 | [退出前](before.png) |
| 结束独立 Host | 3.94 秒后侧栏重新可见。原文仍只有一条，草稿恢复，无额外模型请求。[返回后](returned.png) |
| 检查 Motion 审批 | [首次启动](initial-permission.png)和[自动恢复后](restored-permission.png)均显示等待批准 |
| 60 秒内再次结束 Host | [原生故障页](manual.png)提示重试，避免无限自动重启 |
| 点击 Try again，发送新问题，再彻底重启应用 | [只新增一次请求](continued.png)，重新打开仍有两条用户消息。[输出](result.txt) |

此轮覆盖空闲时异常退出。未证明模型流式运行中、操作系统断电、Windows 桌面或 20 轮连续主路径。另从 GitHub 匿名下载同提交的 Windows 安装源 ZIP，[校验](download.txt)与仓库一致。未执行 Windows 真机安装。

在仓库根目录，使用已建好的独立测试应用和安装 Playwright、psutil、websocket-client 的 Python。回环模型不需要提供任何 API 密钥。

```bash
app="$HOME/.local/share/hivebot-win/current"
out="$(mktemp -d)"
xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' python3 -uB work/p10-product-polish/recovery/recover.py "$(realpath "$app")" "$out"
(cd work/p10-product-polish/recovery/rc5 && sha256sum -c SHA256SUMS)
```
