# PR #61 第二轮返修复查（af80569b..0086dac5）

**通过，另有 5 条不阻塞**（1 条中等、4 条低；没有高严重度的）。复查对象：提交 0086dac5，工作树 /tmp/bot-wt/r32-recheck2（已删，见第七节）。E = work/p10-product-polish/evidence，m17 = E/m17-xvfb-reap-2026-12-10，判据目录：安顿 = E/m15-wait-window-2026-12-09/scripts，界面核对 = E/m2-ui-footprint-2026-12-08/scripts，故障注入 = E/m3-fault-injection-2026-12-08/scripts。

## 一、意见

### 1.【中】故障注入历史脚本「启动器还没返回时被打断也算」对真的 DS-Bot 不成立；测试里的假 node 一被调就关替身，所以是绿的
- 位置：E/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh:24（头注释）、:76（close_app）、:77-80（on_exit）；E/m3-fault-injection-2026-12-08/scripts/fault-probe.mjs:21-22；scripts/tests/xvfb_reap_test.py:429-434（FAKE_NODE）、:728-729（测试和它的说明）。同样的说法写在 docs/product/KNOWN-ISSUES.md:77、m17/README.md:184、docs-public/RELEASE-NOTES.md:12、PR 正文第 16 行。
- 问题：这份脚本的收尾用 `PROBE close` 关应用。fault-probe.mjs:21-22 只认 url 以 http://127.0.0.1 开头的 page，没有就打「ERR no page」退出 3。启动器还在等的就是这一页（团队窗口页）；在它出现之前（第三遍清单 out/03-startup-timing.txt：启动窗口 0.29 秒出现，团队窗口页 3.11 秒才出现），PROBE close 什么都不关。close_app 只调一次，之后光等 20 秒；on_exit 接着停转发、清 Xvfb、退出 143——应用和引擎留在机器上，显示没了。
- 什么时候踩到：给整组发 SIGINT（Ctrl-C，xvfb_reap_test.py:625-626 那种）时启动器立刻死，判据的收尾立刻跑；应用起来不到约 3 秒就关不掉。只给脚本自己发 SIGTERM 时 bash 要等启动器返回才处理信号（xvfb_reap_test.py:623-624 的说明是对的），那时团队窗口页已经在，关得掉。
- 证据：
  - 实验 E2（真的 fault-probe.mjs 和 close-browser.mjs 对一个假调试口；只起一个 python HTTP 服务和 node；输出 /tmp/r32-recheck2/exp/e2.out）：

    | /json/list 的状态 | fault-probe.mjs <端口> close（故障注入脚本用的） | close-browser.mjs <端口>（界面核对、安顿、判定库版用的） |
    |---|---|---|
    | 只有启动窗口（file:///…/start.html） | ERR no page，退出码 3 | Browser.close sent，退出码 0 |
    | 团队窗口页也在 | Browser.close sent，退出码 0 | 同左 |
    | 调试口没应答 | ECONNREFUSED，退出码 1 | 同左 |
  - 测试为什么绿：xvfb_reap_test.py:430-434 的 FAKE_NODE「被当成 close-browser.mjs 调、或者最后一个参数是 close，就把替身杀掉」，不看有没有团队窗口页；:728 那条测试的说明写的就是「第一次启动器还在等团队窗口页时被打断——先关掉自己起的应用」。
  - 这是历史脚本（fault-injection-check.sh:2：第 26 轮起由 scripts/fault-injection.sh 接替），不在入库清单里；判定库版的 cleanup 用 close-browser.mjs，不受影响。界面核对和安顿脚本也用 close-browser.mjs，只在调试口还没应答的约 0.3 秒内关不掉（见本节末的推断）。
- 建议：close_app 里 PROBE close 失败（非 0）时改用 close-browser.mjs 对 "$CDP" 再关一次；FAKE_NODE 改成像真的（假启动器等完、替身「团队窗口页」出现之前不杀替身），否则这条测试什么也证明不了；五处说法改成「故障注入这份在团队窗口页出现之前（约 3 秒）还关不掉」，或者改完再留着这句话。
- 推断部分：假调试口里「只有启动窗口」的样子是我按 wait-window.sh:36 的判据和 03-startup-timing.txt 的时刻搭的，没有拿真的 DS-Bot 看过 /json/list。

