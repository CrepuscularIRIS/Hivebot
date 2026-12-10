# PR #59 第三轮复验结论（verdict-3）

- 对象：PR #59，分支 p10-r29-review-fixes，头 707b6720（40d34f9b → f5b9ed27「9 条小问题」→ 707b6720「在 f5b9ed27 上重跑清单、换读数和证据、新增 reviews/」）。检出 /tmp/r29-accept-3/src：707b6720，`git status --short` 0 行；`git ls-remote` 远端分支头仍是 707b6720（04:38 查）。
- 谁做的：验收子代理 accept3-r29，接手 accept-r29（它复验到一半上下文用完，笔记在 notes.md），2026-12-10 04:14–04:40。时刻都是这台机器的本地时间（America/New_York）。
- 平台：Ubuntu 24.04.5 LTS，内核 7.0.0-44-generic，x86_64；Python 3.13.5、pytest 9.0.3、node v22.23.4、bash 5.2.21；DS-Bot 0.4.7（AppImage 解开的 squashfs-root）。
- 对仓库只读：没有 push、评论、合并，没有改 src。原始输出都在这个目录里（清单在第九节）。

## 一、结论：通过

**阻塞问题：没有。**

依据四条：

1. 上一轮提的 N1–N9 九条都解决了（N4–N9 的代码和文档改动在 f5b9ed27；N1–N3 是 m15/README.md 的文档改动，落在 707b6720）。逐条见第三节。
2. 我自己跑的：`python3 -m pytest -q scripts/tests` → rc=0，`256 passed in 58.18s`（04:20:18–04:21:17）。六项变异检查，每一项的目标测试都变红，还原后四个文件和变异前逐字节相同。见第四节。
3. 上一位（accept-r29）在 707b6720（dirty 0）上从头跑的入库验收清单：**14 步和期望一致、0 步不一致**，accept.sh rc=0（03:42:07–04:05:20）。和作者入库的那一遍（f5b9ed27，02:57:46–03:21:07，也是 14 / 0）比，判据结果没有不一致，只有秒数不同，外加两处数量上的不同（05 的恢复形态、02b 点 Continue 的次数），都是 README 写明会出现的。**这一遍是上一位跑的，我只核对了记录，没有重跑。** 见第五节。
4. 707b6720 的说法和证据对得上：README 读数表 13 行（14 步）逐格对 runs/ 都对；26 个证据目录的 SHA256SUMS 全部 OK；runs/、reviews/ 里没有网关 key 或带 token 的地址；四份文档的改动行里只有几处旧数和措辞（F1–F5）。见第六节。

**不阻塞的新问题 6 条（F1–F6）**：5 条是文档里的旧数、归属和措辞，1 条是测试的观察。都可以并进日志 PR；改了 docs/ 之后跑一遍 `pytest -q scripts/tests` 就行（有测试守着文档表格的计数），不用为它们重跑验收清单。

## 二、新发现（都不阻塞；阻塞的没有）

| 编号 | 级别 | 位置 | 问题 | 怎么改 |
|---|---|---|---|---|
| F1 | 低，文档 | docs/product/ACCEPTANCE.md:94 | pytest 那一行仍写 `wait_window_test.py` 50 条；实际 54 条（`--collect-only`；同一文件 :51、:130 和 KNOWN-ISSUES.md:75 都已写 54）。就是上一位的 Q1，属实。同一行其它 8 个文件的条数（24、8、10、5、9、8、6、4）都对，只有这一项旧了 | 50 → 54 |
| F2 | 低，文档 | docs/product/ACCEPTANCE.md:51 | 这一行前面写「wait_window_test.py 54 条」，行尾却写「39 条测试守着」。39 是 73480a65 时的数；40d34f9b 起测试已是 50 条、这一行只改了前面那处，f5b9ed27 改成 54 时又只改了前面那处 | 39 → 54 |
| F3 | 低，文档归属 | f5b9ed27 的提交说明；m15/README.md:73；reviews/README.md:15 | f5b9ed27 的说明写「9 条小问题全部处理」，README.md:73 的小节标题写「验收复验之后（提交 f5b9ed27）」，reviews/README.md:15 写「复验提的 9 条在下一个提交里处理」。实际 N1–N3（m15/README.md:8、:58、:180 三处说法）是 707b6720 才改的：`git show f5b9ed27:m15/README.md` 里「里的 13 步」「从 2111bd37 重跑」都还在。幻觉日志 H-96 的纠正办法一栏如实写了「README 重新生成时改掉」 | 三处的说法改成「6 条在 f5b9ed27，README 的 3 处在 707b6720」 |
| F4 | 低，文档 | reviews/README.md:3 | 「都是子代理写在工作目录里的原文，没有改动」。入库的 acceptance-1-run/run.out、rerun-b.out 和 /tmp/r29-accept 里的原件不是逐字节相同：各有一个被截断的多字节字符（原件是非法 UTF-8）换成了 U+FFFD，其余逐字节相同（run.out：第 638 字节处 `EF BC` 后面缺一个字节 → `EF BF BD`；rerun-b.out：第 1087 字节处只有一个 `E8` → `EF BF BD`）。内容没有实质改动，但严格说不是「没有改动」。summary.txt、summary-b.txt 的原件已经不在，我没法比（上一位比过，说是同一种差别） | 改成「除了把两处被截断的半个字符换成 U+FFFD，没有改动」 |
| F5 | 低，措辞 | docs-public/RELEASE-NOTES.md:13；docs/product/ACCEPTANCE.md:51 | RELEASE-NOTES:13「全部处理，各补了测试」：补了测试的是第 4、5、6 条（第 8 条本身就是测试的修补）；第 1、2、3、7 条是文档改动，没有测试（m15/README.md:79–85 的对照表这一列写的是「—」）。ACCEPTANCE.md:51「七份判据…重跑都 RESULT: PASS」：启动时序那一步没有 RESULT 行（只有「第一个 page…相差 2.84 秒」和 rc=0），其余六份有 | 前者改成「行为改动补了测试」；后者把启动时序单说，或改成「都通过」 |
| F6 | 低，观察 | scripts/tests/wait_window_test.py:391 | test_a_launcher_refuses_when_the_library_file_has_no_wait_window 不替换启动器里起 Xvfb 的那一行，所以它失败时会留下一个真的 Xvfb :98（启动器 :51–54 起的，:14 写明「留着不关」）。我做 M2 时实测到：PID 421601。测试通过时不会发生 | 测试里加 finally 按 PID 清掉，或者像别的测试那样把那一行替换成空操作 |

