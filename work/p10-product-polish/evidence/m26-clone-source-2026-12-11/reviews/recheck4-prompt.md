第四次很短的只读复核（PR #70，头 b33d3703）。只看上一次复核之后新增的部分，30 分钟以内做完，结论写到 /tmp/r38-review2/recheck-4.md（开头一段写「通过 / 不通过」，必改、不阻塞分列，每条附文件和行号）。

检出（游离，不要碰 /tmp/bot-wt/r38 和 /tmp/bot-wt/r38q2）：
    git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r38-review5 b33d3703
审完自己把这个 worktree 删掉；要起引擎或界面的话 HOME 和临时目录放在 /tmp/r38-review2/home、/tmp/r38-review2/tmp（跑判据前先 unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR）。不打印凭证，不改任何被审的文件。

上一次（第三次复核，/tmp/r38-review2/recheck-3.md，在 e7ef6275 上）之后新增的东西：
1. 提交 a592d613（第 6 条的处置）：m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh 的 goto_team 和 scripts/tests/ui_footprint_goto_team_test.py（3 → 8 条）。请核：三条旧测试原来恒真的地方现在钉住了没有（成功条件 = Team 标题可见；点的是那个钮的中心坐标；每轮等的次数）；成员正好叫「Team」时会不会先点到侧栏；你的 G01、G02、G05 在你自己的 e7ef6275 记录里是跳过（锚点对不上），作者照原意重做（证据目录 mutations/on-a592d613-mut3-redo-on-T.txt 之类，脚本在 patches/）——重做得对不对；再写 5–8 项你自己的新变异跑一遍。
2. 第八遍、第九遍的记录（证据目录 work/p10-product-polish/evidence/m26-clone-source-2026-12-11/ 下 rerun-accept-8/、rerun-accept-9/、rerun-8-driver.out、rerun-9-driver.out）：第八遍清单第 2 步不过（A4-worker marker not written in 180s，Chief 没派出 W1），作者把它归到 K-019 那一类偶发；第九遍 14 步一致。请核：作者对第 2 步不过的诊断站不站得住（看 rerun-accept-8/out/02-fresh-boot.txt 里的逐会话诊断）；文档里「本轮 9 遍里 1 次」这种数对不对；第八遍原样入库没有美化。
3. 文档里你第三次的 7 条（1–5、7 是文档，6 是上面的提交）改到位没有：证据页 README（work/p10-product-polish/evidence/m26-clone-source-2026-12-11/README.md）的「只读审查」第三次复核那一张处置表、第六遍和第七遍的步骤表、「## 截图」标题、第八遍收尾那一段；docs-public/RELEASE-NOTES.md 的标点；第七遍那一节对 step07-rerun/after-fix-*.txt 抬头的说明。各文档里的数（全量 455、变异的合计、文件数、SHA256SUMS 的行数）和原始输出对不对得上。
4. 新增行里有没有凭证、个人路径（证据目录的 patches/ 和 reviews/ 里允许出现 /tmp、/home/lingxufeng/bot 的工作路径，别的地方不许）；假令牌的说明是否把所有出现的文件都点了名。
5. 文档里还有没有占位（@@…@@）、坏掉的表（列数不对、把「秒」放进结果一格）、自相矛盾的说法。

不用重跑：全量、20 单元、清单。不用看：之前三次已经核过并且没改的部分。