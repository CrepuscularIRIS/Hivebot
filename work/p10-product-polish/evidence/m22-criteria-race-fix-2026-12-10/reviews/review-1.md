# PR #66（p10-r35-recheck）审查结论

- 审查者：review-r36（只读子代理）；2026-12-10 22:15–23:25 America/New_York
- 被审：头提交 68b26811437379daf874829bac475fbacd7b8e04（lead 22:17 通知的更正提交，父提交 8d27a4ac）；基线 main = f6c84a93038c0b5933d7f48f052e527b4332429a；base..head 共 10 个提交、207 个文件
- 检出：/tmp/bot-wt/r36-review（detached，68b26811）——审完已删（23:30，`git -C /home/lingxufeng/bot worktree remove --force`，退出码 0；删之前检出是干净的，主工作区没提交的 4 条路径没动）
- 环境：Ubuntu 24.04.5，Python 3.13.5，pytest 9.0.3，node v22.23.4，负载 6–7；DS-Bot 0.4.7 源码读的是 /tmp/bot-demo-047/squashfs-root/resources/app/node_modules/ds-bot/src/host/（只读）
- 做了什么、没做什么：没启动 DS-Bot，没重跑 20 单元和演示，没跑全量 pytest、xvfb_reap_test.py、wait_window_test.py；跑了任务书允许的五个测试文件和 model_check_test.sh，另跑了三个只读文档的一致性测试（product_docs_tables_test、newcomer_docs_test、evidence_checksums_test，如实报告）；做了 45 项自己的变异，并把入库的 mutate.py 在干净的检出上重跑了一遍。

## 结论

**不通过。必改 2 条，不阻塞 12 条。**

两条必改都是文字更正：一条是把「单元耗时的中间那个数」写成了「结果文件落盘时间的中位数」（8 处），一条是把界面上不显示的一句静默回话写成了用户看得到的收尾（10 处，含给用户看的教程和发布说明）。改完这 2 条就可以合并，不需要重跑任何判据。判据修复本身（K-063、K-065、K-066、K-067、K-068）对照 DS-Bot 0.4.7 源码和入库的输出，我没有找到错处；重跑输出里的数逐个对过；入库的变异记录属实（我在干净的 68b26811 上重跑：24 项全红）。

## 必改（2 条）

### 必改 1｜「中位数 12.3 秒」不是结果文件落盘时间的中位数

- 写法都是同一句：「正常单元的结果文件 6.0 到 18.0 秒落盘、中位数 12.3 秒（前 6 个 10.3 秒、后 6 个 11.2 秒）」。位置：
  - work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10/README.md:3、:38
  - docs/product/ACCEPTANCE.md:57（「连续 20 个主路径单元」那一行）
  - docs/product/KNOWN-ISSUES.md:86（K-067）
  - work/p10-product-polish/PLAN.md:106
  - docs-public/RELEASE-NOTES.md:6
  - work/p10-product-polish/evidence/m3-soak-20-2026-12-08/README.md:113
  - work/LOG.md:2840
- 证据：
  - m22 的 rerun-2/soak.out:55 原话是「正常单元耗时中位数 12.3 秒（前 6 个 10.3 秒，后 6 个 11.2 秒）」——算的是单元总耗时 `totalMs`（m3-soak-20/scripts/soak.mjs:305 `rec.totalMs = Date.now() - t0`、:368），不是结果文件落盘时间 `fileMs`。
  - 而且脚本的 `med()` 不排序：soak.mjs:369 `arr[Math.floor(arr.length / 2)]` 取的是时间顺序排在中间的那一个。
  - 我用 rerun-2/soak-out/soak.json 复算了 17 个 normal 单元：`fileMs` = 6000…18013 毫秒，中位数 8003（**8.0 秒**）；`totalMs` 按时间顺序第 9 个是 12297（脚本印的 12.3 秒），排序后的中位数是 14280（14.3 秒），范围 8.2–28.4 秒；前 6 个的真中位数 10.8 秒，后 6 个 13.3 秒。
- 怎么改：要么照脚本原话写「单元耗时……中间一个 12.3 秒」，要么写真数「结果文件 6.0 到 18.0 秒落盘，中位数 8.0 秒」。`med()` 不排序是基线就有的（f6c84a93 的 soak.mjs:388 是同一个 med()，:404 是同一句汇总），不要求这次改脚本。动了 m22、m3-soak-20 两个证据页的文字，它们的 SHA256SUMS 要跟着重生成。

### 必改 2｜「Chief 只回一句 [PASS]」——这句在界面上不显示，用户看到的是 Chief 没有出声

- 写法：
  - docs/product/KNOWN-ISSUES.md:51（K-064「收尾措辞会变……偶尔只回一句 `[PASS]`」）
  - docs/product/ACCEPTANCE.md:92（AC-8 那段「Chief 的收尾只有一句 `[PASS]`、不带文件名」）
  - docs-public/RELEASE-NOTES.md:17、:19
  - docs/product/DEMO-SCRIPT.md:103（「偶尔只有一句 `[PASS]`」——这是给用户看的教程）
  - work/p10-product-polish/PLAN.md:105
  - work/p10-product-polish/evidence/m21-independent-rerun-2026-12-10/README.md:3、:22、:34
  - docs/product/AI-HALLUCINATION-LOG.md:180（H-152）
- 证据：
  - DS-Bot 0.4.7 源码：`constants.js:109-111` 的 SILENT_TURN_TEXT 正则里明写 `[PASS]`，注释是「Pure silent/pass/stage-direction text produced on a Bot-triggered own-chat turn when the Bot has nothing to tell the user」；`parts.js:5535-5541` 在 Bot 触发的轮次里把这种话从会话条目里去掉（注释原话：「so live feed and sidebar preview never flash [PASS]」）；`parts.js:5652-5655` 由 Bot 的转投触发的那一轮算 Bot 触发——演示里 Chief 的收尾正是 Recorder-A 在群里的回报触发的。
  - 现状对得上：验收子代理自己记了「Chief 那句 `[PASS]` 在 8 秒之后的页面文字和截图里都没有出现，群聊停在 Recorder-A 那条消息上……我没核实」（m21 的 verdict.md:216、:284）。它的截图 demo/run1/shots/04-result.png 我打开看了：群聊最后一条是 Recorder-A 的「已完成：文件 classroom-A.txt……」，Chief 后面没有出声。
