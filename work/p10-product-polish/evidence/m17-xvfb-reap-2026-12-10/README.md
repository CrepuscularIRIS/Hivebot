# 判据脚本自己起的 Xvfb 会清掉；清单的汇总按字符截断；故障注入的对照先等 home 安静（K-058、K-059、K-060，第 32 轮，PR #61）

- **被测的**：我们自己的判据脚本、探针和入库的验收清单。产品代码（`app/`、`scripts/dsbot-provision`、`scripts/fresh-boot.sh`）没有改动。
- **基座与环境**（都和 PLAN 里写死的基线一致）：DS-Bot 0.4.7（AppImage 的 sha256 以 `scripts/dsbot-provision/README.md` 为准），内嵌 DSH 0.2.2-rc.5，自带网关 LiteLLM、模型 `glm-5.3-flash`；Ubuntu 24.04.5 LTS，Xvfb，30 核的开发机（同时有 GPU 训练在跑，负载约 10）。
- **被测的提交**：`25d390b6`（K-058、K-059 修完，第一遍清单）和 `442f136b`（又修了 K-060，第二遍清单）；`af80569b`（只读审查那 14 条的返修，第三遍清单）和 `0086dac5`（整改复查那 11 条的返修，第四遍清单）。四遍都是从干净的检出跑 `m15-wait-window-2026-12-09/scripts/accept.sh`；合并后又在 main 的合并提交 `f8dafa22` 的干净检出上跑了一遍（见最后一节）。
- **谁做的、谁核过**：实现、测试、变异检查和五遍清单（分支上四遍、合并后一遍）都是主 agent（GLM）自己做的；合并前请了三个只读子代理（只读审查、两次整改复查，都走会话默认路由，见最后三节）。

## 一句话结论

K-058、K-059 修掉了，第二遍清单 14 步都和期望一致：结束时应用 0、引擎 0，Xvfb `:96` 起跑时 0 个、结束时 0 个（以前每跑一遍多一个），两份汇总都是合法的 UTF-8。
之后又返修三轮（见最后三节）：最后一轮之前的清单（`0086dac5`，第四遍）也是 14 步一致；最后一轮改的只有故障注入历史脚本的收尾和测试，没有再跑整遍清单。
第一遍清单（`25d390b6`）13 步一致、第 10 步不一致——不是这次改动带来的，是判据原有的一个竞争，当场查清、修掉（K-060），才有第二遍。

## 为什么要改（第 29 轮合并后回测时查出，记在 m16）

- **K-058**：`m15` 的清单跑完，应用和引擎都是 0，机器上却多了一个 Xvfb `:96`（进程号 891152，由 02b 的 `settle-home.sh` 起）。`gui-up.sh` 的约定是「显示号上没有 Xvfb 才起一个；起了就把进程号写进 `XVFB_PIDFILE`（设了才写），调用方收尾时清」。登记时只写了安顿脚本，核对后是五处都只调不清：`settle-home.sh`、清单自己第 04 步（直接调启动器）、`idle-look-check.sh`、`gui-footprint-check.sh`（注释里写明留着不关）、`fault-injection-check.sh`。以前看不出来，是因为机器上一直有一个更早的 `:96` 被所有判据复用（AI 幻觉日志 H-104）。
- **K-059**：清单的 `step()` 用 `cut -c1-110` 截每一步的 RESULT 行再写进汇总。GNU cut 的 `-c` 实际按字节数，m16 那一遍的 `summary.txt`、`run.out` 里各截出半个字符，不是合法 UTF-8。

## 改了什么

- 新库 `scripts/lib/xvfb.sh`：`xvfb_reap_pidfile <pidfile> <显示号> <仓库>`。pidfile 里没有进程号就什么都不做；有，也只有这个进程的命令行正好是「Xvfb <显示号> -screen 0 1320x860x24」才清——用 `scripts/bot-reap`（它只清工作目录或命令行在白名单里的进程），不直接 kill，不碰显示号上原来就有的。清完还在就往 stderr 说一声。恒返回 0，算不算失败由调用方定。僵尸（被杀之后父进程还没收尸，ps 里是「[Xvfb] <defunct>」）算清掉了。
- 五处调用方：调启动器时设 `XVFB_PIDFILE`，收尾时调这个函数；取不到这个库就退出 2、不起界面。`settle-home.sh` 和 `gui-footprint-check.sh` 用 `trap … EXIT`（后挂的 trap 会顶掉前一个，`gui-footprint-check.sh` 原来那个只删临时文件的 trap 并了进去）；`idle-look-check.sh` 和 `fault-injection-check.sh` 各自的 `cleanup` / `EXIT`；清单的第 04 步跑完立刻清。没动的：`startup-timing.sh`、`crash-recovery-check.sh`、`plugin-visibility-check.sh`（本来就有清）和 m8 的 `eval-049.sh`（一次性评估）。
- 清单 `accept.sh`：结尾多数一个 Xvfb，「结束时」那一行写着起跑时和结束时各几个，跑完比起跑时多就判不过（退出码 1）；`step()` 写进汇总的那一行改成按字符截（解码成 UTF-8、坏字节换成 U+FFFD，再取前 110 个字符），每一步自己的输出不截。读汇总的脚本取的是最后两行，形状没变；「多出了 Xvfb」的提示放在它们前面。
- **K-060（第二遍才加的，见下面「中间出过的事」）**：探针 `fault-probe.mjs` 加一条 `wait-quiet`，新旧两份故障注入判据的对照一步都改用它。
- 四个证据目录里被改到的脚本变了，它们的 `SHA256SUMS` 重新生成：m15（84 条）、m2-idle-look（33）、m2-ui-footprint（26）、m3-fault-injection（18）。

## 怎么验证的

### 测试（`python3 -m pytest -q scripts/tests`：257 条变成 273 条）

- 新增 `scripts/tests/xvfb_reap_test.py` 10 条：函数本身（清掉记下的那个 Xvfb；pidfile 空、垃圾、不存在时不动显示号上原有的；记的不是那个 Xvfb 就不碰；清不掉要出声）；安顿脚本集成两条（显示号原来没有 / 原来就有；假启动器会起真的 Xvfb）；五处调用方的静态钉子；清单结尾的清点；汇总那一行的 UTF-8（300 个「过」的长行，`LC_ALL=C`）。
- `wait_window_test.py` 里两处安顿脚本的测试补上 `HIVEBOT_REPO`（函数从仓库里取，取不到会退出 2）。
- 新增 `scripts/tests/fault_probe_quiet_test.py` 6 条（K-060）：探针里的三个纯函数用 node 跑；送进页面的那串文字放在只有 `fetch` 的环境里执行；两份脚本的调用顺序和分支。
- `fault_injection_test.py` 里对照那一步「两种空闲输出」的测试改成 `quiet` 的两种输出，并且 `idle …` 不再算通过。
- 守着 ACCEPTANCE 里 pytest 那一行的测试随总数改（267 → 272 → 273）。

### 变异检查（把修复一处一处拆掉，看测试变不变红；脚本在 `mutate.py`、`mutate2.py`，输出原样在 `mutation.txt`、`mutation-quiet.txt`）

