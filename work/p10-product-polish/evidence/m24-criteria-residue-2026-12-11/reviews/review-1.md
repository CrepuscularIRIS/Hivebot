# PR #68（p10-r37-criteria-residue）只读审查记录

- 审查对象：分支 p10-r37-criteria-residue，头提交 6a1b916f，基线 main a16da02c
- 检出：/tmp/bot-wt/r37-review（detached，只读用；变异检查后按字节还原）
- 约束：不改任何东西、不启动 DS-Bot、不读 app/ui/.env、不碰 r37d/r37m/r37n/r37p/r37q

## 进度日志（每步追加）

### 0. 建检出（2026-12-11 04:04 EST）
- `git fetch origin` 退出码 0；origin/main=a16da02c、origin/p10-r37-criteria-residue=6a1b916f。
- `git worktree add --detach /tmp/bot-wt/r37-review 6a1b916f` 退出码 0，检出后 `git status --porcelain` 为空。
- 5 个提交：9a737779、d24b0f4b、5127bdde、61844b06、6a1b916f。改动 240 个文件（46 张 png 在 m24 里，其余 194 个：4 份文档 + scripts/lib/page-wait.sh（新）+ 8 个测试文件 + work/LOG.md、PLAN.md + 5 份判据脚本 + 3 份 SHA256SUMS + m24 证据目录）。

### 1. 读了什么（到这一步为止）
- m24/README.md 全文（132 行）。
- scripts/lib/page-wait.sh 全文（47 行）；gui-footprint-check.sh 全文（130 行）和 diff；soak-wait.mjs 全文（93 行）、soak.mjs 1–402 行、soak-20.sh 全文（71 行）、main-path-walk.sh 1–176 行 和 diff；scripts/lib/engine-pids.sh。
- DS-Bot 0.4.7 的界面包（/tmp/bot-demo-047/squashfs-root/resources/app/ui/dist/assets/）：engine-settings-9ZRuXYrp.js 里的预设卡片（默认那张是 span「New task default」，其余是 button「Set as new task default」，坏了的那张是「Failed to load」）；settings-CgaCI17c.js 里的设置窗（关窗钮是 aria-label="Close settings" 的图标钮；左栏项是 button > 图标 + span.bt-settings-label，Team 那项 innerText 是「Team\n2」）；index-CKMo4uNS.js 里的左下角账号菜单（button[role=menuitem] > 图标 + span.bt-menu-label）。
- m24/probe/nav-dump.txt（76 条）、probe/gui-footprint-on-5127bdde-debug-run.txt。

### 1a. 初步看到（待验证的也算）
- page_wait_text：needle 为空串时 `**` 恒匹配（空过）；调用方目前都写死非空的字，算潜在不算现实。
- page_wait_eval：到上限且探针一直是 rc=0、输出为空 → 返回 1；gui-footprint-check.sh 第 108、112 行先判 `XYRC != 0` → 打「页面出错：」加一段空的 stderr——超时被说成「页面出错」（和 page-wait.sh 第 28 行注释「判据据此说找不到」不一致）。仍然判不过，不是空过。
- close_settings：表达式是「没有可见的 Close settings 钮 → 'closed'」；真界面 0.4.7 的关窗钮 aria-label 就是 Close settings（已对过包），所以成立；若换版本标签变了，这条等待会立刻返回（等于不等）——没有「等不到」的保护，但 R2 自己读内容，不会空过。
- open_settings 第一段：菜单 3 秒内没出就再点一次（开关切换）。m24/probe/nav-dump.txt 那一遍里点了 (30,827) 之后 2 秒菜单项还没出现（前 53 条里没有 Settings）——3 秒的上限不宽裕；菜单超过约 3.2 秒才出的话 8 轮点击一开一关，永远等不到（随后 R1 会判 FAIL，不是空过）。
### 2. 跑测试（隔离 HOME=/tmp/r37-review/home、TMPDIR、DBus 指向不存在的路径；检出 6a1b916f）
- page_wait_test 16 passed（11.95s）；verdict_library_test 26 passed（21.73s）；soak_wait_test 22 passed；mp_group_title_test 7 passed；main_path_evidence_test 22 passed；verdict_rerun_findings_test 5 passed；engine_pids_test 3 passed + 4 subtests；xvfb_reap_test 41 passed（124.66s）；`bash scripts/tests/model_check_test.sh` pass=15 fail=0（rc=0）。和 README「测试」一节的逐文件条数一致。
- 没跑：全量 pytest、wait_window_test.py（按要求）。
- 基线跑完 `git status --porcelain` 为空（pytest 写的 __pycache__ 被 .gitignore 挡住；仓库里跟踪着 .claude/hooks/__pycache__/ 下三个 .pyc，不去碰）。

