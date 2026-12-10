# PR #61 只读审查（CrepuscularIRIS/Hivebot，p10-r32-k058）

通过，另有 14 条不阻塞

- 审的对象：头提交 27562f3d（基线 main = 0ab14fe8，提交 25d390b6、442f136b、27562f3d）。gh pr view 61：OPEN、MERGEABLE，77 个文件，+2857/-48。
- 审的人：只读子代理 review-r32，2026-12-10 07:49–08:40（America/New_York）。
- 环境：Ubuntu 24.04.5 LTS，内核 7.0.0-44-generic，Python 3.13.5，pytest 9.0.3，bash 5.2.21，node v22.23.4，GNU cut 9.4，git 2.43.0；审查期间负载 8.4–10.3。
- 一句话：三处修复的代码是对的（读代码、跑测试、做小实验都核过），两遍清单的读数和原始记录对得上；问题集中在测试守不住关键行为，以及这一轮新写的文档里有几处和证据对不上。

## 一、意见

### A. 代码与测试

**A1【中】新测试守不住关键行为：我自己做的 6 项变异全部存活。**
- 位置：scripts/tests/xvfb_reap_test.py:230-248（五处调用方的静态钉子）、:251-256（清单结尾清点的静态检查）；scripts/tests/fault_probe_quiet_test.py:58-63（wait-quiet 的静态检查）。
- 变异（都在我的工作树里做，做完还原，git status 干净）：
  | 变异 | 改了什么 | 跑的测试 | 结果 |
  |---|---|---|---|
  | R1 | m2-ui-footprint…/scripts/gui-footprint-check.sh:60 之后补一行 `trap 'rm -f "${XYERR:-}"' EXIT` | xvfb_reap_test.py | 10 passed（存活） |
  | R2 | m15…/scripts/accept.sh:73 `X1=$(xvfb_n)` 改成 `X1=$X0` | 同上 | 10 passed（存活） |
  | R3 | accept.sh:54 去掉 `rm -f "$XVF04"` | 同上 | 10 passed（存活） |
  | R4 | m2-idle-look…/scripts/idle-look-check.sh:48 cleanup 里不清，只在 :119 走完的那条路上清 | 同上 | 10 passed（存活） |
  | R6 | accept.sh:25 `xvfb_n() { echo 0; }` | 同上 | 10 passed（存活） |
  | R5 | m3…/scripts/fault-probe.mjs:77 wait-quiet 不把 calm 归零（两次安静不必连续） | fault_probe_quiet_test.py | 6 passed（存活） |
- 说明：R1 正是 gui-footprint-check.sh:60 注释里点名的那个回退（「那里不能再挂一个 trap，否则会把清 Xvfb 的那个顶掉」）；R4 说明对 `trap cleanup EXIT` 的那两份，钉子连「cleanup 里有没有清」都不看；R2、R6 说明「跑完多出 Xvfb 就判不过」这条路径没有任何行为测试（两遍清单起跑 0、结束 0，也没走到过）。R5 说明 wait-quiet 的循环没被执行过。work/p10-product-polish/PLAN.md:138 写「10 条测试守着」，比实际的弱。
- 建议：(1) 钉子改成比对文件里**最后一个** `trap … EXIT`；对 cleanup 写法的两份要求 cleanup 函数体里有 `xvfb_reap_pidfile`。(2) 给 accept.sh:73-78 补一条行为测试：把这几行抽出来配一个假的 xvfb_n（我这样做过，见第三节，四种情形退出码和行序都对）。(3) wait-quiet 的循环抽成能用假读数驱动的函数，至少测「不连续两次安静不算」。
- 不阻塞的理由：行为本身现在是对的，缺的是防回退。

**A2【低】被信号打断时，三份脚本是「先清 Xvfb、不关应用」。**
- 位置：m15…/scripts/settle-home.sh:26、m2-ui-footprint…/scripts/gui-footprint-check.sh:20、m3…/scripts/fault-injection-check.sh:35（只有 EXIT trap 清 Xvfb；应用是 setsid 起的，收不到终端信号；故障注入那份的转发进程 :55 也留着）。
- 实验（/tmp/r32-review/exp/t3.sh：只有 EXIT trap，替身应用用 setsid nohup 起）：给进程组发 SIGINT（等同 Ctrl-C）、给脚本发 SIGTERM、SIGHUP，EXIT trap 都在 1 秒内执行，执行时替身应用都还活着（log3 四行，08:16:52.967 / 53.968 / 54.970 / 55.972）；循环那种写法也没有再转下去。
- 后果是推断（没有启动 DS-Bot）：应用失去显示服务器。改动之前是 Xvfb 和应用都留着，所以不算回退，算没做完。
- 注释和事实不符：fault-injection-check.sh:35「每条退出路径都先 close_app」；gui-footprint-check.sh:20「应用要么启动器已关，要么结尾用 close-browser 关」。idle-look-check.sh:45-57 是对的做法（cleanup 先关应用，:48 再清 Xvfb）。
- 建议：这三份也走 cleanup（INT/TERM 里关应用、停转发，再 exit），或者至少把两句注释改掉。

