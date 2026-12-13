# 判据脚本不再假通过（K-046）：共用判定库、负向矩阵、三份脚本迁移

> **一句话结论**：独立调查（只读源码，没有运行复现）指出判据脚本有 4 条「前提不成立、却可能打出通过或退出码 0」的路径；我在 main（76295631）上实测确认了其中 2 条——`main-path-walk.sh` 缺 key、多一个参数，都是退出码 0。这一轮加了共用判定库 `scripts/lib/verdict.sh`（RESULT 行、EXIT trap、最终退出码只由它出）和 24 条单测，把 `scripts/demo/demo-run.sh`、`main-path-walk.sh`、`crash-recovery-check.sh` 三份接进去。负向矩阵前后对照：这三份的前提不成立都变成非零退出加 `RESULT: REFUSED`；迁移后的正例（演示 1 遍、主路径判据、首启回归、崩溃恢复判据）在改掉正例暴露出的问题之后都是 `RESULT: PASS`；收尾时又查出并修掉一处同类的毛病——判据按「命令行里含有某段字」认应用进程（§4.1）。另外七份判据脚本还没接（清单在 §6），其中 `version-gate-check.sh` 前提不成立时会带着空路径继续跑，已先加守卫止血。**复跑人是执行者本人；修复没有独立审查（K-014）。**

版本行：基座 DS-Bot **0.4.7**（AppImage sha256 `9b6162a6…cef0`）· 内嵌 DSH **0.2.2-rc.5** · 插件 dsh-superagent **0.1.0** · 被测的判据脚本和判定库：本目录所在提交（各文件的 sha256 见 §8）。操作系统 Ubuntu 24.04.5（开发机，Xvfb）。执行时间 2026-12-09 08:17–10:47。

## 1. 起因：独立调查说了什么

用 `consult_task(advisorRoute="investigate", entry="rework")` 派了一个独立的调查子代理（只读，32 次工具调用，没有运行任何脚本）。它的结论是 REWORK：只打补丁堵不住这一类问题，要有统一的收尾。它点出的四处和这一轮的处置：

| # | 位置 | 调查的判断 | 实测 | 怎么堵的 |
|---|---|---|---|---|
| ① | `main-path-walk.sh` 的收尾函数按失败数算退出码 | 用法不对（exit 2）、缺 key（exit 3）都被改成 0 | **确认**：缺 key、多一个参数都是 rc=0（§3 的 mp-nokey、mp-6args） | 退出码只由判定库出；拒绝走 `v_refuse <码>`，原码保留 |
| ② | `main-path-walk.sh` 调 `mp_evidence.py` | 子进程异常退出（输出里没有 `=FAIL ` 行）时不记失败 | 没有做运行复现 | 改成 `v_rc mp <退出码> …`：按退出码判，不看输出长什么样 |
| ③ | `crash-recovery-check.sh` 的 C8 | 「忙时被拒」这一支没验到只打 WARN，照样能 PASS | 没有做运行复现（最后那次正例（10:30）里这一支验到了：`OK   C8-busy  Chief 忙时 new-part 被拒`） | C8-busy 登记成必需检查：没有结论时结果是 `RESULT: INCOMPLETE`，退出码 1 |
| ④ | `demo-run.sh` 首启后的退出 | `hands close`、`wait_gone` 的返回值没检查，「首启后完全退出 OK」照样打 | 没有做运行复现（这次正例里退出是干净的） | 三处退出都检查 `wait_gone` 的返回值；中途两处没退干净就记失败并停下这一遍 |

②③④ 没有做运行复现：我是按调查给的行号读源码确认写法确实如此，然后改掉，没有构造「子进程异常退出」「C8 忙时那支没出现」「退出不干净」的现场去跑。单测覆盖的是判定库本身的行为（见 §2），不是这三处现场。

## 2. 判定库怎么工作（`scripts/lib/verdict.sh`）

