# recheck-1 — PR #70 (p10-r38-clone-source) 复审笔记（review-r38b）

状态：审完（2026-12-11 14:40）。结论：**通过**；必改 1 条、不阻塞 10 条，全文见文末「结论」一节（第 87 行起）。检出 /tmp/bot-wt/r38-review2 审完已删；脚本和输出留在 /tmp/r38-review2（mut-mine.py、out/）。

- 检出：/tmp/bot-wt/r38-review2（detach 19465ef4）
- 基线：08b0d635

## 过程记录


### 步骤 1：检出与总览（已做）
- worktree 建好：/tmp/bot-wt/r38-review2 @19465ef4；12 个提交；非证据文件改动 25 个（scripts/lib/clone-source.sh 新增、engine-pids.sh、demo-run.sh、fresh_boot_evidence.py、ac1-lib.sh、ac1-walk.sh、accept.sh、soak-20.sh、4 份测试、6 份文档、5 份 SHA256SUMS、m24/m25 README）。
- bash -c 位置参数实测：`bash -c '…' _ URL` → $0=_、$1=URL。走查第 41 行 `user '… git clone "$1" …' _ "$AC1_CLONE_URL"` 的 $1 就是地址（对）；演示第 111 行 `"$CLONE_HOME" "$DEMO_CLONE_URL"` → $1=home、$2=地址（对）。
- 入库的走查输出 m26/rerun-accept-2/out/11-clean-install-walk.txt：W1a clone 成功 1.813 秒；RESULT 行 repo fa85326b；clone 来源：本地检出；运行目录 /tmp/bot-r38k-accept/ac1-run（没有出现被测检出的路径）。

### 步骤 2：脚本改法读后判断（待实测补）
- clone_kind 顺序：① *://*@*（不写）② *://*? 或 #（不写）③ http/https/git/ssh://（原样）④ git@*（原样）⑤ 其余 → 本地检出。空串 → 本地检出。
- accept.sh L88 读最后一行 'RESULT: [A-Z]+ on DS-Bot ' + sed 取「（repo <7-40 hex>」后跟 ；或）；L90 前缀比较；L91 不一致 FAIL_N+1；L99-100 汇总最后两行形状不变。
- 演示 clone 失败：v_abort 在 verdict_label 之前 → RESULT: ABORTED on 演示（无 repo）→ 清单「没读到…不算」，rc=4 已另算一步不一致。
- 演示取不到库：第 82 行 source ac1-lib.sh 里 exit 2，此时 verdict trap 已装（L57）→ RESULT: ABORTED、退出码 4（与 wait-window 缺失同一出口），Xvfb 在 L103 才起 → 什么都没起。


### 步骤 3：基线实跑（/tmp/bot-wt/r38-review2，19465ef4，隔离 HOME/TMPDIR，-p no:cacheprovider，PYTHONDONTWRITEBYTECODE=1）
- pytest 七个文件（clone_source 25、engine_pids 5、verdict_rerun_findings 8、fresh_boot_evidence 66、三个文档守卫 32）= 136 passed, 7 subtests passed in 14.20s，rc=0；输出 /tmp/r38-review2/out/tests-baseline.txt
- model_check_test.sh：pass=15 fail=0，rc=0
- 跑完 git status --porcelain 为空（检出没被弄脏）
- 机器 30 核，负载 ~13（作者的全量在 r38k 上跑）；只跑了上面这些，没跑全量、没跑 wait_window_test.py