### 3. 我自己的变异检查（27 项有效的；脚本 /tmp/r37-review/mutate.py，结果 /tmp/r37-review/mutations/results.json，每项的 pytest 输出在同目录 <编号>.out；每项改之前核对文件和 HEAD 逐字节相同，跑完 git checkout 还原并再核对 sha256）
变红 22 项：
- page-wait.sh：A1 不等那一段文字（4 条红）；A2 到上限没等到也返回 0（2 条红）；A4 page_wait_eval 到上限返回 0（1 条红）；A5 不记探针退出码（1 条红）。
- gui-footprint-check.sh：B1 R1 卡片 0 张也算过；B2 卡片数前加 9；B3 等左栏 Team 不取第一行（带角标的那一组抓到）；B4 R2 去等页面上本来就有的字；B5 R1 去等左栏的「Agent presets」；B6 关设置窗的可见性判断永远为假；B7 不等下拉选项就说画好了——各 1 条红。
- soak-wait.mjs：C1 median 不排序；C2 偶数个不取平均；C3 空数组不回 0——各 1 条红（同一条行为测试）。
- soak.mjs：D1 没等到开工只打日志照样中断；D2 没做成也往下走；D3 收尾会话尾没出来也算过（1 条红）；D6 暖场前等空闲的结果不接；D7 前后两半不取真中位数；D8 tailsAtEnd 写死 true（2 条红）。
- main-path-walk.sh：E1 收尾又不看起没起过应用（2 条红：行为测试那一条走了 30.1 秒被 `took < 10` 抓到，写法那一条找不到守卫）；E2 默认群名加回来（1 条红）。
存活 5 项（又把 scripts/tests 里别的文件搜了一遍，没有别的锚点能抓到）：
- A3 page_wait_eval 把 `[ "$rc" = 0 ] && [ -n "$out" ]` 改成只看 `[ -n "$out" ]`：16 条全绿。page-wait.sh 第 29 行注释「探针出错的那一次不算有」在「出错但 stdout 有东西」时没有被钉住。现实里 ui-probe.mjs 出错时 stdout 是空的（异常走 stderr、退出码 1；超时退出码 3），所以行为等价——是测试缺口，不是判据漏洞。
- B8 等左栏到上限时那一行「注意：15 秒内设置窗的左栏（Team 那一项）还没有出现（下面照常判）」整行去掉：16 条全绿。等不到时的唯一一行痕迹没有测试守。
- C4 median 去掉 `Number.isFinite` 过滤：22 条全绿（喂的数都是有限的）。
- D4 soak.mjs 第 278 行 `if (!(await startEngine(...))) throw new Error('ENGINE_DOWN')` 改成不等结果：22 条全绿（这一行是基线就有的，不是这一轮写的；重启没起来时后面 state() 读不到、单元照样判不过，不会空过）。
- E3 把 `APP_UP=1` 从启动那一行的下一行挪到 `hands ready 60000` 之后：33 条全绿。现有写法（第 92–93 行）窗口只有一条命令，实际风险很小；但「APP_UP=1 紧跟在启动那一行后面」这件事没有测试钉着。
- 作废 1 项：E1 的第一版替换留了一个多余的 fi（bash 语法错，4 条测试因为语法错变红），不算数，已换成整块替换重跑（见上）。

## 4. 文档里还说「未修 / 下一轮」的地方（git grep 6a1b916f，m24 之外）
都是第 36 轮当时的话，这一轮没有补一句「第 37 轮已修」：
- evidence/m3-soak-20-2026-12-08/README.md:115「…med() 不排序（K-069）；这个判据还有三处没把住（K-070）、两处没改干净（K-072）。都留到下一轮处理。」
- evidence/m1-main-path-2026-12-09/README.md:105「…三处没钉住（…；K-071）。留到下一轮处理。」
- evidence/m21-independent-rerun-2026-12-10/README.md:37「没修，记成 K-070，下一轮处理」
- evidence/m22-criteria-race-fix-2026-12-10/README.md:61「记成 K-071，下一轮补」
- evidence/m23-post-merge-regression-2026-12-11/README.md:41「没有修（记成 K-073）：修法是和 K-068 一样——等到页面里出现「Installed plugins」再读（设上限），读不到再判不过。」——这句写的修法也和实际修的不一样（实际等的是「record-keeping plugin」这一行；测试还钉住不许等「Installed plugins」）。
- RELEASE-NOTES.md:25、27 和 work/LOG.md:2854、2867 是第 36 轮那一节的历史记录，上面已有第 37 轮的新节，不算错。
- work/HANDOFF.md 没有提到 K-069 到 K-075（见下面第 6 节的核对）。

