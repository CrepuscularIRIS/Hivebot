# 等 DS-Bot 团队窗口时只认真正的团队窗口页（K-053，第 29 轮；两轮返修、两次验收复验之后的小修）

- 基座：DS-Bot 0.4.7（AppImage 解开的 squashfs-root）；Ubuntu 24.04.5 LTS、Xvfb；仓库 main=4041309d 加本分支的改动（提交 73480a65、2111bd37、0f75a836、40d34f9b，以及验收复验之后的小修 f5b9ed27）。本页「读数」全部出自在 f5b9ed27 上用入库的验收清单 `scripts/accept.sh` 跑的那一遍（02:57:46 到 03:21:07，见 `runs/acceptance-summary.txt`）。这台机器 30 核，跑的时候另有别的任务（起跑时 1 分钟负载约 10、结束时约 40，是我用 uptime 看的两次，没有逐段记录），读数里的秒数有抖动；之前几遍的读数见「中间出过的错」最后一小节。第二次验收复验（接手的验收子代理，审 707b6720）的结论是通过，另提 6 条不阻塞的小问题，处理见「改了什么」的最后一小节。
- 复跑人：主 agent（模型 GLM）。独立复核都是子代理，共五次：只读审查（审 PR #58，中 3、低 9）、整改复查（审 PR #59 第一版，中 1、低 10）、验收（重跑 12 步，第一遍 4 步不过）、验收复验（从头跑入库的验收清单，14 步都和期望一致；另提 9 条不阻塞的小问题）、验收复验第二次（上一位先把入库的清单在 707b6720 上从头跑了一遍，14 步一致，做到写结论之前上下文用完；接手的验收子代理自己跑了 pytest 和六项变异检查、核对了那一遍的记录和文档证据，结论通过，另提 6 条不阻塞的小问题）。派发时指定模型会被派发策略拦下，五次都走会话默认路由——用的是不是另一家厂商没有核实。

## 一句话结论

起图形界面的四份 `gui-up.sh`（三份实体，空闲观感那份是软链）和干净安装实走、演示脚本，等窗口时都只认「类型是 page、主机是 127.0.0.1」的那一页，写法收成 `scripts/lib/wait-window.sh`：起图形界面的启动器和干净安装实走取不到它就退出 2（演示脚本经判定库出口报 `RESULT: ABORTED`、退出码 4）；启动器等不到窗口时退出 4，把调试口上实际有的页打出来，并把自己起的应用关掉。两轮返修和复验后的小修之后，七份判据在同一个 home 上按验收清单的顺序全部通过（和期望一致的步骤：14；不一致的步骤：0）。

## 为什么要改

DS-Bot 启动时先出启动窗口（`file://` 的壳），团队窗口页（`http://127.0.0.1:<端口>/`）两秒多以后才出现。旧写法 `grep '127.0.0.1'` 在启动窗口一出现就成立（列表里每一项的调试地址本来就带 127.0.0.1），探针可能连到错的页上（K-053，第 26 轮查出）。返修后的采样（`runs/startup-timing.txt` 和原始样本 `runs/startup-timing-samples.txt`，启动后每 0.2 秒读一次调试口；只列有变化的时间和最后一行）：

| 启动后 | 调试口上的 page 数 | 其中团队窗口页 |
|---|---|---|
| 0.29 秒 | 1（壳窗口） | 0 |
| 0.67 秒 | 2（第二页在了，还不是团队窗口页） | 0 |
| 3.13 秒 | 2 | 1 |
| 5.85 秒 | 1（壳窗口已关）（最后一行） | 1 |

旧写法第 0.29 秒就放行，比团队窗口页出现早 2.84 秒。此前四次测量（第一个 page / 第二个 page / 团队窗口页 / 最后一行）：第一版证据 0.62 / 0.82 / 2.83 / 4.24 秒（早 2.21 秒，采样脚本当时没入库）；返修第一轮 0.29 / 0.59 / 2.56 / 3.79 秒（早 2.27 秒）；返修第二轮 0.28 / 0.66 / 2.88 / 5.84 秒（早 2.60 秒；记录在提交 40d34f9b 里）；验收复验时验收子代理自己跑的那一遍是第一个 page 0.28 秒、团队窗口页 3.43 秒（早 3.15 秒，它的记录没有入库）。形状一致：启动窗口先出，团队窗口页两三秒后才出现；数字有零点几秒的抖动。

## 改了什么

### 第一轮（PR #58，已合并）

- 新增 `scripts/lib/wait-window.sh`：`window_page_ready <端口>` 只读一次；`wait_window <端口> [最多秒] [间隔秒]` 轮询到团队窗口页出现。
- 四份 `gui-up.sh`、`ac1-lib.sh` 改用它；短版不带网关 key 时退出 3。
- 测试 `scripts/tests/wait_window_test.py` 7 条。

