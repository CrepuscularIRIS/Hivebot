# Hivebot Local 4 后续计划

2026-12-28 · Windows 原生开发已恢复。以下旧表保留为历史快照，本轮优先级与范围见 [P0 / P1 跟踪表](windows-native/GOAL.md)。

2026-12-27 · [PLAN](PLAN.md) · [两个 P0 的实测](local4-p0/README.md) · [原表](comparison/TRIAGE.md) · [增量与路由](comparison/routes/README.md)

本轮到两个 P0 为止。以下条目只排期，不启动开发、远程服务或新 Goal。保留 DS-Bot 原生会话、审批与工具，优先沿用现有 Pstack 和 continual-learning。核对基线为原表 88 项加增量 8 项，86 项有局部证据，10 项待核，完整签收 0 项。下表按场景归类，重复出现的证据不增加总数。

## P0 仍需签收

- [ ] **Windows 原生试用**。[独立记录](windows-native/README.md)。使用已有 DS Bot 0.4.15 团队，在 Windows 11 上复核 Hive Dev、历史消息、五条真实路由、外部 API 状态和授权撤销。原生桌面与 WSL 交付分别统计。

- [ ] **Windows 11 交付与稳定性**。在可登录的干净 x64 机器由新用户计时，验证从 Git 和 ZIP 安装、更新失败重试、回滚、卸载恢复。实点三栏及窄屏、中文输入、通知、原生窗口预览与取消、剪贴板贴图、接管和拒绝。核对重启、引擎故障、断线恢复及 20 轮状态。另验原生操作的逐次授权与撤销，不能用 WSLg 画面代签。
- [ ] **真实派工和费用**。独立验收人复核五条模型路径、群目录、退回重做、重启后的记忆隔离、重复投递、错误恢复与插件共存。用各服务商同时间窗的脱敏账单核实套餐及计费主体。保留 key 错、网关停、断网和版本不符四类故障的双端截图。

## P1 优先补齐本机工作流

| 待办 | 已有参考 | 完成时需看到 |
|---|---|---|
| [ ] 每个 Bot 独立电脑、共享工作区 | [Hive Desk](agent-cu/README.md)、[多空间](spaces/README.md) | 两个成员并行操作，窗口、剪贴板与权限互不串用。仅指定目录共享，撤销和重启后仍有效 |
| [ ] Dashboard 完整操作和 Pages 协作交付 | [路由 D21–22](comparison/routes/README.md)、[分享](reply-pages/README.md) | 从看板操作任务、回到原会话、编辑页面、处理版本冲突、分享与撤回，验证无权访问分支 |
| [ ] 插件市场、多账号授权与自动更新 | [模板](template-share/README.md)、[授权](organization-vault/README.md)、[更新](local-3/README.md) | 安装、停用、冲突提示、每个账号授权与回调隔离、吊销、更新失败自动保留前一版。复核 D02–06 与 oauth-returns |

## P2 体验与跨端

- [ ] 全局屏幕指点、动效和子 Agent 进度。对照[已有局部指点](live-settings/README.md)，核对多屏缩放、退出、减少动效、子任务失败归属和回到对应会话。
- [ ] 手机、远程同步与通知。对照[配对](phone-pairing/README.md)及 D14–22，先核对现有 DS-Bot 客户端能复用的部分。两端离线、重连、冲突和撤销后不得重复投递。核对 sign-in-other、messaging、admin。
- [ ] 复核上游公共网站首页与 404（public-pages），与协作页面分享分别记账。邮件、日历、集合、侧聊及其他局部证据按原表复验。

## 暂缓，未承诺上线

- [ ] calls、meetings、voice-settings 及其他多媒体扩展。
- [ ] billing、wallet、支付和商业订阅。这里指新增商业功能，现有模型的用量对账仍属于 P0。

跨端功能、付费操作和自动更新需另行确认范围。验收以新环境记录、脱敏日志或截图、PR 审查和独立复查为准。
