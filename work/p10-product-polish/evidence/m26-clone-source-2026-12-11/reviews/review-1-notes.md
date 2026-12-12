# PR #70 (p10-r38-clone-source) 只读审查

检出：/tmp/bot-wt/r38-review（detached，头 61fb02bc），区间 08b0d635..61fb02bc（4 个提交：3daccf77、d22d100f、d51fd512、61fb02bc）。

## 进度日志（边审边记）

- 09:2x 建好只读检出，未动 /tmp/bot-wt/r38、r38m、主工作区。

### 2 改法（脚本）初步
- accept.sh:43 默认 CLONE=$REPO（绝对逻辑路径）；:44-49 case；:50 汇总多一行；:82-83 用 env 传给第 11、12 步。
- **发现 F1（待定级）**：scripts/demo/demo-run.sh:104 `mark "D1 取仓库：git clone（$DEMO_CLONE_URL；各遍共用）"` 原样写 clone 地址；accept.sh:83 把 ACCEPT_CLONE_URL（或 $REPO）原样传给它 → out/12-demo.txt 里会有本地路径或带令牌的地址。入库证据已见：m26/rerun-accept/out/12-demo.txt:3 = 「D1 取仓库：git clone（/tmp/bot-wt/r38m；各遍共用）」，README:139 原样引用。accept.sh:12 头注释说「本地路径不写…带着用户名或令牌的地址也不写」只对汇总成立。README:161、143 自己承认了。
- ac1-lib.sh user() 改 "$@"：只有 ac1-walk.sh:45 用多参数；demo-run.sh:92 自己重定义 user()，不受影响；m9 t5-after-download.sh 的 user 是否自有待查。
- accept.sh 不自动比对第 11、12 步克隆到的提交和 repo 那一行（只靠人眼看）。

### 3 测试（我在 /tmp/bot-wt/r38-review 上实跑，d=61fb02bc）
- python3 -m pytest -q scripts/tests/clone_source_test.py engine_pids_test.py verdict_rerun_findings_test.py → 19 passed, 4 subtests passed in 9.06s，rc=0
- 三个文档守卫（evidence_checksums / product_docs_tables / newcomer_docs）→ 32 passed in 1.86s，rc=0
- bash scripts/tests/model_check_test.sh → pass=15 fail=0，rc=0（输出在 /tmp/r38-review/model-check.out）
- 没跑全量 pytest，没跑 wait_window_test.py（按任务书）。
- machine load ~8.7 at start。

### 1 说法对证据（入库文件里逐个找；M=m26-clone-source-2026-12-11）
- 变异 M/mutations/on-d22d100f-mut-r38.txt：合计 27 项 KILLED 27/SURVIVED 0/SKIPPED 0 ✓；基线 19 passed, 4 subtests 9.37s ✓；M00 12 failed, 7 passed, 7.78s ✓；时间 08:06:53–08:11:23（driver.out）✓。
- 全量 M/mutations/on-d22d100f-pytest.txt 404 passed, 4 subtests 213.96s ✓（点数 72×5+48=408）；model-check pass=15 fail=0 ✓。
- 先红后绿 tdd/：red-1 7 failed 0.09s ✓；red-2 3 failed,7 passed 7.07s ✓；green-1 7 failed,133 passed 185.68s ✓；green-2 17 passed 9.11s ✓；green-3 1 failed,181 passed 193.76s ✓；green-4 11 passed 8.72s ✓；guards 32 passed 2.03s ✓。
  - **不对上的一处**：README:43 说 red-1 的「明细在 red-1b-first-version-detail.txt」，但 red-1b 是另一遍：末行 15 failed, 1 passed in 0.14s（用 subTest 的那条父测试记 PASSED、9 个 SUBFAILED，就是 H-190）。两个文件不是同一遍输出。
