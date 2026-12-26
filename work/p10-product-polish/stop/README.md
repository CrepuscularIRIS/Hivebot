# 停止群任务后继续对话

[群聊试用与安装](../group-cu/README.md) · [验收清单](../comparison/FEATURES.md) · [运行日志](run.txt) · [构建检查](checks.txt)

2026-12-26，Linux x64，沿用[本轮基线](../PLAN.md)。DS-Bot 0.4.15，DSH 0.3.0-rc.5，Node 24.24.0，Pstack v1。本次复用 DS-Bot 的群成员停止和全组停止。上游 Rakazo 分别定义了[停止会话和停止指定助手](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/threads/threads-rpc.ts#L195-L200)，服务端还负责[取消后台助手、清除待发指令和发送终止事件](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/runs/lifecycle/thread-stop.ts#L78-L166)。本次验证本地群聊，未调用这两个远程接口。

## 操作与预期

先用接收方自己的模型建群，加入 Maple 和 Cedar。打开群标题展开详情。需要试用电脑步骤时，在独立测试桌面打开 Computer use，保留应用审批。不要给成员永久授权。

| 操作 | 应看到的结果 | 实测 |
|---|---|---|
| 同时点名两人，在详情内单独停止 Maple | Cedar 继续工作，仍能交付 | [开始](busy-ONE.png) · [仅剩 Cedar](survivor.png) · [Cedar 的回复](after-ONE.png) |
| 再次同时点名，按 Stop all | 两人都停止，上一轮回复保留 | [开始](busy-ALL.png) · [全停](after-ALL.png) |
| 让 Maple 获取 Hive Desk 窗口图，在审批期间停止它 | 待审批入口消失 | [等待](pending.png) · [撤销](withdrawn.png) |
| 再次请 Maple 取图，选择 Deny | 重新询问，工具返回拒绝，无窗口图交给模型 | [重新询问](retry.png) |
| 再发一轮同时点名，再重启 | Maple 和 Cedar 各回复一次，署名正确，旧任务没有回灌，未保留应用授权 | [继续对话](continued.png) · [重启](restart.png) |

## 复现

在仓库根目录，使用[上一轮的 Linux 试用版](../group-cu/runtime.txt)和相同的桌面测试依赖。需要两层 Xvfb。脚本创建临时 HOME，Playwright 操作真实 Electron，模型由本机 litellm/ui-replay 脚本应答。模型服务观察到并发请求后分段响应。测试等待界面撤掉对应停止按钮后，才让服务尝试写入三段带 STALE 标记的过期内容。连接可能已被取消。测试通过 DOM 观察及重启后的群聊核查，未要求客户端实际接收过期字节。

```bash
app="$HOME/.local/opt/hivebot-group-cu"
p=work/p10-product-polish/stop
out=$(mktemp -d)
bash "$p/replay.sh" "$app" "$out/stop"
(cd "$p" && sha256sum -c SHA256SUMS)
```

CI 检查测试脚本语法。[引擎构建](../../../integrations/rakazo/engine03.py)另外执行 DS-Bot 自带的 group-room-durability-stop 和 group-room-durability-cancel 两组测试，覆盖队列、延迟取消与冷启动。桌面回放单独运行。真实模型自主规划、单聊、后台助手、远程设备与 Windows 桌面仍需单独复验。回放结束自动清理临时 HOME。回退到 [#94](https://github.com/CrepuscularIRIS/Hivebot/pull/94) 可恢复之前的构建检查范围，无用户数据迁移。
