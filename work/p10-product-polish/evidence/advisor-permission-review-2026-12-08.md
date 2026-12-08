# 方案顾问意见：插件对会话权限的处理（2026-12-08，goal 第 2 轮）

来源：consult_task（entry=understand，scope=code）。下面按原意摘录顾问的结论与清单（不是逐字稿），最后一节是采纳情况。

## 结论（CONTINUE）
- sessions.ts 的 ensure() 里一行 ctx.permissionPresets.set(session, 'danger-full-access') 同时放宽了 Chief 和插件 worker。方向：插件对两种角色都不再调 permissionPresets.set，worker 走 profile 默认（workspace-write + ask），放宽只能通过显式配置键且默认关闭。
- 三个必须补的环节：(a) 断言成对读 (sandbox, approval)。DS-Bot 会把 danger-full-access 且审批不是 never 的组合归一化成 workspace-write（ds-bot local-agents/index.js:112），只读沙箱字段会把「界面显示 Workspace、实际全权、审批 never」判成通过。(b) 会话跨重启保留选择、workerSessionId 由 ticketId 派生，删掉 set() 对旧 home 无效，要做一次性迁移。(c) 先确认 cordis.patch.yml 的 ROUTER_PRESET / WORKER_PRESET 自身没有 sandbox / approval 字段。

## worker 的默认值与越界写入
- B3（workspace-write 加审批 never）排除：预设把沙箱和审批捆在一起，没有这一挡；绕过预设直接调 API 会和 DS-Bot 自己的归一化打架；「不问直接放」的最坏情况是静默越界，比卡住更糟。
- worker 是无界面的，越界写入撞上 ask 可能没人应答。处置不是放宽权限，而是把阻塞变成工单上的可见状态（写明「需要写某个路径，被沙箱拦下」），并给一条明确的放行路径：把目标目录注册成该会话的 extra folder（DS-Bot 已有），不是放开整个会话。
- 配置键 permissions.worker 取 inherit（默认）或具体预设名；写成非法预设名必须启动告警并保持 inherit，绝不静默落回全权。

## 生效值怎么读、怎么断言
- 真源优先级：活的 policy / presets，其次会话持久化文件，最后才是界面显示。DS-Bot 自己用 policy.resolve({session}).mode 和 presets.current(session) 判权限。插件应把这两个结果暴露到 /orchestrator/api/state（主会话和每个 worker 的 {sandbox, approval}），判据脚本读它。会话文件只用来证明跨重启保留。
- 三个时点：A5a 启动后 60 秒内读主会话与 worker；A5b 引擎重启后再读，逐字段相同；A5c Chief 换段重绑后再读，绑运行时当前认定的主会话。
- 负向用例按变异做，不按「删键仍通过」做：变异 1（必须有）把 set 加回去，A5 必红；变异 2 配置键写成 danger-full-access，必红并打印可读原因；变异 3 写成不存在的预设名，告警或显式失败。PLAN 的 AC-4「删掉权限键时断言必须失败」字面有歧义，要写死一种。

## 反例
- 旧 home 不会自动修好：一次性迁移，证据要用旧版本建的 home 升级后跑 A5。
- 预设层可能自带全权：先查 cordis.patch.yml。
- 换段重绑后旧段可能还挂着全权，且仍被某个监听或接口持有。
- 第三类会话：非插件会话的权限与工具集不能变。
- 子会话继承父会话的预设；把 worker 设成全权，它的子会话也全权。

## 最小可测标准
1. 静态：ensure 里 permissionPresets.set 零命中；预设不含 sandbox / approval。
2. 单测：带假 ctx 的会话测试覆盖角色、配置、会话存在性，能捕到「再次 set danger-full-access」。
3. 运行时：A5a、A5b、A5c 成对断言，live 值与持久化文件逐字段一致。
4. 负向：变异 1 必红；变异 2、3 红或显式失败。
5. 可见性：一次越界写入实验，工单里出现可读的状态，不是静默挂死。
6. 迁移：旧 home 升级后 A5 仍绿。

## 我的查证
- app/superagent/cordis.patch.yml 的两个预设（dsh-superagent-worker-preset、router 预设）里没有 sandbox / approval 配置，只有 bash-sandbox 这个执行器插件。
- DS-Bot 的默认预设（dsh-base/cordis.patch.yml）：read-only = (read-only, ask)，workspace-write = (workspace-write, ask)，danger-full-access = (danger-full-access, never)；沙箱默认 mode 取环境变量 DSH_PERMISSION_MODE，没设就是 workspace-write。
- DS-Bot 的权限模型（ds-bot/src/host/permissions.js）：每个 Bot 有自己的 permission，Bot 发言的每个会话都会被设成它；没设的 Bot 保持 DSH 默认。只有用户能改（roster.js：Only the user can change approval and sandbox settings）。
- DSH 的审批策略只有 ask 和 never；never 的含义是「不问、也不批」，不是「不问、直接放」。
