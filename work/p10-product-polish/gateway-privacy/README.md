# 网关错误详情与复制内容

2026-12-27 · Local 3 · [修正前](before.txt) · [界面](details.png) · [重试](recovered.png) · [重启](restart.png) · [构建与包校验](checks.txt)

[前一轮 Actions](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52154952817/job/161274369363)完成了 20 轮交付，但在准备测试用 Hive Desk 时被运行器拒绝创建回环地址。该任务失败。聊天错误卡不依赖 Hive Desk。本轮这三项用例仅启动真实 Electron 聊天窗口，仍需校验两个私有 Xvfb、临时 HOME 和目标窗口所属进程。点击来自 CuaDriver，应用内 Computer Use 保持关闭。测试 Hive Desk 的原有入口仍会启动沙箱。

这个变化暴露了另一个问题。没有连接 Hive Desk 时，502 和 504 的原生错误卡可能包含上游原文。使用合成标记复现，没有使用真实密钥。现在对 SERVER 和 INVALID_REQUEST 搭配 502 或 504 的情况，在私聊和群聊的用户提示、技术详情及其复制数据中省去响应正文。保留错误码、状态码和可用的请求编号。其他错误沿用既有策略。此处只验证显示和复制数据，不对存储日志作脱敏保证。

- [中文 504](timeout-mixed.txt)、[英文 504](timeout.txt)、[英文 502](bad-gateway-mixed.txt)均检查原卡、展开详情和复制数据。测试在临时渲染器内捕获复制内容，未读写系统剪贴板。点击原卡重试，重开后核对一条原问题、一条有效回复。
- [群聊组件测试](group.txt)借用相同版本的上游测试框架，覆盖四组错误与状态组合的折叠、展开、请求编号和 400 对照。未将组件结果当作完整多人会话。
- 在 Linux 用[上一轮命令](../gateway-status/README.md)复跑。用 [DS-Bot 固定源码](https://github.com/Fei-Craft/DS-Bot/tree/e818174f1d48b06150989ee21239c2ed5bf05e66)构建时，若保留了完成补丁、装好依赖的临时源码副本，在仓库根目录设置 DS_SRC 指向副本里的 ds-bot 子目录，可单独复验群聊组件。不要修改日用应用。

```bash
set -eu
p=work/p10-product-polish/gateway-privacy
target=$(mktemp --suffix=.test.js "${DS_SRC:?}/test/hive-XXXXXXXX")
trap 'rm -f -- "$target"' EXIT
cat "$DS_SRC/test/turn-error.test.js" "$p/group.inc.js" > "$target"
node --test --test-name-pattern='Hivebot gateway' "$target"
(cd "$p" && sha256sum -c SHA256SUMS)
```
