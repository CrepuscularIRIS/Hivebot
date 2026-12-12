# m31 · PR #74（K-085、K-084）的合并记录和合并后的回测；第 40 轮验收清单留下的 20 张界面截图

一句话结论（都是作者跑的；基座 DS-Bot 0.4.7）：

1. **PR #74 合并。** 合并提交 `51523a64`（提交时刻 06:17:33，gh 记的 mergedAt 是 06:17:34；父提交 `c9c39f0e` 和 `23f98d44`，树和 `23f98d44` 的相同；`merge.txt`）。PR 的头 `23f98d44` 的复查（review-r40a；结论文件的修改时间是 06:16）通过：阻塞 0 条、记录不阻塞 1 条（`reviews/recheck40-4.md`、`reviews/recheck40-4-prompt.md`；第 5 节）。
2. **合并后回测（在 `51523a64` 的干净检出上，06:18 起跑）。** 定向（`clone_source_test.py` 加三个文档守卫）76 passed, 7 subtests passed in 5.49s（`targeted.txt`）；全量 470 passed, 11 subtests passed in 218.41s (0:03:38)，退出码 0（`pytest.txt`）；model_check pass=15 fail=0（`model-check.txt`）；m30 入库的核对脚本 `verify-r40.sh`（六步）PASS，m30 逐字节重出（`verify-m30-six-step.out`）；m1、m26 到 m30 六个证据目录 `sha256sum -c` 都是 rc=0（全量里的 `evidence_checksums_test.py` 核的就是这个）。
3. **截图入库 20 张（第 3 节）。** 都是第 40 轮验收清单在 `9cb10cef` 的干净检出上跑的那一遍留下的（`accept-summary-9cb10cef.txt`），作者逐张亲眼核对过画的是什么。
4. **改掉一处。** m30 的 `patches/docs-r40f.py` 第 4 行的用法写成了「用法：docs-r40e.py」（第五个提交复查的不阻塞那条）：就地改正一个词，m30 的 README 和 SHA256SUMS 重出，核对脚本（六步）重跑 PASS（`verify-m30-six-step-2.out`）。
5. **只读审查。** 第 40 轮第五个提交（`23f98d44`）的复查通过：阻塞 0 条、记录不阻塞 1 条，那一条在第 4 节。这一页自己的只读审查：通过，阻塞 0 条、记录不阻塞 6 条（review-r41a；全文和任务书在 reviews/review-1.md、reviews/review41-1-prompt.md）。（详见第 5 节）

产品代码、安装器、教程、判据脚本、测试都没动；动的只有文档和证据（m30 的一个说明、这一页）。

## 1. 合并