- 为什么要改：K-064 是记产品行为的条目，现在写的和用户实际看到的不一样；教程、验收表、发布说明都照这句写了。验收子代理留下的那个「没查清」，源码里有答案。
- 判据怎么办由作者和用户定：第 35 轮把收尾一项改成「成员交活之后 Chief 在群里回过话就算」（m1-main-path/scripts/mp_evidence.py:96-109，任何 assistant/message 都算；scripts/tests/main_path_evidence_test.py 的 `test_a_terse_pass_counts_as_a_wrapup` 钉着）。它把一句界面上不显示的静默回话算成了收尾——按这一条，那一遍从 FAIL 变成了 PASS，而用户在群里看到的是 Chief 没有收尾。继续算通过也说得通（DS-Bot 的设计是「没什么要补充就不出声」），但文字必须写成「Chief 有时不在群里出声（它回的是一句界面不显示的 [PASS]）」，AC-8 那一行「第 1 遍不过的原因」照实改。要是决定静默的不算收尾，判据和 AC-8 要另外返修。

## 不阻塞（12 条）

1. **K-068「等不到时群名留空……由会话证据脚本自己认群」和实际流程对不上。** 写在这几处：m22 README:23、KNOWN-ISSUES.md:87、RELEASE-NOTES.md:5、scripts/tests/mp_group_title_test.py:7、main-path-walk.sh:123 和 :126（注释和 bad 那句）、m1-main-path README:101。实际：标题没等到时 GROUP 是空的，但 main-path-walk.sh:133 还留着基线就有的 `[ -n "$GROUP" ] || GROUP="You, Chief, $BOT"`（f6c84a93 的第 130 行），群名被换成这句默认猜法后才传给 mp_evidence.py（:161），mp_evidence.py:70 那道「不以 You, 开头才自己认」的守卫在走查流程里走不到。不会假通过（已经记了一条 bad，拿错群名去找证据也只会不过），但文档描述的机制不是实际跑的机制。
2. **验收子代理在 20 单元（AC-5）下面的三条疑点没有处置记录**——m21 README:28-36 的处置表没收，KNOWN-ISSUES 和 m3-soak-20 README 里也搜不到：①「中断真的打断了活」不是通过条件（verdict.md:99；soak.mjs:272「150 秒没等到 worker 开新一轮，照样中断」只打日志）；②正常退出和崩溃的返回值没人看（verdict.md:100；soak.mjs:97 找不到引擎子进程时用 log 不用 fail，:274-275 调用时不接返回值）；③「收引擎」那行的 engines=0 数的是启动器 engine-host.mjs，不是引擎（verdict.md:105；soak-20.sh:56，K-063 之后已有 engine_pids 可用）。这一遍和修后那一遍的三次中断都落在 worker 开工后 4.6、8.2、8.6 秒（rerun-2/soak.out:32、41、45），结论不受影响；但应当记下来（修，或登记进 KNOWN-ISSUES）。
3. **测试没钉住的几处**（我自己 45 项变异里存活 10 项，表见文末）：
   - soak_wait_test.py:179-181 的 `test_units_take_their_baseline_only_after_both_tails_are_loaded` 名字说「记起点之前先等会话尾」，实际只数 `await waitTails(state, [chief, worker.id], 30000)` 出现 2 次——把记起点（w0/c0）挪到它前面，就是 K-067 单元那一处的竞态，14 条照旧全绿。
   - `waitIdle` 的「连着 2 次空闲」没有行为测试（改成 1 次全绿）。
   - engine_pids 的反面没有诱饵：去掉进程名那一道筛（engine-pids.sh:11）、正则不转义点、多认一个名字 grep，全绿。库里的诱饵是「名字像、命令行不像」（engine_pids_test.py:55），被 pgrep 的模式先挡掉了；「命令行像、名字不像」没有样例。
   - 静态钉句子的局限：engine_pids_test.py:78 钉的是不带引号的 `= node ]`，在 demo-run.sh 里另留一份带引号的只认 node 的 engine_pids 能躲开。
   - 影响小的：settleTitle 第一读不 await（mp-title.mjs:17）、mp-hands.mjs:129 不传剩余时间、:132 不记 why、mp_evidence.py:103 交活那行不限首行——都没有测试钉。
