# recheck-7 — 日志 PR #71 (p10-r38-log) 第七次复核笔记（review-r38b）

状态：已审完。结论在文末（通过；必改 0 条，不阻塞 2 条，可以合并）。

- 对象：日志 PR #71，5b536066..af556adb（只收证据和补文档，不动代码）
- 检出：/tmp/bot-wt/r38-review8（游离）；输出 /tmp/r38-review7-out
- 不跑：全量 pytest、清单整遍、20 单元

## 过程记录


### 核对记录
- m27 的数，逐个到入库文件里核过：
  - run/summary.txt：repo 5b536066、dirty 0、「第 11、12 步 clone 自：https://github.com/CrepuscularIRIS/Hivebot（没设 ACCEPT_CLONE_URL 时，结尾会核对…）」、一致 14 不一致 0、结束时 app=0 engines=0 Xvfb :96=0（起跑时 0）20:54:13 ✓。
  - run/out/01-pytest.txt：457 passed, 7 subtests passed in 217.66s ✓（README:21 的 218 秒）；pytest-main.txt：457 passed, 7 subtests passed in 216.62s、pytest rc=0 ✓；model-check-main.txt pass=15 fail=0 ✓。
  - 05-crash-recovery.txt:10「C5  Try again 后 54 秒结果文件落盘：done」✓（C3 那一行是点 Try again 后引擎回来）。
  - 11-clean-install-walk.txt：:3「W1a git clone 成功（82.59 秒）」、:40 TIMES clone=82.59 … 合计=170.1 秒、:41 RESULT: PASS … repo 5b53606 … clone 来源：公开地址 ✓；12-demo.txt：:4「clone 好了（73.79 秒；提交 5b53606）」、:35 TIMES … 从开始到结束 251.5 秒、:37 RESULT PASS × 1（repo 5b53606）✓。
  - run/driver.out：起跑 Xvfb=0 负载 12.03, 10.95, 10.65 20:30:48；跑完 Xvfb=0 负载 9.39, 10.63, 10.93 20:54:13 ✓。
- 产品没有变：git diff --stat 08b0d635..5b536066 -- app/ scripts/dsbot-provision README.md 为空 ✓。
- 提交数：git rev-list --count 08b0d635..5b536066 = 24（含合并提交），--no-merges = 23；gh pr view 70 的 commits 长度 23、mergeCommit 5b536066、mergedAt 2026-12-12T01:26:23Z（= 20:26:23 -05:00）✓。m27 README:9 的「24 个提交，含合并提交；PR 一共 23 个提交加 1 个合并提交」、m26 README:687 和 work/LOG.md:2988 的「一共 23 个提交」都对（两处说的是 PR 的提交数）。
- 截图 3 张自己打开看了：
  - run/clean-install-walk/shots/03-chief-opening.png：DS Bot 窗口，侧栏「SuperAgent 记账」、Chief〔Chief of Staff〕，Today 8:49 PM 三句英语开场（Hi! I'm Chief, your team's Chief of Staff — I'll run the crew… / Anything that needs a decision… / What should the team help with first?），没有「首席管家」之类字样；和 README:61 以及 steps/04-opening-text.txt 一致。
  - run/demo/run-1/main-path/shots/04-result.png：群「You, Chief, Recorder-A」；人请 Chief 派 Recorder-A 建 classroom-A.txt；Chief 8:53 PM 19s「收到，我把任务派给 Recorder-A。」；Recorder-A 两句、Chief 转派那句；Recorder-A「文件已创建…」「classroom-A.txt 已创建：路径 … HIVEBOT-A-OK…」；卡片 1 file changed +1 classroom-A.txt；Chief 8:53 PM 10s「任务完成 ✅ … 13 字节，含行尾换行…」。和 README:62 逐句对得上。画面里有 /tmp/bot-r38-postmerge/demo-run/run-1/home/DS Bot/classroom-A.txt 这个路径（试验目录，不是被测检出的路径）。
  - run/shots/foot/02-plugins.png：设置窗 Plugins 页，「5 installed」，Installed plugins 里 SuperAgent（Hivebot's record-keeping plugin for your Bot tea…）开关开着；和 README:63、07-ui-footprint.txt:6-7 的 R2 对得上。
  - 另外打开看了 02-first-screen-with-key.png：画面是「Hi! I'm Chief. Pick a model for me first…」和 glm-5.3-flash 的按钮，没有 key。