顺带看到、与本 PR 无关的两处：
- app/ui/renderer-grok/assets/SHA256SUMS 的 20 条都对应不到文件（`sha256sum -c` 全是 No such file or directory）。app/ 自 4041309d 起在这个分支上没动，是 main 上原有的。
- reviews/README.md:15「复验之后没有再请子代理看」写的时候是对的；这份结论出来之后要更新一句。

## 三、N1–N9 逐条核对（都在 707b6720 上核对；「改在哪个提交」一列是 `git log 40d34f9b..707b6720 -- <文件>` 和 `git show <提交> -- <文件>` 查的）

路径前缀：E = work/p10-product-polish/evidence，m15 = E/m15-wait-window-2026-12-09，m3 = E/m3-crash-recovery-2026-12-08。

| 条 | 上一轮的意见（40d34f9b 上） | 现在的位置（707b6720） | 守着的测试 | 改在哪个提交 | 结论 |
|---|---|---|---|---|---|
| N1 | m15/README.md:157「按顺序跑…13 步」 | m15/README.md:180「按顺序跑 14 步（上面「读数」的表里 08、09 合成一行）」；:4、:75 也写 14。清单 m15/scripts/accept.sh:41–62 共 14 个 step（01、02、02b、03、04、04b、05–12） | — | 707b6720（f5b9ed27 没动这份 README） | 解决 |
| N2 | m15/README.md:8 把演示脚本并列进「取不到它就退出 2」 | m15/README.md:8「起图形界面的启动器和干净安装实走取不到它就退出 2（演示脚本经判定库出口报 RESULT: ABORTED、退出码 4）」，和 scripts/demo/demo-run.sh:7–8 的头注释一致 | — | 707b6720 | 解决 |
| N3 | m15/README.md:58「从 2111bd37 重跑一遍，记录全部换成新的」 | m15/README.md:58「先在 2111bd37 上跑了一遍（14 步都和期望一致…），补一处之后在 0f75a836 上又跑一遍，入库的记录换成后一遍的；之后每改一次脚本都重跑，本页「读数」是最新的一遍」 | — | 707b6720 | 解决 |
| N4 | m3/scripts/crash-recovery-check.sh:80 的报错语还是「用 fresh-boot.sh 刚建好的 home 再跑」 | m3/scripts/crash-recovery-check.sh:80「先让它把上一轮收完（…/m15-wait-window-2026-12-09/scripts/settle-home.sh），或者换一个 fresh-boot.sh 刚建好的 home 再跑」 | wait_window_test.py:522 test_the_busy_worker_messages_of_both_idle_checks_point_at_the_settle_script | f5b9ed27 | 解决 |
| N5 | m15/scripts/startup-timing.sh:24「应用没有启动」的早退不经过收尾，留下 mktemp 目录 | startup-timing.sh:24–34 收尾做成 cleanup()；:36–40 早退走 `cleanup; exit "${RC0:-4}"`（:39，启动器的退出码原样带出）；:87 正常路也调 cleanup | wait_window_test.py:531 test_the_startup_timing_script_cleans_up_when_the_app_never_starts（假启动器退出 3；断言 rc=3、输出里有「收尾：」、TMPDIR 是空的） | f5b9ed27 | 解决 |
| N6 | m15/scripts/settle-home.sh:29–33、:60 收尾后应用还在只报个数，仍退出 0 | settle-home.sh:31（LEFT、SETTLE_CLOSE_WAIT）、:35（收尾后记下还在的个数）、:66 `[ "$LEFT" = 0 ] \|\| { …; exit 5; }`、:67 exit 0；头注释 :12–15 写明 0–5。验收清单 accept.sh:44、:49 这两步期望 rc=0，退出 5 会被记成不一致 | wait_window_test.py:554 test_the_settle_script_fails_when_its_own_app_survives_the_close[app-exited｜app-still-alive] | f5b9ed27 | 解决 |
| N7 | docs/product/KNOWN-ISSUES.md:25（K-055）「19 行（17 个文件）」没算 scripts/bot-reap:20 | KNOWN-ISSUES.md:25「20 行（18 个文件）…第一版数成 19 行、17 个文件，漏了没有扩展名的 scripts/bot-reap…另有 scripts/bot-reap:20 一行，那是有意的——它是允许清理的根目录白名单，不用改」 | — | f5b9ed27 | 解决 |
| N8 | scripts/tests/wait_window_test.py 的 sigkill 那条测试失败时不清理替身 | wait_window_test.py:433–441：断言包进 try / finally，finally 里对 fake_app_pids 逐个 SIGKILL（:467–482、:554–599 的两条也是） | — | f5b9ed27 | 解决 |
| N9 | m15/scripts/startup-timing.sh:45–50 重复的 if not body.strip() | startup-timing.sh:61 只剩一处（f5b9ed27 的 diff 删掉了前面那一段） | 同 N5 | f5b9ed27 | 解决 |