| 拆掉的是 | 变红的测试 |
|---|---|
| M1 去掉安顿脚本的收尾（trap … EXIT）：自己起的 Xvfb 没人清 | test_the_settle_script_cleans_the_xvfb_its_launcher_started_and_no_other[display-was-down]、test_the_settle_script_cleans_the_xvfb_its_launcher_started_and_no_other[display-was-already-up]、test_every_caller_of_the_launcher_now_handles_the_xvfb |
| M2 去掉库里的命令行比对（清之前那道）：pidfile 里记的是谁就清谁 | test_it_does_not_touch_a_pid_that_is_not_that_xvfb |
| M6 去掉「清完还在就出声」的判断：清不掉也不说 | test_it_says_so_when_the_xvfb_is_still_there |
| M3 step() 换回按字节截断（cut -c1-110） | test_the_checklists_summary_lines_stay_valid_utf8_however_long_the_result_line_is |
| M4 去掉清单结尾「跑完多出 Xvfb 就算失败」 | test_the_checklists_last_line_counts_the_display_and_fails_when_one_is_left_behind |
| M5 故障注入脚本起 gui-up 时不记 XVFB_PIDFILE | test_every_caller_of_the_launcher_now_handles_the_xvfb |
| Q1 QUIET 不看别的 Bot（退回「Chief 空闲就算安静」） | test_quiet_needs_the_chief_and_every_other_bot_idle |
| Q2 OTHERS 不把 Chief 排除掉 | test_the_state_reads_which_other_bots_are_busy |
| Q3 旧入口的对照一步退回 wait-idle | test_the_control_waits_for_a_quiet_home_before_it_sends_the_message[fault-injection-check.sh] |
| Q4 新入口的对照一步退回 wait-idle | test_the_control_waits_for_a_quiet_home_before_it_sends_the_message[fault-injection.sh] |
| Q5 分支不认「先忙后静」那种输出 | test_the_control_waits_for_a_quiet_home_before_it_sends_the_message[fault-injection-check.sh] |
| Q6 wait-quiet 里不用 QUIET 判断（读到状态就算安静） | test_the_probe_still_parses_and_has_the_command |
| Q7 送进页面的那串文字不带 CHIEF、OTHERS 的定义（07:06 实跑撞上的那个错） | test_the_state_expression_runs_on_its_own_in_the_page |

13 项都变红（K-058、K-059 的六项，K-060 的七项），没有一项存活。每一项还原之后都比对了 sha256。变异是在最后的代码上做的：M 那一份 07:41:39 跑的（按输出文件的写入时刻），Q 那一份 07:13:26 跑的（输出文件末行写的）。
写第一版变异脚本时 M2 拆错了地方（两处的条件一模一样，按字符串找到的是后面那一处），它是从「变红的测试不是预期的那一条」看出来的，见 AI 幻觉日志 H-107。

### 在本分支上重跑入库的验收清单

**第一遍（`25d390b6`，06:30:21 到 06:50:15；起跑时负载 9.34、结束时 9.74；是在清单跑着的时候又跑了一遍全量 pytest 的那一遍，见 H-108）。13 步一致，1 步不一致：**

| 步骤 | 结果 | 起止 | 记录 |
|---|---|---|---|
| 01-pytest | 267 passed in 68.47s | 06:30:21–06:31:30 | `out/01-pytest.txt` |
| 02-fresh-boot | RESULT: PASS on DS-Bot 0.4.7；建立 home-fresh 并装插件 | 06:31:30–06:33:24 | `out/02-fresh-boot.txt` |
| 02b-settle | 退出码 0：用了 16 秒，点过 0 次 Continue | 06:33:24–06:33:45 | `out/02b-settle.txt` |
| 03-startup-timing | 第一个 page 0.27 秒，团队窗口页 2.59 秒，相差 2.32 秒 | 06:33:45–06:33:56 | `out/03-startup-timing.txt` |
| 04-exit-code-4 | 退出码 4：60 秒内没等到团队窗口页；stderr 列出调试口 9446 上现有的页 | 06:33:56–06:35:00 | `out/04-exit-code-4.txt` |
| 04b-settle | 退出码 0：用了 25 秒，点过 0 次 Continue | 06:35:04–06:35:34 | `out/04b-settle.txt` |
| 05-crash-recovery | C1 到 C8 共 12 行 OK（委派被暂停、等人决定，点 Continue 后恢复（C4 适用）），`RESULT: PASS on DS-Bot 0.4.7` | 06:35:34–06:38:17 | `out/05-crash-recovery.txt` |
| 06-idle-look | L1 到 L5 共 6 行 OK（L4 是观察项，不判），`RESULT: PASS on DS-Bot 0.4.7` | 06:38:17–06:40:41 | `out/06-idle-look.txt` |
| 07-ui-footprint | R1、R2、R3 OK，下拉里 5 项，`RESULT: PASS` | 06:40:41–06:41:37 | `out/07-ui-footprint.txt` |
| 08-fresh-boot-fi | RESULT: PASS on DS-Bot 0.4.7；为故障注入另建一个 home | 06:41:37–06:43:22 | `out/08-fresh-boot-fi.txt` |
| 09-provision-fi | 退出码 0（1 秒） | 06:43:22–06:43:23 | `out/09-provision-fi.txt` |
| 10-fault-injection | **不一致**（rc=1，期望 0）：没过：FAIL G0 对照没通过（{"turn":6,"prev":"TEAM_TOOLS 已完成：boot-check.txt 已创建，内容为 `ok`（带结尾换行），并经 cat/read/od 三重验证无误 ✅","secs":9}），后面的读数没有意义，停在这里 | 06:43:23–06:44:02 | `out/10-fault-injection.txt` |
| 11-clean-install-walk | `RESULT: PASS on DS-Bot 0.4.7`；clone 61.72 秒，安装 28.59 秒（含构建插件），首启到团队窗口页 2.715 秒，点了模型后 7.780 秒出开场，合计 147.8 秒 | 06:44:02–06:46:34 | `out/11-clean-install-walk.txt` |
| 12-demo | 19 行 OK，`RESULT: PASS on DS-Bot 0.4.7 × 1`；主路径 60.87 秒；这一遍合计 150.3 秒 | 06:46:34–06:50:15 | `out/12-demo.txt` |

结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0 06:50:15；和期望一致的步骤：13；不一致的步骤：1。

**第二遍（`442f136b`，07:15:39 到 07:36:33；起跑时负载 10.25、结束时 10.20）。14 步都和期望一致：**