PR #74（第 40 轮：K-085、K-084）的合并记录。mk31.py 生成。前几行的时刻是机器当地时间（EST，UTC-5）；git log 那几行带着提交自己的时区（合并提交是 +08:00，作者的是 -05:00），换算过来才是机器当地时间。
合并提交：51523a64b8a91246462de6d6a892848328d9eec2（提交时刻 06:17:33——下面 git log 那一行是 19:17:33 +0800；gh 记的 mergedAt 是 2026-12-12T11:17:34Z，即 06:17:34，差 1 秒）
父提交：c9c39f0eab8ff4063536e78757f35f57979854f9（main，PR #73 的合并提交 c9c39f0e）、23f98d44f18e1cde2b238dee60c03d32a8605a3b（PR #74 的头 23f98d44）
树：782f37c5bf93152cfbaab24e622f7b1388b15004（合并提交）、782f37c5bf93152cfbaab24e622f7b1388b15004（23f98d44）；相同
```
$ git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 7 51523a64
51523a64 c9c39f0e 23f98d44 12-12 19:17:33 Merge pull request #74 from CrepuscularIRIS/p10-r40-fixes
23f98d44 8420f345 12-12 06:09:56 第 40 轮第五个提交：第四个提交的复查 1 条阻塞、1 条不阻塞的处置
8420f345 1bcc33eb 12-12 05:50:37 第 40 轮第四个提交：第三个提交的复查 1 条阻塞、2 条不阻塞的处置
1bcc33eb bf8fbe82 12-12 05:41:02 第 40 轮第三个提交：第二个提交的复查 2 条阻塞、4 条不阻塞的处置；bf8fbe82 的全量和文档核对入证据
bf8fbe82 9cb10cef 12-12 05:23:43 第 40 轮第二个提交：只读审查 4 条阻塞、6 条不阻塞的处置；全量和清单的结果入证据（m30）
9cb10cef c9c39f0e 12-12 04:48:11 第 40 轮第一笔：修掉 K-085（clone 失败时 git 报错里的令牌）；钉住 K-084；收第 39 轮的尾（证据 m30）
c9c39f0e ed3b560e 3f4d5fab 12-12 17:28:01 Merge pull request #73 from CrepuscularIRIS/p10-r39-log
```
gh pr view 74 --json number,state,mergedAt,mergeCommit,headRefOid,baseRefName,title：
```
{"baseRefName":"main","headRefOid":"23f98d44f18e1cde2b238dee60c03d32a8605a3b","mergeCommit":{"oid":"51523a64b8a91246462de6d6a892848328d9eec2"},"mergedAt":"2026-12-12T11:17:34Z","number":74,"state":"MERGED","title":"第 40 轮：修掉 K-085（clone 失败时 git 报错里的令牌）；钉住 K-084；收第 39 轮的尾"}
```

## 2. 合并后的回测

都在 `51523a64` 的干净检出上跑（跑之前 `git status --porcelain` 为空；`driver.out`）。定向那一遍是作者在合并之后先跑的；全量和 model_check 是 `r40-run/run-b.sh` 跑的，它跑完又跑了一遍 m30 的核对脚本。

```
$ tail -n 2 pytest.txt
470 passed, 11 subtests passed in 218.41s (0:03:38)
pytest rc=0
$ tail -n 2 model-check.txt
pass=15 fail=0
model_check rc=0
$ cat targeted.txt
76 passed, 7 subtests passed in 5.49s
$ tail -n 4 verify-m30-six-step.out
docs-r40f 再干跑：rc=0；干跑 3 个文件；已改 0、新加 0、已有 11
m30 重出：rc=0；这一页和重出来的一样（99 行，73 个文件）
检出还原干净
VERIFY RESULT: PASS
```

## 3. 截图

20 张，都是第 40 轮验收清单在 `9cb10cef` 上那一遍留下的（`accept-summary-9cb10cef.txt`；每一步的用时在那里）。`clean-install`、`demo` 两组是从那一步的运行目录里留出来的，其余四组是清单自己的 `accept/shots/` 里的。作者逐张亲眼看过，下表「画的是什么」是照图写的；尺寸是 `foot` 三张 1319×859，其余 17 张 1320×860。

我们加在界面上的只有两处：左栏「SuperAgent 记账」和设置 → Plugins 里的 SuperAgent 开关（第 2、3 张和 `foot/02-plugins.png` 里看得到；卸载之后第一处没有了，`demo/after-uninstall-1.png`）。其余都是 DS-Bot 自己的界面。