我自己复核的两处：
- N7 的数：`git grep -n -F '/home/lingxufeng/bot' -- scripts work/p10-product-polish/evidence`，只算脚本（.sh / .py / .mjs 和没有扩展名的）：scripts 2 个文件 2 行（demo-launch.mjs:12、bot-reap:20）、m2-ui-footprint 1 个文件 1 行、m3-startup-convergence 4 个文件 4 行、m8 1 个文件 1 行、m10 1 个文件 2 行、m11-upstream-049-eval 9 个文件 10 行，合计 18 个文件 20 行，和 K-055 写的一致。
- f5b9ed27 时 README 还没改：`git show f5b9ed27:m15/README.md` 里仍有「里的 13 步」「从 2111bd37 重跑」各 1 处。N1–N3 是纯文档改动，落在 707b6720（见第 4 节的新发现）。

## 四、我自己跑的：pytest 和六项变异检查

- pytest：在检出 /tmp/r29-accept-3/src 里 `python3 -m pytest -q scripts/tests`，2026-12-10 04:20:18–04:21:17（负载 9.67 → 10.17），rc=0，`256 passed in 58.18s`。跑完 `git status --short` 仍是 0 行、HEAD 707b6720。原样输出在 mutation-own/pytest.txt。`--collect-only`：scripts/tests 共 256 条，其中 wait_window_test.py 54 条。
- 变异检查：在我自己新建的副本 /tmp/r29-accept-3-own/mut 上做（rsync 自检出、不带 .git），检出没动。脚本 mutation-own/mut-own.sh，日志 mutation-own/exp.log，每一项 pytest 的完整输出在 mutation-own/{baseline,M1,M2,M3,MA,MB,MC}.txt。04:23:15–04:26:57（负载 11.78 → 8.93）。
  和上一位的做法有一处不同：我每一项都跑整份 wait_window_test.py（54 条），不只跑目标那一条，所以除了目标测试，还能看到有没有别的测试跟着变红。

| 项 | 改了什么 | 变红的测试 | 结果 |
|---|---|---|---|
| 基线 | 没改 | 无 | 54 passed in 30.03s |
| M1 | m3/scripts/gui-up.sh 删掉收尾里的 `kill -9 $pids`（:46） | test_a_launcher_that_never_sees_the_team_window_closes_its_own_app_and_exits_4[sigkill]（`替身进程还在：启动器没关掉自己起的应用`，`assert [416182] == []`）；另有 test_the_three_launcher_copies_are_byte_identical（见下） | 2 failed, 52 passed |
| M2 | gui-up.sh 删掉 `declare -F wait_window`（:20） | test_a_launcher_refuses_when_the_library_file_has_no_wait_window（`assert (4 == 2)`：没有这道检查，启动器照样往下走，wait_window: command not found，最后退出 4）；另有 test_the_three_launcher_copies_are_byte_identical | 2 failed, 52 passed |
| M3 | gui-up.sh:83 去掉 `.split("?")[0]` | test_a_launcher_that_sees_the_team_window_prints_its_address_without_the_token（`assert 'SECRETTOKEN123' not in …`：假 token 被打出来了）；test_place_that_print_page_addresses_keep_only_what_precedes_the_question_mark（静态检查：`.split("?")[0]` 只剩 1 处，要求至少 2 处）；另有 test_the_three_launcher_copies_are_byte_identical | 3 failed, 51 passed |
| MA | m15/scripts/settle-home.sh 删掉退出码 5 那一行（:66） | test_the_settle_script_fails_when_its_own_app_survives_the_close[app-still-alive]（退出码 0 而不是 5，收尾那行写着「应用和引擎=1 个」）；[app-exited] 照常通过 | 1 failed, 53 passed |
| MB | m15/scripts/startup-timing.sh:39 早退里的 `cleanup; exit` 改成只 `exit` | test_the_startup_timing_script_cleans_up_when_the_app_never_starts（输出里没有「收尾：」） | 1 failed, 53 passed |
| MC | m3/scripts/crash-recovery-check.sh:80 报错语里的 settle-home.sh 换成 fresh-boot.sh | test_the_busy_worker_messages_of_both_idle_checks_point_at_the_settle_script | 1 failed, 53 passed |