**A3【低】库文件在、函数不在时不会退出 2。**
- 位置：五处的检查都只是 `[ -f …/xvfb.sh ] && . …`：accept.sh:23、settle-home.sh:24、idle-look-check.sh:22、gui-footprint-check.sh:18、fault-injection-check.sh:33。没有 `declare -F xvfb_reap_pidfile`；gui-up.sh:19-20 对 wait_window 就有这道守卫（「文件是空的，或者不是这一份」）。
- 后果：文件是空的或不是这一份时，界面照起，收尾时报 `xvfb_reap_pidfile: command not found`，Xvfb 留下；清单靠结尾清点兜底，另外四份单跑时照样打 RESULT: PASS。KNOWN-ISSUES 的 K-058 行写的「取不到这个库就退出 2、不起界面」在这种情况下不成立。
- 建议：`. lib` 之后补 `declare -F xvfb_reap_pidfile >/dev/null || { … >&2; exit 2; }`。

**A4【低】能不能清掉，取决于调启动器时的工作目录。**
- 位置：Xvfb 在 gui-up.sh:52 起、:56 才 `cd "$TRIAL"`，工作目录就是调用方当时的目录；scripts/bot-reap:62 只认工作目录或命令行落在 ALLOWED_ROOTS（:20-21）里的进程。settle-home.sh:46/:48、idle-look-check.sh:59、gui-footprint-check.sh:23 都是直接在当前目录里调启动器（清单先 `cd "$REPO"`，所以没事；xvfb_reap_test.py:99 的注释点了这件事）；fault-injection-check.sh:64 的 launch() 是 `(cd "$REPO" && …)`。
- 实验：工作目录在 /tmp/r32-review/exp/wl 的 Xvfb :825（进程号 2975639）→ 函数打印「没清掉自己起的 Xvfb…bot-reap 拒绝了…」，返回 0，Xvfb 还在；bot-reap 的原话是「拒绝 2975639：不在沙箱内（cwd=/tmp/r32-review/exp/wl）」。之后我按进程号把它杀掉了。
- 后果：检出不在 /tmp/bot-wt、/home/lingxufeng/bot 这些前缀下（或从别的目录手跑这三份）时永远清不掉，清单结尾恒退出 1；测试在这种检出里是 skip（xvfb_reap_test.py:45-51）而不是红。白名单是有意的（m17 README:145），这个后果没有写在任何地方。
- 建议：三处也改成从 `$REPO` 里调启动器；README「复现」一节写明检出要放在白名单前缀下。

**A5【低】「清不掉」的提示把原因写死，bot-reap 的原话被丢掉。**
- 位置：scripts/lib/xvfb.sh:23（`>/dev/null 2>&1`）、:27（一律说「bot-reap 拒绝了：它只清工作目录或命令行在白名单里的进程」）、:29（恒返回 0）。
- 说明：bot-reap 还会因为别的理由不动（:49-52 PID 1 / 调用者祖先，:54 别的用户）；`$repo/scripts/bot-reap` 不在、python3 出错时也是同一句。它的原话带着 cwd（见 A4 的实验），比提示有用。
- 建议：把 bot-reap 的那一行带出来；没清掉时返回非 0（调用方现在都不看返回值，可以兼容）。

**A6【低】过期注释。**
- m3…/scripts/fault-injection-check.sh:83-84 还写「探针的输出有两种：一开始就空闲是「idle <秒>」；先忙后空是「busy(<状态>)->idle <秒>」」，:82 已经换成 wait-quiet，输出是 quiet。
- gui-up.sh:14（m3-crash-recovery、m2-ui-footprint、m3-fault-injection 三份；m2-idle-look 那份是符号链接）还写「它起的 Xvfb 留着不关（别的判据接着用这个显示号）」，这个 PR 之后调用方都在收尾时清；scripts/lib/xvfb.sh:4 说「约定（写在 gui-up.sh 的头注释里）」，引的是另一版措辞。

**A7【低，观察】同一个仓库里两套清法。**
- scripts/fault-injection.sh:68 自己那一套（`"Xvfb $DISP "*` 前缀匹配、清不掉不出声），和这次的库函数（全等、查数字、清不掉出声）不一样；不漏，只是不一致。m8 的 eval-049.sh:41 不设 pidfile、不清（作者已说明没动）。