4. **soak-wait.mjs:64 的注释「正常回话、报错卡都走这一种（replied = true）」在源码里找不到依据（不确定，没起引擎验证）。** 报错卡是界面按 turn/end 的错误码渲染的（文字在 client.js 和 ui/dist 里；故障注入判据也是在页面文字里数「Could not reach the model service」），parts.js 只给 show_view 盖 `view` 条目（:5594、:5597），会话尾的 preview 不会变成报错卡。照这个读法，模型服务不通时 `lastBotAt` 不前进、末条也不换，暖场要等满 180 秒才判不过（旧版 90 秒）。结论方向不变（都是不过），只是慢；`test_an_error_card_ends_the_wait_without_a_bot_reply` 和 `test_an_error_card_that_is_a_bot_item_also_ends_the_wait` 的假状态是按「报错卡会换末条 / 会成为回话条目」造的，和源码不一致。
5. **PLAN.md 前后不一致。** :69「已知缺陷清单」那一格里，前半句写「第 36 轮修掉 K-067、K-068（仍是 67 条）」，同一格末尾又写「后两条未修」；同一格把 K-067 写成「暖场的时限」，是第 35 轮的旧说法。:70「清单以外的判据和之后的版本还没有（复跑）」和 :103「不在验收清单上的判据（20 单元、卸载还原）还没有非执行者复跑」在本 PR 自己的第 35 轮之后已经过时（这两行本 PR 没动，基线就有）。
6. **幻觉日志两处小的不一致。** :21「造成真实世界副作用的只有两条（H-01、H-12）」——H-159 的后果是原件被删、找不回来，H-153 的后果是 key 进了一次子代理的会话记录，算不算「真实世界副作用」由作者定，但这句现在和新条目对不上。:185（H-157）写「20 单元 13 条 FAIL」，结论行原文是 `RESULT: FAIL (17)`（13 是被挡的单元数，另有 3 条「重启后之前的文件丢了」、1 条「结果文件 7/20」）。
7. **m22 README 三处小的。** :29「20 项里 2 项存活（mutation-a-first.txt）」，记录表头是「22 项，变红 20，存活 2」。:64 的文件表只列了 patches/ 里 5 个脚本，实际 12 个（archive.py 在 :49 被提到却没列；docs1-const.py、docs1–4.py、readings.py 也没列）。:40「起跑和结束时 Xvfb、应用都是 0」——rerun-2/driver.out 三行只有 Xvfb 和负载的读数，没有「应用」数（结束时 engines=0 见 soak.out:68，起跑时只有前提检查通过这一间接证据）。
8. **新错：三个证据页的第 36 轮补记里反引号占位符「¤」没换回去**（8d27a4ac 带进来的；m22/patches/docs2.py:8-16 的 `patch()` 写了 ¤…¤ 却没有换回反引号）：m1-main-path-2026-12-09/README.md:99、101、103；m3-soak-20-2026-12-08/README.md:108、111、113；m21-independent-rerun-2026-12-10/README.md:47、51——共 8 行、40 个，页面上直接显示「¤mp-title.mjs¤」。和 H-141 记的是同一类错（那个条目正文里的 ¤ 是用词，不算）。改的话三个目录的 SHA256SUMS 要重生成。
9. **「六张截图」和归档脚本对不上。** m22 README:49 和 H-159（AI-HALLUCINATION-LOG.md:187）写「归档脚本里列了演示的六张截图却没拷」，patches/archive.py:16-17 的 `shots` 只有 5 项（result-1/2/3、new-bot-1、chief-opening-1），同一段话自己写的也是「这五行都报不同」「5 张不同」。
10. **ACCEPTANCE.md:7 标点。**「……不是验收方的结论。；不在验收清单上的三个判据……」「。；」连用；这一段末句「修判据之后的重跑是作者做的」没有句号。
11. **soak.mjs 两处残留（都不造成假通过）。** :339 暖场前 `await waitQuiet(chief, 120000, '暖场前')` 的返回值没接，120 秒没空下来照发（可能提前判不过）；:299-311 单元收尾时 waitTails 超时会记两条 FAIL（`fail()` 一次、`rec.ok=false` 一次）。
12. **入库的五份变异记录都是在没提交的工作区上跑的**（表头自己写了「未提交的路径 12 / 2 / 4 条」），对不上一个确切的提交。我在干净的 68b26811 上把 patches/mutate.py 重跑了一遍：24 项全红，跑前跑后工作区都是干净的（/tmp/r36-review/mutation-author-rerun.txt），这一条算是补上了；以后记录里带上被测提交的完整哈希和脏路径清单就行。

## 核过没问题的

### 第 1 项 说法对证据

修后重跑（m22/rerun-2，b73afb84）——逐个到输出文件里找过：

| 说法 | 在哪 |
|---|---|
| 20/20、612.2 秒、引擎启动 4 次、轮转 3 次 | rerun-2/soak.out:55（soak.json：units 20、secs 612、starts 4、rotations 3、fails 0）；exit=0 在 :57 |
| 暖场 17.2 秒回了 PONG | soak.out:20 |
| 正常退出后 56.6 秒文件落盘；两次崩溃后 60.1、52.0 秒 | soak.out:34、43、47 |
| 健康检查「全链健康」；state.lock 已清、engines=0；trigger 23、ticket 0、effect 0 | soak.out:66、68、70；插件库计数 2→23，多 21 = 发出去 21 句（soak.json sentCount 21） |
| 演示 189.5、157.5、155.5 秒，从开始到结束 516.8 秒；RESULT: PASS × 3 | rerun-2/demo.out:50、80、109、111 |
| 三遍群名都是「You, Chief, Recorder-A」；建群 3.381、3.399、3.397 秒；发出到落盘 33.05、29.81、33.00 秒 | rerun-2/demo/run-1..3/main-path.txt 的 TIMES 行 |
| 「首启后完全退出」16.93、16.67、16.68 秒 | demo.out:28、57、87 |
| 会话尾 0.24 秒才到 | probe/tail-probe.json：45 秒 219 次读数，bot 条目 32 毫秒出现，Runner 的 lastAt/preview/轮次号/lastBotAt 241 毫秒到；Chief 的空会话只有 lastAt 0、preview 空，45 秒内没有轮次号 |
| 变异 24 项全红 | mutation-e-final.txt，且我在干净检出上重跑属实 |
| 全量 356 | pytest-final.txt；collect-only 356，逐文件 16 个数与 ACCEPTANCE.md:102 一致 |
| 幻觉日志 159 条 | H-01 到 H-159 连续无重复；五类 21 + 22 + 57 + 53 + 6 = 159（基线 148 + 第 35 轮 6 + 第 36 轮 5） |
| KNOWN-ISSUES 67 条 | K-001 到 K-068（缺 K-045，基线也缺）；三张表 17 + 19 + 31 行；列数 5 / 3 / 3 |
| 第一版那遍重跑（rerun-1-invalid）的说法 | 暖场 6.0 秒、单元 1–7 过、轮转后 13 个单元被挡、`RESULT: FAIL (17)`、演示三遍读到「[object Promise]」、`RESULT: FAIL (10)` |
| 四份全量输出 355 / 3 failed 353 passed / 1 failed 355 passed / 356；三份先红 9 / 7 / 2 条 | pytest*.txt、tdd-red-*.txt，和 README「出过的错」一段对得上 |
| 证据清单 | m21 118 条、m22 60 条、m1-main-path 15 条、m3-soak-20 17 条，`sha256sum -c` 全过，清单里的文件数等于目录里的文件数 |

