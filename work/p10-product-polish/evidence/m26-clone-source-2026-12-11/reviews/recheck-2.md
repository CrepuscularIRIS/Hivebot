# recheck-2 — PR #70 (p10-r38-clone-source) 第二次复核笔记（review-r38b）

状态：已审完。结论在文末（通过；必改 0 条，不阻塞 8 条）。

- 对象：19465ef4..6e5d3d69 三个提交（b9abbf4e 处置、c246752e 判据 K-081、6e5d3d69 证据和文档）
- 检出：/tmp/bot-wt/r38-review3（detach 6e5d3d69）；输出 /tmp/r38-review3/out
- 不跑：20 单元、清单整遍、全量 pytest、wait_window_test.py

## 过程记录

### 步骤 1：建检出、总览
- worktree 建好（6e5d3d69，干净）。三个提交 14:48:30、15:45:30、16:40:03。
- 非证据改动 12 个文件：docs 4 份、work/LOG.md、PLAN.md、scripts/fresh-boot.sh（+13）、scripts/fresh_boot_evidence.py（+31）、scripts/lib/clone-source.sh（5 行）、scripts/tests/clone_source_test.py（+55）、scripts/tests/crash_probe_test.py（新，+54）、scripts/tests/fresh_boot_evidence_test.py（+97）；另有 m3-crash-recovery-2026-12-08/scripts/crash-probe.mjs（22 行）和它的 SHA256SUMS。
- 产品代码（app/）、安装器（scripts/dsbot-provision/）没动。


### 步骤 2：基线实跑（/tmp/bot-wt/r38-review3，6e5d3d69，隔离 HOME/TMPDIR，-p no:cacheprovider）
- 八个文件（clone_source 29、engine_pids 5、verdict_rerun_findings 8、fresh_boot_evidence 74、crash_probe 4、三个文档守卫 32）= 152 passed, 7 subtests passed in 13.76s，rc=0；输出 /tmp/r38-review3/out/tests-baseline.txt
- model_check_test.sh：pass=15 fail=0，rc=0；跑完检出干净

### 步骤 3：判据改动（c246752e）读后判断
- clone-source.sh:25 多了 `git@*\?*|git@*\#*)` 一支（排在 git@* 前面），头注释两处改了 —— 我上一轮第 2 条改掉了。
- fresh-boot.sh:259-271 A4.1：`set -u` 没有 -e，`OUT=$(probe --work-status W1); ok=$?` 安全；`ok` 这个名字下面 :296 的 --wait-request 循环本来就在用（先赋值再用）。最多 40 次 × (探针 + 3 秒) ≈ 120 秒多；0 → 一行 OK，3 以外（含 4 读不到、1 出错）都落「注意」那一行，不改 RC —— 这一步的结论（A1–A10）在这之前就判完了，A4.1 只影响留下的状态；等不到的后果由第 5 步自己变红（第 4 遍就是这样发现的），不藏东西。
- fresh_boot_evidence.py:453-471 work_status：只读打开 coordination.sqlite（mode=ro，timeout=5），`select status from works where work_ref = ?`。对着 DS-Bot 0.4.7 的源码（/tmp/bot-demo-047/…/ds-bot/src/host，只读）核过：
  - works.status 的取值是 idle / queued / running / waiting / paused / needs_verification / stopping / done / failed / stopped（coordination-db.js:288-290）；「做完」= done / failed / stopped 正是 parts.js:2059 addWork 排除的那三个 —— 口径对，和「还有活动」的判定同源。
  - work_ref 是 UNIQUE（:284），取 rows[0] 对。
  - 协调库在 Linux 上是 WAL（coordination-db.js:784-785；Windows 才是 DELETE）：引擎开着的时候只读读不受阻，可靠。
  - 一处小瑕疵：`sqlite3.connect(...)` 在 try 外面（:462），连接本身抛错（比如 -shm 建不了）时是一段 traceback、退出码 1，不是说明里的 4；fresh-boot.sh 那边落「注意」那一行，不影响结论。路径没有百分号转义（试验目录的路径里有 % ? # 会读错），实际不会遇到。
