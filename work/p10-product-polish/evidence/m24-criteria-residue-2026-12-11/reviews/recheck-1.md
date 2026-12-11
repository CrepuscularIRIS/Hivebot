# PR #68 返修复核记录（6a1b916f..5a7a836b）

- 复核对象：分支 p10-r37-criteria-residue，返修后的头提交 5a7a836b；上一遍审的是 6a1b916f（记录在 /tmp/r37-review/review.md）
- 检出：/tmp/bot-wt/r37-recheck（detached，只读用；做变异检查时改、跑、按字节还原）
- 约束：不改任何东西、不启动 DS-Bot、不读 app/ui/.env、不碰 r37d/r37f/r37h、主工作区未提交的改动、/tmp/bot-r37-*；不跑全量 pytest、不跑 wait_window_test.py

## 进度日志（每步追加）

### 0. 建检出（2026-12-11 05:41 EST）
- `git -C /home/lingxufeng/bot fetch origin` 退出码 0；`git worktree add --detach /tmp/bot-wt/r37-recheck 5a7a836b` 退出码 0；检出后 `git status --porcelain` 为空，HEAD=5a7a836b。
- 提交：3a851ca0（判据三处小修 + 补五处测试缺口）、87661a7b（文档和证据）、5a7a836b（全量测试输出入库）。
- worktree 列表：主工作区（main a16da02c）、codex 那个、/tmp/bot-wt/r37d（5a7a836b，分支）。

### 1. 读了什么（05:42–05:46）
- m24/README.md 第 115–169 行（处置表、截图、没做的、文件表）。
- `git diff 6a1b916f 3a851ca0`：scripts/lib/page-wait.sh（+2 行）、gui-footprint-check.sh（菜单等 8 秒 + 注释）、soak.mjs（rotate 接 waitQuiet 的结果；!stopped 那一支清旧 launcher、起引擎）、三个测试文件。
- 变动范围：6a1b916f..5a7a836b 共 139 个文件（113 新增、26 修改）；判据脚本只动了上面三个，产品代码、安装器、教程没动。

### 2. 跑测试（隔离 HOME=/tmp/r37-review/home；检出 5a7a836b；输出 /tmp/r37-review/tests2/）
- page_wait_test 18 passed（16.60s）；soak_wait_test 24 passed（0.66s）；verdict_library_test 27 passed（21.76s）；`bash scripts/tests/model_check_test.sh` pass=15 fail=0（rc=0）。
- 没跑：全量 pytest、wait_window_test.py（按要求）。

### 3. 变异（后台任务 bash-ce015b9dbafc46f3；脚本 /tmp/r37-review/recheck-mutate.py，结果 /tmp/r37-review/mutations2/，日志 /tmp/r37-review/mutations2.log，末尾 RCDONE）
- 老 5 项原样重做（A3、B8、C4、D4、E3）+ 新 10 项 G1–G10。跑完之前不在检出里跑别的测试。


### 3a. 变异结果（我的；/tmp/r37-review/mutations2/results.json，每项 restored=true，跑完 `git status --porcelain` 为空）
- 老 5 项原样重做，现在全红：A3（page_wait_test::PageWaitEval::test_output_from_a_failed_call_does_not_count_as_found）、B8（TheFootprintCheckWaits::test_opening_and_closing_the_settings_window_waits_instead_of_counting_seconds）、C4（MedianIsSorted::test_the_median_ignores_values_that_are_not_finite_numbers）、D4（SoakUsesTheSharedWaits::test_an_interrupted_unit_only_counts_when_the_interruption_really_happened）、E3（verdict_library_test::test_the_walk_marks_the_app_as_up_right_after_starting_it）。
- 新 10 项：7 红 3 活。
  - 红：G1 page-wait.sh 探针出任何错都回 125（被 test_a_probe_that_keeps_failing_gives_its_own_exit_code 抓到）；G4 左下角菜单只试点 2 轮；G5 清旧 launcher 只杀 launcher 自己、不杀进程组、也不等；G6 轮转前 Chief 本来就空着（回 0）也记不过；G8 没做成之后引擎拉不起来也接着往下跑；G9 轮转前没空下来只打日志；G10 median 只滤 NaN 不滤 Infinity。
  - 活：G2 gui-footprint-check.sh 读 Team 页那一处改回「退出码不是 0 或者输出为空都算页面出错」（上一遍第 1 条的毛病在调用处又回来）——18 条全绿；G3 同一处改成「只有 125 才算出错」（探针超时退出 3、连不上、no page 退出 2 都会被说成「找不到」）——18 条全绿；G7 soak.mjs 没做成之后先起新引擎、再清旧 launcher（顺序反了：新引擎和没清掉的旧 launcher 同时在一个 home 上）——24 条全绿。
  → 调用处的三处分支判断（109–111、113–115、120–122 行）和「先清后起」的顺序都只有注释和库函数在守，测试没有钉住。