| 步骤 | 结果 | 起止 | 记录 |
|---|---|---|---|
| 01-pytest | 273 passed in 68.78s | 07:15:39–07:16:48 | `out/01-pytest.txt` |
| 02-fresh-boot | RESULT: PASS on DS-Bot 0.4.7；建立 home-fresh 并装插件 | 07:16:48–07:18:49 | `out/02-fresh-boot.txt` |
| 02b-settle | 退出码 0：用了 19 秒，点过 0 次 Continue | 07:18:49–07:19:13 | `out/02b-settle.txt` |
| 03-startup-timing | 第一个 page 0.27 秒，团队窗口页 2.66 秒，相差 2.39 秒 | 07:19:13–07:19:24 | `out/03-startup-timing.txt` |
| 04-exit-code-4 | 退出码 4：60 秒内没等到团队窗口页；stderr 列出调试口 9446 上现有的页 | 07:19:24–07:20:28 | `out/04-exit-code-4.txt` |
| 04b-settle | 退出码 0：用了 26 秒，点过 0 次 Continue | 07:20:31–07:21:02 | `out/04b-settle.txt` |
| 05-crash-recovery | C1 到 C8 共 12 行 OK（委派被暂停、等人决定，点 Continue 后恢复（C4 适用）），`RESULT: PASS on DS-Bot 0.4.7` | 07:21:02–07:23:56 | `out/05-crash-recovery.txt` |
| 06-idle-look | L1 到 L5 共 6 行 OK（L4 是观察项，不判），`RESULT: PASS on DS-Bot 0.4.7` | 07:23:57–07:25:31 | `out/06-idle-look.txt` |
| 07-ui-footprint | R1、R2、R3 OK，下拉里 5 项，`RESULT: PASS` | 07:25:31–07:26:27 | `out/07-ui-footprint.txt` |
| 08-fresh-boot-fi | RESULT: PASS on DS-Bot 0.4.7；为故障注入另建一个 home | 07:26:27–07:28:04 | `out/08-fresh-boot-fi.txt` |
| 09-provision-fi | 退出码 0（1 秒） | 07:28:04–07:28:05 | `out/09-provision-fi.txt` |
| 10-fault-injection | 11 项 OK，`RESULT: PASS`；G0 等了 busy(chief:sending)->quiet 25.5s；网关停了以后 17.1 秒出卡片，恢复后 Retry 6 秒回 PONG；带错误的 key 后 0.0 秒出现新卡片，换回后 Retry 9 秒回 PONG | 07:28:05–07:30:16 | `out/10-fault-injection.txt` |
| 11-clean-install-walk | `RESULT: PASS on DS-Bot 0.4.7`；clone 62.14 秒，安装 28.46 秒（含构建插件），首启到团队窗口页 3.260 秒，点了模型后 8.407 秒出开场，合计 150.0 秒 | 07:30:16–07:32:51 | `out/11-clean-install-walk.txt` |
| 12-demo | 19 行 OK，`RESULT: PASS on DS-Bot 0.4.7 × 1`；主路径 61.31 秒；这一遍合计 148.6 秒 | 07:32:51–07:36:33 | `out/12-demo.txt` |

结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0 07:36:33；和期望一致的步骤：14；不一致的步骤：0。

两遍的 `summary.txt`、`run.out` 都按严格的 UTF-8 读过一遍，都能读。只读审查指出这证明不了 K-059 修好了：这两遍里够 110 个字符的片段各只有一行（12-demo），旧的按字节截在这几行上也不会截坏（审查者逐行算过）。能证明的是那条测试（把 `step()` 抽出来喂 300 个「过」）和变异 M3。第一遍第 10 步的输出照原样留着（下面 K-060 用它）。

**定向重跑（开发机上的检查，不是入库的证据）。** 修 K-060 的时候只把 08、09、10 三步在一个新的试验目录上重跑（`fi-rerun-pass/`，三步 07:08:52 到 07:12:56；其中第 10 步是 07:10:32 起）：第 10 步 11 项 OK，G0 等了 busy(chief:sending)->quiet 40.8s（这一遍等到的是 Chief 自己在忙；「worker 在忙」那种情形只有单测和变异检查覆盖，实跑没撞上），对照 5 秒回 PONG。它之前还有一遍同样的定向重跑没过：探针第一版送进页面的那串文字没带函数的定义，页面上报 `ReferenceError: CHIEF is not defined`，`wait-quiet` 等到 240 秒超时——那一遍的输出没有留（目录被第二遍覆盖了），补了 `test_the_state_expression_runs_on_its_own_in_the_page` 这条测试和变异 Q7。

## 中间出过的事：K-060（第一遍清单第 10 步没过）

`25d390b6` 上其余 13 步都一致，Xvfb 起跑 0、结束 0，说明 K-058、K-059 的改动达到了目的；没过的是故障注入的**对照**（G0）：「一切正常时 Chief 回 PONG」。

- 输出（`run-25d390b6/out/10-fault-injection.txt`）：06:43:47「G0 Chief 空下来了（busy(working)->idle 16.4s）」；06:43:57「FAIL G0 对照没通过（{"turn":6,"prev":"TEAM_TOOLS 已完成：boot-check.txt 已创建，内容为 …","secs":9}），后面的读数没有意义，停在这里」。
- 会话记录（`k060/chief-and-worker-turns.txt`，由 `k060/extract.py` 从那个 home 的两段会话里抽出来）：判据发对照消息是 06:43:47.9；Chief 第 5 轮 06:43:47.8–06:43:51.4，回的就是 PONG；worker 的回报 06:43:51.5 到，Chief 紧接着开第 6 轮（和第 5 轮结束只隔 3 毫秒），06:43:57 说「TEAM_TOOLS 已完成：…」。也就是说 **Chief 回对了**，是判据没认出来。
- 为什么没认出来：探针的 `wait-reply` 每 1 秒读一次状态、引擎忙时读得更慢，要等到「turn 号超过发送时的值、且空闲」才返回；第 5、6 两轮之间没有它能赶上的空档，它返回的是第 6 轮结束时的状态。
- 为什么会有第 6 轮：这个 home 是 08（fresh-boot）刚建好的，没安顿过。判据只等了 **Chief** 空闲（`wait-idle`）；worker 那时还在收上一份活（它的第 3 轮 06:43:29–06:43:50），回报在 Chief 空下来之后才到。这是 K-054（fresh-boot 收尾前等 worker 空闲）的又一个例子；此前几遍清单没撞上（推断是时序上刚好错开——那几遍的会话记录没有逐遍核对）。
- 改法：探针加 `wait-quiet`（Chief 空闲、**别的 Bot 也都没有在进行的一轮**，连续两次读数都是才认；状态多一项 `others`），两份故障注入判据的对照一步都改用它。也想过在清单里给这个 home 加一步安顿（像 02b、04b 那样）。没这么做，是推断、没有试：这个 home 的模型地址指向判据自己起的代理端口（`--base-url http://127.0.0.1:4105/v1`），代理要等故障注入判据自己起，在那之前起界面，worker 的模型请求会打不通。
- 没做的：清单里 08 和 10 之间仍然没有安顿这一步；探针的 `wait-reply` 还是只认「发送之后第一个结束的轮」，别的判据（`plugin-visibility-check.sh`、`stored-key-walk.sh`）里类似的等待没有逐个看。

## 没做的

- 只在 0.4.7、Ubuntu、Xvfb、一个网关、一台开发机上跑过；Windows 真机没有（那边由 `install.ps1` 起，不用这些脚本）。
- K-054 本身（`fresh-boot.sh` 收尾前等 worker 空闲）没做；K-057 怎么处理等用户定（调查报告在 `m18-k057-research-2026-12-10`）。
- 清单里的故障注入不带断网那一步（F3）；带 F3 的整遍第 29 轮之前跑过，第 29 轮的返修、合并后回测和这一轮都没有重跑。
- 库本身「真的清掉」只在安顿脚本和集成测试里单独看过；另外四处调用方（清单第 04 步、空闲观感、界面三处核对、故障注入）靠的是静态钉子和两遍清单结尾的清点（起跑 0、结束 0）。哪一步没清，它留下的 Xvfb 会留到最后被数出来；但每一步跑完之后各是几个，清单没有逐步记。
- 合并之后要从 main 再跑一遍清单（每次合并都跑）；结果记在 work/LOG.md。