### 步骤 4：读后判断（脚本）
- judge_a3 新规则逐个推：人先说+第一句回答带人格 → 仍 FAIL（first_open 在人之后 → opened_before_human=False）；人之前只有一条没文字的 assistant → 仍 FAIL；多段会话任一 FAIL 即 FAIL 不变；开场先于人但无 relay + 人后带人格 → 旧 FAIL、新 SKIP（都不算过，只是标签变了）。会放松的只有一种角上的顺序：人之前 Chief 说过一句别的（不是开场）、人在前、relay 在人之后才投、开场带人格 → 旧 FAIL、新 PASS；新规则不看 relay 是否在人之前（第二锚本来也不看）——写成不阻塞的收紧建议。
- e1de334c 那一遍真会话（mutations/on-e1de334c-a3-diag.txt）：relay@12，开场@18「你好！我是 Chief，你的首席管家 Bot」，人@27，人@56「who are you」，人格@58；旧判据 FAIL。「假 FAIL」站得住。
- 入库对账（已核，均一致）：rerun-2-driver.out（12:56:23 起跑；变异 87/70/0/17 @13:11:36；A3 4 项 @13:11:40；全量 426 passed 222.90s；model_check 15/0；清单 rc=0 @13:36:40；20 单元 rc=0 @13:46:43）；rerun-accept-2/summary.txt（repo fa85326b、dirty 0、14 一致 0 不一致、用时 218/121/25/11/64/30/179/98/42/97/0/111/88/186、核对两行「一致」）；12-demo.txt（D1 写「本地检出」、clone 1.852、提交 fa85326b、176.3、主路径 89.51、183.2）；11 步（1.813/29.18/7.244/83.29）；03（0.29/2.90/2.61）；05（58 秒）；07（注意 0、卡片 3 张）；10（11 项）；rerun-stopped-1（1 failed, 422 passed, 221.62s，漏 reviews/ 9 个文件）；rerun-accept-2-prev（11 一致 1 不一致；08 rc=1 113 秒；evidence A3=FAIL A3-reason=judged）。
- 被测检出路径 /tmp/bot-wt/r38k 在 m26 里出现在：02-fresh-boot.txt、08-fresh-boot-fi.txt、soak 的 fresh-boot.out（安装器打印插件源码路径）+ 变异/全量记录的抬头 + patches + README；走查、演示、汇总里 0 处（README 的说法准确）。
- reviews/README 说 review-1-notes.md 与 /tmp/r38-review/review.md 逐字节相同：入库副本 sha256 前 16 位 fc83ac585c72e12f 对；原件在 /tmp/r38-review/（不许碰的目录），没核。


### 步骤 5：我自己做的变异（/tmp/r38-review2/mut-mine.py，输出 /tmp/r38-review2/out/mut-mine.txt；33 项，改→跑三份测试→按字节还原，跑完检出干净）
- 结果：KILLED 27，SURVIVED 6，SKIPPED 0；基线 38 passed, 7 subtests passed in 11.81s
- 变红（要点）：四类归属 Y01（令牌支要有冒号）、Y02（# 不藏）、Y03（地址原样那一支删了）、Y06（令牌支只剩 https/ssh）；走查 Y08/Y09/Y10/Y11/Y12（失败不收报错、可以写时报错照收、追加不替换、参数写反、条件写反）；演示 Y13（D1 写地址）、Y14/Y15、Y16（成功那一行写地址）、Y18（地址拼进命令串）；清单 Y19（对不上多算）、Y20（没读到不多算）、Y21（设了也核对）、Y22（读第一行）、Y24（HEAD~1）、Y25（只核第 11 步）、Y33（HEAD_SHA 空）；soak Y27/Y28（RESULT 行不带话）、Y29（看错个数）、Y30（字改了）；engine-pids Y31（DSH_HOME 不认行首）、Y32（不按 NUL 拆行）
- 存活 6 项（都是测试没钉住的地方，不是现在的代码有错）：
  - Y04 库 git@* 放宽成 *@*：路径里带 @ 的本地检出会被原样写 —— 18 种地址里没有「路径里带 @」的样例
  - Y05 地址原样那一支少了 ssh://：不带用户名的 ssh://host/path 被说成「本地检出」—— 没有这种样例（结果偏保守，不泄露）
  - Y07 scp 那一支多 deploy@：别的用户名原样写 —— 没有「用户名不是 git 的 scp 写法」的样例
  - Y17 演示脚本 verdict_label 那一行写地址：演示的结论行没有静态断言（走查有）
  - Y23 缩写比较只留一个方向：没有「克隆下来的那份比被测的更长」的用例
  - Y26 accept.sh 最后一行去掉 [ "$FAIL_N" = 0 ]：退出码那一行不在测试取出的片段里（这一行是基线就有的，本 PR 的「对不上多算一步」靠它才变成不通过）
- 入库的变异记录（on-fa85326b-mut-r38b.txt）逐行核：87 = 26 + 21 + 39 + 1；KILLED 70 = 15 + 15 + 39 + 1；SKIPPED 17 = 11 + 6；每一条 KILLED 下面都带着 pytest 的尾行（N failed，N ≥ 1）；17 条 SKIPPED 都是锚点过期（老锚点：走查/清单自己那份 case、汇总头旧措辞、「注意」那一行的旧写法），对照表 17 行都对得上（C07→N07 只是间接：scp 被当成路径后汇总说「本地检出」）