### 2.【低】N5 有残留：判定库版的守卫改坏，没有测试变红
- 位置：scripts/fault-injection.sh:26；scripts/tests/xvfb_reap_test.py:37（CALLERS）、:391-392（注释）。
- 问题：把 :26 的 `|| v_refuse 2 "取不到…"` 改成 `|| true "取不到…"`，`-k 'every_caller_of_the_launcher or verdict_library'` 两条照样过（实验 Ma5：2 passed）。原因：CALLERS 不含 scripts/fault-injection.sh，:376 那条正则里的 `v_refuse 2 ` 分支用不上；`test_the_verdict_library_fault_injection_script_reaps_the_same_way_as_the_others` 只看 `declare -F xvfb_reap_pidfile >/dev/null` 在不在。:391-392 的注释「判定库版那份…由上面的写法检查守着」不对。
- 建议：把 scripts/fault-injection.sh 加进 :376 那条写法检查的文件列表，或者给这条测试加一句 `'|| v_refuse 2 ' in s`。

### 3.【低】N9 有残留：调用点的毫秒数、默认读数和时钟没有测试守着
- 位置：E/m3-fault-injection-2026-12-08/scripts/fault-probe.mjs:93、:56-59；scripts/tests/fault_probe_quiet_test.py:106-107。
- 问题：:93 的 `waitQuietCommand(a1)` 改成 `waitQuietCommand(1)`，fault_probe_quiet_test.py 8 passed（实验 Mb）；:57 的默认 `evaluate: ev = evaluate` 换成恒返回 null、`now = Date.now` 换成 `() => 0`，也都 8 passed（Me、Mf）。:106 只认 `'await waitQuietCommand('`，不看参数。作者的 P1 变的是函数体里的 `Number(ms)`，所以 P1 变红不覆盖调用点。
- 建议：:106 改成认 `'await waitQuietCommand(a1)'`；行为测试加一条不带注入（只换 fetch）的用例，让默认 evaluate 和真的 STATE 走一遍。

### 4.【低】K-055 的计数又差 1
- 位置：m17/rerun12.sh:6（本轮新增）；docs/product/KNOWN-ISSUES.md:25、work/p10-product-polish/PLAN.md:136。
- 问题：rerun12.sh:6 写死 `/home/lingxufeng/bot/app/ui/.env`。按 K-055 自己的数法（scripts/ 和 work/p10-product-polish/evidence/ 下没有扩展名或扩展名是 .sh/.mjs/.py 的文件里含 /home/lingxufeng/bot 的行）：af80569b 是 21 行 19 个文件，0086dac5 是 22 行 20 个文件；两份文档仍写 21/19。这一行不含 key 本身（只用 sed 读变量名）。
- 建议：两处改成 22 行 20 个文件，或者 rerun12.sh 像 accept-run.sh 一样把路径写成参数。

### 5.【低】文档里的数和时刻
- m17/README.md:186 写「第 32 轮现在一共十六条」；实为 18 条（H-107 到 H-124，幻觉日志 :5 的版本行写的就是十八条）。
- m17/README.md:198、work/LOG.md:2641 写清单是「10:14–10:38」；证据是 10:16:56–10:38:12（run-af80569b/driver.out，README 自己的「第三遍」标题也写 10:16:56）。同两处写第 12 步「10:50–10:54」；证据是 10:51:12–10:54:49（rerun-12/driver.out）。
- m17/rerun-12/ 的 driver.out 不记检出和提交号（rerun12.sh 要求检出不干净就退出，但没把 repo 和提交号写进输出；12-demo.txt 里只有「repo 0ab14fe」）；m17/pytest-r3b.txt 没有时刻和提交号。同一目录的 run-af80569b/、mutation-r3b.txt 都记了。
- 建议：改数；rerun12.sh 加一行打印 `git rev-parse HEAD` 和 `git status --porcelain`，重跑证据或者在 README 里注明「检出 = af80569b，按 rerun12.sh:9 的检查推定」。

