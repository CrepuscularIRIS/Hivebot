通过；阻塞 0 条、不阻塞 10 条。

核对对象：提交 e1f4c624（7ef6e23e..e1f4c624，41 个文件：证据 34 个、文档 7 个）。只读检出 /tmp/bot-wt/r47-review 审前审后 `git status --porcelain` 都是 0 行，HEAD e1f4c624。会写文件的操作都在我自己的克隆 /tmp/r45-review/r46-4/clone（--shared，e1f4c624）里做，做完 status 0 行；另一个克隆 clone-8ddf 切在 8ddf36e5 上。下面的行号都是 e1f4c624 里的。

## 一、核过的

**1. 上次四条残留的处置（都对）**
- N1：ACCEPTANCE.md:5 现在写「表里四行（AC-1、AC-6、AC-8、AC-10）的提交号写在证据列里，AC-2 的写在「怎么验」列，其余各行没有写提交号、各引自己的证据页或文档」。我把表（ACCEPTANCE.md:11-22）逐格拆开，找能解析成提交的十六进制短号（`git cat-file -e`）：证据列——AC-1（e30948cd）、AC-6（4990d772、3f8b263c）、AC-8（1f3f874c）、AC-10（40d34f9b、707b6720、f6c84a93）；「怎么验」列——AC-2（a6e2ed46）；AC-3、AC-4、AC-5、AC-7、AC-9 没有，AC-9 的证据列引的是六份文档。和那一句一样。
- N2：PLAN.md:166 的两个数。按登记的数法（`git grep '/home/lingxufeng/bot'`，范围 scripts/ 和 work/p10-product-polish/evidence/，只算 .sh/.py/.mjs 和 scripts/bot-reap，连 patches/；KNOWN-ISSUES.md:25「带 /bot、只算脚本」）我数了：8996cd52 → 61 行、59 个文件；ba8a23b7 → 70、67；0a080610 → 71、68；8ddf36e5 → 71、68；7ef6e23e → 71、68；e1f4c624 → 74、71（这一笔自己多的三行是 m38 的 post-merge-80.sh、pre-merge-80c.sh、pre-merge-81.sh 各一行 `cd /home/lingxufeng/bot`）。两个数对；「每收一批证据脚本就多几行」说得对。
- N3：RELEASE-NOTES.md:11「m37 的 README 里三处错（第三次复查 review46-3 的 N3）」。三处是 C2、C8、C9（m37 README:85-87）。
- N4：`git diff 0a080610 8ddf36e5 -- …/m37/patches/docs-r45b.py` 是 4 行换 4 行（断言 33→34 并要求 `BARE = re.compile`；Q3 里 34 页那一句；H-292 那一行的 bot-demo-047；RELEASE-NOTES 那一句）。m37 README:86、work/LOG.md:3210 现在都写「四处」。