### 步骤 6：脚本逐行核（行号是分支头 19465ef4 的）
- scripts/lib/clone-source.sh:20-28 clone_kind：四条分支的先后对（*://*@* → *://*\?*|*://*\#* → http|https|git|ssh:// → git@* → 其余）。实测 33 种地址：空串、大写协议、//host、ext::、file://、deploy@host:path、路径里带 @ → 都是「本地检出」（不泄露，只是叫法不准）；ssh://git@…、https://a:b:c@…、ssh://u@[::1]:22/r → 不写；带端口、IPv6、.git/ 结尾的 → 原样；https://host/r.git?tok=…、#frag → 不写。**一处和文字对不上**：git@host:path?token=abc、git@host:path#tok=abc 走 git@* 那一支被原样写出来（README、RELEASE-NOTES、K-075 都写「后面带着 ? 或 # 的也不写」；库自己的头注释第 12 行只对协议地址这么写）。scp 写法的 ? # 里放令牌不是真用法，不阻塞。
- clone-source.sh:29-31 clone_failed_note 的文字对（实测：git clone 失败（rc=128）。它的报错不收：里面会带着 clone 的地址（clone 来源：本地检出））。
- 用 git 2.43.0 实测 git 自己的输出：本地路径、file:// 克隆成功只有「Cloning into 'dst'... / done.」，没有地址（K-079 说的「实测不会」对）；失败时本地路径、查询串里的令牌原样在报错里；带用户名:令牌的 https 地址 git 自己去掉了用户名和令牌（头注释第 17-18 行的说法对）。
- 演示脚本实跑（隔离环境、假的 key 变量、DEMO_CLONE_URL=/nonexistent/repo 和 …?token=FAKETOKEN123）：D1 那一行写「本地检出」「地址（后面带着 ? 或 #，不写）」，FAIL 那一行引的是那一句，00-clone.txt 里是那一句，输出里搜不到路径和 FAKETOKEN123；RESULT: ABORTED，rc=4。REPO_SHA 失败时取到的是那一句（00-clone.txt 的最后一行），但 v_abort 直接 exit 4，verdict_label（demo-run.sh:269）走不到，没被用到。
- 演示脚本拿公开地址实跑了一次（不是有意的：第三次探针的 clone 成功了，69 秒）：00-clone.txt 里只有提交号 08b0d63，-q 下 git 成功时不回显地址。已删那份克隆。
- 取不到库：走查 rc=2（ac1-lib.sh:47 的一句）；清单 rc=2（accept.sh:29 的一句，什么都没起）；演示脚本经判定库的出口：RESULT: ABORTED on 演示、rc=4（ac1-lib.sh 的 exit 2 触发 verdict.sh 的 EXIT trap）。三种都非零、都不当通过。
- 地址当位置参数：走查 ac1-walk.sh:41（user '… git clone "$1" Hivebot …' _ "$AC1_CLONE_URL"）；演示 demo-run.sh:111（"$2"）。「失败不收报错」的判断：[ "$rc" = 0 ] || [ "$CLONE_KIND" = "$<地址>" ] || clone_failed_note（走查:42、演示:112）——只有「输出里写的就是地址本身」那两种才留着 git 的报错，条件对。
- 清单 accept.sh:85-94：读的是 out/<步骤>.txt 里 grep -E 'RESULT: [A-Z]+ on DS-Bot ' 的最后一行里的 repo；演示输出里别的 RESULT 行（health 的「RESULT: SuperAgent 就绪」）不会被读进去。**一处不准**：走查的不过行是「RESULT: FAIL (N) on DS-Bot …（repo …）」，括号里的个数让它对不上这个模式 → 被写成「没读到（这一步没有走到带 repo 的结论行），不算」，其实走到了；那一步 rc 不为 0 已经算过一次不一致，结果仍是不过，只是这句话不对。缩写比较 :90 两个方向都有；HEAD_SHA 为空时后半个比较恒真（实际走不到：克隆会先失败）。FAIL_N 多算之后最后两行（结束时 / 和期望一致）形状不变；位置在 12 步之后、X1 之前，对。最后一行 :100 [ "$FAIL_N" = 0 ] && … 不在测试取出的片段里。
- soak-20.sh:65 ENG_NOTE、:77-78 两种 RESULT 行都带；数到引擎时 ENG_NOTE 为空，RESULT 行一个字没变。
- 行号：ac1-walk.sh:37-42、45、154-155；demo-run.sh:105-115、269；accept.sh:29、80-100；soak-20.sh:61-66、77-78；engine-pids.sh:14-20。

