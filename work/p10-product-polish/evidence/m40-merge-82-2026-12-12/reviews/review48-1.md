通过；阻塞 0 条、不阻塞 7 条。

审查对象：PR #83 的提交 `6e0e441afe8153d8a4f09f34c9dd394d2ccd6281`（父提交 `1add7b5c`，PR #82 的合并提交），只看这一笔增量（42 个文件，+1472 −19）。只读检出 `/tmp/bot-wt/r49-review`（游离在 6e0e441a 上）：审前、审后 `git status --porcelain` 都是 0 行，HEAD 没变。会写文件的操作都在 `/tmp/r48-review/` 下；主工作区、`/tmp/r47-run`、`/tmp/r48-run` 和别的运行目录只读（跑完核对脚本之后查过：23:45 之后 r32、r38、r39、r41 到 r47 这些运行目录里没有新写入的文件，r48-run 里新的只有作者自己的 pr-body-83.md、premerge83、premerge83.out、review48-1-prompt.md）。

下面的路径相对仓库根，行号是 6e0e441a 里的。`m40/` 指 `work/p10-product-polish/evidence/m40-merge-82-2026-12-12/`，`m39/` 指 `work/p10-product-polish/evidence/m39-merge-81-2026-12-12/`。

## 一、阻塞（0 条）

无。

## 二、不阻塞（7 条）

### 1. work/LOG.md:3236 把 patch-m39.py 的位置写错了

- 在哪：`work/LOG.md:3236`；生成它的是 `m40/patches/docs-r48a.py:176`（第三段）。
- 是什么：「这一笔改掉（m39 的 `patches/patch-m39.py`，m39 重出，README 改两行）」。patch-m39.py 在 m40 的 `patches/` 下；m39 的 `patches/` 里没有这个文件（那里的补丁是 patch-drv81.py、patch-m38b.py）。同一件事在 `docs/product/AI-HALLUCINATION-LOG.md:345`（「m40 的 `patches/patch-m39.py`」）和 `m40/README.md:51-52`、`:72` 写的是对的。
- 证据：

```
$ git ls-files | grep patch-m39.py
work/p10-product-polish/evidence/m40-merge-82-2026-12-12/patches/patch-m39.py
$ ls work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/ | grep -c patch-m39
0
```

- 建议：改成「m40 的 `patches/patch-m39.py`（改的是 m39）」。这句话是重放脚本生成的，照 review47-3 两条的先例，下一笔动文档时连脚本一起改。

### 2. work/LOG.md:3234 的「这一笔的核对脚本」指错了对象

- 在哪：`work/LOG.md:3234`；`m40/patches/docs-r48a.py:175`（第二段）。
- 是什么：「…`42 passed in 2.73s`，这一笔的核对脚本 `verify-r47.sh` PASS，50 个带清单的目录 rc=0」。同一小节里「这一笔」另有两处都指 PR #83（`:3232`「这一笔（PR #83）补记」、`:3238`「这一笔（PR #83）只做补记和小处」），而 PR #83 的核对脚本是 `verify-r48.sh`；`verify-r47.sh` 是 m39 入库的，也就是 PR #82 的。读的人会以为 PR #83 的核对脚本叫 verify-r47.sh。`m40/README.md:24` 和 `docs/product/ACCEPTANCE.md:168` 写的是「m39 入库的核对脚本」。
- 证据：

```
$ sed -n '3230,3238p' work/LOG.md | grep -o '这一笔[^，。；）]\{0,14\}' | sort | uniq -c
      2 这一笔（PR #83
      1 这一笔改掉（m39 的 `patc
      1 这一笔的核对脚本 `verify-
      1 这一笔自己的合并前整遍和合并后的回
```

- 建议：照 m40 的 README 写成「m39 入库的核对脚本 `verify-r47.sh` PASS」。

### 3. 前两遍归到 c97ee0f5、dd32784e 的依据没有写明，PR #82 的正文也没入库