- 第 11、12 步的输出里没有被测检出的路径（/tmp/bot-wt/r38m2 在 11、12 的输出里 0 处）；只在 02-fresh-boot.txt、10-fault-injection.txt 里有（那是被测检出的路径，这两步照旧打印）。
- clone 用时的说明对：这一遍两步都是 https 的公开地址（设了 ACCEPT_CLONE_URL），82.59 秒和 73.79 秒；合并前几遍克隆的是本机检出（1.7 到 1.9 秒）。
- 第 2 条：m26 README:683-687 的第六次复核那一段、合并和回测那一段，和 recheck-6.md 一致（通过、必改 0、不阻塞 1、4 条改到位、B1/B3 两种活法、210 行 29+27+74+73+7、655 行无凭证、13 passed、起止 18:57:37–19:13:03 / 19:17:36–19:39:14）。入库的 reviews/recheck-6.md 和我的文件逐字节相同（52 行）；reviews/recheck6-prompt.md 和 lead 发给我的消息文字相同（2244 字节；只是末尾没有换行，我贴的副本多一个）。
- 第 3 条各文档：
  - work/LOG.md:2986（第六次复核）、:2988（合并）、:2990（合并后的回测）、:2992（又出的错：H-211、H-212）：和记录一致。
  - PLAN.md:116「合并 PR #70 之后…另跑一遍」已勾 [x]，结尾写明合并提交 5b536066 上 14 一致 0 不一致；PLAN.md:115 K-084 一行（未勾）；PLAN.md:69「第 38 轮 83 条（最大编号是 K-084）」，KNOWN-ISSUES 实数 83 行、最大 K-084 ✓。
  - KNOWN-ISSUES.md:30 K-084 行（未修、记着；引 recheck-6.md 和 scope-mut.txt）；:109 第四节那句补了第六次（dc7f6906 上，通过、必改 0、不阻塞 1，记成 K-084）✓。
  - AI-HALLUCINATION-LOG.md:239 H-211（判据写错）、:240 H-212（工具误用）；实数 212 行，分类 事实记错 29 + 结论下早了 27 + 判据写错 75 + 工具误用 74 + 误操作 7 = 212，表头声明的数相同；RELEASE-NOTES「作者的更正」结尾写「共 212 条」✓。
  - RELEASE-NOTES「重跑」那一条（:17）：对着 5b536066 的版本逐处看——
    1. 第六遍：5b536066 写「一致的步骤 14、不一致的步骤 0」，现在「一致的步骤 13、不一致的步骤 1（第 7 步，K-082）」✓（rerun-accept-6 是 13/1）。
    2. 接错的那句：5b536066 里「清单没有在 e95721d1（只改了一行测试）上再跑」插在第七遍句中间、后面没有句号就直接接「最终提交 a592d613…」；现在第七遍句以「（第 7 步 R3 OK）。」结束，那句话挪到第八遍、第九遍之后，「…上再跑。」✓。
    3. 句尾多一句重复的：5b536066 那一条以同一句「清单没有在 e95721d1…上再跑」结尾（全条出现 2 次）；现在只出现 1 次，句尾接的是合并后的回测和「这一条里有三处以前写错…（H-212）」✓。
    - H-212 说的三处都真的在、都改了。
  - ACCEPTANCE.md:103 pytest 行：457 条全过（收集到的条数…整遍在合并之后的主线上跑过：457 passed, 7 subtests passed in 216.62s…）；:106 清单行补了「PR #70 合并之后在 main 的合并提交 5b536066…14 步一致、0 步不一致…m27」✓。
