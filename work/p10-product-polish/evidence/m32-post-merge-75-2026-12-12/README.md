# m32 · PR #75 合并后的回测；第 41 轮第二次复查的结论和任务书

这一页（第 42 轮第一笔）记三样：PR #75 的合并记录（`patches/mk32.py` 用 git 和 gh 的输出生成）；合并之后的回测（作者在合并提交 `f00298eb` 的干净检出上跑的）；第 41 轮第二次复查（review-r41a，在 `df62f178` 上做的）的结论和任务书。回测的数、起止时刻、提交数都从输出文件和 git 里读。`reviews/` 的每个文件记了入库时的 sha256 前 16 位，重出这一页时核对；审查者原件的修改时间记在第 3、4 节（入库的是拷贝，修改时间不是原件的）。「合并前 MERGEABLE、CLEAN」是作者合并前在屏幕上看到的，没有留下输出文件。基座 DS-Bot 0.4.7（第三方开源）、界面主体、Chief、TEAM_TOOLS 是 DS-Bot 的；判据脚本、文档守卫、安装器、SuperAgent 插件、这一页是我们的。

## 1. PR #75 合并

1. **合并提交 `f00298eb`**（提交时刻 07:53:10，gh 记的 mergedAt 也是 07:53:10；父提交 `51523a64`（PR #74 的合并提交）和 `df62f178`（PR #75 的头）；树和 `df62f178` 的相同，`2445a6bc75bd`）。合并前核过：头是 `df62f178`，MERGEABLE、CLEAN。
2. **它并进来的是第 41 轮第一笔**（5 个提交，`9eb7fa4d` 到 `df62f178`）：PR #74 的合并记录和合并后的回测、第 40 轮验收清单留下的 20 张界面截图（m31）、m30 的一处用法行改正，以及两次审查的处置。只动文档和证据：相对 `51523a64`，`scripts/`、`app/` 一个字节没动（`driver.out` 第一行）。
3. git 和 gh 的原样输出在 `merge.txt`。

## 2. 合并后回测（都在 `f00298eb` 的干净检出上；07:54:52 起跑，07:58:35 收）

| 查什么 | 结果 | 文件 |
|---|---|---|
| 全量（`python3 -m pytest -q scripts/tests`） | `470 passed, 11 subtests passed in 218.90s (0:03:38)`；退出码 0 | `pytest.txt` |
| model_check | pass=15 fail=0；退出码 0 | `model-check.txt` |
| 三个文档守卫 | `37 passed in 2.28s`；退出码 0 | `doc-guards.txt` |
| m31 入库的核对脚本 `verify-r41.sh`（八个步骤：a、b、c、d 各先严跑再干跑，然后比五个文档、mk31 重出、还原） | PASS：`五个文档和提交里的逐字节相同`、`这一页和重出来的一样（136 行，50 个文件）`、`检出还原干净` | `verify-r41.out`、`verify.stdout` |
| 七个证据目录的清单（m1、m26 到 m31） | `sha256sum -c` 都是 rc=0 | `sums.txt` |

驱动的输出在 `driver.out`（第一行是「`scripts/ app/ 相对 51523a64 的改动：[]`」，末行是它的退出码）。**起跑时**：合并提交 f00298eb（PR #75；游离检出 /tmp/bot-wt/r41pm，跑之前 git status --porcelain 为空）；2026-12-12 07:54:52；负载 6.76 8.53 11.11。

**合并后那一遍没有重跑的**：入库的验收清单、20 单元、演示。这一笔相对 `51523a64` 只动文档和证据，`scripts/`、`app/` 没动。入库的验收清单在同一个提交上另跑了一遍，见下一节。

## 2b. 入库的验收清单在 `f00298eb` 上重跑一遍（第 42 轮；08:21:51 起跑，08:44:32 收）

驱动：`/tmp/r38-run/accept-run.sh`，在 `f00298eb` 的干净检出上；第 11、12 步 clone 的是公开仓库当时的主干（`ACCEPT_CLONE_URL=https://github.com/CrepuscularIRIS/Hivebot`，就是 `f00298eb`）。结果：`和期望一致的步骤：14；不一致的步骤：0`；`结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0 08:44:32`；accept rc=0。原件：`accept/summary.txt`、`accept/run.out`、`accept/driver.out`，驱动的输出 `accept/accept-driver.out`。上一次整遍跑是第 40 轮在 `9cb10cef` 上（m30）；PR #74、#75 两次合并之后都没有重跑。

| 步骤 | 结果 | 用时 |
|---|---|---|
| 01-pytest | rc=0（期望 0）一致 | 218 秒 |
| 02-fresh-boot | rc=0（期望 0）一致 | 121 秒 |
| 02b-settle | rc=0（期望 0）一致 | 11 秒 |
| 03-startup-timing | rc=0（期望 0）一致 | 11 秒 |
| 04-exit-code-4 | rc=4（期望 4）一致 | 63 秒 |
| 04b-settle | rc=0（期望 0）一致 | 30 秒 |
| 05-crash-recovery | rc=0（期望 0）一致 | 163 秒 |
| 06-idle-look | rc=0（期望 0）一致 | 94 秒 |
| 07-ui-footprint | rc=0（期望 0）一致 | 43 秒 |
| 08-fresh-boot-fi | rc=0（期望 0）一致 | 106 秒 |
| 09-provision-fi | rc=0（期望 0）一致 | 1 秒 |
| 10-fault-injection | rc=0（期望 0）一致 | 103 秒 |
| 11-clean-install-walk | rc=0（期望 0）一致 | 164 秒 |
| 12-demo | rc=0（期望 0）一致 | 228 秒 |