## 文件

- `run-25d390b6/`：第一遍清单的 `summary.txt`、`run.out`、`driver.out` 和 `out/` 下 14 步的输出。
- `run-442f136b/`：第二遍，同上。
- `fi-rerun-pass/`：定向重跑的 `driver.out` 和 08、09、10 三步的输出（工作目录是 `/tmp/r32-fi`，清单之外我自己拼的三步，不是 `accept.sh` 跑的）。
- `k060/`：从第一遍第 10 步那个 home 里抽出来的会话记录（`extract.py` 是抽取脚本）。
- `pytest.txt`：在 `442f136b` 的干净检出上跑全量 pytest 的输出（273 passed in 68.76s；第二遍清单的第 01 步自己跑的那一遍是 `run-442f136b/out/01-pytest.txt`）。
- `mutation.txt`、`mutation-quiet.txt`、`mutate.py`、`mutate2.py`：两份变异检查的输出和脚本（都是在最后的代码上跑的，见上面「变异检查」）。
- `reviews/review-1.md`、`reviews/recheck-1.md`：合并前两个只读子代理的报告原文（没有改动）。只读审查那一份里提到了主检出当时还没提交的文件名和一个未跟踪的目录名，不是凭证。
- `mutation-r3.txt`、`mutation-r3a-first.txt`、`mutate3.py`、`anchor-check.py`、`pytest-r3.txt`：只读审查返修之后的变异检查（26 项；第一版那一遍 24 项里 2 项存活）和全量 pytest。
- `mutation-r3b.txt`、`mutate4.py`、`mutants-r3.json`、`anchor-check4.py`、`pytest-r3b.txt`：整改复查返修之后的变异检查（34 项）和全量 pytest（提交之前在 worktree 里对着这份代码跑的，文件里没有时刻和提交号；`0086dac5` 干净检出上的那一遍是 `run-0086dac5/out/01-pytest.txt`）。
- `run-af80569b/`、`rerun-12/`、`rerun12.sh`：第三遍清单和第 12 步的单独重跑（单独重跑在 `af80569b` 的干净检出上、命令和清单第 12 步一样；`rerun-12/` 的记录本身不带检出和提交号）。
- `reviews/recheck-2.md`：第二次整改复查的报告原文（没有改动）。
- `mutation-r3c.txt`、`add-mutants-r3c.py`：第二次整改复查返修之后新增的 6 项变异（变异表 `mutants-r3.json` 这时是 40 项）。
- `r3fix3-tests.py`、`r3fix3-code.py`、`mk17c.py`、`r3fix-docs3.py`、`r3docs-values-1.json`、`r3docs-values-2.json`：后两轮的补丁脚本、没有 `driver.out` 的那一遍的读数表脚本、证据页和日志怎么一段一段改出来的。
- `run-0086dac5/`：第四遍清单（`summary.txt`、`run.out`、`out/` 14 个）。这一遍没有 `driver.out`，见下面「第四遍」。
- `post-merge-f8dafa22/`：合并后从 main 的干净检出上跑的那一遍（`driver.out`、`summary.txt`、`run.out`、`out/` 14 个）。见最后一节。
- `accept-run.sh`：两遍清单的驱动（key 只进环境变量；要求检出干净；把起跑、跑完时的 Xvfb 数和负载记进 `driver.out`）。`file-m17.py`：收原始记录，逐个按严格的 UTF-8 读。`mk17.py`：本页的生成器——表里的数都从 `run-*/out/` 里抽，抽不到会写「没抽到」；改这一页请改它再重新生成。2026-12-10 只读审查之后加的几段（下面「只读审查与返修」）是手写的，生成器没有跟着改：重新生成会丢掉它们。
- 两遍清单的截图（`/tmp/r32-accept*/shots`）没有入库，也没有逐张打开看。
- `*.log` 被 `.gitignore` 挡着，没收（清单的 `out/exit4-gui.log`）。

## 复现

1. 干净的检出上：`python3 -m pytest -q scripts/tests`（295 条全过；只读审查返修之前是 273 条）。
2. 变异：`python3 mutate.py <检出> <输出目录>`、`python3 mutate2.py <检出> <输出目录>`（每个脚本跑完自己还原，末尾打印「全部还原」）。返修之后的：`python3 mutate3.py <输出文件>`（在本检出上原地改，finally 里按字节还原，末尾核对 sha256）。
3. 清单：`export DSH_LITELLM_API_KEY=…`；`HIVEBOT_REPO=<干净的检出> ACCEPT_APPIMAGE=<0.4.7 的 AppImage> ACCEPT_SQUASHFS_ROOT=<解开的目录> ACCEPT_DIR=<空目录> bash work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh`；跑完数 `pgrep -x Xvfb`，应当和起跑前一样多。检出要放在 `scripts/bot-reap` 白名单的前缀下（`/tmp/bot-wt`、`~/bot` 等，见它的 `ALLOWED_ROOTS`）：放在别处 Xvfb 清不掉，清单结尾会报「多出了 Xvfb」并退出 1。

## 来源

- 现象和第一版的调查：`m16-post-merge-regression-2026-12-10/README.md`「跑完留下的 Xvfb」；AI 幻觉日志 H-104。
- 判据、探针、清单都是我们自己写的（p10 第 7 轮起，见各目录的 README）；`scripts/bot-reap` 的白名单是有意的，没有改。

## 只读审查（PR #61，合并前）与返修（2026-12-10）

- 审的人：只读审查子代理 review-r32，07:49–08:40（America/New_York），审 `27562f3d`（基线 `0ab14fe8`）。结论：**通过，另提 14 条不阻塞**（代码与测试 7 条、文档与证据 7 条），没有高严重度的。报告原文在 `reviews/review-1.md`（没有改动）。
- 它自己做了：逐个提交读 diff；跑了 6 个测试文件共 95 条；做了 6 项变异（R1–R6，**在 `27562f3d` 上全部存活**）；三个小实验（只有 EXIT trap 的脚本收到 SIGINT / SIGTERM / SIGHUP 时 trap 会不会跑、工作目录在白名单外的 Xvfb 清不清得掉、清单结尾配假读数跑四种情形）；两遍清单的读数逐格对原始记录；m18 的 6 处抽查对着两版源码再核一遍；新增的 2856 行里扫了不该进公开仓的东西（0 命中）。
- 它写明没有核对的：另外四处调用方「真的清掉」没有实跑；清单全程没有跑；全量 pytest 没跑；wait-idle 的等待逻辑没有审；K-057 报告其余行号没有逐条复核；两遍清单的截图没有看。