- 在哪：`m40/README.md:31`、`:35-36`（生成它的是 `m40/patches/mk40.py:171`、`:175-176`）；连带 `docs/product/ACCEPTANCE.md:105` 里新加的第二十二、二十三次，和 `work/LOG.md:3234`。
- 是什么：前两遍的汇总行原件（`m40/premerge/first-out.txt`、`second-out.txt`）里没有写被测的提交。把它们归到 `c97ee0f5`、`dd32784e` 靠的是 PR #82 正文里的一句话（合并之前 23:22:41 写的，没有入库）和时刻相符。README 只说了「不写它们的起跑时刻和负载」，没说提交归属这一件也没有原件；PR #82 的正文也没像 m39 存 `pr-body-81.md` 那样存进来（`m39/README.md:9` 对同类例外是写明的）。
- 证据：

```
$ (cd m40/premerge && grep -c -e c97ee0f5 -e dd32784e -e 7bdfd468 first-out.txt second-out.txt)
first-out.txt:0
second-out.txt:0
$ head -n 1 m40/premerge/pytest.txt | grep -c 7bdfd468
1
$ grep -o '前两个提交上各有一遍也是 PASS[^）]*）' /tmp/r47-run/pr-body-82.md
前两个提交上各有一遍也是 PASS：`c97ee0f5` 221.29s、`dd32784e` 222.10s）
$ git log -1 --format=%cd --date=format:%H:%M:%S c97ee0f5      → 22:10:18
$ stat -c %w /tmp/r47-run/premerge82                          → 22:10:33（目录生成于第一遍起跑）
$ tail -n 2 /tmp/r47-run/premerge82.out                       → 22:14:33 收
$ git log -1 --format=%cd --date=format:%H:%M:%S dd32784e      → 22:54:01 ；premerge82b.out 写于 22:58:27
$ git log -1 --format=%cd --date=format:%H:%M:%S 7bdfd468      → 23:15:05
```

  时刻都对得上（每一遍都在它的提交之后、下一个提交之前），归属很可能是对的；缺的只是依据没有写明。
- 建议：2b 节加一句「这两遍的汇总行里没有提交号，归属见 PR #82 的正文和时刻」；下一笔动这一页时把 `pr-body-82.md` 存进 m40（原件在 `/tmp/r47-run/`，归档包 `~/bot-run-archive/2026-12-12-pr82/r47-run.tar.gz` 里也有）。

### 4. H-316 的「为什么错」里「那一次合并提交恰好在本地」没有依据，和 reflog 对不上

- 在哪：`docs/product/AI-HALLUCINATION-LOG.md:344`（H-316「为什么错」一格）；`m40/patches/docs-r48a.py:190`。
- 是什么：「照上一轮的做法直接跑（那一次合并提交恰好在本地）」。主仓的 reflog 显示上一轮合并之后、跑驱动之前先取过，不是碰巧在本地；这一轮是漏了这一步。
- 证据：

```
$ git -C /home/lingxufeng/bot reflog show --date=iso refs/remotes/origin/main | head -3
1add7b5c refs/remotes/origin/main@{2026-12-12 23:23:46 -0500}: fetch -q origin main: fast-forward
52ac7fd5 refs/remotes/origin/main@{2026-12-12 21:50:05 -0500}: fetch -q origin main: fast-forward
7ef6e23e refs/remotes/origin/main@{2026-12-12 20:47:36 -0500}: fetch -q origin main: fast-forward
```

  PR #81 合并于 21:49:54（`m39/README.md:5`），那一遍全量 21:50:26 起跑（`m39/pytest.txt` 第一行）；PR #80 那一次也是 20:47 合并之后 20:47:36 取的。这一轮：合并 23:23:08，驱动 23:23:25 起（`/tmp/r47-run/postmerge82/` 目录的生成时刻），23:23:46 才取，23:24:05 全量起跑。是谁取的（作者还是别的会话）reflog 不记，这一点我没法核。
- 建议：改成「上一轮合并之后先取过（21:50:05），这次漏了这一步」，或者标「未核实」。

### 5. 交接第 1 节开头那一段还是合并之前的现状（不在这一笔的改动里）