第 35 轮（m21）：演示 198.1、127.2、150.8 秒，`RESULT: FAIL (2)`、EXIT 1，日志里 3 行带 [1] 的 FAIL（demo/run.txt:24-26、34、63、92、96；meta.txt）；20 单元 20 个通过、引擎启动 4 次、轮转 3 次、重启后 52.6、57.0、51.0 秒落盘（soak/out/soak.json、soak/run.txt:42、46、54）；卸载还原 17 行 OK、0 行 FAIL、清单 12 个文件（restore/run.txt）；作者第一次重跑 ABORTED、rc=4（rerun-1-failed/demo.txt:7-8），第二次 `RESULT: FAIL (15)`、rc=1、第 1 遍 177.0 秒、第 2、3 遍群名读成「Recorder-A」（rerun/demo.txt:59、94、107-108；run-2、run-3 的 main-path.txt:10）；335 passed（rerun/pytest-branch.txt）；第 1 遍现场四张截图在。

更正提交 68b26811：改的 6 个文件和 lead 说的一致（RELEASE-NOTES.md、AI-HALLUCINATION-LOG.md、work/LOG.md、m22 的 README.md 和 SHA256SUMS、新增 patches/docs4.py），没碰判据脚本和测试；RELEASE-NOTES.md:8 的「五条」和 H-155 到 H-159 一一对得上；库里不再有地方说 m22 里有截图（剩下的「六张」都是引述原稿或「出过的错」）。

### 第 2 项 修复本身的道理（对照 DS-Bot 0.4.7 源码）

- `tailReady`、`turnOf`、`waitReplied`：parts.js:5894 PREVIEWABLE = bot、user、answer、post、view；:5897 isBotReplyItem（kind 是 bot，或已结清的 view）；:5921-5931 applyTail（来一条可预览条目就改 lastAt/preview，是回话才改 lastBotAt，其余沿用前值）；:5932-5985 fillTail（异步翻记录；空会话落到 {lastAt: 0, preview: ''}；出错时把 null 删掉、下次重读）；:5986 chatTail 第一次读到的是 undefined；:5990-6002 session/event 监听，带轮次号的事件一到就抬高 latestTurn。channel.js:395-406 botTailOf：会话尾没加载时 lastAt/preview/lastBotAt 整个不在；latestTurn 还会取本进程记的 rt.latestTurnOf（turns.js:296-305），所以「有轮次号」不等于「会话尾加载出来了」。channel.js:860-886 state 接口 since=0 时每次现算 view()。→ 作者的三条推理（看 lastAt、空会话是 0 不是「不知道」、回话看 lastBotAt）都站得住；第一版用轮次号当标志确实错。
- 作者没想到的情形我找了四种，都没有造成假通过的路径：①`lastBotAt` 不前进——只在 Chief 没有产出 assistant/message 时（出错、静默话被去掉）；暖场这一句是用户触发的轮次、要的是文字回话，不受静默规则影响。②报错卡不是回话条目（不阻塞 4）。③轮转后的空会话——`tailReady`、`turnOf` 处理了，探针的读数和 rerun-2 轮转之后的单元 8–20 都印证了。④暖场前 Chief 没空下来——不拦，照发（不阻塞 11）。
- `settleTitle`、`newgroup`、P3、`mp_evidence.py`：每 150 毫秒读一次标题，直到以「You, 」开头且带两个成员名；等不到 title 留空、seen 记读到的；mp-hands 仍回 ok=true；走查脚本 P3 空群名记一条 bad；mp_evidence 拿到不像群标题的名字就自己认。逻辑自洽，只是「自己认群」和 :133 的默认值有出入（不阻塞 1）。
- K-063：真引擎的命令行是「…/resources/primary-runtime/dependencies/node/bin/node --expose-internals …/resources/app/src/host.mjs …」、进程名是 MainThread（m21 demo/proc-mid.txt:12、34）；engine-pids.sh:10-11 的两道筛（命令行里有 resources/app/src/host.mjs + 进程名是 node 或 MainThread）对得上。安装器自己的 runtime_engine_pids_on（scripts/dsbot-provision/runtime.sh:100-111）按环境变量 DSH_HOME 认，不受 K-063 影响。

### 第 3 项 测试守不守得住

- 跑过的（都在我的检出 68b26811 上；PYTHONDONTWRITEBYTECODE=1、`-p no:cacheprovider`；跑完 `git status --porcelain` 是空的）：
  - `python3 -m pytest -q -p no:cacheprovider` 五个文件：**48 passed, 3 subtests passed in 7.44s**（soak_wait 14、mp_group_title 6、main_path_evidence 21、verdict_rerun_findings 4、engine_pids 3），退出码 0。
  - `bash scripts/tests/model_check_test.sh`：**pass=15 fail=0**（和 m22/model-check-final.txt 一致）。
  - 另跑三个只读文档的测试：product_docs_tables_test **11 passed**、newcomer_docs_test **16 passed**、evidence_checksums_test **5 passed**（都不在禁单上）。
- 我自己的变异 45 项（脚本 /tmp/r36-review/mut.py，结果 /tmp/r36-review/mutations-mine.txt；每项改、跑、按字节还原并核 sha256，跑完检出干净）：**35 项变红，10 项存活**。
  - 守住了的：`tailReady` 要求 lastAt > 0、`turnOf` 对空会话回 undefined、`replied` 用 >、连着 3 次空闲、去掉「干过活且末条换了」、去掉 ran、`waitTurn` 用 >、`waitTails` 要每个 Bot 都到、暖场的 120 秒和 180 秒、暖场的 waitTails、暖场要求 replied、`before.replyAt` 记上一条回话、单元收尾的 waitTails、暖场前等 Chief 空下来；标题要带成员名、没等到不把读到的当群名、两次读之间要停、只读一次会下结论、走查脚本不把读到的当群名也不把空群名说成建好了、mp_evidence 的群名守卫、收尾要在交活之后、收尾不算「必须带文件名」的反面、收尾口径改回去；engine_pids 只认 node、只认 MainThread；demo-run 的守卫、clone 目录名、FAIL 行转计数；健康检查的 home、DSBOT_HOME、DSH_HOME 三处；走查脚本的守卫。
  - 第 35 轮修复部分我补了 19 项（E1–E13、T8–T10、T13–T15），14 项变红；存活的是 E3、E4、E5、E7、T14（不阻塞 3）。
  - 存活的 10 项：

