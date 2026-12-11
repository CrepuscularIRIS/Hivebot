# m21 · 换一个人从头复跑三个稳定性判据（2026-12-10，第 35 轮）

**一句话结论**：一个不是作者的子代理（accept-r35）在 `f6c84a93` 的干净检出上，照文档从头跑了三个不在「每次合并都跑」清单里的判据——**连续 20 个主路径单元通过、卸载后逐字节还原通过、演示 3 遍不通过**（第 1 遍 Chief 的收尾只有一句「[PASS]」、不带文件名；它原样补跑的 3 遍全过）。它还指出判据脚本自己的几处毛病，其中四处是真的、当天修了；**作者修完之后自己的重跑没有过**，又撞见两处判据毛病（K-067、K-068，未修），所以这一轮的 PR 没有合并。

## 怎么做的

| 项 | 做法 |
|---|---|
| 谁跑的 | 子代理 accept-r35（会话默认路由，没有指定模型），19:02–19:46。任务书原文 `prompt.md`：只照各判据自己的 README 跑，三个脚本一个跑完再跑下一个；不跑 pytest、不跑入库的验收清单 |
| 被测对象 | 仓库 `f6c84a93`（PR #65 合并后的 main）的游离检出 `/tmp/bot-wt/r35-accept`；DS-Bot 0.4.7 AppImage（sha256 `9b6162a6…`）的解包目录 |
| 环境 | 开发机（Ubuntu 24.04.5，不是新装的系统），GPU 训练在跑，起跑时负载 6.8；key 从仓库的 `app/ui/.env` 取、只进环境变量 |
| 它的规矩 | 不用 sudo、不 pkill；只动自己在 `/tmp/bot-r35-*` 下起的进程；不读写真实数据目录；结论一开始就写进 `verdict.md` |
| 和原命令的偏差（它自己声明的） | 卸载还原和演示两步加了 `env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR`（它的 shell 继承了指向真实数据目录的这三个变量）；20 单元那一步没加，所以 fresh-boot 那一段是带着 `DSH_PROFILE`、`DSH_PROFILE_DIR` 跑的——它起的引擎有没有因此碰真实 profile 目录，它按规矩没有去核实 |
| 要如实说的 | 它有一次读 soak 引擎的 `/proc/<进程号>/environ` 时过滤写宽，key 的值在它自己的工具输出里显示过一次；没有写进任何文件，也不在报告里（作者按值查过六个目录都是 0 个文件）。换不换 key 由用户定（幻觉日志 H-153） |

## 它那一遍的结果

| 判据 | 起止 | 退出码、结论行 | 关键读数 |
|---|---|---|---|
| 连续 20 个主路径单元（`soak-20.sh`） | 19:04:29–19:14:30（10 分 01 秒） | 0；`SOAK RESULT: PASS` | 20/20；fresh-boot 的 A1 到 A10 全 OK；1 次正常退出、2 次崩溃、3 次轮转都落在 worker 干活途中，活没丢：重启后 52.6、57.0、51.0 秒文件自己落盘；正常单元中位数 12.2 秒 |
| 卸载后逐字节还原（`uninstall-restore-check.sh`） | 19:14:57–19:15:57 | 0；`RESULT: PASS on DS-Bot 0.4.7（repo f6c84a93…）` | 17 行 OK、0 行 FAIL；清单 A = B，都是 12 行（8 个文件、4 个目录），它自己 `cmp` 过 |
| 演示 3 遍（`demo-run.sh`） | 19:16:44–19:26:03（9 分 19 秒） | **1**；`RESULT: FAIL (2) on DS-Bot 0.4.7 × 3（repo f6c84a9…）` | 第 1 遍 198.1 秒**不过**（主路径判据的 wrapup 一项：Chief 的收尾只有「[PASS]」）；第 2 遍 127.2 秒、第 3 遍 150.8 秒通过；clone 65.70 秒。它原样补跑的 3 遍全过（`demo-reviewer-rerun/`，只作参考） |

它的完整报告 `verdict.md`（305 行：命令原文、每步起止与退出码、单元表、计时表、判定条件是怎么读的、全部疑点），过程记录 `notes.md`，各步原始输出在 `soak/`、`restore/`、`demo/`。

## 它指出的毛病，作者怎么核、怎么处理的

| # | 它说的 | 作者怎么核的 | 处理 |
|---|---|---|---|
| 1 | 演示脚本里「引擎」那一半的进程检查是空的：`engine_pids()` 要求进程名是 node，DS-Bot 自带 node 起的引擎进程名是 MainThread | 作者起了一个自带 node（v24.21.0）的进程和一个系统 node（v22.23.4）的进程对照：前者 `comm=MainThread`，后者 `comm=node`。主路径、干净安装两份判据里是同一份函数 | **已修**（`d147e1a4`）：收成 `scripts/lib/engine-pids.sh` 一份，两种名字都认；`engine_pids_test.py` 3 条。K-063、H-149 |
| 2 | 演示脚本的结论行写 `FAIL (2)`，日志里其实有 3 行 FAIL（前两行在管道的子 shell 里没计数） | 读 `demo-run.sh` 那一行：`sed … \| while … do bad …`，循环在子 shell 里 | **已修**：进程替换；`verdict_rerun_findings_test.py` 一条。H-151 |
| 3 | soak-20.sh 调 health-check 时没把试验目录传进去，它退回去读了真实 home 下的安装记录和更新偏好（只读） | 读 `health-check.sh`：它认 `DSBOT_HOME`；soak 传的是 `DSH_HOME`。第 10 轮那两遍 soak 的记录里 `[0/5 版本]`、`[更新]` 两行也说的是开发机的真实 home | **已修**（`d147e1a4`）：改传 `DSBOT_HOME`、去掉继承的 `DSH_HOME`。作者重跑时这两行说的是试验 home（`rerun*/soak-out/health-check.out`）。K-065、H-150 |
| 4 | 演示脚本的被测对象是 GitHub 上的 main，不是检出：main 一动，测到的就不是被测提交 | 属实（`demo-run.sh` 写死 clone 地址） | **已修**：加 `DEMO_CLONE_URL`，默认不变（K-066） |
| 5 | 演示脚本的 wrapup 取决于 Chief 收尾的措辞，README 没把它列为会波动的点 | 作者读了第 1 遍的现场（`demo/run1/`）：成员已经在群里回了文件名、文件也在，Chief 回的是「[PASS]」。到这一天六遍里有一遍 | **判据改口径**：成员交活之后 Chief 在群里回过话就算，带不带文件名只记读数（K-064、H-152）；DEMO-SCRIPT 加了一句 |
| 6 | 卸载还原的判据不断言「中间真装过」；R3b 只查多出来的文件、不查少掉的 | 它自己看了安装那一步的输出（装了）、双向 diff（没有少） | 没改，记在这里 |
| 7 | 20 单元那一步它带着继承的 `DSH_PROFILE`、`DSH_PROFILE_DIR` 跑的 | — | 作者重跑时三步都去掉了这三个变量 |

