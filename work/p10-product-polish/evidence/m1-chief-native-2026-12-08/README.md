# 证据：Chief 会话归 DS-Bot 和用户管，插件只监听（M1 · AC-2）

- 日期：2026-12-08。基线：DS-Bot 0.4.7（Linux x64 AppImage，sha256 9b6162a6…ef0），Hivebot main a6e2ed46 + 本 PR 的改动。
- 现象（读 Chief 会话文件里的 system/message 与 request/header，不看界面）：

| 状态 | 系统提示 | 工具 | 插件投进会话的消息 |
|---|---|---|---|
| 首启的 Chief（旧版插件） | 19,801 字，DS-Bot 原生（人设、How your Bot team works） | 51 个 | 首条人类消息后 1 张 candidate 卡 |
| 引擎重启后的 Chief（旧版插件） | 41,907 字，以 [dsh-superagent prompt revision 开头；Chief / Main Bot / Bot team 出现 0 次 | 49 个：bash、write、edit、grep、web_search、schedule_* 等 16 个被收走，另挂 14 个 orchestrator_* | 1 张 |
| 任意一次启动（本 PR） | 19,801 字，原生 | 51 个，原生 | 0 |

- 根因：`src/app/sessions.ts` 的 `decorate()` 把「主会话」一律当成插件自己的 orchestrator——`systemPrompt.section({ complete: true })` 整段替换、`tools.restrict` 收窄、挂编排工具；而 `src/policy.ts` 的 `gate()` 对本机 owner 默认放行且强度 explicit，不受 observe 约束。
- 改动：
  - `sessions.ts`：主会话只在「归插件管」时才装饰（钉了 `masterSessionId`，或就是插件自建的兜底会话 `orchestrator-<hash>`）。DS-Bot 的 Chief 不换提示、不收工具、不种模型、不改预设、不替它建会话；`ensure` 只收回旧版本留下的全权。`ensure` 把角色显式传给 `decorate`（原先换段重绑后首启的 Chief 什么都不挂）。
  - `policy.ts`：`settingsPolicy(settings, sources, watching?)`；`gate()` 对被监听的主会话里的本地消息返回 `{ admissible: false, reason: 'watchOnly' }`——只记账，不评估、不开工单、不投卡，与 eval.mode 无关。
  - `runtime.ts`：`ownsMaster(id)`；把「归不归插件管」传给 Sessions 和 Policy。
  - `core/reasons.ts`、`client/locales.ts`：`watchOnly` 的一句人话。
  - 独立部署（主会话就是插件自己的）行为不变。
- 回归：`scripts/fresh_boot_evidence.py` 新增 `chief_view / judge_native / judge_store` 与三个命令行入口；`scripts/fresh-boot.sh` 的 A5 同时断言没装饰，新增 A6（不回灌）与 A7（重启后仍原生）。

## 文件与结论

| 文件 | 内容 | 结论 |
|---|---|---|
| `baseline-sessions-before-fix.txt` | `session-dump.py` 读三个旧版插件留下的 home | 首启原生但被投卡；重启后被接管 |
| `fresh-boot-047.txt` | 提交版的构建（源码摘要 7d44d36c…）跑 `fresh-boot.sh`（A1–A7） | exit 0，110 秒；A5 OK、A6 OK（插件消息 0、trigger 2 条各 1 个 watchOnly 判定、工单 0、待投递 0）、A7 重启后 19,801 字 / 51 个工具 |
| `mutation-old-plugin-a6-a7-fail.txt` | 旧版插件（a6e2ed46 原样构建）跑同一份 `fresh-boot.sh` | exit 1：A6 FAIL（投了 1 张卡、没有 watchOnly 判定）、A7 FAIL（重启后被接管） |
| `upgrade-check-047.txt` | 两个曾被接管的旧 home：装新版 → 重启 → 跟 Chief 说一句话 | 都回到原生（19,801 字、51 个工具）；`upgrade-check.sh` 可复现。这两次用的构建摘要 8afb78fc…，与提交版只差一处注释的措辞。输出里步骤 3 的 `no-echo=fail` 来自升级前的历史记录：home 里那 1 条插件消息（seq 34）是旧插件在升级前约 2.6 小时投进会话的，升级后那句话（seq 52）之后没有任何插件消息；两个 home 里「0 个判定」的 trigger 也都是升级前留下的（2026-12-08 第 13 轮读会话文件的时间戳核实） |
| `upgrade-drain-047.txt` | 升级前卡在进行中的 explicit 评估 | 下一次运行里超时后并入一条 `ignore / watchOnly`（两条 trigger），不再投卡 |
| `unit-tests.txt` | vitest 19 个文件 113 条（新增 `tests/b-chief-native.spec.ts` 10 条）、typecheck、build、pytest 52 条（新增 12 条判据反例） | 全过 |
| `moved-home-recovery.txt` | home 被挪到别的路径后安装器报 `ERR_PNPM_UNEXPECTED_STORE` | 删 profile 的 `node_modules` 与 `pnpm-lock.yaml` 后重跑即恢复；已写进教程排障表 |
| `advisor-consult.summary.txt` | 方案顾问意见（原始返回 `advisor-consult.json`） | 只收到前半段（对方输出被截断）；采纳：主会话默认不挂插件工具和提示、不做 tools.restrict |

## 复现

```bash
# 修好的构建
DSBOT_TRIAL=/tmp/bot-demo-047 bash scripts/fresh-boot.sh          # 期望 exit 0，A6 / A7 OK
# 变异：旧版插件 + 新脚本
M=/tmp/bot-demo-047/mut2; mkdir -p $M/app && git archive a6e2ed46 app/superagent | tar -x -C $M
ln -s "$PWD/app/superagent/node_modules" $M/app/superagent/node_modules; ln -s "$PWD/app/ui" $M/app/ui
cp -r scripts/. $M/scripts/ && (cd $M/app/superagent && pnpm -s build)
HIVEBOT_REPO=$M DSBOT_TRIAL=/tmp/bot-demo-047 bash $M/scripts/fresh-boot.sh   # 期望 exit 1，A6 / A7 FAIL
# 旧 home 升级
TRIAL=/tmp/bot-demo-047 bash work/p10-product-polish/evidence/m1-chief-native-2026-12-08/upgrade-check.sh <旧 home>
```

## 没做的

- 系统提示没有和「不带插件的首启基线」做逐字节等值比较，用的是原生小节标题加工具清单（原生提示里有随团队变化的动态内容）。
- 独立部署（钉 `masterSessionId`）只有单测覆盖，没有在真引擎上跑一遍。
- 方案顾问的后半段意见没拿到；「给不给 Chief 一小组兜底工具」留作 M2 的产品问题（见 PLAN §6）。
- 升级后旧版本卡住的 explicit 评估要等 120 秒超时才并入 watchOnly，没有改成启动时立即重判（PLAN §6 的 M3）。
- 独立审查留到 M1 出口时一起做。

## 更正（2026-12-08 第 13 轮）：校验和文件里有一行是它自己的校验和

`SHA256SUMS` 原来第 2 行列的是 `SHA256SUMS` 自己——一个文件不可能含有自己的校验和，那一行永远校验失败（第 5 轮重生成时带进去的）。已去掉，现为 13 条，`sha256sum -c` 全部通过。本轮还改了上面文件表里 `upgrade-check-047.txt` 那一行的说明（见 ACCEPTANCE.md §5 第 3 条）。