| 编号 | 改坏了什么 | 相关测试的结果 |
|---|---|---|
| S7 | waitIdle 连着 1 次空闲就算 | 14 passed |
| S15 | soak.mjs 单元里先记起点、再等会话尾 | 14 passed |
| T2 | settleTitle 第一读不等异步函数 | 27 passed |
| T6 | mp-hands 等标题用整个 ms，不给剩余时间 | 27 passed |
| T7 | mp-hands 没等到标题不记 why | 27 passed |
| T14 | mp_evidence 交活那行不限定在首行 | 27 passed |
| E3 | engine_pids 去掉进程名那一道筛 | 7 passed, 3 subtests |
| E4 | engine_pids 正则不转义点 | 7 passed, 3 subtests |
| E5 | engine_pids 多认一个名字 grep | 7 passed, 3 subtests |
| E7 | demo-run 另留一份带引号的只认 node 的 engine_pids | 7 passed, 3 subtests |

- 入库的变异记录可信：patches/mutate.py 的写法（改、跑、按字节还原、核 sha256）和我一样；24 项的锚点在最终头上都正好一处；我在干净的 68b26811 上重跑 24 项全红。

### 第 4 项 文档和计数

核过没问题的：ACCEPTANCE 的 pytest 行（356，逐文件 16 个数）；「第 35 轮是 335 条」；KNOWN-ISSUES 67 条和三张表的列数；幻觉日志 159 行和五类合计、版本行「第 36 轮五条」；AC-9 那一行新写的三处来源标注（根 README 开头两段、SPEC §2、DEMO-SCRIPT 的 17 处 [DS-Bot] / [Hivebot]）和 m20 目录都在；product_docs_tables_test 自己也过。有问题的在不阻塞 5、6、7。另外记一笔旧问题：KNOWN-ISSUES 第一节 K-048 那行在 5 列表里占了 7 格，基线 f6c84a93 就是这样，不是这次新错的。

### 第 5 项 不该进公开仓的东西

- 对 base..head 新增的 6279 行做了模式扫描（sk-、ghp_、github_pat_、xox、AKIA、PRIVATE KEY、JWT、Bearer、hf_、AIza、glpat_、npm_）：0 命中；`KEY=值` 形式（LITELLM_(API_)?KEY 后面跟字面值）、token=、Authorization、x-api-key：0 命中；邮箱 0；非回环 IP 0；配对码 0。剩下的长串只有 sha256、会话 id、路径和测试名。
- 验收子代理把 key 显示在工具输出里那一次（H-153）：库里只有「发生了什么」的文字（AI-HALLUCINATION-LOG.md:181、m21 README:14、verdict.md:293、notes.md 的 19:08 那条），没有值。
- 新增的二进制只有 7 张 PNG（都在 m21：demo/run1/shots 4 张、rerun/run2/shots 3 张）。我逐张打开看了（Chief 开场页、建成员的设置面板、建群后的空群、结果页）：没有 key、没有个人信息。
- 入库的脚本只写 key 的取法（m22/patches/rerun2.sh:6、archive.py:5 从 app/ui/.env 读），没有值；K-055 那一类「脚本里写着 key 文件路径」的行这次没有新增带值的。
- m22 里确实没有截图（rerun-2/demo/shots/ 不存在，m22 下没有任何图片），README:67 已经照实写明。

### 第 6 项 新错

找到的都列在上面：必改 1、2；不阻塞 4、8、9、10。脚本里（engine-pids.sh、demo-run.sh、soak-20.sh 的健康检查那一步、soak-wait.mjs、soak.mjs、mp-title.mjs、mp-hands.mjs、main-path-walk.sh、mp_evidence.py、八个测试文件）我没有读到新的逻辑错处。

## 没核的

1. 没启动 DS-Bot，没重跑 20 单元、演示 3 遍和 soak-20.sh：K-067、K-068 在真引擎上的效果，我只读了源码、探针记录和作者的重跑输出。
2. 没跑全量 pytest（356 条）、xvfb_reap_test.py、wait_window_test.py。
3. key 的按值对查没做（不许读 app/ui/.env）：只能靠模式扫描、「库里没有 KEY=值 形式的行」，以及作者归档脚本里的按值检查（archive.py:21，跑没跑过我看不到）。
4. /tmp 下的原件（/tmp/r36-accept、/tmp/bot-r36-demo、/tmp/bot-r36-soak 等）没碰，只看了入库的副本；m22 丢掉的截图无从核对。
5. Chief 那句 [PASS] 的原话：那一遍的会话记录不在库里，我只能引用作者的说法（m21 README:34），加上截图和源码。
6. work/LOG.md 第 35 轮那一段只对了里面和证据相关的数（198.1 等、335 passed、119 个文件），其余叙述没有逐句核；作者第 35 轮重跑时「负载 14 上下」这类环境读数库里没有对应文件。
7. GitHub 上 PR 的页面（描述、评审记录）没看。
8. soak.mjs 的 `med()` 不排序是基线行为，以前各轮记录里的「中位数」我没有回头重算。

## 附：留下的文件（都在 /tmp/r36-review/ 下）

- review.md 本文件；末尾附审查过程中的原始随记
- mutations-mine.txt、mut.py：我的 45 项变异的结果和脚本
- mutation-author-rerun.txt：入库的 patches/mutate.py 在干净的 68b26811 上重跑的输出
- added-lines.txt：base..head 新增的行（扫描用）；collect.txt：pytest --collect-only 的输出；py-*.txt：三个文档测试的输出

---

## 附：随审随记（审查过程中的原始记录，定级以正文为准）