- 脚本一开始就 `verdict_init <标签>`：装上 EXIT trap。**默认状态是「没结论」**：脚本只有走到最后一句 `v_done`、没有记过失败、必需检查都有结论，才会打 `RESULT: PASS`、退出码 0。

| 收尾时的状态 | 打出什么 | 退出码 |
|---|---|---|
| 走到 `v_done`，失败 0，必需检查都有结论 | `RESULT: PASS on <标签>` | 0 |
| 记过失败 | `RESULT: FAIL (n) on <标签>` | 1 |
| 必需检查（`v_require`）没有结论 | `RESULT: INCOMPLETE … 没有结论：<检查项>` | 1 |
| 中途停下（`v_abort`）、被 SIGTERM/SIGINT/SIGHUP 打断、脚本自己带着非零码退出 | `RESULT: ABORTED on <标签>（原因）` | 4 |
| 前提不成立（`v_refuse <码> <原因>`） | 先打 `REFUSED：<原因>`，再打 `RESULT: REFUSED on <标签>（退出码 N）——前提不成立，不能当通过` | 调用时给的码（2 用法或前提、3 缺 key 或文件、1 基线不符） |

- 静态检查（单测的一部分）禁止接入了判定库的脚本自己出结论：不许出现第二个 `verdict_init`、任何 `trap`、`DONE=`/`FAILS…=`/`ABORTED=`、`exit 0`、自己打印 `RESULT:`；必须恰好登记一次收尾函数（`verdict_cleanup`）。整行注释和行尾注释不算。
- `v_rc <检查项> <退出码> <说明>`：按退出码判子进程，非 0 记一条失败，返回值恒为 0（后面还能接着判）。
- 判定库或它依赖的文件找不到时脚本立刻以 2 退出、什么都不启动（§10 第 1 条是加这一条的原因）。
- 管不到的：kill -9（trap 不跑，退出码 137，没有 RESULT 行——只能靠「没有 RESULT 行就不算」）；计时读数是不是空值（`demo-run.sh` 自己加了一条：八个计时值有空值或不是数字就记失败，H-27）。

单测 `scripts/tests/verdict_library_test.py`（24 条，全过）：判定库本身 13 条（通过、失败、中途停下、没给结论就被打断、被信号打断、拒绝保留退出码、必需检查没结论、子进程非零、收尾函数只调一次、kill -9 拦不住）；真脚本的前提不成立路径 7 条（主路径判据的用法、缺 key、基线不符；崩溃恢复判据的基线不符；演示脚本的用法、缺 AppImage；判定库找不到；所有判据脚本不带参数必须在 10 秒内非零退出）；静态检查与待迁清单 2 条；认进程的写法 2 条（§4.1）。

## 3. 负向矩阵：前后对照

脚本 `scripts/negmatrix.sh`（在本目录）。之前 = main 76295631；之后 = 本提交。每一行跑之前和之后核对进程数（应用、引擎、Xvfb），变了会标 `!!`——两次都没有出现。两次汇总的最后一行都是 leftover=0。第一版矩阵脚本把这个数记成了 1——数进去的是 grep 自己，已改。