### 独立审查之后（返修第一轮，提交 73480a65）

| 审查意见 | 改法 |
|---|---|
| 1（中）找不到库照样起应用，再误报「60 秒内没等到」；ac1-walk 一秒没等 | 启动器 `. …wait-window.sh \|\| { 报错; exit 2; }`；ac1-walk 改 `wait_any_page 8`（有意的宽条件：判 AppImage 到底起没起）|
| 2（中）`REPO` 写死开发机主工作区 | 取 `HIVEBOT_REPO`，没设时取脚本所在的检出 |
| 3（中）新退出码 4 没人接 | 空闲观感先挂收尾、失败带出启动器输出；界面核对把启动器 stderr 存 `gui-up.err`；故障注入的 launch() 看子壳退出码并顺手关掉转发；头注释写明退出码 |
| 4、5（低）时限只数 sleep；limit/step 不校验 | 按墙钟计时；两个参数不是合法数字就返回 2 |
| 6（低）非 JSON、非字典列表打 Traceback；前缀匹配放行仿冒主机 | 明确返回 2；团队窗口页用 `http://127\.0\.0\.1(?::[0-9]*)?/` 整段匹配 |
| 7（低）`WAIT_WINDOW_CURL` 只能是单个命令名，文档却写「数组写法」 | 必须是可执行文件的路径，否则返回 2 |
| 8（低）头注释与夹具写 data:/about:blank | 改成 file:/// 启动窗口 |
| 9（低）测试盲区：按拼写检查、看不到被 source 的文件、demo-run.sh 没改、假 curl 不看参数、真实 curl 没测 | 测试重写为 39 条：假 curl 记下请求的地址并断言；仿冒主机；非清单应答；墙钟；稍后出现；调试口晚开；坏参数；真实 curl（进程内起 HTTP 服务）；四份启动器和 ac1-walk 缺库退出 2；静态检查覆盖 demo-run.sh（每次 launch 后两行内要等窗口）|
| 10、11（低）R3 的死赋值、页面出错被当成找不到、名字没转义、前提没写全 | R3 重写：先确认 Team 页打开了；三处求值先判探针退出码；名字按 JSON 字面量带入；头注释写明 1320×860 与 x 300–720 |
| 12（低）本页读数与记录不符、K-053 说法不准 | 本页重写；KNOWN-ISSUES 的 K-053 行改正 |

返修第一轮中自己又查出、一并改掉的：

- 数应用进程的写法 `pgrep -f '[s]quashfs-root/dsbot'` 会把命令行里带着这几个字的别的进程算进去（这次是采样命令自己）：故障注入判「已经有一个 DS-Bot 在跑」而秒退。三处都改成看命令行开头（`^/[^ ]*/squashfs-root/dsbot( \|$)`，与 crash-recovery 一致）。
- 旧版故障注入脚本起不来界面时直接退出，转发（gateway-proxy.mjs）留在端口上（这次留在 4019）。现在 launch() 失败时先 `proxy_stop` 再退出 4。
- 旧版故障注入脚本靠 `DSBOT_KEYFILE` 传错的 key，环境里已有 key 时会被盖住；现在读出文件里的 key、经环境变量交给启动器（环境变量优先，和 scripts/fault-injection.sh 一致）。
- 界面核对的探针 `ui-probe.mjs` 没有时限：页面被挂起时截图命令卡了 9 分钟（23:02 到 23:12）。现在每条命令默认 20 秒（`UI_PROBE_TIMEOUT_MS` 可改），超时退出 3；连不上调试口时一句话说明并退出 3；截图没存下来时判据判 FAIL。
- 启动时序采样：清单压成一行再入库；没量到团队窗口页时退出 2。

### 整改复查和验收之后（返修第二轮，提交 2111bd37）

