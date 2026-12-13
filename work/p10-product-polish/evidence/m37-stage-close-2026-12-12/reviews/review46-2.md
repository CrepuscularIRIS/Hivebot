通过；阻塞 0 条、不阻塞 10 条。

复查对象：PR #80 的第二个提交 0a080610（ba8a23b7..0a080610，60 个文件，+1946/−194）。只核 review46-1 九条的处置和有没有改出新错；本报告的不阻塞项编号用 C（区别于 review46-1 的 B）。实验都在我自己开的克隆 /tmp/r45-review/clone（--shared，已切到 0a080610）和导出树 /tmp/r45-review/t-0a08 里做；只读检出 /tmp/bot-wt/r46-review 审前审后 `git status --short` 都是 0 行，HEAD 0a080610。

## 一、九条处置的核对

| review46-1 | 处置 | 核对 |
|---|---|---|
| B1 守卫范围窄 | 部分属实 | 守卫放宽是真的、表是对的（见下）；但连带的一处没改（C5），「都有人管」还是说满了（C7） |
| B2 m37 漏三个目录 | 属实 | README:154、k086-regen.sh:4–5、verify-r43.sh:4 都写了 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run；放宽后的守卫下 m37 的 `undisclosed` 是 `{}` |
| B3「误报 4 页」 | 属实 | 五处都改：m37 README:44、GUARD:30 和 :123、H-286（:314）、work/LOG.md:3200、新记 H-289；提交说明 msg-r45a.txt 没回改，LOG:3206 和 3b 节都带了这句。数对：73 = 58 + 15，m26 4 + m27 1 + m28 2 + m29 1 + m30 3 = 11 |
| B4「Xvfb 0」 | 属实 | LOG:3196 改成「检出干净（这一句原来还有「Xvfb 0」，没有出处…H-290）」；m37 README 里没有「Xvfb 0」了；H-290 记了 |
| B5 ACCEPTANCE 先写 483 全过 | 属实 | ACCEPTANCE.md:105 行首和「整遍跑过的十五次」第一条都是 ba8a23b7 的 `483 passed, 11 subtests passed in 217.19s (0:03:37)`，指到 m37 的 `premerge/pytest.txt`；这份文件和 /tmp/r45-run/premerge80/pytest.txt 逐字节相同，头行写着 ba8a23b7、游离检出 /tmp/bot-wt/r46pm80、18:49:45 起跑；四个文档守卫在 0a080610 上 42 passed（我跑的） |
| B6 清单半句 | 属实 | LOG:3196、RELEASE-NOTES.md:11、m37 README:22 都带了「带清单的一共 48 个，其余由 evidence_checksums_test.py 管」；`test_every_manifest_verifies_inside_its_own_directory` 在 evidence_checksums_test.py:45 |
| B7 K-054 过时 | 属实 | KNOWN-ISSUES.md:24 和 PLAN.md:165 都加了「c246752e 起 A4.1 在停引擎之前先等 worker 接的第一件委派做完，最多 120 秒；整个 home 安静仍靠 settle-home.sh」；A4.1 是 40 次乘 3 秒（fresh-boot.sh:259–271），第一回合核过 |
| B8 版本行停在 b9d13f2a | 部分属实 | ACCEPTANCE.md:5 加了说明，等 PR #80 合并再换提交号——这半句合理；但同一句里「表里每一行各自的提交号写在证据列里」不属实（C4） |
| B9-1 两份 mk25.py | 属实 | m37 README:54–55 已是 `m24/mk25.py`、`m25/mk25.py` |
| B9-2 PLAN 两行 | 部分属实 | 快进目标改对了（PLAN.md:120：改成 PR #80 的合并提交，主线现在是 f86ad56a；origin/main 确是 f86ad56a）；K-055 的数照抄了我第一份里的 64 行、61 个文件，这个数按登记的数法重数对不上（C6，是我先错的） |
| B9-3 四份 mk 的退出码 | 属实 | 我在克隆里重做：干净时四份 rc=0「这一页和重出来的一样」；给 README 加一行后 mk30/mk32/mk33/mk34 都是 rc=1「这一页和重出来的不一样（…）」；还原后 rc=0。和入库的 tdd/exit-before.out（四份 rc=0「这一页写了」）、exit-after.out（四份 rc=1）逐行一致；/tmp/r39-run/mk30.py、/tmp/r42-run/mk32.py、/tmp/r43-run/mk33.py、/tmp/r43-run/mk34.py 四份原件都带了新句子，和树里入库的逐字节相同 |