- 六项的目标测试都变红。跟着变红的只有下面两条说的那两种情况，都在意料之中，没有别的测试变红。
- test_the_three_launcher_copies_are_byte_identical 在 M1–M3 里跟着变红是意料之中：我只改了三份实体启动器里的长版那一份，它守的正是「三份必须逐字节相同」。
- 还原：每一项之后四个文件 `cmp` 都和变异前（也就是和检出）相同；sha256 前 12 位自始至终没变——gui-up.sh 14baebaebe70、settle-home.sh 05d200b2570e、startup-timing.sh f8bd31ab126a、crash-recovery-check.sh c112c56b5924。
- M2 那一项会留下一个真的 Xvfb :98（这条测试不替换启动器里起 Xvfb 的那一行；上一位笔记里「这条测试失败时会留下 Xvfb :98」的观察属实）：PID 421601，cwd 在我的副本里，脚本按进程号 kill 掉了，之后 Xvfb :98 为空。
- 跑完：替身 0、Xvfb :98 无、应用 0、引擎 0；检出 0 改动。

## 五、上一位（accept-r29）那一遍验收重跑：记录核对（我没有重跑，只读了记录）

- 环境（notes.md）：跑的是入库的清单 m15/scripts/accept.sh；HIVEBOT_REPO=/tmp/r29-accept-3/src、ACCEPT_APPIMAGE=/tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage、ACCEPT_SQUASHFS_ROOT=/tmp/bot-demo-047/squashfs-root、ACCEPT_DIR=/tmp/r29-accept-3/run。
- run.out 第一行：launch 2026-12-10 03:42:07 HEAD=707b6720；repo: 707b6720；dirty: 0 个文件；DS-Bot: 0.4.7。最后一行：accept.sh rc=0 2026-12-10 04:05:20。
- 结果：和期望一致的步骤 14；不一致的步骤 0。结束时 app=0 engines=0 代理口 4105 监听数=0 调试口监听数=0（04:05:20）。总用时 03:42:07–04:05:20，23 分 13 秒（1393 秒；各步用时相加也是 1393）。
- run.out 和 run/summary.txt 内容相同（summary.txt 没有 run.out 的第一行 launch 和最后一行 accept.sh rc）。

各步（起止取自 run/out/<步>.txt 的 start 行和 rc 行；用时取自 summary）。「作者那一遍」是 src 里 m15/runs/ 的记录，在 f5b9ed27 上跑的（02:57:46–03:21:07）：