## 5. 截图（46 张清点过：accept/shots/foot 3、rerun-07-1..3 各 3、crash 4、fi 3、idle 3；rerun2/demo/shots 12；rerun3/demo/shots 12；都是 1319x859 或 1320x860）
亲眼打开 13 张（用 read_image）：
- accept/shots/foot/01-agent-presets.png：设置窗 Agent presets 页，4 张内置卡片，Standard mode 带「New task default」，另 3 张是「Set as new task default」，没有 SuperAgent 卡片，自定义区空；左栏 Team 带角标 2。和 R1 读数（setDefaultCards 3、hasSuperagent false）一致。
- accept/shots/foot/02-plugins.png 和 accept/rerun-07-3/shots/foot/02-plugins.png：Plugins 页，「Installed plugins」下只有 SuperAgent「Hivebot's record-keeping plugin for your Bot tea…」开关开着，没有旧插件；和 R2 读数一致。
- accept/shots/foot/03-bot-preset-dropdown.png：TEAM_TOOLS 的设置页，Agent preset 下拉展开，选项是 DS Bot default (Standard)、Standard mode、PTC mode、Minimal mode、Creator mode，没有自定义预设；和 R3 读数一致。
- accept/shots/fi/01-gateway-down.png、fi/03-wrong-key.png：Chief 对话页，「Retried (5/5) after 9s」「Could not reach the model service.」；wrong-key 那张是「LiteLLM (local) refused this request (400). No connected db.」。画面上没有显示输进去的 key。
- accept/shots/crash/02-engine-stopped.png：黑窗口中间一块白（引擎停了）；crash/03-paused-delegation.png：「#W2 Paused delegation from Chief to TEAM_TOOLS」，Cancel / View chat / Continue。
- accept/shots/idle/03-chief-page.png（Chief 给五条建议、派 40 秒的活）、idle/04-idle-after.png（TEAM_TOOLS 页一串「Message from Chief / a Bot」）。
- rerun2/demo/shots/result-2.png：群「You, Chief, Recorder-A」，Recorder-A 建了 classroom-A.txt、内容只有一行 HIVEBOT-A-OK，Chief 复核；画面里的路径是 /tmp/bot-r37-demo/.run-2/home/DS Bot/classroom-A.txt。rerun2/demo/shots/after-uninstall-1.png：左栏没有「SuperAgent 记账」了。rerun2/demo/shots/new-bot-1.png：Recorder-A 的 Bot 设置页。
这 13 张里没有 key、token、配对码、邮箱、姓名；设置窗那几张的背景是模糊的；出现的唯一路径是演示用的临时目录。其余 33 张没有看。


