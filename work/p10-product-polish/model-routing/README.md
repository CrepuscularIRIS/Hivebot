# Hive Dev · 默认模型分工

2026-12-27 · Hivebot Local 模型分工版 v1 · DS-Bot 0.4.15 · DSH 0.3.0-rc.5

**这条运行路径没有 SuperAgent。** DS-Bot 负责成员、群聊、权限与工具，DSH 执行模型请求。Hivebot 预选模型、生成成员职责与项目公告。已装 Pstack Flow v1 的宿主可以识别该公告。无需旧版安装器或独立调度服务。

## 从界面开始

1. 使用本分支的 Linux 构建。在「设置 → 模型 → 供应商」启用自己的 OpenCode Go 并配置密钥。也可以保留已有的 Kimi、DeepSeek、GLM、MiniMax 供应商，只从 OpenCode 获取 HY。不要把密钥填到聊天、脚本或仓库。
2. 打开「设置 → 模型 → Bot 模型」，展开 **Hive Dev · 团队模型分工**。检查实际供应商与模型。已配置的本地同名团队路由优先，其次使用对应的 OpenCode Go ID。其他渠道有多个候选时手选。HY 只接受下表中的两个 OpenCode 路由，且必须声明支持图片。
3. 点「创建 Hive Dev」。系统会新建五个成员和一个项目群，不修改原有 Chief、默认模型、凭据优先级或已有项目。成员创建时不发模型问候。缺少可用模型时按钮禁用，已知缺少密钥的模型不会入选。名称冲突不会覆盖现有成员，部分创建失败后可复用配置完全匹配的成员。
4. 在群设置中选择项目目录。直接给群发需求，由 Hive Plan 接收，也可以在群里点名，或直接私聊指定成员。需要实际操作桌面时，另行在「电脑操控」中给 Hive Desk 开启所需范围并保留原生审批。
5. 示例需求可用「先设计一套导入 CSV 的方案，请 Expert 评估边界，Code 写解析与测试，Build 做界面和集成，Desk 在授权后验证导入并截图。按成员汇总证据。」从小任务开始，并先确认可用额度。

![模型分工页，来自隔离回放](routes.png)

## 每个功能推荐谁做

| 功能 | 成员与默认模型 | OpenCode Go 引用 | 交付物与复核 |
|---|---|---|---|
| 需求澄清、规格、架构、任务拆分、最终汇总 | Hive Plan · Kimi K3.1 Pro | `opencode-go/kimi-k3.1-pro` | 写出验收条件、分配文件范围、核对成员结果。参考 [Kimi 技术说明](https://www.kimi.com/en/blog/kimi-k3-1-pro)。 |
| 核心逻辑、缺陷定位、单测、代码审查 | Hive Code · DeepSeek V4.1 Flash | `opencode-go/deepseek-v4.1-flash` | 提供复现、补丁、测试和回归结论。参考 [DeepSeek 更新记录](https://api-docs.deepseek.com/updates/)。 |
| 前后端模块开发、跨文件改动、构建与集成 | Hive Build · GLM-5.4 | `opencode-go/glm-5.4` | 实现方案、报告构建结果，交给 Code 独立复核。参考 [GLM-5.4 官方说明](https://docs.z.ai/guides/llm/glm-5.4)。 |
| 看图、浏览器与桌面交互、可视化回归 | Hive Desk · Hy4.1 Flash | `opencode-go/hy4-flash` | 观察界面，授权后操作，保留截图与差异。另可选 `opencode/hy4-flash-free`。参考 [OpenCode Go](https://opencode.ai/zen/go/v1/models) 和 [Zen](https://opencode.ai/zen/v1/models) 的实时目录。 |
| 复杂方案、架构评估、风险与第二意见 | Hive Expert · MiniMax M4 | `opencode-go/minimax-m4` | 可以独立写完整方案，与 Plan 互审。仅 Plan 是默认群管理员。参考 [MiniMax 官方说明](https://platform.minimax.io/docs/guides/text-generation)。 |

上述分工是工程建议。Kimi 与 M4 都能承担方案设计，这里没有做二者同等性能的评测。群消息由 DS-Bot 路由至管理员，之后的派工依赖组长指令和原生团队工具。成员绑定自己的模型。不会按工具名称强制改写其他会话或自动打开电脑权限。

**渠道细节**　2026-12-27 实查 OpenCode Go 和 Zen，显示名包含 Hy4.1，调用 ID 中为 `hy4-flash` 和 `hy4-flash-free`。内嵌 pi-ai 目录也采用这两个 ID。[目录核对](catalog.txt)包含图片和工具声明。只配置 Go 即可匹配五项。混用供应商时，默认先查 `team-kimi/k3.1-pro`、`team-ds/deepseek-v4.1-flash`、`team-glm/glm-5.4`、`team-m4/MiniMax-M4`。尚未付费实调厂商，配额和账户权限以用户账户为准。

## 安装、回退与复验

从包含本页的检出目录执行[构建说明](../phone-pairing/README.md#安装与回退)，将输出变量 `app` 改为 `"$HOME/.local/opt/hivebot-model-routing-v1"`。使用[远程入口](../demo-release/README.md)时启动命令也需使用新 `app`。原 `v0.4.15-demo.1` 标签不含本次新增界面。停止服务后指定原安装目录即可回退程序。回退程序不删除已创建成员或聊天，移除团队前请先备份。

| 证据 | 验证边界 |
|---|---|
| [构建与引擎](build.txt) · [宿主](host.txt) | 上游构建 728 项通过、1 项跳过。空 HOME 启动与重启，CU 默认关闭。 |
| [路由单测](unit.txt) | Go、Zen、同名冲突、缺少密钥或视觉、只读、部分失败复用。 |
| [完整回放](run.txt) · [创建完成](created.png) · [重启](restored.png) | 独立 Xvfb 上的真实 Electron 和 DSH。临时配置将五个模型 ID 指向本地响应器。群消息先到 Kimi，五条私聊核对出站 ID，HY 收到一张合成 PNG。未测试外部推理质量、自动拆单成功率或 HY 真机操作。 |
| [缺失 HY](missing.png) · [阻断记录](missing.txt) | 模型不齐不能开始，保留原 Chief。 |
| [公开目录与依赖](catalog.txt) | 核对两个公开目录、安装包模型元数据和宿主代码。旧源码、旧安装器仅为历史资料。 |

```bash
app="$HOME/.local/opt/hivebot-model-routing-v1"
p=work/p10-product-polish/model-routing
out=$(mktemp -d)
node --test integrations/rakazo/team-routing.test.mjs
python3 -B "$p/audit.py" "$app"
bash "$p/../inbox/replay.sh" "$app" "$out/complete" model-routing main
bash "$p/../inbox/replay.sh" "$app" "$out/missing" model-routing missing
(cd "$p" && sha256sum -c SHA256SUMS)
```

回放使用仓库已有的 Playwright、Xvfb、Fluxbox 与 CuaDriver 环境。目录查询需要联网，模型回放只使用临时凭据与回环响应器。