审查者：review-r36（只读子代理）
时间：2026-12-10 22:15 America/New_York 起审
检出：/tmp/bot-wt/r36-review（detached）
- 22:15 先建在 8d27a4ac8188f569db39eedef73c093fbedf8235（任务书给的头）
- 22:17 lead 通知更正提交已推：重新 fetch，origin/p10-r35-recheck = 68b26811437379daf874829bac475fbacd7b8e04（父提交 8d27a4ac，只多一个提交）；检出 `git checkout --detach 68b26811`。**审查以 68b26811 为准。**
- 68b26811 实际改了 6 个文件：docs-public/RELEASE-NOTES.md、docs/product/AI-HALLUCINATION-LOG.md、work/LOG.md、m22 的 README.md、SHA256SUMS、新增 m22/patches/docs4.py（和 lead 说的一致：没有碰判据脚本和测试）
- lead 的两条补充：(a) m22 README 原稿「rerun-2/」那行写「六张截图」，实际一张没收进来——我核实：`rerun-2/demo/shots/` 不存在，m22 下没有任何 png/jpg/webp；按「文档说了、证据里没有」记。(b) 任务书第 5 条里「截图在 m22 的 rerun-2/demo/shots/」作废。
基线：main = f6c84a93038c0b5933d7f48f052e527b4332429a（origin/main 与本地 main 一致，fetch 之后）

## 状态
- [x] 读任务说明 /tmp/r36-run/review-prompt.md
- [x] fetch origin；建检出 /tmp/bot-wt/r36-review（HEAD=8d27a4ac）
- [ ] 1 说法对证据
- [ ] 2 修复本身的道理
- [ ] 3 测试守不守得住（跑 5 个测试文件 + model_check_test.sh，≥10 项变异）
- [ ] 4 文档和计数
- [ ] 5 不该进公开仓的东西
- [ ] 6 新错
- [ ] 删除检出

（下方随审随记；最终结论在文末「结论」一节）

## 随审随记（22:25）

### 22:35 进度
- 跑过的（都在我的检出 /tmp/bot-wt/r36-review 上，PYTHONDONTWRITEBYTECODE=1、-p no:cacheprovider，跑完 git status 干净）：
  - pytest --collect-only scripts/tests：356 条；逐文件 engine_pids 3、verdict_rerun_findings 4、soak_wait 14、mp_group_title 6、main_path_evidence 21、wait_window 55……和 ACCEPTANCE 的 pytest 行一致。
  - 五个测试文件：48 passed, 3 subtests passed in 7.44s（14+6+21+4+3）；bash scripts/tests/model_check_test.sh：pass=15 fail=0（和 m22/model-check-final.txt 一致）。
- rerun-2 的数逐个对过原始输出：20/20、612.2 秒、启动 4 次、轮转 3 次、暖场 17.2 秒（soak.out:20,55,57）；56.6 / 60.1 / 52.0 秒（soak.out:34,43,47）；全链健康、state.lock 已清、engines=0（soak.out:66,68）；trigger 2→23（多 21 = 发出去 21 句）、ticket 0、effect 0；演示 189.5/157.5/155.5、516.8 秒（demo.out:50,80,109,111）；三遍群名都是 You, Chief, Recorder-A，建群 3.381/3.399/3.397、发出到落盘 33.05/29.81/33.00（run-1..3/main-path.txt 的 TIMES 行）；首启后完全退出 16.93/16.67/16.68（demo.out:28,57,87）；探针 219 次读数、条目 32ms、会话尾 241ms（probe/tail-probe.json）。
- rerun-1-invalid 的说法也对得上：暖场 6.0 秒、单元 1–7 过、轮转后 13 个单元被挡、RESULT: FAIL (17)、演示三遍读到 [object Promise]、RESULT: FAIL (10)。
- pytest 四份输出（355 / 3 failed 353 passed / 1 failed 355 passed / 356）和 README 的叙述一致。

### 新发现（待定级）
- **[PASS] 是界面上不显示的静默回话**：DS-Bot 0.4.7 constants.js:109-115 的 SILENT_TURN_TEXT 明写「[PASS]」是 Bot 触发的轮次里「没什么要告诉用户」时回的静默话，parts.js:5535-5541 在 bot 触发的轮次里把它从界面上去掉。验收子代理自己也记了「[PASS] 在 8 秒后的页面文字和截图里都没有出现，没查清」（m21 verdict.md:216、284）；它留的现场 demo/run1/page-after.txt 里群聊确实停在 Recorder-A 那条。第 35 轮改的收尾口径（mp_evidence.py:96-109）把这条静默 [PASS] 算成「成员交活之后 Chief 在群里回过话」，测试 test_a_terse_pass_counts_as_a_wrapup 把它钉死；K-064、DEMO-SCRIPT、ACCEPTANCE、RELEASE-NOTES、m21 README 都写成「Chief 的收尾只有一句 [PASS]」——用户在群里看到的是 Chief 没出声。
- **K-068 的说法和流程对不上**：m22 README:23、KNOWN-ISSUES K-068、mp_group_title_test.py 的文档串都说「等不到时群名留空…由会话证据脚本自己认群」；但 main-path-walk.sh 在 P3 之后留着原来的一行 §[ -n "$GROUP" ] || GROUP="You, Chief, $BOT"§（这次没动），标题没等到时 GROUP 是空的，两行之后就被换成这句默认猜法——传给 mp_evidence.py 的是「You, Chief, Recorder-A」，以「You, 」开头，mp_evidence.py:70 的那道守卫根本走不到「自己认」。结果不会假通过（标题没等到已经记了一条 bad），但文档描述的机制不是实际跑的机制。

### 已核对的文档计数
- 幻觉日志：表里 159 行（H-001 到 H-159 连续、无重复、按序）；五类 21+22+57+53+6 = 159，和表头「第 36 轮五条」一致（基线 148 + 第 35 轮 6 + 第 36 轮 5 = 159）。
- 候选问题（待定级）：
  - PLAN.md §5「已知缺陷清单」那一行末尾「后两条未修」和同一行前半「第 36 轮修掉 K-067、K-068」自相矛盾（K-067、K-068 已在 KNOWN-ISSUES 的「已经修掉的」里）。
  - ACCEPTANCE.md「复跑人」那段新写的句子里有「。；」连用（「不是验收方的结论。；不在验收清单上的三个判据」）。
  - 「结果文件 6.0 到 18.0 秒落盘、中位数 12.3 秒（前 6 个 10.3 秒、后 6 个 11.2 秒）」：soak.out 第 55 行的原话是「正常单元耗时中位数 12.3 秒（前 6 个 10.3 秒，后 6 个 11.2 秒）」——12.3 是 soak.mjs 里 normal 单元 totalMs 的中位数（soak.mjs:368-385），不是「结果文件落盘时间」的中位数；17 个 normal 单元 fileMs 的中位数是 8.0 秒（待用 soak.json 复算）。五个文档都把两个量写成了一个。

