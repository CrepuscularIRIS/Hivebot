被审的提交 `301be4ee`（PR #75 的头；上一个提交 9eb7fa4d，再上一个是主线 51523a64）；检出 `/tmp/bot-wt/r41-review` 游离在 301be4ee，工作区干净（审前、审后 `git status --porcelain` 都是 0 行，加 `--ignored` 也是 0 行）。结论只对这个提交有效。

# PR #75（第 41 轮第一笔）的只读审查 · 第 1 份

## 结论：**通过**

阻塞合并 0 条，记录不阻塞 6 条。

数、git、截图、重放都对得上。6 条都是文档和脚本说明里的小出入，改几个词就行。
重放和试验都在一份独立的拷贝 `/tmp/r41-review/copy` 里做（`git clone --shared` 之后 checkout 301be4ee）。没有用 cp -r：这个检出是主仓的 linked worktree，cp -r 出来的拷贝会和它共用一份 index，重放里的 `git checkout <旧提交> -- 文档` 会动到被审的检出。没动被审的检出；没改 /tmp/r39-run、/tmp/r41-run 里现有的文件（试 put() 时在 /tmp/r41-run 下临时建过一个源文件 zz-put-src.txt，已删）。
下面 m31 指 `work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/`，m30 指 `work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/`。

## 一、记录不阻塞（6 条）

1. **m31 的 `patches/docs-r41a.py:4` 用法那一行写成了 docs-r40f.py（和 H-231 同一种错）。** 原文「用法：docs-r40f.py <检出> [--write] [--strict-first]」。`verify-r41.sh:11`、`:14` 跑的、m31 `README.md:102` 写的都是 docs-r41a.py。照这一行跑，跑的是第 40 轮第五个提交的脚本。

2. **m31 `README.md:108–113`「复现」里 verify-r40.sh 那一行，照着做是 FAIL。** README 写「在这个提交的干净检出里」跑 `verify-r40.sh . /tmp/m30-verify`。在 301be4ee 的干净拷贝里跑：`有文档不一样： 5 files changed, 9 insertions(+), 31 deletions(-)`、`VERIFY RESULT: FAIL`，rc=1。原因：这个脚本拿六个文档和 HEAD 比，HEAD 的六个文档已经带着 docs-r41a.py 的改动。同一份脚本在 9eb7fa4d 的干净拷贝里是 PASS，11 行和 m31 的 `verify-m30-six-step-2.out` 逐字节相同。这一行该写「在 9eb7fa4d 的干净检出里」，或者拿掉。（输出在 /tmp/r41-review/verify-m30/、verify-m30-9eb7/）

3. **合并时刻 06:17:34 是 gh 的 mergedAt，不是提交的时刻，两者差 1 秒。** `git show -s --format=%ct 51523a64` 是 1797074253，即 19:17:33 +0800、06:17:33 EST。`pr-merge.json` 和 `gh pr view 74` 现查都是 mergedAt `2026-12-12T11:17:34Z`。m31 `README.md:16` 写明是 gh 的 mergedAt，准。`README.md:15`「同一时刻钟面不一样」把两个时刻说成了一个：19:17:33 换过来是 06:17:33，不是 06:17:34。`patches/msg-r41a.txt:3`、`work/LOG.md:3082`「合并提交 51523a64（06:17:34…）」也是把 gh 的 mergedAt 当成了提交时刻。

4. **`docs-public/RELEASE-NOTES.md:8`「第 40 轮后来又记了 H-225 到 H-231」：H-231 是第 41 轮记的。** H-231 自己那一行的处置栏是「第 41 轮：…」（`docs/product/AI-HALLUCINATION-LOG.md:259`）；`work/LOG.md:3090` 在第 41 轮一节里写「记成 H-231」；9eb7fa4d 的提交说明是「记成幻觉日志 H-231（下一个提交入日志）」。应为「第 40 轮后来又记了 H-225 到 H-230，第 41 轮第一笔记了 H-231、H-232」。总数 232 是对的。

5. **`work/p10-product-polish/PLAN.md:126` 第 41 轮那一行打上了 `[x]`，这一行自己却写着「只读审查：还没有请」，PR #75 也还没合并。** 第 40 轮第一笔（`git show 9cb10cef:work/p10-product-polish/PLAN.md`）同一位置是「- [ ] 第 40 轮（进行中）：…」，到收尾那一笔才改成 `[x]`。

