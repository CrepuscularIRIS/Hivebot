# AC-6：撤销后数据目录逐字节回到接入前（2026-12-09，第 16 轮建立；第 17 轮更新见文末）

基线：DS-Bot 0.4.7（AppImage sha256 `9b6162a6…cef0`，无界面引擎，Linux x64，Ubuntu 24.04.5）；安装器取自本分支；
模型网关与这一项无关（判据只起停引擎，不发消息）。

## 结论

**撤销后 `.ds-bot` 整个目录逐字节回到接入前（12 个文件，A = B）。** 第 16 轮修掉 `package.json` 差一个空对象（见「查到的问题」）；
当时 `sessions/`、`storages/` 下还多出插件自建会话的文件、按口径不计分。第 17 轮查清成因并修掉（K-040，见文末），这一条开始计分。

## 判据

| 编号 | 判什么 | 通过条件 |
|---|---|---|
| R1 | 空 home 用引擎首启一次并退出，记清单 A（`.ds-bot` 下每个文件：权限 + sha256 + 路径；子目录另记） | 引擎就绪、退出后无 `state.lock`、有 profile 骨架 |
| R2 | `provision.sh` → 重装一次（应为 up to date）→ 引擎再起停一次 | 两次 rc=0；引擎退出干净 |
| R3 | `uninstall.sh`（不带 --purge-state），记清单 B；**只比 `profiles/ds-bot` 下的文件与目录** | A = B（内容与权限） |
| R3b | `.ds-bot` 其余位置（`sessions/`、`storages/`、`bot/`）撤销后多出来的 | 为空（第 17 轮起计分；期间 DS-Bot 自己不往这里写，多出来的只可能是插件留下的） |
| R4 | 安装痕迹（插件包、源副本、安装记录、patch 备份、锁文件、node_modules、*.new / *.old / 临时文件） | 一个都不剩 |
| R5 | 插件状态目录：默认保留；重新接入后 `--purge-state` 才删 | 三条都成立 |
| R6 | 撤销后的引擎还能按原样起停；`package.json` 里没有 `dsh-superagent` | 成立 |

最后一行 `RESULT: PASS|FAIL (n)|ABORTED on DS-Bot <版本>（repo <短 sha>；试验目录 …）`；没跑完只报 `ABORTED`、退出码 2。
基线守卫：`squashfs-root` 的版本不是 `verified-versions.txt` 最后一行就拒绝（`DSBOT_EXPECT_BASE=…` 可放行）；
守卫拒绝算一条不通过（2026-12-09 修：此前拒绝后收尾会按「不通过数 0」打出 PASS）。

## 查到的问题与修复

**`profiles/ds-bot/package.json` 撤销后与接入前不逐字节相同（旧安装器必现，本分支已修）。**

- 成因：DS-Bot 首启写的 `package.json` 里有 `"dependencies": {}`（dsh-app-boot `initProfile`）。
  Linux 接入用 `pnpm add` 写入 `dsh-superagent`，撤销用 `pnpm remove`——pnpm 把空的 `dependencies` 键**整个删掉**。
  语义相同、字节不同；之后引擎再启动也不会把它写回去（对照实验：不接入只起停两次，文件不变）。
- Windows 增强包不走 pnpm（`patch-merge.mjs bundle-add / bundle-remove` 不动 `dependencies` 键），
  实测 bundle-add → bundle-remove 逐字节回得去，这个问题只在 Linux 上有。
- 修复：`provision.sh` 第一次接入时（排在 `pnpm add` 之前、文件里还没有我们加的东西）把 `package.json` 原件备份成
  `package.json.pre-hivebot`；`uninstall.sh` 摘除注册后调 `scripts/dsbot-provision/manifest-restore.mjs`：
  现在的文件去掉我们加的两处（`bundles` 里的 `dsh-superagent`、`dependencies` 里的 `dsh-superagent`）后与备份**内容相同**
  → 放回原件（`state=restored`，备份删掉）；使用者接入后改过别的东西 → 保留现在的文件（`state=kept`，备份留着并提示）；
  没有备份（旧版安装器接入的、或 DS-Bot 没启动过就装的）→ 什么都不做（`state=absent`）。
  「空的或没有的 `dependencies`」在比较时看成同一件事；键的顺序不参与比较（pnpm 会挪动它），数组顺序参与。
- 单测 `scripts/tests/profile_manifest_restore_test.py`：8 条（先红后绿）；其中「解析不了要非零退出」那条先断言工具存在，
  否则工具不存在时 node 自己非零退出会让它假通过。

## 实测