### 4. 文档和计数（05:48）
- `pytest --collect-only`：390 条、23 个文件；ACCEPTANCE pytest 行写的 390 和逐文件条数（verdict_library 27、soak_wait 24、page_wait 18，其余不变）全部一致。
- KNOWN-ISSUES.md：77 行、77 个不同编号、最大 K-078；一（未修）19 行 5 列，二 19 行 3 列，三（已修）39 行 3 列，19+19+39=77；K-076、K-077 在「已修」，K-078 在「未修」。PLAN:69「第 37 轮 77 条（最大编号是 K-078）」对。
- AI-HALLUCINATION-LOG.md：184 条（H-01 到 H-184 不缺号）；五类 事实记错 28、结论下早了 25、判据写错 64、工具误用 60、误操作 7 = 184，和第 1 节的表一致；版本行「第 37 轮十条，只读审查返修十一条」对；H-174 到 H-184 每行 9 个竖线（表头 8 列）。
- 变异的数：README:42 一带「老的五份 106 项全红、3 项跳过…合计不同的变异 125 项」对（109+16）；work/LOG「不同的变异 125 项（109 + 16）」对；PLAN:107 仍写「不同的变异 109 项全红…入库的 KILLED 共 259 行」——返修之后 m24/mutations 里 KILLED 行是 381 行（去掉每份脚本 .log.txt 的重复；连 .log 一起数是 503 行），不同的变异是 125 项，PLAN 那一句没跟着更新。
- 五个证据页的补记内容对得上；但六处路径写成了 ``m24-criteria-residue-2026-12-11`/…`（两个反引号开头、后面单反引号，Markdown 不会当成代码，原样露出反引号）：m1-main-path-2026-12-09/README.md:106、m21-independent-rerun-2026-12-10/README.md:39、m22-criteria-race-fix-2026-12-10/README.md:72、m23-post-merge-regression-2026-12-11/README.md:42、m3-soak-20-2026-12-08/README.md:116。
- H-164 那句改了；H-167 那句改成「4 条行为测试是库写完之后才补的，没有先红」读得通了；ACCEPTANCE:106 的句号补了；/home/lingxufeng/bot/origin 已经不在了。


### 4b. 证据对说法：返修之后的重跑（m24/rerun4/，被测 3a851ca0，作者跑的）
- 第 07 步 3 遍（rerun4/foot.driver）：05:18:19 起跑（repo 3a851ca0，Xvfb=0，负载 10.99, 8.34, 7.61），rc=0 于 05:19:02、05:19:41、05:20:22（43、39、41 秒），各「0 notes; 3 OK lines」，结束 Xvfb=0 负载 8.99, 8.35, 7.70。三份 07-ui-footprint.txt：R1 setDefaultCards 3、hasSuperagent false；R2「Installed plugins\nSuperAgent\nHivebot's record-keeping plugin…」hasOld false；R3 options 5 个、hasOurs false；engines-after=0 lock=0；RESULT: PASS。README、ACCEPTANCE:93、work/LOG 里写的数都对得上。
- 20 单元（rerun4/soak/）：driver.out 05:20:22 起（负载 8.99, 8.35, 7.70）、05:30:56 完（负载 7.14, 7.74, 7.78）。soak.json：units 20、starts 4、rotations 3、secs 522、fails 0；正常单元 17 个，fileMs 4002–11010、中位 6003（4.0 到 11.0 秒、6.0），totalMs 6215–19314、中位 8343（6.2 到 19.3、8.3），前一半 8314、后一半 8269（8.3、8.3）；中断单元 11 graceful-stop busyMs 2580 fileMs 59633（autoResumed）、15 crash busyMs 10713 fileMs 53036（paused interrupted_tools）、16 crash busyMs 8674 fileMs 49044（paused）；tailsAtEnd 全 true。soak.out 汇总行「20 个单元里 20 个通过；引擎启动 4 次；轮转 3 次；总耗时 521.8 秒；…中位数 8.3 秒（前 6 个 8.3 秒，后 6 个 8.3 秒）…RESULT: PASS」。README、ACCEPTANCE:57、RELEASE-NOTES、work/LOG 里写的 20/20、521.8、4.0 到 11.0、6.0、6.2 到 19.3、8.3、2.6/10.7/8.7、59.6/53.0/49.0、暖场 5.1 秒、负载 8.99 到 7.14 都对得上。
- 「轮转第 1 次没成：bot/refused」（soak.out:26，05:26:56；soak.out:27 的「轮转 2」05:27:06 成功）：整份 soak.out 里没有一行 FAIL，soak.json 的 fails 是 0——说明轮转前那一步 `waitQuiet` 返回的不是 -1（没有超时，新加的那条 fail 没被触发）；被拒的是下一条 `new-part`：DS-Bot 自己认为 Chief 的当前轮还没结束（waitQuiet 判「空」和 DS-Bot 判「这一轮完了」不是同一个口径），这是基线就有的那处竞态，靠 rotate() 的 3 次重试（每次等 30 秒、再歇 10 秒）兜住，这一遍花了约 40 秒。README:103 那句「等 Chief 空下来的那一步本身没有超时」对。