## 6. 证据对说法（逐个到入库文件里找；都在 work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/ 下）
全部找得到、对得上；没有「入库副本里读不到」的数。
- 20 单元（被测 9a737779，rerun2/）：driver.out 起跑 01:19:13 负载 7.17、soak 跑完 01:32:15 负载 8.05。soak.out 汇总：20 个单元里 20 个通过；引擎启动 4 次；轮转 3 次；总耗时 634.0 秒；暖场 6.0 秒回 PONG；正常单元耗时中位数 11.3 秒（前 6 个 14.8，后 6 个 8.3）；launcher=2098729 alive=no state.lock=已清 engines=0；SOAK RESULT: PASS。用 rerun2/soak-out/soak.json 复算：正常单元 17 个，fileMs 最小 5.002、最大 34.019、中位 7.006（5.0 到 34.0 秒、7.0）；totalMs 6.219、40.314、中位 11.281（6.2 到 40.3、11.3）；前一半 14.801、后一半 8.337；中断单元 11（graceful-stop）busyMs 3049、fileMs 50628；15（crash）busyMs 9706、fileMs 59044；16（crash）busyMs 7182、fileMs 65062（3.0、9.7、7.2 秒；50.6、59.0、65.1 秒）；tailsAtEnd 全 true。
- 演示 rerun2（9a737779）：156.9、151.1、176.6 秒，主路径 57.82、81.40、92.94 秒，从开始到结束 498.9 秒，clone 1.921 秒，RESULT: PASS × 3。rerun3（61844b06，03:44:30–03:52:52）：199.8、157.0、128.1 秒，主路径 111.7、84.77、61.05 秒，499.1 秒，clone 1.879 秒，负载 6.59 → 6.92。
- 入库清单（5127bdde，accept/summary.txt、run.out、driver.out）：repo 5127bdde、dirty 0；14 步一致 0 步不一致；用时 207、108、18、12、64、30、162、104、72、94、1、111、151、236 秒；01 pytest「385 passed, 4 subtests passed in 206.74s (0:03:26)」；07 PASS 72 秒（02:45:44–02:46:56，两行「注意：15 秒内设置窗的左栏（Team 那一项）还没有出现」，setDefaultCards 3）；11「W1a git clone 成功（63.47 秒）」T+146.4、RESULT: PASS … repo a16da02；12「git clone（https://github.com/CrepuscularIRIS/Hivebot…）」「clone 好了（63.73 秒；提交 a16da02）」T+235.3、repo a16da02、主路径 78.04 秒；结束时 app=0 engines=0 Xvfb :96=0；rc=0；02:33:56–02:56:49；负载 7.16 → 7.57。
- 第 07 步重跑（61844b06）：rerun-07.driver 03:09:20–03:11:21，三遍 rc=0、notes 0、OK lines 3，03:10:01、03:10:41、03:11:21（41、40、40 秒），各 3 张截图。
- 文档里的数：docs/product/ACCEPTANCE.md 第 57 行（20 单元那一行）、第 92 行（演示）、第 93 行（界面核对，72 秒、重跑 3 遍）、第 103 行（pytest 行：总数 385，列出的 18 个文件的条数和 `pytest --collect-only` 的 385 条 / 23 个文件逐个一致）、第 106 行（清单，14 步）；docs/product/KNOWN-ISSUES.md 第 89–94 行 K-069 到 K-074（11.3 秒、6.2 到 40.3、14.8 和 8.3；3.0、9.7、7.2；45 + 24 + 40 项变异；第 35 行→ K-075 的 a16da02c）和第 28 行 K-075；docs-public/RELEASE-NOTES.md 第 1–15 行最上一节（上面所有数 + 61844b06 上「385 passed, 4 subtests passed in 207.51s (0:03:27)」+ H-164 到 H-173 共 173 条）；m24/README.md 第 42、46–49 行（109 项、四批）。都对上。
- 入库的全量输出：mutations/on-61844b06-pytest-d.txt 就是「385 passed, 4 subtests passed in 207.51s (0:03:27)」。6a1b916f 上的全量输出（385 passed, 4 subtests passed in 206.59s）没有入库——作者说下一个提交放进 m24/mutations/，不算错。
- SHA256SUMS：m24（216 条）、m1-main-path-2026-12-09（15 条）、m2-ui-footprint-2026-12-08（26 条）、m3-soak-20-2026-12-08（17 条）`sha256sum -c` 全部通过，m24 里没有不在清单上的文件。
- tdd/：red-1 到 red-7 的最后一行分别是 4 failed / 5 failed / 1 failed / 6 failed / 5 failed / 6 failed / 1 failed；green-1-first-batch.txt 其实是「2 failed, 61 passed, 3 subtests passed in 14.41s」（见下面不阻塞第 7 条）；green-2-first-batch.txt「62 passed, 4 subtests passed in 13.72s」；green-page-wait-and-guards.txt「38 passed in 14.64s」。

## 7. 作者入库的变异记录可不可信
- 16 个文件（mutations/on-<提交>-mut-*.txt），共 259 行 KILLED、1 行 SKIPPED（on-d24b0f4b-mut-r37-b.txt 的 R15：「old 出现 2 次」，锚点过期；同一项在 9a737779、5127bdde、61844b06 的记录里都是 KILLED）。每一条 KILLED 都带着真失败：r37 格式的每行是「N 秒 1 failed, M passed」（pytest -x），mine / reviewer 格式的每行有一个变红的测试名。没有「改了但测试没变红」却被记成 KILLED 的。
- 我在自己的检出（6a1b916f）上把 5 个脚本原样重跑了一遍（后台任务，输出在 /tmp/r37-review/author-mut/）：mutate-r37 18 KILLED、mutate-r37b 9、mutate-r37c 13、mutate-reviewer-r37 45、mutate-mine-r37 24，合计 109，存活 0、跳过 0，每条都带变红的测试名；跑完 `git status --porcelain` 为空。和入库记录一致（入库记录是分别在 9a737779 / d24b0f4b / 5127bdde / 61844b06 上跑的，同一批的用时各不相同，是真各自跑的）。
- 脚本本身（patches/mutate-r37.py 等）：old 必须正好出现 1 次；改、跑、按字节还原并 assert sha256；rc 非 0 就记 KILLED——任何非 0 都算，收集错、超时也算。入库记录里没有这种情况（每行都有失败测试名）。
- 两个小问题：入库的 mutate-r37.py 是锚点刷新到 5127bdde 之后的版本（文件头 WAIT_R1、WAIT_R2 两个常量还是第一版「Agent presets」「Installed plugins」的旧锚点，已经没人用），在 9a737779 上不能原样复现第一批；R06、R09 两个编号空着，哪里都没说明。
- 计数：不同的变异 109 项 = 45 + 24 + 18 + 9 + 13（README:42、RELEASE-NOTES、work/LOG.md:2876 都这么写）；PLAN.md:107 写「变异 242 项全红（按被测提交分四批）」，是四个提交上的主数相加（87 + 9 + 106 + 40），没算 d24b0f4b 上第一批重跑的 17 项；入库的 KILLED 行其实有 259 行。三个数三个口径，PLAN 那句容易被读成「242 项不同的变异」。