第 1 步（全量）：`470 passed, 11 subtests passed in 217.12s (0:03:37)`。第 11 步（干净安装实走）：走查自计从 clone 到就绪 `T+159.4`；`08:40:41 T+159.4 RESULT: PASS on DS-Bot 0.4.7（repo f00298e；Ubuntu 24.04.5 LTS；运行目录 /tmp/r42-run/accept/ac1-run`。

## 2c. 这一遍留下的 20 张界面截图

都是这一遍各步截的（第 40 轮那 20 张在 m31；图里的时刻是各图自己带的，机器当地时间）。作者逐张亲眼看过，说明写在表里；尺寸：foot 三张 1319×859，其余 1320×860。

| 文件 | 哪一步 | 画的是什么 |
|---|---|---|
| `shots/clean-install/01-first-screen.png` | 第 11 步 11-clean-install-walk（干净安装实走）；`ac1-walk.sh` | 装好第一次打开、还没有模型：左栏只有 Chief（Chief of Staff，角标是问号），没有「SuperAgent 记账」；顶栏 DS Bot、搜索、带 1 的云朵、+、书签；Chief 说「Hi, I'm Chief. I don't have a model yet. How do you want to set one up?」，下面两个按钮「Sign in to DeepSeek」「Open settings to set up a custom model」；输入框「Pick a model and Chief can start.」 |
| `shots/clean-install/02-first-screen-with-key.png` | 第 11 步 11-clean-install-walk（干净安装实走）；`ac1-walk.sh` | 带着 key 启动后的第一屏：左栏多了「SuperAgent 记账」；Chief 说「Hi, I'm Chief. Pick a model for me first. You can change it later in my details.」，下面「LiteLLM (local)」、胶囊「glm-5.3-flash」、「Manage models」；输入框还是「Pick a model and Chief can start.」，Chief 的角标还是问号 |
| `shots/clean-install/03-chief-opening.png` | 第 11 步 11-clean-install-walk（干净安装实走）；`ac1-walk.sh` | 选好模型之后 Chief 的开场（Today 8:40 AM）：「Hi! I'm Chief, your team's Chief of Staff — I'll run your Bot crew, delegate the work, and keep everything on track. Anything that needs a decision or a second pair of eyes, bring it to me. What would you like the team to help with first?」；Chief 的角标是星号；输入框「Message Chief」 |
| `shots/demo/chief-opening-1.png` | 第 12 步 12-demo（演示 1 遍）；`scripts/demo/demo-run.sh` | 演示第一遍的开场，截图时还在流式输出：停在「Hi! I'm Chief, your Chief of Staff. I'll run your Bot team — creating specialists, routing work to them, and reporting back to you. Anything that needs a decision or coordination, bring it to me. What」（Chief 的角标是绿点带省略号，右下角是黑色的停止钮） |
| `shots/demo/new-bot-1.png` | 第 12 步 12-demo（演示 1 遍）；`scripts/demo/demo-run.sh` | 演示里新建的 Recorder-A：左栏「Recorder-A On it…」，中间是它的聊天页（最上面一行是模糊的，看不清字），右边设置窗——Working folder 的 Folder 是「Team workspace」；Privacy 的 Private 关着（「Choose a working folder of its own first.」）；Instructions「What this Bot does」写的是「记录验收结果」；Capabilities「In catalog: the Bot loads this only when it needs it.」下面 verified-work、blast-radius 都是「In catalog」「Off」；Chief 的角标是星号；输入框「Message Recorder-A」，右下角是停止钮 |
| `shots/demo/result-1.png` | 第 12 步 12-demo（演示 1 遍）；`scripts/demo/demo-run.sh` | 演示里拿到结果（群「You, Chief, Recorder-A」）：Chief（8:42 AM）「Hi! I've set up this group with Recorder-A on the team — it's ready to go. What would you like us to work on together here?」；用户（8:43 AM）「Chief 请派 Recorder-A 在团队工作区创建 classroom-A.txt，文件只写一行 HIVEBOT-A-OK。完成后请 Recorder-A 在本群回复文件名。」；Chief「收到！我把任务派给 Recorder-A：在团队工作区创建 classroom-A.txt，只写一行 HIVEBOT-A-OK，完成后由它汇报文件名。」和派活说明（「…创建后读回文件验证内容正确，然后回复文件名（classroom-A.txt）和验证结果。」）、「任务已派给 Recorder-A，等它完成后会直接汇报文件名。」；Recorder-A（8:43 AM）「收到任务，我这就创建 classroom-A.txt 并验证内容。」「文件已创建，现在读回验证内容。」「classroom-A.txt 已创建完成，验证通过：文件只有一行内容 HIVEBOT-A-OK，与要求一致。文件名：classroom-A.txt。」带一张「1 file changed +1 classroom-A.txt」的卡片；Chief（8:44 AM）「任务完成：Recorder-A 已在团队工作区创建 classroom-A.txt，读回验证通过，内容只有一行 HIVEBOT-A-OK。」；左栏「SuperAgent 记账」在，群里那一行写「Chief：任务已完成：Recorder-…」，Recorder-A 有蓝点 |
| `shots/demo/after-uninstall-1.png` | 第 12 步 12-demo（演示 1 遍）；`scripts/demo/demo-run.sh` | 卸载增强包之后：左栏没有「SuperAgent 记账」了（左上只有 DS Bot、搜索、云朵、+、书签）；Chief（角标是星号）、群「You, Chief, Recorder-A」（Chief：任务已完成：Recorder-…）和 Recorder-A（明白了 — 我的职责是记录验…）都还在；Chief 的页上是 8:43 AM 的开场「Hi! I'm Chief, your Chief of Staff. I'll run your Bot team — creating specialists, routing work to them, and reporting back to you. Anything that needs a decision or coordination, bring it to me. What would you like the team to help with first?」 |
| `shots/crash/01-working.png` | 第 5 步 05-crash-recovery（崩溃恢复）；`m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh` | 引擎被停之前（Chief 的页）：8:26 AM「TEAM_TOOLS 已建好，现在把任务委派给它。」「Delegated to TEAM_TOOLS」「已委派给 TEAM_TOOLS（工单 #W1），让它创建 boot-check.txt 并写内容 ok。结果回来我会立刻告诉你。」「Reply from TEAM_TOOLS」下面三张灰点的「Stopped」卡片、中间一行「Picked up its work after a restart」（这个 home 里前几遍留下的）；用户 8:27 AM 问「In one short line: who are you and what do you run for me?」、8:29 AM 说「Delegate this to your existing worker Bot named TEAM_TOOLS … first run the shell command sleep 45, then create a file crash-1797082195.txt containing the word done in the team workspace.」；Chief 8:30 AM「I'm Chief, your Chief-of-Staff Bot — I run your DS Bot team by creating worker Bots like TEAM_TOOLS and routing their tasks.」「Delegated to TEAM_TOOLS as #W2 — it will sleep 45 first, then create crash-1797082195.txt with done. I'll report back when it finishes.」；左栏「SuperAgent 记账」在，TEAM_TOOLS「On it…」 |
| `shots/crash/02-engine-stopped.png` | 第 5 步 05-crash-recovery（崩溃恢复）；`m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh` | 引擎被停之后的整屏提示：中间一张卡「The local engine stopped」「The local engine stopped unexpectedly while running. Try again; if it still fails, copy the details and report it.」，按钮 Try again、Copy details；背后是 Chief 的页，左栏「SuperAgent 记账」在，Chief 的角标是问号 |
| `shots/crash/03-paused-delegation.png` | 第 5 步 05-crash-recovery（崩溃恢复）；`m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh` | 点 Try again、引擎回来之后（Chief 的页）：上面是这一遍的「Stopped」「Picked up its work after a restart」和 8:29、8:30 的派活（#W2）；下面一张卡片「#W2 Paused delegation from Chief to TEAM_TOOLS」「Paused for your decision」「Do this in order: (1) run the shell command 'sleep 45' exactly as-is; (2) after」，按钮 Cancel、View chat、Continue（蓝）；左栏 TEAM_TOOLS 的角标是绿点，Chief 的角标是问号 |
| `shots/crash/04-recovered.png` | 第 5 步 05-crash-recovery（崩溃恢复）；`m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh` | 点 Continue 之后（8:31 AM，Chief 的页）：上面还是这一遍的派活（#W2）；「Reply from TEAM_TOOLS」「TEAM_TOOLS 完成了 #W2：sleep 45 跑完后，已在团队工作区创建 crash-1797082195.txt，内容为 done，并读回验证无误 ✅」；左栏 TEAM_TOOLS 的角标是绿点，Chief 的角标是星号 |
| `shots/fi/01-gateway-down.png` | 第 10 步 10-fault-injection（故障注入）；`scripts/fault-injection.sh` | 网关停了（Chief 的页，这个 home 里用的是中文）：上面「我是 Chief，你的 Bot 团队主管——我负责组建、调度和管理团队里的各个 Bot（比如刚完成 boot-check.txt 任务的 TEAM_TOOLS），替你分派活儿、把关结果。」；用户 8:36 AM 两次「Reply with exactly the word PONG and nothing else. Do not use any tools.」，中间 Chief 答过一次「PONG」；第二次下面「Retried (5/5) after 8s」和红点「Could not reach the model service.」，按钮 Retry、Technical details；左栏「SuperAgent 记账」在 |
| `shots/fi/02-gateway-back-retry.png` | 第 10 步 10-fault-injection（故障注入）；`scripts/fault-injection.sh` | 网关回来、点 Retry 之后：失败的那一轮下面写「Went on after the failed turn」，接着答了 PONG（8:37 AM）；上面 8:36 的 PONG、Retried (5/5) after 8s、红点 Could not reach the model service. 和 Technical details 都还在（不再有 Retry 钮） |
| `shots/fi/03-wrong-key.png` | 第 10 步 10-fault-injection（故障注入）；`scripts/fault-injection.sh` | key 错：8:37 AM 再问一次，下面红点「LiteLLM (local) refused this request (400).」，灰框里是网关的原话「No connected db.」，按钮 Retry、Technical details——看不出是 key 的问题（KNOWN-ISSUES 的 K-030 记着，健康检查 scripts/model-check.sh 会点明）；左栏「SuperAgent 记账」在 |
| `shots/foot/01-agent-presets.png` | 第 7 步 07-ui-footprint（界面核对）；`m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh` | 设置 → Agent presets（1319×859）：Built-in 四张卡——Standard mode（蓝框，「✓ New task default」）、PTC mode、Minimal mode、Creator mode，各带「Set as new task default」（默认那张没有）和「View configuration」；Custom 一栏是「+ Let the agent help me create a preset」；左栏 Engine 下只有 Agent presets；没有插件的预设 |
| `shots/foot/02-plugins.png` | 第 7 步 07-ui-footprint（界面核对）；`m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh` | 设置 → Plugins（1319×859）：「5 installed」；Installed plugins 里 SuperAgent「Hivebot's record-keeping plugin for your Bot tea…」，开关开着（蓝）；上面 Browser control 一栏 Read-only Browser「In use」，Playwright 四项「Use」，Chrome DevTools MCP「External window」「Use」 |
| `shots/foot/03-bot-preset-dropdown.png` | 第 7 步 07-ui-footprint（界面核对）；`m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh` | 设置 → Team → TEAM_TOOLS（Worker: file & shell）：Agent preset 下拉展开，五项 DS Bot default (Standard)（打勾）、Standard mode、PTC mode、Minimal mode（红字「DS Bot needs the Bot's own prompt, which this preset replaces.」）、Creator mode；选的是「DS Bot default (Standard)」；Working folder 的 Folder 是「Team workspace」 |
| `shots/idle/02-worker-page.png` | 第 6 步 06-idle-look（空闲的时候）；`m2-idle-look-2026-12-08/scripts/idle-look-check.sh` | TEAM_TOOLS 干活时（8:26 AM 开场「Hi! I'm TEAM_TOOLS, your file & shell worker…」）：NEW 分隔线下「Message from Chief」「Message from a Bot」「Message from Chief」，下面一个头像「12s」；左栏「SuperAgent 记账」在，TEAM_TOOLS「On it…」；右下角是停止钮 |
| `shots/idle/03-chief-page.png` | 第 6 步 06-idle-look（空闲的时候）；`m2-idle-look-2026-12-08/scripts/idle-look-check.sh` | Chief 的页：上一屏滚上去的「并读回验证无误 ✅」；用户问「Take your time and answer in five short bullet points…」，Chief 答五点；8:32 AM 用户说「Delegate this to your existing worker Bot named TEAM_TOOLS … do not create or rename any Bot: first run the shell command sleep 40, then create a file idle-look-1797082358.txt …」；Chief「I'll hand this to TEAM_TOOLS now.」「Delegated to TEAM_TOOLS as work #W3: it will run sleep 40 first, then create idle-look-1797082358.txt in the team workspace with the word done. I'll report back when it finishes.」；左栏 TEAM_TOOLS「On it…」，Chief 的角标是星号 |
| `shots/idle/04-idle-after.png` | 第 6 步 06-idle-look（空闲的时候）；`m2-idle-look-2026-12-08/scripts/idle-look-check.sh` | 活干完之后：还是 TEAM_TOOLS 的页，没有「On it…」和计时了；左栏 TEAM_TOOLS 回到「Hi! I'm TEAM_TOOLS, your file…」，Chief 的角标是绿点；「SuperAgent 记账」还在 |

