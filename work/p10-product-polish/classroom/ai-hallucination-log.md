# AI 协作误判日志 · Local 3

记录已经复现的错误和需要拦截的推断。未观察到的现象不归咎于模型。

| 类型 | 原判断与反证 | 处理及防复发 |
|---|---|---|
| 测试假设 | 旧脚本用中文界面判断网关停服。新增中文超时用例已收到一次请求，零次请求的断言因此失败 | [语言和故障分别判断](../gateway-status/README.md)，复跑两条中文路径并核实重启状态 |
| 事件计数误判 | 假设 Electron 能上报三次显卡进程退出。[三次故障只收到两次事件](../desktop-recovery/before.txt)，Chromium 随后中止主进程 | 复核主进程的致命诊断与退出信号，限制为一次重启。[用真实子进程复测并核对草稿](../desktop-recovery/run.txt) |
| 分享脚本错误 | 断言整个测试只能出现一次带工具请求。实测建 Bot 后已有 3 次，发送后共 4 次，所有请求为 5 次。[日志](../share-in/run.txt) | 取预览前基数，复核发送增量与实际载荷，对另一条无工具请求不推断用途。[用例](../share-in/desktop.py) |
| 上游静态分析误报 | D02–D06 报告无入口。源码中的五个弹窗都存在，正则在类型字段分号处提前停止。[路由](../comparison/routes/README.md) | 先看声明和渲染分支，再实际操作。继续保留 Hivebot 的独立差距。 |
| 环境推断风险 | Windows 启动器通过模拟测试，Bash 回放仍因 CRLF 报错。[检出记录](../windows-local/checkout-eol.txt) | 分别检查 Git 字节、Windows 原生入口、WSLg 桌面和独立首次安装。补上双平台检出测试。 |
| 历史文档漂移 | [早期快照](https://github.com/CrepuscularIRIS/Hivebot/commit/4b922fde65374e8d3c83c549f266ae5697057bad)中的 SuperAgent 和旧 DSH 版本与当前构建不一致 | 文档入口写明适用版本。对照[构建日志](../share-in/checks.txt)与 [T 模式建队代码](../../../integrations/windows/team.mjs)，旧结论只用于历史复验。 |

禁止从模拟结果推断真实计费、把账号名当作模型归属、凭按钮存在报告完成，或替验收组作签字结论。