| 情形 | 行 | 之前 rc | 之后 rc | 之后的最后一行是 |
|---|---|---|---|---|
| 1 不带参数 | `mp-noargs` | 1 | 2 | `REFUSED` |
|  | `il-noargs` | 1 | 1 | （没有 RESULT 行） |
|  | `cr-noargs` | 1 | 2 | `REFUSED` |
|  | `ur-noargs` | 1 | 1 | （没有 RESULT 行） |
|  | `vg-noargs` | 1 | 2 | （没有 RESULT 行） |
|  | `ac-noargs` | 1 | 1 | （没有 RESULT 行） |
|  | `dm-noargs` | 1 | 2 | `REFUSED` |
| 2 缺 key | `mp-nokey` | **0** | 3 | `REFUSED` |
|  | `ac-nokey` | 3 | 3 | （没有 RESULT 行） |
|  | `dm-nokey` | 3 | 3 | `REFUSED` |
| 3 试验目录 / AppImage 不存在 | `mp-badtrial` | 1 | 1 | `REFUSED` |
|  | `il-badtrial` | 1 | 1 | （没有 RESULT 行） |
|  | `cr-badtrial` | 1 | 1 | `REFUSED` |
|  | `ur-badtrial` | 1 | 1 | `FAIL` |
|  | `vg-badtrial` | 14 | 2 | （没有 RESULT 行） |
|  | `ac-badapp` | 3 | 3 | （没有 RESULT 行） |
|  | `dm-badapp` | 3 | 3 | `REFUSED` |
| 4 参数多一个 | `mp-6args` | **0** | 2 | `REFUSED` |
| 5 找不到判定库 | `mp-nolib` | —（之前没有这一行） | 2 | （没有 RESULT 行） |
|  | `cr-nolib` | —（之前没有这一行） | 2 | （没有 RESULT 行） |

读法：**之前有两行是 rc=0**（mp-nokey、mp-6args）——脚本明明说了「没有 key」「用法」，退出码却是 0，自动化里会被当成通过。之后这两行是 rc=3、rc=2，最后一行是 `RESULT: REFUSED`。没有接入判定库的几份（il、ur、ac）前后一样：不带参数时是 `set -u` 或 `${1:?}` 的报错加 rc=1（非零，但没有 RESULT 行，也不能算通过）。

vg 两行要单独说：之前 vg-noargs 是 rc=1 但要 62 秒、vg-badtrial 是 rc=14 且跑了两分钟（它在默认的试验目录上真跑了一遍回归，见 §5）；之后两行都是 rc=2、立刻退出。这份「之后」是最后那一遍（10:30 开跑前所有脚本都已改完）。

原始输出在 `before/`、`after/`（每一行一个文件）和 `negmatrix-before.txt`、`negmatrix-after.txt`。

## 4. 正例：迁移之后重跑

只看负向不够——收尾改坏了也可能「什么都是 REFUSED」。迁移后在本提交上重跑了正例（DS-Bot 0.4.7，开发机 Xvfb，真模型）：下表里演示、主路径判据、崩溃恢复判据三行是最后那一遍（10:30–10:47）的读数，跑的就是这次提交的脚本（各文件的 sha256 见 `sha256.txt`，在仓库根目录用 `sha256sum -c` 核对）；首启回归那一行是 09:51 的读数，见该行的说明。

| 正例 | 命令 | 结果 |
|---|---|---|
| 演示 1 遍（它第 6 步调的是 clone 下来的公开仓库 main 上的 `main-path-walk.sh`——仓库合并之前那是迁移之前的版本，不是这份检出里的） | `DSH_LITELLM_API_KEY=… bash scripts/demo/demo-run.sh /tmp/r21-demo4 <0.4.7 AppImage> 1` | `RESULT: PASS on DS-Bot 0.4.7 × 1（repo 7629563；Ubuntu 24.04.5 LTS；运行目录 /tmp/r21-demo4）`，退出码 0；这一遍 148.2 秒（clone 58.85 秒，安装 28.65 秒，整次 212.0 秒）。里面主路径一步（跑的是 clone 下来的旧版判据）：建成员=8.861秒 建群=3.444秒 发出到文件落盘=17.24秒 发出到群里安静=37.40秒 从启动到拿结果共 62.77秒；八项会话证据在 `runs/positive-demo-main-path-evidence.txt`。 |
| 主路径判据（这份检出里迁移后的那一份，直接跑） | `DSH_LITELLM_API_KEY=… HIVEBOT_REPO=<这份检出> bash …/main-path-walk.sh <教程走完第 1 到 5 步的 home> <同一个 home> :96 9446 <输出目录>` | `RESULT: PASS on DS-Bot 0.4.7（repo 76295631；试验目录 /tmp/r21-ac1/home；home /tmp/r21-ac1/home）`，退出码 0：建成员 6.548秒、建群 3.401秒、发出到文件落盘 38.85秒、发出到群里安静 59.53秒、从启动到拿结果共 83.37 秒；会话证据八项全过；收尾后应用和引擎都退干净。截图 `shots/main-path-*.png`（四张，我打开看过）。 |