## 3. 第 41 轮第二次复查（review-r41a，在 `df62f178` 上）

全文和任务书：`reviews/recheck41-2.md`、`reviews/recheck41-2-prompt.md`；结论 41 行，入库时的 sha256 前 16 位是 2baf011679e3f8e5、d3a9b776eb577dd0。结论原件的修改时间作者没有记下（拷贝时没 stat）。

不阻塞通过，阻塞 0 条、不阻塞 2 条（review-r41a；全文和任务书在 reviews/recheck41-2.md、reviews/recheck41-2-prompt.md）。复查的是 df62f178（cd8975ed..df62f178，14 个文件），检出审前审后都干净。

它核过：上次的 4 条都改对了（在拷贝里重跑 clone_source_test.py 是 39 passed、7 subtests，守卫 37 passed，合起来正是 76、7；README 不再引入库的文件，docs-r41c.py 只删了重复的那一行，c 严跑的输出不变；PR 正文上次指的两处已改）；verify-r41.sh 在 df62f178 的干净克隆上 PASS，八步的输出和作者的逐字节相同；用垫片试「同一个输出目录用第二次、mk31 失败」现在报 FAIL、退出码 1（新目录加垫片 FAIL，沿用目录不加垫片 PASS，拦住某一步的干跑 FAIL）；H-234、H-235 各栏属实，幻觉日志 235 行、分类加起来 235；work/LOG.md 新加的两段事实对，前 3100 行和 cd8975ed 逐字节相同，第 40 轮自己的那一段没被改；m31 重出干跑和 --write 都逐字节一样（136 行、50 个文件），reviews/ 两份和原件逐字节相同；PLAN 那一行和更新说明两条属实；守卫 37 passed；七个证据目录 sha256sum -c 都是 rc=0。