守卫本身（任务书第 1、9 项）：
- 用 0a080610 的守卫算 `gaps()`：6 页 53 处（m23 3、m24 9、m25 5、m26 24、m27 3、m28 9），和 `KNOWN_GAPS` 逐项相同（`test_known_gaps_match_the_tree_exactly` 过）；`pages_with_scripts` 33 页；m37 自己 `undisclosed == {}`。五个测试 `5 passed`。
- 把新测试原样放到 ba8a23b7 的树上跑（克隆切到 ba8a23b7、只盖这一份测试文件）：`2 failed, 3 passed in 0.19s`，红的是「最新的两页」（m35 的 `{'bot-demo-047': ['accept-run.sh']}`）和「表外的页」（m22 rerun2.sh、m35 accept-run.sh、m7 negmatrix.sh、m8 eval-049.sh 两处）；`gaps()` 10 页 58 处 = 53 + 1 + 1 + 1 + 2。和入库的 `tdd/scope2-red-on-ba8a23b7.out`、README 3b 节的数一致。
- 只认四类名字时的 16 页（m20、m23 到 m37）：对（ba8a23b7 的旧守卫算出来也是这 16 页）。
- 四页补的句子逐条对脚本：m22 的 rerun2.sh:12 `ln -sfn /tmp/bot-demo-047/squashfs-root "$SOAK/squashfs-root"`、:21 演示用 /tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage；m35 的 patches/accept-run.sh:17–18 写死 /tmp/bot-demo-047 的 AppImage 和 squashfs-root（README:189 那条命令跑的 post-merge-77.sh:45 调它）；m7 的 scripts/negmatrix.sh:17 `N=/tmp/negmatrix-nope; rm -rf "$N"; mkdir -p "$N"`，:33、:57 又各 rm -rf 一次；m8 的 scripts/eval-049.sh:4 `SRC=/tmp/bot-demo-049; T=/tmp/dsbot-trial-049`、:21 用 /tmp/bot-demo-047/squashfs-root/…/node。都属实。
- 跳注释行、通配、mktemp 模板和前后界（`written()` 的 `(?![A-Za-z0-9_.+-])`）照 docstring 做了；造假页的测试里三步新断言都在。第一版查法、13 页 73 处的说明和 H-286、H-289 一致。

文档集：
- 幻觉日志 294 行，分类 69、27、93、97、8，和表头相同（我数的）；新增 H-289 到 H-294 六条 = 3 + 1 + 2。
- KNOWN-ISSUES 85 行（17、20、48，最大编号 K-086），和 PLAN 文档表新加的「第 43 到 45 轮 85 条」、STAGE-REPORT 的数相同。
- work/LEARNINGS.md：去掉的是 `<<<<<<< HEAD`、`=======`、`>>>>>>> feat/T32` 三行标记和 feat/T32 那边重复的一条「变异刀前本体必须先提交」；保留的是 HEAD 那一节「## 2026-11-07（T32b 返修）」及其后四条，没有丢内容。全树再没有成对的冲突标记（见「顺带看到的」第 1 条）。
- 阶段报告和交接：原稿 /tmp/r45-manager/STAGE-REPORT.md 207 行、HANDOFF.md 151 行，入库的 210 行、152 行，和 LOG:3208 说的一样。作者的改动只在 diff 的那些行：两份开头的「作者的更正」、§3.2 三行读数（483 passed、42 passed，指到 m37 的 premerge/，和原件一致）、§5 末尾的处置、§6 轮数、HANDOFF 的 PR #80 / goal / 测试 / 待办 1、8 条。PR #80 开着（我用 gh 查：OPEN，head 0a080610）、PR #29 开着没合并（OPEN，标题「Hivebot MVP1 交付：Windows 11 安装与群聊实测…」）、classroom/START-HERE.md 不在树上（`git ls-tree` 0 个）——「那个文件在 PR #29 里，没并进主线」属实；经理原意（ACCEPTANCE.md:29、m1 的 README 和两个脚本还引它）没被改错，ACCEPTANCE 那一处加了说明，另外三处说明是历史记录、不动，和 §7 第 9 条一致。PLAN 基座行「M1 的技术项大多已打勾，出口里的独立审查那一项还没勾」对（PLAN.md:79–94 是 [x]，:82 是 [ ]）。
- 抽了 STAGE-REPORT 引的行号：ACCEPTANCE.md:105、:29、:21、:80，LOG.md:3198、:3178，PLAN.md:3、:69、:83、:133、:9–16，RELEASE-NOTES.md:13，m37 README 的 2b 表都对；两处因为这个提交自己的改动指歪了（C10）。
- m37 的文件表「59 个文件，另有本页和 SHA256SUMS」：目录里 61 个文件，`sha256sum -c` rc=0；reviews/review46-1.md 134 行、sha256 前 16 位 878d619f20531ce5，和 /tmp/r45-run、我草稿目录里的是同一份；premerge/ 六份和 /tmp/r45-run/premerge80/ 的原件逐字节相同；tdd/exit-after.out、scope2-red-on-ba8a23b7.out、m35-regen.out 和 /tmp/r45-run/tdd/ 的相同。

