# M3：启动后的两处收敛（2026-12-08，第 6 轮）

基线：DS-Bot 0.4.7 AppImage（sha256 9b6162a6e42b1505…）、内嵌 DSH 0.2.2-rc.5、网关 127.0.0.1:4001 上的 glm-5.3-flash、Linux x64、无界面引擎（`scripts/engine-host.mjs`，与桌面壳同一套启动方式）。全部在本机实走。

## 现象

1. 「先装增强包、再第一次启动 DS-Bot」的首启（Windows 一键流程就是这个顺序）：DS-Bot 在引擎起来约 1.6 秒后才建 `bot/` 目录，插件初始化时监听装不上，只能等 60 秒巡检补装。实测 Chief 出现后插件 57.8 秒才绑上，这期间 `health-check.sh` 报 `bind=DRIFTED`。README 写的 Linux 流程（先启动一次再装）不受影响：Chief 出现后 0.3 秒绑上；重启后 3 毫秒。
2. `health-check.sh` 自己问「Chief 在不在」的那一下才让 DS-Bot 生成 Chief；它紧接着读插件状态，把绑上前的几百毫秒报成「绑定漂移」。
3. Chief 换过一段（`/new-part`）之后，`health-check.sh` 拿 bot id 去比插件的 masterId，永远报漂移，退出码 1。
4. 评估进行中时进程退出（升级、崩溃、直接退出应用）：重启后这条评估还占着会话线程，要等 120 秒截止时间才重判；这期间同一会话的新消息在插件库里只能排队。

## 根因

- `dsBotStateWatcher` 的 `ensure()` 在目录不存在时装不上，错误被吞掉，只有 60 秒巡检会再调它。
- `health-check.sh` 只读一次，而且比较对象用错：插件的 masterId 跟的是 Chief 当前的会话段，不是 bot id。
- 评估跑在内存里（`MasterAssessor` 的读缓存、effects 句柄），进程一退就没人会给它结论；`Evals` 只在截止时间到点时才把它重排（`expire`）。

## 改动

| 文件 | 改了什么 |
|---|---|
| `app/superagent/src/app/master-id.ts` | `dsBotStateWatcher` 装不上时每 250 毫秒重试，连续 240 次不行才停，下一次 `ensure()` 重新开始；`close()` 后不再重试 |
| `app/superagent/src/core/evals.ts`、`engine.ts`、`app/runtime.ts` | 新增 `Evals.requeueInterrupted()` 与 `Engine.resumeInterruptedEvals()`；插件构造时、引擎对象刚建好就调用（处理循环还没建出来，本进程不可能有自己刚开的评估），把进行中的评估放回队列（不算超时，超时计数清零） |
| `scripts/health-check.sh` | 绑定读数最多等 10 秒；比较对象改成 Chief 当前的会话段；权限读数取 master 那一条 |
| `scripts/fresh-boot.sh` | A1.5 之后、启动引擎之前删掉 `bot/`，让每次回归都按「先装后首启」的时序跑；A2.5 从 Chief 出现起计时，超过 10 秒没绑上判失败 |
| `app/superagent/tests/b-resume-evals.spec.ts`（新）、`tests/b-rebind-scheduler.spec.ts` | 6 条用例：重排后新进程立刻评估、不重排时新消息被挡、重排不算超时、没有进行中评估时不动、目录晚出现时自动装上、重试到上限就停 |

## 证据