- 第 4 条：两个目录的 SHA256SUMS：m26 列了 860 个（被跟踪的 861 个减去清单自己），没有多的、没有漏的、哈希全对；README「共 859 个文件，另有本页和 SHA256SUMS（860 行）」= 现算。m27 列了 92 个（被跟踪 93 减去清单自己），同样全对；README「共 91 个文件…（92 行）」。m27 的 patches/accept-run.sh 和 m26 归档的那一份逐字节相同（README:11 说「没有再改」）。
- 第 4 条扫描：5b536066..af556adb 新增 2523 行、93 个文件（24 张 png）：没有凭证、带密码的地址；邮箱 0、IP 只有 127.0.0.1；占位 @@…@@ 3 行，都是 patches/ 里生成脚本的默认值（mk27readme.py:132、mk27readme2.py:143 的 `os.environ.get("M27_SHOTS", "@@SHOTS@@")`，注释写着真跑时不许留），渲染出来的 m27 README 里 0 处；个人路径只在 patches/ 和 reviews/ 里（12 行 10 个文件）；七份文档的表都齐；全仓的文档里没有别的占位。
- 第 5 条：三个文档守卫实跑 34 passed in 2.05s。
- PR #71 正文（gh）：base main、head p10-r38-log、1 个提交；没有占位，表齐；说的数（457 passed 216.62s、14 一致 0 不一致、82.59 / 73.79 / 251.5 秒、212 条、83 条）都对。

---

## 结论（第七次复核；对象 5b536066..af556adb，日志 PR #71）

**通过。必改 0 条，不阻塞 2 条。可以合并。**

这一个提交只收证据和补文档，没动代码（6 个文档 + m27 的 93 个文件 + m26 的 2 个）。m27 README 里的数逐个到入库的原始输出里核过，都对；「产品没有变」对（diff 为空）；「24 个提交，含合并提交」对；三张截图自己打开看了，和说明对得上；m26 README 的第六次复核、合并和回测两段和 recheck-6.md 一致，入库的 recheck-6.md 和我的文件逐字节相同；H-212 说的三处错在 5b536066 上都真的在、现在都改了；两个证据目录的 SHA256SUMS 列全了、哈希全对；三个文档守卫 34 passed；新增的行里没有凭证，占位只在生成脚本的默认值里（渲染出来的页面上没有）。

### 不阻塞的 2 条

1. **PR #71 正文写「证据页 m27（70 个原始文件，作者看过 3 张截图）」，这个数对不上。** m27 的 run/ 下是 65 个文件（41 个输出 + 24 张截图），整个 m27 是 93 个文件，哪个都不是 70。建议改成「run/ 下 65 个文件，其中截图 24 张」或者直接不写这个数。
2. **README:61 的「## 截图」那一段，计数句和第一条说明挤在同一行。** 现在是「24 张，都在 run/ 下：…演示的 8 张。- `clean-install-walk/shots/03-chief-opening.png`：…」，第一条说明没有另起一行（在 GitHub 上会和计数句连成一段）；:62、:63 是各自一行的。是 mk27readme 脚本拼接时少了一个换行。

### 核过没问题的（要点见上面的记录）

- m27：summary、01-pytest、05 的 C5、11/12 的 clone 用时和 RESULT 行里的 repo、pytest-main、model-check-main、driver.out 的起止和 Xvfb 0→0。
- 两步 clone 的是公开地址（设了 ACCEPT_CLONE_URL，清单自己不核对，所以看 RESULT 行的 repo = 5b53606）；11、12 的输出里没有被测检出的路径；clone 用时的说明对。
- work/LOG.md 末尾四段、PLAN（:116 已勾、:115 K-084、:69 的 83 条）、KNOWN-ISSUES（:30 K-084、:109 第四节）、幻觉日志（212 行，29 + 27 + 75 + 74 + 7）、RELEASE-NOTES「重跑」的三处改正、ACCEPTANCE 的 pytest 行和清单行。

### 没核的

- 全量、清单、20 单元没有跑，只看了入库的输出。
- 24 张截图只看了 4 张（点名的 3 张加 02-first-screen-with-key）。
- m27 的 patches/ 里那十几个生成脚本没有逐个读，只看了它们渲染出来的 README。
- K-079 说的「带令牌的远程地址 clone 成功时会不会回显地址」仍然没有实测（这一遍用的是不带令牌的公开地址；00-clone.txt 里 git 回显的只有「Cloning into 'Hivebot'...」，没有地址）。

