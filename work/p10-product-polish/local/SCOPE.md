# 2026-12-26 · 本地优先验收范围

上轮的 550 条 RPC 混合了帐号、云服务和客户端功能，不用作本轮分母。参考 [Rakazo PRODUCT.md](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/PRODUCT.md) 和同提交的 apps/web/src/pages/shell。以不登录 Rakazo、不开外部服务的本机工作流为界。

| 样本 | 已有入口 | 本轮要核对 |
|---|---|---|
| computers/computer-view | DS-Bot 驱动与设置 | 实时桌面、人工控制、归还、导出、截屏 |
| computers/use-computer-controls | 驱动已单测 | 排他、超时、停止、失效、独立桌面下真实 CU 操作 |
| side-panel | 文件、终端、浏览器 | 在同一入口打开并核对操作结果 |
| sidebar | 聊天、动态、搜索、固定 | 归档、稍后提醒、恢复与持久化 |
| chat | 私聊、群聊、气泡、审批 | 查找、引用、媒体标注、反应、收藏 |
| bots | 原生团队与 Pstack | 成员工具、记忆、调度、进度与待办 |
| views | 本地预览 | 笔记、看板、导出、持久化 |
| 安装 | Linux 沙箱 | 空 HOME、无密钥演示、旧版回退、产物与权限检查 |

不接入外部账号、远程电脑、云同步、电话、支付和托管服务。现有的模型提供方、连接器和浏览器沿用 DS-Bot，用户自行决定是否连接。专用显示器的测试不能代替用户桌面、Windows 或多用户权限验收。

## 本轮结论

按演示时可独立检查的 20 个场景拆分，10 项在下列范围内跑通，6 项只覆盖部分操作，4 项尚未实现或证明。这个计数只描述抽样场景，不能折算为 Rakazo 源码或功能迁移百分比。对照实现包括 [电脑控制](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/computers)、[指点提问](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/point-ask) 和 [会话侧栏](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/sidebar)。

| 序号 | 结果 | 验收场景 | 来源与证据或剩余工作 |
|---|---|---|---|
| 01 | 跑通 | 打开本机实时桌面 | Hivebot [画面](board.png) |
| 02 | 跑通 | 从 DS-Bot 窗口接管、点按、键入、归还 | Hivebot + DS-Bot [暂停](pause.png) / [归还](resume.png) |
| 03 | 跑通 | CU 直接操作非浏览器应用 | DS 内置驱动 + Hive Desk [重启后新增任务](direct.png) |
| 04 | 跑通 | 建任务、推进三列并重启保留 | Hivebot [重启画面](restart.png) |
| 05 | 跑通 | 保存笔记并核对中文原文 | Hivebot [中文](chinese.png) |
| 06 | 跑通 | 截图、导出、文件面板阅读 | Hivebot 导出 + 原生 [预览](preview.png) |
| 07 | 跑通 | 在命令行核对工作文件 | [桌面内终端](terminal.png) / [DS 终端](files.png) |
| 08 | 跑通 | 稍后显示、归档、重启恢复 | Hivebot [稍后](snooze.png) / [归档](archived.png) / [恢复](restored.png) |
| 09 | 跑通 | 团队与群工作目录持久化 | #85 [回归输出](legacy.txt) |
| 10 | 跑通 | 工作中进入动态、结束后移除 | DS 原生状态 + Hivebot [回环回归](legacy.txt) |
| 11 | 部分 | 指点提问、媒体标注 | 已测红圈和[路径草稿](ask.png)。缺通用图片编辑、模型读图和追问验收 |
| 12 | 部分 | 收藏、引用、反应、搜索 | [摘录落盘](clips.png)，DS 原生引用与反应可复用。缺完整跨会话导航和媒体收藏 |
| 13 | 部分 | 浏览器与工作区联动 | [打开 DS 浏览器](browser.png)，未做登录快照、版本冲突保护 |
| 14 | 部分 | 审批、记忆、扩展与能力开关 | 复用 DS 设置。未验证所有作用域和撤销组合 |
| 15 | 部分 | 定时任务和日历 | 复用 DS 调度，有独立本地日历。尚未统一，缺观察触发、过期与错过补跑验证 |
| 16 | 部分 | 子代理执行 | 保留 Pstack 和原生分派，[37 项测试](pstack.txt)。未覆盖取消、迟到结果和父会话继续响应的组合 |
| 17 | 未验收 | 真模型自主操作、人工接管中拒绝、归还后重看屏幕 | 需用接收方模型和真实工具调用记录验证，驱动直调不能替代 |
| 18 | 未实现 | 按 Bot 并发私有桌面与按需回收 | 当前仅一个共用显示器，接管开关作用于整个团队 |
| 19 | 未实现 | 本地页面和产物的版本历史、比较与恢复 | 已有独立导出文件，无版本管理 UI |
| 20 | 未验收 | Windows 桌面与本机宿主访问授权 | Linux 使用专用显示器。Windows CI 只跑可移植部分，不接管用户日用桌面 |

优先顺序为 17 → 18 → 13 → 20。原始 20 轮模型主路径、故障恢复矩阵、两平台新人安装计时和交叉签字仍独立待验收。