| 意见 | 改法 |
|---|---|
| 复查 1（中）三份运行记录早于所用脚本的最后修改；退出码 4 的收尾里 SIGTERM、SIGKILL 两段没实走 | 返修后用入库的验收清单重跑：先在 2111bd37 上跑了一遍（14 步都和期望一致，抽读数时发现安顿脚本会截掉调用方的记录），补一处之后在 0f75a836 上又跑一遍，入库的记录换成后一遍的；之后每改一次脚本都重跑，本页「读数」是最新的一遍；两段收尾用替身进程实走：忽略 SIGTERM 的替身被 SIGKILL 掉（`wait_window_test.py`） |
| 复查 3（低）测试会杀机器上所有的 Xvfb :99 | 测试用 `200 + 进程号 % 700` 的显示号，只清这次新起的 Xvfb |
| 复查 4（低）退出码 2、4 各有一种误报（`WAIT_WINDOW_CURL='curl -s'` 报成没等到；库文件是空的照样起应用） | source 之后先 `declare -F wait_window`，没有就退出 2、不起任何东西；`wait_window` 返回 2 时关掉替身、退出 2 |
| 复查 5（低）退出 3 的报错多列一处 | 只列真的查过的地方；指定文件里没有 key 时回落到本检出的 app/ui/.env |
| 复查 6（低）调用方头注释没写退出码；故障注入新路径退出 4 时没有 RESULT 行 | 各调用方头注释写退出码；故障注入起不来界面时先关转发，再打 `RESULT: ABORTED（…后面的步骤没有跑）`、退出 4 |
| 复查 7（低）旧前缀说法还在三处 | KNOWN-ISSUES 的 K-053、RELEASE-NOTES、`ac1-lib.sh` 改成「http://127.0.0.1 加可选的端口再加 /」 |
| 复查 8、11（低）「输出里不带调试地址」不成立；采样的临时目录不清 | 采样脚本和启动器打印地址时都去掉问号后面的部分（测试守着）；原始样本可以留下（`STARTUP_TIMING_KEEP`），默认清掉临时目录 |
| 复查 9、验收 R2–R4（低）本页读数和出处与记录不符 | 读数由脚本从记录文件里抽出来再填进本页（取不到就报错）；pytest 的原样输出、验收清单的汇总入库（`runs/pytest.txt`、`runs/acceptance-summary.txt`）；指向日志的说法改成「随日志 PR 合并」 |
| 复查 10（低）清点漏了两处 `wait_page()` | 没有并入。记在 KNOWN-ISSUES 的 K-053 行和下面「没做的」 |
| 复查 2（低）静态检查仍按拼写 | 没有改。见下面「没做的」 |
| 验收 R1：故障注入的 G0 只认探针的一种输出 | `idle <秒>` 和 `busy(…)->idle <秒>` 两种都认 |
| 验收 R5 和归因实验：fresh-boot 之后直接跑要求 worker 空闲的判据会被拒 | 新增 `scripts/settle-home.sh`；验收清单在「起了界面又很快退出」的两步之后各安顿一次（见下面「中间出过的错」） |
| 验收：界面核对的成员名写死 | 验收清单从崩溃恢复的输出里取名字；「找不到成员 Bot」时不再先说「不是界面的问题」 |
| 验收（低）：不带 key 的退出码、home 目录不存在、演示脚本的说法 | ac1-walk 不带 key 时明说并退出 3；故障注入的 home 目录不存在时退出 2；demo-run.sh 头注释写明取不到库时经判定库出口报 RESULT: ABORTED、退出码 4 |

### 验收复验之后（提交 f5b9ed27 和 707b6720）

验收子代理复验的结论是通过（它自己把入库的验收清单从头跑了一遍，14 步都和期望一致），另提 9 条不阻塞的小问题，全部处理（第 1、2、3 条是本页的说法，随 707b6720 重新生成本页时改掉；其余 6 条在 f5b9ed27）：

| 它的意见 | 改法 | 守着的那条测试 |
|---|---|---|
| 1（低）本页「复现」写 13 步，清单是 14 步 | 改成 14 步（读数表里 08、09 合成一行） | — |
| 2（低）一句话结论把演示脚本也算进「取不到库就退出 2」 | 改成：启动器和干净安装实走退出 2，演示脚本经判定库出口报 `RESULT: ABORTED`、退出码 4 | — |
| 3（低）对照表写「从 2111bd37 重跑」，入库的记录是 0f75a836 那一遍的 | 如实写成两遍，并说明之后每改一次都重跑 | — |
| 4（低）崩溃恢复的「worker 不空闲」提示没提 `settle-home.sh` | 提示里指向安顿脚本（空闲观感那份早已改） | `test_the_busy_worker_messages_of_both_idle_checks_point_at_the_settle_script` |
| 5、9（低）采样脚本在「应用没有启动」那条路上不做收尾，会留下临时目录；里面还有一段重复的死代码 | 哪条路退出都走收尾（关应用、清自己起的 Xvfb、删临时目录），启动器的退出码原样带出；删掉死代码 | `test_the_startup_timing_script_cleans_up_when_the_app_never_starts` |
| 6（低）安顿脚本收尾之后应用还在时只报个数，退出码仍是 0 | 改成退出 5；头注释写明 | `test_the_settle_script_fails_when_its_own_app_survives_the_close`（应用已退出、还在两种情形） |
| 7（低）K-055 的「19 行（17 个文件）」没算 `scripts/bot-reap:20` | 重数：20 行、18 个文件；写明那一处是有意的白名单，不用改 | — |
| 8（低）sigkill 那条测试断言失败时不清理替身 | 断言包进 try / finally，失败也清 | （它自己做变异检查时留下过一个替身，已清） |