| 编号 | 意见 | 处理 | 证据 |
|---|---|---|---|
| A1 | 新测试只钉写法：审查者的 6 项变异全部存活 | `xvfb_reap_test.py` 从 10 条重写成 30 条：最后挂的 EXIT trap 必须是清 Xvfb 的；三份判据的收尾函数原样抽出来配替身执行；安顿脚本整份跑、中途打断；清单结尾和计数函数配假的跑；探针的循环抽成 `waitQuiet`、用假读数驱动 | `mutation-r3.txt` 的 R1–R6 |
| A2 | 被信号打断时三份只清 Xvfb、不关应用 | 三份改成「收尾函数 + EXIT trap」：没走到结尾就先关应用（故障注入那份再停转发），再清 Xvfb；界面三处核对、故障注入两份是两段——起界面之前只清 Xvfb，起来之后才把收尾换成关应用的（不会去关别人的应用）；安顿脚本自己记关没关过。挂 `INT TERM HUP` 的 trap，退出 143；两处不实的注释改掉。返修的第一版用标志记「起来了」，变异 N13、N17 存活，才改成两段 | N1、N2、N6、N7、N8、N16、N17、N19、N20 |
| A3 | 库文件在、函数不在时不退出 2 | 五处和判定库版那份改成 source 之后用 `declare -F` 确认 | N11；两条行为测试（空的库、别的函数） |
| A4 | 清不清得掉看调用方当时的工作目录 | 启动器（三份拷贝一起）先 `cd "$REPO"` 再起 Xvfb；行为测试从白名单之外的目录调启动器。剩下的限制写进了库的头注释和这里的「复现」：检出放在白名单前缀之外仍然清不掉 | N9、N10；`wait_window_test.py` |
| A5 | 「清不掉」的提示把原因写死 | 带上 `scripts/bot-reap` 的原话；没清掉返回 1 | N4、N5 |
| A6 | 过期注释两处 | 改掉（故障注入那份的 idle → quiet；启动器的「Xvfb 留着不关」） | 静态测试钉着后一处 |
| A7 | 判定库版故障注入自己另一套清法 | 换成库函数 | N12 |
| B1 | 给 K-054 加的那句落到了 K-055 行 | 挪回 K-054 | 已知缺陷清单 |
| B2 | 日志把定向重跑的等待时长写成了 25.5 秒 | 改成 40.8 秒 | work/LOG.md 第 32 轮 |
| B3 | 幻觉日志「第 32 轮四条」、更新说明漏了 H-109 | 改成十四条（先改成十二条，被整改复查查出差 2，见下面 N3），补上 | 幻觉日志、更新说明 |
| B4 | K-055 的计数过期 | 21 行 19 个文件（多的一行是这里的 `accept-run.sh:6`） | 已知缺陷清单、PLAN |
| B5 | 这里的姐妹目录 m18 的 README「59 处都在第 1533 行之前」 | 作者又数了一遍：46 处在前、13 处在后（最晚 3105）；改正，标点残留一并改 | m18 的 README |
| B6 | K-059 引的证据证明不了修好了 | 三处改成「证据是那条测试和变异 M3」 | 上面「两遍的 summary.txt…」那一句；已知缺陷清单；验收表 |
| B7 | 定向重跑的时刻只是第 10 步的 | 改成三步的起止 | 上面「定向重跑」那一段 |

返修之后：变异检查 26 项全部变红、还原后 sha256 一致（`mutation-r3.txt`，脚本是 `mutate3.py`；第一版返修的那一遍在 `mutation-r3a-first.txt`，24 项里 2 项存活）；全量 pytest 295 条（`pytest-r3.txt`）。

## 整改复查（PR #61，合并前）与返修（2026-12-10）

- 审的人：只读子代理 recheck-r32，10:17–10:53（America/New_York），审只读审查那 14 条的返修（提交 `af80569b`）。结论：**通过，另有 11 条不阻塞**，没有高严重度的。报告原文在 `reviews/recheck-1.md`（没有改动）。
- 它自己做了：逐条核 14 条（都属实、都动了）；9 个测试文件 155 条全过（一个文件一个文件跑，10:28–10:32）；自己的 4 项变异（证实下面 N5、N9）；8 个信号实验（假启动器起了替身应用再等 40 秒才返回，第 4 秒、第 45 秒各打断一次；只给脚本发 SIGTERM 一次）；相对 pidfile 的实验（N7）；幻觉日志行数、K-055 计数、mem.diff 的 hunk 位置复算；语法检查。
- 它写明没有核对的：全量 pytest；清单全程；真的 DS-Bot 没有启动过；作者的 26 项变异一项没有重跑（只核了记录和还原后的哈希）；安顿脚本「启动器返回之后被打断」它没测到；K-057 行没有回报告逐条核；PR 的评审记录、CI 没有看。

| 编号 | 意见 | 处理 | 证据 |
|---|---|---|---|
| N1 | 「被打断时先关应用」留着一个窗口：启动器还没返回时被打断，界面核对、故障注入两份不关自己起的应用（实验证实：第 4 秒给进程组 SIGINT，两份都是退出 143、Xvfb 清了、应用还活着） | 两份的收尾改成从调启动器之前就挂着（和安顿脚本一样），只认这个 home 的应用（进程环境里 `DS_BOT_HOME` 指向它，`my_pids`）和自己记下的转发，别人的不碰。新测试让假启动器起了替身再等 6 秒，这期间打断（给整组 SIGINT、只给脚本 SIGTERM 两种） | 变异 U1–U4、F1–F5；`xvfb_reap_test.py` 里名字带 `launcher_is_still_waiting` 的四条 |
| N2 | 安顿脚本在启动器什么都没起（读不到 key，退出码 3）时也往端口上说 Browser.close——端口上可能是别的 home 的应用；文档把它和另两份一起说成「起界面之前只清 Xvfb」 | `close_app` 先看这个 home 上有没有自己的应用，没有就什么都不发；文档改正 | 变异 S1–S3；`test_the_settle_script_does_not_close_anything_when_the_launcher_started_nothing` |
| N3 | 「十三条」「十二条」，实为十四条 | 改正（第 32 轮当时一共十六条，见幻觉日志） | 幻觉日志、这一页、work/LOG.md |
| N4 | 白名单那一句多了开头一个反引号、少一个波浪号 | 改正 | 已知缺陷清单 K-058 行、下面「复现」第 3 条 |
| N5 | 取不到库函数的守卫只有写法检查：把 `exit 2` 改成 `true`，没有测试变红 | 写法检查收紧成认完整的守卫；清单、空闲观感、界面核对三份加整份跑的行为测试（证据目录里那份故障注入判据是原样留着的历史脚本，仓库位置按它自己所在的目录算，走不到守卫那一行） | 变异 G1–G3；`test_the_callers_refuse_to_start_when_the_library_has_no_such_function` 三条 |
| N6 | 判定库版故障注入自己起 Xvfb 的那一处没在仓库根目录下 | 改成先 `cd "$REPO"` | 变异 V1 |
| N7 | 启动器转绝对路径时漏了 `XVFB_PIDFILE`、`GUI_UP_T0`：相对的 pidfile 落到仓库根下面，调用方收尾时读不到，Xvfb 留下（实验证实；现有调用方都给绝对路径） | 一起转；启动器的行为测试改成给相对路径、从别的目录调 | 变异 L1；`wait_window_test.py` |
| N8 | 同类的「自己一套清法」还有四份（崩溃恢复、插件可见性、启动时序采样、带 key 实走）：全等比对、清不掉不出声 | 没做，记进 PLAN 的待办（下一轮） | — |
| N9 | 探针 wait-quiet 这一支的接线没有测试：毫秒数换成 1、读数换成恒返回安静，都没有测试变红 | 接线抽成 `waitQuietCommand`，用假的 evaluate、假时钟驱动 | 变异 P1–P4；`fault_probe_quiet_test.py` |
| N10 | PR 正文没随返修更新 | 合并前更新 | PR #61 |
| N11 | 三条用例走脚本自己的 `app_count`（数本用户全部 DS-Bot 主进程），机器上另有 DS-Bot 时会假红 | 空闲观感那两条在台子里换成只数替身；界面核对、故障注入两份改用 `my_pids` 之后不再数全部应用 | `xvfb_reap_test.py` |