**2. m38 证据页（work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/）**
- 合并记录和 git 一致（`git rev-parse`、`merge-base --is-ancestor`、`diff --name-status`）：合并提交 7ef6e23e9508cd7a…；父提交 f86ad56a25b691b2…（主线）、8ddf36e56fff6dc0…；两个树都是 94c2ffa9fb67ab2d…；提交时刻 2026-12-13T09:47:25+08:00 = 01:47:25Z；f86ad56a..8ddf36e5 三个提交；相对 f86ad56a 108 个文件 = 73 A + 35 M。merge.txt:9-13 的 git log 五行和我重跑同一条命令逐字相同。pr-merge.json 的 mergedAt、mergeCommit、headRefOid 和 merge.txt 一致，也和我现在 `gh pr view 80` 读到的一样（MERGED，2026-12-13T01:47:26Z）。pr-merge.txt 只有「gh pr merge rc=0」一行，和「gh 自己的输出没有留」相合（gh 当时打印了什么没法核，见第二节）。
- 108 个的分类我独立数了：证据目录 97、六个文档 6、work/ 下四份 4、测试 1。m38 README:5、merge.txt:5 是对的（work/LOG.md:3214 抄反了，见第三节第 1 条）。
- 原件逐字节：m38 的 29 个文件里 26 个和原件 sha256 相同（`git show e1f4c624:<路径>` 对 `sha256sum`）——driver.out = /tmp/r45-run/postmerge80.out；pytest.txt、model-check.txt、doc-guards.txt、verify.txt、verify/verify.out、sums.txt = /tmp/r45-run/postmerge80/ 下同名六份；premerge/driver.out = /tmp/r45-run/premerge80c.out，premerge/ 其余五份 = /tmp/r45-run/premerge80c/；pr-merge.json、pr-merge.txt、post-merge-80.sh、pre-merge-80c.sh = /tmp/r45-run/ 的原件；mk38.py、docs-r46a.py、build-56.sh、verify-r46.sh、msg-r46a.txt、patch-mk37g.py、pre-merge-81.sh、review46-3.md、review46-3-prompt.md = /tmp/r46-run/ 的原件。merge.txt 和 README.md 是脚本生成的，用 mk38.py 只比对核。review46-3.md 57 行、sha16 4ecdfd18c9602001；任务书 19 行、sha16 eabfed741eee3018；README:39 写的一样。
- README 里带数的话都能回到原件：起跑 20:47:56、负载 7.38 8.57 8.34（pytest.txt:1）；20:51:35（model-check.txt:1）、20:51:36（doc-guards.txt:1）、20:51:39（verify.txt:1）；收 20:51:49、负载 8.09 8.31 8.29（driver.out:9）；`483 passed, 11 subtests passed in 218.65s (0:03:38)`、`pass=15 fail=0`、`42 passed in 2.43s`、188 行 71 个文件、守卫 5 passed；48 个目录 rc=0（sums.txt 48 行全是 rc=0），这一页入库之后 49 个（我数了 49 个）。2b 节的 20:39:04、8.14 8.01 7.92、219.42s、2.85s、20:42:59、9.31 8.59 8.15 也都对得上 premerge/ 的原件。driver.out 头三行 README:27 是原样引的。
- 「清单和演示脚本调到的脚本所在的目录改了的文件数 0」我自己抽了一遍：m15 的 scripts/accept.sh 和 scripts/demo/demo-run.sh 直接点到 10 个脚本、分布在 7 个目录（和 README:35 列的七个相同），这七个目录加 scripts/demo 相对 f86ad56a 改动 0 个；PR #80 改过的 26 个旧证据文件只是十页的 README/清单（m7、m8、m20、m22、m29、m30、m32 到 m35）和六页的 mk 脚本，都不在清单调用的范围里。唯一对不上的一句是「f095e31f 上跑过两遍」（第三节第 3 条）。
- mk38.py 不带 --write：rc=0「这一页和重出来的一样（99 行，28 个文件）」，跑完 status 0 行（只读检出里和克隆里各一次）；读了代码，不带 --write 时每个写入口前面都是 `assert WRITE`。
- SHA256SUMS：m38 28 条，盘上（不算清单自己）正好 28 个文件，不多不少，`sha256sum -c` rc=0；m37 70 条对 70 个，rc=0；全树 49 个带清单的目录 0 个不过。

**3. m37 的三个脚本（最要盯的地方，改法是对的）**
- 这一笔对 m37 只动了五个文件：README.md（只第 86 行那一句）、SHA256SUMS（四条）、patches/mk37.py（NPAGES、NPAGES1 两处，加 3c 节那一句）、patches/docs-r45b.py（NPAGES 一行）、patches/docs-r45c.py（NPAGES 一行）。
- 「34 页」：e1f4c624 上 `pages_with_scripts()` 不加过滤是 35 页，加 `<= 37` 是 34 页，滤掉的只有 m38；`gaps()` 还是 6 页 53 处。
- 没有改变以前那两个提交的文档：在干净克隆里把六个文档退回 ba8a23b7、阶段报告/交接/T28b.md 退回 0a080610，用这一笔的 docs-r45b.py、docs-r45c.py 严跑（「已写 6 个文件；已改 24、新加 3、已有 0」「已写 9 个文件；已改 22、新加 2、已有 0」），九个文件和 `git show 8ddf36e5:<路径>` 逐字节相同（`git diff --name-only 8ddf36e5 -- <九个>` 为空）。又在 clone-8ddf（8ddf36e5，没有 m38）上换上这三个脚本重放，九个文件也相同。
- m37 重出：只比对 rc=0「这一页和重出来的一样（188 行，71 个文件）」（克隆和只读检出各一次）。
- /tmp/r45-run 和树里同步：mk37.py 的 OWN 表 58 项逐项比 sha256，58 个都相同；/tmp/r46-run 的九份也相同。