三处行为改动（第 4、5、6 条）都做了变异检查：去掉被测的那一行，对应的测试变红；还原之后 4 条新测试全过。验收子代理自己也做过三项变异检查（去掉启动器里的 SIGKILL、去掉函数检查、去掉 `.split("?")[0]`），测试都变红。

### 第二次验收复验（接手的验收子代理，审 707b6720，2026-12-10 04:14–04:40）

结论是通过，没有阻塞问题。上一位验收子代理先把入库的清单在 707b6720 的干净检出上从头跑了一遍（03:42:07–04:05:20，14 步都和期望一致；和上面「读数」那一遍相比只有秒数不同，外加两处数量上的不同：02b 点 Continue 0 次、用了 64 秒，05 走的是「委派暂停、点 Continue」那一支、12 行 OK），做到写结论之前上下文用完、没留结论。接手的验收子代理没有重跑清单，只核对了那一遍的记录（它的结论里写明了这一点）；它自己跑了 pytest（256 passed）和六项变异检查（上一位的三项，加第 4、5、6 条对应的三项；每一项都跑整份 `wait_window_test.py`，目标测试都变红），逐条核对了上一轮的 9 条，把读数表逐格对回 `runs/`，26 个证据目录的 SHA256SUMS 全部校验通过。它另提 6 条不阻塞的小问题，都已处理：

| 它的意见 | 改法 | 守着的测试 |
|---|---|---|
| 1（低）`docs/product/ACCEPTANCE.md` §5 的 pytest 行还写 `wait_window_test.py` 50 条 | 改成 54 条；加一条测试守着这一行写的总数和逐文件条数（先看着它在 50 对 54 上变红，再改对） | `product_docs_tables_test.py` 里的 `test_the_pytest_line_in_acceptance_matches_what_is_collected` |
| 2（低）同一文件 AC-5 那一行的行尾还写「39 条测试守着」 | 改成 54 条 | —（上一条测试只守 §5 那一行，这一处是人工改的） |
| 3（低）f5b9ed27 的提交说明、本页这一小节的标题、`reviews/README.md` 都写「9 条在 f5b9ed27 里处理」，实际第 1、2、3 条是 707b6720 才改的 | 本页和 `reviews/README.md` 改成「6 条在 f5b9ed27，本页 3 处在 707b6720」；提交说明已经推出去，不改写历史，在 PR 描述和 work/LOG.md 里更正 | — |
| 4（低）`reviews/README.md` 写「原文，没有改动」，实际入库时有 4 个文件各把一个被截断的半个字符换成了 U+FFFD | 如实写明 | — |
| 5（低）两处措辞：「全部处理，各补了测试」（补了测试的是改了行为的几处）；「七份判据重跑都 RESULT: PASS」（启动时序那一步没有 RESULT 行） | 两处都改准 | — |
| 6（低）「库文件是空的」那条测试不替换启动器里起 Xvfb 的那一行，它失败时会留下一个真的 Xvfb :98（两位验收子代理做变异检查时各留下过一个） | 和别的测试一样，把起界面那两行换成空操作和替身；收尾时按进程号清掉这次新起来的 Xvfb 和替身，再报失败 | `test_a_launcher_refuses_when_the_library_file_has_no_wait_window`（做了变异检查：去掉启动器的函数检查，测试变红、不留 Xvfb；再把收尾里清 Xvfb 的两行也去掉，Xvfb :98 就留下了，进程号记下来清掉；还原之后不留） |

加的那条测试让 `pytest` 从 256 条变成 257 条（上面「读数」里的 256 passed 是 f5b9ed27 那一遍的）。

### 第 32 轮：`settle-home.sh` 和 `accept.sh` 各改了两处（提交 25d390b6，PR #61；K-058、K-059）

合并后回测（m16）查出这份清单跑完机器上多一个 Xvfb `:96`。原因、改法和这一轮的读数记在 `work/p10-product-polish/evidence/m17-xvfb-reap-2026-12-10/README.md`，和本目录有关的是：`settle-home.sh` 调启动器时设 `XVFB_PIDFILE`，收尾时用 `scripts/lib/xvfb.sh` 清掉启动器替它起的那个 Xvfb（取不到这个库就退出 2，不起界面）；`accept.sh` 第 04 步同样处理，结尾多数一个 Xvfb（「结束时」那一行写着起跑时和结束时各几个，多出来就判不过）；`step()` 写进汇总的那一行改成按字符截。上面「读数」是 f5b9ed27 那一遍的，没有重读。`scripts/accept.sh`、`scripts/settle-home.sh` 和本目录的 `SHA256SUMS` 因此变了。