- 20 单元 M/rerun-soak：08:15:32–08:27:50 ✓；soak.mjs 622 秒 ✓；总耗时 621.4 秒 ✓；20/20 ✓；启动 4 次、轮转 3 次 ✓；暖场 7.1 秒 ✓；负载 6.71→5.04 ✓；Xvfb 0 ✓；正常单元 17 个 file 6.005–25.024 中位 9.006 ✓、total 8.184–26.276 中位 10.317 ✓；单元 11/15/16 开工后 4.1/6.7/6.2 秒、文件 57.6/56.0/54.0 秒 ✓；cleanup 行 ✓；注意 0 行 ✓；全链健康 ✓；轮转第一次被拒、11 秒后重试成功（08:20:06→08:20:17，「10 秒后」是约数）✓。
- 清单 M/rerun-accept/summary.txt：repo d22d100f、dirty 0 ✓；clone 自那一行 ✓；14 步各用时 212/98/18/12/64/30/191/98/42/90/1/113/96/159 ✓；14 一致 0 不一致 ✓；结束时 app=0 engines=0 Xvfb 0 ✓；负载 5.04→6.49 ✓；01 404 passed 211.37s ✓。
- 第 11 步 out/11-clean-install-walk.txt：S0.1 clone 来源：本地检出 ✓、W1a 1.710 秒 ✓、provision 30.95 ✓、出开场 13.62 ✓、合计 91.25 ✓、RESULT repo d22d100f + clone 来源 ✓；steps/00-clone.txt 只有「Cloning into 'Hivebot'... done.」没有路径 ✓。
- 第 12 步 out/12-demo.txt：clone 1.910 秒、提交 d22d100f ✓、148.5 ✓、主路径 52.73 ✓、155.5 ✓；**D1 那一行写着 /tmp/bot-wt/r38m**。
- m25 的 64.96、67.17 秒 ✓（m25 README:31-32）。SHA256SUMS：m1/m3/m15/m24/m25/m26 六个目录 sha256sum -c 全过；m26 113 行 = 112 个文件 + README ✓；截图 24 张（13+3+8）✓；out/ 14 个 ✓。

### 3b 审查者自己的变异（/tmp/r38-review/mutate-review.py、mutate-review-b.py；检出 61fb02bc，五份脚本与测试同 d22d100f；结果 mut-review.txt、mut-review-b.txt；跑完 git status 干净）
21 项：KILLED 17，SURVIVED 3。
- KILLED：R01 令牌那一支排到 http(s) 后面；R03 S0.1 行另写地址；R04 两条结论行写地址；R05 默认值多 .git；R06 repo 取自被克隆的检出（非克隆下来的）；R20 :- 改 -；R23 地址放 $0；R24 地址追加进 00-clone.txt；R07 清单不用 ACCEPT_CLONE_URL；R08 第 12 步拿 $REPO；R09 第 11 步没设时传空串；R10 汇总照写本地路径；R13 引擎 home 不过 readlink；R14 忘拼 /.ds-bot；R15 收之前数全机器；R16「注意」行只剩两个字；R18 收之前的个数写成收之后的。
- SURVIVED R02/R11：带令牌的那一支从 `*://*@*)` 缩成只剩 `https://*@*)`（http://、git://、ssh:// 的令牌地址会原样写）——测试里带令牌的样例只有 https。
- SURVIVED R12：engine-pids.sh 的 `sed -n 's/^DSH_HOME=//p'` 去掉行首锚点（`.*DSH_HOME=`）——替身环境里只有 DSH_HOME 一个变量；真引擎的环境里还有 DS_BOT_USER_DSH_HOME=<home>/.dsh（scripts/engine-host.mjs:51），锚点没被钉住。

### 2 改法（续）
- user() 的调用方：只有 ac1-walk.sh（13 处，除 clone 那一处都是单参数，行为一字不变）和 scripts/demo/demo-run.sh（它 :92 自己重定义 user()，不受影响）；m9 的 t5-after-download.sh 自带 user()。别的测试不调 user()。
- 实跑探针 /tmp/r38-review/walk_probe.py（走查 clone 那几行 + 真 ac1-lib.sh）：
  - 本地路径不存在 → 00-clone.txt 写着 `fatal: repository '/tmp/nowhere here/repo' does not exist`（**clone 失败时本地路径会进 00-clone.txt**；walk.log 只有 rc=128）。
  - 带 user:令牌 的 https 地址失败 → git 自己把用户名令牌去掉：`unable to access 'https://github.com/CrepuscularIRIS/Hivebot/'`；S0.1 行、结论行都是「地址（带着用户名或令牌，不写）」✓。
  - `~/x`、`../x` → 当成字面路径（在模拟机的 home 下解析），git 报 does not exist、W1a FAIL rc=128：不会悄悄克隆错东西。
  - `https://…/r.git?token=FAKE…`（令牌在查询串）→ **原样写进 S0.1 行**，git 的报错也把它写进 00-clone.txt；清单的汇总同理（case 只认 scheme://…@…）。
  - `ssh://git@host/path`（只有用户名）→ 也被当成「带着用户名或令牌」不写（保守，不算错）。