还留着的（都写进了已知缺陷清单 K-058 行和 work/LOG.md）：只给脚本自己发信号（不给整个进程组）时，要等启动器自己返回（最多 60 秒）才收尾；`accept.sh` 自己被打断时不关正在跑的那一步的应用；被打断时应用退不退只有替身验证过；检出放在 `scripts/bot-reap` 白名单的前缀之外仍然清不掉；N8 的四份。

**一次撞车（记 H-121）。** 整改复查在跑信号实验的同时，我在同一台机器上跑了入库的验收清单（`af80569b` 的干净检出，10:16:56–10:38:12）。它的替身应用命令行开头和 DS-Bot 的主进程一样，清单第 12 步（演示）按这个样子数应用，10:37:36 报「健康检查之后应用没有完全退出：app=432578」——432578 是复查者 foot-launch-term 那一遍故意留活的替身（它回话认领，`/tmp/r32-recheck/exp/foot-launch-term/standin.pid` 里就是这个号）。那不是产品的毛病：这一遍 13 步一致，第 12 步 10:50–10:54 单独重跑通过（`rerun-12/`）。

**返修之后（第三版）。** 测试 305 条全过（`pytest-r3b.txt`）。变异检查 34 项（`mutation-r3b.txt`，脚本是 `mutate4.py`、变异表 `mutants-r3.json`、锚点预检 `anchor-check4.py`；每项只跑和它相关的那几条测试）：审查者的 6 项（R1–R6）、库 4 项（N3、N4、N5、N18）、安顿脚本 3 项（S1–S3）、界面核对 4 项（U1–U4）、故障注入 5 项（F1–F5）、守卫 3 项（G1–G3）、启动器 3 项（L1–L3）、判定库版 2 项（V1、V2）、探针接线 4 项（P1–P4）。第一遍（11:20–11:32:02）33 项变红、1 项存活：U2「收尾不看 DONE，关过的再关一次」。它拆的正是多余的那一个标志——收尾本来就按「这个 home 上还有没有自己的应用」判断，结尾那次 close-browser 之后应用已经不在了，看不看 DONE 都一样。把界面核对那份的 DONE 标志去掉（结尾那一行回到 main 上的写法），U1–U4 换了锚点在 11:34:59–11:38:30 重跑，4 项都变红。两遍还原后 sha256 都一致。

返修之后在 `0086dac5` 上又跑了一遍入库的验收清单（第四遍，11:46:58 到 12:09:56）：14 步一致、0 步不一致，Xvfb `:96` 起跑 0 个、结束 0 个。这一遍没有 `driver.out`：驱动脚本自己写的那两行被我拷贝输出时盖掉了（记 H-125），起止取自 `run.out`，Xvfb 数取清单自己数的那一行；负载只有我手动看的两次。第一步 pytest 用了 197 秒（单独跑 186 秒），那段时间负载在 12 以上。

**第三遍（`af80569b`，10:16:56 到 10:38:12；起跑时负载 10.17、结束时 10.14；只读审查那 14 条的返修。整改复查子代理从 10:17 起在同一台机器上跑它的实验）。13 步一致，1 步不一致（第 12 步，撞车，见上）：**

| 步骤 | 结果 | 起止 | 记录 |
|---|---|---|---|
| 01-pytest | 295 passed in 123.34s | 10:16:56–10:19:00 | `run-af80569b/out/01-pytest.txt` |
| 02-fresh-boot | RESULT: PASS on DS-Bot 0.4.7；建立 home-fresh 并装插件 | 10:19:00–10:20:53 | `run-af80569b/out/02-fresh-boot.txt` |
| 02b-settle | 退出码 0：用了 10 秒，点过 1 次 Continue | 10:20:53–10:21:08 | `run-af80569b/out/02b-settle.txt` |
| 03-startup-timing | 第一个 page 0.29 秒，团队窗口页 3.11 秒，相差 2.82 秒 | 10:21:08–10:21:20 | `run-af80569b/out/03-startup-timing.txt` |
| 04-exit-code-4 | 退出码 4：60 秒内没等到团队窗口页；stderr 列出调试口 9446 上现有的页 | 10:21:20–10:22:24 | `run-af80569b/out/04-exit-code-4.txt` |
| 04b-settle | 退出码 0：用了 26 秒，点过 0 次 Continue | 10:22:27–10:22:58 | `run-af80569b/out/04b-settle.txt` |
| 05-crash-recovery | C1 到 C8 共 12 行 OK（委派被暂停、等人决定，点 Continue 后恢复（C4 适用）），`RESULT: PASS on DS-Bot 0.4.7` | 10:22:58–10:26:01 | `run-af80569b/out/05-crash-recovery.txt` |
| 06-idle-look | L1 到 L5 共 6 行 OK（L4 是观察项，不判），`RESULT: PASS on DS-Bot 0.4.7` | 10:26:01–10:27:30 | `run-af80569b/out/06-idle-look.txt` |
| 07-ui-footprint | R1、R2、R3 OK，下拉里 5 项，`RESULT: PASS` | 10:27:30–10:28:26 | `run-af80569b/out/07-ui-footprint.txt` |
| 08-fresh-boot-fi | RESULT: PASS on DS-Bot 0.4.7；为故障注入另建一个 home | 10:28:26–10:29:57 | `run-af80569b/out/08-fresh-boot-fi.txt` |
| 09-provision-fi | 退出码 0（1 秒） | 10:29:57–10:29:58 | `run-af80569b/out/09-provision-fi.txt` |
| 10-fault-injection | 11 项 OK，`RESULT: PASS`；G0 等了 busy(chief:sending)->quiet 25.6s；网关停了以后 16.1 秒出卡片，恢复后 Retry 20 秒回 PONG；带错误的 key 后 1.0 秒出现新卡片，换回后 Retry 3 秒回 PONG | 10:29:58–10:32:19 | `run-af80569b/out/10-fault-injection.txt` |
| 11-clean-install-walk | `RESULT: PASS on DS-Bot 0.4.7`；clone 64.50 秒，安装 28.78 秒（含构建插件），首启到团队窗口页 3.262 秒，点了模型后 5.425 秒出开场，合计 145.9 秒 | 10:32:19–10:34:49 | `run-af80569b/out/11-clean-install-walk.txt` |
| 12-demo | **不一致**（rc=4，期望 0）：没跑完：FAIL [1] 健康检查之后应用没有完全退出：app=432578 engines=——主路径判据的前提不成立，这一遍到此为止；RESULT: ABORTED on 演示 | 10:34:49–10:38:12 | `run-af80569b/out/12-demo.txt` |

结束时那一行是 `app=1 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0`；和期望一致的步骤：13；不一致的步骤：1。那个 `app=1` 是清单用 `pgrep -f` 数应用时把承载命令串的 shell 自己数了进去（按 /proc 一个个看是 0 个）。驱动脚本在清单结束后数到 1 个 Xvfb（不是 `:96`）：当时整改复查的实验正在跑，没有查清是哪一个人的；清单自己数的那一行和事后核对都是 0。

