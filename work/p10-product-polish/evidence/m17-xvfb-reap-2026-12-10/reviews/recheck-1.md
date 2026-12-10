**通过，另有 11 条不阻塞**

# PR #61 返修复查（只读）

- 对象：提交 af80569b（CrepuscularIRIS/Hivebot，分支 p10-r32-k058，PR #61 的第四个提交，也是现在的头；gh pr view 61：OPEN、base main、四个提交 25d390b6 / 442f136b / 27562f3d / af80569b）。基线 27562f3d，看的是 git diff 27562f3d..af80569b。
- 复查者：recheck-r32（只读子代理），2026-12-10 10:17–10:53（America/New_York）。检出 /tmp/bot-wt/r32-recheck（detached af80569b），已删除。
- 一句话：14 条意见都属实、都动了，改法没有引入会阻塞合并的问题；返修自己的变异记录（26 项全红、还原后的哈希和提交一致）和文档里的数字我逐个核过，绝大多数对得上。留下的是：A2 的返修有一个没堵上的窗口（启动器还没返回时被打断，两份判据仍然不关应用，实验已证实），以及 10 条低级别的问题（一处仍差 1、一处笔误、PR 说明没更新等）。
- 路径简写：E = work/p10-product-polish/evidence；m15 = E/m15-wait-window-2026-12-09/scripts，idle-look = E/m2-idle-look-2026-12-08/scripts，foot = E/m2-ui-footprint-2026-12-08/scripts，fi = E/m3-fault-injection-2026-12-08/scripts，m17 = E/m17-xvfb-reap-2026-12-10，m18 = E/m18-k057-research-2026-12-10。

## 一、14 条逐条

