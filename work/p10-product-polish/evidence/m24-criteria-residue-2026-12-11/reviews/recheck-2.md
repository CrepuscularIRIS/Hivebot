# PR #68 第三遍（22ec65fa，在 5a7a836b 之后一个提交）复核记录

- 复核对象：分支 p10-r37-criteria-residue，提交 22ec65fa；前两遍的记录在 /tmp/r37-review/review.md、recheck.md
- 检出：/tmp/bot-wt/r37-recheck2（detached，只读用；做变异检查时改、跑、按字节还原）
- 约束：不改任何东西、不启动 DS-Bot、不读 app/ui/.env、不碰 r37d/r37v（正在起 DS-Bot）、/tmp/bot-r37-*、主工作区未提交的改动；不跑全量 pytest、不跑 wait_window_test.py

## 进度日志（每步追加）

### 0. 先更正我上一遍的错（2026-12-11 06:23 EST，动手之前先写下）
- recheck.md 第 8 节那句「三处读都是先判「退出码不是 0」，现在 1 落到「找不到」那一支、125 和 2、3 落到「页面出错」那一支，分得开」是**错的**。`[ "$XYRC" != 0 ]` 是字符串比较：没等到时库函数回 1，1 不等于 0，照样进「页面出错」那一支。`3a851ca0` 只把「探针自己退 1」改成 125，调用处一个字没动，所以 K-076 在 `5a7a836b` 上并没有修好，「找不到成员 Bot」「找不到下拉」那两句仍然打不出来。
- 我的 G2（把 `!= 0` 改成 `!= 0 || [ -z "$XYR" ]`）「存活」不是因为没有测试，而是它和原来的行为一样；我当时把「存活」解释反了。第一遍（review.md）里我用只输出空串、退出码 0 的假探针试出来过「rc=1，走的是页面出错那一支」，第二遍却凭读代码下了相反的结论，没有再跑一遍那个假探针，也没有拿 1 去对一下 111 行。
- 如果当时看对了，`5a7a836b` 的复核结论应该是**不通过，必改 1 条**：处置表（m24/README.md:123）写「改了」、K-076 记成已修（KNOWN-ISSUES.md:96）、H-177 写「现在分得开」，而调用处没改——这是把没修的写成修了，按这个项目的口径属于必改，不是不阻塞（上一遍第 1 条我自己降成了「测试缺口」）。

### 1. 建检出