2 条不阻塞：(1) PR 正文里 df62f178 那一行和那一条核对排在 cd8975ed 前面，两处指不清——填复查结果的时候改正；(2) 入库的 build-41.sh 第 61 行行尾两句注释叠在一起（不影响执行）——第 42 轮第一笔改正（d4dee199）。

它没核的：全量、model_check、清单没有重跑；build-41.sh 整个脚本没有重跑（只单独试了 put()）；H-234、H-235「为什么」那一栏是作者自己的解释，只能核到和别处不矛盾。

## 4. 这一笔（PR #76）自己的只读审查

不阻塞通过，阻塞 0 条、不阻塞 5 条（review-r42a，在 0f8bbc7d 上；全文和任务书见本节末尾）。它只该动文档和证据，审到的也是：25 个文件全在文档和证据下，scripts/、app/ 0 个文件，19 个新文件都是 100644。

它核过：入库的 build-42.sh 从 d4dee199 整段重放，暂存出来的树和 0f8bbc7d 的逐字节相同；第一次入库带了 --strict-first；m31 的 verify-r41.sh（在 d4dee199 上）和 m32 的 verify-r42.sh（在 0f8bbc7d 上）在干净克隆里都 PASS，垫片让 mk32.py 失败时报 FAIL；m32 的十份来源文件和原件逐字节相同，mk32.py 干跑逐字节可复现；README 和四个文档里的数、时刻、路径逐个对过；用法行的文件名都对；work/LOG.md 只加 12 行、删 0 行；PLAN、ACCEPTANCE（八次、f00298eb、路径）、更新说明三条、幻觉日志 235 条分类合计 235 都对。