| 步 | 退出码（期望） | 上一位那一遍：起止、用时 | 上一位那一遍的读数 | 作者入库的那一遍 | 异同 |
|---|---|---|---|---|---|
| 01 pytest | 0（0）一致 | 03:42:07–03:43:06，59 秒 | 256 passed in 58.47s | 256 passed in 58.23s，58 秒 | 条数相同 |
| 02 fresh-boot | 0（0）一致 | 03:43:06–03:45:27，141 秒 | RESULT: PASS on DS-Bot 0.4.7（repo 707b6720） | RESULT: PASS（repo f5b9ed27），108 秒 | 只有秒数 |
| 02b 安顿 | 0（0）一致 | 03:45:27–03:46:33，66 秒 | 安顿好了：用了 64 秒，点过 0 次 Continue；收尾：应用和引擎=0 个，state.lock=0 个 | 用了 16 秒，点过 1 次 Continue；收尾 0 个，17 秒 | 秒数不同；点 Continue 的次数不同（0 对 1） |
| 03 启动时序 | 0（0）一致 | 03:46:33–03:46:42，9 秒 | 第一个 page 0.29 秒，团队窗口页 3.54 秒，相差 3.25 秒。采样：0.03 秒调试口还没应答；0.29 秒 page=1、团队窗口 0；0.73 秒 2/0；3.54 秒 2/1；4.83 秒 1/1；6.59 秒（最后一行）1/1。收尾 app=0 engines=0 | 0.29 / 3.13 秒，相差 2.84 秒；0.29、0.67、3.13、4.37、5.85 秒，行数和形状相同 | 只有秒数 |
| 04 退出码 4 | 4（4）一致 | 03:46:42–03:47:46，64 秒 | gui-up.sh：60 秒内没等到团队窗口页（调试口 9446）…`page \| Chief — DS Bot \| http://127.0.0.1:35759/`；之后 app=0 engines=0 | 同样两行，端口 43437，63 秒 | 只有端口和秒数 |
| 04b 安顿 | 0（0）一致 | 03:47:46–03:48:12，26 秒 | 用了 25 秒，点过 0 次 Continue；收尾 0 个 | 用了 25 秒，点过 0 次；27 秒 | 相同 |
| 05 崩溃恢复 | 0（0）一致 | 03:48:12–03:51:32，200 秒 | 12 行 OK，RESULT: PASS on DS-Bot 0.4.7，after-close app=0 engines=0 lock=0。形态：C3「Try again 后引擎回来，委派被暂停、等人决定」{"form":"paused","ref":"W2","reason":"interrupted_tools","kind":"needs_verification","from":"Chief","to":"Worker","secs":3}；界面出现带 Continue 的卡片（Cancel / View chat / Continue）；C4「20 秒后仍在暂停（1 条）」OK；C5「点 Continue 后 64 秒结果文件落盘：done」 | 11 行 OK，162 秒。形态：C3「worker 自己开了新一轮，没有要人决定的委派」{"form":"auto","turn":6,"secs":3}；C4 不适用；C5「Try again 后 64 秒结果文件落盘：done」 | **不只是秒数**：恢复形态不同，OK 行数 12 对 11。README.md:100 的读数表自己写了两种形态（「另一种形态多一行 C4」），C1、C2、C6–C8 三行相同 |
| 06 空闲观感 | 0（0）一致 | 03:51:32–03:53:11，99 秒 | 6 行 OK（L1、L2、L3、L5 三行；L4 是观察项），RESULT: PASS，after-close 0/0/0 | 6 行 OK，99 秒 | 相同 |
| 07 界面三处 | 0（0）一致 | 03:53:11–03:54:03，52 秒 | R1、R2、R3 OK；下拉 5 项（DS Bot default (Standard)、Standard mode、PTC mode、Minimal mode、Creator mode）；RESULT: PASS | 同，54 秒（R2 输出里的序号 3549 对 4310，是页面里的行号） | 相同 |
| 08 为故障注入建 home | 0（0）一致 | 03:54:03–03:56:35，152 秒 | RESULT: PASS on DS-Bot 0.4.7（repo 707b6720；trial-fi） | RESULT: PASS（repo f5b9ed27），108 秒 | 只有秒数 |
| 09 装插件 | 0（0）一致 | 03:56:35–03:56:36，1 秒 | 插件 up to date（source 2288e30a…fc3）、patch 合并 3 条 hivebot 条目、写入安装记录；rc=0 | summary 里用时 1 秒（这一步的记录没有单独入库） | 相同 |
| 10 故障注入 | 0（0）一致 | 03:56:36–03:58:38，122 秒 | RESULT: PASS（11 项通过）；F1b 17.1 秒出卡片；F1f Retry 4 秒回 PONG；F2a 第一次轮询 1.0 秒看到新的「refused this request」卡片；F2c Retry 5 秒回 PONG；F2b「No connected db.」 | 11 项，126 秒；16.1 秒、6 秒、0.0 秒、5 秒 | 只有秒数 |
| 11 干净安装 | 0（0）一致 | 03:58:38–04:01:08，150 秒 | RESULT: PASS on DS-Bot 0.4.7（repo 4041309）；clone 65.33 秒、安装 27.03 秒（含构建插件）、首启到团队窗口页 3.250 秒、点了模型后 8.350 秒出开场、合计 148.5 秒 | clone 121.3、安装 37.34、3.293、9.593、合计 217.4 秒，222 秒 | 只有秒数 |
| 12 演示 | 0（0）一致 | 04:01:08–04:05:20，252 秒 | 19 行 OK，RESULT: PASS on DS-Bot 0.4.7 × 1（repo 4041309）；clone 61.47 秒；主路径 100.3 秒；这一遍合计 186.0 秒 | 19 行 OK；clone 125.6 秒；主路径 113.6 秒；合计 217.1 秒，347 秒 | 只有秒数 |

结论：14 步的退出码、RESULT 行、OK 行的编号都和作者那一遍对得上；判据层面没有不一致。除秒数之外只有两处不同，都是数量而不是通过与否：
1. 05 崩溃恢复的形态：上一位那一遍走到「委派被暂停、等人决定」那一支，多一行 C4（12 行 OK）；作者那一遍是 worker 自己续跑（11 行）。README.md:100 把这一支写成「另一种形态多一行 C4」，所以读数表里的「11 行」只对应作者那一遍的形态，上一位那一遍是 12 行。
2. 02b 安顿：上一位那一遍点 Continue 0 次、用了 64 秒；作者那一遍点 1 次、用了 16 秒。（04b 两遍都是 0 次、25 秒。）