### 5. 作者入库的变异记录（m24/mutations/on-3a851ca0-mut-*.txt）可不可信
- 在我的检出（5a7a836b）上把 4 份脚本原样复跑（后台任务，输出 /tmp/r37-review/author-mut2/）：mutate-r37f 16 红 0 活 0 跳；mutate-r37 17 红 0 活 1 跳（R02）；mutate-r37b 8 红 0 活 1 跳（R22）；mutate-r37c 12 红 0 活 1 跳（R37）。和入库记录的合计行、顺序、每一项的判定完全一致；跑完 `git status --porcelain` 为空。
- 3 项「锚点过期跳过」属实，对应的新写法也对：R02（老写法是把整行 `if (!stopped) { fail(…); return }` 删掉）→ F09（去掉 return，接着往下测）；R22（`return "$rc"` 改 `return 1`）→ F16（一样的改法）；R37（`page_wait_eval 3` 改 0）→ F15（8 改 0）。老脚本没有被改（patches/ 里这次只动了 mk24.py）。
- 入库的 reviewer（45）和 mine（24）两份在 3a851ca0 上的重跑：合计行和入库一致的结构，我没有再复跑（它们测的 soak-wait.mjs、main-path-walk.sh 这次没改；上一遍在 6a1b916f 上复跑过）。`.log.txt` 是脚本自己的输出，和 .txt 一致。
- 入库的全量输出：on-6a1b916f-pytest-e「385 passed, 4 subtests passed in 206.59s」；on-3a851ca0-pytest-f「2 failed, 388 passed, 4 subtests passed in 212.03s」（红的是 evidence_checksums_test::test_every_manifest_verifies_inside_its_own_directory 和 product_docs_tables_test::…pytest_line…，和 H-183 说的一样）；on-87661a7b-pytest-g「390 passed, 4 subtests passed in 211.21s」；model-check e/g 都是 pass=15 fail=0；tdd/red-8-rework「5 failed, 3 passed, 61 deselected」；tdd/green-16-rework「106 passed, 4 subtests」。5a7a836b 自己没有入库的测试输出（README 写明只跑了三个文档守卫、没跑全量）。