## 8. 不该进公开仓的东西（对这个 PR 新增的行做模式扫描：a16da02c..6a1b916f，不含 png 和 SHA256SUMS）
- 没有：邮箱、带 token/key 的地址、Bearer/Basic 头、sk- 开头的串、非 127.0.0.1 的 IP、`key = 字面量` 这样的赋值。32 位以上的纯十六进制串只有 5 个：dsh-superagent 插件源码的摘要 2288e30a…（基线 m15 的输出里就有）和四个提交号。ws://127.0.0.1:9336/devtools/browser/<uuid> 是丢弃不用的 Xvfb 那一遍的调试口，只有本机回环地址。
- 个人路径（只带用户名，和基线里 1065 个文件同一类）：/home/lingxufeng/bot（patches/accept-run.sh:6、demo-d.sh:6、probe-nav.sh:10、mk24.py:11）、/home/lingxufeng/miniconda3（某份入库测试输出里的调用栈 3 行）、/tmp/pytest-of-lingxufeng（10 处）。
- 提到网关 key 的地方（DSH_LITELLM_API_KEY、LITELLM_MASTER_KEY 共 42 行）都是变量名、用法行「DSH_LITELLM_API_KEY=…」或「不打印」的说明；三个跑批脚本和 mk24.py 是在运行时从 app/ui/.env 读 key（我没有读那个文件），入库的文本里没有 key 的值。mk24.py 入库时还按值查过一遍。
- 截图：见第 5 节，看了 13 张，没有 key、token、配对码、邮箱、姓名。

## 9. 幻觉日志 H-164 到 H-173、补丁脚本
- docs/product/AI-HALLUCINATION-LOG.md：173 条（H-01 到 H-173 不缺号），五类合计 事实记错 24 + 结论下早了 23 + 判据写错 60 + 工具误用 59 + 误操作 7 = 173，和第 1 节的表一致；版本行「第 37 轮十条」对。H-141（第 169 行）、H-162（第 190 行）都是 9 个竖线 = 表头 8 列，H-168 说弄坏过又改好，现在是对的。
- 有入库证据对得上的：H-165（第一版等左栏就有的「Agent presets」：入库的 mutate-r37.py 里还留着那个旧锚点常量）、H-172（Team 带角标：probe/nav-dump.txt 里是「Team\n2」，probe/gui-footprint-on-5127bdde-debug-run.txt 里两行注意）、H-169（git ls-tree 6a1b916f 里 .claude/hooks/__pycache__/ 下三个 .pyc 还在，这个 PR 的 diff 没有动 .pyc）、H-170（= K-074，基线 wait_gone 看的是全机器的引擎，80 × 0.5 = 40 秒）、H-173（= K-075）、H-167（on-9a737779-pytest-a.txt 里 3 条红，和「提交之前没跑全量」相符）。
- 对不上的一处：H-164（第 192 行）说「主工作区没变，没有留下东西」，实际 /home/lingxufeng/bot/origin 这个空目录还在（2026-12-11 00:54 建的；空目录 git status 不显示）。不在仓库里，删掉就行，我没有动。
- 没法核的：H-166、H-171 是作者自己会话里的事，仓库里没有可对照的原始记录；H-168 的「收集数 385 变 383」没有留下那一遍的输出。H-167 里「其中 4 条行为测试在实现之前就是绿的」这句读不通（想说的应是「实现之前就是红的」或「测试是后补的」）。
- 顺手看到的基线旧账（不是这个 PR 带来的）：AI-HALLUCINATION-LOG.md:238 的正则 `( |$)` 在反引号里没转义竖线，那一行多出两格；KNOWN-ISSUES.md:21 K-048 的 `status|off|on` 同样。
- 补丁和脚本：7 个 shell 文件 `bash -n`、46 个 .py `ast.parse`、2 个 .mjs `node --check` 都通过；5 个变异脚本复跑通过（第 7 节）。其余 30 多个 fix-*/docs-* 补丁没有逐个核对它们当时改文档的内容。
- work/HANDOFF.md：最后一次改是 2026-11-20（4b922fde），没提到第 35 轮以后的事；这个 PR 没碰它，是原来就过时的。

## 10. K-075（属实）
- work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh:35 写死 `git clone https://github.com/CrepuscularIRIS/Hivebot`，没有开关。
- scripts/demo/demo-run.sh:103 DEMO_CLONE_URL 默认公开仓库；:114 WALK="$CLONE_DIR/work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh"；:211 用 HIVEBOT_REPO="$CLONE_DIR" 跑它——演示里的主路径走查取自 clone 下来的仓库。
- work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh:71–72：第 11 步跑 ac1-walk.sh；第 12 步 `step 12-demo 0 bash scripts/demo/demo-run.sh "$R/demo-run" "$APPIMAGE" 1`，没设 DEMO_CLONE_URL。
- 入库清单第 11、12 步的输出里写的就是 repo a16da02。所以合并前的清单里这两步测的是公开主干，这一轮对走查脚本的改动（K-074）没落到第 12 步；「合并后的回测才落到新代码上」这句话对。


