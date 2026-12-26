# Linux 宿主退出后的团队恢复

2026-12-26 · [M0 基线](../PLAN.md) · [上轮构建](../engine03/README.md) · [测试脚本](recover.py) · [新构建](build.txt) · [策略](../../../integrations/rakazo/host-recovery.mjs)

在 DS-Bot 0.4.15 和 DSH 0.3.0-rc.4 的同一基线上，使用两个一次性 HOME，分别测试 fba36a75 和本轮 --engine03 构建。Electron 与 DSH 是实际进程。Playwright 操作桌面，群和两位成员通过测试窗口的 DS-Bot API 准备，模型使用本机 litellm/ui-replay 固定回复。没有读取用户密钥。

| 场景 | 实测 |
|---|---|
| [修改前](baseline.txt) | 已完成一次群聊，SIGKILL 后出现[故障页](baseline.png)，用户需手动重试。 |
| [新构建](result.txt) | 第一次 SIGKILL 后，从发信号到新文档出现可见侧栏耗时 2.7 秒。核对[退出前](before.png)与[恢复后](returned.png)同一群的气泡内容、单条原消息与未发草稿。回环请求计数保持 4，其中含准备阶段。 |
| 60 秒内再退出 | 出现[原生故障页](manual.png)。点击 Try again，原消息和草稿仍在。发送新问题只增加一次请求，[继续工作](continued.png)。整个程序退出再打开，两条用户消息仍在。 |
| 权限 | [初始](initial-permission.png)和[恢复后](restored-permission.png)的 Motion 插件仍需显式批准。宿主两次启动均对匿名 HTML/API 返回 401，授权后返回 200，默认 CU 关闭。 |

只对已显示且就绪的团队窗口、宿主异常退出信号或非零退出码使用一次原生 retry。60 秒冷却按应用实例计算。退出、搬迁、未就绪和引擎先报 fatal 的情况走原流程。没有增加自动重发或自动批准。待单独验证工具执行中断、待批动作、真模型与 Windows。这里不关闭任何整项 Rakazo 功能。

## 重放与回退

按上轮说明在两个独立目录构建旧版和当前版。测试机需 Linux pidfd、Xvfb、xauth、Python playwright、psutil、websocket-client 以及仓库 downloads/hivebot-sand.zip。以下从仓库根运行，OLD 和 NEW 为两个安装根。脚本仅对测试子树中匹配可执行文件、父进程、临时 HOME、工作目录及入口的唯一 Node 宿主发送信号。

```bash
K=work/p10-product-polish/recovery
xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' python -uB "$K/recover.py" "$OLD" /tmp/hive-previous --baseline
xvfb-run -a -s '-screen 0 1320x860x24 -nolisten tcp' python -uB "$K/recover.py" "$NEW" /tmp/hive-recovery
(cd "$K" && sha256sum -c SHA256SUMS)
```

本轮没有改默认应用、引擎锁或日用资料。回退时退出新副本，使用原目录启动旧版，复跑 --baseline。测试输出请另存，避免覆盖原始证据。