| 文件 | 尺寸 | 哪一步、哪个脚本出的 | 画的是什么 |
|---|---|---|---|
| `shots/clean-install/01-first-screen.png` | 1320×860 | 第 11 步 11-clean-install-walk（干净安装实走）；`ac1-walk.sh`（m1 的 scripts/） | 装好第一次打开、还没有模型：左栏只有 Chief（还没有「SuperAgent 记账」）；Chief 说「Hi, I'm Chief. I don't have a model yet. How do you want to set one up?」，下面两个按钮「Sign in to DeepSeek」「Open settings to set up a custom model」；输入框提示「Pick a model and Chief can start.」 |
| `shots/clean-install/02-first-screen-with-key.png` | 1320×860 | 第 11 步 11-clean-install-walk（干净安装实走）；`ac1-walk.sh`（m1 的 scripts/） | 带着 key 启动后的第一屏：左栏多了「SuperAgent 记账」；Chief 说「Hi, I'm Chief. Pick a model for me first. You can change it later in my details.」，下面是「LiteLLM (local)」和模型「glm-5.3-flash」，按钮「Manage models」 |
| `shots/clean-install/03-chief-opening.png` | 1320×860 | 第 11 步 11-clean-install-walk（干净安装实走）；`ac1-walk.sh`（m1 的 scripts/） | 选好模型之后 Chief 的开场（5:10 AM）：「Hi! I'm Chief, your Chief of Staff — I'll run your Bot team: routing work, creating specialists when you need them, and keeping everything on track.」 |
| `shots/demo/chief-opening-1.png` | 1320×860 | 第 12 步 12-demo（演示 1 遍）；`scripts/demo/demo-run.sh`（new-bot、result 两张是主路径走查 main-path-walk.sh 截的，演示脚本拷过来） | 演示第一遍的开场：Chief 说「Hey! I'm Chief, your Chief of Staff. I'll run your Bot team — building specialists, handing out work, and keeping things on track.」 |
| `shots/demo/new-bot-1.png` | 1320×860 | 第 12 步 12-demo（演示 1 遍）；`scripts/demo/demo-run.sh`（new-bot、result 两张是主路径走查 main-path-walk.sh 截的，演示脚本拷过来） | 演示里新建的 Recorder-A：右边设置窗——工作目录是 Team workspace，Private 关着，「What this Bot does」写的是「记录验收结果」，能力 verified-work、blast-radius 都是 In catalog、Off；左栏 Recorder-A 显示「On it…」 |
| `shots/demo/result-1.png` | 1320×860 | 第 12 步 12-demo（演示 1 遍）；`scripts/demo/demo-run.sh`（new-bot、result 两张是主路径走查 main-path-walk.sh 截的，演示脚本拷过来） | 演示里拿到结果（群「You, Chief, Recorder-A」，5:12–5:13 AM）：Chief 派活，Recorder-A 建 classroom-A.txt 并回报路径（「1 file changed +1」），Chief 复核后说「任务完成 ✅ classroom-A.txt 已在团队工作区创建，我复核过内容，只有一行 HIVEBOT-A-OK」 |
| `shots/demo/after-uninstall-1.png` | 1320×860 | 第 12 步 12-demo（演示 1 遍）；`scripts/demo/demo-run.sh`（new-bot、result 两张是主路径走查 main-path-walk.sh 截的，演示脚本拷过来） | 卸载增强包之后：左栏没有「SuperAgent 记账」了；Chief 和群「You, Chief, Recorder-A」还在，Chief 的开场和群里的结果都还在 |
| `shots/crash/01-working.png` | 1320×860 | 第 5 步 05-crash-recovery（崩溃恢复）；`m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh` | 引擎被停之前：TEAM_TOOLS 在干活（左栏「On it…」）；Chief 已经把「先 sleep 45 再建文件」的新活派给它（工单 #W2） |
| `shots/crash/02-engine-stopped.png` | 1320×860 | 第 5 步 05-crash-recovery（崩溃恢复）；`m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh` | 引擎被停之后的整屏提示：「The local engine stopped」「The local engine stopped unexpectedly while running. Try again; if it still fails, copy the details and report it.」，按钮 Try again、Copy details、Save log…、Details |
| `shots/crash/03-paused-delegation.png` | 1320×860 | 第 5 步 05-crash-recovery（崩溃恢复）；`m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh` | 点 Try again、引擎回来之后：没做完的派活停在一张卡片上等人决定——「#W2 Paused delegation from Chief to TEAM_TOOLS」「Paused for your decision」，按钮 Cancel、View chat、Continue；收件箱角标是 1 |
| `shots/crash/04-recovered.png` | 1320×860 | 第 5 步 05-crash-recovery（崩溃恢复）；`m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh` | 点 Continue 之后（5:02 AM）：TEAM_TOOLS 回报「TEAM_TOOLS 完成了 #W2：sleep 45 跑完（exit 0），crash-1797069637.txt 已创建并校验内容为 done ✅。两个任务都收工✅」；Chief 的角标回到星号 |
| `shots/fi/01-gateway-down.png` | 1320×860 | 第 10 步 10-fault-injection（故障注入）；`scripts/fault-injection.sh` | 网关停了：发一句话之后出现「Retried (5/5) after 9s」和红点「Could not reach the model service.」，有 Retry 按钮和 Technical details |
| `shots/fi/02-gateway-back-retry.png` | 1320×860 | 第 10 步 10-fault-injection（故障注入）；`scripts/fault-injection.sh` | 网关回来、点 Retry 之后：失败的那一轮下面写「Went on after the failed turn」，接着回了 PONG（5:08 AM） |
| `shots/fi/03-wrong-key.png` | 1320×860 | 第 10 步 10-fault-injection（故障注入）；`scripts/fault-injection.sh` | key 错：「LiteLLM (local) refused this request (400).」，正文是网关的原话「No connected db.」——看不出是 key 的问题；KNOWN-ISSUES 的 K-030 记着，健康检查 scripts/model-check.sh 会点明 |
| `shots/foot/01-agent-presets.png` | 1319×859 | 第 7 步 07-ui-footprint（界面核对）；`m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh` | 设置 → Agent presets：内置的 Standard（新任务默认）、PTC、Minimal、Creator 四种，Custom 一栏空 |
| `shots/foot/02-plugins.png` | 1319×859 | 第 7 步 07-ui-footprint（界面核对）；`m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh` | 设置 → Plugins（5 installed）：Installed plugins 里有 SuperAgent（「Hivebot's record-keeping plugin for your Bot tea…」），开关开着 |
| `shots/foot/03-bot-preset-dropdown.png` | 1319×859 | 第 7 步 07-ui-footprint（界面核对）；`m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh` | 设置 → Team → TEAM_TOOLS（File & shell worker）：Agent preset 下拉展开，选的是「DS Bot default (Standard)」；工作目录 Team workspace |
| `shots/idle/02-worker-page.png` | 1320×860 | 第 6 步 06-idle-look（空闲的时候）；`m2-idle-look-2026-12-08/scripts/idle-look-check.sh` | TEAM_TOOLS 干活时：页里「Message from Chief」之后是「On it… 11s」，左栏 TEAM_TOOLS「On it…」 |
| `shots/idle/03-chief-page.png` | 1320×860 | 第 6 步 06-idle-look（空闲的时候）；`m2-idle-look-2026-12-08/scripts/idle-look-check.sh` | Chief 把「先 sleep 40 再写文件」的活派给空闲的 TEAM_TOOLS：「TEAM_TOOLS is idle and ready. Delegating now — it will run the sleep, then write the file.」 |
| `shots/idle/04-idle-after.png` | 1320×860 | 第 6 步 06-idle-look（空闲的时候）；`m2-idle-look-2026-12-08/scripts/idle-look-check.sh` | 活干完之后：没有「On it…」了，Chief 的角标从星号变回绿点，左栏 TEAM_TOOLS 回到「Hi! I'm TEAM_TOOLS, ready to…」 |