## 11. 修复本身的道理（判断）
- 等待等的东西在 DS-Bot 0.4.7 的真界面上是稳的：预设卡片上的字（engine-settings-9ZRuXYrp.js：默认那张是 span「New task default」，其余是 button「Set as new task default」）；关窗钮的 aria-label「Close settings」（settings-CgaCI17c.js）；左栏「Team」带角标（innerText 是「Team」+换行+数字；gui-footprint-check.sh:65 现在只比第一行，nav-dump 和截图里都是「Team 2」）；账号菜单项是 button[role=menuitem]（index-CKMo4uNS.js）。R2 等的「record-keeping plugin」只出现在 Plugins 页的 SuperAgent 那一行。
- 空过：没有。R1 要 page:true、没有插件的预设卡片、卡片至少 1 张；R2、R3 按读到的内容判；下拉的选项没画出来不说画好了（116 行）。潜在的一处：page_wait_text 的 needle 是空串时恒匹配，现在没有调用方这么用。
- 永远等不到：第一版（等左栏本来就有的「Agent presets」，等于没等，H-165）和第二版（拿整段文字比「Team」，带着角标永远等不到，H-172）都改掉了。还剩一处可能永远等不到：open_settings 等菜单只给 3 秒（57–66 行；probe/nav-dump.txt 那一遍点完 2 秒菜单还没出），菜单慢过约 3 秒就 8 轮点开又关掉，随后 R1 判不过、只留一行「左栏还没有出现」的注意——是假不过，不是空过。
- 15 秒上限到了之后：开设置窗等左栏、关设置窗、R1、R2 这四处是「打一行注意、照常判」；R3 的三处读是算不过。前者合理——判的是读到的内容，等不到只是慢，不会因此变成通过；后者也合理（读不到成员行就没法往下走）。不干净的只有一处：R3 把「等不到」报成「页面出错」（不阻塞第 1 条）。
- soak-wait.mjs 的 median()（26–30 行）：过滤非有限数、排序、奇数取中间、偶数取中间两个的平均、空数组回 0，都对。C1–C4 四项变异只有 C4 存活。
- soak.mjs 的中断单元（270–292 行）：271 行 busyMs 是 waitTurn 的结果（worker 开新一轮时离 w0 的毫秒数，没等到是 -1）；273 行 busyMs 小于 0 → 记一条不过、直接返回（不中断，引擎还在跑，后面的单元照常）。276 行 stopped：graceful-stop 是「launcher 40 秒内自己退出」（否则 SIGKILL 进程组、等 5 秒、回 false）；crash 是「找到了引擎子进程，并且 SIGKILL 之后 launcher 20 秒内退出」，找不到回 false。277 行没做成 → 记一条不过、直接返回，不重启引擎。302 行 tailsAtEnd：重启之后 30 秒内 Chief 和 worker 的会话尾都加载出来；进 rec.ok（309 行）。没有新的空过。
- 暖场前的 waitQuiet（344 行）：返回值小于 0 → 记不过、RESULT: FAIL、exit 2。对。
- soak-20.sh 的 engine_pids（18、58–59 行）：带守卫取库函数（取不到 exit 2）；数的是本机当前用户的所有引擎（scripts/lib/engine-pids.sh），不是这一遍起的；只是读数，不在第 70 行的 PASS 条件里。
- main-path-walk.sh 的 cleanup（43–52 行）和 APP_UP=1（93 行）：启动那一行的下一行就置 1，中间只有一条命令；被拒的那条路（80 行，APP_UP 还是 0）不等、也不报「没退干净」。正常走完时正文 172 行自己再查一遍 wait_gone，没退干净记 bad。「脚本起了应用但 APP_UP 没置 1」只有在 92、93 两行之间被打断才会发生，窗口可以忽略；但「APP_UP=1 紧跟启动那一行」没有测试守（存活变异 E3）。
- 删掉默认群名：读不到新群名就记不过、GROUP 置空，139 行 exit 1，走不到 165 行的会话证据脚本；E2（把默认群名加回来）变红。

## 12. 结论
**通过。** 没有找到必须改完才能合的问题：证据里的数逐个都能在入库文件里找到；K-069 到 K-074 的修法站得住，没有把「等不到」当成通过；8 个测试文件和 model_check_test.sh 全绿；我做的 27 项变异 22 项变红、5 项存活都是测试缺口，作者入库的 109 项变异在我的检出上复跑全红、每条都带真失败的测试名；没发现不该进公开仓的东西。