| 运行 | 安装器 | 结果 | 文件 |
|---|---|---|---|
| 2026-12-09 03:07 | 本分支（含修复） | **RESULT: PASS on DS-Bot 0.4.7**，rc=0；R3：`profiles/ds-bot` 下 4 个文件、2 个目录，A = B | `uninstall-restore-check.txt` |
| 2026-12-09 03:07 | main 4990d772 的旧安装器（对照） | **RESULT: FAIL (1)**，rc=1；失败的正是 R3 的 `package.json` 一行 | `uninstall-restore-check-old-installers.txt` |
| 2026-12-09 03:07 | 指向 0.3.8 的试验目录（守卫） | RESULT: FAIL (1)，第一行写明基线 0.4.7、被测 0.3.8 | `base-guard-refused-038.txt` |

修复前在同一判据上的第一次运行（02:48）：R3 FAIL，差异 12 行 = `package.json` 1 行 + 插件会话残留。

## R3b：第 16 轮看到的残留（当时不计分；第 17 轮已修，见文末）

`sessions/--<状态目录>--/orchestrator-<hash>/{session.lock, session.v4.jsonl.zstd}`、
`storages/session_projcache/sessions/orchestrator-<hash>.json`、`storages/workspace.json`（多一条工作区记录，路径就是插件的状态目录）。

这是**插件自建的编排会话**（`app/superagent/src/app/runtime.ts` 启动时 `sessions.ensure(ownMasterId, stateDir, …, 'orchestrator')`，
cwd 是状态目录）在 DS-Bot 的会话库里留下的。它是本插件的痕迹，不是使用者的数据；撤销没有清它。记为 **K-040**：
清它要动 DS-Bot 的会话库（`workspace.json`、`sessions/`），得先查上游有没有「删会话」的正规接口，不在这一轮做。
SPEC §10 把「DS-Bot 自己的会话数据」排除在逐字节口径之外，所以这一项不阻塞 AC-6；但它与「卸载后回到接入前的状态」的字面不符，
验收时要说明。

**第 17 轮更正**：成因不是「撤销没清」，而是插件在 Chief 出现前就建了一个不该建的会话（主路径上每次都有，不只是没选模型时）；
要改的是「一开始就别建」，不是「撤销时去清」。修掉之后这里不再有残留，R3b 开始计分。

## 口径说明

- 「逐字节」比的是**安装器管的位置**：`profiles/ds-bot` 下的内容与权限。目录的权限和修改时间不比（引擎重建目录时 umask 会变）。
- 期间只做安装器自己的事（重装一次、引擎起停一次），不碰 DS-Bot 设置界面——SPEC §10：撤销保留使用者接入后做的改动，
  所以「A = B」只在期间没改过设置时成立。
- 插件状态目录（默认 `<home>/.ds-bot/superagent-state`，本判据用 `sa-state-restore`）默认保留，不在清单里；R5 单独验。

## 复现

```sh
T=/tmp/r16-trial; mkdir -p $T && ln -s <0.4.7 解包目录> $T/squashfs-root
bash work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh $T /tmp/r16-out
# 约 3 分钟；约 90 秒处与 2 分钟处各有一次引擎起停。不需要模型 key。
```

被测的安装器取自仓库 `REPO`（默认按脚本位置往上五级；`HIVEBOT_REPO=<仓库>` 可指定别的检出）。

## 踩的坑（写判据脚本时）

- 开着 `set -u` 时 `. scripts/lib/headless-engine.sh` 之后 `ENGINE_URLF` 等「调用方先设」的变量必须真的设了——
  我把赋值和 source 写在同一行的临时变量前缀里（只对那一条命令有效），后面 `engine_start` 读不到，白跑两趟。
- 守卫拒绝后收尾按「不通过数 0」打出 PASS——与第 14 轮崩溃恢复判据同类的假通过，这次在对照运行里被自己抓到；拒绝现在计一条不通过。
- 对照用的旧安装器副本第一次少带 `engine-host.mjs` 与 `verified-versions.txt`：判据报的是引擎没起来 / 基线为空，
  不是要验的那一条。搭对照要把被测对象依赖的东西带齐。
- 关键字 `[ … ] || { bad "…（…）"; …; fi }` 里全角括号本身没问题，问题是我把 `fi` 写进了 `{ }` 组——语法错；改成 `if ! …; then … fi`。

## 文件