- crash-probe.mjs newpart-idle（:108-124）：以前用的是公共的 poll()，两次之间睡的是 1000 毫秒（头注释写的「每 3 秒」一直不准）；现在 NEWPART_POLL_MS = 3000，才是真的 3 秒。超时：以前 `if (Date.now() > end) return null`，现在 `if (Date.now() >= end) break`，默认都是 60000，最后一次尝试都落在 60 秒之内 —— 超时的口径没变，只是间隔从 1 秒变成 3 秒（发现「空下来」最多晚 3 秒）。成功时的输出和以前一样（返回原文前 160 字）；超时时是「timeout（最后一次 new-part 的返回：…）（最后一次页面求值出错：…）」。读它的只有 m3-crash-recovery-check.sh:148-149：成功看前缀 `{"ok":true`，其余一律算 C8 不过并把原文带出来 —— 新格式不会被读错。
- 新测试：fresh_boot_evidence_test.py 多 7 条（三种做完、waiting、没有这件、库不在、A4.1 等在 kill_own 之前、循环等到就停、等不到只打一行注意）；crash_probe_test.py 4 条（成功、超时带最后一次返回、求值一直出错、旧写法不在了）。


### 步骤 4：我上一轮 10 条不阻塞意见的处置（提交 b9abbf4e；逐条对过文件）
1. accept.sh:92 模式改成 `RESULT: [A-Z]+( \([0-9]+\))? on DS-Bot `，读得到走查的不过行；:86-88 读不到被测的提交时打「注意：读不到被测的提交…没有核对」，不说一致。到位。新测试 test_a_failed_walk_line_is_read_too、test_when_the_commit_under_test_cannot_be_read_nothing_is_claimed（K08、K09 变异都红）。
2. clone-source.sh:25 多一支 `git@*\?*|git@*\#*`，头注释两处改了。到位（K01 红）。
3. 六处都补了用例或断言：K02（*@*）、K03（deploy@）、K04（少 ssh://）、K05（演示结论行，新测试 test_the_conclusion_line_does_not_write_the_address）、K06（缩写比较，test_a_longer_abbreviation_on_the_cloned_side_is_still_the_same_commit）、K07（最后一行，测试片段现在连 :104 一起取，K07 红了 11 条）。到位。
4. PLAN.md:69 改成「第 38 轮 80 条（最大编号是 K-081）：K-075、K-078 转已修，新增 K-079（未修）、K-080（当天修了）和 K-081」。对（实数 80 行：一 18、二 20、三 42）。
5. README:537「共 446 个文件，另有本页和 SHA256SUMS（447 行）」对（实数 448 个文件、447 行）。
6. README:96 的说明改了，但数不对：说「另外 3 个文件里各 1 处（README.md、patches/docs-r38d.py、patches/mk26readme.py），一共 8 处」；实际 HEAD 上是 6 个文件 10 行：red-1b 4、review-1-notes.md 1、README.md 1、docs-r38d.py 1、mk26readme.py 1，另有 reviews/recheck-1.md 2 行（我上一轮的笔记引了两次）。所谓「现算」是在收我的笔记之前算的。
7. mutate-a3.py:27-28 抬头从 git 读；on-c246752e-mut-a3.txt 第一行是「被测提交 c246752e（干净检出…）」。到位。
8. PLAN.md:113 加了未勾项「合并 PR #70 之后，用公开仓库的地址把入库的验收清单另跑一遍…m27」。到位。
9. 开场判据角上的顺序：没有收紧，拿一条测试钉成有意的 PASS（test_an_ordinary_opening_before_the_human_and_the_persona_wording_after_it_pass）。那条测试里人之前那句是 12:43 那一遍的中文开场（「你好！我是 Chief，你的首席管家 Bot」），不是我说的「不是开场的一句话」；这个角仍然没有用例。作者的选择说得通（第二锚的本意），记一笔。
10. 只说明，没改。同意。
- 我上轮的必改（六处占位）：docs-public/RELEASE-NOTES.md、docs/product/ACCEPTANCE.md、docs/product/KNOWN-ISSUES.md、work/LOG.md、m26 README.md 里的占位都换成了结论（「通过；必改 1 条、不阻塞 10 条」）；patches/recheck-prompt.md 的 @@WT_CMD@@ 也不在了。HEAD 上文档和证据页里没有新的占位（剩下的 @@…@@ 都在 patches/*.py 生成脚本的源码里，和我自己的 recheck-1.md 引文里）。

### 步骤 5：我的 33 项在 6e5d3d69 上原样重跑（/tmp/r38-review3/out/mut-mine-on-6e5d3d69.txt）
- 33 项：变红 31、存活 0、跳过 2（Y24、Y33：锚点 `HEAD_SHA="$(git rev-parse --short=8 HEAD)"` 被 b9abbf4e 改成带 `2>/dev/null || true` 的那一行，对上 0 处）；基线 42 passed, 7 subtests passed in 11.35s；跑完检出干净。
- 和作者的 reviews/recheck-1-mut-mine-on-c246752e.txt 逐行比（去掉抬头和用时）：每一行、每个红的条数都相同。上一轮存活的 Y04、Y05、Y07、Y17、Y23、Y26 现在都红（红 2、2、2、1、1、11 条）。
- 照原意重做的两项（reviews/recheck-1-mut-mine-redo-on-c246752e.txt）：Y24、Y33 都红（各 5 条：test_a_failed_walk_line_is_read_too、…longer_abbreviation…、…never_reached…、…another_commit…、…by_default…）。作者的说法对。
- 入库的 K01 到 K09（patches/mutate-r38c.py，on-c246752e-mut-r38c.txt）：9 项都红，基线 116 passed；改法和我列的六处一一对应。rerun-4-driver.out、rerun-5-driver.out 里四批 87 项都是 70/0/17、这 9 项 9/0/0。

### 步骤 6：第四遍第 5 步不过的诊断（K-081）
- 引的 DS-Bot 0.4.7 源码（只读看 /tmp/bot-demo-047/squashfs-root/resources/app/node_modules/ds-bot/src/host/parts.js）：2059 行 addWork 只收 status 不是 done / failed / stopped 的委派；2064-2076 行对这些委派查打开的必需等待，有就记 waiting-work、hasLiveActivity = true；6420 行「不在空闲」和 6455-6456 行「manualClean 且 hasLiveActivity」抛的是同一句 Wait for the current turn to finish before starting a new part。引文都对；我们的插件 app/superagent 里没有这句。
- 「做完」的口径：works.status 的 CHECK 约束是 idle / queued / running / waiting / paused / needs_verification / stopping / done / failed / stopped（coordination-db.js:288-290），done / failed / stopped 正是 2059 行排除的那三个。对。
- 归类成立：状态是第 2 步的判据留下的（标记一出现就停引擎，A7 重启又停一次），拒绝是 DS-Bot 自己的规则；提交 b9abbf4e 没碰产品代码和第 2、5 步的判据（它只改了 accept.sh、clone-source.sh、两份测试、ACCEPTANCE）。
- 诊断漏了两条入库证据：
  - 第四遍 02b 安顿的输出（rerun-accept-4/out/02b-settle.txt）：「安顿好了（worker 空闲、没有暂停的委派；用了 10 秒；点过 1 次 Continue）」——停引擎之后 DS-Bot 有一条暂停等人决定的委派，settle-home.sh 点过一次 Continue，W1 还是没有做完（worker 会话 15:14:00 到 15:17:02 没有新一轮）。
  - 第三遍 02b 同样「点过 1 次 Continue」（13:21:03–13:21:28），W1 了结在 13:21:22 —— 是安顿那一步点的，不是「在下一次启动时续跑完」（README:384、work/LOG.md 都这么写）。
  两遍都点了 Continue、只有带着没回答提问的那一遍没续跑，反而更支持「有没回答的提问就不续跑」；但诊断里这一句是推断，没有把这两条证据摆出来。另一种解释（那一次 Continue 点在别的委派上）从入库材料里排除不了，写不确定。
- 小错：KNOWN-ISSUES.md:53 K-081 的出处写成 `…/k081-diag//k081-diag/`（重复了一段路径）。

### 步骤 7：文档的数
- 对得上：全量 431（b9abbf4e，216.26s）、442（c246752e，216.65s），model_check 两个 15/0（rerun-4-driver.out、rerun-5-driver.out、mutations/on-*-pytest.txt）；第四遍 13 一致 1 不一致、accept rc=1、15:07:50 到 15:30:02、14 步用时 215/166/15/12/64/30/215/92/43/114/0/114/89/159（rerun-accept-4/summary.txt）；第五遍 14/0、16:05:09 到 16:25:30、用时 217/112/11/11/64/31/161/96/43/102/0/111/95/163、第 2 步多一行「A4.1 OK: W1=done」（rerun-accept-5/）；两遍核对的两行分别是 b9abbf4e、c246752e；已知缺陷 80 条最大 K-081；幻觉日志 202 条最大 H-202（判据写错 71、工具误用 70 = 68 + H-200、H-202）。
- 对不上 / 不准：
  - work/LOG.md 第四遍那一段写「复核者的 33 项变异在 b9abbf4e 上原样重跑，31 项都变红」：入库的记录（文件名、抬头）是 c246752e，且是 31 红、2 跳过（Y24、Y33），不是「31 项都变红」。
  - README:96 假令牌「一共 8 处」（见步骤 4 第 6 条）。
  - AI-HALLUCINATION-LOG.md:229-230 三条新行的顺序是 H-200、H-202、H-201（H-202 排在 H-201 前面）。
- 20 单元在 b9abbf4e、c246752e 上没有重跑（README「没做的」写明了：改的不是它的脚本）。

### 步骤 8：三个提交新增行的扫描（19465ef4..6e5d3d69，文本 4692 行、158 个文件；png 48 张）
- 没有密钥、JWT、LITELLM_MASTER_KEY 或 DSH_LITELLM_API_KEY 的值、带密码的真地址；邮箱只有 git@github.com 和 example.invalid；IP 只有 127.0.0.1。
- ghp_ 命中 5 行都是那个假令牌（README.md、patches/docs-r38d.py、reviews/recheck-1.md 2 行，加我笔记里的 …?token=abc 1 行）；/home/lingxufeng 8 行 5 个文件，都在 m26/patches（mk-k081-diag.py、mk26c.py、recheck-prompt.md、recheck-prompt-final.md）和我的 recheck-1.md 里。


### 步骤 9：截图抽看（三个提交新收 48 张：第四遍、第五遍各 24 张）
- rerun-accept-5/shots/crash/03-paused-delegation.png：DS Bot 窗口，侧栏「SuperAgent 记账」、Chief（Chief of Staff）、TEAM_TOOLS；Chief 说「我是 Chief」，#W2「Paused delegation from Chief to TEAM_TOOLS」卡片带 Cancel / View chat / Continue。和 C3、C4 对得上，画面上没有不该出现的东西。
- rerun-accept-4/shots/crash/03-paused-delegation.png：侧栏 Worker 一行写着「Waiting for your answer 3m」（worker 的提问没人回答）；探针的问题「In one short line: who are you and what do you run for me?」和 Chief 的回答「我是 Chief，你的团队主管（Chief of Staff）…」都在；#W2 暂停卡片里是试验目录的路径。和诊断对得上，画面上没有不该出现的东西。
- README「截图」一节：第四遍的 24 张作者没有逐张看（写明了）；第五遍看了 3 张。措辞小毛病：「第四遍的作者没有逐张打开看」「第五遍的作者打开看过 3 张」读起来像两个人。


### 步骤 10：对 c246752e 新写的判据做变异（K-081 那三处没有入库的变异记录；/tmp/r38-review3/mut2.py、mut2b.py，输出 out/mut2-on-6e5d3d69.txt、out/mut2b-on-6e5d3d69.txt）
- 21 项：变红 14、存活 5。跑完检出干净。
- 红的：WORK_FINISHED 去掉 failed / stopped；读到状态就算做完；读不到也算 0；查的不是 work_ref；库不在当成读到了；A4.1 循环条件写反；只等一次（40 → 1）；等不到也判 RC=1；探针超时不带最后一次返回；不设退出码 4；ok:false 也当成功；到期限不停；求值出错不记下来。
- 活的 5 项（都是时间常数和说明文字，不涉及判定）：
  - M09 fresh-boot.sh:266 去掉 `sleep 3`（测试把 sleep 换成 true 才跑，所以「最多等 120 秒」没有钉住）；
  - M15 crash-probe.mjs:53 `NEWPART_POLL_MS` 3000 → 30000（测试自己定义了这个常数）；
  - M16 crash-probe.mjs:111 默认超时 60000 → 6000（调用处都显式传 60000，实际没有影响）；
  - M17 求值出错时把上一次的返回清掉（没有「最后一次求值出错、之前有返回」的用例）；
  - M19 退出码 4 的那一行不说原因（循环那段只用 3 和 0 试过）。


---

## 结论（第二次复核；对象 19465ef4..6e5d3d69，分支头 6e5d3d69）

**通过。必改 0 条，不阻塞 8 条。** 三个提交都没有碰产品代码、安装器、教程（b9abbf4e：accept.sh、clone-source.sh、两份测试、ACCEPTANCE；c246752e：fresh-boot.sh、fresh_boot_evidence.py、crash-probe.mjs、两份测试、ACCEPTANCE；6e5d3d69：文档和证据）。上一轮 10 条不阻塞意见里 8 条处置到位、2 条是说明（都说得通）；上一轮的必改（六处占位）都填了，文档里没有新的占位。K-081 的判据改动我逐处推过，没有会藏掉该红的东西；第四遍第 5 步不过的诊断成立。基线我实跑：八个测试文件 152 passed, 7 subtests passed in 13.76s，model_check pass=15 fail=0。

### 不阻塞的 8 条

1. **work/LOG.md:2938**：「复核者的 33 项变异在 `b9abbf4e` 上原样重跑，31 项都变红」——入库的记录是 `c246752e`（reviews/recheck-1-mut-mine-on-c246752e.txt 的抬头；README:240 也写 c246752e），而且是变红 31、**跳过 2**（Y24、Y33），不是「31 项都变红」。我在 6e5d3d69 上原样重跑也是 31 / 0 / 2，逐行和入库记录相同。
2. **m26 README.md:96**：假令牌「一共 8 处」不对。HEAD 上是 6 个文件 10 行：tdd/red-1b 4、reviews/review-1-notes.md 1、README.md 1、patches/docs-r38d.py 1、patches/mk26readme.py 1，另有 reviews/recheck-1.md 2 行（我上一轮的笔记引了两次）。docs-r38d.py:126-141 的「现算」是在我的笔记入库之前跑的，定稿前要再算一遍。
3. **K-081 的诊断漏了两条入库证据，另有两句说得不准**（README.md:381-384、work/LOG.md:2940、k081-diag/coordination-works-and-waits.txt）：
   - 第四遍 02b 安顿的输出（rerun-accept-4/out/02b-settle.txt）：「安顿好了（worker 空闲、没有暂停的委派；用了 10 秒；点过 1 次 Continue）」——停引擎之后有一条暂停等人决定的委派，settle-home.sh 点过一次 Continue，W1 还是没有做完（worker 会话 15:14:00 到 15:17:02 没有新一轮）。
   - 第三遍 02b 也「点过 1 次 Continue」（13:21:03–13:21:28），W1 了结在 13:21:22：是安顿那一步点的，不是 README:384、work/LOG.md:2940 写的「在下一次启动时续跑完」。
   - 两遍都点了 Continue、只有带着没回答提问的那一遍没续跑，反而更支持「有没回答的提问就不续跑」，但现在这一句是推断，证据没摆出来；那一次 Continue 是不是点在 W1 上，从入库材料里排除不了（不确定）。归类（基座行为 + 第 2 步判据留下的状态）不受影响。
4. **KNOWN-ISSUES.md:53**：K-081 的出处写成 `…/m26-clone-source-2026-12-11/k081-diag//k081-diag/`（重复了一段路径）。
5. **AI-HALLUCINATION-LOG.md:228-230**：三条新行的顺序是 H-200、H-202、H-201。
6. **K-081 那三处改动没有入库的变异记录**（只有先红后绿）。我做了 21 项：变红 14、存活 5，活的都是时间常数和说明文字，不涉及判定——fresh-boot.sh:266 的 `sleep 3`（测试把它换成 true，「最多等 120 秒」没钉住）、:263 的 40 次；crash-probe.mjs:53 的 `NEWPART_POLL_MS`（测试自己定义了这个常数）、:111 的默认 60000（调用处都显式传 60000，实际没有影响）；退出码 4 那一行不说原因、最后一次求值出错时上一次的返回被清掉，都没有用例。建议各补一条断言。
7. **m26 README.md:445、447**：「第四遍的作者没有逐张打开看」「第五遍的作者打开看过 3 张」读起来像两个人（都是作者）。
8. **scripts/fresh_boot_evidence.py:462**：`sqlite3.connect(...)` 在 try 外面，连接本身抛错时（比如 -shm 建不了）打的是一段 traceback、退出码 1，不是头注释说的 4；fresh-boot.sh 那边照样落「注意」那一行，不影响结论。

### 核过没问题的

- **上一轮 10 条的处置**（b9abbf4e）：1 → accept.sh:92 模式 `RESULT: [A-Z]+( \([0-9]+\))? on DS-Bot `，:86-88 读不到被测的提交打「注意」不说一致；2 → clone-source.sh:25 多一支 `git@*\?*|git@*\#*`；3 → 六处都有用例或断言（新测试 test_the_conclusion_line_does_not_write_the_address、test_a_longer_abbreviation_on_the_cloned_side_is_still_the_same_commit、test_a_failed_walk_line_is_read_too、test_when_the_commit_under_test_cannot_be_read_nothing_is_claimed；清单那段测试现在连 :104 的退出码一起取）；4 → PLAN.md:69「第 38 轮 80 条（最大编号是 K-081）」，实数 80（一 18、二 20、三 42）；5 → README:537「446 个文件、447 行」，实数 448 个文件、447 行；7 → mutate-a3.py:27-28 从 git 读；8 → PLAN.md:113 未勾项；9、10 是说明。第 6 条见上面第 2 条。
- **我的 33 项在 6e5d3d69 上原样重跑**：31 红、0 活、2 跳过（Y24、Y33 的锚点被 b9abbf4e 改掉了那一行，确实对上 0 处），逐行和作者的记录相同；上一轮存活的 Y04、Y05、Y07、Y17、Y23、Y26 现在都红。照原意重做的 Y24、Y33 各红 5 条（reviews/recheck-1-mut-mine-redo-on-c246752e.txt）。作者的说法对。
- **作者的变异脚本在我的检出上重跑**：mutate-a3.py 4 项都红（基线 74 passed）；mutate-r38c.py 的 K01 到 K09 都红（基线 116 passed, 7 subtests），改法和我列的六处一一对应。rerun-4-driver.out、rerun-5-driver.out 里四批 87 项 70/0/17、这 9 项 9/0/0。
- **A4.1（fresh-boot.sh:259-271）不藏该红的**：位置在 boot-check 之后、第一次 kill_own 之前，这一步的结论 A1–A10 在它之前就判完了；它只推迟停引擎，等不到就打一行注意、照旧往下走，和改之前完全一样。它躲开的是「第 2 步留下的状态到第 5 步被撞上」，而那件事本身记成了 K-081。`set -u` 没有 -e，`ok` 这个名字下面 :296 的循环本来就在用。等不到的那一行只有测试守着、入库的几遍里没出现过——README「没做的」写明了。
- **--work-status 可靠**：协调库在 Linux 上是 WAL（coordination-db.js:784-785），引擎开着的时候只读读不受阻；`works.status` 的取值是 idle / queued / running / waiting / paused / needs_verification / stopping / done / failed / stopped（coordination-db.js:288-290），「做完」的三个正是 DS-Bot 自己在 parts.js:2059 排除的那三个；`work_ref` 是 UNIQUE。第五遍在引擎开着时读到 `W1=done`。
- **newpart-idle**：以前用的是公共的 poll()，两次之间其实睡 1000 毫秒（头注释的「每 3 秒」一直不准），现在才是真的 3 秒；默认超时都是 60000，最后一次尝试都落在 60 秒内；成功时的输出和以前一样；读它的只有 crash-recovery-check.sh:148-149（成功看前缀 `{"ok":true`，其余一律算不过并把原文带出来），新格式不会被读错。
- **K-081 诊断**：refusal-code.txt 引的 parts.js 2059、2064-2076、6420、6455-6456 和 DS-Bot 0.4.7 的源码一致；我们的插件里没有这句提示语；提交 b9abbf4e 没碰产品代码和第 2、5 步的判据；第四遍的截图 rerun-accept-4/shots/crash/03-paused-delegation.png 上侧栏 Worker 一行就是「Waiting for your answer 3m」。
- **数**：全量 431（b9abbf4e，216.26s）、442（c246752e，216.65s），model_check 两个 15/0；第四遍 13 一致 1 不一致、accept rc=1、14 步的用时；第五遍 14 / 0、用时、第 2 步多一行 A4.1 OK；两遍核对的两行；已知缺陷 80 条最大 K-081；幻觉日志 202 条（判据写错 71、工具误用 70）。
- **扫描**：三个提交新增 4692 行文本，没有密钥或真地址里的密码；邮箱只有 git@github.com 和 example.invalid；IP 只有 127.0.0.1；`/home/lingxufeng` 8 行 5 个文件，都在 m26/patches 和我自己的笔记里。
- **截图**：看了第四遍、第五遍的 crash/03-paused-delegation.png 各一张，和读数对得上，画面上没有不该出现的东西。

### 没核的

- 全量 pytest（442）、20 单元、清单整遍、wait_window_test.py 都没有自己跑（只看了入库的输出）。
- 第 3 遍、第 4 遍的试验目录（/tmp/bot-r38k-accept、/tmp/bot-r38l-accept）不许碰，「现读 W1=done / W1=waiting」没有复核。
- 新收的 48 张截图只看了 2 张。
- 第四遍那一次 Continue 点在哪一条委派上，入库材料里看不出来。
- 第四遍的 24 张截图作者没有逐张看（README 写明了）。