### 6. 不该进公开仓的东西（6a1b916f..5a7a836b 新增的 4654 行；/tmp/r37-review/scan3.py）
- 没有：邮箱、带 token/key 的地址、Bearer/Basic、sk-、私钥、非 127.0.0.1 的 IP。32 位以上的十六进制串只有提交号、插件源码摘要（基线就有）和我那份 results.json 里五个被还原文件的 sha256。`token=` 只出现在 soak.mjs 源码那两行（读地址里的 token，不打印）。
- 个人路径（用户名）：/home/lingxufeng/bot（7 行）、/home/lingxufeng/bot/app（2）、/home/lingxufeng/bot/origin（2，是 H-181 的文字）、/home/lingxufeng/miniconda3（1）；其余是 /tmp/ 下的试验目录。
- m24/reviews/ 共 57 个文件，和我本地 /tmp/r37-review 里的对应文件逐字节相同（review-1.md = review.md；reviewer-mutate.py、28 份变异输出、5 份复跑输出、测试输出、7 个小脚本）。里面只有用户名、/tmp 路径和测试输出；`not-a-real-key` 是 verdict_library_test 夹具里的占位值。
- 新增的 9 张截图看了 2 张（rerun4/foot-2/shots/01-agent-presets.png、foot-3/shots/03-bot-preset-dropdown.png）：设置窗页面、背景模糊，没有 key、token、个人信息，和读数一致。

### 7. 新补丁、新文字
- bash -n 11 个 shell、ast.parse 16 个 .py、node --check soak.mjs 都通过。rerun07-f.sh、soak-f.sh、mut-f.sh、rerun-f.sh 读过了：key 只进环境变量，不打印。
- SHA256SUMS：m24（329 条）、m1（15）、m2（26）、m3（17）、m21（118）、m22（71）、m23（47）全部通过。
- 文档守卫我自己跑了两个：product_docs_tables_test + evidence_checksums_test = 16 passed。
- H-174 到 H-184 的说法：有入库证据对得上的——H-174（README:30）、H-175（PLAN:107 改了）、H-176（五页补记 + SHA256SUMS 重生成）、H-177（page-wait.sh:47、gui-footprint-check.sh:62；F01–F05、F16 变红）、H-178（soak.mjs:223–224、277–285）、H-179（老 5 项我重做全红）、H-180（README:167；老脚本没改）、H-181（origin/ 已不在；H-164 那句改了）、H-182（ACCEPTANCE:106 句号；H-167 那句改了）、H-183（on-3a851ca0-pytest-f 的两条红）。H-184（新测试第一次跑就红）和 H-183 的「之前只跑了 7 个测试文件」没有留下可对照的输出，核不了。

### 8. 三处改动的道理（判断）
- `page_wait_eval`（scripts/lib/page-wait.sh:46–48）：退出码 0 且没读到 → 1；探针自己的退出码是 1 → 125；其它原样返回。125 不会和 `ui-probe.mjs` 撞：它只会退 0（第 35 行）、2（no page，第 15 行）、3（20 秒没应答、连不上调试口，第 10、13 行），没接住的异常退 1；被信号杀掉是 128 加信号号，够不到 125。唯一的调用方 gui-footprint-check.sh 的三处读（110、114、119 行）都是先判「退出码不是 0」，现在 1 落到「找不到」那一支、125 和 2、3 落到「页面出错」那一支，分得开。没有新的空过：125 不是 0。
- 等菜单 8 秒（gui-footprint-check.sh:62）：一轮最多 8 秒，8 轮；菜单永远不出来时这一步最多多等约 64 秒再去点 Settings（原来约 24 秒），随后照旧 R1 判不过。入库清单的 `step()` 没有单步超时，不会卡死。没有空过，也没有新的永远等不到。
- soak.mjs 没做成那一步（277–285 行）：`fail(...)` 记一条（fails 加 1，最后 RESULT: FAIL、退出码 1）；`launcherExit` 还是空（launcher 没退）才 `process.kill(-launcher.pid, 'SIGKILL')`——launcher 是 `spawn(..., { detached: true })` 起的（52 行），进程组号就是它自己的 pid，组里只有它和它的引擎；和 `stopGracefully()` 用的是同一句。已经退了就不杀。然后 `startEngine` 起不来就抛 `ENGINE_DOWN`（和下面正常那支一样，退出码 1），起来了就 `return` 结束这个单元。不会误杀别的东西：动的是自己起的那个进程组，并且有「没退才杀」这一道。`launcher.pid` 文件每次 `startEngine` 都重写（54 行），soak-20.sh 最后照它清。
- 轮转前（224 行）：`waitQuiet` 超时记一条 fail，然后照旧往下轮转。这一遍的重跑里没触发。
- 返修的重跑里 soak.mjs 新加的那一支（没做成之后清旧 launcher、起引擎）没有被走到（这一遍三次中断都做成了），所以它只有写法测试和我的 G5、G7、G8 三项变异守着，没有在真引擎上跑过的证据。