## 读数（验收复验之后的小修上；从 f5b9ed27 用 `scripts/accept.sh` 实走；都在 0.4.7 上；时刻取自各记录文件）

| 步骤 | 结果 | 起止时刻 | 记录 |
|---|---|---|---|
| 01 `pytest -q scripts/tests` | 256 passed | 02:57:46–02:58:44 | `runs/pytest.txt` |
| 02 fresh-boot（建 home-fresh 并装插件） | `RESULT: PASS` | 02:58:44–03:00:32 | `runs/acceptance-summary.txt` |
| 02b 安顿 home `settle-home.sh` | 退出码 0：用了 16 秒，点过 1 次 Continue | 03:00:32–03:00:49 | `runs/settle.txt` |
| 03 启动时序采样 `startup-timing.sh` | 第一个 page 0.29 秒，团队窗口页 3.13 秒，相差 2.84 秒 | 03:00:49–03:00:58 | `runs/startup-timing.txt`、`runs/startup-timing-samples.txt` |
| 04 退出码 4 实走（`WAIT_WINDOW_CURL` 指成只答启动窗口的假 curl） | 退出码 4：60 秒内没等到团队窗口页；stderr 列出调试口 9446 上现有的页 `page | Chief — DS Bot | http://127.0.0.1:43437/`；之后 app=0 engines=0 | 03:00:58–03:02:01 | `runs/exit-code-4.txt` |
| 04b 安顿 home | 退出码 0：用了 25 秒，点过 0 次 Continue | 03:02:01–03:02:28 | `runs/settle.txt` |
| 05 崩溃恢复 `crash-recovery-check.sh` | C1 到 C8 共 11 行 OK（恢复形态：Try again 后 worker 自己开了新一轮，没有要人决定的委派，C4 不适用；另一种形态多一行 C4），`RESULT: PASS on DS-Bot 0.4.7` | 03:02:28–03:05:10 | `runs/crash-recovery.txt`、`shots/crash-04-recovered.png` |
| 06 空闲观感 `idle-look-check.sh` | L1 到 L5 共 6 行 OK（L4 是观察项，不判），`RESULT: PASS` | 03:05:10–03:06:49 | `runs/idle-look.txt`、`shots/idle-02-worker-page.png`、`idle-03-chief-page.png` |
| 07 界面三处核对 `gui-footprint-check.sh`（成员 Bot「TEAM_TOOLS」） | R1、R2、R3 OK，下拉里 5 项，`RESULT: PASS` | 03:06:49–03:07:43 | `runs/ui-footprint.txt`、`shots/03-bot-preset-dropdown.png` |
| 08、09 为故障注入建另一个 home | 都通过 | 03:07:43–03:09:31、03:09:31–03:09:32 | `runs/acceptance-summary.txt` |
| 10 故障注入 `fault-injection-check.sh`（不带 F3） | 11 项 OK，`RESULT: PASS`；网关停了以后 16.1 秒出卡片，恢复后 Retry 6 秒回 PONG；带错误的 key 后第一次轮询（0.0 秒）就看到新的「refused this request」卡片，换回后 Retry 5 秒回 PONG | 03:09:32–03:11:38 | `runs/fault-injection.txt`、`shots/fi-01-gateway-down.png` 到 `fi-03-wrong-key.png` |
| 11 干净安装实走 `ac1-walk.sh`（模拟机里 git clone 被测仓库；仪器 = 本仓库） | `RESULT: PASS`；clone 121.3 秒，安装 37.34 秒（含构建插件），首启到团队窗口页 3.293 秒，点了模型后 9.593 秒出开场，合计 217.4 秒 | 03:11:38–03:15:20 | `runs/clean-install-walk.txt` |
| 12 演示脚本 `scripts/demo/demo-run.sh`（1 遍） | 19 行 OK，`RESULT: PASS on DS-Bot 0.4.7 × 1`；主路径 113.6 秒 | 03:15:20–03:21:07 | `runs/demo.txt`、`shots/demo-result-1.png`、`demo-after-uninstall-1.png` |

汇总：结束时：app=0 engines=0 代理口 4105 监听数=0 调试口监听数=0 03:21:08；和期望一致的步骤：14；不一致的步骤：0。截图都亲眼打开核对过。

反例（第一轮做的，返修没有重做）：装回第 7 轮修复之前的插件构建（546febf9），R1、R2、R3 都 FAIL，退出码 1；记录 `runs/ui-footprint-old-plugin.txt`、截图 `shots/03-bot-preset-dropdown-old-plugin.png`。

## 中间出过的错

### 第一轮

