# AC-6：撤销后数据目录逐字节回到接入前（2026-12-09，第 16 轮）

基线：DS-Bot 0.4.7（AppImage sha256 `9b6162a6…cef0`，无界面引擎，Linux x64，Ubuntu 24.04.5）；安装器取自本分支；
模型网关与这一项无关（判据只起停引擎，不发消息）。

## 结论

**安装器管的范围（`<home>/.ds-bot/profiles/ds-bot` 整个目录）撤销后逐字节回到接入前。** 修之前不是：
`package.json` 差一个空对象（见「查到的问题」）。其余位置（`sessions/`、`storages/`）撤销后仍多出插件自建会话的文件——
按 SPEC §10 的口径不计分，但它是本插件留下的，如实列在下面，处置另议（K-040）。

## 判据

| 编号 | 判什么 | 通过条件 |
|---|---|---|
| R1 | 空 home 用引擎首启一次并退出，记清单 A（`.ds-bot` 下每个文件：权限 + sha256 + 路径；子目录另记） | 引擎就绪、退出后无 `state.lock`、有 profile 骨架 |
| R2 | `provision.sh` → 重装一次（应为 up to date）→ 引擎再起停一次 | 两次 rc=0；引擎退出干净 |
| R3 | `uninstall.sh`（不带 --purge-state），记清单 B；**只比 `profiles/ds-bot` 下的文件与目录** | A = B（内容与权限） |
| R3b | `.ds-bot` 其余位置（`sessions/`、`storages/`、`bot/`）撤销后多出来的 | 不计分，逐条打出来 |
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

## R3b：撤销后仍留在 .ds-bot 里的（每次都一样，不计分）

`sessions/--<状态目录>--/orchestrator-<hash>/{session.lock, session.v4.jsonl.zstd}`、
`storages/session_projcache/sessions/orchestrator-<hash>.json`、`storages/workspace.json`（多一条工作区记录，路径就是插件的状态目录）。

这是**插件自建的编排会话**（`app/superagent/src/app/runtime.ts` 启动时 `sessions.ensure(ownMasterId, stateDir, …, 'orchestrator')`，
cwd 是状态目录）在 DS-Bot 的会话库里留下的。它是本插件的痕迹，不是使用者的数据；撤销没有清它。记为 **K-040**：
清它要动 DS-Bot 的会话库（`workspace.json`、`sessions/`），得先查上游有没有「删会话」的正规接口，不在这一轮做。
SPEC §10 把「DS-Bot 自己的会话数据」排除在逐字节口径之外，所以这一项不阻塞 AC-6；但它与「卸载后回到接入前的状态」的字面不符，
验收时要说明。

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
| `scripts/uninstall-restore-check.sh` | 判据脚本 |
| `SHA256SUMS` | 本目录文件的校验和 |