| 文件 | 内容 |
|---|---|
| `uninstall-restore-check.txt` | 修复后一次完整运行（PASS） |
| `uninstall-restore-check-old-installers.txt` | 同一脚本、main 4990d772 的旧安装器（FAIL，对照） |
| `base-guard-refused-038.txt` | 基线守卫拒绝 0.3.8 |
| `manifest-A.txt`、`manifest-B.txt` | 修复后那次运行的两份清单 |
| `profiles-diff-old-installers.txt` | 对照运行里 `profiles/ds-bot` 的差异（就是 package.json 一行） |
| `fresh-boot-with-fix-047.txt` | 带着本次安装器改动跑空 home 回归（`scripts/fresh-boot.sh`，显式传入 key）：RESULT: PASS on DS-Bot 0.4.7，rc=0——改动没有破坏接入主路径 |
| `uninstall-restore-check-before-fix-047.txt` | 第 17 轮对照：同一判据（R3b 已计分）、main 3f8b263c 的旧插件——RESULT: FAIL (1)，R3b 多出 9 项（rc=1） |
| `uninstall-restore-check-after-fix-047.txt` | 第 17 轮：带修复的插件（032614d9）——RESULT: PASS，撤销前后都是 12 个文件（rc=0） |
| `fresh-boot-before-fix-047.txt` | 第 17 轮对照：带 A9 的 `fresh-boot.sh` 跑在 main 3f8b263c（旧插件）上——A9 之前的各项全过，A9 FAIL，RESULT: FAIL（rc=1） |
| `fresh-boot-after-fix-047.txt` | 第 17 轮：带修复的 032614d9——A9 通过，RESULT: PASS on DS-Bot 0.4.7（rc=0） |
| `fallback-session-timeline.txt` | 三个 home 里每个会话目录的创建时间与归属（`scripts/fallback_session_timeline.py` 生成） |
| `health-check-no-key-after-fix-047.txt` | 合并后在 main 780df771 上：不带 key 的已接入 home，`health-check.sh` 全链健康、插件绑在 Chief 上、没有兜底会话（04:14） |
| `fresh-boot-post-merge-047.txt`、`uninstall-restore-check-post-merge-047.txt` | 合并后在 main 780df771 上的回测：两份都 PASS（rc=0） |
| `scripts/fallback_session_timeline.py` | 生成上面那份时间线的脚本 |
| `scripts/uninstall-restore-check.sh` | 判据脚本（第 17 轮：R3b 计分） |
| `SHA256SUMS` | 本目录文件的校验和 |
## 第 17 轮：K-040 修掉——插件不再自建兜底主会话（2026-12-09 03:22–04:15）

**结论：撤销后 `.ds-bot` 整个目录与接入前逐字节相同（12 个文件，A = B），第 16 轮的保留意见解除。** R3b 从这一轮起计分。

### 成因（不是「撤销没清」，是插件建了一个不该建的会话）

- 第 16 轮的判据不带模型 key，所以当时以为这是「没选模型时才会有的」。本轮先核对主路径：01:18 那次空 home 回归留下的 home（有 Chief、有 worker）里同样有 `sessions/--…sa-state-fresh--/orchestrator-16d4…/`——**主路径上也有**。
- 时序（`fallback-session-timeline.txt`）：插件的兜底会话目录创建于 01:18:59.217，Chief 的会话 01:19:00.890，**插件早 1.673 秒**；03:43 的对照里早 0.222 秒。引擎起来约 0.3 秒插件就初始化完了（`runtime.ts` 的 `scheduler.now()` 首次在 300 毫秒后跑，接着 `sessions.ensure(ownMasterId, stateDir, …, 'orchestrator')`），DS-Bot 还没建 Chief，`readDsBotMainBotId` 读不到主 bot，`masterId` 回落成兜底 id，ensure 就真的把它建了出来：工作区登记里加一条指向状态目录的工作区，外加一个空会话（三百多字节）。Chief 出现后巡检改绑过去，空会话再没人用，却一直留着；撤销接入不会清它。
- 有没有 key、选没选模型不影响这段空窗：DS-Bot 首启就会把 Chief 建出来（没 key 只是模型不可用）。实测（新插件、不带 key 的无界面引擎，main 780df771）：`health-check.sh` **全链健康**（`[4/4 SuperAgent] orchestrator=ready masterId=<Chief> bind=CONSISTENT`），会话库里只有 Chief 一个会话，没有兜底会话（`health-check-no-key-after-fix-047.txt`）。

### 修复（`app/superagent`，提交 032614d9）

- `src/app/master-id.ts` 新增 `ensuresMaster({ pinned, discoveryDir, masterId, fallbackId })`：要 ensure 的 id 就是兜底 id、又没钉定、并且配了发现目录（安装器写的 `dataDir`，或 `$PBOTS_DATA_DIR`）→ 不建，等巡检发现主 bot 后改绑。独立部署（没配发现目录）、已发现 / 上次记下的 / 钉定的主会话照旧。
- `src/app/runtime.ts`：初始化与改绑两处 `sessions.ensure(…, 'orchestrator')` 都改走 `ensureMaster()`；跳过时打一行 info。
- 单测 `tests/p10-fallback-master.spec.ts` 5 条（把 `return !opts.discoveryDir` 改成 `return true` → 1 条变红）。插件 vitest 22 个文件 134 passed，`tsc --noEmit` 0，tsdown 构建通过。