### 步骤 7：上一位审查者的笔记（reviews/review-1-notes.md，70 行；入库副本 sha256 前 16 位 fc83ac585c72e12f）
- 它写下、返修处置了的：F1 演示 D1 写地址（L11）→ 改了；存活 3 项 R02/R11/R12（L36-37）→ 测试补了，重做的 N02/N38 和 R12 都红；clone 失败地址进输出（L42、L45）→ 改了；清单不比对（L13、L61）→ 改了；README:43 对不上（L26）→ 改了；ssh://git@（L46）→ 头注释写明；RESULT 行看不到注意（L50）→ 带话了；K-048 的竖线（L54）→ 这一轮已经转义（status\|off\|on），不用再改；patches/ 个人路径（L68）→ 没动，我同意（K-055 同类，写的是 key 文件的位置不是 key；现在 m26/patches 里是 10 行）。
- 没处置的一条：L63「合并后用公开地址另跑」在 PLAN、HANDOFF 里没有对应的未勾项——现在 PLAN 里也没有（只有 README「没做的」说另存 m27）。不阻塞。
- reviews/README.md 的说明准：没写结论这件事说清了（L3）；7 条发现和笔记对得上；「17 项：变红 13、存活 3、跳过 1」「第二批 4 项全红」「27 项全红」和三份记录一致。「和 /tmp/r38-review/review.md 逐字节相同」没核（那个目录不许碰）。

### 步骤 8：文档和证据
- 占位符（分支头里还留着，合并前必须填）：docs-public/RELEASE-NOTES.md:13 @@RN_RECHECK@@；docs/product/ACCEPTANCE.md:7 @@AC_RECHECK@@；docs/product/KNOWN-ISSUES.md:105 @@KI_RECHECK@@；work/LOG.md:2934 @@LOG_RECHECK@@；m26 README.md:345 @@RECHECK@@；m26/patches/recheck-prompt.md:10 @@WT_CMD@@。
- 计数：KNOWN-ISSUES 实际 79 行（一 18、二 19、三 42；最大编号 K-080；基线 77）；PLAN §2 写「第 38 轮仍 77 条」，不对。幻觉日志：判据写错 65→70、工具误用 62→68、共 199 条，和 H-189 到 H-199 的分类对得上。ACCEPTANCE 的 pytest 行 426 条，列出的文件条数对（没列 fresh_boot_evidence_test.py 的 66 条，守卫不查它）。
- m26 README:382 说「共 260 个文件…（261 行）」，实际 263 个文件、SHA256SUMS 262 行。
- README 的数逐个到入库文件里找，对得上的：rerun-2-driver.out（12:56:23 起跑；变异 87/70/0/17 @13:11:36；A3 4 项 @13:11:40；全量 426 passed 222.90s；model_check 15/0；清单 @13:36:40；20 单元 @13:46:43）；清单 14 步的用时 218/121/25/11/64/30/179/98/42/97/0/111/88/186 和各步读数；20 单元（soak.json 复算：正常单元 17 个，结果文件 5.002–12.01 中位 6.001，总耗时 6.214–21.366 中位 13.313；启动 4 次、轮转 3 次；500 秒）；先红后绿 12 个文件的尾行；三遍全量 404/423/426、model_check 三个 15/0；A3 变异 4 项（红 5/1/2/4 条）；重判旧 FAIL 新 PASS；rerun-stopped-1 的 1 failed, 422 passed, 221.62s。
- 入库里读不到的：work/LOG.md 和 README 里 K-080 的三个时刻 12:43:29、12:43:31、12:44:23（会话文件在 /tmp/bot-r38i-accept，不许碰；a3-diag.txt 只有顺序没有时刻）；第一遍清单「停在第 1 步」的输出（只收了驱动和全量尾部）；第三遍的 A3 变异文件抬头写死「被测提交 e1de334c + 本提交的改动」（mutate-a3.py 里写死的字样）。
- 两遍变异记录（on-e1de334c 和 on-fa85326b 的 mut-r38b）状态逐行相同，只有 D01、E01 红的条数差 1（4 对 3、3 对 2）——测试自己注明机器上别的引擎也会被数进去，和当时机器上有没有别的引擎有关，不影响变红。
- 凭证/隐私扫描（08b0d635..19465ef4 新增 9624 行，不含 png）：没有密钥、JWT、LITELLM_MASTER_KEY 的值、带密码的真地址；邮箱只有 example.invalid 和 git@github.com；IP 只有 127.0.0.1。假令牌 ghp_NOTAREALSECRET0123456789 在 8 个文件 12 行：red-1b 4、README.md 1、review-1-notes.md 1（README:82 说明了这 5 处），另外 patches/mk26readme.py、patches/review-prompt.md、patches/recheck-prompt.md 各 1 处没说明（AI-HALLUCINATION-LOG、docs-r38.py、scan-staged.py 里只是 ghp_ 这个前缀）。一眼假：NOTAREALSECRET、.invalid 域名、ghp_ 后 25 位（真的 36 位）。
- 个人路径 /home/lingxufeng/bot 新增 11 行 7 个文件：m26/patches/accept-run.sh、soak-b.sh、mk26.py、mk26b.py（读 app/ui/.env 是为了按值查证据里有没有 key，不落盘）、review-prompt.md、recheck-prompt.md、reviews/review-1-notes.md。同意不阻塞。
- 截图看了 rerun-accept-2 的 4 张：clean-install-walk/shots/03-chief-opening.png（1:33 PM，英语开场「Hi! I'm Chief, your Bot team's Chief of Staff…」对得上）、demo/run-1/main-path/shots/04-result.png（You, Chief, Recorder-A；1 file changed +1；Chief 1:36 PM 的话对得上；画面里的路径是运行目录 /tmp/bot-r38k-accept/…，不是被测检出）、shots/fi/03-wrong-key.png（「No connected db.」对得上，没有 key）、shots/crash/03-paused-delegation.png（#W2 Paused delegation，Cancel / View chat / Continue）。画面上没有不该出现的东西。两批各 24 张（13+3+8）。