5 条不阻塞，都是说法上的出入：(1) README 文件表把 build-42.sh 的「四个文档」写成五个；(2) README 开头两句说过头（「都是作者跑的、在干净检出上出的」只对合并后回测成立；「数都从输出文件和 git 里读」不全对，起止时刻、提交数、合并前的状态是写死的）；(3) merge.txt 里写出来的命令和实际跑的差一个字符（日期格式），m31 是同一种写法；(4) PR 正文「核对（都在干净检出上）」名不副实——守卫和清单是在提交前的施工工作区里跑的；(5) build-42.sh 头注释「有一份不一样的就拒绝」说大了，只有 reviews/ 的两个文件会拒，patches/ 和输出文件会被 mk32.py --write 直接覆盖（它改了运行目录里的 docs-r42a.py 再重跑，脚本照常 PASS 并把不一样的文件暂存了进去）。

它没核的：全量、model_check、验收清单没有重跑（任务书不让；470 passed 等数是从输出文件读的）；「合并前 MERGEABLE、CLEAN」没有留下证据；「结论文件的修改时间是 07:51」无法核（第 41 轮的原件已被收尾脚本删掉——所以这一轮起原件不删、修改时间记在页里）。

处置在第三、四个提交：见 work/LOG.md 第 42 轮和 PR #76 正文。

全文和任务书：`reviews/review-1.md`、`reviews/review42-1-prompt.md`；结论 155 行，入库时的 sha256 前 16 位是 bca7df193a2d9de7、5f13839aa347970b；原件的修改时间是 08:36:24、08:10:55（2026-12-12，机器当地时间；原件在 /tmp/r42-review/ 下，收尾不删）。

对第三到第六个提交（`4e16220f` 到 `2c286ca7`）的复查（recheck42-1b，在 `2c286ca7` 上；第一次派给 review-r42a，它上下文用完、没留结论，重派给 review-r42b）：

**不阻塞通过，阻塞 0 条、不阻塞 6 条。**