### 必改（0 条）
无。

### 不阻塞（11 条；都很小，合并前顺手改或下一个提交里改都行）
1. **R3 的「找不到」那一支走不到，等不到被报成「页面出错」。** work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh:109–110、113–114：scripts/lib/page-wait.sh:44–46 在「到上限、输出一直为空、探针没出错」时返回 1，而调用处先判「退出码不是 0」→ 打「R3 FAIL: 读 Team 页时页面出错：」加一段空的 stderr；110 行「设置窗的 Team 页上找不到名字是「…」的成员 Bot——先核对前提…」和 114 行「Bot 详情里找不到 Agent preset 下拉」永远不会出现（基线 a16da02c 这两种情况能打到）。我用一个只输出空串、退出码 0 的假探针试了：rc=1，走的是「页面出错」那一支。结果仍是不过，只是前提不成立时提示错了，和 105 行的注释「页面出错和「找不到」分开判」不符。改法：退出码是 1 且 stderr 为空时走「找不到」。
2. **open_settings 等菜单只给 3 秒，不宽裕。** gui-footprint-check.sh:57–66（61 行 page_wait_eval 3）：m24/probe/nav-dump.txt 那一遍点完 2 秒菜单还没出来；菜单慢过约 3 秒就永远等不到，随后 R1 判不过（假不过）。建议放到 5–10 秒。
3. **soak.mjs 没做成的那一支不重启引擎。** m3-soak-20-2026-12-08/scripts/soak.mjs:277：!stopped 直接返回、不起引擎，后面每个单元都以「30 秒内会话尾没加载出来」判不过，原因写得不对（结果仍是 FAIL）。另外 223 行 rotate() 里 waitQuiet 的返回值还是没人接（基线就有）：这一遍的 soak.out 里就有「轮转第 1 次没成：bot/refused」，靠重试才过。
4. **soak-20.sh 的 engines 个数是全机器口径。** soak-20.sh:58–59 打「（应为 no 已清 0）」，数的是本机当前用户的所有引擎；别的套件同时在跑时这个数会对不上。只是读数、不进 PASS 条件。
5. **5 项变异存活（测试缺口，不是判据错）。** A3 page-wait.sh:40 去掉 rc=0 那一半；B8 gui-footprint-check.sh:65 那行「注意」整行去掉；C4 soak-wait.mjs:27 去掉 Number.isFinite；D4 soak.mjs:278 的 ENGINE_DOWN（基线行）；E3 main-path-walk.sh:93 的 APP_UP=1 挪到 `hands ready 60000` 之后——这一项最值得补一条写法测试（挪了以后「起了应用但没就绪」那条路会不等应用退出）。
6. **五个证据页还说 K-069 到 K-073「留到下一轮 / 没修」，没补第 37 轮已修。** m3-soak-20-2026-12-08/README.md:115、m1-main-path-2026-12-09/README.md:105、m21-independent-rerun-2026-12-10/README.md:37、m22-criteria-race-fix-2026-12-10/README.md:61、m23-post-merge-regression-2026-12-11/README.md:41。m23 那句写的修法（等到「Installed plugins」再读）也和实际修的不一样（等的是「record-keeping plugin」；入库变异 R31「R2 又回去只等标题 Installed plugins」是变红的）。
7. **m24/README.md:29「绿的在 green-*.txt」不准确。** tdd/green-1-first-batch.txt 最后一行是「2 failed, 61 passed, 3 subtests passed in 14.41s」（FAILED soak_wait_test.py::MedianIsSorted::test_the_median_sorts_and_handles_even_and_odd_counts；SUBFAILED engine_pids_test.py … soak-20.sh），green-2-first-batch.txt 才是 62 passed。哪里都没有说 green-1 那一遍有两条红。
8. **变异的数三个口径。** work/p10-product-polish/PLAN.md:107「变异 242 项全红」是四个提交上的主数相加（87+9+106+40），没算 d24b0f4b 上第一批重跑的 17 项；入库的 KILLED 行是 259 行；不同的变异是 109 项（m24/README.md:42、work/LOG.md:2876；RELEASE-NOTES 最上一节只写「那 45 项…现在全红」，没写总数）。建议 PLAN 也写 109 项。
9. **一处标点。** docs/product/ACCEPTANCE.md:106「证据 `m17-xvfb-reap-2026-12-10`」后面少一个句号。
10. **幻觉日志两句。** docs/product/AI-HALLUCINATION-LOG.md:192（H-164）「主工作区没变，没有留下东西」——/home/lingxufeng/bot/origin 这个空目录还在主仓里（不在版本库里；我没有动，删掉即可）；:195（H-167）「其中 4 条行为测试在实现之前就是绿的」读不通。
11. **入库的 patches/mutate-r37.py 不是当时跑第一批的那一版**（锚点刷新过；文件头 WAIT_R1、WAIT_R2 两个常量没人用了），在 9a737779 上不能原样复现；R06、R09 两个编号空着没说明。