| 条 | 属实 | 处理了没有 | 核对结果（文件:行、证据） |
|---|---|---|---|
| A1【中】新测试只钉写法（审查者的 R1–R6 全部存活） | 属实 | 已处理，处理得对 | scripts/tests/xvfb_reap_test.py 10 → 30 条：静态钉子改成比文件里最后一条 trap … EXIT，并要求 cleanup 函数体里有清 Xvfb 的调用（:327-359）；清单结尾四种情形（:656-677）；安顿脚本、界面核对、故障注入的行为测试；取不到库函数的行为测试（:295-313）。fault_probe_quiet_test.py 6 → 7 条：waitQuiet 抽成函数，用假读数驱动（含「两次安静不连续不算」）。作者的 mutation-r3.txt 里 R1–R6 全部变红，N1–N20 共 26 项全部 KILLED，记录末尾 11 个文件的 sha256 前 12 位和 af80569b 里的文件逐个相同（我自己算过）。我实跑 30 条、7 条全过。残留见新发现 N5、N9、N11。 |
| A2【低】被信号打断时三份判据只清 Xvfb、不关应用 | 属实 | 已处理，但不完整 | 安顿脚本 m15/settle-home.sh:48-53（on_exit 先关应用再清 Xvfb；trap 'exit 143' INT TERM HUP）；界面核对 foot/gui-footprint-check.sh:21-36（cleanup；第一段 trap :31 只清 Xvfb，:36 起界面之后换第二段）；故障注入 fi/fault-injection-check.sh:35、:61-73（第一段只清 Xvfb；launch() 里 :67 起界面之后换 on_exit）。启动器返回之后打断，三份都对（我的实验，见第四节）。没堵上的窗口见 N1；文档对安顿脚本的描述不准、启动器失败那条路的新副作用见 N2。 |
| A3【低】库文件在、函数不在时不退出 2 | 属实 | 已处理 | 六处都是「取不到函数就退出 2」：m15/accept.sh:23、m15/settle-home.sh:25、idle-look/idle-look-check.sh:22、foot/gui-footprint-check.sh:19、fi/fault-injection-check.sh:33、scripts/fault-injection.sh:26（判定库版走 v_refuse 2）。行为测试只有安顿脚本那一条，其余五处只有静态钉子（N5）。 |
| A4【低】清不清得掉看调用方的工作目录 | 属实 | 已处理（gui-up.sh 这条路），判定库版没覆盖 | 三份 gui-up.sh:54 先 cd "$REPO" 再起 Xvfb（:55-58）；wait_window_test.py 新增一条从白名单之外的目录调启动器、核 /proc/<pid>/cwd 的测试（我跑过，通过）；m17 README:140 的「复现」写明白名单。残留：scripts/fault-injection.sh:101-102（N6）、相对的 XVFB_PIDFILE（N7）、两处笔误（N4）。 |
| A5【低】「清不掉」的提示把原因写死 | 属实 | 已处理，处理得对 | scripts/lib/xvfb.sh:29 带出 scripts/bot-reap 的原话（换行换成空格），:32-35 清不掉时返回 1；测试 test_it_says_so_and_passes_on_what_bot_reap_said_when_the_xvfb_is_still_there（xvfb_reap_test.py:169；作者变异 N4、N5 对应，均变红）。 |
| A6【低】过期注释 | 属实 | 已处理 | fi/fault-injection-check.sh:87 改成 quiet；三份 gui-up.sh:14 改成「由调用方收尾时清」；scripts/lib/xvfb.sh:4-23 头注释重写。三份 gui-up.sh 逐字节相同（sha256 前 12 位都是 9e8587b5955e），idle-look 那份是软链（指向 ../../m3-crash-recovery-2026-12-08/scripts/gui-up.sh）。 |
| A7【低】判定库版另有一套清法 | 属实 | 已处理（只并了被点名的那一份） | scripts/fault-injection.sh:69 改走库函数（作者变异 N12 变红）。同一类的写法还留在另外四份脚本里（N8，审查没点名）。 |
| B1【低】K-054 那句落到 K-055 行 | 属实 | 已处理 | docs/product/KNOWN-ISSUES.md:24（K-054）末尾有「第 32 轮在清单第 10 步又撞上一次（故障注入的对照一步，K-060）」；:25（K-055）里没有了。 |
| B2【低】work/LOG.md 把等待写成 25.5 秒 | 属实 | 已处理 | work/LOG.md:2576 改成 40.8 秒；m17/fi-rerun-pass/out/10.txt 第 3 行是 busy(chief:sending)->quiet 40.8s，25.5 秒在 run-442f136b/out/10-fault-injection.txt。 |
| B3【低】幻觉日志「第 32 轮四条」、更新说明漏 H-109 | 属实 | 处理了，但仍差 1（N3） | docs-public/RELEASE-NOTES.md:10 写「H-107 到 H-120（共 120 条）」，前 5 件、后 9 件，和日志的 14 条一一对应；五类计数 15 / 19 / 45 / 38 / 3 = 120，H-1 到 H-120 连续。但 docs/product/AI-HALLUCINATION-LOG.md:5 版本行写「第 32 轮十三条」（实为 14 条），m17 README:164 和 work/LOG.md:2618 写「改成十二条」。 |
| B4【低】K-055 计数过期 1 | 属实 | 已处理 | KNOWN-ISSUES.md:25、work/p10-product-polish/PLAN.md:136 写 21 行 19 个文件；我按同一数法（scripts/ 和各证据目录下 .sh / .mjs / .py / 无扩展名的文件，找写死的 /home/lingxufeng/bot）数得 21 / 19（含 scripts/bot-reap；不含它是 20 / 18）。返修没有在脚本里新增写死路径。 |
| B5【低】m18 README「59 处都在第 1533 行之前」 | 属实 | 已处理，处理得对 | m18/README.md:42 改成「46 处在第 1533 行之前（最早第 28 行），13 处在第 1533 行及以后」并逐行列出；我对着 mem.diff 数：59 个 hunk，旧文件起始行小于 1533 的 46 个，大于等于的 13 个，行号和 README 逐个相同。:32 的「）；。」已改。docs/product/ACCEPTANCE.md:134 改成「四个文件逐字节相同」，我自己 cmp 了 memory.js、memory-review.js、memory-copy.js、context-messages.js 四个文件，0.4.7 和 0.4.9 的产物对标签源码都相同。 |
| B6【低】K-059 引的证据证明不了修好 | 属实 | 处理了一半（N10） | 审查点名两处：m17 README:101 已改成「能证明的是那条测试和变异检查」；KNOWN-ISSUES.md 的 K-059 行、ACCEPTANCE.md:96 也改了。PR 正文的 K-059 一行没改，仍写「两遍的 summary.txt、run.out 严格解码通过」。 |
| B7【低】定向重跑的时刻只是第 10 步的 | 属实 | 已处理 | m17 README:103 改成「三步 07:08:52 到 07:12:56；其中第 10 步是 07:10:32 起」；fi-rerun-pass/driver.out、out/08.txt（07:08:52 起）、out/10.txt（07:10:32 起，07:12:56 完）对得上。 |

