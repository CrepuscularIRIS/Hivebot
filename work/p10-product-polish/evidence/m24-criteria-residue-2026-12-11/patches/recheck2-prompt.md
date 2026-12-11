PR #68（分支 p10-r37-criteria-residue，仓库 CrepuscularIRIS/Hivebot）合并前的第三遍，范围很小：请看复核返修的提交 `22ec65fa`（已推到 origin，在 `5a7a836b` 之后一个提交）。只读，不改任何东西、不启动 DS-Bot。只找真问题，每条意见带文件和行号、附证据。请用中文写结论。

先自己建只读检出：`git -C /home/lingxufeng/bot fetch origin` 之后 `git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r37-recheck2 22ec65fa`（审完 `git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r37-recheck2`）。不要碰 /tmp/bot-wt/r37d、/tmp/bot-wt/r37v（我正在它上面跑清单第 07 步，起了 DS-Bot）、/tmp/bot-r37-*、主工作区里没提交的改动、任何凭证文件（app/ui/.env 不读）。**不要跑全量 pytest，不要跑 wait_window_test.py。**/tmp/r37-review 是你自己的目录，可以接着用。**一开始就建 /tmp/r37-review/recheck-2.md，每一步都往里写。**

## 先说一件事：你上一遍有一句读错了，我也漏了一处
你复核记录第 8 节写：「三处读都是先判『退出码不是 0』，现在 1 落到『找不到』那一支、125 和 2、3 落到『页面出错』那一支，分得开。」这句不对：`[ "$XYRC" != 0 ]` 是字符串比较，1 不等于 0，所以 `3a851ca0` 之后「没等到」（库函数回 1）仍然落进「页面出错」那一支——K-076 在调用处根本没改完。你那项 G2（把 `!= 0` 改成 `!= 0 || [ -z "$XYR" ]`）之所以「存活」，是因为它和原来的行为一样，不是因为没有测试。
我按你的第 1 条给调用处补行为测试，对着没改的脚本一跑就红（`/tmp/r37-run/tdd-red-9.txt`）。`22ec65fa` 的改法：前两处读 `if [ "$XY…" -gt 1 ]` 才算页面出错，`elif [ "$XY…" != 0 ] || [ -z "$XY…" ]` 才算找不到；第三处（直接问探针）不动。手验：`bash -c 'XYRC=1; if [ "$XYRC" != 0 ]; then echo 页面出错; elif [ -z "$XYR" ]; then echo 找不到; fi'`。

## 请核这些（每条写明你实际做了什么、看到了什么；没核的就说没核）
1. **`22ec65fa` 的改法对不对**（`git diff 5a7a836b 22ec65fa`）：`gui-footprint-check.sh` 前两处读现在分得开吗；有没有带进新的空过、永远等不到、误报；`-gt 1` 遇到非数字的退出码会怎样；第三处读不改对不对。
2. **新补的三条测试守不守得住**（`scripts/tests/page_wait_test.py` 加 2 条、`soak_wait_test.py` 加 1 条）：请在你自己的检出上把 G2、G3、G7 按现在的写法重做，再想至少 5 项新的变异，重点放在这三处判断和「先清后起」的顺序上。你可以跑 `page_wait_test.py`、`soak_wait_test.py`、`verdict_library_test.py` 和 `bash scripts/tests/model_check_test.sh`，以及三个文档守卫（evidence_checksums_test、product_docs_tables_test、newcomer_docs_test）。
3. **我的变异记录可不可信**：`/tmp/r37-run/run-v/mut-r37v.txt`（V01 到 V07，7 项全红）和脚本 `/tmp/r37-run/mutate-r37v.py`。想复跑就把它拷到你的检出里跑（用法 `python3 mutate-r37v.py <检出> <输出文件>`，跑完断言 git status 干净）。全量我在 `22ec65fa` 的干净检出上跑过：`/tmp/r37-run/run-v/pytest.txt`（393 passed, 4 subtests passed in 210.45s），你可以看，不用重跑。
4. **你的第 3、4、5 条**：五个证据页的路径改对了没有（你说 6 处，实际数出来是 5 处，每个文件一处——请你也数一遍）；验收表 pytest 行 393 和 collect-only 逐文件是否一致。PLAN 的变异数、README 标题、RELEASE-NOTES 的空格还没有改，会和复核记录一起在下一个提交里改，这一遍不用提。
5. **请更正你自己的记录**：在 recheck-2.md 里写明第 8 节那句是错的，并说明：如果当时看对了，`5a7a836b` 的复核结论应该是「通过」还是「不通过」（也就是这条该算必改还是不阻塞）。我照实入库，不改你的话。
6. **不该进公开仓的东西**：`5a7a836b..22ec65fa` 新增的行扫一遍。

## 结论怎么写
开头一段：**通过 / 不通过**（不通过要写清哪几条必须改完才能合），然后是必改的、不阻塞的、你核过没问题的、你没核的。审完删掉 /tmp/bot-wt/r37-recheck2，并在最后的回复里给出结论全文（至少：通过还是不通过、必改几条、不阻塞几条、/tmp/r37-review/recheck-2.md 的路径、第 5 条你的回答）。