## 作者的重跑（都没有过）

| 哪一遍 | 被测提交 | 演示 3 遍（`DEMO_CLONE_URL` 指到本地检出） | 20 单元 |
|---|---|---|---|
| 第一次（19:59–20:04） | `d147e1a4` | `RESULT: ABORTED`，退出码 4，T+7 秒：第一版里作者自己写错两处——`git clone "$2"` 没给目标目录名（从本地路径 clone 下来目录叫 `r35`，下一步 `cd Hivebot` 失败）、一行提示里留着占位符「§DEMO_CLONE_URL」。什么都不启动（H-154） | `SOAK RESULT: FAIL`，退出码 1：fresh-boot 通过；`soak.mjs` 停在暖场——「等 Chief 空闲」60 秒超时、「等 PONG」90 秒超时。现场（`rerun-1-failed/soak-out/chief-main-session.txt`）：Chief 在处理引擎重启和「工作单已停止」两条通知，20:02:50 收到通知、20:04:09 才出第一句（79 秒），20:04:51 判据放弃时它还在干活 |
| 第二次（20:07–20:17） | `8d770776` | `RESULT: FAIL (15)`，退出码 1（少算的计数这时是对的：7 + 7 + 1）：**第 1 遍通过**（177.0 秒；发出到文件落盘 25.70 秒；这一遍的「首启后完全退出（应用和引擎都退干净）」是引擎真被查过的第一次通过）；第 2 遍 164.0 秒、第 3 遍 138.4 秒**不过**——建群之后读窗口标题，读成了上一个会话的「Recorder-A」（`run-2/`、`run-3/` 的 `main-path.txt` 第 10 行），再拿这个错群名找会话证据，六项全不过。产品本身是好的：文件 35.95 秒、23.22 秒落盘，群里回报，撤销都成了。K-068 | `SOAK RESULT: FAIL`，退出码 1：fresh-boot 通过；`soak.mjs` 停在暖场——Chief 90 秒内没回 PONG，它的末条还是 fresh-boot 那一步的收尾（「Done ✅ — TEAM_TOOLS created boot-check.txt…」）。K-067 |

两遍重跑都是去掉继承的 `DSH_HOME`、`DSH_PROFILE`、`DSH_PROFILE_DIR`、负载 14 上下跑的；非执行者那一遍 20 单元是带着 `DSH_PROFILE`、负载 7 上下通过的。是环境差异还是概率，没查清。

## 没做的

- **K-067、K-068 没有修**；修好之前 20 单元没有一遍跑完的记录（非执行者那一遍 `f6c84a93` 上的通过仍然有效），演示 3 遍里 2 遍会被错群名挡住。
- 非执行者那一遍 20 单元带着继承的 `DSH_PROFILE` 变量，它起的引擎有没有碰真实 profile 目录没有核实（按规矩没去看真实目录）。
- 这一轮没有重跑入库的验收清单（m15 的 `accept.sh`），也没有做变异检查（改的都是判据脚本自己的行为，测试是新的；变异下一轮补）。
- 作者没有逐张看 `demo/steps`、`demo/shots` 里的截图（只看了第 1 遍现场的 `demo/run1/shots/04-result.png`：群里的派活、委派、成员回报和文件卡片，没有 key）。

## 文件

- `prompt.md` 任务书；`verdict.md`、`notes.md` 它的报告和过程记录；`tools/` 它自己和作者用的只读小工具。
- `soak/` 20 单元那一遍的输出（`run.txt`、`meta.txt`、`out/`：fresh-boot、soak、health-check 等；这一遍的 `health-check.out` 里 `[0/5 版本]`、`[更新]` 两行说的是开发机的真实 home，K-065）。
- `restore/` 卸载还原那一遍的输出（含两份清单 `manifest-A.txt`、`manifest-B.txt`）。
- `demo/` 演示那一遍：`run.txt`、`meta.txt`、`proc-mid.txt`（引擎进程名是 MainThread 的现场）、`steps/`、`run1/`（不过的那一遍的现场：主路径输出、会话证据、四张截图）；`demo-reviewer-rerun/` 它原样补跑的 3 遍。
- `rerun-1-failed/`、`rerun/` 作者两次重跑的输出和驱动脚本。

## 复现

三个判据各自的 README 写了用法。要点：从干净检出跑；三个脚本一个跑完再跑下一个；起跑前 `env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR`；演示要测某个提交时 `DEMO_CLONE_URL=<本地检出>`。