### 判据改动

- `fresh-boot.sh` 新增 **A9**：终局证据之后跑 `fresh_boot_evidence.py --fallback-residue`——查会话库 `sessions/*/orchestrator-*` 和工作区登记里指向插件状态目录的那条，有就 FAIL。`scripts/tests/fresh_boot_evidence_test.py` 多 5 条（改坏会话库的匹配串 → 2 条变红）。
- 本目录的 `uninstall-restore-check.sh`：R3b 从「观察项，不计分」改成计分。依据：期间引擎只起停、不选模型、不建 bot，DS-Bot 自己不往 `sessions/`、`storages/` 写（对照实验：不接入只起停两次，差异 0 行），所以撤销后多出来的只可能是插件留下的。

### 实测（DS-Bot 0.4.7，Linux x64，无界面引擎）

| 判据 | 旧插件（main 3f8b263c） | 新插件（032614d9） |
|---|---|---|
| `fresh-boot.sh`（真模型） | A9 之前的各项全过；**A9 FAIL**：`fallback-residue=fail paths=[sessions/--…--/orchestrator-21ee…; storages/workspace.json: workspace …/sa-state-fresh]` → RESULT: FAIL，rc=1（`fresh-boot-before-fix-047.txt`） | A9：`fallback-residue=ok paths=[]` → **RESULT: PASS**，rc=0；A2.5 绑定 514 毫秒（修前 517 毫秒），没有变慢（`fresh-boot-after-fix-047.txt`） |
| 本判据（AC-6） | R3 过，**R3b 多出 9 项** → RESULT: FAIL (1)，rc=1；清单 B 20 个文件，清单 A 12 个（`uninstall-restore-check-before-fix-047.txt`） | R3、R3b 都过 → **RESULT: PASS**，rc=0；清单 A = B = 12 个文件（`uninstall-restore-check-after-fix-047.txt`） |

两次 fresh-boot 里 A9 之前的各项都过：这个空会话此前不影响功能，它只是多余的东西。

### 没有做的 / 仍然成立的限定

- 已经用旧插件接入过的 home 里，那个空会话和工作区登记不会自动清：不去做「删会话」这件事（那是 DS-Bot 的会话库）。
- Windows 增强包（PR #29 里的 zip）还是旧插件；要等 #29 合并后用新插件重打，重打之前那边仍有这个空会话。
- 等 Chief 出现的那段时间里，状态接口仍显示 `ready`、`masterId` 是兜底 id（与修之前一样），没有单列「在等主程序」的状态。
- 插件跳过时打的那行 info，在 `fresh-boot.sh` 的引擎日志（`host-fresh-r15.log`）里找不到——这份日志不收插件的 logger 输出，没有再追。修复生效的证据是文件层面的（会话目录不存在）。
- 没有独立审查（K-014）。

### 更正

- 第 16 轮把 K-040 这一行追加在了 KNOWN-ISSUES 第二节表格的后面（隔着空行，不属于任何一张表），当时的汇报和 PLAN 都写成「第一节新增」。本轮移到第三节（已修），记 H-24。
- 第 16 轮 README「R3b」一节里「得先查上游有没有删会话的正规接口」这个方向作废：要改的不是「撤销时去清」，而是「一开始就别建」。
- 本节初稿（PR #34）里写了「还没选模型时更久：整个首次设置期间，插件都当这个空会话是自己的主会话」——那是没核实的推断，同时写进了代码注释、单测注释、KNOWN-ISSUES 和 PR 正文。合并后在「不带 key」的 home 上跑了一次 health-check，读数与它对不上：DS-Bot 首启就建了 Chief，插件几秒内绑上去。五处文字已改（PR #35），记 H-25。

### 复现

```sh
# fresh-boot 的 A9（真模型，约 100 秒）
DSH_LITELLM_API_KEY=<你的 key> DSBOT_TRIAL=/tmp/r17-trial bash scripts/fresh-boot.sh | grep -E '^(A9|RESULT)'
# 本判据（约 1 分钟，不需要模型 key）
bash work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh /tmp/r17-trial /tmp/r17-out
# 时间线（判据行自己对同一个试验目录跑 --fallback-residue）
python3 work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/scripts/fallback_session_timeline.py '<标题>' /tmp/r17-trial "$(DSBOT_TRIAL=/tmp/r17-trial python3 scripts/fresh_boot_evidence.py --fallback-residue)"
```
