# HiveBot 软件工程期末答辩

从群里交代一件事，到确认一个窗口真的收到了点击，中间发生了什么？

**[下载 PowerPoint](HiveBot.pptx?raw=1)　[下载离线网页](index.html?raw=1)　[三分钟连续录屏](evidence/HiveBot-180.mp4?raw=1)**

下载后打开。网页支持左右键、目录跳转、V 播放、Esc 退出视频和全屏显示。“查原文”需要联网。PPT 第 9、10、16 页在放映时点击画面播放，备注里有讲解和原始资料。公开版本只写分工，开发由一人负责，五人参与测试与反馈。

![从动态定位群聊和代码引用](evidence/zh-preview.png)

## 十分钟讲什么

| 时间 | 页 | 讲到哪一步 |
|---|---|---|
| 0:00–1:00 | 1–2 | 把任务说一次，能否找到谁接了、交了什么？ |
| 1:00–4:00 | 3–6 | 看自建客户端、切换基座的试跑数据和并发改稿。程序回退和文档恢复各自解决什么问题？ |
| 4:00–6:00 | 7–9 | 一个否定词险些丢失，旧启动入口让侧栏看起来没更新。播放 [36 秒 Pstack 派工实录](evidence/Hivebot-zh.mp4)。 |
| 6:00–9:00 | 10 | 连续展示私聊拒绝、另发群任务、只批准本次会话、核对新编号、清理权限。若选现场操作，按[练习窗步骤](../../work/p10-product-polish/windows-native/START-HERE.md#bot-practice)操作，录屏留作备份。 |
| 9:00–10:00 | 11 | Windows 11 还缺哪些证据？暂缓哪些需求？ |
| 10:00–15:00 | 12–17 | 问答备查。包括 Windows 事件、模型限流、Git 历史、CI、[旧版 Linux 看板](../../work/p10-product-polish/local/style/preview.mp4)和分工。 |

## 最早只是想复刻 Grok Bot

11 月 1 日，首版要求一个 Bot 一条 DSH 会话，允许分别配置工具，暂缓 Computer Use。开发者回忆，最初用 Claude 搭客户端，用 GLM 辅助分析旧版行为。后来发现，每追一处界面，还得补后端、权限和状态恢复。模型分工来自当事人回忆，提交只能证明当时的规格和代码。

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
