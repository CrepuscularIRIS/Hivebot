# MVP1 AI 幻觉日志（课堂选例）

| AI 或文档曾经怎么说 | 怎么发现问题 | 已采取的修正及其边界 |
|---|---|---|
| “第 7–10 轮合并后 fresh-boot 在 0.4.7 上通过。” | 默认试验目录实际取了 0.3.8，输出缺基座版本；原生提示长度与工具数也对不上。 | 六份证据改标 0.3.8；补版本守卫，在 0.4.7 复跑。复核时读日志首尾、包摘要和提交。[更正 PR #24](https://github.com/CrepuscularIRIS/Hivebot/pull/24) · [正确与错误基线对照](../evidence/m1-version-gate-2026-12-08/README.md) |
| 将重启后 Chief 带上插件编排工具当成预期，推导出“首启也应装饰 Chief”。 | 首启和重启后实际模型请求的提示、原生工具及插件工具发生变化；旧构建还向主会话投了卡。 | 修正主会话所有权，插件只记账；用旧构建使 A6/A7 失败，用新构建复跑核实。[判定实验与负向对照](../evidence/m1-chief-native-2026-12-08/README.md) |
| 用状态接口的 activity 为空推断“用户看到 worker 卡住了”。 | Linux 虚拟显示的真实 worker 页有计时状态行、停止键和侧栏工作指示。前两次截图时 worker 已空闲。 | 改成在任务运行中截图，同时核对结果尚未落盘；保留失败尝试和观察时刻。[截图与判据](../evidence/m2-idle-look-2026-12-08/README.md) |
| 从 Linux 的 resources/app 目录推断 Windows 也能按这个布局发现版本与 Node。 | 官方 Windows 0.4.7 把应用放在 resources/app.asar，自带 node.exe 在 primary-runtime/dependencies 下。在 Windows 11 上按原路径找不到已安装的应用。 | 改读可执行文件的版本信息并定位官方运行时，用干净 Win11 和 GitHub Windows runner 复验。[安装与复验记录](../evidence/m4-windows-2026-12-09/README.md) |

这些例子取自开发者的实验、变更和自我更正。外组请补一条现场观察，写下原判断、反证、受影响的 AC 和复查签名。团队规则见[CLAUDE.md](../../../CLAUDE.md)。