## 二、不阻塞（10 条）

**C1 阶段报告的「作者的更正」点错了三个目录名。** `work/p10-product-polish/STAGE-REPORT-2026-12-12.md:87`：「证据目录一共 51 个，另 3 个（base-eval、product-audit、product-audit-047）是清点报告、没有清单」。实测：51 个目录里带 SHA256SUMS 的 48 个，没有清单的三个是 `base-eval-2026-12-08`、`m1-permissions-2026-12-08`、`product-audit-2026-12-08`；`product-audit-047-2026-12-08` 有清单（REPORT.md、SHA256SUMS、shots）。没有 README 的三个才是 base-eval、product-audit、product-audit-047（:88 那一行是对的）；m1-permissions 有 README、没有清单，也不是清点报告。证据：
```
$ cd t-0a08/work/p10-product-polish/evidence; for d in */; do [ -f "$d/SHA256SUMS" ] || echo "no sums: $d"; done
no sums: base-eval-2026-12-08
no sums: m1-permissions-2026-12-08
no sums: product-audit-2026-12-08
```
建议：:87 改成「另 3 个（base-eval、m1-permissions、product-audit）没有清单」。

**C2 m37 README 第 10 行的加法错了：这是这个提交改出来的。** `work/p10-product-polish/evidence/m37-stage-close-2026-12-12/README.md:10` 写「相对 f095e31f 改了 40 个文件 = m36 32 + m35 0 + 六个文档 6」，32 + 0 + 6 = 38。ba8a23b7 时这里是「m35 2」，同目录 `merge.txt:11` 和 `work/LOG.md:3194` 仍是「m35 2」。成因在 `patches/mk37.py`：:73 算出 NM35 = 2（merge.txt 用的是它），:211 又写 `NM35 = len([...]) if False else 0` 把它盖成 0，:233 写 README 这一行时用的是 0。建议：:211 换个变量名（那一行本来就是死的），重出 m37；提交之前 grep 一遍「m35 0」。

**C3 守卫的说明里留着一个没填的占位。** `scripts/tests/evidence_readme_sources_test.py:27`：「第二个提交把范围放宽成上面这样：__SCOPE2__」。/__SCOPE2__/ 在 /tmp/r45-run 里只出现在 `patch-test2.py:32`，patch-test2b.py、patch-test2c.py 都没有替换它；树里就是这句。建议：补上那一句（现在的 docstring :9–18 已经写了范围，可以只删占位），这个提交说明里说一声。

**C4 ACCEPTANCE 表头新加的说明有一半不属实。** `docs/product/ACCEPTANCE.md:5`：「表里每一行各自的提交号写在证据列里」。总表 10 行里带提交号的只有 AC-1（e30948cd）、AC-2（a6e2ed46）、AC-6（4990d772、3f8b263c）、AC-8（1f3f874c）、AC-10（在「复跑人」一列）；AC-3、AC-4、AC-5、AC-7、AC-9 整行没有提交号，证据列只有目录名。建议：改成「有的行在证据或复跑人一列写了提交号，其余行要看证据页」，或者给这五行补上。