### B. 文档与证据

**B1【低】给 K-054 加的那一句落到了 K-055 行。**
- 位置：docs/product/KNOWN-ISSUES.md:25（K-055，写死开发机路径那一条）的状态栏多了「第 32 轮在清单第 10 步又撞上一次，见 K-060」；K-054 那一行（:24）三个提交都没动。
- 证据：`git diff 0ab14fe8..27562f3d -- docs/product/KNOWN-ISSUES.md | grep -E '^[+-]\| K-054'` 为空；K-055 行的 +/- 出现在 442f136b；work/LOG.md:2589 写的是「K-054 加一句」；K-060 行自己也写「这是 K-054 的又一个例子」。H-109（AI-HALLUCINATION-LOG.md:137）说补丁脚本的下标问题「没有留下错误的文件」，这一处就是留下的。
- 建议：把这句挪到 K-054 行。

**B2【低】work/LOG.md 把定向重跑的等待时长写串了。**
- 位置：work/LOG.md:2576「定向重跑（08、09、10 三步…）改对之后通过：11 项，G0 等了 busy(chief:sending)->quiet 25.5s，对照 5 秒回 PONG」。
- 证据：m17…/fi-rerun-pass/out/10.txt 第 4 行是「07:11:20 OK   G0 空下来了：…（busy(chief:sending)->quiet 40.8s）」；25.5s 是第二遍清单第 10 步的（run-442f136b/out/10.txt 第 3 行）。442f136b 的提交说明和 m17 README 写的都是 40.8，只有 LOG 这里不对。

**B3【低】幻觉日志的条数。**
- docs/product/AI-HALLUCINATION-LOG.md:5 版本行写「第 32 轮四条」，第 32 轮是 5 条（H-107 到 H-111，:135-139）。五类计数 12 / 18 / 41 / 37 / 3 = 111 是对的（我按行数过）。
- docs-public/RELEASE-NOTES.md:10「新增 H-107 到 H-111」后面只列了四件事，漏了 H-109（挪两行的补丁脚本把两行插到了标题后面）。

**B4【低】K-055 的计数过期了 1。**
- 位置：m17…/accept-run.sh:6 写死 `/home/lingxufeng/bot/app/ui/.env`；KNOWN-ISSUES.md:25 和 work/p10-product-polish/PLAN.md:136 还写 20 行 18 个文件。
- 证据：按 K-055 的数法（scripts/ 和 p10 各证据目录下 .sh / .mjs / .py / 无扩展名的文件），基线 20 行 18 个文件（和 K-055 一致），头提交 21 行 19 个文件，多出来的一行就是 accept-run.sh:6。
- 建议：让 accept-run.sh 把 key 文件当参数传，或者把数改成 21 / 19。

**B5【低】m18 README 里一句核对结论是错的。**
- 位置：m18-k057-research-2026-12-10/README.md:42「59 处都在 0.4.7 的第 1533 行之前」。
- 证据：mem.diff 的 59 个 hunk 在旧文件里的起始行是 28 … 1532、1533、1539、1788、1792、1819、1828、1839、1842、1899、1901、2079、2086、3105，13 处在第 1533 行及以后。同一句的后半是对的：两段（:2125-2169、:2456-2581）没有出现在差异里，v0.4.7 和 v0.4.9 这两段我 diff 过，相同。
- 顺带：:32 有「）；。」的标点残留；:26 的抽查表写「cmp 四个文件…四个都相同」，ACCEPTANCE.md:134 写「三个文件逐字节相同」（报告原文是 0.4.7 比三个、0.4.9 比四个；我两版各比了四个，都相同）。

**B6【低】K-059 引的证据证明不了修好了。**
- PR 正文 K-059 一行、m17 README:101 引的是「两遍的 summary.txt、run.out 严格解码通过」。这两遍里够 110 个字符的片段各只有一行（12-demo），而且旧的按字节截在这几行上也不会截出半个字符（我逐行算过：四份文件各 0 处）。能证明的是单测 test_the_checklists_summary_lines_stay_valid_utf8… 和变异 M3。
- 建议：把这两处的证据换成那条测试和变异。

**B7【低】m17 README:103 写定向重跑「07:10:32 到 07:12:56」，那只是第 10 步的起止；三步是 07:08:52 起（fi-rerun-pass/driver.out、out/08.txt）。**

## 二、核过、没有发现问题的