### 核过、没问题的
- 做过的：`git fetch origin` 后在 /tmp/bot-wt/r37-review 建了 detached 检出（6a1b916f）；只读；没起 DS-Bot；没读 app/ui/.env；没碰 r37d/r37m/r37n/r37p/r37q、主工作区未提交的改动、/tmp/r37-*、/tmp/bot-r37-*。
- 说法对证据：README、ACCEPTANCE（57、92、93、103、106 行）、RELEASE-NOTES 最上一节、KNOWN-ISSUES K-069 到 K-075 各行里的数（20/20、634.0 秒、5.0 到 34.0 秒、7.0、11.3、14.8 和 8.3、6.2 到 40.3、156.9/151.1/176.6、199.8/157.0/128.1、14 步、72 秒、109 项、385、3.0/9.7/7.2、50.6/59.0/65.1、498.9/499.1 秒、63.47/63.73 秒、207.51s）逐个到入库文件里找到了；四个目录的 SHA256SUMS 全部通过。
- 测试：page_wait_test 16、verdict_library_test 26、soak_wait_test 22、mp_group_title_test 7、main_path_evidence_test 22、verdict_rerun_findings_test 5、engine_pids_test 3（+4 subtests）、xvfb_reap_test 41、model_check_test.sh 15 过 0 不过；collect-only 385 条。
- 变异：自己 27 项（22 红、5 活）；作者的 5 个脚本 109 项复跑全红。
- 文档和计数：KNOWN-ISSUES 74 条、最大 K-075（空 K-045），一表 18 行 5 列、二表 19 行 3 列、三表 37 行 3 列；幻觉日志 173 条、五类合计 173；ACCEPTANCE pytest 行 385 且逐文件条数和 collect-only 一致；PLAN:69 的 74 条。
- K-075 属实（第 10 节）。
- 不该进公开仓的：新增的行里没有凭证、带 token 的地址、邮箱；46 张截图看了 13 张，画面干净、和读数对得上。
- 补丁和脚本语法：7 个 shell、46 个 .py、2 个 .mjs 都能解析。

### 没核的
- 没跑全量 pytest、没跑 wait_window_test.py（按要求）；「6a1b916f 上 385 passed, 4 subtests passed in 206.59s」只有作者的说法，入库的只有 61844b06 那一遍（207.51s）。
- 没重跑 20 单元、演示、入库清单，也没在真界面上走一遍 gui-footprint-check.sh；这些读数只核到入库文件内部一致、校验和对得上、截图和读数相符。
- 46 张截图只看了 13 张（foot 3、rerun-07-3 的 02、fi 的 01 和 03、crash 的 02 和 03、idle 的 03 和 04、rerun2/demo 的 result-2、new-bot-1、after-uninstall-1）。
- m24/patches 里 40 来个补丁只做了语法检查和变异脚本的复跑，没有逐个核对它们当时改文档的内容；H-166、H-168（385 变 383）、H-171 没有可对照的原始记录。
- 只在 DS-Bot 0.4.7 上核了界面锚点；0.4.8、0.4.9 没看。
- K-072 第 ③ 条（DS-Bot 源码里找不到「报错卡也算回话」的依据）没有去 DS-Bot 源码里核。
- 没看 GitHub 上 PR #68 的页面和评审记录，只看了 fetch 下来的提交。
- work/HANDOFF.md 从 2026-11-20 起没更新，不是这个 PR 的事，只顺带记一笔。


## 13. 收尾（2026-12-11 04:45 EST）
- 检出 /tmp/bot-wt/r37-review：删之前核过 HEAD=6a1b916f、`git status --porcelain` 为空；`git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r37-review` 退出码 0，目录已不在，`git worktree list` 里也没有了。
- 主工作区 /home/lingxufeng/bot：仍在 main a16da02c，未提交的改动还是那四项（ M CLAUDE.md、 M work/LOG.md、 M work/p10-product-polish/PLAN.md、?? work/p10-product-polish/classroom/），我没有动。
- 顺带看到的：04:04 建检出时 `git worktree list` 里还有 /tmp/bot-wt/r37m（5127bdde）、r37n（61844b06）、r37p（61844b06）、r37q（6a1b916f），04:45 再看只剩 r37d。我只删了 r37-review，没有碰那四个（也没有跑过 prune）；它们是什么时候、被谁收掉的我不确定。
- 我的临时文件都在 /tmp/r37-review/（review.md、mutate.py、mutations/、author-mut/、tests/、home/、scan*.py、audit*.sh）。

