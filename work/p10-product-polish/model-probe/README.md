# 指定模型试连与工具调用验证

2026-12-27 · Local 3 集成分支 · [两种结果同屏](recovered.png) · [401 脱敏](unauthorized.png) · [请求记录](run.txt) · [构建与单测](checks.txt)

## 如何使用

1. 打开设置 → 模型 → 选择已经配置的 OpenAI 兼容提供方。确认端点和模型归属。上方的 Test 沿用 DS-Bot 的连接检查，默认选列表首项。新建或尚未保存的配置也沿用原生试连。
2. 保存后，在所需模型这一行点闪电，悬停可看到“测试工具调用”。会向该模型发出一次短测试请求，使用该连接已有的凭据，可能产生服务商费用。请求声明一个无副作用的 noop 工具，输出上限 1024 tokens。探测器只读取流，没有工具执行器，不发送聊天历史。
3. “工具调用”表示收到一个完整、名称和参数都匹配的调用。“仅回复”表示有完整回复但没有按要求返回工具调用。先检查所选模型、协议和网关对工具的支持。超时或不完整的响应不能算成功。不要据此自动改派其他供应商。
4. 试填错误凭据时不要保存，可用 Discard 放弃草稿。检查端点、模型访问权与密钥后再试。只有确认归属和计费后才保存。一次成功不保证复杂任务、Pstack 多角色协作或 Computer Use 可用。

## 实现与范围

核查 [Rakazo 服务端](https://github.com/elie222/rakazo/blob/6e903f56568364c10c73b846440f2476b17683dc/apps/api/src/routes/models.ts#L772) 和[流式判定](https://github.com/elie222/rakazo/blob/6e903f56568364c10c73b846440f2476b17683dc/packages/adapters/src/models/model-connect-check.ts#L42)。Hivebot 复用 DS-Bot 模型列表、凭据、目录、provider-test 及 DSH 流式适配，增加[工具回执判定](../../../integrations/rakazo/agent-probe.mjs)和[原生界面接入](../../../integrations/rakazo/agent_probe.py)。保留 DS-Bot 自有超时和连接策略。此项是本机行为适配，未新增托管 RPC、跨账号凭据或移动端。协议覆盖已保存的 OpenAI Chat Completions 和 Responses。其他协议仍走原版试连。

## 复跑和边界

在 Ubuntu 24.04.5 x64、Z790 EAGLE AX、i9-14900K 上实测。DS-Bot 0.4.15、DSH 0.3.0-rc.5、Node 24.24.0、Pstack，未使用外部服务或私有凭据。按[桌面回归](../soak/README.md)准备 Linux 构建、虚拟环境和依赖，从仓库根目录运行。

```bash
set -e
p=work/p10-product-polish
app="$HOME/.local/share/hivebot-win/current"
out=$(mktemp -d)
node --test integrations/rakazo/agent-probe.test.mjs
bash "$p/quiet-replay/run.sh" python -uB "$p/model-probe/probe.py" "$app" "$out/shots"
(cd "$p/model-probe" && sha256sum -c SHA256SUMS)
```

脚本在临时 HOME 运行真实桌面。回环 Chat Completions 服务只接受合成凭据。核对四次请求的模型、凭据身份及工具声明。首项连接成功，第二项用错误草稿得到脱敏 401，未保存直接重启。第二项随后用原凭据返回有效调用，第一项仅回复文字，两个徽标同时保留。DS-Bot 初始化会补写协议兼容配置，因此按实际请求和草稿没有写入提供方配置核对，不要求配置文件字节不变。Responses 暂仅覆盖调用 ID 单测。五模型实单、Windows 真机和独立验收待补。