**主路径判据第一次直接跑（10:34–10:39）是 `RESULT: FAIL (1)`，是我用错了 home。** 我拿了崩溃恢复判据用的那个 home（`fresh-boot.sh` 建的）去跑。判据照教程在 `<home>/DS Bot/` 等结果文件，而在这个 home 里成员把文件写到了 `<home>/.ds-bot/bot/workspace/classroom-A.txt`（发出后 19 秒就写好了，10:34:47，13 字节；`<home>/DS Bot` 这个目录根本不存在——两处为什么不一样，我没有查）。会话证据八项全过，但「文件落盘」这一条等了 5 分钟判失败：退出码 1、`RESULT: FAIL (1)`，没有假通过。判据开头写明的前提是「照教程走完第 1 到 5 步的 home（`ac1-walk.sh` 走完的就是）」，我没有照做。原样输出在 `runs/main-path-on-wrong-home.txt`。之后先跑 `ac1-walk.sh` 建了一个教程式的 home（`runs/ac1-walk.txt`：`PASS on DS-Bot 0.4.7（repo 7629563；Ubuntu 24.04.5 LTS；运行目录 /tmp/r21-ac1）`，退出码 0，138.0 秒；它用的也是改过的 `ac1-lib.sh`），上表第二行是在这个 home 上的读数。
| 首启回归（给崩溃恢复判据准备一个带 Chief 和 worker 的 home；它自己还没接入判定库） | `DSBOT_TRIAL=/tmp/dsbot-trial bash scripts/fresh-boot.sh` | `RESULT: PASS on DS-Bot 0.4.7（repo 76295631；试验目录 /tmp/dsbot-trial）`，退出码 0（第二次正例里的那一次，09:51；第一次的那一次 09:37 也是 PASS）。它只在正例的准备阶段跑过，`demo-run.sh`、`main-path-walk.sh` 最后一次改动之后没有再跑。 |
| 崩溃恢复判据 | `bash …/crash-recovery-check.sh /tmp/dsbot-trial /tmp/dsbot-trial/home-fresh :94 9445 <截图目录>` | `RESULT: PASS on DS-Bot 0.4.7（repo 76295631；试验目录 /tmp/dsbot-trial）`，退出码 0。引擎被杀后 1 秒出现失败页。恢复形态：OK   C3  Try again 后引擎回来（引擎进程 1 个），委派被暂停、等人决定；OK   C5  点 Continue 后 56 秒结果文件落盘：done。 |

**崩溃恢复判据的正例第一次没有过，暴露了两个问题，都改了之后才重跑出上面这一行。** 第一次（09:37–09:39）的结果是 `FAIL C1 90 秒内 worker 没有开始新的 turn` → `RESULT: ABORTED`，退出码 4（原样输出在 `runs/first-attempt-crash-aborted.txt`）：

1. **界面是带着空的网关 key 起来的。** 我的驱动脚本把 `HIVEBOT_REPO` 指到了这份检出，而 `gui-up.sh` 是去读 `$REPO/app/ui/.env` 里的 key 的——这个文件是不入库的，检出里没有；读不到时它不出声，带着空 key 把界面起起来，Chief 回的是「Chief's model has no API key yet.」（我隔着调试口只读地看了那个还开着的窗口）。改法：`gui-up.sh` 优先用环境里的 `DSH_LITELLM_API_KEY`，读不到就以退出码 3 停下、什么都不启动；判据脚本把它的输出存进 `gui-up.out`。
2. **迁移时漏了把收尾函数交给判定库。** 原来的 `trap cleanup EXIT` 删掉了，却没有登记 `verdict_cleanup cleanup`（另两份脚本登记了）。于是判据中止后界面没有关，留下应用、引擎、Xvfb 共 8 个进程（驱动脚本末尾数出来是 8），我用 `scripts/bot-reap` 清掉。单测当时全绿——静态检查没有查这一项。改法：补上登记；静态检查加「恰好登记一次收尾函数、不许再出现 trap」。