6. **H-232 那一段（`work/LOG.md:3092`、m31 `README.md:87`、`AI-HALLUCINATION-LOG.md:260`）有两处说得不够准。** (a)「提交之前自己发现」：`/tmp/r41-run/run-a2.sh`（修改时间 06:35:18）是先 `git commit` 再跑 verify-m30-2.sh，9eb7fa4d 的提交时刻是 06:35:19，恢复件的修改时间是 06:37:04。那次假的 FAIL 是 1/2 提交之后才出的，只有对 2/2（301be4ee）才是「提交之前」。(b)「和脚本自己写的 verify.out 是同一批行（每一行都是 echo 经 tee 同时写两处的）」：同一遍驱动第一遍留下的 `/tmp/r39-run/postmerge40b/verify/verify.out` 是 8 行，末行「检出还原干净」，没有 VERIFY RESULT 那一行；m30 `patches/docs-r40d.py:134` 的注释也写「驱动的标准输出（最后一行是 VERIFY RESULT）」。由此推断，被删的原件多半没有最后一行，而恢复件是从 verify-2.out 原样拷的，9 行。重放不受影响（`docs-r40d.py:135` 只做子串判断）。

## 二、核过没问题的

- **范围**：51523a64..301be4ee 共 49 个文件。9eb7fa4d 4 个，全在 m30；301be4ee 45 个，是五个文档加 m31 的 40 个。`scripts/`、`app/`、KNOWN-ISSUES 没动。
- **git 和合并**：51523a64 的父提交是 c9c39f0e、23f98d44，树 `782f37c5…` 和 23f98d44 的相同。`gh pr view 74` 现查 MERGED，mergedAt、mergeCommit、headRefOid 和 pr-merge.json 一致；`gh pr view 75` OPEN，头是 301be4ee。merge.txt 里 git log 那七行和现在重出的逐字节相同。主工作区 /home/lingxufeng/bot 在 1f3f874c，暂存 10 个文件（7 A、3 M），和 `work/LOG.md:3082`、`PLAN.md:120` 说的一样。
- **数**：pytest.txt 470 个点，「470 passed, 11 subtests passed in 218.41s (0:03:38)」「pytest rc=0」；model-check.txt 15 个 ok，「pass=15 fail=0」；targeted.txt「76 passed, 7 subtests passed in 5.49s」；driver.out 06:18:20 起跑，06:21:58、06:21:59，末行 VERIFY RESULT: PASS；verify-m30-six-step.out 和 -2.out 各 11 行相同，都是 PASS。在拷贝里：`clone_source_test.py` 39 passed, 7 subtests，三个文档守卫 37 passed，合起来 76、7，和定向那一行相符。targeted.txt 的原件修改时间 06:18:04，在全量之前。
- **入库的文件和原件**：m31 的 17 个文件、20 张截图和 /tmp/r39-run、/tmp/r41-run 里的来源逐字节相同。m31 40 个文件、SHA256SUMS 39 行、rc=0；m30 73 个、72 行、rc=0；m1、m26 到 m31 七个目录 `sha256sum -c` 都是 rc=0。新增的 1060 行按 scan-staged.py 的样式扫，凭证 0 处命中。
- **截图**：20 张；foot 三张 1319×859，其余 17 张 1320×860；mk31.py 里 SHOT_SHA 二十个值、REV_SHA 两个值逐个对得上。20 张我都打开看过，README 第 3 节每一行和图一致。点名的五张都对：01 左栏只有 Chief；02 左栏有「SuperAgent 记账」；after-uninstall-1 没有了；fi/03「refused this request (400).」「No connected db.」；foot/02-plugins 的 SuperAgent 开关开着。crash、fi、foot、idle 13 张和清单自己的 `postmerge40/accept/shots/` 逐字节相同。哪一步、哪个脚本出的，和 m15 的 accept.sh、各脚本里 shot 的调用对得上。PNG 里没有文字块。
- **m30 的改动**：51523a64..9eb7fa4d 只有 README.md、SHA256SUMS、patches/docs-r40f.py、patches/mk30.py 四个文件；docs-r40f.py 只动第 4 行（docs-r40e.py 改成 docs-r40f.py）。mk30.py 干跑「这一页和重出来的一样（99 行，73 个文件）」。verify-r40.sh 在 51523a64、9eb7fa4d 的干净拷贝里都是 PASS，输出和库里的 verify-m30-six-step.out、-2.out 逐字节相同。
- **H-232 的事实**：恢复件 `/tmp/r39-run/postmerge40b/verify2/verify.out` 和库里 m30 的 verify-2.out 逐字节相同，也和 `postmerge40b/verify2.out`（05:39:18）逐字节相同，sha256 前 16 位 3f289967b2ce44b4。m30 `patches/docs-r40d.py:133` 读的就是这个路径；m30 `patches/mk30.py:29` 记的来源是 postmerge40b/verify2.out；恢复是 `/tmp/r41-run/run-b.sh` 里一句 cp。把 docs-r40d.py 的路径换到一个没有 verify2/ 的目录上跑，报的就是 `FileNotFoundError: … verify2/verify.out`。cleanup-guard.sh 现在重跑的 9 行和 cleanup-guard.txt 相同。
- **这一轮的核对脚本**：verify-r41.sh 在拷贝里跑 PASS：docs-r41a --strict-first 已改 9、新加 8、已有 0；五个文档和提交里的逐字节相同；再干跑 23 个全是「已有」；mk31 重出一样，116 行、40 个文件；检出还原干净。a.out 和 /tmp/r41-run/strict-a.txt 逐字节相同。
- **build-41.sh 的 put()**（第 12–18 行原样取出）试了六种情况：目标在 HEAD 里有了，内容相同、不同都拒；工作区里有一份不一样的（已暂存）拒；工作区里那份相同，报「已在（相同）」；没有，报「放入」，权限 600；源文件不在，build-41.sh 的 set -e 让它停在 cp（rc=1）。都挡得住。
- **work/LOG.md:3080**（处置（第五个提交））转述 recheck40-4.md 的各项都对：19 个文件、f 已改 8 新加 2、五种情况、230、73 个文件 72 行；结论文件的修改时间是 06:16:50。**:3082** 合并一段的数都对。**:3094**（第 39 轮留下的那条）：cited()/check_cited() 从 docs-r40a.py 起有，docs-r40f.py 里三处（:146、:147、:161），docs-r41a.py 一处（:188）。
- **PLAN.md**：:120、:125、:127 和事实相符。
- **ACCEPTANCE.md:104**：七次从近到远的先后对，51523a64 在最前；「收集到的条数也是 470」由守卫 `test_the_pytest_line_in_acceptance_matches_what_is_collected` 核过。**:158** 是 m31 行。
- **RELEASE-NOTES.md:7、:9**：第三个、第四个提交的复查各 1 条阻塞（m30 的 recheck40-2.md、recheck40-3.md），第五个通过 0 条、1 条，都对。
- **幻觉日志**：主表 232 行，编号 1 到 232 连续；分类 40、27、77、80、8 合计 232，逐行归类和分类表相同；H-231、H-232 都是 9 个竖线；版本行末尾多了「第五个提交的复查之后一条，写第 41 轮第一笔时一条」。
- **README 第 3 节的旁证**：fi/03 引的 K-030 在 KNOWN-ISSUES.md:16，scripts/model-check.sh:64–66 会点明是 key 的问题；插件 package.json 的 dsBot.ui 只登记了「SuperAgent 记账」一处，locale 里的说明和 foot/02 图上的一致。

## 三、没核的

- 51523a64 那一遍的全量、model_check、定向本身没有重跑（按规矩不跑全量）：只核了输出文件里的数、点和退出码；model_check 的 15 项没有重跑。
- 作者那几遍是不是真的在干净检出上跑的：driver.out、verify-m30-six-step-2.out 的头一行是自述。
- clean-install 3 张、demo 4 张的原件：那一步的运行目录已经不在。只核了它们和 `keep/shots40` 相同，图里的时刻（5:10–5:13）和路径和 accept-summary 相符。「作者逐张亲眼核对过」是自述。
- 「其余都是 DS-Bot 自己的界面」没有对着 0.4.7 原版逐项核。
- 那次假的 FAIL 的原始输出没有留下来：我复现的是同一个报错，不是那一次的输出。
- build-41.sh 整个脚本没有重跑（它会覆盖 /tmp/r41-run 下的 guard.txt、strict-a.txt），只单独试了 put()。
- GitHub 上 PR #75 的正文没有看，只看了本地草稿 /tmp/r41-run/pr-body-75.md。