### soak 判据对照 DS-Bot 0.4.7 源码（/tmp/bot-demo-047/…/ds-bot/src/host/）
- parts.js:5894 PREVIEWABLE = bot/user/answer/post/view；5897 isBotReplyItem = kind 'bot' 或已结清的 'view'；5921 applyTail（来一条可预览的条目就更新 lastAt/preview，是回话才更新 lastBotAt，其余沿用 prev）；5932 fillTail（异步翻记录；空会话落到 {lastAt:0, preview:''}；失败时 5983 把 null 删掉、下次重读）；5986 chatTail 第一次读到的是 undefined；5990 session/event 监听：带轮次号的事件一到就把 latestTurn 抬上去（轮次号在 turn/start 就前进——作者说法成立）。
- channel.js:395 botTailOf：tail 没加载出来时 lastAt/preview/lastBotAt 整个不在（tailReady 看 lastAt 成立）；latestTurn 还会取 rt.latestTurnOf（turns.js:300，本进程里见过的最大 turn/start）——所以「有轮次号」不等于「会话尾加载出来了」，第一版用轮次号当标志确实错；空会话 latestTurn 不在 → turnOf 回 0，成立。
- channel.js:860-886 state 接口：since=0 时每次现算 view()，会话尾是新鲜的。
- 「bot」条目只来自 assistant/message（5532-5549）；报错卡是界面按 turn/failed 的代码渲染的（client.js i18n TRANSPORT: "Could not reach the model service"），不是会话条目 → soak-wait.mjs:64 注释「正常回话、报错卡都走这一种（replied = true）」在源码里找不到依据（不确定，没起引擎验证）；暖场结论不受影响（都要 replied=true 才算过）。
- 残余（都不造成假通过）：暖场前 waitQuiet 的返回值没接（soak.mjs:339），120 秒没空下来照发；waitReplied 的 replied 只说明「有新回话条目」、/PONG/ 仍是对末条做的匹配；单元收尾 waitTails 超时会记两条 FAIL（fail() 一次 + rec.ok=false 一次，soak.mjs:299-311）。

### 22:44 变异检查的结果（检出 68b26811，每项改、跑、按字节还原并核 sha256；跑完 git status 干净）
- 入库的 patches/mutate.py 我在自己的检出上对着最终头重跑了一遍：24 项，变红 24，存活 0；输出在 /tmp/r36-review/mutation-author-rerun.txt（表头：检出 68b26811，未提交路径 0 条 → 0 条）。和 mutation-e-final.txt 一致 →「24 项全红」可信。
  - 记录本身的弱点：入库的五份 mutation-*.txt 都是在没提交的工作区上跑的（表头自己写了「未提交的路径 12 / 2 / 4 条」），所以记录对不上一个确切的提交；我这次在干净的 68b26811 上重跑补上了这一环。
  - m22 README:29 写「头两遍…20 项里 2 项存活（mutation-a-first.txt）」，记录表头是「22 项，变红 20，存活 2」（20 是变红的数，不是总数）。
- 我自己写了 45 项（/tmp/r36-review/mut.py，结果 /tmp/r36-review/mutations-mine.txt）：变红 35，存活 10。
  - 存活的 10 项：
    - S7 waitIdle 的 calm>=2 改成 >=1（没有针对 waitIdle 的行为测试）
    - S15 soak.mjs 单元里把 waitTails 挪到记起点（w0/c0）之后——静态测试只数 waitTails 出现两次，没钉「先等会话尾、再记起点」的顺序（K-067 的单元那一处竞态没有测试守住）
    - T2 settleTitle 第一读不 await（循环里的读有 await；没时间时 seen 会是「[object Promise]」，title 仍是空、仍记 bad）
    - T6 mp-hands 给 settleTitle 整个 ms 而不是剩余时间
    - T7 mp-hands 没等到标题时不记 why（titleSeen 有测试钉着）
    - T14 mp_evidence 交活那行不限定在首行
    - E3 engine_pids 去掉进程名那一道筛（诱饵 decoy 是「名字像、命令行不像」，被 pgrep 的模式挡掉了；「命令行像、名字不像」没有诱饵）
    - E4 engine_pids 正则不转义点；E5 多认一个名字 grep
    - E7 demo-run 取库之后另留一份带引号的只认 node 的 engine_pids（静态测试钉的是不带引号的串 "= node ]"）
- KNOWN-ISSUES：67 条（K-001 到 K-068，缺 K-045，基线也缺）；三张表 17 + 19 + 31 = 67 行；列数 5 / 3 / 3。第一节 K-048 那行在 5 列表里占了 7 格——基线 f6c84a93 第 21 行就是这样，不是这次新错的。

