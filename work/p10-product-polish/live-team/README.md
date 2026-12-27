# 已有 Pstack 团队接入 Hivebot

2026-12-27 · Linux x64 · DS-Bot 0.4.15 · DSH 0.3.0-rc.5 · Poteto Wish 本地修订 c230a27

## 日常使用

从原来的 DS Bot 图标启动。打开 **设置 → 模型 → Pstack · 当前项目分工**。已有项目团队会显示实际成员，省去新建 Hive Dev 的步骤。新增的 Desktop 出现在原来的两个项目群，可以直接点名。原有对话、角色提示词和项目目录继续使用。

| 成员 | 任务 | 实际模型及来源 |
|---|---|---|
| Lead、Scout、Verify | 统筹、代码定位、复验 | OpenCode Go · DeepSeek V4.1 Flash |
| Plan | 主笔方案，拆解依赖 | Kimi API · K3.1 Pro |
| Build | 实现和测试 | 智谱 API · GLM-5.4 |
| Desktop | 桌面操作和界面核对 | OpenCode Go · Hy4.1 Flash，模型 ID 为 `hy4-flash` |
| Expert | 复杂问题、第二方案、评审 | MiniMax API · M4 |

DS-Bot 提供团队、权限和电脑操控审批，DSH 执行模型请求。Poteto Wish 提供 Pstack 与项目成员规则。Hivebot 适配角色显示、路由、插件和隔离桌面。没有加载 SuperAgent。按成员绑定模型，Lead 仍负责接收群消息。需要指定执行者时直接点名。

![隔离副本的 Desktop 模型行](desktop.png)

## 冲突与处理

- 复用 Pstack Flow v1 的目标、任务和技能包。保留原有项目 Build 加入限制，其他目录继续经过原有权限检查。Desktop 使用 `ptc`、`pstack-dev` 和 `workspace-write`，没有自动开启电脑操控或扩大审批。
- DS 与 HY 共用原有两条 OpenCode Go 引用和冷却状态，Scout 顺序相反。Kimi 保留双密钥与思考参数，GLM 保留三密钥及每条每分钟 60 次的本地限制，M4 使用独立引用。模型开始输出后不换密钥重播。配置里只新增 HY 对既有引用的使用。
- 截图写入当前工作区的 Hive Desk，摘录和侧栏状态写入桌面应用数据目录下的 Hivebot。可选主题和动效只补缺失文件，保留用户开关。
- [私有适配工具](../../../integrations/rakazo/wish/) 依赖已装的受支持版本和所有者本地的 Poteto 工程。匹配失败即停止。不能把生成的本地应用、授权目录、聊天记录、凭据或备份放进分发包。新安装使用[独立建队说明](../model-routing/README.md)。

## 验证与回退

[测试输出](tests.txt) · [校验值](SHA256SUMS)。构建阶段 728 项通过，Linux 跳过 Windows 内核探测，空目录启动和重启通过。Linux 插件 155 项、Poteto 37 项、项目授权和密钥 9 项通过。用隔离副本打开模型设置，确认 9 个成员，截图保存到指定工作区，摘录保存在独立目录。日用实例重启后检查原有 8 个成员、2 个群、30 条旧会话选择及各项权限。新增 1 个成员和 1 条选择。DSH 登录会新建设备授权记录，独立核验全部 API 引用和原登录记录。

在仓库根目录，用 Node 24 复查。`APP` 指本地合并版，`BEFORE` 指离线备份里的原数据目录。最后一条适用于迁移刚完成、未开始新工作的时间点。

```bash
HIVE_SANDBOX_TEST=1 node --test integrations/rakazo/*.test.mjs
node integrations/rakazo/wish/check-routes.mjs "$APP"
node integrations/rakazo/wish/check-state.mjs "$APP" "$BEFORE" "$HOME/.ds-bot" --after-login
```

回退前退出桌面，确认两个锁消失。先另存当前数据和 Shell 目录，避免丢失切换后的新对话。把冷备份中的 `profile`、`shell` 和 `original-start` 分别还原到原数据、桌面 Shell 和启动器路径，保留文件权限。旧应用目录没有改动。启动后核对原团队和会话。Hive Desk 新生成的文件单独保留。

本轮没有向厂商发送真实模型请求，没有验收 Windows 原生桌面、自动操作任务或长期稳定性。