- 在哪：`work/HANDOFF.md:10`。
- 是什么：仍用现在时写「主线是 `f86ad56a`…PR #80 开着…本地看到的 `origin/main` 是 `f86ad56a`」。`:6` 的更正说明只点了「PR #80 开着」那几句，没点到同一段里的主线提交和 origin/main。表里（`:14`）是现值 `1add7b5c`，照表做不会错；但「接手的人先读这一份」的第一段还是旧的。
- 证据：`git diff -U0 1add7b5c 6e0e441a -- work/HANDOFF.md | grep '^@@'` 只有 `@@ -3,7 +3,7 @@`、`@@ -11,12 +11,12 @@`、`@@ -110,7 +110,7 @@` 三处，第 10 行这一笔没动；`sed -n '10p' work/HANDOFF.md` 就是上面那句。
- 建议：下一笔动文档时把这一段改写成现状，或者把更正说明放宽到「第 1 节开头那一段是合并之前写的」。

### 6. 交接第 2、3 节有几处现状描述的数旧了（不在这一笔的改动里）

- 在哪：`work/HANDOFF.md:71`、`:88`、`:93`、`:106`（经理原稿的数，`:6` 写了「其余照经理的原稿」）。
- 是什么：都是现状描述，现在旧了。`:88`「证据页：51 个目录，48 个有 README.md…最新的一页是 m37」→ 54 个目录、51 个有 README.md、最新 m40；`:93`「AI 幻觉日志，288 条」→ 317；`:106`「3200 行…第 43 到 45 轮（3142 到 3200 行）」→ 3238 行、第 43 到 46 轮（3142 到 3238 行）；`:71`（连同 `:44`、`:46`）「上一轮『合并后回测』的驱动是 m37 的 `post-merge-79.sh`…13 个目录的清单」→ 最新是 m40 的 `post-merge-82.sh`、50 个目录。
- 证据：

```
$ ls -d work/p10-product-polish/evidence/*/ | wc -l                         → 54
$ ls work/p10-product-polish/evidence/*/README.md | wc -l                   → 51
$ grep -cE '^\| H-[0-9]{2,3} \|' docs/product/AI-HALLUCINATION-LOG.md   → 317
$ wc -l < work/LOG.md                                                       → 3238
```

- 建议：同第 5 条，下一笔一起改；这几处不影响这一笔的结论。

### 7. 「原件同步」之后，7bdfd468 那份核对脚本对着现在的 /tmp/r47-run 跑不过；旧原件只在归档包里

- 在哪：`m40/README.md:72`（文件表里 patch-m39.py 那一格）、`m40/patches/build-61.sh:36`。
- 是什么：build-61.sh:36 把改过的 m39 的 `mk39.py`、`verify-r47.sh` 同步进了 `/tmp/r47-run`（两份原件的修改时刻是 23:37:30）。从那以后，在 `7bdfd468` 的检出里跑它自己那份 `verify-r47.sh`，m39 的只比对会因这两份和原件不同而不过（`m39/patches/mk39.py:36` 把它们俩的原件定在 /tmp/r47-run，`:47` 不一样就断言）。这一条是我读代码推的，没有在 7bdfd468 上实际跑。README 写了「原件同步」，没写同步之前的原件去哪找。
- 证据：

```
归档包里的 mk39.py          aab4f55c7bda423f（7bdfd468 里也是它）
现在的 /tmp/r47-run/mk39.py  b7651170a658bbc1（6e0e441a 里也是它）
归档包里的 verify-r47.sh     5474e06f29373e09（7bdfd468 里也是它）
现在的 /tmp/r47-run/verify-r47.sh  d8277ddcb75f5c53
```

  归档包是 `~/bot-run-archive/2026-12-12-pr82/r47-run.tar.gz`（23:28:41 打的，在同步之前）。
- 建议：那一格补半句「同步之前的原件在 ~/bot-run-archive/2026-12-12-pr82/」。这是 H-312 那一次用过的做法，不是新问题。

## 三、核过什么