**4. 文档和核对脚本**
- verify-r46.sh 在克隆里跑：rc=0，`VERIFY RESULT: PASS`——六步读数（r45b 严跑 24/3/0、干跑已有 27；r45c 22/2/0、24；r46a 17/4/0、21）、九个文件和提交里的逐字节相同、m37 和 m38 各重出两次一样、守卫 5 passed、k086-regen.sh PASS、49 个目录 0 个不过、还原干净。它只核 r46a 跑完以后和 HEAD 一样；r45b、r45c 单独跑出来的结果是我按上面第 3 条另核的。
- 守卫：只跑那一条，`5 passed in 0.26s`（只读检出里，`python3 -B -m pytest -p no:cacheprovider`，前后 status 都是 0 行，没有留下 __pycache__ 或 .pytest_cache）。
- work/LOG.md 第 45 轮末尾四段（:3212、:3214、:3216、:3218）：起收时刻、负载、读数、提交号、父提交、review46-3 的 57 行和 sha16、N1 到 N4 的处置都和原件、git 相同。对不上的三处见第三节第 1、4、5 条。
- ACCEPTANCE.md:105：头两个是 7ef6e23e（218.65s，m38/pytest.txt）和 8ddf36e5（219.42s，m38/premerge/pytest.txt，这里写的是「第三个提交」）；数出来一共十七次。§4 的 m38 一行在 :166。
- PLAN.md:133 第 45 轮打勾、写明 PR #80 已合并和证据 m38——对。:166 见第 1 条。:120 见第三节第 2 条。
- HANDOFF.md 改的四行（:6 更正段、:14 主线提交、:15 PR #80、:19 测试）：读数、提交号、「PR #74 到 #80 七次」、PLAN.md:126-133 和 :133、ACCEPTANCE.md:105 都指得对。
- 阶段报告两处（:6 更正段里 PR #80 合并那一句；:193 第 9 行的引用改成不帧行号）：对。RELEASE-NOTES 的 2026-12-12 各节里确有提到 PR #29 的地方（:34、:49、:70）。
- 幻觉日志：H-1 到 H-302 连续 302 行；按类数是 事实记错 75、结论下早了 27、判据写错 93、工具误用 99、误操作 8，和表头（:15-19）相同；版本行加了「第三次复查 review46-3 之后三条」。H-300、H-301、H-302 的事实格逐条对过（见第 1 条），都属实。
- 提交说明和 m38/patches/msg-r46a.txt 相同（只差提交说明末尾一个空行）；说明里的读数都对得上。

**5. 范围和凭证**
- `git diff --name-only 7ef6e23e e1f4c624 -- scripts app` 是空：scripts/、app/ 一个文件都没动。41 个文件 = 证据 34 + 七个文档，没有别的。
- 对新增的 1347 行和 m38 全页扫了 sk-/ghp_/github_pat/AKIA/xox/Bearer/私钥块/带用户名密码的地址/?token=/签名参数/JWT/glpat/npm_/AIza/「密码、token、key、配对」后面跟值：0 命中；新增行里没有任何 URL。启发式正则，不等于通读。

## 二、没核的

