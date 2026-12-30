# HiveBot 软件工程期末答辩

11 月 2 日，HiveBot 的窗口只有两行字。三天后，我们开始核对一个更难的问题。主助手说“已经做完了”，到底是自己做的，还是把任务交给了正确的成员？

**[下载 PowerPoint](HiveBot.pptx?raw=1)　[下载离线网页](index.html?raw=1)　[三分钟连续录屏](evidence/HiveBot-180.mp4?raw=1)**

下载后打开。网页支持左右键、目录跳转、V 播放、Esc 退出视频和全屏显示。点“看轨迹”可以离线翻 9 张产品截图，切换 3 组任务看两轮工具调用。“查原文”需要联网。PPT 第 14、16、31 页在放映时点击画面播放，备注里有讲解和原始资料。公开版本只写分工，开发由一人负责，五人参与测试与反馈。

## 十分钟怎么讲

| 时间 | 页 | 用什么回答问题 |
|---|---|---|
| 0:00–1:15 | 1–4 | 我们想做一个像 Grok Bot 的桌面助手。为什么用户能切换聊天窗口后，还是觉得分工麻烦？ |
| 1:15–3:15 | 5–8 | 谁写代码，谁复验？用菜谱说明主助手自己写完文件为什么也算失败。区分最初的 19/48 和另外两轮的 3/30、28/30。 |
| 3:15–4:00 | 9–10 | 试用两套开源软件。Tobs 能用命令建成员，但当时网页启动不稳。DS-Bot 的主助手能从聊天里建成员，保存的名单也变了。 |
| 4:00–4:50 | 11–12 | 为什么重启后主助手丢了工具？我们停用旧插件，改用 Pstack 分工。用未读消息超过 99 条时的显示规则，解释谁写、谁检查。 |
| 4:50–6:00 | 13–15 | 指出借鉴 Rakazo 的动态页和群消息的对应关系。第 14 页用静帧，[36 秒演示](evidence/Hivebot-zh.mp4)留给问答。再讲 20 个任务都交了结果、助手却忘了第一句要求的例子。 |
| 6:00–9:00 | 16 | 播放三分钟录屏。先拒绝，再在群里另发任务，只批一次会话。核对回执，撤销临时授权。也可按[练习窗步骤](../../work/p10-product-polish/windows-native/START-HERE.md#bot-practice)现场演示。 |
| 9:00–10:00 | 17 | 哪些功能来自开源项目？我们改了什么？Windows 11 还有什么要验证？ |
| 10:00–15:00 | 18–33 | 按提问跳页。19 页讲测试误判，22 页讲重启对照，26 页讲记忆，28 页看 Windows 点击，31 页是 [Linux 看板](../../work/p10-product-polish/local/style/preview.mp4)，32 页解释项目名称，33 页讲分工。 |

## 从两行字到第一条对话

11 月 1 日启动时，P1 查原版，P2 同步接 DSH。11 月 2 日的 U-00 只要求打开一个窗口、核对协议和加载文字。SDK 层已经可以单独测试会话。两件事发生在不同的层。

| U-00 的两行字 | U-15 临时客户端 | U-31 的成员侧栏 |
|---|---|---|
| [![本次重渲染](evidence/nov-shell.png)](evidence/nov-shell.png) | [![分段回复](../../work/archive/p4-ui/evidence/U-15/d1-phase2-growing.png)](../../work/archive/p4-ui/VERIFY-U-15.md) | [![自建版](../../work/archive/p4-ui/evidence/U-31/session-light.png)](../../work/archive/p4-ui/VERIFY-U-31.md) |

第一张是从归档 Git 对象 29d491924 取出的原始 React 页面，本次用 esbuild 和 Chromium 在 1280 × 820 离线重渲染，入口指向本地打包脚本。没有重新运行历史 Electron。另两张来自归档的测试截图。U-15 的[放行前](../../work/archive/p4-ui/evidence/U-15/d1-phase1-gated.png)、[中间状态](../../work/archive/p4-ui/evidence/U-15/d1-phase2-growing.png)和[定稿](../../work/archive/p4-ui/evidence/U-15/d1-phase3-final.png)使用受控回复。把 200 毫秒的输出间隔改为 0，能看到[中间态断言按预期失败](../../work/archive/p4-ui/evidence/U-15/mutation-pace0-red.txt)。U-31 另有真模型用例。

## 开发提示词怎么落到测试

最早的[派发模板](../../docs/harness/archive/skills/grok-orchestrate/references/prompts.md)要求实现者照抄验收项，先写失败用例，遵守复用和目录边界，卡住两次便回报。验收者拿固定提交额外试一条坏路径。以创建成员为例，原有测试通过后，[第一次独立检查](../../work/p6-orchestration/VERIFY-P6-10.md)仍有 3/8 失败。[返修](../../work/p6-orchestration/VERIFY-P6-10f1.md)后复查员又试了满员时手动启动、再退出一个占位者的组合。[最终证据](../../work/p6-orchestration/VERIFY-P6-10f1a.md)同时记录实际运行数、已占名额和新建请求，分别是 3、3、0。11 月 18 日起[开发流程简化](../../work/WORKFLOW.md)，旧模板仅代表早期安排。

## 文件交了，为什么仍然判失败

[11 月 4 日初测](../../work/p6-orchestration/VERIFY-P6-20.md)的 48 组会话全部结束。18 组直接回答和闲聊都正确，30 组委派题只对 1 组。检查工具清单发现有工具，工具调用轨迹却表明主助手在自己干。复查还发现一次合并同时回退了角色提示和差异检查。[补丁 2f154c26e](https://github.com/CrepuscularIRIS/Hivebot/commit/2f154c26e)加上读取真实会话提示的独立断言。

到了 11 月 5 日，开发题中的小文件仍然容易被主助手视为顺手就能做的事。我们把“按快慢决定”改成[按是否改文件、运行命令决定](../../app/sdk/src/orchestration/routing-prompt.mjs)。下面只看主会话发出的工具调用，行号取自原始 JSONL。第一轮和第二轮同名文件在不同的运行目录里。

| 用户任务 | 第一轮 | 第二轮 |
|---|---|---|
| 两人份意面菜谱写入 pasta.md，再要求改成不含乳制品 | [846 行直接写，1704 行起自己改](../../work/p6-orchestration/evidence/D3-orch/rounds/r1/dev/raw/dev-attach-recipe-allergy-1.jsonl#L846) | [338 行创建成员，1186 行把追问发回原成员](../../work/p6-orchestration/evidence/D3-orch/rounds/r2/dev/raw/dev-attach-recipe-allergy-1.jsonl#L1186) |
| 把 CSV 转为 JSON，检查价格字段 | [223 行 write，272 行 bash](../../work/p6-orchestration/evidence/D3-orch/rounds/r1/dev/raw/dev-single-csv-json-1.jsonl#L223) | [342 行 create_bot](../../work/p6-orchestration/evidence/D3-orch/rounds/r2/dev/raw/dev-single-csv-json-1.jsonl#L342) |
| 写打包清单再读回来 | [129 行 write，147 行 read](../../work/p6-orchestration/evidence/D3-orch/rounds/r1/heldout/raw/single1-packing-1.jsonl#L129) | [236 行 create_bot](../../work/p6-orchestration/evidence/D3-orch/rounds/r2/heldout/raw/single1-packing-1.jsonl#L236) |

前两条是开发题，第三条是测试结束后选来说明结果的验收题。两轮各使用 30 组委派题和 6 组普通问答。正确委派从 3 组变成 28 组。两轮都没有误派普通问答。第二轮仍有一次停止失败和一次追加超时，保留在分母里。采集器也有修改，不能把差异全归给提示词。参见[独立复核](../../work/p6-orchestration/VERIFY-P6-22r2.md)和[本次离线复算](../../work/p10-product-polish/defense-2026/november.txt)。没有将子集当作整套 48 组通过。

## 从自建到集成的决定

11 月 1 日，首版要求一个 Bot 一条 DSH 会话，允许分别配置工具，暂缓 Computer Use。首日模板中，Opus 负责产品方案和前端，GLM 负责主会话派单、REA 分析和非界面实现等不同角色。后来发现，每追一处界面，还得补后端、权限和状态恢复。模板记录的是当时的安排，不能据此认定每单都有人工审批。

11 月 3 日，用户希望只说一次目标。Q-017 要求主 Bot 跨会话分工，成员只在收到、计划和有结果时反馈。[B41 会话](evidence/nov-chat.png)能说明成员可切换，[B22 看板](evidence/nov-board.png)能说明页面存在，两张图都回答不了谁接了任务。我们开始跟踪具体的委派和结果。旧项目有归档历史，不能假设所有旧对象都在当前 main。以上阶段按需求记录划分，没有推定 MVP2 的正式立项日。

| 当时记录 | 可复核的改动 |
|---|---|
| 归档 214016939，roadmap.md 第 5–9 行 | 0.78.1 多会话与工具市场。f485f4b12 测并发串消息，d326a48e8 测重启恢复。 |
| 归档 59ee9c867，work/QUESTIONS.md 第 177–180 行 | Q-017 进入 work/p6-orchestration/BRIEF.md。先修规格，再判断哪些功能还值得自建。 |
| [11 月 20 日试跑](../../work/integration-rebuild/TRIAL-RESULT.md) | Tobs 当时的 Web 冷启动不稳定。DS-Bot 0.3.8 的 Chief 调用了 list_bots 和 create_bot，[Atlas 写入后 revision 从 3 到 7](../../work/integration-rebuild/FEATURE-COMPARE.md#L83-L84)。随后[封存自建路线](https://github.com/CrepuscularIRIS/Hivebot/commit/4b922fde6)。 |
| 12 月 8 日的两次修复 | [权限不再放宽](https://github.com/CrepuscularIRIS/Hivebot/commit/63e56e275)，[插件不再接管 Chief](https://github.com/CrepuscularIRIS/Hivebot/commit/a8376d5cb)。当前两条日用路线均已停用 SuperAgent。 |
| [#161](https://github.com/CrepuscularIRIS/Hivebot/pull/161)、[#165](https://github.com/CrepuscularIRIS/Hivebot/pull/165)、[#166](https://github.com/CrepuscularIRIS/Hivebot/pull/166)、[#168](https://github.com/CrepuscularIRIS/Hivebot/pull/168) | Pstack 接分工，Local 4 交付，Windows 增加原生入口，Desktop 申请操作后返回群消息。 |
| [#169](https://github.com/CrepuscularIRIS/Hivebot/pull/169)、[#170](https://github.com/CrepuscularIRIS/Hivebot/pull/170)、[#171](https://github.com/CrepuscularIRIS/Hivebot/pull/171) | 原生桌面补齐部分工作流。悬停引用、追踪派工和对照文档版本都能在现有界面中完成。 |

## 一条任务经过谁

下图根据实现手工整理，GitHub 使用 Mermaid 渲染。开发时用的 AI 工具和产品运行时的角色分工是两件事。

```mermaid
sequenceDiagram
    actor User as 使用者
    participant Lead as Hive Lab 的 Lead
    participant Team as DS-Bot 群聊工具
    participant Bot as Pstack 的 Desktop
    participant CU as DSH 桌面驱动
    participant Win as 练习窗口
    User->>Lead: 发出群任务
    Lead->>Team: delegate_work
    Team->>Bot: 交给 Desktop
    Bot->>User: 请求访问指定应用
    alt 拒绝
        User-->>Bot: 拒绝访问
        Bot-->>User: 停止并反馈
    else 仅本次会话
        User-->>Bot: 允许
        Bot->>CU: 定位并操作目标
        CU->>Win: 点击一次
        Win-->>CU: 标题出现新编号
        CU-->>Bot: 读回标题
        Bot-->>Team: 回复编号
        Team-->>User: 群消息和任务记录
    end
```

图中画的是通用审批选择。视频先在私聊拒绝，再从群里发起独立请求。Lead 负责这个群的派工，Chief 是 DS-Bot 的组队入口。聊天、TEAM_TOOLS、审批机制和主体窗口归 DS-Bot，工具执行归 DSH。HiveBot 做角色接入、安装和自检、工作区与结果关联、界面补丁、回归验证。页面引用部分[保留了 Rakazo 的来源说明](../../integrations/rakazo/upstream/NOTICE)。仓库根目录的 [MIT](../../LICENSE) 不能概括所有依赖，分别参见 [DS-Bot 0.4.15](https://github.com/Fei-Craft/DS-Bot/blob/v0.4.15/LICENSE) 和 [Rakazo](../../integrations/rakazo/upstream/LICENSE) 的 Apache-2.0 条款。

## 截图和测试对照

[主线 f1b25fc6b 的运行环境、五个作业和复查命令](../../work/p10-product-polish/defense-2026/README.md)。所有截图来自项目及其回归，跨用例的图片不能拼成一次成功记录。

| 观察点 | 现场可以打开的证据 |
|---|---|
| 任务从执行到交付 | [进行中](evidence/live-turn.png)、[群结果](evidence/group-result.png)、[引用悬停](evidence/group-citation.png)、[Ubuntu 中文结果](evidence/zh-result.png) |
| 只批准本次会话 | Windows [私聊拒绝](evidence/direct-denied.png)、[成员等待](evidence/crew-member.png)、[回到原群审批](evidence/crew-consent.png)、[回执 HIVE-415771](evidence/crew-reply.png) 和 [Win32 断言](evidence/windows.txt) |
| 三分钟录屏 | Ubuntu [群内审批](evidence/film-consent.png)、[回执 HIVE-099674](evidence/film-reply.png)、[录制时间与断言](evidence/ubuntu.txt)。左上角红色练习窗在点击后变蓝。 |
| 模型和记忆 | [成员配置](evidence/model-member.png)、[群用量](evidence/model-usage.png)、[模拟 M4 限流](evidence/model-limit.png)。只重试 M4，未切换服务商。[自动记忆的反例](../../work/p10-product-polish/classroom/ai-hallucination-log.md)与[测试实现](../../integrations/windows-native/project_smoke.py)。 |
| 并发、幂等与回退 | [并发改稿](evidence/draft-conflict.png)、[恢复创建新版本](evidence/revision.png)、[插件恢复](evidence/patch-recovered.png)。会话清权从 1 到 0，第二次不再修改。程序退出后按 R 切回前一次成功安装，首次安装可打开原版。数据需要单独备份，文档回归无法证明整库迁移。 |

## 团队怎么判断做完了

我们用规格记录需求变化，开发者决定保留哪些行为。试用者把入口、操作和问题带回来。修复后从客户端看一次，再查窗口事件或存储结果。PR 的合并、自动检查、人工裁决、异组复查分别记录。没有署名的内容不代签。[补丁跟踪](../../work/p10-product-polish/classroom/mvp1-patch-list.md)和[后续清单](../../work/p10-product-polish/TODO.md)仍有开放项。

课程对照可参考 [VibeVibe 的功能测试和用户反馈](https://www.vibevibe.cn/zh/)、[Stanford CS146S](https://themodernsoftware.dev/fall2025) 和[中文课程仓库](https://github.com/ShouZhengAI/CS146S_CN)。这些是复盘参考，项目实际做过的事情以 Git、测试和当事人记录为准。