1. **范围。** `git diff --name-status 1add7b5c 6e0e441a`：10 个 M、32 个 A，共 42 个；`git diff --name-only 1add7b5c 6e0e441a -- scripts app` 是 0 行；`git diff --summary` 里只有 `create mode 100644`，没有改名和改模式。改动落在：六个文档里的五个（`work/LOG.md` +10 −0、`work/p10-product-polish/PLAN.md` 2/2、`docs/product/ACCEPTANCE.md` 3/2、`docs-public/RELEASE-NOTES.md` 6/0、`docs/product/AI-HALLUCINATION-LOG.md` 5/3；`docs/product/KNOWN-ISSUES.md` 没动）、交接 `work/HANDOFF.md` 4/4、m39 四个文件、m40 三十二个文件。没有别的。
2. **m40 的文件和原件。** 逐个 `cmp`：20 份和 `/tmp/r47-run` 的原件相同（pr-merge-82.json、pr-merge-82.txt、postmerge82.out、`postmerge82/` 下六份、post-merge-82.sh、pre-merge-82.sh、premerge82.out、premerge82b.out、premerge82c.out、`premerge82/` 下五份、pr-comment-82.md），9 份和 `/tmp/r48-run` 的相同（mk40.py、docs-r48a.py、build-61.sh、verify-r48.sh、msg-r48a.txt、patch-m39.py、pre-merge-83.sh、review47-3.md、review47-3-prompt.md）；review47-3 两份和 `/tmp/r47-run` 里的也相同。29 份 SAME、0 份 DIFF。剩下的三份：README（verify-r48.sh 里重出一样，108 行）、SHA256SUMS（31 条，和我按同一格式重算的逐字节相同；`sha256sum -c` rc=0）、merge.txt（生成件）。m39 的 SHA256SUMS 改了三行，39 条，`sha256sum -c` rc=0。
3. **merge.txt 和 git。** 合并提交 `1add7b5c1d85…`；父提交 `52ac7fd56d54…`（main）、`7bdfd4686162…`（PR #82 的头）；树 `4ccbd28ff442…` 两边相同；三个提交从新到旧 `7bdfd468`、`dd32784e`、`c97ee0f5`；相对 `52ac7fd5` 改了 52 个文件 = 证据 45（m38 5 + m39 40）+ 六个文档里的五个 5 + `work/` 下两份 2（交接、阶段报告）；`scripts/`、`app/` 0 个；清单和演示脚本调到的脚本所在的 7 个目录和 `scripts/demo` 改动 0 个。merge.txt 第 9 到 13 行和 `git log --format='%h %p %ad %s' --date='format:%m-%d %H:%M:%S' -n 5 1add7b5c` 逐字节相同；第 17 行和 pr-merge.json 逐字节相同（MERGED、82、2026-12-13T04:23:08Z、mergeCommit 1add7b5c、headRefOid 7bdfd468）。提交时刻 `2026-12-13T12:23:07+08:00` = 04:23:07Z，和 gh 记的差一秒。
4. **README 的数。** 合并后：`483 passed, 11 subtests passed in 222.12s (0:03:42)`、`pass=15 fail=0`、`42 passed in 3.11s`、`23:24:05` 起跑（负载 9.40 10.04 10.17）、23:27:48、23:27:52、`23:28:05` 收（负载 12.01 10.67 10.36）、50 个目录 rc=0、verify.txt 里 docs-r47a 的「已改 17、新加 4、已有 0」和「干跑 7 个文件；已改 0、新加 0、已有 21」、m37/38/39 的「188 行，71 个文件」「108 行，33 个文件」「155 行，39 个文件」。合并前三遍：221.29s / 3.01s / 22:14:33；222.10s / 3.00s / 22:58:27；220.80s / 2.73s / 23:15:27 起跑、23:19:24 收（10.18 10.63 10.33）。review47-3：结论 111 行、sha16 `58ea6611c28a80a7`，任务书 22 行（文件末尾没有换行，`wc -l` 数成 21）。带清单的目录：1add7b5c 上 50 个，6e0e441a 上 51 个；sums.txt 50 行全是 rc=0。我把六个文档和 m40 的 README 里引的六十多个读数逐个回到它引的原件里找过，都在。
5. **README 的说法。**「前两遍只留了汇总行」有依据：premerge82.out、premerge82b.out 各 11 行；`/tmp/r47-run/premerge82/` 目录生成于 22:10:33、目录的修改时刻还是 22:14:33，里面的文件都是第三遍的（23:19）。「合并后第一遍没开检出」没有原件，README:17 和 LOG:3234 如实写了输出被盖掉、没有原件；旁证对得上：合并 23:23:08 → `postmerge82/` 目录生成于 23:23:25 → `.git/FETCH_HEAD` 和 origin/main 的 reflog 都是 23:23:46 → 全量 23:24:05 起跑；`post-merge-82.sh:12` 开不出检出就是 `exit 2`，在第一条标准输出之前。「原件的抬头写着一个提交」属实：`pytest.txt` 第一行和驱动的 `:2`、`:23`。驱动 diff 过：post-merge-82.sh 对 post-merge-81.sh、pre-merge-82.sh 对 pre-merge-81.sh、pre-merge-83.sh 对 pre-merge-82.sh，非注释的改动只有页名、路径、基准提交、核对脚本名和清单的个数（49→50→51）。build-61.sh 对 build-60.sh 同理；「提交之前先核对」那一段从 m33 的 build-43.sh 里取的断言我照着跑过，成立。
6. **m39 的改动。** 对 1add7b5c 的 diff：README 改两行（`:140`、`:143`）；mk39.py 改两行、两个字符串（`:294`、`:297`）；verify-r47.sh 改一行、一个字符串（头注释 `:5`）；SHA256SUMS 跟着改三行。别的没动。改后的说法对：m38 的 `mk38.py:14` 只把 `/tmp/r45-run/` 当没有回退的原件，`/tmp/r46-run/` 只用来放它自己的文件，不在就用树里的（`mk38.py:35-36`、`own()` `:39-50`）——m38 的只比对确实不要 /tmp/r46-run；m39 的 `mk39.py:15` 读 `/tmp/r46-run/` 和 `/tmp/r45-run/premerge81/`，头注释写的和它一致；`/tmp/r47-run` 里确有 review46-5、review47-1、review47-2 三份结论和三份任务书。m39 重出一样（155 行，39 个文件）。
7. **六个文档的新文字。** 逐行读过；146 行新增（六个文档、交接、m39 的四个文件、m40 的 README）里括号、引号、反引号、加粗都成对——只有两处代码围栏和 verify-r47.sh 头注释里跨三行的括号（合起来成对）。提交号、时刻见第 3、4 项。ACCEPTANCE 的 pytest 行：「二十四次」我按顶层分号数了，正好 24 条，新四条的读数和原件相同，行里再没有「二十次」。幻觉日志：H-01 到 H-317 连续 317 行；分类 事实记错 81、结论下早了 27、判据写错 93、工具误用 108、误操作 8，和表里五行相同；版本行的枚举接得上；H-316 引的 H-312（post-merge-81.sh 头注释照抄「一个提交」）内容相符。行号引用：交接里引的 `PLAN.md:120`（快进那一行，现在是 1add7b5c）、`:133`（第 45 轮那一行）、`:126-133`、`ACCEPTANCE.md:105`（pytest 行）、`:5`、`:22`、`:108`、`:112`，在 ba8a23b7、1add7b5c、6e0e441a 三处指的是同一行（PLAN 没增减行；ACCEPTANCE 只在 168 多了一行）；交接其余的 PLAN、ACCEPTANCE、KNOWN-ISSUES 行号我也逐条对过，都指那一行。更新说明和 LOG：合并提交、三个提交、四项读数、两条小处、没做的三件，两处说法一致，也和 m40 的 README、交接一致。
8. **过时的说法。** 六个文档、交接、m39 和 m40 的 README 里出现 `52ac7fd5` 的地方：`work/LOG.md:3224`、`:3226`、`:3232`，`work/HANDOFF.md:6`、`:113`，`docs/product/ACCEPTANCE.md:105`、`:167`，`docs-public/RELEASE-NOTES.md:10`——都是说 PR #81 的合并提交，是历史记录。没有哪里写 PR #82 开着、等合并。教程和两份 README 里没有提交号和「主线」的说法。交接第 1 节那一段见不阻塞第 5 条。阶段报告 `:3`、`:205` 写的主线是 f86ad56a，那是带日期的快照（报告写于 ba8a23b7），没当成问题。顺带一提：主工作区本地的 `main` 还在 `1f3f874c`（1add7b5c 的祖先），`origin/main` 是 `1add7b5c`；文档里的「主线」说的是远端。
9. **守卫和核对脚本（在我的检出里）。** 四个文档守卫：`42 passed in 2.73s`，退出码 0（Python 3.13.5、pytest 9.0.3）。入库的 `verify-r48.sh . /tmp/r48-review/verify`：`VERIFY RESULT: PASS`，退出码 0，23:56:18 到 23:56:30；docs-r48a 严跑「已写 6 个文件；已改 12、新加 4、已有 0」、干跑「已有 16」；九个文件和提交里的逐字节相同；m37、m38、m39、m40 重出都是「这一页和重出来的一样」；51 个带清单的目录不过的 0 个；检出还原干净。和作者自己的 `/tmp/r48-run/build-61.out`（`BUILD RESULT: PASS`，42 files changed, 1472 insertions(+), 19 deletions(-)）一致。
10. **敏感内容。** 1472 行新增逐行扫过：ghp_、github_pat_、gho_、ghs_、sk-、xox、AKIA、eyJ、hf_、AIza、Bearer、私钥开头、token=/api_key=/password= 这一类、带 @ ? # 的 :// 地址、UUID、邮箱、IPv4、localhost，都是 0 命中。命中的只有：review47-3.md 里它自己列的扫描名单（`reviews/review47-3.md:90`）、驱动里的 `/home/lingxufeng/bot`、pr-comment-82.md 里的 `~/bot-run-archive/2026-12-12-pr82/`（路径，不是内容）、`DSH_HOME` 这些变量名、model_check 输出里「没有 key」这类用例名。长的十六进制串都是 sha256、提交号和树号。
11. **提交说明。** `git log -1 --format=%B 6e0e441a` 和 `m40/patches/msg-r48a.txt` 逐行相同（只多末尾一个空行）。

