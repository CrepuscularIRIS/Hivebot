# 连接恢复和启动检查

后续在同一基线补测 [502 和 504 错误类型冲突](../gateway-status/README.md)。下文保留早期验收记录。

2026-12-27 · [基线](../PLAN.md) · [构建及健康读数](health.txt) · [安装状态测试](installer.txt) · [校验值](SHA256SUMS)

Ubuntu 24.04.5 x64，Z790 EAGLE AX、i9-14900K，DS-Bot 0.4.15，DSH 0.3.0-rc.5，Node 24.24.0，含 Pstack。隔离的 Xvfb、空 HOME 和本机测试模型。使用真实桌面、DSH、原生错误卡和前台 CU 点击。测试密钥仅用于本地。每种连接故障恢复后，重启再次核实一条原问题、一条有效回复。下表秒数含脚本等待卡片稳定的时间。

| 故障 | 实测反馈 | 用户恢复操作 |
|---|---|---|
| [关闭网关](gateway/run.txt) | 停止测试服务器，确认 TCP 拒绝连接。约 18.4 秒后核对[中文错误卡](gateway/gateway.png) | 重启网关或联系服务方，恢复后点一次重试。[收到回复](gateway/recovered.png) |
| [密钥错误](auth/run.txt) | 401，提供方拒绝密钥，尚未修复前[没有重试按钮](auth/auth.png) | 在[原生表单](auth/repair.png)填写自己的正确密钥，保存后重试。服务端已核对替换值，[重启后](auth/restart.png)没有重发 |
| [网络不可达](offline/run.txt) | 独立网络命名空间移除测试地址，内核返回 ENETUNREACH，网关仍监听。约 18 秒后核对[502 与恢复提示](offline/offline.png) | 从运行应用的系统检查连接和模型网关。恢复网络后点重试。[原监听端口恢复请求](offline/recovered.png) |
| [基座不符](version/failed.txt) | 用 0.4.7 版本清单触发 Linux 启动检查，[终端](version/version.png)在创建用户目录前指出所需版本 | Linux 用正确基座重新构建，[核对新构建](version/repaired.txt)。Windows 退出后重跑 Install-Hivebot.cmd 和 Doctor.cmd，见[版本检查](../windows-local/START-HERE.md) |
| [连接被关闭](network/run.txt) | 测试服务收到 6 次请求，逐次断开。[英文错误卡](network/network.png) | 恢复连接后点重试。[一次回复](network/recovered.png)，不需再发原问题 |

**定位过程**　断网前后保持同一监听进程。原版代理会把连接失败转为 HTTP 502，见 [proxy-bridge.mjs](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/app/src/proxy-bridge.mjs#L1011)。[旧提示](offline/before.png)把故障直接归给模型提供方。[Hivebot](../../../integrations/rakazo/failure-notice.js) 对 502、504 显示网关状态码，仅在可以安全重试时建议检查网络和网关。504 尚未单独注入。审批、重试次数及实际投递仍由 DS-Bot 和 DSH 控制。

**耐久及升级**　同一桌面构建[连续 20 轮](soak/run.txt)用时 143.45 秒，第 10 轮结束后[异常退出并恢复](soak/returned.png)用时 6.29 秒，重开后逐群复核并[打开末轮文件](soak/document.png)。[首次回放和逐步说明](../soak/README.md)。安装测试模拟 WSLg、apt 和候选构建，核实新旧代码导航相同时按打包源码标识更新，构建失败保留当前版本，回退后可启动。同一标识重复安装不重建。未操作真实 Windows 账号、真实服务商、日用数据，也没有独立签收。

## 复现

在仓库根目录，用 [隔离回放](../quiet-replay/README.md)和[桌面依赖](../agent-cu/README.md)，另需 iproute2、util-linux、xterm。网络故障脚本仅修改新建命名空间的虚拟接口，初始化时仅允许无地址的 lo。不要在宿主机手动执行网络命令。

```bash
set -eu
p=work/p10-product-polish
app="$HOME/.local/share/hivebot-win/current"
out=$(mktemp -d)
for mode in gateway auth network; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" failed-run "$mode"
done
bash "$p/failed-run/offline.sh" "$app" "$out/offline"
bash "$p/quiet-replay/run.sh" python -B "$p/faults/versions.py" "$app" "$out/version"
python -B integrations/rakazo/runtime_check_test.py
xvfb-run -a python -B "$p/local-3/upgrade.py" "$app"
bash "$p/soak/run.sh" "$app" "$out/soak" 20
(cd "$p/faults" && sha256sum -c SHA256SUMS)
```