## 结论
**通过。** 11 条不阻塞的意见：9 条按处置表改了、改对了，2 条「没改、只记下」的记得对。返修的三个提交没有带进新的空过、永远等不到或误报；三个测试文件和 model_check 全绿，collect-only 390 条和验收表一致；我那 5 项存活的变异现在全红；作者入库的新一批 16 项和老的三份在 3a851ca0 上的重跑，我在自己的检出上原样复跑，结果和入库记录逐项一致；返修后的重跑读数逐个到入库文件里找到了；没发现不该进公开仓的东西。

### 必改（0 条）
无。

### 不阻塞（5 条）
1. **调用处的分支判断没有测试守。** gui-footprint-check.sh:111、115、121 三处 `if [ "$XY…" != 0 ]` 是这次「分得开」的另一半，但只有注释（106 行）和库函数在守。我把 111 行改成 `!= 0 || [ -z "$XYR" ]`（上一遍第 1 条的毛病在调用处又回来：「没等到」又被说成「页面出错」），page_wait_test 18 条全绿；改成 `= 125`（探针超时退 3、no page 退 2 都被说成「找不到」），也全绿。建议补三条写法断言（每个读各一条 `!= 0 ]`），或者用假的 page_wait_eval 跑一遍调用处的那三支。
2. **「先清旧 launcher、再起新引擎」的顺序没有测试守。** soak.mjs:282–283：我把两行对调（先起新引擎、再杀旧 launcher——新引擎和没清掉的旧 launcher 同时在一个 home 上），soak_wait_test 24 条全绿。测试只查两行都在那个块里（soak_wait_test.py 的 test_an_interrupted_unit_only_counts_when_the_interruption_really_happened）。建议加一句「杀在起之前」的下标断言。
3. **五个证据页的补记里路径写坏了（6 处）。** `见 ``m24-criteria-residue-2026-12-11`/reviews/`）` 这种写法（两个反引号开头、后面是单反引号）Markdown 不会当成代码，会原样露出反引号：work/p10-product-polish/evidence/m1-main-path-2026-12-09/README.md:106、m21-independent-rerun-2026-12-10/README.md:39、m22-criteria-race-fix-2026-12-10/README.md:72、m23-post-merge-regression-2026-12-11/README.md:42、m3-soak-20-2026-12-08/README.md:116。补记的内容本身是对的。
4. **PLAN 里的变异数没跟着返修改。** work/p10-product-polish/PLAN.md:107 仍写「不同的变异 109 项全红（…；入库的 KILLED 共 259 行）」；返修之后 m24/mutations 里不同的变异是 125 项（README:57、work/LOG.md:2890 都这么写），KILLED 行是 381 行（不算每份脚本自己的 .log.txt；连 .log 一起是 503 行）。README:130 说「三个数各是什么见「变异检查」」，那一节也没解释 259 是什么。
5. **两处小的。** m24/README.md:1 标题写「01:10–05:45」，而带着这句的最后一个提交 5a7a836b 是 05:39:24 打的；docs-public/RELEASE-NOTES.md:19「（如果有）。 返修之后」中间多一个空格。

### 11 条逐条核过的
1. 改了：page-wait.sh:47 探针退 1 回 125；记成 K-076（KNOWN-ISSUES.md:96）。2. 改了：gui-footprint-check.sh:62 等菜单 8 秒；在 K-076 里。3. 改了：soak.mjs:277–285、224；记成 K-077（:97）。4. 没改、记下：K-078（KNOWN-ISSUES.md:29，在「未修」表；PLAN:109「[ ] K-078」；README「没做的」、RELEASE-NOTES:19、work/LOG 都写了没修）——K-078 的说法和 soak-20.sh:58–59 对得上。5. 五处各补一条测试：page_wait_test.py 的 test_output_from_a_failed_call_does_not_count_as_found（A3）、TheFootprintCheckWaits 里的两行「注意」断言（B8）、soak_wait_test.py 的 test_the_median_ignores_values_that_are_not_finite_numbers（C4）和 ENGINE_DOWN 那一行（D4）、verdict_library_test.py 的 test_the_walk_marks_the_app_as_up_right_after_starting_it（E3）；我重做这 5 项全红。6. 五页各补了「第 37 轮补记」，m23 加了更正，五个目录的 SHA256SUMS 重生成（见不阻塞第 3 条的写法）。7. README:30 写明 green-1 那一遍有 2 条红。8. PLAN:107 的 242 改掉了（见不阻塞第 4 条）。9. ACCEPTANCE:106 句号补了。10. H-164 那句改了（AI-HALLUCINATION-LOG.md:192），/home/lingxufeng/bot/origin 已经不在；H-167 那句改得读得通了（:195）。11. README:167 写明入库的 mutate-r37.py 不是当时那一版、R06/R09 空号没记录；老脚本没改。