## 四、没核的

- 全量 pytest、model_check、合并后回测的驱动、入库的验收清单、演示：都没重跑（第 8 条）。作者自己的合并前整遍 `/tmp/r48-run/premerge83.out` 我只看了一眼（PRE-MERGE RESULT: PASS，23:49:36 收），没有核。
- 合并后回测第一遍「没开检出、rc=2、一项都没跑」：没有原件，只有第 5 项的时刻旁证；那一下的输出重定向到哪、终端里有没有留下「开不出干净检出」，没法核。
- review47-3 那一位是谁、它结论里做的核对（换成空目录的表、18 份原件的合计哈希、重放链）：没有重做。我只核了入库的两份和原件逐字节相同、111 行和 22 行、sha16。
- gh 的状态只看了入库的 pr-merge.json，没有查 GitHub。
- H-316、H-317 的「为什么错」是作者自述（第 4 条查了 reflog，其余没法核）。
- 主工作区另一个会话暂存区里的 12 项：只数了条数，没看内容。
- 阶段报告只看了 `:3` 和 `:205`；教程和两份 README 只搜了提交号和「主线」，没有通读。
- 归档包 r47-run.tar.gz 只取了两份文件比哈希，没有整包核；r47-review.tar.gz 没看。
- m37、m38 的重出只在 verify-r48.sh 里跟着跑过（rc=0），没有读它们的脚本。
- 不阻塞第 7 条是读 mk39.py 推出来的，没有在 7bdfd468 上实际跑一遍。

## 五、我留下的东西

`/tmp/r48-review/`：这一份；比对和检查的脚本（cmp-m40.sh、brackets.py、tokens.py、acc_row.py、acc_row2.py、sensitive.py）和它们的输出（guards.out、verify-r48.stdout、verify/、full.patch、full-u0.patch 等）。游离检出 `/tmp/bot-wt/r49-review`（6e0e441a，干净，留着给后面的审查用）；跑 verify-r48.sh 留下的三处 `__pycache__` 我删了。主工作区、`/tmp/r47-run`、`/tmp/r48-run` 没有写入。