## 4. 改掉的一处；又出的一次错

**改掉的一处（第五个提交复查的不阻塞那条）。** m30 的 `patches/docs-r40f.py` 第 4 行的用法写成「用法：docs-r40e.py」：拼这个脚本时头一段是从 docs-r40e.py 取的，只换了说明的两行。照「第三个提交只改了它的说明」的先例就地改正一个词；m30 的 README（文件表里写明）和 SHA256SUMS 重出；核对脚本 `verify-r40.sh`（六步）在改正之后那一笔的干净检出上重跑 PASS（`verify-m30-six-step-2.out`；m30 重出：rc=0；这一页和重出来的一样（99 行，73 个文件））。记成 H-231。这一页自己的 `patches/docs-r41a.py` 第 4 行犯了同一种错（写成了 docs-r40f.py），第二个提交改正；拼脚本的做法也改了：用法那一行按输出文件名生成（拼脚本 build-docs.py 放在 /tmp/r41-run，不入库），新脚本起跑时先查自己的用法行（头上已经有这句自查就不再加）。记成 H-233。

**又出的一次错（第 40 轮收尾清理的时候；第一个提交之后、第二个提交之前自己查出来）。** 收尾清理时删了 /tmp/r39-run/postmerge40b/verify2/——那是 m30 入库的 `patches/docs-r40d.py` 重放时要读的原件（三步版核对脚本自己写的 verify.out）。改正 docs-r40f.py 的用法行、提交了第一个提交（9eb7fa4d）之后，在它的干净检出上重跑 m30 的核对脚本，d 这一步 FileNotFoundError，整遍报了一次假的 FAIL。处置：库里 m30 的 `verify-2.out` 是那一遍驱动标准输出的原样拷贝（9 行，带结论），从它恢复 verify2/verify.out。被删的原件多半比它少最后一句结论——那一版脚本不把结论写进 verify.out（同一遍驱动第一遍留下的 verify.out 是 8 行、没有结论），那一版脚本没有留底，不能逐字节证明；重放不受影响（`patches/docs-r40d.py` 只查其中两句话），恢复之后重跑，六个文档和提交里的逐字节相同。防再犯：清理之前先对一遍——`patches/cleanup-guard.sh` 列出证据页的脚本引用了哪些 /tmp 路径、哪些已经不在（作者这一次对 m30、m31 跑的输出在 `cleanup-guard.txt`）；「不在了」的每一行都要确认没有脚本在重放时要读它。记成 H-232。