### 核过、没问题的
- 8 个文件之外只多跑了两个文档守卫（16 passed）；没跑全量、没跑 wait_window_test.py、没起 DS-Bot、没读 app/ui/.env、没碰 r37d/r37f/r37h 和主工作区。
- 测试：page_wait_test 18、soak_wait_test 24、verdict_library_test 27、model_check_test.sh 15 过 0 不过；collect-only 390 条 / 23 个文件，ACCEPTANCE pytest 行逐文件一致。
- 变异：我的 15 项（老 5 项全红；新 10 项 7 红 3 活）；作者的 mutate-r37f、mutate-r37、mutate-r37b、mutate-r37c 在 5a7a836b 上复跑，16 / 17+1 跳 / 8+1 跳 / 12+1 跳，逐项和入库一致；3 项跳过（R02、R22、R37）对应 F09、F16、F15 属实。
- 重跑的读数（第 4b 节）全部对上；「轮转第 1 次没成：bot/refused」是 DS-Bot 自己认为 Chief 的当前轮还没结束，不是等待超时（整份 soak.out 没有 FAIL，fails=0），靠重试过。
- 计数：KNOWN-ISSUES 77 条、最大 K-078、三张表 19×5、19×3、39×3；幻觉日志 184 条、五类合计 184、版本行对；PLAN:69 的 77 条；ACCEPTANCE:57、93、106；RELEASE-NOTES 最上一节；work/LOG 第 37 轮新加的四段。入库的全量输出三份（385 / 2 failed 388 / 390）和文档一致。
- 不该进公开仓的：新增的 4654 行里没有凭证、带 token 的地址、邮箱；m24/reviews/ 57 个文件和我本地的逐字节相同，只带用户名和 /tmp 路径；新截图看了 2 张，干净。
- 语法：11 个 shell、16 个 .py、1 个 .mjs 都能解析。

### 没核的
- 没跑全量 pytest（5a7a836b 上的「三个文档守卫 32 passed」没有入库的输出，我自己跑了其中两个 16 passed；newcomer_docs_test 没跑）。
- 没重跑第 07 步、20 单元、演示，没在真界面上走一遍 125 那条路，也没有在真引擎上走到「没做成之后清旧 launcher、起引擎」那一支（入库的重跑里那一支也没被走到）。
- reviewer（45）和 mine（24）两份在 3a851ca0 上的重跑没有复跑，只核了合计行（上一遍在 6a1b916f 上复跑过，它们测的文件这次没改）。
- 新增的 9 张截图只看了 2 张。
- fix-f1/f2/f3.py、docs-r37f1/f2/f3.py、readme24-r2.py、patch-mk24.py、mk24.py 的改动只做了语法检查，没有逐个核对它们当时改了什么；pr-body.md、review-prompt.md 只扫了敏感模式。
- H-184、H-183 的「之前只跑了 7 个测试文件」没有可对照的输出；GitHub 上 PR #68 的页面没看。


### 收尾（2026-12-11 06:04 EST）
- /tmp/bot-wt/r37-recheck：删之前核过 HEAD=5a7a836b、`git status --porcelain` 为空；`git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r37-recheck` 退出码 0，目录已不在。我跑测试时在被删的检出里留下的一个被 .gitignore 挡住的 __pycache__/*.pyc 随目录一起没了。
- 主工作区 /home/lingxufeng/bot：仍在 main a16da02c，未提交的改动还是那四项，我没有动；r37d 没碰。
- 我的临时文件都在 /tmp/r37-review/（recheck.md、recheck-mutate.py、mutations2/、author-mut2/、tests2/、scan3.py、recheck-readings.py、recheck-run-tests.sh、recheck-author-mut.sh）。