### 步骤 9：入库变异记录的复跑（作者的 patches/mutate-r38b.py 原样在我的检出 19465ef4 上跑，/tmp/r38-review2/out/mut-r38b-mine.txt）
- 结果：合计 87 项：KILLED 70，SURVIVED 0，SKIPPED 17，脚本 rc=0；基线 38 passed, 7 subtests passed in 10.62s；跑完检出干净（git status --porcelain 0 行）
- 和入库的 on-fa85326b-mut-r38b.txt 逐行比（去掉抬头和用时）：KILLED/SKIPPED 的每一行都相同；只有 D01、E01 红的条数各少 1（我 3、2；入库第三遍 4、3；第二遍 e1de334c 也是 3、2）——engine_pids_test.py:78 自己注明机器上别的引擎也会被数进去，和当时机器上有没有别的引擎有关，不影响变红与否
- 70 条 KILLED 下面都是「N failed」，没有「改了但测试没红」被记成变红的
- 17 条 SKIPPED 的老锚点在现在的文件里：16 条对上 0 处，R04 对上 3 处（应 2 处）——都是写法变了；和对照表的 17 行一一对应（C07 → N07/N31 是间接的：scp 被当成路径后汇总说「本地检出」）

---

## 结论（review-r38b，2026-12-11 13:55–14:40；游离检出 /tmp/bot-wt/r38-review2 = 19465ef4，审完已删）

**通过。** 返修改得对，没有带进新错：演示脚本 D1 那一行和失败时的 git 报错不再带地址，「怎么称呼 clone 的地址」三份脚本只留库这一份，清单结尾自己核对两步克隆到的提交，20 单元的 RESULT 行带话；开场判据（K-080）的改法站得住，几种「真的迟到的开场」仍然是 FAIL。合并前只有一件必须做的事：把留给这次复核的 6 处占位符填上（那是流程里等结论的一步，不是返修的错）。必改 1 条，不阻塞 10 条。