## 二、新发现的问题（都不阻塞）

**N1【低】A2 的返修留着一个窗口：启动器还没返回时被打断，界面核对和故障注入两份仍然不关自己起的应用。**
- 位置：foot/gui-footprint-check.sh:31（第一段 trap 只清 Xvfb）、:35-36（第二段 trap cleanup 要等启动器返回才挂上）；fi/fault-injection-check.sh:35、:61-68（:67 在 launch() 里，启动器返回之后才挂 on_exit）。启动器 gui-up.sh:65、:74 最多等 60 秒，这段时间应用已经起来了。
- 证据（实验，见第四节）：启动器还在跑时给进程组发 SIGINT，两份都是退出码 143、Xvfb 清掉了、替身应用还活着（故障注入那份的转发也还活着）；只给脚本发 SIGTERM 时，要等启动器 40 秒后返回才退，应用同样留着。对照：启动器返回之后打断，两份都把应用关了。
- 文档说法偏大：KNOWN-ISSUES.md:77、PLAN.md:139、work/LOG.md:2614 写「三份……被打断时先关掉自己起的应用」「起界面之前只清 Xvfb，起来之后才挂上关应用的收尾」。实际挂上的时刻是「启动器返回之后」，不是「界面起来之后」。work/LOG.md:2624-2625 的「没做的」四条里没有这一条。
- 为什么作者这么做是对的、但没做完：第二段 trap 不能提前挂，否则开头遇到「已经有一个 DS-Bot 在跑」（fault-injection-check.sh:77）或启动器失败时会去关别人的应用（作者自己的 H-120 记的就是这个）。
- 建议：第一段 trap 里只关「自己起的」应用（按环境里的 DS_BOT_HOME 认，gui-up.sh:31-36 的 my_pids 就是这个口径），或者让 gui-up.sh 自己带收尾；至少把三处文档改成实话，并记进「没做的」。

**N2【低】安顿脚本被说成两段式（实际不是），而且启动器失败那条路现在会往端口上发 Browser.close。**
- 位置：m15/settle-home.sh:52（trap on_exit EXIT 挂在调启动器之前，不是两段）、:48-51（on_exit 不看界面起没起就 close_app）、:39（close-browser.mjs "$PORT"）、:62（启动器失败就 exit "$RC"）。
- 问题：启动器退出 3（读不到 key，什么都没起）时，on_exit 仍然对调用方给的那个端口发 Browser.close。close-browser.mjs 不认 home；端口上如果是别的 home 的应用就会被关掉（推断，没有实跑；端口撞上才会发生）。返修之前这条路什么都不碰。KNOWN-ISSUES.md:77、PLAN.md:139 把安顿脚本和另外两份一起说成「起界面之前只清 Xvfb」，和代码不符；m17 README 对照表的 A2 行倒是写对了。
- 建议：on_exit 里先看 my_pids 有没有东西再发 close；文档把安顿脚本单独说。