run/out 里有没有带 token 的地址或像网关 key 的串（只数不印）：run/ 下 22 个文本文件（out/ 里 15 个：*.txt 14 个和 exit4-gui.log；summary.txt；stuck-curl；截图目录里附带的 5 个）和 run.out，共 23 个——`token=` 0 处、48 位十六进制串 0 处、`sk-` 开头的串 0 处、`LITELLM_MASTER_KEY=` 后面带值的 0 处。run/shots 下 13 张 PNG（crash 4、fi 3、foot 3、idle 3）文件头都是 PNG 签名。

清理状态：我接手时（04:15）run/ 下只剩 out/、shots/、stuck-curl、summary.txt；notes.md 待办 (b) 里要删的 trial、trial-fi、ac1-run、demo-run 已经不在了（run/ 的修改时间是 04:06，应是上一位在写完笔记之后、上下文用完之前删的；这一点我没法从记录里确认是谁删的）。

## 六、707b6720 的说法和证据：抽查结果

路径前缀同第三节（E、m15、m3）。

1. **m15/README.md 读数表（:94–106，13 行、14 步）逐格对 runs/**：全部对上。我用脚本逐项断言，又人工读了一遍：
   - 01：256 passed，02:57:46–02:58:44（runs/pytest.txt）。
   - 02：RESULT: PASS，02:58:44–03:00:32（acceptance-summary.txt：用时 108 秒，接着 pytest 的结束时刻）。
   - 02b：退出码 0，用了 16 秒，点过 1 次 Continue，03:00:32–03:00:49（settle.txt 第一次）。
   - 03：第一个 page 0.29 秒，团队窗口页 3.13 秒，相差 2.84 秒，03:00:49–03:00:58（startup-timing.txt）。
   - 04：退出码 4；「60 秒内没等到团队窗口页（调试口 9446）」；`page | Chief — DS Bot | http://127.0.0.1:43437/`；之后 app=0 engines=0；03:00:58–03:02:01（exit-code-4.txt、summary）。
   - 04b：退出码 0，用了 25 秒，点过 0 次 Continue，03:02:01–03:02:28（settle.txt 第二次）。
   - 05：11 行 OK，`RESULT: PASS on DS-Bot 0.4.7`；形态「Try again 后 worker 自己开了新一轮 `{"form":"auto","turn":6,"secs":3}`，没有要人决定的委派，C4 不适用」；03:02:28–03:05:10（crash-recovery.txt）。
   - 06：L1 到 L5 共 6 行 OK，L4 是观察项；03:05:10–03:06:49（idle-look.txt）。
   - 07：R1、R2、R3 OK，下拉里 5 项；03:06:49–03:07:43（ui-footprint.txt）。
   - 08、09：03:07:43–03:09:31（108 秒）、03:09:31–03:09:32（1 秒）（acceptance-summary.txt）。
   - 10：11 项 OK；16.1 秒出卡片；Retry 6 秒回 PONG；带错误的 key 后第一次轮询 0.0 秒看到新卡片；换回后 Retry 5 秒回 PONG；03:09:32–03:11:38（fault-injection.txt）。
   - 11：clone 121.3 秒、安装 37.34 秒、首启到团队窗口页 3.293 秒、点了模型后 9.593 秒出开场、合计 217.4 秒；repo 4041309（模拟机里 clone 的公开 main）；03:11:38–03:15:20（clean-install-walk.txt）。
   - 12：19 行 OK，`RESULT: PASS on DS-Bot 0.4.7 × 1`，主路径 113.6 秒；03:15:20–03:21:07（demo.txt）。
   - 汇总行：repo f5b9ed27；结束时 app=0 engines=0 代理口 4105 监听数=0 调试口监听数=0；一致的步骤 14、不一致 0（acceptance-summary.txt）。
   - 启动后小表（README:14–19：0.29 / 0.67 / 3.13 / 5.85 秒）对 startup-timing.txt 的采样行和 runs/startup-timing-samples.txt，对上。
   - README:21 引用的早先几遍：第一版 0.62 / 2.83 秒（runs/startup-timing-first-measurement.txt）、返修第二轮 0.28 / 2.88 秒（40d34f9b 的 runs/startup-timing.txt）、验收复验那一遍 0.28 / 3.43 秒（/tmp/r29-accept-2/run/out/03-startup-timing.txt），都对。README:141 的「01:14:48 到 01:38:02、干净安装合计 223.4 秒、演示主路径 85.15 秒」对 40d34f9b 的 runs/，也对。
2. **SHA256SUMS**：仓库里 26 个证据目录各有一份，共 626 条，逐个目录 `sha256sum -c SHA256SUMS`，全部 OK、没有 FAILED：m15 54 条、m1 7 个目录共 88 条、m2-idle-look 33、m2-ui-footprint 26、m3 5 个目录共 119 条、m5 53、m6 18、m7 68、m8 10、m9 30、m10 7、m11 56、m12 9、m13 10、m14 11、product-audit 34。每个目录被跟踪的文件数都比清单多 1（就是清单自己），也就是被跟踪的文件都在清单里，m15/reviews/ 的 23 个文件也在。
3. **Q1 属实**（见 F1）。另外查出 F2。
4. **四份文档的改动行**（`git show` 之后逐行做字符级比对，只读改动的那些字）：
   - docs/product/ACCEPTANCE.md，f5b9ed27 改 :7、:51、:94、:130；707b6720 改 :51、:130。内容：审查次数（加「验收复验一次」）、返修三轮、测试条数 252 → 256、50 → 54、启动读数 0.28 / 2.88 / 早 2.60 → 0.29 / 3.13 / 早 2.84、重跑的提交 0f75a836 → f5b9ed27。都对得上证据。对不上的只有 F1（:94 的 50 条）和 F2（:51 的 39 条）。
   - docs/product/KNOWN-ISSUES.md，f5b9ed27 改 :25（K-055：20 行、18 个文件，写明 scripts/bot-reap:20 是白名单）、:75（K-053：54 条；验收复验后又修一轮）；707b6720 改 :75（最后在 f5b9ed27 上重跑）。K-055 的数我自己数过（第三节），对。
   - docs-public/RELEASE-NOTES.md，f5b9ed27 改 :10（幻觉日志 H-74 到 H-99，共 99 条）、:13（验收复验那一段）；707b6720 改 :8（复验后的小修上又测是 0.29 / 3.13 / 早 2.84 秒）、:13（之后在 f5b9ed27 上又跑了一遍，14 步一致）。都对；措辞问题见 F5。
   - docs/product/AI-HALLUCINATION-LOG.md，f5b9ed27 改 :5、:15 和 :124–127（新增 H-96 到 H-99；707b6720 没动）：表里 99 条，编号 H-1 到 H-99 连续；分类计数 事实记错 10、结论下早了 18、判据写错 39、工具误用 29、误操作 3，合计 99，和分类表一致。H-96（README 三处说法）、H-97（K-055 的数）、H-98（五处没收紧的地方，对应 N4、N5、N6、N8、N9）、H-99（假的 close-browser.mjs 里用了 require）都和代码、记录对得上（H-99：wait_window_test.py:573–581 现在是 `import fs from "node:fs"`，并等进程号文件出现）。
   - 顺带看了 work/p10-product-polish/PLAN.md 的改动行（f5b9ed27 :134、:136；707b6720 :134），也对。
5. **reviews/**（707b6720 新增的 23 个文件）：
   - 和原件逐字节相同：acceptance-2-verdict.md = /tmp/r29-accept-2/verdict-2.md；acceptance-2-run/summary.txt 和 out/ 的 14 个文件 = /tmp/r29-accept-2/run/ 下的同名文件；acceptance-1-verdict.md = /tmp/r29-accept/verdict.md；recheck-experiments.txt = /tmp/r29-review/RESULTS.txt。
   - 和原件不同的只有 F4 说的那两个文件。
   - 不含 key：整个 m15 目录（runs/、reviews/、README、脚本）里，前后不挨字母数字的 48 位十六进制串 0 处；`token=` 5 处，都是报告行文里提到「token=」或者是假地址 `?token=abc`（recheck-experiments.txt），没有真的地址；57 处 64 位十六进制都是 sha256。
6. **截图**：入库的九张里我重新打开了两张。crash-04-recovered.png（3:02–3:04）：团队窗口里两段「Stopped」之间是「Picked up its work after a restart」，Chief 把 `sleep 45` 再建 crash-1796889772.txt 的活委派给 TEAM_TOOLS，TEAM_TOOLS 回「完成 ✅ …这次没有再中断」，画面里没有 Continue 的卡片——和 README:100 写的形态一致。fi-03-wrong-key.png（3:11）：先有「Retried (5/5) after 8s」「Could not reach the model service.」，后有「LiteLLM (local) refused this request (400). No connected db.」的卡片，带 Retry——和第 10 步的记录一致。
7. **707b6720 没动代码**：`git diff --stat f5b9ed27 707b6720 -- '*.sh' '*.py' '*.mjs' app scripts` 是空的；app/、scripts/dsbot-provision/ 自 4041309d 起没动。所以「在 f5b9ed27 上跑的那一遍」对 707b6720 的代码同样成立。

## 七、没核对的

- **14 步那一遍是上一位（accept-r29）跑的，我只核对了记录（run.out、run/summary.txt、run/out/*.txt），没有重跑。** 我自己只跑了 pytest 和六项变异检查。
- 任何一份判据（fresh-boot、崩溃恢复、空闲观感、界面三处、故障注入、干净安装、演示）我都没有实走。
- 入库的九张截图我只重新打开了两张（第六节第 6 条），其余七张没有重新打开；上一位的笔记说九张它都打开看过、和文件名相符。上一位那一遍自己截的 13 张（run/shots）我一张都没打开，只确认了文件头是 PNG 签名。
- m15/README.md:3 写的负载（起跑时约 10、结束时约 40）没有记录可对，没法核对。
- acceptance-1-run/summary.txt、summary-b.txt 的原件已不在 /tmp/r29-accept，没法和入库版比。
- work/LOG.md、docs/product/DEMO-SCRIPT.md 这些这次两个提交没动的文档没有通读；PLAN.md 只看了改动行。
- PR #59 在 GitHub 上的状态（评论、评审记录）没有看；只查了远端分支头。
- 上一位那一遍和作者那一遍的差别（第五节）我只能从记录判断原因；为什么上一位置信子代理那一遍崩溃恢复走了「等人决定」的那一支、02b 点 Continue 是 0 次，没有查。

## 八、清理情况

- 我删的两个副本目录（删之前确认了：路径解析到自身、是真目录不是软链、里面没有指向 squashfs-root 的软链）：
  - /tmp/r29-accept-3-own（我自己建的，495 MB；脚本副本已先存到 mutation-own/mut-own.sh）；
  - /tmp/r29-accept-3/mut（上一位做变异检查的副本，495 MB）。
- /tmp/r29-accept-3 里留着：src（检出 707b6720，0 改动）、run/（out、shots、stuck-curl、summary.txt）、run.out、notes.md、mut-exp.sh、mutation/（上一位的；exp.log 不是合法 UTF-8，我没有读它）、mutation-own/（我的：mut-own.sh、exp.log、pytest.txt、baseline.txt、M1.txt 到 MC.txt）、verdict-3.md。
- run/ 下 notes.md 待办 (b) 里要删的 trial、trial-fi、ac1-run、demo-run：我接手时（04:15）已经不在了，run/ 的修改时间是 04:06；应是上一位在 04:05:20 跑完之后、上下文用完之前删的，这一点我没有记录可以确认。
- **Xvfb :98 那件事**（notes.md:19）：上一位第二轮做变异检查（在 /tmp/r29-accept-2/mut 里去掉 `declare -F` 检查，启动器于是起了真的 Xvfb）留下了一个 Xvfb :98（PID 3362861，02:26:02 起），那一轮收尾时漏了；上一位在 03:44 按 PID 清掉了（bot-reap 以「不在沙箱内」拒绝，改用 `kill -TERM`）。我接手后（04:17:51）机器上只有 lead 的 Xvfb :96（PID 1105825），:98 没有。
- 我自己做 M2 时又留下一个 Xvfb :98（PID 421601，cwd 在我的副本里），脚本当场按 PID `kill` 掉了，之后为空。
- 结束时（04:36:15）确认：应用 0、引擎 0（`ps -eo pid,args | grep -E 'squashfs-root/dsbot|host\.mjs' | grep -v grep` 没有输出）、转发 0（4105 监听 0）、测试替身 0、Xvfb 0、944x 调试口监听 0；没有我起的 pytest、启动器残留。
- 04:20:03 再看时 lead 的 Xvfb :96（PID 1105825）也已经不在了。不是我清的：04:17:51 到 04:20:18 之间我只跑了只读命令和 `pytest --collect-only`，后面也没有碰过 :96。
- 没有动的：/tmp/pytest-of-lingxufeng/pytest-32x（3 个，合计 3.8 MB；pytest 自己只留最近 3 个）；机器上开机就在的长驻进程（网关 litellm、cli-proxy-api 等）；/tmp/r29-accept、/tmp/r29-accept-2、/tmp/r29-review（前两轮的原件，只读比对用过）。
- 没有用 sudo、pkill、killall；没有读 ~/.ds-bot 和任何凭证文件；没有打印网关 key；没有重启或注销。

## 九、这份结论的过程记录

| 步 | 谁 | 做了什么 | 原始输出 |
|---|---|---|---|
| 1 | 我（04:15–04:19） | N1–N9 在 707b6720 上逐条核对 | 第三节 |
| 2 | 我（04:19–04:20） | `pytest --collect-only`：scripts/tests 256 条，wait_window_test.py 54 条 | — |
| 3 | 我（04:20:18–04:21:17） | 检出里 `python3 -m pytest -q scripts/tests`：rc=0，256 passed in 58.18s；负载 9.67 → 10.17 | mutation-own/pytest.txt |
| 4 | 我（04:23:15–04:26:57） | 六项变异检查，在副本 /tmp/r29-accept-3-own/mut 上；负载 11.78 → 8.93 | mutation-own/exp.log、M1.txt 到 MC.txt、mut-own.sh |
| 5 | 我（04:23–04:33） | 读上一位的重跑记录、和 runs/ 比；扫描 token / key | 第五节 |
| 6 | 我（04:29–04:35） | README 读数表、SHA256SUMS、Q1、四份文档、reviews/、两张截图 | 第六节 |
| 7 | 我（04:35–04:36） | 删副本目录；确认进程、端口都清了 | 第八节 |
| — | 上一位（03:38–03:47） | pytest、变异检查、707b6720 的文档和证据核对、九张截图 | notes.md、mutation/ |
| — | 上一位（03:42:07–04:05:20） | 在 707b6720 上从头跑入库的验收清单：14 一致、0 不一致 | run.out、run/ |