- 全量 pytest、model_check、四个文档守卫里的另三个文件、入库的验收清单、演示、20 单元：没有重跑（任务书只放行那一条守卫）。这些读数只核到「入库的和 /tmp/r45-run 的原件逐字节相同」和各文件头一行的提交号、时刻。四个守卫文件相对 7ef6e23e 没动，入库的 doc-guards.txt（7ef6e23e 上）是 42 passed；作者提交前那一遍的 /tmp/r46-run/guard-a.txt 是 `42 passed in 2.10s`（这份不在树里）。
- 回测当时检出是不是干净、游离检出是不是在 7ef6e23e 和 8ddf36e5 上：只有驱动里的断言和输出头一行，回不到当时。
- gh 合并那一下自己打印了什么：没法核；只能核到 pr-merge.txt 只有那一行。
- review46-3 是不是「还是 review-r46a 那一位」；H-300 到 H-302 里「为什么错」三格是作者的自述，没有文件可对。
- PR #81 自己的合并前整遍（读数写在 PR 正文里）：没看。
- docs-r45b.py、docs-r45c.py、mk37.py 没有通读全文：只读了这一笔的 diff，靠重放和只比对核。docs-r46a.py（272 行）、mk38.py（275 行）、verify-r46.sh、build-56.sh、patch-mk37g.py、post-merge-80.sh、pre-merge-80c.sh 是通读的；pre-merge-81.sh 只看了它和 post-merge-80.sh 的 diff。
- 顺带：`int(p.name[1:p.name.index("-")])` 这个过滤只在 e1f4c624 和 8ddf36e5 两个树上试过；现在要查的 35 页名字都是 m 开头，不构成问题，以后有不以 m 开头又带脚本的页会抛异常（会响，不会悄悄算错）。

## 三、改出新错的 / 残留的（不阻塞 10 条）

**1（新错）work/LOG.md:3214，两个数抄反。** 现在写「证据目录里 97 个，六个文档 4 个，`work/` 下四份 6 个（交接、阶段报告、`LEARNINGS.md`、`T28b.md` 的回执）」。实际是六个文档 6 个、`work/` 下四份 4 个（「四份 6 个」自己也说不通）。核法：`git diff --name-only f86ad56a 7ef6e23e` 逐个归类——六个文档是 work/LOG.md、PLAN.md、ACCEPTANCE.md、RELEASE-NOTES.md、AI-HALLUCINATION-LOG.md、KNOWN-ISSUES.md，work/ 下是 HANDOFF.md、LEARNINGS.md、STAGE-REPORT-2026-12-12.md、tickets/receipts/T28b.md；m38 README:5 和 merge.txt:5 是对的。根因在 m38/patches/docs-r46a.py:144：`NALL, NEV, NW, ND, NT = (int(m5.group(k)) …)`，正则第 3 组是「六个文档」、第 4 组是「work/ 下四份」，变量名却 NW 在前、ND 在后；:143 的断言只查第 3、5 组，拦不住。

**2（新错）work/p10-product-polish/PLAN.md:120，没做的事打了勾。** 现在写「- [x] 主工作区快进到 PR #81 的合并提交（主线现在是 `7ef6e23e`…）」；上一笔是 `[ ]`、目标 PR #80。实际：PR #81 还开着（`gh pr view 81`：state OPEN、mergeCommit null，它的合并提交还不存在）；主工作区 /home/lingxufeng/bot 的 HEAD 是 1f3f874c（PR #71 的合并提交），连 7ef6e23e 都没快进到；同一个提交里 HANDOFF.md:22「还没有快进到合并后的主线」、HANDOFF.md:115 待办第 3 条、m38 README:53、RELEASE-NOTES.md:6「主工作区还没有快进」都这么说。核法：读 docs-r46a.py:212（`replace("- [ ] ", "- [x] ")` 是有意改的）、`git -C /home/lingxufeng/bot rev-parse HEAD`（只读）、`gh pr view 81`。

**3（新错）m38 README:7、:35，清单上一遍在哪个提交上跑的写错了。** 现在写「清单在 `f095e31f` 上跑过两遍，都是 14 步一致（m35）」「PR #77 合并之后在 `f095e31f` 上的两遍」。实际是 `4eedec91`（PR #77 的合并提交）：m35 README:29「在同一个干净检出（`4eedec91`）上」、:69「克隆到的提交 `4eedec91`」；m36 README:7、STAGE-REPORT:89、RELEASE-NOTES.md:27 也都写 4eedec91。`f095e31f` 是 PR #78 的合并提交（`git log -1 f095e31f`），m35 整页没有这个短号（`git grep -c f095e31f -- …/m35-…` 是空）。「两遍、都是 14 步一致、第 3 节和第 4 节」这几处是对的。根因：mk38.py:153、:181 写死的 `T("f095e31f")`，:4 的说明里也是。