- 等窗口函数第一版把 curl 命令写成字符串，整串被当成一个命令名，团队窗口页在却一直等不到。改成直接调用 curl。
- `ac1-lib.sh` 第一版留了回退分支（找不到库就用旧写法），被同一轮写的静态检查拦下。去掉，改为明确报错。
- 界面三处核对的第 3 项复跑时 FAIL：按文字精确点名为「File & shell」的按钮，点到的是侧栏的同名会话行。现在只在设置窗的 Team 页里找那一行。
- 改这一项时自己把坐标写成了「x,y」（探针的 `xy` 要「x y」），一度说成是早就有的旧毛病。查提交历史：旧版写的就是「x y」。更正记在 AI 幻觉日志 H-76。
- 反例第一遍以为全新的 home 里自带 TEAM_TOOLS；没选过模型的全新 home 里 Team 页只有 Chief。建成成员 Bot 后重跑，才是真反例。

### 返修第一轮（22:38 到 23:19 之间）

- 把 key 的来源改成「指定文件优先」，故障注入秒退（退出码 3）。改回环境变量优先，并改 launch() 经环境变量传 key。
- 采样命令自己的命令行里带着 `squashfs-root/dsbot` 这几个字，旧版故障注入的「已经在跑」检查把它当成一个在跑的 DS-Bot。改成看命令行开头。
- 第一次重跑故障注入时转发已经留在 4019 端口上（上一次秒退时留下的）；先 reap 掉，再给脚本补上失败时关转发。
- 启动时序采样第一版：清单是多行 JSON，按行读样本时每一行都被当成一个样本，汇总页全是 0；输出里还带着调试地址（含 token）。压成一行、去掉地址后重跑才得到读数。
- 两次重跑撞在一起：采样脚本和故障注入同时在 home-fresh 上起界面，结果两次都等不到团队窗口页（退出 4 和 ABORTED）。**同一个 home 上一次只能跑一份判据**，写进各脚本的用法行。
- 界面核对的探针卡在截图上 9 分钟：页面被挂起时 `Page.captureScreenshot` 一直不回。给探针加上时限，并让「截图没存下来」判 FAIL。
- 给探针加时限的第一版把 `evaluate` 写成了 `within(...)` 的返回值（不是函数），所有页面命令都报 `TypeError: evaluate is not a function`，那一遍 R1、R2、R3 全 FAIL。改成 `async expression => within(...)` 后重跑通过。
- 跑界面核对时把截图目录指到了证据目录自己，入库的 01-agent-presets.png 被覆盖、多出一个 gui-up.err。已 `git checkout` 还原并删掉多余的文件。

### 返修第二轮（00:10 到 00:40 之间）

- 验收清单第一版（没入库）把「起了界面又很快退出」的两步（采样、退出码 4 实走）排在要求 worker 空闲的三步前面，共用一个 home：fresh-boot 无界面跑、收尾直接停引擎，worker 报完结果的那一轮可能还没结束；之后界面起来又很快退出两次，DS-Bot 就记成「反复重启打断」，不再自动续跑，停下等人点 Continue（协调库里 `pause_reason=repeated_restart_interruption`）。于是崩溃恢复、空闲观感在前提检查上被拒。验收子代理做归因实验定位到这一步（直接跑全过；中间插两步就中止）。入库的 `accept.sh` 在这两步之后各加一步「安顿」（`settle-home.sh`：起界面，有暂停的委派就点 Continue，等 worker 空闲，再优雅退出）。这件事本身记成 K-054（fresh-boot 收尾前不等 worker 空闲，没修）和 K-056（归 DS-Bot 的行为）。
- 界面核对的成员名写死成「File & shell」。成员 Bot 的名字是 Chief 在每个 home 里自己起的（见过 Ops、TEAM_TOOLS、Worker）。验收清单改成从崩溃恢复的输出里取。
- 第一版清单用 `grep -c '一致'` 数通过的步骤，把「不一致」也数进去（印「通过 12」，实际 8）。入库的清单用每步的计数。
- 故障注入的 G0 只认探针的一种输出（`idle <秒>`），探针也可能回 `busy(…)->idle <秒>`。验收时 Chief 用了 25 秒空下来，被判「240 秒内没有空下来」。两种都认。
- 新加的退出码测试第一版全绿，却是假的：替身是带 `#!` 的脚本文件，内核按文件路径执行，命令行开头不是伪造的名字，启动器从没认出它。做变异检查（去掉收尾里的 SIGKILL）才发现对应的测试不红。改成 `exec -a` 加 `bash -c` 之后重做变异检查：去掉 SIGKILL，测试变红。
- 变异检查和第一版测试留下 10 个替身进程，逐个核对命令行之后按进程号清掉。
- 新写的安顿脚本把启动器的输出重定向到 `${SETTLE_OUT:-/dev/stdout}`：调用方的输出是普通文件时（验收清单就是这样），`> /dev/stdout` 会把这个文件截掉，两步「安顿」的记录丢了头一行。在 2111bd37 上跑的那一遍（14 步都和期望一致）从记录里抽读数时取不到起点才发现。改成没设 `SETTLE_OUT` 时不重定向（提交 0f75a836），先写了一条会红的测试再改；然后在 0f75a836 上重跑整份清单（01:14:48 到 01:38:02，14 步都和期望一致；这一遍的读数是干净安装合计 223.4 秒、演示主路径 85.15 秒，机器负载约 50；记录在提交 40d34f9b 里）。
- README 第一版有三处读数和记录对不上（「18 项 OK」，记录是 19 行；演示脚本和干净安装实走的起点记录里没有），还凭印象写了「输出里不带调试地址」——其实记录是手工抹的。这一版的读数由脚本从记录里抽出来再填。