1. m32 的 README 文件表漏了 patches/ 里的三个文件：docs-r42b.py、msg-r42b0.txt、msg-r42b.txt（第六个提交带进来的退步：mk32.py 的来源清单被替换时丢了这三行，页里也没有这三个文件）。
2. H-238 的处置只做了一半：PR 正文「核对」一节说每一项写明在哪里跑的，三个文档守卫和证据目录的 sha256sum -c 这两项各条后面没写——它们是入库脚本在施工工作区里、git add -A 之后跑的，不在干净检出上；work/LOG.md 的「处置」一段和 H-238 写成了已经做到。
3. 幻觉日志六行里有三栏措辞不准（事实本身都对）：H-240 说「在 PR #76 正文和 work/LOG.md 里更正」，正文里没有；H-241 和 LOG 说「四步的 grep 都对不上」，实际严跑的两步对不上、干跑的两步碰巧对得上（干跑那一行的开头正好是期望的前缀）；H-236 说「文件表改成四个」，现在是五个。
4. PLAN 第 42 轮一行把「第三个、第四个提交处置」改成了「第三个到第五个提交处置」（第五个是 H-241 的更正，不是审查意见）。
5. 入库脚本的「提交之前先核对」：核对脚本在建 verify.out 之前失败、或入库脚本被 SIGTERM 打断时，留下一次性的 worktree（set -e 下 cat 失败就退出，走不到删除；没有 trap）；临时提交每次都留在对象库里（不在任何分支上，git gc 才收）；暂存区不会被动。它跑的是主工作区里那份 verify-r42.sh，不是暂存树里那份（这一次两者相同）。
6. 「四个文档」的注释没跟上：入库脚本第 6、35 行、README 的复现一行还写四个，实际五个；入库脚本第 6 行的「顺序」没写第 6 步；核对脚本第 3 行注释「输出目录一开始清空」，代码只清 verify.out。

第一次派给 review-r42a 的那份任务书也入库了（`reviews/recheck42-1-prompt.md`，20 行；它上下文用完、没留结论）。

全文和任务书：`reviews/recheck42-1b.md`、`reviews/recheck42-1b-prompt.md`；结论 110 行，入库时的 sha256 前 16 位是 f8f99fce3797de0f、15e549aef7fff144；原件的修改时间是 09:59:54、09:33:31。


对第七个提交（`aaaacc1e`）的复查（recheck42-2，review-r42b，在 `aaaacc1e` 上）：

**通过——阻塞 0 条、不阻塞 5 条。** 上次 6 条的处置都做了；任务外那一处也核了：verify-r42.sh 在 aaaacc1e 的干净克隆上 PASS（十步）。不阻塞的 5 条：

1. 新加的那道核对拦不住它要防的那种错：它查的是来源清单而不是目录——pat、文件表那一行、断言都从来源清单（SRC）来，清单里丢了文件，文件表和断言跟着丢，断言永远成立。复查者照任务书的办法试了：在一次性 worktree 里把来源清单里 docs-r42b.py 那一行拿掉再 --write，rc=0、「这一页写了（162 行，59 个文件）」，文件表那一行从 701 字变成 611 字。就算改成按目录枚举、只查整页有没有这个名字，也查不出这三个：第 5 节和复查那段本来就点了它们。
2. H-242 把提交号写错了：写「第四个提交改来源清单时把这三行替换掉了」，实际是第六个提交（2c286ca7）——那一行在 7576d57f、f299eb47 里都还在。README 第 5 节和 PR 正文写的第六个提交是对的。
3. gate-test.sh 照原样再跑会盖掉入库的原件：它把结果拷到 /tmp/r42-run/gate-test.txt，那是 mk32.py 的来源。重跑后内容和入库那份差 4 行（时刻、工作区路径、两个随机目录名）；在沙盒里模拟后果：mk32.py 干跑断言「入库之后被换掉了：gate-test.txt」，之后 verify-r42.sh FAIL、入库脚本会停。它第 7 行还会清空 /tmp/r42-run/gate-test/。所以复查者跑的是只改了两处输出路径的副本（/tmp/r42-run 没动，gate-test.txt 的 sha16 前后相同）。
4. PR 正文「核对」一节还差两处没写地点：d4dee199 那条的 verify-r41.sh、0f8bbc7d 那条的 verify-r42.sh。其余各条都写了，地点和实际相符。
5. 小处四条：work/LOG.md 说闸「不管怎么退出都删 worktree」，SIGKILL 不行（沙盒里 rc=137，worktree 条数 1 → 2）；gate-test.sh 的 rm -rf 清的是 /tmp/bot-wt 下所有 verify-tmp.*，不只自己的；它第 2 行说「同 Ctrl-C」，但发的是 SIGTERM（Ctrl-C 是 SIGINT）；PR 正文 aaaacc1e 那一条前面多了一个空行，和上面分成了两个列表。

全文和任务书：`reviews/recheck42-2.md`、`reviews/recheck42-2-prompt.md`；结论 71 行，入库时的 sha256 前 16 位是 2f8a282f801b9aed、a5b43548f430e014；原件的修改时间是 10:41:40、10:19:36。

处置在第八个提交：(1) 那道核对换成拿 m32 的 `patches/` 目录对来源清单，变异实跑见 `src-check.txt`；(2) H-242 的提交号在源头改准（第六个提交）；(3) `patches/gate-test.sh` 只写自己的输出目录、只清自己这一次建出来的临时目录，实测加了 SIGINT、SIGKILL 两条路，入库的表按六条路重出（第 6 节）；(4) PR 正文那两条补上地点，写明当时没记下在哪个检出里跑的；(5)「同 Ctrl-C」的说法改准、正文的空行去掉。
## 5. 这一笔自己的三处错（第七个提交处置复查意见时记的；其余见 AI 幻觉日志 H-242 到 H-247）