这两条都是测试这边的问题，不是产品的；但第 2 条是这次迁移引进来的，没有正例就会被带进仓库。

改完之后崩溃恢复判据又跑过两遍，都是 PASS：一遍在补「收尾清 Xvfb」之前（`runs/positive-crash-earlier-pass.txt`），一遍在之后、在 §4.1 那处修改之前（`runs/positive-crash-before-process-fix.txt`）。上表那一行是最后那一遍。

最后一次的收尾：崩溃恢复判据那一遍之后应用、引擎、Xvfb 都是 0（驱动脚本末尾 app=0 engines=0 xvfb9x=0）；主路径判据那一遍之后也是 0。最终一遍各脚本开跑时的 sha256 前 16 位记在 `runs/final-run-steps.txt` 和 `runs/main-path-run-steps.txt` 的第一行，和 `sha256.txt` 里的一致。

### 4.1 收尾时又查出一处：按「命令行里含有某段字」认应用进程

全部单测跑过四遍都是 149 passed，第五遍（10:15）失败了 1 条：`test_every_verdict_script_stops_quickly_without_arguments`。单跑那条是过的，连跑 25 次也是过的；失败的那一次输出没有留下来，所以逐个脚本计时去找：

- 让一个不是 bash 的祖先进程的命令行里带着 `squashfs-root/dsbot` 这几个字（跑测试的外壳、计时器都会这样；那一次是我自己写在同一条命令末尾的进程数核对），再不带参数跑崩溃恢复判据：**退出码 2 要等 20.9 秒才出来，倒数第二行是 `after-close: app=1 engines=0 lock=0`**——它把那个祖先进程数成了没退干净的应用。主路径判据同样写法：等了 45.4 秒，打「收尾：还有应用或引擎进程没退干净（app: 720362）」。
- 原因：这几处用 `pgrep -f '[s]quashfs-root/dsbot'`（或「命令行含有 `squashfs-root/dsbot` 且进程名不是 bash」）认应用进程。命令是 `bash -c "…"` 的外壳被排除了，别的没有。演示脚本的收尾还会拿这份名单去清进程（`scripts/bot-reap` 拒绝清调用者的祖先进程，所以那次没有误杀，但名单本身是错的）。认 Xvfb 也是同一种写法（`[X]vfb $DISP `）。
- 改法：认应用进程看命令行的开头 `^/[^ ]*/squashfs-root/dsbot( |$)`，认 Xvfb 看 `^Xvfb <显示号>( |$)`。改在五份文件里：`crash-recovery-check.sh`、`main-path-walk.sh`、`demo-run.sh`、它们共用的 `ac1-lib.sh`（演示脚本 source 了它，认进程的函数以它为准）、`gui-up.sh`。
- 核对：真启动一次应用（0.4.7，Xvfb），两种写法数出来的应用进程都是 6 个（主进程、zygote 两个、gpu、network utility、renderer）；优雅退出后新写法是 0。
- 单测加两条：一条就是上面那个现场（主路径判据、崩溃恢复判据在一个命令行带着这段字的 python 祖先进程下面跑，必须 10 秒内以 2 退出，崩溃恢复判据要打 `after-close: app=0`、主路径判据不许打「没退干净」）；一条静态检查这五份文件里 pgrep 认应用和 Xvfb 必须看命令行的开头（它当场又查出主路径判据里两处认 Xvfb 的旧写法）。
- 改完之后正例全部重跑：上表四行和负向矩阵的「之后」都是这一遍的（10:30–10:47 前后）；驱动脚本末尾应用、引擎、Xvfb 都是 0。

