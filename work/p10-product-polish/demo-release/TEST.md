# Demo 1 验证记录 · 2026-12-27

**结论**　Windows 11 浏览器经 SSH 操作 Linux Hive Desk、重启再连、数据保留通过一次。Pstack 在真实安装目录的宿主模块上通过自动测试。没有用模型密钥，也没有执行真实模型派单。此记录不替代课堂验收方签字。

## 环境

[汇总 PR #157](https://github.com/CrepuscularIRIS/Hivebot/pull/157) 合入 `47373d3`。[双平台 CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52062743793) 通过。沿用 [#156 的已安装构建](../phone-pairing/README.md)，本次只加外部演示入口。安装基线见 [PLAN](../PLAN.md)。

Windows 11 10.0.26200.9974，QEMU/KVM 一次性写时复制磁盘，3 vCPU / 4 GiB。虚拟机时钟按旧测试镜像恢复至 2026-11-25，截图中的任务栏反映来宾时间，以[服务器 UTC 记录](health.txt)为准。Windows 原生 OpenSSH、Chrome for Testing 159.0.8154.112。虚拟机仅转发测试 SSH 端口至同宿主 Linux 的临时回环 sshd，限制为公钥认证和单端口转发。以 QMP 向来宾发送键鼠并截取屏幕。未操作用户桌面。未测公网、异地网络或 Windows 原生安装。

## 可复核步骤

按[三分钟脚本](README.md)手动复测。截图取自来宾，桌面操作图只截中部以避开 Linux 主目录。用 `sha256sum -c SHA256SUMS` 检查文件。

| 项目 | 观察及证据 |
|---|---|
| Windows → Linux | [系统版本与 ssh.exe 监听端口](windows-ssh.png) → [访问码页](windows-login.png) → [空看板，只读](readonly.png) |
| 远程操作 | 新建 windows acceptance → [进行中](working.png) → [完成 1/1 并交还控制](done.png)。[服务器文件](board.json)有一张 state 2 的卡片。 |
| 停服与恢复 | 在 Linux 停止入口进程后[浏览器提示断开](disconnect.png)。重新启动后[旧码拒绝](revoked.png)，取新码登录，[重新打开看板仍为 1/1](restored.png)。对比重启前后文件，`cmp` 返回 0。最后验证 stop.sh 移除访问码与 PID。 |
| 接入控制 | [4 个门户测试](portal.txt)覆盖来源检查、静态文件边界、错误码在连接桌面前被拒和二进制双向传输、排他控制。[健康检查](health.txt)记录了最终网络隔离与访问码权限。 |
| 工程协作 | [Poteto 37/37](poteto.txt) 包括启用 TEST_DSBOT_APP 的宿主测试。[定向复核 4/4](bridge.txt)是其中子集，覆盖未完成、取消、缺少回报、重试、更换成员、普通群豁免和两阶段交付。 |

**调试记录**　初版 x11vnc 在关闭 IPv4 时仍短暂监听了 IPv6 5900，发现后立即停止。无法追溯证明该窗口内的外部可达性。发布版将 x11vnc 放入独立网络命名空间，禁用双栈监听，仅允许私有 Unix 套接字。最终复验该命名空间 TCP 监听数为 0。另修复了嵌套目录过长导致 Chromium 无法启动的问题。此机的用户级 systemd 环境无法创建所需沙箱，改由普通用户终端直接启动。

## 复验 Poteto Wish

在受信任的本地代码副本执行。测试基准是 Poteto Wish Coding 2.0.0 的 `c230a27f3505abf58652b5007e407fdeb2914feb`。核对时该仓库的 `origin/main` 是 `ea014e5`，缺少新版 Pstack Flow。此次只发布 Hivebot。未提供模板副本时，可查阅记录，不能据此宣称已在新机器上装好团队。

```bash
app="$HOME/.local/opt/hivebot-phone-pairing-v3"
wish=/path/to/poteto-wish-coding
python3 -B integrations/rakazo/demo/check-wish.py "$app" "$wish"
(cd "$wish" && TEST_DSBOT_APP="$app" npm test)
python3 -B work/p10-product-polish/comparison/verify.py
```

校验器核对三个宿主文件哈希以及两个项目的流程实现。测试使用模板编译的项目公告，直接导入已安装的 goals.js 与 tasks.js。没有复制账户、模型密钥或跨项目写入配置。