### 必改（1 条，合并前）
1. **占位符还没填**：docs-public/RELEASE-NOTES.md:13 `@@RN_RECHECK@@`、docs/product/ACCEPTANCE.md:7 `@@AC_RECHECK@@`、docs/product/KNOWN-ISSUES.md:105 `@@KI_RECHECK@@`、work/LOG.md:2934 `@@LOG_RECHECK@@`、m26 README.md:345 `@@RECHECK@@`，另加 m26/patches/recheck-prompt.md:10 的 `@@WT_CMD@@`（入库的任务书里还是占位符，和我收到的不一样）。带着占位符合并，公开文档里就是六处没写完的句子。证据：`git grep -n '@@[A-Z_]*@@' 19465ef4`。

### 不阻塞（10 条）
1. **清单的核对读不到走查的不过行**。accept.sh:88 的模式是 `RESULT: [A-Z]+ on DS-Bot `，而走查的不过行是 `RESULT: FAIL (N) on DS-Bot …（repo …）`（ac1-walk.sh:155），括号里的个数让它对不上。实测：`printf 'RESULT: FAIL (3) on DS-Bot 0.4.7（repo 1234567；…）' | grep -E 'RESULT: [A-Z]+ on DS-Bot '` 没有输出 → 这一步被写成「没读到（这一步没有走到带 repo 的结论行），不算」，其实走到了。结果仍是不过（rc 已经算过一次不一致），只是这句话不对、测了别的提交这一步不多算。建议放宽成 `RESULT: [A-Z]+( \(([0-9]+)\))? on DS-Bot ` 并加一条用例。同一处 :90：HEAD_SHA 为空时后半个比较恒真（`[ "${GOT:0:0}" = "" ]`）；实际走不到（克隆会先失败），加一句 `[ -n "$HEAD_SHA" ]` 更稳。
2. **scp 写法带着 ? 或 # 时被原样写**，和「后面带着 ? 或 # 的也不写」对不上（docs-public/RELEASE-NOTES.md:7、docs/product/KNOWN-ISSUES.md:97、work/LOG.md:2924 都是一般说法；库自己的头注释 clone-source.sh:12 只对协议地址这么说）。实测 `clone_kind 'git@host:org/repo.git?token=abc'` → 原样输出。scp 写法的 ? # 里放令牌不是真用法；把 `git@*\?*|git@*\#*` 并进 :23，或者把三处文字改准。
3. **测试没钉住的 6 处**（我的 33 项变异里存活 6 项，/tmp/r38-review2/out/mut-mine.txt）：
   - clone-source.sh:25 `git@*` 放宽成 `*@*`：路径里带 @ 的本地检出会被原样写——18 种地址里加一个路径带 @ 的（如 /tmp/nowhere/repo@v1）；
   - 同一支多一个 `deploy@`：别的用户名被原样写——加一个 `deploy@host:o/r.git`（现在归「本地检出」，不泄露）；
   - :24 少了 `ssh://*`：不带用户名的 ssh:// 地址被说成「本地检出」——加一个 `ssh://host/o/r.git`；
   - demo-run.sh:269 的 verdict_label 里写地址：演示的结论行没有静态断言（走查有，clone_source_test.py:290）；
   - accept.sh:90 缩写比较只留一个方向：加一个「克隆下来的那份比被测的更长」的用例（clone_source_test.py:468 旁边）；
   - accept.sh:100 去掉 `[ "$FAIL_N" = 0 ] `：退出码那一行不在测试取出的片段里（基线就有的行，本 PR 的「对不上多算一步」靠它才变成不通过）。