- 产品代码没动：`git diff --stat 0ab14fe8..27562f3d -- app/ scripts/dsbot-provision scripts/fresh-boot.sh` 输出为空。
- scripts/lib/xvfb.sh:17-30：pidfile 不存在 / 空 / 非数字 / 记的不是「Xvfb <显示号> -screen 0 1320x860x24」都直接返回；僵尸（命令行变成「[Xvfb] <defunct>」）算清掉；进程号被别的进程用了也不会动它。
- 五处调用方：每份都只有一个 trap；pidfile 每次跑之前都删（accept.sh:54、idle-look-check.sh:58、gui-footprint-check.sh:19、fault-injection-check.sh:34；settle-home.sh:25 用 mktemp）；取不到库都是退出 2、什么都还没起；trap 里用到的变量在挂 trap 之前都已定义（set -u 下不会炸）。
- accept.sh：xvfb_n（:25）数的是本用户在 :96 上的 Xvfb，X0（:38）在第 01 步之前取，X1（:73）在第 12 步之后取；「注意：跑完多出了…」在「结束时」行之前（:75-76），最后两行的形状没变；退出码 1 同时覆盖「有一步不一致」和「多出 Xvfb」。我把 :73-78 原样抽出来配假的 xvfb_n 跑了四种情形：X0=0/结束时 0 → 0；X0=0/结束时 1 → 1（「注意」行在「结束时」前）；X0=2/结束时 1 → 0；FAIL_N=1 → 1。
- step()（:45）：显式按 UTF-8 解码，和 locale 无关；只有本来就是坏字节才换成 U+FFFD，汇总仍是合法 UTF-8；rstrip 会连行尾空格一起去掉（无害）；按码点截，组合字符可能被拆开但仍是合法 UTF-8；python3 在 :39 本来就要用。
- fault-probe.mjs:39-43、:72-81：STATE 自带 CHIEF / OTHERS 的定义（fault_probe_quiet_test.py:77-90 放在只有 fetch 的环境里跑过）；OTHERS 按 sessionId 排除 Chief；QUIET = Chief 空闲且别的 Bot 都没有在进行的轮；wait-quiet 读不到算不安静，连续两次才认，超时输出 timeout。state 多一项 others：scripts/fault-injection.sh、stored-key-walk.sh:193/:211、plugin-visibility-check.sh:68/:91 都按键取值，不受影响。两份脚本的 PROBE 对 wait-* 给 420 秒（:51、:44），够 240 秒的预算。
- 测试：xvfb_reap_test.py 10 passed（9.42s）、fault_probe_quiet_test.py 6 passed、fault_injection_test.py 9 passed、wait_window_test.py 54 passed（30.00s）、evidence_checksums_test.py 5 passed、product_docs_tables_test.py 11 passed；每次跑完 pgrep -a -x Xvfb 都没有残留。只收集不跑共 273 条，ACCEPTANCE.md:94 那一行写的逐文件条数和总数都对。
- bash -n（8 份 .sh）、node --check（1 份 .mjs）、compile()（9 份 .py）全过。
- m17：两张读数表逐格对过 run-25d390b6/、run-442f136b/ 的 summary.txt、run.out、driver.out、out/*.txt；变异表对过 mutation.txt、mutation-quiet.txt；k060/chief-and-worker-turns.txt 的时刻和 K-060 的说法一致（PONG 是 3.459 秒，文档写 3.4）；m17 下所有文件按严格 UTF-8 能读；m17/SHA256SUMS 49 条全 OK；m15 84 条、m2-idle-look 33 条、m2-ui-footprint 26 条、m3-fault-injection 18 条，全 OK，都是相对路径。
- m18：README 的 6 处抽查我对着 /tmp/k057-research/src-v047、src-v049 和 /tmp/bot-demo-047/squashfs-root（只读）都再核了一遍，一致：远端和标签、四个文件 cmp（0.4.9 那边我顺手也比了）、memory-copy.js:39-40、memory.js:2125-2126 和 :2153-2166、memory-review.js:26-29、「早 70 到 77 秒」（三段记录我自己从 refused.jsonl、complied.jsonl 相减：77.0、69.6、72.5）。报告说 main 上三个文件和 v0.4.9 相同：只对着子代理留在 /tmp/k057-research/api-main 的副本比过（相同），没有重新联网取。m18/SHA256SUMS 3 条 OK；report.md 252 行。
- 文档计数：KNOWN-ISSUES 58 → 59 行，最大编号 K-060；K-058、K-059、K-060 在「已经修掉的」一节；PLAN:69 的写法一致。K-057 行的说法都在报告里有出处。
- 公开仓不该有的东西：PR 新增的 2856 行里，sk-、ghp_、github_pat_、Bearer、私钥块、`[?&]token=`、`devtools/page/…`、`*_KEY=<值>`、JWT 这些模式全是 0 命中（仅有的两处是 `DSH_LITELLM_API_KEY=…` 占位）；IP 只有 127.0.0.1；没有二进制文件。个人路径 /home/lingxufeng/bot 新增 3 行：m17/accept-run.sh:6、m18/report.md:3、:247。

## 三、实际做了什么

1. `git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r32-review 27562f3d`；gh pr view 61；逐个提交读 diff；读五处调用方、gui-up.sh、bot-reap、fault-probe.mjs 和用 state 的另外三份脚本。
2. 跑测试（一个文件一个文件）：上面 6 个文件。另为变异跑了 6 次（xvfb_reap_test.py 5 次、fault_probe_quiet_test.py 1 次）。
3. 变异 6 项（A1 的表），每项做完按原字节写回，最后 `git status --porcelain` 为空。
4. 小实验（都在 /tmp/r32-review/exp 下，只动自己起的进程）：
   - t3.sh：只有 EXIT trap 的脚本收到 SIGINT / SIGTERM / SIGHUP 时 trap 会不会跑（A2）。第一次写法（t2.sh）作废：非交互 shell 的后台任务继承「忽略 SIGINT」，信号根本没送达；清理时 `pgrep -f 'bash t2.sh'` 把我自己的外壳也算了进去，我只杀了自己的外壳，没有碰别人的进程。三份替身 sleep 120 都按进程号杀掉并核对过。
   - wl/：起了一个工作目录在白名单外的 Xvfb :825，调库函数看结果（A4），按进程号杀掉，确认没有僵尸残留。
   - tail/：accept.sh:73-78 配假的 xvfb_n（第二节）。
5. 读 m17、m18 的全部文本材料和原始记录；复算 mem.diff 的 hunk 位置、K-055 的计数、幻觉日志的五类计数、两遍汇总里会不会被旧的截法截坏。
6. 没有：启动 DS-Bot，跑 fresh-boot.sh / accept.sh / 任何判据 / demo，读凭证，改 /home/lingxufeng/bot、/tmp/bot-wt/r32、/tmp/bot-wt/r32m，push 或改 PR，pkill / killall。/tmp/r32-accept*、/tmp/r32-fi、/tmp/r32-run、/tmp/k057-research、/tmp/bot-demo-047、/tmp/bot-demo-049 一个字节都没改（只读过 /tmp/k057-research 和两个 squashfs-root）。在 repos/DS-Bot 里没有跑任何 git 命令。

## 四、没有核对的

- 除安顿脚本（测试里有集成）之外，另外四处调用方的「真的清掉」没有实跑；清单全程没有跑。信号路径下应用失去显示之后到底是退出还是留下引擎，是推断。
- 全量 pytest 没跑（按约定）；只跑了 6 个文件共 95 条。
- wait-idle（fault-probe.mjs:62-71，两份脚本 :100、:178 和 stored-key-walk.sh:211 还在用）的等待逻辑没有审；别的判据里类似的等待没有逐个看。
- K-057 报告里其余行号和「推断」没有逐条复核；上游 main 的说法只对了本地副本；0.4.9 的调度那一段「只有两类不同」没有核。
- H-108 里「那一遍 pytest 用了 108 秒、和第 05 步重叠约一分钟」没有记录可对；mutation.txt 那一份的运行时刻（07:41:39）git 里看不到。
- 两遍清单的截图没有看；k060 的会话摘录只对了时刻，没有回到会话文件本身；03、04 等步骤的输出只对了汇总行和时刻。
- GitHub 上 PR 的评审记录没有看（正文说审查回来后补）。

## 五、收尾

- 工作树已删除：`git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r32-review` 退出码 0，目录已不存在；/tmp/bot-wt/r32、/tmp/bot-wt/r32m 没有动。
- 机器上还剩几个 Xvfb：0 个（`pgrep -a -x Xvfb` 退出码 1；`ps -eo pid,stat,args | grep Xvfb` 连僵尸也没有）。删除前 load average 8.4 / 8.8 / 9.3。
- 我自己起的进程（替身 sleep、实验脚本、实验用的 Xvfb :825）都已按进程号清掉并核对过。
- 主检出 /home/lingxufeng/bot 当时有未提交的改动（CLAUDE.md、work/LOG.md、work/p10-product-polish/PLAN.md、未跟踪的 work/p10-product-polish/classroom/），不是我的：我没有往那里写过任何东西。
- 实验材料留在 /tmp/r32-review/exp/（t.sh、t2.sh、t3.sh、log、log2、log3、tail/、wl/），可以删。