推断，没有实验（不算意见）：界面核对 :31-38 和安顿 :38-46 的收尾都只发一次 close-browser，等的 10～20 秒里不再重发；应用起来不到约 0.3 秒（调试口还没应答）时这一发会落空。在等的循环里每几秒重发一次就补上了。另外「认应用按 home、关应用按端口」：my_pids 不为空、而 9444 端口上是别的 home 的应用时，close-browser 关的是端口上那一个。现有测试只盖住「自己没起应用」的情形。

## 二、三份判据的收尾逻辑
- my_pids（三份逐字相同，实验 E3 开头核对过）：`pgrep -u <自己的 uid> -f '^/[^ ]*/squashfs-root/dsbot( |$)'` 加 `pgrep … -f 'resources/app/src/host[.]mjs'`，再读 /proc/<pid>/environ，要有一行正好是 `DS_BOT_HOME=<H>/.ds-bot` 或 `DSH_HOME=<H>/.ds-bot`。
- 实验 E3（把两条 pgrep 模式换成无害的 e3-standin / e3-host，起的是 sleep；输出 /tmp/r32-recheck2/exp/e3.out）：H 给成 home-a 时数到 2 个——A（DS_BOT_HOME 指向 home-a）和 C（DSH_HOME 指向 home-a）；B（指向 home-b）、D（没有变量）、E（DS_BOT_HOME=home-a/.ds-bot-extra，前缀相同）都不算；僵尸（State Z）读 environ 得到 Permission denied，不算。H 给成 home-b 时数到 1 个（B）。
- 命令行带着同样字样的 shell：第一条模式钉在行首，bash -c "…squashfs-root/dsbot…" 这种不中；第二条不钉行首，中了以后还要过环境那一关（环境里正好有这个 home 的变量才会被当成自己的）。我的 E3 没能造出这种存活的 shell（bash -c 只有一条命令时直接 exec 成 sleep，命令行变了），这一条是读代码得出的。
- pgrep -f 的样子：数的是命令行，不数进程名；应用是 setsid 起的，命令行以绝对路径开头，和清单 count() 的口径一致。进程在 pgrep 和读 /proc 之间退出时，重定向带 2>/dev/null，静默不算。
- trap 的先后：界面核对 :22 守卫（exit 2）→ :23 删 pidfile → :39 trap cleanup EXIT → :40 trap 'exit 143' INT TERM HUP → :43 调启动器。故障注入 :33 守卫 → :34 删 pidfile → :35 trap on_exit EXIT → :36 trap 'exit 143' → :69-75 launch。安顿 :25 守卫 → :27 mktemp pidfile → :56 trap on_exit EXIT → :57 trap 'exit 143' → :61 调启动器。守卫在 trap 之前，取不到库函数时退出码 2，什么都没起。
- 退出路径：正常结束（界面核对 :99 自己关一次，EXIT trap 发现还有自己的应用再关一次，再清 Xvfb）；启动器失败（界面核对 :43 exit 1、安顿 RC≠0 直接 exit，都走 EXIT trap）；启动器还在等时给整组发 SIGINT（trap 立刻跑，见意见 1）；只给脚本发信号（bash 等启动器返回才处理，文档里「还留着的」写了）；起来之后被打断（trap → cleanup）。pidfile 每次跑之前都删了（界面核对 :23、故障注入 :34；安顿用 mktemp 新建）。
- 没有亲手跑的：以上是读代码和记录，xvfb_reap_test.py 按要求没跑。