4. **PLAN 的条数不对**：work/p10-product-polish/PLAN.md:69 写「第 38 轮仍 77 条」，实际 79 行（一 18、二 19、三 42；最大编号 K-080；K-079、K-080 是这一轮新增的）。
5. **m26 的文件数不对**：m26 README.md:382 写「共 260 个文件…（261 行）」，实际 263 个文件、SHA256SUMS 262 行。
6. **假令牌的说明不全**：m26 README.md:82 说了 red-1b 的 4 处和 review-1-notes.md 的 1 处；patches/mk26readme.py、patches/review-prompt.md、patches/recheck-prompt.md 里各还有 1 处 `ghp_NOTAREALSECRET0123456789` 没说（全仓 8 个文件 12 行带 ghp_，其中 AI-HALLUCINATION-LOG、docs-r38.py、scan-staged.py 的 3 行只是 `ghp_` 这个前缀）。判断上够用：一眼假（NOTAREALSECRET、.invalid 域名、ghp_ 后 25 位而真的 36 位），GitHub 的密钥扫描模式不会命中；补三个文件名就行。
7. **A3 变异文件的抬头不准**：mutations/on-fa85326b-mut-a3.txt 第一行写「被测提交 e1de334c + 本提交的改动」，是 patches/mutate-a3.py:24 里写死的字样；第三遍（rerun-2-driver.out，13:11:40）在 r38k 上跑出来还是这一句。内容应是第三遍的，但从入库文件分不出来。
8. **上一位审查者的一条备注没有处置**：reviews/review-1-notes.md:63「合并后用公开地址另跑」在 PLAN、HANDOFF 里没有对应的未勾项；现在 PLAN 里也没有（只在 README「没做的」里说另存 m27）。
9. **judge_a3 有一种角上的顺序比原来松**：人之前 Chief 说过一句不带人格字样的话（不是开场）、人在前、带人格的开场在人之后才到——旧判据 FAIL，新判据交给第二锚，而第二锚的「开口」不要求是开场，会判 PASS。真会话里没见过这种顺序（README「没做的」也写了没有「人先说话、开场迟到」的真会话文件）。要收紧：人之前那句要紧跟在 kickoff relay 之后。
10. **两遍变异记录红的条数差 1**（on-e1de334c 和 on-fa85326b 的 D01、E01）：测试自己注明机器上别的引擎也会被数进去（engine_pids_test.py:78），和机器状态有关，不影响变红与否；记一笔，免得下次对数时再查一遍。