**入库的核对脚本改正一次（第四个提交）。** 第三个提交入库的 verify-r41.sh 头一版把 docs-r41a 的干跑排在 docs-r41b 写入之后——docs-r41a 只认 51523a64 里和它自己写的行，这一跑必然 AssertionError、整遍 FAIL（在那个提交的干净检出上跑出来的）。改成 a 严跑、a 干跑、b 严跑、b 干跑、c 严跑、c 干跑，再比五个文档；每一步的期望写在脚本里（step 函数）。

**入库的核对脚本又改正一次（第五个提交）。** 第四个提交入库的 verify-r41.sh 不清输出目录里上一遍的 verify.out，mk31 那一步只在整个文件里找「rc=0」那一行——同一个输出目录用第二次时，mk31 失败也会报 PASS（复查的人用只拦 mk31.py 的垫片造出来的；作者的两遍都用了新目录，记下的结果不受影响）。改成一开始清空 verify.out，每一步只看当遍的退出码和当遍那一行。记成 H-235。

## 5. 只读审查

收进这一页的那份是第 40 轮第五个提交（`23f98d44`）的复查（review-r40a；结论文件的修改时间是 06:16；只核上一份 1 条阻塞、1 条不阻塞的落地和那一笔自己新写的行）：通过，阻塞 0 条、记录不阻塞 1 条（`reviews/recheck40-4.md`、`reviews/recheck40-4-prompt.md`）。上一份两条都落地：m30 的 `reviews/recheck-2.md` 和 1bcc33eb 里的逐字节相同，这一轮的第三次复查在 `reviews/recheck40-2.md`；两处「哪个脚本做的」改准。它核过：入库的 `verify-r40.sh`（六步）在拷贝里重放 PASS；m30 的两道自查有效；入库的 `build-40e.sh` 里「目标路径在 HEAD 里有了就不放」试了五种情况，该拒的三种都拒；幻觉日志 230 条、分类合计 230。不阻塞的 1 条：m30 的 `patches/docs-r40f.py` 第 4 行的用法写成了「用法：docs-r40e.py」（第 4 节）。它没核的：那一笔自己的全量和清单、PR 正文、review-r39c 自己留下的原件、m30 的 verify-4.out 和 guards-4.txt 是在哪个检出上出的。

这一页（PR #75 第一笔）自己的只读审查（在 `301be4ee` 上）：