### 验收复验之后（2026-12-10 01:35 起）

- README 第二版（提交 40d34f9b）又有三处说法和证据对不上（复现一节的步数、演示脚本的退出码、重跑的提交号），K-055 的行数也漏了一处，都是验收子代理复验时指出的。这一版改掉。教训：证据页写完要逐句对着记录和代码读一遍；数「有几个文件」时不能按扩展名挑文件。
- 复验指出的两处没收紧的地方（安顿脚本的退出码、采样脚本的早退）都改了。给安顿脚本写测试时，假的 `close-browser.mjs` 里用了 `require("fs")`：.mjs 是 ESM，没有 require，脚本一启动就出错，而启动器把它的报错丢掉了，从外面只看到「应用和引擎=1 个」。我先怀疑是时序竞争（替身还没写下自己的进程号），改了一版仍然失败；把那个文件单独拿出来跑一次才看到 ReferenceError。改成 `import fs from "node:fs"`，并让它等到进程号文件出现再关替身。手工重放要用和被测对象同一种文件（`node -e` 默认是 CommonJS，所以手工那次是好的）。记在 AI 幻觉日志 H-99。

## 没做的

- 只在 0.4.7、Ubuntu、Xvfb 上跑过。Windows 真机没有（那边由 install.ps1 起，不用这些脚本）。
- 带断网（F3）的故障注入这两轮返修都没有重跑（更早一轮跑过，约 8 分钟）。
- `fresh-boot.sh` 等不起图形界面的判据不涉及；各份判据里的页面探针（mp-hands.mjs、crash-probe.mjs、fault-probe.mjs）按地址挑团队窗口页的写法没有改。`ui-probe.mjs` 的页选择规则没改（先按地址挑，挑不到就用第一个 page），只加了时限。
- `scripts/fault-injection.sh:106–116`、`scripts/stored-key-walk.sh:104–114` 各自的 `wait_page()`（按前缀挑页，行为和 `wait_window` 相同）没有并入库。
- 静态检查仍是按拼写查（必须调用、不许 `|| true`、不许 `grep "page"` / `127.0.0.1`），编得像的伪造启动器能通过；行为靠假 curl 的测试守着。
- 启动器收尾里 SIGTERM、SIGKILL 两段只在替身上测过（真实应用都走 Browser.close）。
- `fresh-boot.sh` 收尾前不等 worker 空闲（K-054）；`scripts/` 和 p10 各证据目录里还有 20 行（18 个文件）把开发机路径写死（K-055；其中 `scripts/bot-reap:20` 是有意的白名单）。

## 文件

- `scripts/wait-window.sh`（`scripts/lib/wait-window.sh` 的副本）、`scripts/startup-timing.sh`（启动时序采样）、`scripts/settle-home.sh`（安顿 home）、`scripts/accept.sh`（验收清单）。
- `runs/acceptance-summary.txt`（清单的汇总；各步的起止时刻和最后一行）、`runs/pytest.txt`、`runs/settle.txt`、`runs/startup-timing.txt`、`runs/startup-timing-samples.txt`（采样的原始样本，已确认不含 token）、`runs/exit-code-4.txt`、`runs/crash-recovery.txt`、`runs/idle-look.txt`、`runs/ui-footprint.txt`、`runs/fault-injection.txt`、`runs/clean-install-walk.txt`、`runs/demo.txt`。
- `runs/guiup.txt`（第一轮的记录：长版、短版两份启动器在 0.4.7 上各直接起了一次界面，rc=0，4.4 秒 / 5.1 秒，20:38:53、20:39:05）。
- `runs/startup-timing.txt` 之前的第一版测量 `runs/startup-timing-first-measurement.txt`（采样脚本当时没入库）。
- 反例：`runs/ui-footprint-old-plugin.txt`、`runs/ui-footprint-old-plugin-first-try.txt`。
- `reviews/`：这一轮子代理落盘的报告，原样入库（验收第一遍的报告和汇总、整改复查的实验结果、验收复验的报告和它重跑的各步记录、第二次复验的结论和上一位的工作笔记、上一位在 707b6720 上那一遍的记录、接手那位自己做变异检查的脚本和输出；上一位那一遍的 13 张截图没有入库），见那里的 README。**缺项**：只读审查的 12 条和整改复查的 11 条意见原文只在会话消息里，没有落盘，上面「改了什么」的两张对照表是转述。
- `shots/crash-04-recovered.png`、`idle-02-worker-page.png`、`idle-03-chief-page.png`、`03-bot-preset-dropdown.png`（现在的插件：下拉里只有 5 个内置预设）、`03-bot-preset-dropdown-old-plugin.png`（修复之前的插件：多两项）、`fi-01-gateway-down.png`、`fi-02-gateway-back-retry.png`、`fi-03-wrong-key.png`（故障注入）、`demo-result-1.png`、`demo-after-uninstall-1.png`（演示脚本）。都亲眼打开核对过。