## 三、11 条逐条
| 条 | 属实吗 | 到位吗 | 依据 |
|---|---|---|---|
| N1 | 属实 | 界面核对、安顿到位；故障注入历史脚本名义上改了，实际在团队窗口页出现前关不掉 | 意见 1；gui-footprint-check.sh:31-40、settle-home.sh:52-57 读了 |
| N2 | 属实 | 到位 | settle-home.sh:41：my_pids 为空就直接返回，不往端口发 |
| N3 | 属实 | 到位（README:186 自己又写错一个数） | AI-HALLUCINATION-LOG.md:5、README:185、LOG:2618 都是十四条 |
| N4 | 属实 | 到位 | KNOWN-ISSUES.md:77、README:144 都是 ~/bot |
| N5 | 属实 | 四份到位（我把四份的 exit 2 改成 true，静态那条都变红）；判定库版有残留 | 意见 2 |
| N6 | 属实 | 到位 | scripts/fault-injection.sh:101 先 cd "$REPO" 再起 Xvfb；变异 V1 变红 |
| N7 | 属实 | 到位 | 三份 gui-up.sh:51（三份 sha256 相同）；转换那一行单独在 bash 里验过；wait_window_test.py 改成相对路径（没跑） |
| N8 | 属实 | 没做，按约定记进待办 | PLAN.md:142 |
| N9 | 属实 | 一部分到位；调用点和默认值没人守 | 意见 3；我复测 P1 那种改法、恒返回安静、不返回 4、不设退出码，都变红 |
| N10 | 属实 | 到位 | PR 正文 16:48:26Z 更新：五个提交、305 条、73 项变异、H-107 到 H-124、K-059 的说法、两份报告都列了 |
| N11 | 属实 | 到位 | xvfb_reap_test.py:421 COUNT_STAND_IN、:786 起别人的应用和转发不碰的测试 |