**第四遍（`0086dac5`，11:46:58 到 12:09:56；整改复查那 11 条的返修。另一个会话的 `run_link.py` 循环从 11:44:59 起在同一台机器上起 `Xvfb -displayfd`，不是这个项目的，最晚到 11:55:50；负载是我手动看的两次：起跑前约 20 秒 12.09、12.50、13.01，结束后 9.50、11.23、15.76。这一遍没有 `driver.out`：驱动脚本自己写的那两行被我拷贝输出时盖掉了，见 AI 幻觉日志 H-125；起止取自 `run.out`，Xvfb 数取清单自己数的那一行）。14 步一致，0 步不一致：**

| 步骤 | 结果 | 起止 | 记录 |
|---|---|---|---|
| 01-pytest | 305 passed in 196.19s | 11:46:58–11:50:15 | `run-0086dac5/out/01-pytest.txt` |
| 02-fresh-boot | RESULT: PASS on DS-Bot 0.4.7；建立 home-fresh 并装插件 | 11:50:15–11:52:21 | `run-0086dac5/out/02-fresh-boot.txt` |
| 02b-settle | 退出码 0：用了 14 秒，点过 1 次 Continue | 11:52:21–11:52:40 | `run-0086dac5/out/02b-settle.txt` |
| 03-startup-timing | 第一个 page 0.29 秒，团队窗口页 2.96 秒，相差 2.67 秒 | 11:52:40–11:52:52 | `run-0086dac5/out/03-startup-timing.txt` |
| 04-exit-code-4 | 退出码 4：60 秒内没等到团队窗口页；stderr 列出调试口 9446 上现有的页 | 11:52:52–11:53:56 | `run-0086dac5/out/04-exit-code-4.txt` |
| 04b-settle | 退出码 0：用了 26 秒，点过 0 次 Continue | 11:53:59–11:54:30 | `run-0086dac5/out/04b-settle.txt` |
| 05-crash-recovery | C1 到 C8 共 12 行 OK（委派被暂停、等人决定，点 Continue 后恢复（C4 适用）），`RESULT: PASS on DS-Bot 0.4.7` | 11:54:30–11:57:29 | `run-0086dac5/out/05-crash-recovery.txt` |
| 06-idle-look | L1 到 L5 共 6 行 OK（L4 是观察项，不判），`RESULT: PASS on DS-Bot 0.4.7` | 11:57:29–11:59:02 | `run-0086dac5/out/06-idle-look.txt` |
| 07-ui-footprint | R1、R2、R3 OK，下拉里 5 项，`RESULT: PASS` | 11:59:02–11:59:58 | `run-0086dac5/out/07-ui-footprint.txt` |
| 08-fresh-boot-fi | RESULT: PASS on DS-Bot 0.4.7；为故障注入另建一个 home | 11:59:58–12:01:29 | `run-0086dac5/out/08-fresh-boot-fi.txt` |
| 09-provision-fi | 退出码 0（1 秒） | 12:01:29–12:01:30 | `run-0086dac5/out/09-provision-fi.txt` |
| 10-fault-injection | 11 项 OK，`RESULT: PASS`；G0 等了 busy(chief:sending)->quiet 13.3s；网关停了以后 16.2 秒出卡片，恢复后 Retry 4 秒回 PONG；带错误的 key 后 0.0 秒出现新卡片，换回后 Retry 5 秒回 PONG | 12:01:30–12:03:20 | `run-0086dac5/out/10-fault-injection.txt` |
| 11-clean-install-walk | `RESULT: PASS on DS-Bot 0.4.7`；clone 65.04 秒，安装 31.79 秒（含构建插件），首启到团队窗口页 2.722 秒，点了模型后 7.811 秒出开场，合计 151.8 秒 | 12:03:20–12:05:56 | `run-0086dac5/out/11-clean-install-walk.txt` |
| 12-demo | 19 行 OK，`RESULT: PASS on DS-Bot 0.4.7 × 1`；主路径 73.38 秒；这一遍合计 165.3 秒 | 12:05:56–12:09:56 | `run-0086dac5/out/12-demo.txt` |

结束时那一行是 `app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0`；和期望一致的步骤：14；不一致的步骤：0。清单结束后我手动数过：`:96` 上没有 Xvfb，应用 0 个，全机的 Xvfb 0 个，代理口和调试口都没有监听。

## 第二次整改复查（PR #61，合并前）与返修（2026-12-10）

**谁、什么时候。** 另请一个只读子代理（recheck2-r32，会话默认路由）复查 `af80569b..0086dac5`，11:48–12:27。它没有起 Xvfb、替身应用或 DS-Bot（那时第四遍清单正在跑）；做过的实验是对着假调试口跑真的 `fault-probe.mjs close` 和 `close-browser.mjs`、造带各种环境变量的 sleep 替身看 `my_pids` 认不认、13 项变异。报告原文在 `reviews/recheck-2.md`。

**结论：通过，另提 5 条不阻塞（1 条中等、4 条低）。** 上一轮 11 条逐条都核了：10 条到位，N1 在故障注入那份历史脚本上实际没修好（下面第 1 条）。

| 意见 | 核实 | 怎么处理的 | 改在哪 |
|---|---|---|---|
| 1【中】故障注入的历史脚本「启动器还没返回时被打断也算」不成立：它用探针关应用，探针只认 url 以 `http://127.0.0.1` 开头的页，团队窗口页出现前（约 3 秒）报 `ERR no page`、退出 3，什么都关不掉；测试是靠假 node 一被调就关替身才绿的 | 属实。我用改好的测试先复现了红（3 条） | `close_app` 改成：探针关过之后自己起的应用还在，就再走浏览器级的 `close-browser.mjs`（界面核对那份收尾用的就是它）；假 node 像真的那样分「有那一页」「没有那一页」；「启动器还在等时被打断」的两条用例改成没有那一页的情形，另加一条直接调 `close_app` 的 | `m3-fault-injection…/scripts/fault-injection-check.sh`、`scripts/tests/xvfb_reap_test.py` |
| 2【低】N5 残留：判定库版 `scripts/fault-injection.sh` 的守卫（`v_refuse 2`）改成 `true`，写法检查照样过；测试里的注释说「由上面的写法检查守着」，不对 | 属实 | 把那一行原样抽出来跑：库是空的就退出 2、话里带函数名，库是真的就接着走；注释改正 | `scripts/tests/xvfb_reap_test.py` |
| 3【低】N9 残留：探针 `wait-quiet` 那一支把 `waitQuietCommand(a1)` 改成 `(1)`、把默认的读数和时钟换成假的，都没有测试变红 | 属实 | 两处钉写法（分支里那一行、默认值那一行）；探针要连着界面才能整份跑，这两处没法配替身执行 | `scripts/tests/fault_probe_quiet_test.py` |
| 4【低】K-055 的计数又差 1：`rerun12.sh:6` 也写死了 key 文件的位置（不含 key） | 属实。我按同一数法数了一遍：带扩展名的 21 行 19 个文件，加 `scripts/bot-reap` 一行，共 22 行 20 个文件 | 改数 | 已知缺陷清单、PLAN |
| 5【低】几处数和时刻：「十六条」实为十八条（到这一版是二十一条，见幻觉日志）；这一页里第三遍写成 10:14–10:38，work/LOG.md 里第三遍和单独重跑的时刻也都取整过头了；`rerun-12/` 不记检出和提交号；`pytest-r3b.txt` 不记时刻和提交号 | 属实 | 改；两份记录的来历写在「文件」里，记录本身没有动 | 这一页、work/LOG.md |

