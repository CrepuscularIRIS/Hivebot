# 网关超时、错误归属和恢复

Local 3 · 2026-12-27 · [构建检查](checks.txt) · [旧提示](before.txt) · [中文超时](timeout-mixed.png) · [点一次重试](recovered.png) · [重启](restart.png)

网关可能返回 HTTP 504，同时把错误类型写成 invalid_request_error。DSH 将这类响应归为 INVALID_REQUEST。原版界面因此把超时显示成模型拒绝请求。Hivebot 在 DS-Bot 原生错误卡上优先显示 HTTP 502 或 504，只处理 SERVER 和 INVALID_REQUEST 这两类，保留其他诊断。审批和重试资格沿用原有判断。检查网络和网关，连接恢复后点原卡上的「重试」，无需重新发消息。用错密钥时从提供方设置更正，切勿发到聊天里。

## 桌面实测

沿用 [PLAN](../PLAN.md) 的 Linux 测试机和 Local 3 基线，DS-Bot 0.4.15、DSH 0.3.0-rc.5、Pstack，使用两个私有 Xvfb 显示、空 HOME、回环服务和隔离窗口中的真实前台点击。每例重启后检查一条原问题、一条有效回复，恢复请求未重复发送。

| 故障注入 | 结果 |
|---|---|
| [504 与 server_error](timeout.txt) | [英文超时](timeout.png)，回环服务先后收到六次失败请求 |
| [504 与 invalid_request_error](timeout-mixed.txt) | 中文超时，一次失败请求。该用例加入 PR 回归 |
| [502 与 invalid_request_error](bad-gateway-mixed.txt) | [英文网关提示](bad-gateway-mixed.png)，一次失败请求 |
| [网关停止](gateway.txt) | TCP 拒绝连接，重新启动原端口后恢复 |
| [断网](offline.txt) | 在私有网络命名空间移除临时地址，内核返回 ENETUNREACH，原监听仍在。恢复地址后可用 |
| [密钥错误](auth.txt) | 401，保留专用提示。更正前不能重试，更正后只用新值一次 |

服务端失败次数是传输层观测，不能据此承诺每个用户动作只产生一次网络请求。测试响应使用合成数据，未测托管计费、真实 Windows 桌面或真实服务。另见[版本不符与回退](../faults/README.md)。首次扩展用例误把中文界面等同于网关停服，导致中文 504 在检查零请求时停止。已分开判断语言和场景，两个场景均重跑。

## 复跑

按[桌面测试环境](../agent-cu/README.md)和[故障注入说明](../faults/README.md)准备独立的 Linux 测试机，确保用户命名空间、iproute2、util-linux 和 Fluxbox 可用。

```bash
set -eu
p=work/p10-product-polish
app="$HOME/.local/share/hivebot-win/current"
out=$(mktemp -d)
for mode in timeout timeout-mixed bad-gateway-mixed gateway auth; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" failed-run "$mode"
done
bash "$p/failed-run/offline.sh" "$app" "$out/offline"
(cd "$p/gateway-status" && sha256sum -c SHA256SUMS)
```