### 22:55 文档与证据核对（续）
- 第 4 项：ACCEPTANCE 的 pytest 行（356；逐文件 16 个数）和 --collect-only 一致；「第 35 轮是 335 条」和 m21/rerun/pytest-branch.txt（335 passed）一致。KNOWN-ISSUES 67 条 ✓。
- 文档一致性测试我单独跑了三个（都不在禁单上，只读文档）：product_docs_tables_test 11 passed、newcomer_docs_test 16 passed、evidence_checksums_test 5 passed。
- **「中位数 12.3 秒」张冠李戴（必改候选）**：soak.mjs:305 rec.totalMs = Date.now() - t0（单元耗时）；:368 normal = ok 且 normal 的 totalMs；:369 med = arr[Math.floor(arr.length/2)]（不排序）；:385 原话「正常单元耗时中位数 12.3 秒（前 6 个 10.3 秒，后 6 个 11.2 秒）」。用 rerun-2/soak-out/soak.json 复算：17 个 normal 单元 fileMs（结果文件落盘）= 6000…18013，中位数 8003（8.0 秒）；totalMs 按时间顺序第 9 个 = 12297（脚本印的 12.3 秒），排序后真中位数 14280，范围 8200–28352；前 6 个真中位数 10788、后 6 个 13283.5。文档新写的「正常单元的结果文件 6.0 到 18.0 秒落盘、中位数 12.3 秒（前 6 个 10.3 秒、后 6 个 11.2 秒）」把 fileMs 的范围和 totalMs 的「中间那个」拼成了一句——出现在 m22 README:3、:38，ACCEPTANCE.md:57，KNOWN-ISSUES.md:86（K-067），PLAN.md:106，RELEASE-NOTES.md:6，m3-soak-20 README:113，work/LOG.md:2840（共 8 处）。med() 不排序是基线就有的（base soak.mjs:404 同样印法），不是这次引入的。
- m22 README:29「20 项里 2 项存活（mutation-a-first.txt）」↔ 记录表头「22 项，变红 20，存活 2」。README:64 的文件表只列了 patches/ 里 5 个脚本，实际 12 个（archive.py、docs1-const.py、docs1–4.py、readings.py 没列；archive.py 在 README:49 被提到）。
- m22 README:40「起跑和结束时 Xvfb、应用都是 0」：driver.out 三行只有 Xvfb 和负载的读数，没有「应用」数（结束时 engines=0 见 soak.out:68、demo.out 的退干净行；起跑时只有前提检查通过这一间接证据）。
- **新错：三个证据页的第 36 轮补记里反引号占位符「¤」没换回去**（m22/patches/docs2.py 的 patch() 第 8–16 行写了 ¤…¤ 却没有 .replace('¤', '`')）：m1-main-path-2026-12-09/README.md:99、101、103；m3-soak-20-2026-12-08/README.md:109–113（三行）；m21-independent-rerun-2026-12-10/README.md:47、51。页面上会直接显示「¤mp-title.mjs¤」。幻觉日志 H-141 里那个 ¤ 是正文用词（基线就有），不算。
- PLAN.md:69「…第 36 轮修掉 K-067、K-068（仍是 67 条）：新增 K-063…K-068（…），后两条未修，随每轮更新」——同一格里自相矛盾；同一格把 K-067 写成「暖场的时限」也是第 35 轮的旧说法。PLAN.md:105 是第 35 轮的历史记录（「K-067、K-068，都未修」），下一行 :106 记了第 36 轮修掉，读起来是按轮次排的，不算错。
- m21 的数都对上了（验收子代理那一遍）：演示 198.1/127.2/150.8、RESULT: FAIL (2)、EXIT 1、3 行带 [1] 的 FAIL（demo/run.txt:24-26、96；meta.txt）；20 单元 20 个通过、引擎启动 4 次、轮转 3 次、崩溃后 57.0 和 51.0 秒（soak/run.txt:42、46、54）；卸载还原 17 行 OK、0 行 FAIL、清单 12 个文件（restore/run.txt）；作者第一次重跑 ABORTED、rc=4（rerun-1-failed/demo.txt:7-8）；第二次 FAIL (15)、rc=1、第 1 遍 177.0 秒、第 2、3 遍各「7 条不过」、会话证据脚本退出码 5（rerun/demo.txt:59、69、94、107-108）；run1 现场四张截图（demo/run1/shots/01–04）。
- ACCEPTANCE.md:7「…不是验收方的结论。；不在验收清单上的三个判据…」「。；」连用，句末「修判据之后的重跑是作者做的」没有句号。

### 23:00 不该进公开仓的东西（第 5 项）、m21 现场核对
- 对 base..head 新增的 6279 行做了模式扫描（sk-、ghp_、github_pat_、xox、AKIA、PRIVATE KEY、JWT、Bearer、hf_、AIza、glpat_、npm_）：0 命中；`KEY=值` 形式（LITELLM_(API_)?KEY 后面跟字面值）、token=、Authorization、x-api-key：0 命中；邮箱 0；非回环 IP 0；配对码 0。长串只剩 sha256、会话 id（session-<uuid>）、路径和测试名。
- 验收子代理把 key 显示在工具输出里那一次（H-153）：库里只有「发生了什么」的文字（幻觉日志:169 之后的 H-153 行、m21 README:14、verdict.md:293、notes 的 19:08 那条），没有值；按值对查我做不了（不许读 app/ui/.env），这一条只能靠模式扫描和「environ 里那种 KEY=值 的行一个都没有」来间接确认。
- 新增的二进制只有 7 张 PNG（都在 m21：demo/run1/shots 4 张、rerun/run2/shots 3 张）。我逐张打开看了：Chief 开场页、建成员的设置面板、建群后的空群、结果页——没有 key、没有个人信息（设置面板里只有 Team workspace 和职责「记录验收结果」）。
- 入库的脚本只写 key 的取法（rerun2.sh:6 从 app/ui/.env 读进环境变量），没有值。K-055 那一类「脚本里写着 key 文件路径」的行这次没有新增带值的。
- m21 现场：verdict 的截图 demo/run1/shots/04-result.png 里群聊停在 Recorder-A「已完成：文件 classroom-A.txt…」那条，Chief 后面没有出声——和 DS-Bot 源码（bot 触发的轮次里的 [PASS] 不显示）对得上；rerun/run2/shots/04-result.png（作者重跑第 2 遍）里 Chief 的收尾带文件名。
- **验收子代理在 AC-5 下面的三条疑点没有处置记录**（m21 README:28-36 的处置表只收了 7 条，没有这三条；KNOWN-ISSUES、m3-soak-20 README 里也搜不到）：①「中断真的打断了活」不是通过条件（soak.mjs:272「150 秒没等到 worker 开新一轮，照样中断」只打日志）；②正常退出和崩溃的返回值没人看（soak.mjs:97 找不到引擎子进程时用 log 不用 fail、返回 false 没人接）；③「收引擎」那行的 engines=0 数的是启动器 engine-host.mjs 不是引擎（soak-20.sh:56，K-063 之后已经有 engine_pids 可用）。这一遍和修后那一遍的三次中断都落在 worker 开工后 4.6/8.2/8.6 秒（soak.out:32、41、45），结论不受影响；但既没修也没登记。

---

审完收尾（23:30）：检出 /tmp/bot-wt/r36-review 已删除（git worktree remove --force，退出码 0；目录已不存在，worktree list 里已没有它）。结论以上文正文为准：不通过，必改 2 条，不阻塞 12 条。