通过，阻塞 0 条、记录不阻塞 6 条（review-r41a；全文和任务书在 reviews/review-1.md、reviews/review41-1-prompt.md）。

它核过：51523a64 到 301be4ee 共 49 个文件，只动文档和证据；合并的父提交、树和 gh 的状态一致；回测的数和输出文件一致（在拷贝里 clone_source_test.py 39 passed、7 subtests，三个文档守卫 37 passed，合起来正是定向那一行的 76、7）；m31 的 17 个文件和 20 张截图和来源逐字节相同，m1、m26 到 m31 七个证据目录 sha256sum -c 都是 rc=0；20 张截图它都打开看过，第 3 节逐行和图一致；m30 的六步核对脚本在 51523a64、9eb7fa4d 的拷贝里都 PASS；verify-r41.sh 在拷贝里 PASS；入库脚本的 put() 试了六种情况都挡得住。

6 条不阻塞，都是文档和脚本说明里的小出入，第二个提交处置：(1) 这一页的 docs-r41a.py 第 4 行的用法又写成了 docs-r40f.py；(2)「复现」里 m30 核对脚本那一行在这个提交的干净检出里照着跑是 FAIL（要到 9eb7fa4d 的检出里跑才 PASS）；(3) 合并提交的提交时刻（06:17:33）和 gh 记的 mergedAt（06:17:34）说成了一个；(4) 更新说明里把 H-231 记成第 40 轮的；(5) PLAN 第 41 轮那一行打了勾，却写着只读审查还没有请；(6)「又出的一次错」里那次假的 FAIL 的时间点、恢复件和被删原件的差别两处不准。它没核的：全量、model_check、定向本身没有重跑；build-41.sh 整个脚本没有重跑；PR 正文没看。它的复查见 PR #75 正文。

对第三、四个提交（`b76d0504`、`cd8975ed`）的复查（recheck41-1，在 `cd8975ed` 上）：

不阻塞通过，阻塞 0 条、不阻塞 4 条（review-r41a；全文和任务书在 reviews/recheck-1.md、reviews/recheck41-1-prompt.md）。

它核过：上次的 6 条都改对了（合并时刻：提交时刻 06:17:33，gh 的 mergedAt 06:17:34，差 1 秒，LOG、README、merge.txt、PR 正文一致）；H-233 各栏属实，幻觉日志主表 233 行、分类加起来 233；verify-r41.sh 在 cd8975ed 的干净克隆上 PASS，输出和作者的逐字节相同；b76d0504 那一版确实 FAIL（a 干跑 AssertionError，和 postmerge75-b.out 是同一条）；build-41.sh 的 put()「HEAD 里有、源文件不一样」会拒；五个文档先退回 51523a64 再重放之后和提交里的逐字节相同；m31 重出干跑和 --write 都逐字节一样；reviews/ 两份和 keep/ 的原件逐字节相同，REV_SHA 对得上；三个文档守卫 37 passed，七个证据目录 sha256sum -c 都是 rc=0。

4 条不阻塞，第五个提交处置：(1) 更新说明「重跑」那条的括注「clone 失败那 10 条加三个文档守卫」加不出 76（那一遍是 clone_source_test.py 整份 39 条加三个守卫 37 条）——记成 H-234；(2) 这一页第 4 节原来写「patches/build-docs.py」，库里没有这个文件（它放在 /tmp/r41-run，不入库），连带 docs-r41c.py 的自查写了两遍；(3) verify-r41.sh 不清输出目录里上一遍的 verify.out，同一个输出目录用第二次时 mk31 失败也会报 PASS——记成 H-235，第 4 节有改法；(4) PR 正文两处小不准（「核对」第几条；更新说明只写到分钟），填复查结果时改正。

它没核的：全量、model_check、清单没有重跑；build-41.sh 整个脚本没有重跑（只单独试了 put()）；b76d0504 那一遍 mk31 步骤当时的 rc=0 没有重放（运行目录里的脚本已经换版，旧提交的核对脚本过了一个提交就不能原样重放）；上一轮没核的仍然没核。

