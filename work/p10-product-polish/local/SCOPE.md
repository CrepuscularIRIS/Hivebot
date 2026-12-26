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