| 文件 | 结果 |
|---|---|
| `bind-latency-before-fix.txt` | 旧实现、`bot/` 晚于插件初始化出现：Chief 出现后 **57,809 毫秒**才绑上 |
| `bind-latency-normal-flow.txt` | 旧实现、README 的流程：首启 318 毫秒，重启 3 毫秒（所以 Linux 教程流程里看不出问题） |
| `fresh-boot-047.txt` | 改后完整回归：exit 0；A2.5「bound 259ms after Chief appeared」；A3、A4、A5、A6、A7 全过 |
| `fresh-boot-old-watcher-mutant.txt` | 把 `master-id.ts` 换回旧版的构建跑同一份回归：A2.5 FAIL（已装入口的摘要与变异构建一致）。**输出文件里没有留退出码行**，exit 1 是按 `fresh-boot.sh` 的逻辑（A2.5 FAIL 即退出 1）写的，没有原始输出支撑；以后重跑时补 |
| `health-check-after-engine-start-rotated-home.txt` | 引擎刚起来就查，而且这个 home 的 Chief 已换过一段：`bind=CONSISTENT`、权限 OK、全链健康、rc=0，用时 212 毫秒 |
| `stale-eval-upgrade-fixed.txt` | 旧版本 a6e2ed46 在评估进行中被退出 → 装新版 → 重启：**44 毫秒**重判完；Chief 空下来后新发的话 362 毫秒记账 |
| `stale-eval-upgrade-without-fix.txt` | 同一场景，构建里去掉启动时重排这一行：**105,904 毫秒**后才重判 |
| `vitest-all.txt`、`vitest-startup.txt`、`pytest.txt` | 插件单测 20 个文件 119 条全过；`scripts/tests` 52 条全过 |

## 复现

- 绑定延迟：`scripts/bind-latency.sh`（先启动再装）与 `scripts/bind-latency-2.sh`（启动前删掉 `bot/`）；探针是 `scripts/bind-latency.mjs`。这两个脚本写死了 `DSBOT_TRIAL=/tmp/bot-demo-047`，并且调用的是 `/tmp/bot-demo-047/bind-latency.mjs`——复跑前要先把探针拷到那里，或改掉路径。
- 升级场景：`scripts/stale-eval-upgrade.sh <新插件源码目录> <标签>`。它先用 `git archive a6e2ed46` 构建旧版，装上、发一句要派活的话，等插件库里出现进行中的评估就退出引擎，再装新版并重启计时。`bot-idle.mjs` 用来等 Chief 空下来。
- 换段后的读数：`scripts/rotate.mjs <地址文件>`（调 `new-part`），再跑 `scripts/health-check.sh`。
- 变异：`scripts/` 之外，旧监听的构建是「新源码 + HEAD 版 `src/app/master-id.ts`」，去掉重排的构建是把 `runtime.ts` 里那一行调用改成不调用。

## 合并后回测（main=8d49caa4，PR #13 的合并提交）

- Windows 增强包重新构建：exit 0（包里的插件是构建时打进去的，所以插件源码一变就要重打）；`verify-overlay-linux.sh` pass=81 fail=0（`verify-overlay-linux-post-merge.txt`）。
- `fresh-boot.sh`：exit 0，103 秒，A2.5「bound 258ms after Chief appeared」，A3 / A4 / A5 / A6 / A7 全过（`fresh-boot-post-merge-047.txt`）。
- pytest `scripts/tests`：52 passed。

## 顺带看到的 DS-Bot 行为（上游，本轮没动）

- 引擎重启后，DS-Bot 自动续跑被打断的 turn：往会话里插一句「DeepSeek Harness restarted while you were working on this…」让模型接着做。同一个 TEAM_TOOLS turn 被重启打断 3 次后不再自动续跑（日志：`stopped auto-resuming TEAM_TOOLS … after repeated restart interruption on turn 3`）。
- 在一个 10 分钟内被重启 6 次的 home 上，Chief 仍能正常回答（新一轮 18 秒跑完），但 `/new-part` 一直被拒：「Wait for the current turn to finish before starting a new part」，原因没有查，排进 PLAN。`scripts/answer-probe.mjs` 是这次检查用的探针。
- 每个 Bot 一条连续会话：它忙着时后发的话先排队，等这一轮说完才进会话，插件的记账时间跟着变晚（`scripts/startup-race.sh`：启动后 0.3 秒到 15 秒各发一句，6 句全部记到）。这是 DS-Bot 的行为，不是插件丢消息。

## 没做的

- 这一轮全用无界面引擎，没有在桌面界面里重走。
- 「`/new-part` 被拒」的上游现象没有定根因。
- Windows 增强包里的插件是构建时打进去的，这次插件源码变了，包要重新构建；合并后回测时一起重跑 `verify-overlay-linux.sh`。