## 文件表

| 文件 | 是什么 |
|---|---|
| pytest.txt、model-check.txt、driver.out、verify-m30-six-step.out、targeted.txt、pr-merge.json、accept-summary-9cb10cef.txt、verify-m30-six-step-2.out、cleanup-guard.txt | pytest.txt、model-check.txt、driver.out、verify-m30-six-step.out 是在 51523a64 的干净检出上出的（06:18–06:22）；targeted.txt 是同一时刻的定向回测；pr-merge.json 是 gh pr view 74 的输出；accept-summary-9cb10cef.txt 是第 40 轮验收清单在 9cb10cef 上那一遍的汇总（m30 的 accept/summary.txt 的原件）；cleanup-guard.txt 是 cleanup-guard.sh 对 m30、m31 跑的输出（恢复之后跑的；「不在了」的只有 README「复现」里的示例路径、构建时的工作树和入库脚本的来源文件，重放时要读的都在）；verify-m30-six-step-2.out 是改正 docs-r40f.py 的用法行的那一笔（第 41 轮第一笔的前一半）的干净检出上重跑核对脚本的输出；merge.txt 是 mk31.py 用 git 和 pr-merge.json 生成的 |
| patches/ | build-41.sh（入库脚本（往 reviews/ 放新文件之前先查目标路径））；cleanup-guard.sh（清理 /tmp 之前对账用：列出证据页的脚本引用了哪些 /tmp 路径、哪些已经不在（H-232 之后加的））；docs-r41a.py（改文档的脚本）；docs-r41b.py（第二个提交里处置只读审查的文档脚本（起跑时先查自己的用法行））；docs-r41c.py（第四个提交的文档脚本（只往 work/LOG.md 加一段））；docs-r41d.py（第五个提交的文档脚本（复查 4 条不阻塞的处置；H-234、H-235））；mk31.py（入库和写这一页）；msg-r41a.txt（提交说明）；msg-r41b.txt（第二个提交的提交说明）；msg-r41c.txt（第四个提交的提交说明）；msg-r41d.txt（第五个提交的提交说明）；verify-r41.sh（核对文档脚本：从 51523a64 按入库的顺序重放，五个文档要和提交里的逐字节相同（头一版干跑的顺序错，第四个提交改正；输出目录沿用上一遍时会误报，第五个提交改正）） |
| reviews/ | recheck40-4.md（第 40 轮第五个提交（23f98d44）的复查结论（review-r40a））；recheck40-4-prompt.md（它的任务书）；recheck-1.md（这一页第三、四个提交（b76d0504、cd8975ed）的复查结论（review-r41a））；recheck41-1-prompt.md（它的任务书）；review-1.md（这一页（PR #75 第一笔，301be4ee）的只读审查结论（review-r41a））；review41-1-prompt.md（它的任务书） |
| shots/ | 20 张 PNG，分六个目录；每个目录是清单的一步（第 3 节的表） |
| `build-docs.py` | 拼文档脚本用的：头的来源、说明、SA，用法行按输出文件名生成（H-233 之后加的；放在 /tmp/r41-run，本身不入库，`patches/docs-r41b.py` 的头里带着它加的那句自查） |

## 复现

在这个提交的干净检出里：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的
# m30 的六个文档从 c9c39f0e 重放：只在 9eb7fa4d（第 40 轮结束时的文档）的干净检出里跑才 PASS——它拿六个文档和 HEAD 比，在这个提交里五份又被第 41 轮改过
bash work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/verify-r40.sh <9eb7fa4d 的干净检出> /tmp/m30-verify
bash work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/patches/verify-r41.sh . /tmp/m31-verify   # 这一轮的五个文档从 51523a64 按入库的顺序重放（要 /tmp/r39-run、/tmp/r41-run 在；输出目录可以沿用，脚本一开始会清空 verify.out）
```

截图是 PNG，内容只能亲眼看：按第 3 节的表逐张打开对。