- `git fetch origin` 退出码 0；origin/p10-r37-criteria-residue=22ec65fa（06:15:52 打的）；`git worktree add --detach /tmp/bot-wt/r37-recheck2 22ec65fa` 成功，`git status --porcelain` 为空，HEAD=22ec65fa（06:23 EST）。worktree 列表里还有 r37d（22ec65fa，分支）和 r37v（22ec65fa，游离，你在跑第 07 步），都不碰。
### 2. 读了什么、跑了什么（06:24–06:26）
- `git diff 5a7a836b 22ec65fa`：15 个文件、+88/−17——gui-footprint-check.sh（前两处读的判断和注释）、page_wait_test.py（+2 条）、soak_wait_test.py（+1 条）、五个证据页的 README（各改一行）和它们的 SHA256SUMS、ACCEPTANCE 的 pytest 行。
- 测试（隔离 HOME；输出 /tmp/r37-review/tests3/）：page_wait_test 20 passed（16.19s）；soak_wait_test 25 passed；verdict_library_test 27 passed（21.78s）；evidence_checksums_test 5、product_docs_tables_test 11、newcomer_docs_test 16 都过；`model_check_test.sh` pass=15 fail=0。没跑全量、没跑 wait_window_test.py。
- 手验新的判断（bash -c，XYR 为空）：XYRC=0 → 找不到；1 → 找不到；2、3、125、127 → 页面出错；XYRC=abc 或空串 → 找不到，同时 stderr 一行「[: abc: integer expression expected」；XYRC=0 且 XYR="417 265" → 往下点。XYRC 来自 `$?`，只会是 0–255 的整数，非数字的情况在真脚本里到不了；真到了也不会变成通过。
- 五个证据页：`\`\`m24-criteria` 在 5a7a836b 上一共 5 处（每个文件一处：m1:106、m21:39、m22:72、m23:42、m3:116）——我上一遍写成「6 处」是数错了；22ec65fa 上整个仓库 0 处，都改成了 `\`m24-criteria-residue-2026-12-11/…\``。
- 5a7a836b..22ec65fa 新增的 88 行里没有 key、token、邮箱、IP、/home、/tmp 路径。


### 3. 变异（后台任务 bash-76d060cc271442f5；脚本 /tmp/r37-review/recheck2-mutate.py，结果 /tmp/r37-review/mutations3/，每项 restored=true；跑完 `git status --porcelain` 为空）
- 11 项里 10 项有效，全红；N8（先起引擎、再记不过、再清旧 launcher）锚点没对上（fail 和清旧 launcher 之间隔着两行注释），没跑。
  - G2 按现在的写法（`-gt 1` 改回 `!= 0 || [ -z "$XYR" ]`）：红，test_r3_tells_a_broken_page_from_a_row_or_a_dropdown_that_is_not_there。
  - G3 按现在的写法（改成 `= 125`）：红，同一条。
  - G7（先起新引擎、再清旧 launcher）：红，test_the_old_launcher_is_cleared_before_the_engine_is_started_again。
  - N1 读下拉那一处 `-gt 1` 改 `-gt 2`（no page 退 2 被说成找不到）：红。N2 读成员行 `-gt 1` 改 `-gt 125`（命令找不到 127 被说成找不到）：红。N4 读选项 `!= 0` 改 `-gt 1`（探针自己退 1 掉到按内容判）：红，test_r3_tells_a_broken_page_from_options_that_were_not_read。N5 读选项出错那一支整个不要：红，同一条。
  - N6 清旧 launcher 挪到 return 之后：红（2 条）。N7 「等旧 launcher 退出」挪到起新引擎之后：红（2 条）。N9 库函数去掉回 125 那一行：红（2 条，test_a_probe_that_exits_with_1_is_told_apart_from_not_found 等）。
- 你的 /tmp/r37-run/mutate-r37v.py 拷到 /tmp/r37-review/ 后在我的检出上原样复跑（输出 /tmp/r37-review/author-mut3/）：V01–V07 全红、0 活、0 跳，每条都是「1 failed」，和 /tmp/r37-run/run-v/mut-r37v.txt 逐项一致，跑完工作区干净。脚本和作者那几份同一个结构（old 必须正好出现 1 次、按字节还原并 assert sha、rc 非 0 记 KILLED）。可信。
- /tmp/r37-run/tdd-red-9.txt：对着没改的脚本跑，红的正是调用处那条新测试（1 failed, 44 passed）——和我手验的一致（见下一节最后一条）。

### 4. 22ec65fa 的改法对不对（判断）
- 前两处读（gui-footprint-check.sh:113–114、117–118）：`-gt 1` 才算页面出错，`!= 0` 或输出为空才算找不到，否则往下点。0（有输出）→ 往下点；0（空输出，库函数不会这样回，但接住了）→ 找不到；1 → 找不到；2、3、125、127、128 加信号号 → 页面出错。端到端手验（真的 page_wait_eval + 现在的判断）：只输出空串、退出码 0 的假探针 → XYRC=1 → 找不到；退出码 1 的假探针 → XYRC=125 → 页面出错（stderr 里是探针那三声 boom）。同样的 1 走 5a7a836b 的判断（`!= 0`）→ 页面出错。现在分得开了。
- 没有新的空过：往下点那一支仍然要求退出码是 0 且有输出；找不到、页面出错都记 FAIL=1。没有新的永远等不到、误报。
- `-gt 1` 遇到非数字：`[` 往 stderr 报「integer expression expected」并回 2（当假），于是落到「找不到」那一支，带一行 stderr。XYRC 来自 `$?`，只会是 0–255 的整数，真脚本里到不了；真到了也不会变成通过。
- 第三处读（121–124 行）不改是对的：它不经 page_wait_eval、直接问探针，探针出错（1、2、3）本来就走 `!= 0` 那一支说页面出错；探针退 0 时按内容判，没读到选项就是 R3 FAIL——那里没有「找不到」这个中间态。新测试把 1、2、3 和两种退 0 的情况都钉住了。
- 新补的三条测试守得住：我按现在的写法重做的 G2、G3、G7 和新做的 6 项全红；你的 V01–V07 也全红。

### 5. 第 4 条里的另外两项
- collect-only：393 条、23 个文件；验收表 pytest 行写 393，列出的 18 个文件逐个一致（page_wait 20、soak_wait 25、verdict_library 27；没列的 5 个文件和以前一样不列）。
- 五个证据页的路径：5a7a836b 上是 5 处（我上一遍写「6 处」是数错了），22ec65fa 上 0 处，都改成了正常的代码写法；五个目录和 m24 的 SHA256SUMS（m24 329、m1 15、m2 26、m3 17、m21 118、m22 71、m23 47）全部通过。

## 结论
**通过。** 22ec65fa 把 K-076 在调用处真正修好了：前两处读现在分得开「页面出错」和「找不到」，没有带进新的空过、永远等不到或误报；第三处读不改是对的。新补的三条测试守得住（我重做的 G2、G3、G7 和新做的 6 项全红；你的 V01–V07 在我的检出上复跑也全红）。验收表 393 和 collect-only 一致，五个证据页的路径改对了，新增的行里没有不该进公开仓的东西。

### 必改（0 条）
无。

### 不阻塞（1 条，按你说的下一个提交里改）
1. **记录里还只写到 `3a851ca0`。** docs/product/KNOWN-ISSUES.md:96（K-076 的「状态」只写「PR #68（`3a851ca0`）：探针自己退出 1 时 `page_wait_eval` 回 125；等菜单的上限 8 秒」）、m24-criteria-residue-2026-12-11/README.md:123（处置表第 1 行「改了（`3a851ca0`）」）、docs/product/AI-HALLUCINATION-LOG.md:205（H-177「现在分得开」）在 22ec65fa 上都还没提调用处这一次才改好。下一个提交补上时建议写明：`3a851ca0` 只改了库函数，调用处到 `22ec65fa` 才分得开（对着没改的脚本跑新测试是红的）；复核者第二遍也读错了这一点。/tmp/r37-run/mutate-r37v.py 的说明里「第 37 轮复核（通过，不阻塞 5 条）」入库时也照更正后的说法写。

### 核过、没问题的
- 测试：page_wait_test 20、soak_wait_test 25、verdict_library_test 27、三个文档守卫 5 + 11 + 16、model_check_test.sh 15 过 0 不过；collect-only 393。
- 变异：我的 10 项全红；你的 V01–V07 复跑全红，和记录逐项一致。
- 改法：手验 + 端到端手验（上面第 4 节）。
- 文档：验收表 pytest 行 393 逐文件一致；五个证据页的路径 0 处残留；SHA256SUMS 七个目录全过。
- 不该进公开仓的：新增的 88 行里没有 key、token、邮箱、IP、个人路径。

### 没核的
- 没跑全量 pytest（看了 /tmp/r37-run/run-v/pytest.txt：被测 22ec65fa，「393 passed, 4 subtests passed in 210.45s」，rc=0）；没跑 wait_window_test.py。
- 没重跑清单第 07 步（你正在 r37v 上跑），没在真界面上走一遍「找不到」那一支——它现在只有假探针的测试守着。
- 我的第 11 项变异（N8）锚点没对上，没跑。
- 22ec65fa 没有新增截图；没看 GitHub 上 PR 页面。

### 对第 5 条的回答
recheck.md 第 8 节那句是错的（本文件第 0 节已写明错在哪）。如果当时看对了，`5a7a836b` 的复核结论应该是**不通过，必改 1 条**：K-076 在调用处没修（`[ "$XYRC" != 0 ]` 把「没等到」的 1 照旧说成「页面出错」），而处置表、K-076、H-177、RELEASE-NOTES 都写了「改了 / 现在分得开」——把没修的写成修了，按这个项目的口径是必改。它不该算不阻塞：毛病本身只是 FAIL 的提示不对，但「已修」的说法不实。


### 收尾（2026-12-11 06:33 EST）
- /tmp/bot-wt/r37-recheck2：删之前核过 HEAD=22ec65fa、`git status --porcelain` 为空；`git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r37-recheck2` 退出码 0，目录已不在。
- r37d、r37v 没碰；主工作区 /home/lingxufeng/bot 仍在 main a16da02c，未提交的改动还是那四项。
- 我的临时文件都在 /tmp/r37-review/（recheck-2.md、recheck2-mutate.py、mutations3/、author-mut3/、tests3/、recheck2-run-tests.sh、recheck2-mut.sh、recheck2-e2e.sh、recheck2-collect.py、mutate-r37v-copy.py、p-empty.sh、p-exit1.sh）。
- recheck.md 原文没有再动（第 8 节那句错话照旧留在那里，更正只写在本文件第 0 节和「对第 5 条的回答」里）。