- 第六个提交（`2c286ca7`）的 README 文件表漏了 `patches/docs-r42b.py`、`msg-r42b0.txt`、`msg-r42b.txt` 三个文件（页里也没有）：改 mk32.py 的来源清单时把这三行替换掉了，没有对 HEAD 里已有的文件清单。第七个提交补回。
- 「提交之前先核对」那道闸（第五个提交）有两条路会留下一次性的 worktree：核对脚本在建 verify.out 之前就失败、被 SIGTERM 打断。第七个提交加 trap EXIT，并改成跑暂存树里那份核对脚本。
- PR 正文「核对」一节说每一项写明在哪里跑的，三个文档守卫和 sha256sum -c 各条后面没写（它们是入库脚本在施工工作区里、git add -A 之后跑的）；work/LOG.md 和 H-238 写成了已经做到（第四个提交）。第七个提交补上、写清。

## 6. 「提交之前先核对」在六条路上的收尾（改前、改后）

复查指出那道闸有两条路会留下一次性的 worktree（H-246）。把入库脚本里那一段原样拿出来（改前的取自 `2c286ca7`，改后的取自工作区里那一份），在临时小仓里配六种核对脚本各跑一遍（`patches/gate-test.sh`；原件 `gate-test.txt`）：

```
对照提交 2c286ca7（改前，没有 trap）；改后取自 /tmp/bot-wt/r42 工作区里那一份（9 行）。2026-12-12 10:50:55 跑的；每一条都是新开的临时小仓。
rc 是那一段的退出码；worktree 条数是临时小仓里 git worktree list 的行数（起跑前 → 收尾后）；「留下的」只数这一次自己建出来的 verify-tmp.*；暂存的树看 git write-tree 前后。
old pass：通过；worktree 回到 1；留下的 verify-tmp.* 目录 0；暂存的树前后相同；最后一步 BLOCK-DONE
old early-exit：不过（rc=1）；worktree 留下（1 → 2）；留下的 verify-tmp.* 目录 1；暂存的树前后相同；最后一步 提交前核对：FAIL
old missing：不过（rc=1）；worktree 留下（1 → 2）；留下的 verify-tmp.* 目录 1；暂存的树前后相同；最后一步 提交前核对：FAIL
old sigterm：不过（rc=143）；worktree 留下（1 → 2）；留下的 verify-tmp.* 目录 1；暂存的树前后相同；最后一步
old sigint：不过（rc=130）；worktree 留下（1 → 2）；留下的 verify-tmp.* 目录 1；暂存的树前后相同；最后一步
old sigkill：不过（rc=137）；worktree 留下（1 → 2）；留下的 verify-tmp.* 目录 1；暂存的树前后相同；最后一步
new pass：通过；worktree 回到 1；留下的 verify-tmp.* 目录 0；暂存的树前后相同；最后一步 BLOCK-DONE
new early-exit：不过（rc=1）；worktree 回到 1；留下的 verify-tmp.* 目录 0；暂存的树前后相同；最后一步 检出不干净
new missing：不过（rc=1）；worktree 回到 1；留下的 verify-tmp.* 目录 0；暂存的树前后相同；最后一步 bash: /tmp/bot-wt/verify-tmp.kRjElh/work
new sigterm：不过（rc=143）；worktree 回到 1；留下的 verify-tmp.* 目录 0；暂存的树前后相同；最后一步 Terminated
new sigint：不过（rc=130）；worktree 回到 1；留下的 verify-tmp.* 目录 0；暂存的树前后相同；最后一步
new sigkill：不过（rc=137）；worktree 留下（1 → 2）；留下的 verify-tmp.* 目录 1；暂存的树前后相同；最后一步
收尾：这一次建出来的 verify-tmp.* 都清掉了；别人的没动（起跑前有 0 个）
```

读法：改前在「核对脚本在建 verify.out 之前退出」「核对脚本不存在」「跑到一半被 SIGTERM、SIGINT（Ctrl-C）、SIGKILL」五条路上都留下一个 worktree 和一个目录；改后只有 SIGKILL 那条路收不了（进程被直接杀掉，trap 没有机会跑——这是 trap 的边界，写进了入库脚本的注释和 work/LOG.md），其余五条路都回到起跑前的条数，该不过的照样不过（rc=1、1、143、130），暂存的树十二次前后都相同。

三种信号都是按进程组杀的。后台起的 shell 自己会忽略 SIGINT、它的子进程也跟着忽略——这个脚本的第八个提交第一版就是这样，SIGINT 那一路跑了 60 秒后「通过」，等于没测（H-253）；现在先经 python3 把 SIGINT 恢复成默认再起那一段。

再跑一遍脚本不会动入库的那一份：它只写自己的输出目录，清的也只是自己这一次建出来的 `verify-tmp.*`（第二次复查指出上一版会盖掉入库的原件、清掉别人的目录，H-250）。入库的那一份做好之后又照跑了一遍，old / new 十二行规范化后逐行相同（`gate-test-rerun.txt`）。

