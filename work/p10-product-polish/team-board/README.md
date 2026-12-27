# 团队工作台和回复链

Local 3 集成分支 · 2026-12-27 · [工作台](pending.png) · [回复链](chain.png) · [已处理](resolved.png) · [界面记录](run.txt) · [权限与构建记录](checks.txt)

## 入口

1. 如果你只用本地 Hivebot，不需要远程账号。接入团队服务时，在「设置 → 通用 → 打开团队待答」单独确认可信的 Rakazo HTTPS 地址，用自己的测试账号登录。不要输入模型 API Key。
2. 选择「工作台」，粘贴该服务的工作台链接，形如 `https://team.example.org/app/dashboard?space=studio`。示例域名不可用。服务需支持 [dashboard.list](https://github.com/elie222/rakazo/blob/6e903f56568364c10c73b846440f2476b17683dc/apps/api/src/threads/dashboard.ts#L193) 和 [threads.replies](https://github.com/elie222/rakazo/blob/6e903f56568364c10c73b846440f2476b17683dc/apps/api/src/threads/thread-message-pages.ts#L414)。固定版 ed5775f 没有这两个接口。
3. 「打开工作台」默认显示至多 50 张待处理卡。切换待处理和已处理，按 Bot 筛选。切换状态时恢复全部成员。支持提问、选择、工具审批、应用连接、工具提问。连接和受保护提问仅显示提示。授权、连接、正式回复仍在 Rakazo 操作。
4. 点卡片查看关联的文字回复。更早消息按服务器游标向前加载，每页至多 50 条。仅显示文本和卡片占位，长文本截断。点「返回列表」重新读取当前筛选。窗口重新获得焦点时刷新工作台，已打开的回复链会返回列表。
5. 点击「退出登录」或关闭弹窗。若遇到权限拒绝、凭据过期、接口缺失或链接错误，旧列表清空。重新核对服务、账号和空间。需要原先的外部会话提问时切回「会话」。程序回退见[安装说明](../windows-local/START-HERE.md)。

## 实现与边界

DS-Bot 提供设置、对话框和 SelectMenu。Hivebot 在[团队待答](../team-asks/README.md)中复用独立 Electron 会话，新增[列表和上下文](../../../integrations/rakazo/team-asks.js)。[主进程](../../../integrations/rakazo/team-session.mjs)限定来源、账号和空间，使用固定的只读 RPC。界面只能用当前列表中产生的随机标识读取回复。群组按 groupId、私聊按 botId 请求，检查返回的 threadId、序号和游标。不会把原卡片块、工具参数、凭据请求和授权令牌转交给列表。原生会话答题令牌与工作台分离。

本机实测采用 Ubuntu 24.04.5 x64，Z790 EAGLE AX、i9-14900K，DS-Bot 0.4.15、DSH 0.3.0-rc.5、Node 24.24.0。真实桌面和 oRPC 客户端，登录、服务端筛选和回复数据由临时回环服务模拟。未验证真实托管账号、服务端权限、数据库递归、多设备或 Windows 真机。当前没有在工作台内直接授权、处理或跳转原站消息的能力。此证据单列于 88 项之外。

## 从根目录复现

准备[隔离运行依赖](../soak/README.md)，将 app 指向启用了 Pstack 的 Linux 测试构建，保持个人资料目录不变。

```bash
set -e
p=work/p10-product-polish
app="$HOME/.local/share/hivebot-win/current"
kit="$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
node "$p/team-asks/verify.mjs" "$kit"
node "$p/team-board/verify.mjs" "$kit"
out=$(mktemp -d)
bash "$p/quiet-replay/run.sh" python -uB "$p/team-board/desktop.py" "$app" "$out/shots"
(cd "$p/team-board" && sha256sum -c SHA256SUMS)
```