**4（新错）work/LOG.md:3216，节号指错。** 现在写「依据同 m37 第 3 节的说法」。m37 里「入库的验收清单没有重跑」那一段在 m37 README:25，属于第 2 节（:12 起）；第 3 节（:40 起）是「K-086 落成文档守卫」。核法：`grep -n '^## '` 和 `grep -n '验收清单没有重跑'`。

**5（新错）work/LOG.md:3218，末句和树对不上。** 现在写「那一遍的读数记在 PLAN「主工作区快进」那一行的说明里」，同一句前半又说「不进文档」。PLAN.md:120 里没有任何读数（`passed` 0 处）。核法：读 PLAN.md:120 全行。要么写成「合并后补记」，要么合并后真的补。

**6（新错）docs/product/ACCEPTANCE.md:5，多一个右括号。** 「（」3 个、「）」4 个；0a080610、8ddf36e5、7ef6e23e 上都是 3 对 3。多出来的是句末「…见第 3 节 pytest 那一行）。」——改写那一句时把「最近一次…」前面的「（」丢了。核法：四个提交各数一遍第 5 行的全角括号。

**7（证据原件自带的一处错，README 没点出来）m38/premerge/pytest.txt:1、m38/patches/pre-merge-80c.sh:24。** 写「提交 8ddf36e5（PR #80 的第二个提交，合并之前的整遍…）」。8ddf36e5 是第三个提交（merge.txt:10、m38 README:31、ACCEPTANCE.md:105 都写第三个；pre-merge-80c.sh 自己的头注释 :2 也写「第三个提交」）。入库的两份和 /tmp/r45-run 的原件逐字节相同（照抄是对的），但 README 的 2b 节和文件表没有说这一处。

**8（残留）work/HANDOFF.md:113。** 待办第 1 条还是「收完 PR #80：合并 → 合并后回测 → 把读数并进 work/LOG.md 和这一份，PLAN 第 45 轮那一行打勾」，:111 又说「前 3 条是收尾」；这三件这一笔都做完了。:6 的更正段只说「第 1 节里那几句是合并之前写的」，管不到第 4 节。顺带：:10「主线是 f86ad56a」、:106「3200 行」（现在 3218 行）也是 ba8a23b7 上的旧数。核法：读 HANDOFF.md:6、:10、:106、:111、:113。

**9（残留）work/p10-product-polish/STAGE-REPORT-2026-12-12.md:38、:89。** :38「PR #74 到 #79 六次合并后的回测都通过，最近一次 `f86ad56a` 上」、:89「之后两次合并没有重跑」——PR #80 合并以后是七次、最近一次 7ef6e23e、之后三次（HANDOFF.md:14 已经写成七次）。:6 的更正段补了 PR #80 合并那一句，这两行没跟。另外 :41、:192 引的 `:180` 是 ba8a23b7 的行号，这一笔在 ACCEPTANCE 第 166 行插了一行，现在是第 181 行（「10. AC-5「引擎崩溃后能自动恢复」…」）；报告自己写明行号是 ba8a23b7 的，所以只算残留。核法：读这三行；`git show ba8a23b7:docs/product/ACCEPTANCE.md | sed -n 180p` 对 e1f4c624 的 181 行。

**10（残留，只是措辞）m38/patches/pre-merge-81.sh:4、:20。** 头注释还留着 80c 那一份的话「这一笔只动证据、文档、经理的两份文件、一份旧回执和一条测试…先核相对 0a080610 的改动」（这一笔没动测试和 T28b.md，基准是 7ef6e23e）；:20 的提示句「不在证据目录、六个文档、六个文档和这一笔顺手改的阶段报告、交接里」重复了「六个文档」，也没提 grep 实际放行的那一条测试、LEARNINGS、T28b。这一份的输出进 PR #81 的正文、不进这一页。核法：`diff post-merge-80.sh pre-merge-81.sh`。