## 复现

整份验收清单（这一遍 02:57:46 到 03:21:07，约 25 分钟；工作目录默认 /tmp/hivebot-accept，占用显示号 :96、调试口 9443–9447、代理口 4105）：

```bash
export DSH_LITELLM_API_KEY=<网关 key>          # 只进环境，脚本不打印它
export ACCEPT_APPIMAGE=<DS-Bot 0.4.7 的 AppImage>
export ACCEPT_SQUASHFS_ROOT=<0.4.7 解开的 squashfs-root>
bash work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh
```

清单自己建 home、按顺序跑 14 步（上面「读数」的表里 08、09 合成一行），退出码 0 表示每步都和期望一致（04 期望退出码 4）。要求 worker 空闲的判据（崩溃恢复、空闲观感）之前要先安顿 home：`settle-home.sh <试验目录> <隔离 home>`。

单独跑某一份（前提同上；**同一个 home 上一次只能跑一份判据**）：

```bash
E=work/p10-product-polish/evidence
bash $E/m15-wait-window-2026-12-09/scripts/startup-timing.sh <试验目录> <隔离 home>            # 显示 :96、调试口 9446
HIVEBOT_REPO=$PWD bash $E/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh <试验目录> <隔离 home> :96 9445 /tmp/shots
HIVEBOT_REPO=$PWD bash $E/m2-idle-look-2026-12-08/scripts/idle-look-check.sh <试验目录> <隔离 home> :96 9447 /tmp/shots
HIVEBOT_REPO=$PWD bash $E/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh <试验目录> <隔离 home> /tmp/shots '<成员 Bot 的名字>'
bash $E/m1-clean-install-2026-12-09/scripts/ac1-walk.sh <运行目录> <DS-Bot 0.4.7 的 AppImage>
bash scripts/demo/demo-run.sh <运行目录> <DS-Bot 0.4.7 的 AppImage> 1
# 故障注入要一个网关地址指向代理端口的 home（做法见 m3-fault-injection 的 README「复现」）
bash $E/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh <fi 试验目录> <fi home> :96 9445 4103 /tmp/shots
```

启动器的 key 来源：环境变量 `DSH_LITELLM_API_KEY`，没有就读调用方指定的 `DSBOT_KEYFILE`，再没有就读本检出的 `app/ui/.env`；三处都没有时退出 3（没有起任何东西）。

退出码（启动器 `gui-up.sh`）：0 成功；2 取不到 `scripts/lib/wait-window.sh`，或 `wait_window` 用不了（没有起任何东西，或替身已关）；3 读不到网关 key（没有起任何东西）；4 等不到团队窗口页（已把自己起的应用关掉，调试口上现有的页打在 stderr）。各调用方的退出码写在它们自己的头注释里；演示脚本取不到库时经判定库出口报 `RESULT: ABORTED`、退出码 4。

安顿脚本 `settle-home.sh`：0 安顿好，退出之后没有留下应用和引擎；1 到时限还没安顿好（或这个 home 里没有 worker Bot）；2 用法不对；3、4 启动器的退出码原样带出；5 活已经收完，但退出之后这个 home 上还有应用或引擎没退。采样脚本 `startup-timing.sh`：0 量到了；2 没量到团队窗口页；启动器没把应用起起来时，它的退出码原样带出。

## 来源

- K-053、K-054、K-055、K-056：`docs/product/KNOWN-ISSUES.md`；第 26 轮的评估 `work/p10-product-polish/evidence/m12-fault-injection-verdict-2026-12-09/README.md`。
- 五次独立复核的逐条处理记在 work/LOG.md 第 29 轮（随日志 PR 合并）；落了盘的报告原样收在 `reviews/`，没落盘的见「文件」里说的缺项。
- 探针按地址挑团队窗口页的写法见 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/mp-hands.mjs`。