这一处和 K-046 不是同一条，但属于同一个毛病：只在顺利的那条路上试过。

原始输出：`runs/positive-demo.txt`、`runs/positive-main-path.txt`、`runs/positive-fresh.txt`、`runs/positive-crash.txt`；截图在 `shots/`。最后这一遍演示是平时速度（安装 28.65 秒）。更早那一遍（09:32，`runs/positive-demo-earlier.txt`）慢：这一遍 292.3 秒，其中第 3 步安装里的 `pnpm install` 用了 159.3 秒（平时二三十秒；当时两个 npm 源的响应都是 3 到 4 秒），不是脚本的问题。

## 5. 顺带发现并止血的：`version-gate-check.sh` 前提不成立时继续跑

跑负向矩阵时发现两件事：

- **不带参数**要 62 秒才退出，输出里有 `mkdir: cannot create directory '/vg-logs': Permission denied`。读源码：开头 `T="$(cd "$1" && pwd)"` 的 `$1` 是在 `$( )` 里展开的，`set -u` 只杀掉那个子 shell，脚本带着空的 `T`、`REPO` 继续往下跑：把 `/vg-logs`、`/app-unverified`、`/home-g6` 当成目录去建、去 `rm -rf`，然后等一个永远不会出现的文件等了 60 秒。
- **试验目录不存在**时（参数个数对）也不会停：跑了两分钟，以 `RESULT: FAIL (14)` 结束。那两分钟里它调的 `fresh-boot.sh` 拿到空的 `DSBOT_TRIAL`，落到了默认的 `/tmp/dsbot-trial` 上——**在默认的试验目录上真跑了一遍回归**（重装了那里的 home）。

在开发机上这两件事都没有造成损失：非 root，根目录下没有那些名字；默认的试验目录本来就是一次性的。两个仓库的 git 状态、`/tmp/dsbot-trial` 里 trial 之外的内容都核对过没变。**如果是在 root 下跑，或者那些路径恰好存在，就是真事故。**

处置：开头加了一行守卫——参数不是 2 个、或这两个目录不存在，就打用法、退出码 2、什么都不做；单测加了一条「所有判据脚本不带参数必须在 10 秒内以非零退出、不打出通过、输出里没有 Permission denied」。它其余的收尾还没接入判定库（在 §6 的清单里）。

## 6. 还没接入判定库的七份

这些脚本的 RESULT 行和退出码还是各自写的，**同类假通过的路径没有逐份排除**：

| 脚本 | 不带参数时 | 这次做了什么 |
|---|---|---|
| `m2-idle-look-2026-12-08/scripts/idle-look-check.sh` | rc=1，`$1: unbound variable` | 没动 |
| `m6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh` | 同上 | 没动 |
| `m1-version-gate-2026-12-08/scripts/version-gate-check.sh` | **原来带着空路径跑 62 秒**；现在 rc=2、立刻退出 | 只加了参数个数和目录的守卫（止血） |
| `m1-clean-install-2026-12-09/scripts/ac1-walk.sh` | rc=1，`${1:?用法}` 的报错 | 没动（它用的 `ac1-lib.sh` 里认应用进程的写法跟着改了，§4.1） |
| `m3-fault-injection-2026-12-08/scripts/` 下的脚本 | 没有跑 | 没动 |
| `m3-soak-20-2026-12-08/scripts/` 下的脚本 | 没有跑 | 没动 |
| `a4-flake-hunt` 的脚本 | 没有跑 | 没动 |

另外 `scripts/fresh-boot.sh`（每次合并都跑的回归）也还没有接入。单测里有一张 PENDING 清单和这份对应：哪一份接入了判定库，就要从 PENDING 里删掉，否则测试变红。

## 7. 边界与没做的

