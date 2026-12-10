# 判据脚本自己起的 Xvfb 会清掉；清单的汇总按字符截断；故障注入的对照先等 home 安静（K-058、K-059、K-060，第 32 轮，PR #61）

- **被测的**：我们自己的判据脚本、探针和入库的验收清单。产品代码（`app/`、`scripts/dsbot-provision`、`scripts/fresh-boot.sh`）没有改动。
- **基座与环境**（都和 PLAN 里写死的基线一致）：DS-Bot 0.4.7（AppImage 的 sha256 以 `scripts/dsbot-provision/README.md` 为准），内嵌 DSH 0.2.2-rc.5，自带网关 LiteLLM、模型 `glm-5.3-flash`；Ubuntu 24.04.5 LTS，Xvfb，30 核的开发机（同时有 GPU 训练在跑，负载约 10）。
- **被测的提交**：`25d390b6`（K-058、K-059 修完，第一遍清单）和 `442f136b`（又修了 K-060，第二遍清单）。两遍都是从干净的检出跑 `m15-wait-window-2026-12-09/scripts/accept.sh`。
- **谁做的、谁核过**：实现、测试、变异检查和两遍清单都是主 agent（GLM）自己做的；本页入库时还没有第二家人复核（见 work/LOG.md 第 32 轮和 PR #61 里之后的记录）。

## 一句话结论

K-058、K-059 修掉了，第二遍清单 14 步都和期望一致：结束时应用 0、引擎 0，Xvfb `:96` 起跑时 0 个、结束时 0 个（以前每跑一遍多一个），两份汇总都是合法的 UTF-8。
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

两遍的 `summary.txt`、`run.out` 都按严格的 UTF-8 读过一遍，都能读。第一遍第 10 步的输出照原样留着（下面 K-060 用它）。

**定向重跑（开发机上的检查，不是入库的证据）。** 修 K-060 的时候只把 08、09、10 三步在一个新的试验目录上重跑（`fi-rerun-pass/`，07:10:32 到 07:12:56）：第 10 步 11 项 OK，G0 等了 busy(chief:sending)->quiet 40.8s（这一遍等到的是 Chief 自己在忙；「worker 在忙」那种情形只有单测和变异检查覆盖，实跑没撞上），对照 5 秒回 PONG。它之前还有一遍同样的定向重跑没过：探针第一版送进页面的那串文字没带函数的定义，页面上报 `ReferenceError: CHIEF is not defined`，`wait-quiet` 等到 240 秒超时——那一遍的输出没有留（目录被第二遍覆盖了），补了 `test_the_state_expression_runs_on_its_own_in_the_page` 这条测试和变异 Q7。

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
- `accept-run.sh`：两遍清单的驱动（key 只进环境变量；要求检出干净；把起跑、跑完时的 Xvfb 数和负载记进 `driver.out`）。`file-m17.py`：收原始记录，逐个按严格的 UTF-8 读。`mk17.py`：本页的生成器——表里的数都从 `run-*/out/` 里抽，抽不到会写「没抽到」；改这一页请改它再重新生成。
- 两遍清单的截图（`/tmp/r32-accept*/shots`）没有入库，也没有逐张打开看。
- `*.log` 被 `.gitignore` 挡着，没收（清单的 `out/exit4-gui.log`）。

## 复现

1. 干净的检出上：`python3 -m pytest -q scripts/tests`（273 条全过）。
2. 变异：`python3 mutate.py <检出> <输出目录>`、`python3 mutate2.py <检出> <输出目录>`（每个脚本跑完自己还原，末尾打印「全部还原」）。
3. 清单：`export DSH_LITELLM_API_KEY=…`；`HIVEBOT_REPO=<干净的检出> ACCEPT_APPIMAGE=<0.4.7 的 AppImage> ACCEPT_SQUASHFS_ROOT=<解开的目录> ACCEPT_DIR=<空目录> bash work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh`；跑完数 `pgrep -x Xvfb`，应当和起跑前一样多。

## 来源

- 现象和第一版的调查：`m16-post-merge-regression-2026-12-10/README.md`「跑完留下的 Xvfb」；AI 幻觉日志 H-104。
- 判据、探针、清单都是我们自己写的（p10 第 7 轮起，见各目录的 README）；`scripts/bot-reap` 的白名单是有意的，没有改。