- 汇总多一行：没有任何脚本按行号读 summary.txt（xvfb_reap_test.py:896-901 取末尾 2–3 行；m25 post-merge.sh 只数行数；mk26facts.py 用正则）。
- env AC1_CLONE_URL / env DEMO_CLONE_URL 两处传法正确（都带引号；accept.sh:40 先 cd "$REPO"）。
- engine_pids <home>：want=readlink -f(<home>/.ds-bot)，引擎的 DSH_HOME 也过 readlink -f；engine-host.mjs:30,36,45 给引擎的 DSH_HOME 是 resolve(home)+'/.ds-bot'（绝对路径）。漏数情形：引擎环境里 DSH_HOME 是相对路径（按调用方的 cwd 解析）、DSH_HOME 为空或没有（continue 跳过）、/proc/<pid>/environ 读不到——这些都会让「收之前数到 0」→ 出「注意」，不会被当成干净。
- 「收之前数到 0 只打注意、不判不过」：soak-20.sh:75 的 RESULT 本来就不含 engines 这个数（K-078 原文「只打印，不在 PASS 条件里」），所以注意不进退出码和原设计一致；但只看 RESULT: PASS 的人看不到它（见不阻塞意见）。

### 4 文档和计数
- pytest --collect-only：404 ✓；clone_source 8、engine_pids 4、verdict_rerun_findings 7 ✓。
- KNOWN-ISSUES：77 条、77 个不同编号、最大 K-078 ✓；一 17 行(5 列)、二 19 行(3 列)、三 41 行(3 列)=77 ✓；K-075、K-078 都在三，一里没有 ✓。（基线就有的毛病：:21 K-048 那一行里有没转义的竖直線 `status|off|on`，按 GFM 会被切成 7 格；不是这一轮带进来的。）
- 幻觉日志：行首编号 195 个、最大 H-195 ✓；五类 28+26+68+66+7=195 ✓（判据写错 +3、工具误用 +4 对得上 H-190/191/192 与 H-189/193/194/195）。
- 说它们「未修」的只剩历史记录（work/LOG.md:2890 第 37 轮那一节、m24 的 reviews/、pr-body.md、patches/*.py），都是当时的说法；m24 README 的补记在「（K-075，没修）」标题下和「没做的」里各一条 ✓；m25 README 补记一条 ✓；内容都对（两个修法都在 3daccf77；d22d100f 只动测试和 ACCEPTANCE）。
- 没有按行号读 summary.txt 的脚本。

### 5 K-075 的证据
- 第 11 步：S0.1「clone 来源：本地检出」+ 00-clone.txt 是本地克隆的输出形状（Cloning into 'Hivebot'... done. 没有 remote: 行）+ 1.710 秒 + RESULT repo d22d100f；第 12 步：D1 写着 /tmp/bot-wt/r38m + 1.910 秒 + 「提交 d22d100f」+ RESULT repo d22d100f；汇总头 repo: d22d100f。足以证明克隆到的就是被测提交。
- 清单自己不比对这两步克隆到的提交和汇总头（只靠人读）。
- 1.7/1.9 秒的说明对：本地克隆；m25 README:31-32 是 64.96、67.17 秒。
- 「合并后用公开地址另跑」：写在 accept.sh:12、m26/patches/accept-run.sh:4-5、m26 README:160/165 三处；PLAN、HANDOFF 里没有对应的未勾项（HANDOFF 这一轮没更新，本来就在阶段末更新）。

### 6 不该进公开仓的东西
- 对 08b0d635..HEAD 新增 4475 行做模式扫描：凭证模式只命中假令牌 ghp_NOTAREALSECRET0123456789@example.invalid（red-1b 里 4 处 + README:52 + mk26readme.py 生成稿 1 处）；它 ghp_ 后面 25 个字符（GitHub 的是 36 个），GitHub 自己的密钥扫描/推送保护不会命中，宽松的正则（≥20）会。
- 带用户名密码的地址：只有测试里的假地址和注释里的「https://用户:令牌@主机/…」。
- 个人路径：/home/lingxufeng/bot 新增 6 行，全在 m26/patches/（accept-run.sh:8、soak-b.sh:6、mk26.py:11,88、review-prompt.md 两处），和 K-055 同类（写着 key 文件的位置，不含 key）。
- m26 全目录里没有 key 的值（只有会话 id 和 sha256）；驱动脚本读 app/ui/.env 的那一行不含值。
- 截图看了 6 张（walk 的 02-first-screen-with-key、03-chief-opening；fi/03-wrong-key；foot/02-plugins；demo 的 04-result、after-uninstall-1）：画面上没有 key、令牌、个人信息，和读数对得上（Plugins 页 5 installed、SuperAgent 开关开着；群「You, Chief, Recorder-A」、1 file changed +1；撤销后侧栏没有「SuperAgent 记账」）。其余 18 张没看。