**它顺带核过、没问题的**：`my_pids` 不会认错（指向本 home 的 `DS_BOT_HOME`、`DSH_HOME` 各算一个；别的 home、没有变量、前缀相同但不相等的都不算；僵尸读不到环境变量，不算）；守卫都在 trap 之前；305 条和逐文件数；第三遍读数表逐格；变异 34 项；幻觉日志的计数；产品代码没动；全 PR 新增的行里没有凭证。

**它推断、没有试过的**：界面核对和安顿脚本的收尾只发一次 `close-browser.mjs`，等的循环里不重发——应用刚起、调试口还没应答的那约 0.3 秒里打断，会落空。没有改，记进已知缺陷清单 K-058 的「还留着的」。

**返修之后（第四版）。** 测试 309 条（`xvfb_reap_test.py` 41、`fault_probe_quiet_test.py` 10），这两个文件单跑 51 条全过（125.70 秒）。新增变异 6 项（`mutation-r3c.txt`，12:30–12:34:58）：F6 拆掉「探针关不掉就改走浏览器级的那条路」（3 条红）、F7 每次都再发一次浏览器级的 close（3 条红）、G4 判定库版的守卫改成 true（1 条红）、P5 不传毫秒数、P6/P7 换掉默认的读数和时钟（各 1 条红）；都变红，还原后 sha256 一致。四轮合计 79 项。全量 309 条全过（`pytest-r3c.txt`，186.76 秒，12:39:43–12:42:49；提交之前在 worktree 里跑的，文件头记着起止时刻）。

**没做的。** 这一版（合并前的最后一版）没有再跑整遍清单：改的只有故障注入历史脚本的收尾和测试，团队窗口页在时走的还是原来那条路；合并之后从 main 跑的那一遍记在 work/LOG.md 第 32 轮。这一版之后也没有再请子代理看过。第四遍清单的 `driver.out` 被我自己盖掉了（见上面「第四遍」那段，记 H-125）。

## 合并后回测（main `f8dafa22`，2026-12-10）

| 步骤 | 结果 | 起止 | 记录 |
|---|---|---|---|
| 01-pytest | 309 passed in 188.62s | 12:50:26–12:53:36 | `post-merge-f8dafa22/out/01-pytest.txt` |
| 02-fresh-boot | RESULT: PASS on DS-Bot 0.4.7；建立 home-fresh 并装插件 | 12:53:36–12:55:28 | `post-merge-f8dafa22/out/02-fresh-boot.txt` |
| 02b-settle | 退出码 0：用了 13 秒，点过 1 次 Continue | 12:55:28–12:55:46 | `post-merge-f8dafa22/out/02b-settle.txt` |
| 03-startup-timing | 第一个 page 0.27 秒，团队窗口页 2.94 秒，相差 2.67 秒 | 12:55:46–12:55:58 | `post-merge-f8dafa22/out/03-startup-timing.txt` |
| 04-exit-code-4 | 退出码 4：60 秒内没等到团队窗口页；stderr 列出调试口 9446 上现有的页 | 12:55:58–12:57:03 | `post-merge-f8dafa22/out/04-exit-code-4.txt` |
| 04b-settle | 退出码 0：用了 26 秒，点过 0 次 Continue | 12:57:06–12:57:37 | `post-merge-f8dafa22/out/04b-settle.txt` |
| 05-crash-recovery | C1 到 C8 共 12 行 OK（委派被暂停、等人决定，点 Continue 后恢复（C4 适用）），`RESULT: PASS on DS-Bot 0.4.7` | 12:57:37–13:00:31 | `post-merge-f8dafa22/out/05-crash-recovery.txt` |
| 06-idle-look | L1 到 L5 共 6 行 OK（L4 是观察项，不判），`RESULT: PASS on DS-Bot 0.4.7` | 13:00:31–13:02:07 | `post-merge-f8dafa22/out/06-idle-look.txt` |
| 07-ui-footprint | R1、R2、R3 OK，下拉里 5 项，`RESULT: PASS` | 13:02:07–13:03:07 | `post-merge-f8dafa22/out/07-ui-footprint.txt` |
| 08-fresh-boot-fi | RESULT: PASS on DS-Bot 0.4.7；为故障注入另建一个 home | 13:03:07–13:04:40 | `post-merge-f8dafa22/out/08-fresh-boot-fi.txt` |
| 09-provision-fi | 退出码 0（1 秒） | 13:04:40–13:04:41 | `post-merge-f8dafa22/out/09-provision-fi.txt` |
| 10-fault-injection | 11 项 OK，`RESULT: PASS`；G0 等了 busy(chief:sending)->quiet 17.8s；网关停了以后 16.2 秒出卡片，恢复后 Retry 14 秒回 PONG；带错误的 key 后 0.0 秒出现新卡片，换回后 Retry 5 秒回 PONG | 13:04:41–13:06:49 | `post-merge-f8dafa22/out/10-fault-injection.txt` |
| 11-clean-install-walk | `RESULT: PASS on DS-Bot 0.4.7`；clone 62.88 秒，安装 30.80 秒（含构建插件），首启到团队窗口页 2.717 秒，点了模型后 7.735 秒出开场，合计 148.8 秒 | 13:06:50–13:09:23 | `post-merge-f8dafa22/out/11-clean-install-walk.txt` |
| 12-demo | 19 行 OK，`RESULT: PASS on DS-Bot 0.4.7 × 1`；主路径 75.58 秒；这一遍合计 163.1 秒 | 13:09:23–13:13:18 | `post-merge-f8dafa22/out/12-demo.txt` |

**这一遍是什么。** PR #61 合并之后（main 的合并提交 `f8dafa22`，12:45 合并），在它的干净检出（游离的 worktree，`dirty: 0 个文件`）上跑入库的验收清单，12:50:26–13:13:18，共 23 分钟。合并提交的树和合并前的最后一版 `1594b0cb` 相同，所以这一遍也就是那一版「合并前没有再跑整遍清单」的补跑。
负载是驱动脚本用 uptime 读的两次：起跑时 9.23 / 9.56 / 9.82，跑完后 8.66 / 16.07 / 19.39。跑完时的 1 分钟、5 分钟负载比这一轮前几遍跑完时高（第四遍是 9.50 / 11.23），第 12 步用了 235 秒、主路径 75.58 秒——可能有关，没有查。
跑完之后全机 Xvfb 0 个、应用 0、引擎 0，9443–9447 和 4105 端口都没有监听（事后手动数的）。这一遍的 `driver.out` 是脚本自己写的，没有动过。

**没做的。** 这一遍的四张截图没有逐张打开看，也没有入库（`shots/` 不收）；表里的数是脚本从原始记录里抽的，我只对着原始记录核了五格（02b、03、10 的 G0 和两处 Retry、11 的合计、12 的主路径），没有像只读审查那样逐格核。