**C5 PLAN 的 K-086 行还写着守卫没有的那一支。** `work/p10-product-polish/PLAN.md:123`：「README 的「复现」一节必须写到，或者脚本对它有回退」。守卫的说明 `:13–14` 和 m37 README:84 都写的是「有回退的页也要写到」。review46-1 的 B1 点过这一处，这个提交在同一行后面加了「第二个提交…把范围放宽」却没改这半句，LOG:3206 和 3b 节也没把它列进「没改的」。建议：删掉「或者脚本对它有回退」那半句。

**C6 K-055 的数：PLAN 照抄了我第一份审查里的错数。** `work/p10-product-polish/PLAN.md:166` 现在写「第 39 轮按同一数法 61 行、59 个文件；第 45 轮只读审查数的是 64 行、61 个文件，连 patches/ 一起」。我在 ba8a23b7 上按登记的数法（带 /home/lingxufeng/bot、只算脚本）重数：连 patches/ 一起是 70 行、67 个文件（不算 bot-reap 那一行是 69 行、66 个）；不连 patches/ 是 25 行、23 个。同一个脚本在 8996cd52 上数出来正好是登记的 61 行、59 个——也就是说登记的数法本来就连 patches/ 一起，括号里那句会让人以为不连；64 和 61 这两个数我怎么换筛选都复现不出来，是 review46-1 的 B9-2 里我数错的，不是作者改错。建议：那一行改成「第 45 轮在 ba8a23b7 上按同一数法 70 行、67 个文件」，数法写明；我在 review46-1 里的那个数作废。

**C7 守卫的第二类只认带目录前缀的写法，「都有人管」说满了。** `NAMED`（GUARD:42）要求 `patches/xxx.sh` 或 `scripts/xxx.py` 这样写；「复现」一节里用裸名字点到的脚本不在范围内。实例：m35 README 的「复现」命令行里点到的 `docs-r43e.py`、`docs-r43f.py`、`docs-r43g.py`，m36 的 `docs-r44a.py`、`docs-r44b.py`、`docs-r44c.py`，m37 README:163 注释里的 `docs-r45b.py`——这些文件都在各自页的 patches/ 下，守卫不看。子目录下的脚本（patches/xxx/yyy.sh）也不看。我用探针把 33 页都扫了一遍（/tmp/r45-review/loophole_probe5.py）：这些范围外的脚本读到的 /tmp 目录，各页「复现」都写了，唯一没写的 /tmp/bot-demo-047 在 docs-r45b.py:202 是写进幻觉日志的句子、不是读文件——所以今天没有真东西漏掉，只是 GUARD:10–11、RELEASE-NOTES.md:11「四类名字的脚本和「复现」点到的脚本读的目录都有人管」、GUARD:24「漏写就是红」比实际范围宽。另外 page_scripts() 其实是「一节里任何地方出现 patches/xxx 都算」，比 docstring 说的「命令行里点到的」宽（只会多查，不会漏）。建议：docstring 的「查不到的两种」加第三种（不带目录前缀的裸名字、子目录），RELEASE-NOTES 那句改成「带目录名点到的」。

**C8 m37 README 里四份生成脚本的文件名多了一个 m。** `m37…/README.md:79` 写 `m30/patches/mkm30.py`、`m32/patches/mkm32.py`、`m33/patches/mkm33.py`、`m34/patches/mkm34.py`，实际是 mk30.py 等。来源 `patches/mk37.py:295`：`T(x + "/patches/mk" + x + ".py") for x in EX`，x 用了两次（:205–206 同一处用的是 `x[1:]`）。建议：改成 `x[1:]`，重出。

**C9 3b 节开头说「三条」，标题和小节是四条。** `m37…/README.md:69`「和这一页有关的三条，处置如下」，而 :67 的标题是「review46-1 的 B1、B2、B3、B9」，下面有 B1、B2、B3、B9 四段。第一个提交时是三条，第二个提交加了 B9 没改这一句。建议：改成四条。

**C10 阶段报告里两处行号引用被这个提交自己的改动指歪了。** `work/p10-product-polish/STAGE-REPORT-2026-12-12.md:193`（§7 第 9 条）「出处：docs-public/RELEASE-NOTES.md:6、:13」：:6 现在是 PR #80 第二个提交那一节的「还没做的」（不含 PR #29），PR #29 那句在 :13；`:85`（§3.2 文档守卫一行）引 `README.md:50-52`：m37 README 的 50–52 行现在是 old-gen-probe 的「脚本｜停在」表，守卫读数在 :35（2b 的表）和 :65。这两处在 ba8a23b7 上是对的，是第二个提交在 RELEASE-NOTES 顶部加了一节、改了 m37 README 之后偏的；「作者的更正」里「35 处行号引用…都对得上」没覆盖到自己的改动之后。建议：改成 :13 和 :35。