- **没有独立审查**（K-014）：判定库、迁移、测试、这份 README 都是执行者本人做的。调查是独立子代理做的，但它只读源码、没有运行；修复之后没有第二个人复跑。 合并前想再派一次审查（`consult_task(advisorRoute="review", scope="general")`），工具返回 `final-review-already-attempted`（这个 goal 的终审名额已经用过），没有审成。
- 负向矩阵覆盖的是「前提不成立」这一类（参数、key、试验目录、判定库缺失）。**没有覆盖**：子进程中途异常退出、被 SIGTERM 打断的真实脚本现场、计时读数为空、单遍失败后的汇总——这些只在判定库的单测里用合成脚本验过。
- 正例只在 DS-Bot 0.4.7、Linux、开发机 Xvfb 上跑过。演示、主路径判据、崩溃恢复判据每改一次脚本就重跑一遍，表里是最后一遍；首启回归只在正例准备阶段跑过。
- 演示脚本第 6 步调的主路径判据是 clone 下来的公开仓库 main 上的那一份：这次提交合并之前，它跑的还是迁移之前的版本（输出里的结论行也就没有判定库的标签）。
- 演示脚本的最后一行形状变了（`RESULT: PASS on DS-Bot <版本> × N（repo …）`），之前证据目录里引用的旧形状是历史读数，没有回头改。

## 8. 文件

| 文件 | 内容 |
|---|---|
| `scripts/negmatrix.sh` | 负向矩阵 |
| `negmatrix-before.txt`、`negmatrix-after.txt` | 两次运行的汇总（之后那份含第 5 节） |
| `before/`、`after/` | 每一行的完整输出 |
| `runs/positive-demo.txt`、`runs/positive-main-path.txt`、`runs/positive-fresh.txt`、`runs/positive-crash.txt` | 正例的完整输出（最后那一遍） |
| `runs/positive-main-path-evidence.txt`、`shots/main-path-*.png` | 直接跑的那一遍主路径判据的八项会话证据和截图 |
| `runs/positive-demo-main-path.txt`、`runs/positive-demo-main-path-evidence.txt`、`shots/demo-after-uninstall-1.png` | 最后那一遍演示里主路径一步（clone 下来的旧版判据）的输出与八项会话证据、撤销后启动的截图 |
| `runs/positive-demo-earlier.txt` | 09:32 那一遍演示（§4.1 之前）的输出 |
| `runs/main-path-on-wrong-home.txt`、`runs/ac1-walk.txt` | 主路径判据第一次直接跑（用错了 home，FAIL (1)）的输出；之后照教程建 home 的那一遍 `ac1-walk.sh` 的输出（见 §4） |
| `runs/positive-demo-main-path.txt`、`runs/positive-demo-main-path-evidence.txt` | 演示那一遍里主路径判据的输出和八项会话证据 |
| `runs/first-attempt-crash-aborted.txt` | 崩溃恢复判据第一次正例的输出（ABORTED，见 §4） |
| `runs/cleanup-on-abort.txt`、`runs/positive-crash-earlier-pass.txt` | 中止路径上的收尾核对（ABORTED 后进程都是 0）；改清 Xvfb 之前那一次通过的输出 |
| `shots/` | 崩溃恢复判据的截图，和演示那一遍「撤销后再启动」的一张 |
| `runs/positive-crash-before-process-fix.txt` | §4.1 那处修改之前最后一次通过的崩溃恢复判据的输出 |
| `sha256.txt` | 本提交里判定库、迁移和止血过的脚本（含 `ac1-lib.sh`、`gui-up.sh`）、判定库单测的 sha256 |
| `SHA256SUMS` | 本目录每个文件的校验和 |

## 9. 复现

```sh
# 负向矩阵（不需要 key，里面用的是假 key；不需要 DS-Bot 的解包目录；哪一行都不启动任何东西）
bash work/p10-product-polish/evidence/m7-verdict-2026-12-09/scripts/negmatrix.sh <仓库根> <输出目录>
# 第 5 节（判定库找不到）只对已接入判定库的脚本有意义：
NEGMATRIX_LIB=1 bash work/p10-product-polish/evidence/m7-verdict-2026-12-09/scripts/negmatrix.sh <仓库根> <输出目录>
# 单测（含判定库的行为、静态检查、真脚本的前提不成立路径）
python3 -m pytest -q scripts/tests/verdict_library_test.py
```