## 文件表

| 文件 | 是什么 |
|---|---|
| accept/ | 第 42 轮在 `f00298eb` 上重跑的那一遍入库的验收清单：summary.txt（14 步的结果）、run.out（清单自己的输出）、driver.out（起跑和收尾时的 Xvfb、负载）、accept-driver.out（驱动的输出，末行是退出码）；试验目录（ac1-run、demo-run、trial、trial-fi）和这一遍 shots/ 里除 PNG 之外的日志没有入库 |
| shots/ | 20 张 PNG，分六个目录；每个目录是清单的一步（第 2c 节的表）；`patches/mk32.py` 给每张记了入库时的 sha256 前 16 位 |
| pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt、verify.stdout、verify-r41.out、pr-merge.json | 合并后回测的输出和 gh 的输出：pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt 是 `post-merge-full.sh`、验收脚本之外的两次核对留下的；verify-r41.out、verify.stdout 是 m31 的核对脚本在这个合并提交上的输出；pr-merge.json 是 gh pr view 75 的输出 |
| merge.txt | 合并记录（mk32.py 用 git 和 pr-merge.json 生成） |
| gate-test.txt | 第 6 节那张表的原件：`patches/gate-test.sh` 的输出（入库脚本的闸在六条路上的收尾，改前、改后各一遍） |
| gate-test-rerun.txt | 入库之后又照跑了一遍 `patches/gate-test.sh` 的输出（没带 --freeze；最后一行是它自己和入库那一份的比较） |
| src-check.txt | `patches/src-check.sh` 的输出：拿入库的 mk32.py 做变异，看来源清单的核对拦不拦得住 |
| reviews/ | recheck41-2.md（第 41 轮第二次复查的结论（review-r41a，在 df62f178 上））；recheck41-2-prompt.md（它的任务书）；review-1.md（这一页（PR #76 第二个提交，0f8bbc7d）的只读审查结论（review-r42a））；review42-1-prompt.md（它的任务书）；recheck42-1b.md（这一页第三到第六个提交（4e16220f 到 2c286ca7）的复查结论（review-r42b；第一次派给 review-r42a，它上下文用完没留结论，重派的））；recheck42-1b-prompt.md（它的任务书）；recheck42-1-prompt.md（第一次派给 review-r42a 的复查任务书（它上下文用完、没留结论））；recheck42-2.md（第七个提交（aaaacc1e）的复查结论（review-r42b，recheck42-2））；recheck42-2-prompt.md（它的任务书） |
| patches/ | build-42.sh（入库脚本（只读审查结论放进去之前先查目标路径；五个文档先退回基线再重放——第二个提交时是四个，第四个提交的文档脚本开始也改幻觉日志；patches/ 和输出文件按运行目录里的现状重出、会覆盖；提交之前先在一个一次性的干净检出里跑一遍核对脚本，第五个提交起））；docs-r42a.py（改文档的脚本）；docs-r42b.py（处置只读审查的文档脚本）；docs-r42c.py（第五个提交的文档脚本（更正入库的核对脚本））；docs-r42d.py（第六个提交的文档脚本（验收清单重跑的结果、截图入库））；docs-r42e.py（第七个提交的文档脚本（复查 6 条不阻塞的处置；H-242 到 H-247））；docs-r42f.py（第八个提交的文档脚本（第二次复查 5 条不阻塞的处置；H-248 到 H-253））；gate-test.sh（入库脚本的「提交之前先核对」那一段在六条路上的收尾，改前（2c286ca7）、改后各跑一遍（输出 gate-test.txt；默认只写自己的输出目录，带 --freeze 才拷到入库的那一份））；mk32.py（入库和写这一页）；msg-r42a.txt（第二个提交的提交说明）；msg-r42a0.txt（第一个提交（m31 的 build-41.sh 注释改正）的提交说明）；msg-r42b.txt（第四个提交的提交说明）；msg-r42b0.txt（第三个提交（m31 的两处说法改正）的提交说明）；msg-r42c.txt（第五个提交的提交说明）；msg-r42d.txt（第六个提交的提交说明）；msg-r42e.txt（第七个提交的提交说明）；msg-r42f.txt（第八个提交的提交说明）；src-check.sh（来源清单核对的变异实跑：拿入库的 mk32.py 做一个拿掉来源清单一行的副本，干跑必须断言（输出 src-check.txt））；verify-r42.sh（核对文档脚本：从 d4dee199 按入库的顺序重放，五个文档要和提交里的逐字节相同） |

## 复现

在这个提交的干净检出里（重出这一页要 /tmp/r39-run、/tmp/r41-run、/tmp/r42-run 在；文字里提到的 /tmp/r38-run 是当时验收驱动的目录、/tmp/r42-review 是审查原件的目录，这一页不读它们）：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的
bash work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches/verify-r42.sh . /tmp/m32-verify   # 这一轮的五个文档从 d4dee199 重放（要 /tmp/r39-run、/tmp/r41-run、/tmp/r42-run 在；输出目录可以沿用）
```