## 四、数字和证据
- ACCEPTANCE.md:94：`pytest --collect-only` 数出 305 条；逐文件和那一行一致（xvfb_reap 39、fault_probe_quiet 8、verdict_library 24、dsbot_update 8、auto_update_tool 10、evidence_checksums 5、fault_injection 9、stored_key_walk 8、plugin_visibility 6、fresh_boot_a10 4、wait_window 55，另 6 个文件 129 条）。
- 逐个跑过（11:55:58–11:56:03，输出在 /tmp/r32-recheck2/pytest-*.txt）：fault_probe_quiet_test.py 8 passed；fault_injection_test.py 9 passed；evidence_checksums_test.py 5 passed；product_docs_tables_test.py 11 passed。
- README「第三遍」读数表 14 行逐格对 run-af80569b/out/*.txt、summary.txt、run.out、driver.out：全对（01 10:16:56–10:19:00 295 passed 123.34 秒；02 113 秒；04 rc=4；05 183 秒；06 89 秒；07 56 秒；08 91 秒；10 141 秒 11 项通过；11 150 秒 T+145.9；12 rc=4 app=432578 203 秒；结束时 app=1 engines=0 Xvfb :96=0，10:38:12，13 对 1 错）。第 12 步重跑：rerun-12/driver.out 10:51:12–10:54:49、rc=0、PASS × 1、起跑和跑完 Xvfb=0 app=0 engines=0。
- mutation-r3b.txt：34 项；第一遍 33 项变红、U2 存活；11:34:59–11:38:30 补跑 U1–U4 四项都变红。第二遍末尾 11 个 sha256 前 12 位和 0086dac5 上的文件逐个相同（fault-injection.sh 3df1aef521da、xvfb.sh 646559cf188c、accept.sh ae9f304e00ab、settle-home.sh 8824bd32da6e、idle-look-check.sh 7afadd413446、gui-footprint-check.sh 4b5fda0f51a9、gui-up.sh ×3 eda2ec0f6c74、fault-injection-check.sh dfb6eb0fcdc8、fault-probe.mjs dc1bf1b26ea8）。第一遍那个 456fc6d284e0 是去掉 DONE 之前的中间状态，没有提交，复核不了。
- pytest-r3b.txt：305 passed in 186.62s，rc=0（只有这一份记录，没有重跑）。
- 幻觉日志：124 行，H-1 到 H-124 连续；五类 15 / 19 / 46 / 41 / 3，和表头一致；标第 32 轮的 18 条。
- RELEASE-NOTES:12 和 LOG 的「处理了 9 条；1 条记进待办；1 条是 PR 正文」= 11，对。ACCEPTANCE.md:133 的 73 = 13 + 26 + 34，对。

## 五、产品代码和凭证
- `git diff --stat 0ab14fe8..0086dac5 -- app/ scripts/dsbot-provision scripts/fresh-boot.sh` 没有输出。整个 PR 113 个文件 +5610/−76，没有 app/、repos/、.github、package.json，没有二进制文件。
- 整个 PR 新增的 5610 行：sk-、ghp_/github_pat_、Bearer、私钥块、地址里的 token=、devtools/page 地址、JWT、邮箱都是 0；IP 只有 127.0.0.1。带 /home/lingxufeng/bot 的新增行只有路径（KNOWN-ISSUES.md 1、accept-run.sh 1、rerun12.sh 1、两份 reviews 报告 11、m18/report.md 2）。

## 六、做了什么、没核对什么
做了：读 recheck-1.md 和 af80569b..0086dac5 的全部 diff；读三份判据、三份 gui-up.sh、xvfb.sh、bot-reap、close-browser.mjs、wait-window.sh、fault-probe.mjs、scripts/fault-injection.sh、accept.sh、idle-look-check.sh；读三份测试里和替身、信号、守卫有关的段落；核 README、LOG、PLAN、KNOWN-ISSUES、ACCEPTANCE、RELEASE-NOTES、幻觉日志；核 run-af80569b/、rerun-12/、mutation-r3b.txt、pytest-r3b.txt、mutants-r3.json；语法检查（bash -n 12 份脚本、node --check 2 份、ast 5 份，全过）；实验 E2、E3；变异 Mb、Mb2、Mc、Md、Me、Mf、Ma1–Ma5（每项做完 git checkout -- .，核对 sha256 和 git status）。

没核对：
- 没跑 xvfb_reap_test.py（39 条）和 wait_window_test.py（55 条），新加的四条 launcher_is_still_waiting 测试和 GUARD_RUNS 行为测试没有亲手跑；它们的「绿」只有 pytest-r3b.txt 作证。
- 没跑全量 305 条，也没跑 verdict_library、plugin_visibility、stored_key_walk、fresh_boot_*、install_record、main_path_evidence、dsbot_*、auto_update_tool、profile_manifest_restore 这些文件。
- 没跑判据脚本、启动器、Xvfb、真的 DS-Bot；收尾对真应用的行为是读代码加假调试口得出的。
- 第三遍清单、第 12 步重跑、变异检查、全量 pytest 都是核记录，没有重跑。
- H-121 到 H-124 记的事实没有逐条回查原始记录（只核了行数、编号、五类计数、轮次条数）。
- mutate4.py、anchor-check4.py 只做了语法检查和看文件头，没有逐项对 mutants-r3.json。
- PR 正文只看了 gh pr view 的输出，没有看 GitHub 上评审意见的原文。
- 0086dac5 上正在跑的那一遍清单不在这次范围。

## 七、进程和工作树
- 工作树已删：`git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r32-recheck2` 退出码 0；目录不在了，`git worktree list` 里也没有它（删之前 `git status --short` 是 0 行，HEAD 是 0086dac510a475331fdfdd51a6c2b906ed77f543）。/home/lingxufeng/bot 我没有写过任何文件；它现在的 4 条状态（M CLAUDE.md、M work/LOG.md、M work/p10-product-polish/PLAN.md、?? work/p10-product-polish/classroom/）不是我弄的。
- 起过的进程，现在都不在：
  - pytest 4 次（四个轻测试文件）、带 -k 的 pytest 若干次（只跑静态检查和 node 纯函数）、node --check、bash -n、ast、gh pr view。
  - E2：假调试口的 python HTTP 服务 3 个、node 6 个，都自己退了。
  - E3 三次：sleep 替身 1525485–1525492、1535893–1535898、1542033–1542039，僵尸 1542040，驱动 python 若干。前两次驱动在读僵尸的 environ 时出错退出，没走到自己的清理，我另用 bot-reap 清掉（exp_e3_clean.py）；第三次驱动自己清。逐个看过 /proc 都不在了；最后按命令行和工作目录找 r32-recheck2 / e3-standin / fake_cdp，没有残留。
  - 没有起 Xvfb、替身应用、判据脚本、启动器、DS-Bot；没有用 pkill / killall。E3 的替身命令行是 /tmp/e3/<x>/e3-standin，和清单数应用、引擎的两条模式都不沾（有一个 bash -c 的命令串里带过 host.mjs 字样，bash 直接 exec 成了 sleep，命令行随即是 sleep 60，输出里有）。
- 留下的文件只有 /tmp/r32-recheck2/（recheck2.md、exp/、pytest-*.txt、pr61-body.md）。