## 三、核过的 / 没核的 / 顺带看到的

**核过的（都跑了命令）**
- 只读检出审前审后 `git status --short` 0 行，HEAD 0a080610；克隆切到 ba8a23b7 做完红的那一遍后切回 0a080610，status 0 行。
- 0a080610 上：守卫 `5 passed in 0.19s`；四个文档守卫一起 `42 passed in 2.71s`；`gaps()` 6 页 53 处 = KNOWN_GAPS；33 页；m37 `undisclosed == {}`。ba8a23b7 + 新测试：`2 failed, 3 passed`，10 页 58 处。
- 四份 mk 的退出码实验（干净 rc=0、加一行 rc=1、还原 rc=0）；四份 /tmp 原件带新句子、和树里相同。
- m37 目录 61 个文件、`sha256sum -c` rc=0；premerge/ 六份、tdd/ 三份、reviews/review46-1.md 和 /tmp/r45-run（或我的草稿）的原件逐字节相同。
- 四页补句对脚本（rerun2.sh:12、:21；accept-run.sh:17–18；negmatrix.sh:17、:33、:57；eval-049.sh:4、:21）。
- 六个文档的 diff 逐行读了；幻觉日志 294 行按类数过；KNOWN-ISSUES 85 行按节数过；AC 表 10 行里哪些带提交号数过；K-055 三种数法重数；LEARNINGS.md 的 diff 对了；阶段报告、交接和 /tmp/r45-manager/ 的原稿 diff 了；STAGE-REPORT 引的 13 处行号看了；gh pr view 80、29；origin/main；m35 0 的成因（mk37.py:73、:211、:233）；__SCOPE2__ 的出处；51/48/3 的目录清点；探针扫了 33 页「复现」里范围外的脚本。

**没核的**
- 全量 pytest、model_check、验收清单、演示、20 单元（按规矩不跑）。作者在 0a080610 上自己跑的那一遍（/tmp/r45-run/premerge80b.out：483 passed, 11 subtests passed in 219.62s；42 passed in 2.46s；PRE-MERGE RESULT: PASS，19:57–20:01）我只看了输出文件，没重跑，也没进树。
- `verify-r44.sh`、`pre-merge-80.sh`、`build-54.sh`、`docs-r45b.py` 的重放没跑（它们要动检出里的六个文档，我只读了 diff 和头注释）；k086-regen.sh、old-gen-probe.sh 这个提交没重跑（脚本只改了头注释）。
- goal「active、已用 13 轮」是上级会话的状态，我看不到。
- H-293、H-294 说的两次自查处（patch-mk-exit.py 的幂等判断、JS 模板字符串）只读了脚本，没复现过程。
- KNOWN_GAPS 六行 why 里的「mk23.py 要读 /tmp/r36-postmerge/out」等读数，只 grep 了新加的那几个目录对应的脚本（accept-run.sh、demo-d.sh、soak-b.sh），其余沿用第一回合的结论。

**顺带看到的（清单外，不算）**
- `work/tickets/receipts/T28b.md:42–43` 还有 `=======` 和 `>>>>>>> feat/T28b` 两行（没有对应的 `<<<<<<<`），也是 2026-11 快照带进来的；作者的 verify-precommit 只查了六个文档、LEARNINGS 和两份新文件。`app/ui/renderer-grok/overrides/p5-55-layout.css:608` 的 `=======` 是分隔线，不是冲突标记。
- ACCEPTANCE.md:105「最后一次整遍全过的是 ba8a23b7」在树里仍然对；作者 20:01 在 0a080610 上那一遍全过还没进树，按 m37 README:86 的说法并进合并之后的那一次文档更新——到时候这一行要跟着换。
- GUARD:40 的 TMP 字符类仍不含 { 和 $（B1 顺带提过，没改；影响只是拼出来的路径看不见，docstring :16 已写）。
- 新守卫把注释行整个跳过：Python 的多行字符串里以 # 开头、又恰好是读文件的那一行不会被查——现在 33 页里没有这种写法。