negmatrix.sh 自己建 /tmp/negmatrix-nope 当「不存在的试验目录」，每次先 rm -rf 它：别把东西放在这个名字下面。

## 10. 这轮自己犯的错（都记进了 AI-HALLUCINATION-LOG）

1. **手工跑迁移到一半的脚本，判定库没加载上，脚本照样往下走去起界面。** 没带 `HIVEBOT_REPO`，脚本默认用了主工作区（那里还没有 `verdict.sh`），`source` 失败后 `v_*` 全部 command not found，守卫不生效，它真的起了 Xvfb :95、去探调试口，两分钟后才停。留下一个 Xvfb，用 `scripts/bot-reap` 清掉。改法：找不到判定库就立刻退出；`crash-recovery-check.sh` 的默认仓库不再写死开发机的主工作区；加了单测。
2. **迁移崩溃恢复判据时漏了登记收尾函数**，正例第一遍才暴露（§4）。另外判据跑完会把它起的 Xvfb 留在那里（以前就是这样，第一次正例末尾数出来是 1）；现在 `gui-up.sh` 记下自己起的 Xvfb 的进程号，收尾时清掉，在中止路径上单独验过（`runs/cleanup-on-abort.txt`：ABORTED、退出码 4，应用、引擎、Xvfb 都是 0）。
3. **改脚本时十几次字符串替换把文件改坏**（花括号组少分号、引号多一个、函数体被清空、文件尾多一个 fi）。每次靠 `bash -n` 加逐行二分找回来。后来改成按内容定位、整行替换、改完立刻 `bash -n`。
4. **给 `version-gate-check.sh` 加守卫时切片算错**，把第 15 到 18 行重复了一遍、丢了第 23 行；单测照样过了（它只看不带参数的结果）。从 git 还原后重做，回读 diff 才算数。
5. **第一版负向矩阵不能直接用**：「带假 key」那一节的补丁没生效（补丁脚本有语法错），读数其实还是没有 key 的情形；汇总里的 `leftover=1` 是把 grep 自己数了进去。重写了矩阵脚本才重跑。另外，最终这一遍「之后」的对照是在我改完 `version-gate-check.sh` 的几秒之内开跑的，其中一行可能跑在旧文件上——所以「之后」的整份对照后来在所有脚本改完之后又完整重跑了两遍，这里用的是最后那一遍。
6. **写进证据目录的矩阵脚本第一版就有一个语法错**（一个引号没写），`bash -n` 当场拦下。
7. 工具调用本身：一段代码写成了乱码（解析阶段被拒，零副作用）；heredoc 里的 `python -c` 带引号（SyntaxError，零副作用）；`bash -c` 里 `pgrep -u "$USER"` 的引号被吃掉。
8. **以为演示脚本第 6 步调的主路径判据就是迁移后的那一份。** 其实它调的是 clone 下来的公开仓库 main 上的旧版，迁移后的主路径判据一直没有正例，这份 README 的初稿还写着「主路径判据的正例也在这里」。收尾时核对调用处才发现，单独补跑（§4 第二行）。
9. **判据按「命令行里含有某段字」认应用进程**，全量单测偶发一次失败才暴露（§4.1）。单跑能过就先记成「偶发」是不够的——失败输出没留下来，只能逐个计时去复现。
10. **收尾时把 `work/LOG.md` 截断了。** 读成两段再拼回去整份重写，读文件的工具对这份长行的文件要 1886 行只给了 246 行，我没有核对行数就写了（1885 行变成 307 行）。写完数行数才发现，用 `git show HEAD:work/LOG.md` 还原后把本轮小节接回去，核对 diff 是 64 行新增、0 行删除。