### 核过没问题的
- 基线（19465ef4，隔离 HOME/TMPDIR）：三个文件加 fresh_boot_evidence_test 和三个文档守卫 136 passed, 7 subtests passed in 14.20s；model_check_test.sh pass=15 fail=0。
- **开场判据（第 0 项）**：人先说话、第一句回答才带人格字样 → 仍 FAIL；人之前只有一条没有文字的 assistant 消息 → 仍 FAIL；多段会话任一段 FAIL 即 FAIL 没变；开场先于人但没有 kickoff relay → 旧 FAIL、新 SKIP（都不算过）。入库的 66 条和 4 项变异（J01 到 J04，各红 5、1、2、4 条）对得上；e1de334c 那一遍的真会话顺序（a3-diag.txt：relay → 开场「你好！我是 Chief，你的首席管家 Bot」→ 人 → 「who are you」→ 人格字样）确实是假 FAIL；「以前没撞上是因为开场里恰好带着这几个字」说得通（旧判据一见到人之前的人格字样就返回 PASS）。
- clone_kind 四条分支的先后（clone-source.sh:22-26）；33 种地址实测，没有会被原样写出来又带用户名、令牌、路径的；只有协议地址不带 @ ? # 的和 git@ 开头的原样，其余一律不写。clone_failed_note 的文字对（:30）。
- 取库（ac1-lib.sh:47、accept.sh:29）：两个函数都要认；取不到时走查 rc=2、清单 rc=2、演示脚本 RESULT: ABORTED rc=4（经 verdict.sh 的 EXIT trap），都没有起任何东西。
- 地址当位置参数（ac1-walk.sh:41、demo-run.sh:111）；「失败不收报错」的条件（:42、:112）只在「输出里写的就是地址本身」时留着 git 的报错。成功时收下来的输出：本地检出、file:// 只有「Cloning into… done.」，我另拿公开 https 地址实跑了一次（69 秒，-q）只有提交号——没有地址；K-079 的说法准（带令牌的远程地址确实没实测，我也没测）。失败时：本地路径、查询串里的令牌在 git 2.43.0 的报错里原样出现（所以要换掉），用户名和令牌 git 自己去掉——头注释 :17-18 对。演示脚本实跑两种失败：输出里搜不到路径和假令牌；REPO_SHA 失败时取到的是那一句，但 v_abort 直接 exit 4，:269 走不到。
- 清单的核对（accept.sh:85-94）：读的是各步输出里最后一行带 repo 的 RESULT（演示输出里别的 RESULT 行不会被读进去）；缩写比较两个方向都有；核对的两行在第 12 步之后、「结束时」之前，最后两行的形状不变；对不上多算、没读到不多算、设了 ACCEPT_CLONE_URL 不比、读最后一行——四条我的变异都红。
- soak-20.sh:65、:77-78：两种 RESULT 行都带话；数到引擎时 RESULT 行一个字没变。
- 测试守得住：我的 33 项 27 红（重点项全红：四类归属、失败不收报错、可以写时报错照收、D1 不写地址、清单四条、RESULT 行带话、DSH_HOME 认行首）；作者的 87 项在 19465ef4 上复跑，逐行和入库的一致（70/0/17），17 条跳过的老锚点确实过期，对照表 17 行都对。
- 上一位审查者的笔记：F1、存活 3 项、失败时地址进输出、清单不比对、README:43、ssh://git@、RESULT 行看不到注意、K-048 的竖线——都处置了；K-048 的竖线在分支头已经转义（KNOWN-ISSUES.md:21 `status\|off\|on`），不用再改；patches/ 里的个人路径同意不改（K-055 同类，写的是 key 文件的位置，不是 key）。reviews/README.md 对「没有写结论」说清了，7 条发现和笔记对得上。
- 说法对证据：README 各节、ACCEPTANCE、RELEASE-NOTES、KNOWN-ISSUES 四行、work/LOG.md 最后一节、PLAN §6 四条里的数，逐个到入库文件里找，都对得上（变异 87/70/0/17、全量 404/423/426、model_check 15/0、清单 14 步的用时和读数、两步克隆到的提交 fa85326b、20 单元的 20/20、500 秒、5.002–12.01 秒等是 soak.json 复算的、先红后绿 12 个尾行、A3 变异 4 项、重判旧 FAIL 新 PASS、第一遍 1 failed, 422 passed）。
- K-075 的证据够：清单自己核对的两行「第 11-clean-install-walk 步克隆到的提交：fa85326b；被测的提交：fa85326b；一致」「第 12-demo …一致」，第 11、12 步的 RESULT 行 repo fa85326b，两份 00-clone.txt 里没有路径；第 11、12 步、汇总、演示和走查的输出里被测检出的路径 0 处（第一批同一行写的是 /tmp/bot-wt/r38m）。clone 用时的说明对（本地检出 1.8 秒；公开仓库 60 多秒，我自己量到 69 秒）。
- 不该进公开仓的东西：新增 9624 行（不含 png）模式扫描加看内容——没有密钥、JWT、LITELLM_MASTER_KEY 的值、带密码的真地址；邮箱只有 example.invalid 和 git@github.com；IP 只有 127.0.0.1；个人路径 11 行 7 个文件，都在 m26/patches 和审查者笔记里。截图看了 4 张（rerun-accept-2 的走查开场、演示结果、错 key 的卡片、暂停的委派），画面上没有不该出现的东西，和读数对得上。

### 没核的
- 全量 pytest、wait_window_test.py（按要求没跑）；20 单元和入库的清单没有重跑，只读了入库的输出。
- review-1-notes.md 和 /tmp/r38-review/review.md 逐字节相同（那个目录不许碰），只核了入库副本的 sha256 前 16 位。
- K-080 的三个时刻（12:43:29、12:43:31、12:44:23）：会话文件在 /tmp/bot-r38i-accept，不许碰；入库的 a3-diag.txt 只有顺序没有时刻。
- 远程、带令牌的地址 clone 成功时 git 的输出（K-079 仍未实测）。
- 其余 44 张截图没看；png 没法做模式扫描。
- 第一遍（8bbd5bc7）清单停在第 1 步的输出没有收，只看到驱动的记录。
- 第三遍的 A3 变异文件是哪一遍的输出（抬头写死，分不出来）。

### 怎么做的
游离检出 /tmp/bot-wt/r38-review2（19465ef4），隔离 HOME=/tmp/r38-review2/home、TMPDIR=/tmp/r38-review2/tmp，pytest 用 -p no:cacheprovider 和 PYTHONDONTWRITEBYTECODE=1；跑完检出干净。脚本和输出：/tmp/r38-review2/mut-mine.py、out/tests-baseline.txt、out/mut-mine.txt、out/mut-r38b-mine.txt、out/pr.diff（新增行的 diff）、out/added.txt、nolib-probe.sh、nolib-probe2.sh、out/nolib-*.txt、out/demo-fail-*.txt。