**N3【低】B3 改完仍然差 1，另有两处写「十二条」。**
- 位置：docs/product/AI-HALLUCINATION-LOG.md:5（「第 32 轮十三条」）；m17 README:164（对照表 B3 行「改成十二条，补上」）；work/LOG.md:2618（「幻觉日志「四条」改成十二条」）。
- 证据：日志里标「第 32 轮」的行是 14 条（H-107 到 H-120，:135-148）；RELEASE-NOTES.md:10-11 列的也是 5 + 9 = 14 件。
- 建议：三处改成 14 条。

**N4【低】K-058 行和「复现」第 3 条有一处笔误，会把那一格的 Markdown 弄乱。**
- 位置：docs/product/KNOWN-ISSUES.md:77（K-058 行）、m17 README:140。两处写白名单时都是「/tmp/bot-wt、``` ``/bot` 等 ```」，多了开头一个反引号、少了波浪号（应为 ~/bot，见 scripts/lib/xvfb.sh:21）。从第二个反引号起，那一格会渲染成代码。
- 建议：改成 ~/bot。

**N5【低】A3 的守卫在五处调用方和判定库版只有静态检查。**
- 位置：scripts/tests/xvfb_reap_test.py:327-359 的静态钉子只看那一行里有没有 declare -F；有行为测试的只有安顿脚本（:295-313）。
- 证据（我做的变异）：foot/gui-footprint-check.sh:19、m15/accept.sh:23 守卫里的 exit 2 改成 true，静态那条测试仍然通过（1 passed）。另外四份没有任何测试带着「库是空的」去跑它们的开头。
- 建议：至少给清单（accept.sh）补一条和安顿脚本一样的行为测试；或者把静态钉子收紧成认完整的守卫写法。

**N6【低】A4 没覆盖判定库版自己起 Xvfb 的那一处。**
- 位置：scripts/fault-injection.sh:101-102（自己 setsid nohup Xvfb，不经过 gui-up.sh），前面没有先 cd "$REPO"，Xvfb 的工作目录还是调用方的。scripts/lib/xvfb.sh:20-22 的头注释和 m17 README:140 说「启动器在仓库根下起 Xvfb」，只对 gui-up.sh 成立。这份是单独入口，手跑时工作目录不定（审查 A4 说的「永远清不掉」对它仍然成立）。
- 建议：:101 改成 (cd "$REPO" && setsid nohup Xvfb …)。

**N7【低，潜伏】gui-up.sh:50 把相对路径转绝对时漏了 XVFB_PIDFILE 和 GUI_UP_T0。**
- 位置：三份 gui-up.sh:50 只转 TRIAL、H、LOG；:54 才 cd "$REPO"；:57 相对的 XVFB_PIDFILE 就写到仓库根下面；:61 相对的 GUI_UP_T0 同理。
- 证据（实验 E4，用一份拷贝、只把起应用那一行换成回显，不启动 DS-Bot）：调用方工作目录是 …/elsewhere、XVFB_PIDFILE=rel/xvfb.pid，结果 pidfile 落在 …/repo/rel/xvfb.pid，调用方目录下没有；调用方收尾时库函数读到空文件（xvfb.sh:26-27）会静默返回 0，Xvfb 留下。GUI_UP_T0=rel/t0 报「No such file or directory」（:61）。返修之前 Xvfb 在调用方目录下起，相对路径是一致的。现有调用方传的都是绝对路径，所以现在不出事。
- 建议：把 XVFB_PIDFILE、GUI_UP_T0 一起放进 :50 的循环；头注释 :3 写一句「这几个路径要给绝对路径」。

**N8【低，观察】A7 只并了被点名的那一份。**
- 位置：m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh:43、scripts/plugin-visibility-check.sh:29、m15/startup-timing.sh:28、scripts/stored-key-walk.sh:69——四处还是自己那一套（全等比对，然后静默调 bot-reap，清不掉不出声）。
- 建议：下一轮一起换成库函数；或者在那四处写一句为什么不换。

**N9【低】探针的接线没有测试守着。**
- 位置：E/m3-fault-injection-2026-12-08/scripts/fault-probe.mjs:86（读数取 evaluate(STATE)、毫秒数取 Number(a1)、timeout 时退出码 4）。fault_probe_quiet_test.py 测的是 waitQuiet 这个函数本身（:42-52）。
- 证据（我做的变异）：:86 的 Number(a1) 改成 1，fault_probe_quiet_test.py 7 passed、fault_injection_test.py 9 passed；读数那一侧换成恒返回安静，fault_probe_quiet_test.py 7 passed。三项里两项都存活。
- 建议：给 :85-86 补一条用假的 evaluate 和假时钟驱动的测试。

**N10【低】PR 说明没有随返修更新。**
- 位置：PR #61 正文（gh pr view 61 --json body）。仍写「三个提交」（现在是四个）、pytest「257 → 273」（现在 295）、变异「13 项」（现在 39 项）、「新增 H-107 到 H-111」（现在到 H-120）；K-059 一行的证据仍是「两遍的 summary.txt、run.out 严格解码通过」——这正是审查 B6 点名的两处之一；「只读审查……结论回来后补在这里」还没有补。
- 建议：合并前把正文按 RELEASE-NOTES.md:7-11 更新一遍。

**N11【低，测试稳健性】xvfb_reap_test.py 有三条用例用的是真数，机器上另有 DS-Bot 应用时会假红。**
- 位置：scripts/tests/xvfb_reap_test.py 里 idle-look 的两条和故障注入「不再关第二次」那条，走的是脚本自己的 app_count（数本用户全部 dsbot 主进程，foot/gui-footprint-check.sh:29、fi/fault-injection-check.sh 同样的写法），断言里要 app=0。
- 说明：这是读代码的推断，我没有实跑（跑的时候机器上没有别的应用）。同一台机器上同时跑入库的清单（它有自己的应用）时，这三条会红。
- 建议：这三条里把 app_count 换成数替身的函数（安顿脚本那几条就是这么做的）。

## 三、文档对证据：核过、没有问题的

- ACCEPTANCE.md:94 pytest 行：295 条全过；逐文件列了 11 个（verdict_library 24、xvfb_reap 30、fault_probe_quiet 7、dsbot_update 8、auto_update_tool 10、evidence_checksums 5、fault_injection 9、stored_key_walk 8、plugin_visibility 6、fresh_boot_a10 4、wait_window 55），合计 166；没列的 6 个文件 129 条；全部和 python3 -m pytest --collect-only -q -p no:cacheprovider scripts/tests 的结果一致（17 个文件 295 条）。
- ACCEPTANCE.md:133（m17 行）：变异检查 39 项 = 13 + 26；「只读审查子代理把两遍的读数逐格对过原始记录」和 review-1.md:100 一致。:134（m18 行）见 B5。
- RELEASE-NOTES.md:7：39 项、257 → 295、含审查者的 6 项，都对。:11「只读审查与返修（合并前）」：14 条、6 项变异、273 → 295、返修后 26 项全部变红，都对；「全部处理」「七处改正」略有出入（B3 仍差 1，B6 只改了一半，见 N3、N10）。
- KNOWN-ISSUES.md：K-054（:24）见 B1；K-055（:25）见 B4；K-058（:77）里「30 条测试守着」「第一版只有 10 条」「返修的第一版……2 项存活」都对（mutation-r3a-first.txt 里存活的是 N13、N17）；K-059、K-060 两行（「7 条测试守着」）对。K-057 行这次返修没动，我没有回报告逐条核（审查者核过）。
- AI-HALLUCINATION-LOG.md：120 行，H-1 到 H-120 连续、无缺号无重号；五类 15 / 19 / 45 / 38 / 3 和表头一致；H-112 到 H-120 九条的内容和 14 条意见对得上。
- m17 README：对照表 14 行（:155-168）的处理说法和代码、测试对得上（A2 行的例外见 N1；B3 行见 N3）；「变异检查 26 项全部变红、还原后 sha256 一致」对 mutation-r3.txt（26 项全 KILLED，末尾 11 个哈希和提交里的一致）；「第一版返修的那一遍 24 项里 2 项存活」对 mutation-r3a-first.txt；mutate3.py 的 26 项替换和描述相符。:132 加的「手写的几段重新生成会丢」属提示。pytest-r3.txt 写 295 passed in 122.93s，但没有时刻和提交号，无法复核是哪一次跑的。
- work/p10-product-polish/PLAN.md:69（「条数不变、按 14 条意见改了五行」）、:136、:140、:141 对；:139 见 N1、N2。
- work/LOG.md:2576（40.8 秒）对；末节（:2606-2625）的说法和上面一致，「没做的」四条属实；缺的一条见 N1。
- 产品代码没动：git diff --stat 0ab14fe8..af80569b -- app/ scripts/dsbot-provision scripts/fresh-boot.sh 输出为空。整个 PR 85 个文件：docs/product 3、docs-public 1、scripts/fault-injection.sh、scripts/lib/xvfb.sh、scripts/tests 4、work/LOG.md、work/p10-product-polish 76；app/、repos/、.github、package.json 都没动。
- 探针 waitQuiet（fault-probe.mjs:42-52）和改成函数之前的内联循环逐行等价：不安静就把 calm 归零、连续两次安静才返回、超时返回 timeout；:85-86 的接线和旧调用等价。STATE 没变，命令行接口没变；用探针的另外三份脚本里只有 scripts/fault-injection.sh 改了（守卫 :26、收尾 :69），scripts/plugin-visibility-check.sh、scripts/stored-key-walk.sh 没动，不受影响。
- 不该进公开仓的东西：返修新增 1265 行（35 个文件）、整个 PR 新增 4002 行（87 个文件），按 sk-、ghp_、github_pat_、Bearer、私钥块、地址里的 token=、devtools/page/、JWT、邮箱、非回环 IP、配对码 扫描都是 0 命中（唯一像的是 k060/chief-and-worker-turns.txt 里的 task-specific）；没有二进制文件；长十六进制只有 SHA256SUMS、产物哈希和提交号。个人路径 /home/lingxufeng/bot 在返修里新增 8 行：m17/reviews/review-1.md 7 行（其中 :132 写了主检出当时未提交改动的文件名和未跟踪的 classroom/ 目录——不是凭证，是把本机工作区状态带进了公开仓，提示一下）、KNOWN-ISSUES.md 1 行（K-055 自己描述的那一行）。
- 语法：bash -n 10 份 .sh（scripts/fault-injection.sh、scripts/lib/xvfb.sh、m15 的 accept.sh 和 settle-home.sh、idle-look、foot 的两份、fi 的两份、m3-crash-recovery 的 gui-up.sh），node --check fault-probe.mjs，ast.parse 3 个测试文件和 mutate3.py、anchor-check.py，全过。

## 四、实际做了什么

1. 建检出 /tmp/bot-wt/r32-recheck（HEAD af80569b，工作区干净）；gh pr view 61（OPEN、头提交 af80569b、四个提交）；逐个读 git diff 27562f3d..af80569b 里改到的脚本、测试、文档和审查报告 review-1.md；读没改的 scripts/bot-reap、scripts/lib/verdict.sh、close-browser.mjs。
2. 跑测试（一个文件一个文件、不并行；10:28:46–10:31:49；负载 9.9–10.7）：

| 文件 | 结果 | 用时 |
|---|---|---|
| fault_probe_quiet_test.py | 7 passed | 0.39s |
| fault_injection_test.py | 9 passed | 0.66s |
| xvfb_reap_test.py | 30 passed | 61.00s |
| wait_window_test.py | 55 passed | 53.39s |
| evidence_checksums_test.py | 5 passed | 0.30s |
| verdict_library_test.py | 24 passed | 34.57s |
| plugin_visibility_test.py | 6 passed | 26.86s |
| stored_key_walk_test.py | 8 passed | 0.67s |
| product_docs_tables_test.py | 11 passed | 0.69s |

   合计 9 个文件 155 条，0 失败、0 跳过；只收集不跑 295 条。xvfb_reap_test.py 在 10:28:48–10:29:50 跑完，那时机器上 Xvfb 0 个（清单的 :96 是 10:29:59 才出现的）。输出留在 /tmp/r32-recheck/pytest-*.txt。
3. 我做的变异（每项做完 git checkout -- . 还原，git status --porcelain 0 行）：

| 变异 | 改了什么 | 跑的测试 | 结果 |
|---|---|---|---|
| M-a1 | foot/gui-footprint-check.sh:19 守卫里的 exit 2 改成 true | xvfb_reap_test.py -k every_caller（只跑静态那条） | 1 passed（存活） |
| M-a2 | m15/accept.sh:23 同上 | 同上 | 1 passed（存活） |
| M-b | fault-probe.mjs:86 的 Number(a1) 改成 1 | fault_probe_quiet_test.py；fault_injection_test.py | 7 passed；9 passed（存活） |
| M-b2 | fault-probe.mjs:86 的读数换成恒返回安静 | fault_probe_quiet_test.py | 7 passed（存活） |

   没做的变异：去掉 gui-up.sh:50 里对 LOG 的转换（要跑 wait_window_test.py，见下面第 6 条，没跑）。作者的 26 项我一项都没有重跑，只核了记录和哈希。
4. 信号实验（/tmp/r32-recheck/exp/exp_signal.py；假启动器起了替身应用后等 40 秒才返回；每个情形一个自己的显示号）：

| 情形 | 脚本 | 信号、发出时刻 | 结果 |
|---|---|---|---|
| foot-launch-int | gui-footprint-check.sh 的函数和 trap 行原样抽出 | 给进程组 SIGINT，第 4 秒（启动器还在跑） | rc=143，7.3 秒结束；Xvfb 清了；应用还活着 |
| foot-launch-term | 同上 | 只给脚本 SIGTERM，第 4 秒 | 等启动器 40 秒后返回才退，rc=143，43.1 秒；Xvfb 清了；应用还活着 |
| foot-after-int | 同上 | 给进程组 SIGINT，第 45 秒（启动器已返回） | rc=143；应用关了（close-browser 调了一次）；Xvfb 清了 |
| fi-launch-int | fault-injection-check.sh，同法 | 给进程组 SIGINT，第 4 秒 | rc=143，7.3 秒；Xvfb 清了；应用和转发都还活着 |
| fi-after-int | 同上 | 给进程组 SIGINT，第 45 秒 | rc=143；应用关了、转发停了；Xvfb 清了 |
| settle-launch-int | settle-home.sh 整份（拷进小树） | 给进程组 SIGINT，第 4 秒 | rc=143，8.3 秒；应用关了；Xvfb 清了；pidfile 删了 |
| settle-launch-term | 同上 | 只给脚本 SIGTERM，第 4 秒 | 等启动器 40 秒后返回才退，rc=143，44.3 秒；应用关了；Xvfb 清了 |
| settle-after-int | 同上 | 给进程组 SIGINT，第 45 秒 | 脚本已在第 41 秒左右正常结束（rc=0，「安顿好了」），这一遍没测到「启动器返回之后被打断」 |

   「应用还活着」指脚本退出之后我的检查发现替身还在，随后我在自己的收尾里按进程号杀掉。前五遍 10:36:5x–10:39:45，后三遍 10:46:40–10:48:15。
5. 实验 E4（/tmp/r32-recheck/exp/exp_pidfile.py，结果见 N7）：拷一份 gui-up.sh 到小树里、只把起应用那一行换成回显，用相对的 XVFB_PIDFILE 从另一个目录调。
6. 复算和比对：幻觉日志的行数和编号；K-055 的计数（三个提交）；mem.diff 的 hunk 位置；m18 四个文件两版产物对标签源码的 cmp；B2、B7 的原始记录；三份 gui-up.sh 的 sha256 和软链；PR 新增行的扫描；语法检查。
7. 事故（我的）：上面第 2 步和第 4 步起的替身应用，命令行开头和 DS-Bot 的主进程一样（…/squashfs-root/dsbot，测试模块 xrt.Stage、settle_env 的命名），入库清单里按这个样子数应用的步骤会被干扰。机器上 10:14 起有一份清单在 /tmp/bot-wt/r32m 上跑（工作目录 /tmp/r32-accept3）：它的第 12 步（演示，10:34:49–10:38:12）在 10:37:36 报「健康检查之后应用没有完全退出：app=432578」，那个 432578 就是我 foot-launch-term 那一遍的替身（/tmp/r32-recheck/exp/foot-launch-term/standin.pid 里是这个号，活着的时间约 10:37:07–10:37:49）。另外，我 10:28:48–10:30:45 跑 xvfb_reap_test.py、wait_window_test.py 时也有同样的替身，和清单的第 07 步（10:28:26 起，RESULT: PASS）、第 08、09 步（10:29:57 起，08 RESULT: PASS）重叠；第二批安顿脚本实验（10:46:40–10:48:15）时清单正在重跑第 12 步（/tmp/r32-rerun12）。lead 10:48 要求以后不再起这样的进程，此后我只跑了不替代身的静态测试和探针测试。

## 五、没有核对的

- 全量 pytest 没跑（按约定）；只跑了 9 个文件 155 条，其余 8 个文件（fresh_boot_a10、fresh_boot_evidence、install_record、main_path_evidence、profile_manifest_restore、dsbot_update、dsbot_version、auto_update_tool，共 140 条）只收集没有跑。pytest-r3.txt 那一遍 295 条无法复核时刻和提交号。
- 清单全程没有跑；除了测试里的集成（安顿脚本）和信号实验，五处调用方「真的清掉」没有对着真的 Xvfb 各跑一遍。
- 真的 DS-Bot 没有启动过：被打断后应用失去显示到底是退出还是留下引擎，是推断；close_app 关不掉的时候是什么样，没看。
- scripts/fault-injection.sh:101 自己起 Xvfb 那条路没有实跑（N6 是读代码的结论）。
- 安顿脚本「启动器返回之后被打断」我自己没有测到（第四节的第三遍是正常结束）；这一条只有测试 test_the_settle_script_closes_its_app_and_reaps_the_xvfb_when_it_is_interrupted（我跑过，通过）和作者的变异 N2 作证。
- N2 里「端口上是别的 home 的应用会被关」是推断，没有实跑；N11 是读代码的推断。
- 作者的 26 项变异一项都没有重跑，只核了记录、脚本和还原后的哈希。
- m17 的两遍清单读数表、截图、k060 的会话摘录没有逐格再对（审查者对过读数表）；m18 报告里除那四个文件和 mem.diff 之外的行号没有复核；K-057 行的说法没有回报告逐条核。
- GitHub 上 PR 的评审记录、CI 没有看。
- 凭证一个都没有读（app/ui/.env、~/.ds-bot、~/.grokbot 等）；E4 里给启动器的 key 是假的字符串。

## 六、收尾

- 工作树已删除：git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r32-recheck 退出码 0，目录已不存在（10:52）。/tmp/bot-wt/r32、/tmp/bot-wt/r32m 没有动；/home/lingxufeng/bot 里除了删工作树的登记以外没有写任何东西。
- 删除时机器上的 Xvfb：1 个（583006 Xvfb :96 -screen 0 1320x860x24），是清单重跑第 12 步的（/tmp/r32-rerun12），不是我起的；我留下的 Xvfb：0 个。我自己的进程（替身应用、假启动器、实验用的 Xvfb）都已按进程号或显示号清掉并核对过（按 /tmp/r32-recheck 路径找：0 个）。删除前 load average 10.75 / 10.23 / 10.28。
- 实验材料留在 /tmp/r32-recheck/（recheck.md、pytest-*.txt、pr61-body.md、exp/ 下的脚本、输出和各情形的小树，共 576K），可以删。
- 没有做的：push、改 PR、开新 PR、pkill / killall、动别人的进程和 /tmp 目录、启动 DS-Bot。
