# M1 · 插件不再放宽会话权限（AC-4；2026-12-08，goal 第 2 轮）

基线：DS-Bot 0.4.7（同 m1-headless-engine-2026-12-08）；模型网关 127.0.0.1:4001，模型 glm-5.3-flash；Linux x64。顾问意见见 ../advisor-permission-review-2026-12-08.md。

## 改了什么
- app/superagent/src/app/sessions.ts：ensure() 不再执行 permissionPresets.set(session, 'danger-full-access')。两种角色都不碰会话权限：主会话归 DS-Bot 和用户管，worker 跟 profile 的默认（DS-Bot 里是 workspace-write + ask）。
- 旧版本留在会话上的全权收回一次（settlePermissions）：worker 一律收回；主会话只在 DS-Bot 没给这个 Bot 设过权限时收回（bot/state.json 的 bots 条目里没有 permission）。
- /orchestrator/api/state 多一块 permissions：{ default: {preset, sandbox, approval}, sessions: [{sessionId, role, decorated, preset, sandbox, approval}] }。实时值读 ctx 的 sandboxPolicy.resolve 与 approval.effectivePolicy；decorated 表示插件已经把提示词和工具挂到这个会话上。
- 新单测 app/superagent/tests/b-permissions.spec.ts（13 条）：收回判定、读 DS-Bot 的 Bot 权限、收尾逻辑、读数、源码守卫（src 里不得再有把会话设成 danger-full-access 的代码）。
- scripts/fresh-boot.sh 加 A5；scripts/health-check.sh 加 [5/5 权限]，Chief 会话权限不是 profile 默认时 RESULT 不算健康。

## 结果
| 检查 | 结果 | 文件 |
| --- | --- | --- |
| fresh-boot.sh，修好的版本，空 home | exit 0，98 秒；A5 OK：Chief = workspace-write/ask = profile 默认 | fresh-boot-fixed.txt |
| 变异 1：把旧的那一行加回去再跑 fresh-boot | A5 FAIL：Chief = danger-full-access/never，exit 1 | fresh-boot-mutant-old-line-re-added.txt |
| 变异 1 在单测层 | 源码守卫变红（vitest 1 failed） | unit-mutant.txt |
| 旧 home 升级：同一个 Chief 会话 session-4e8d02f2… | 升级前 danger-full-access/never；重装修好的版本并重启后 workspace-write/ask | old-home-before-real-reinstall.txt、old-home-after-reinstall.txt |
| 单测全量 | 18 个文件 103 条全过；typecheck、build 通过 | unit-suite.txt |

变异 1 的那条输出同时证明了两件事：旧代码在首启这一轮就会把 Chief 的会话放宽成全权（那时 Chief 还没带上插件装饰）；新加的断言抓得到。

## 这一轮查出来的三件事（都没在本轮修，记在 PLAN §6）
1. **首启时 Chief 不带插件的提示词和工具，重启后才带。** Runtime 换段重绑是「先 ensure、后提交 masterId」，decorate() 按 masterId() 判断角色，那一刻它还指向旧段，新的主会话被当成无关会话、什么都不挂。调试日志（first-boot-trace.txt）：rebind 的 ensure 正常返回，但读数里 Chief 的 decorated 一直是 false；重启后 true。
2. **把第 1 条修掉之后 A4 反而失败。** 修法（ensure 把角色显式传给 decorate，补丁存为 decoration-fix-deferred.patch）让 Chief 首启就带上装饰，于是：Chief 收到的那条人类消息被插件记成 trigger，几秒后一张 candidate 卡回灌进同一个会话；Chief 改用 orchestrator_route 开插件工单，插件 worker 把文件写在工单目录，DS-Bot 工作区里没有 boot-check.txt，180 秒后 A4 判失败（fresh-boot-with-decoration-fix.txt：A5 OK、A3 PASS、A4-worker FAIL）。会话记录里工具调用顺序是 list_bots → orchestrator_route → orchestrator_reply。所以这条必须和「本地消息不回灌」（AC-2）一起改，补丁本轮不合并。
3. **重跑安装器不会更新已经装着的插件文件。** 源码变了、.source-sha256 也记成了新摘要、输出也打了 installed，但 node_modules/dsh-superagent/lib/index.js 还是上一次的（实测：暂存副本 sha256 7192c98a…，已装副本 62d4b063…）。原因在 pnpm：file: 目录依赖的说明符没变，pnpm add 认为已满足，不重新拷贝。先删掉 node_modules/dsh-superagent 再跑就正常（old-home-after-reinstall.txt 就是这么做的）。

## 没做
- A5b（引擎重启后）、A5c（Chief 换段重绑后）两个时点的权限读数。
- worker 越界写入的可见化实验（被沙箱拦下时工单上要看得见，不能静默挂死）。
- 配置键 permissions.worker 与 extra folder 放行路径：等越界写入实验说明确有需要再加。
- live 值与会话持久化文件逐字段比对。
