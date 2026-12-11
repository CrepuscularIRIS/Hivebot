# m26 的 reviews/ · 只读审查（合并前）留下的记录

第一位审查者（上一段会话请的只读子代理，任务书在 ../patches/review-prompt.md）09:23–09:40 在游离检出 /tmp/bot-wt/r38-review（头 61fb02bc）上做。它写到一半，那一段会话就结束了：进度笔记和变异记录都在，**最后那一段结论（通过还是不通过、必改几条、不阻塞几条）没有写**，最后的回复也没有送回来。所以 review-1-notes.md 不是一份审完的报告，是它边审边记的笔记；下面「笔记里已经写下的发现」之后的事，都是作者照着笔记处置的，不是它的结论。

| 文件 | 是什么 |
|---|---|
| review-1-notes.md | 审查者的进度笔记，原样收进（和 /tmp/r38-review/review.md 逐字节相同，sha256 前 16 位 fc83ac585c72e12f） |
| mutate-review.py、mut-review.txt | 它自己做的第一批变异（17 项：变红 13、存活 3、跳过 1）和脚本 |
| mutate-review-b.py、mut-review-b.txt | 第二批（4 项，全红；R04 是第一批里锚点对不上的那一项，改了锚点重做） |
| mut-author-rerun.txt | 作者的 27 项（../patches/mutate-r38.py）在审查者的检出上原样复跑，全红 |
| walk_probe.py | 它的探针：走查脚本 clone 那几行接在真的 ac1-lib.sh 后面、用真的 git clone 跑一遍，看输出里有没有地址 |
| model-check.out | 它跑的 model_check_test.sh（pass=15 fail=0） |

## 笔记里已经写下的发现（作者的编号；处置见 ../README.md「返修」一节）

1. **演示脚本原样写地址**（它记成 F1，待定级）：scripts/demo/demo-run.sh 的 D1 那一行写的是 clone 的地址；清单默认把被测的检出交给它之后，第 12 步的输出里就是本机的路径（rerun-accept/out/12-demo.txt），和清单头注释说的「本地的路径不写」对不上。
2. **它自己的变异存活 3 项**：带令牌的那一支只剩 https 也没红（R02、R11：测试里带令牌的样例只有 https）；库匹配 DSH_HOME 不认行首也没红（R12：替身的环境里只有 DSH_HOME 一个变量，真引擎的环境里还有 DS_BOT_USER_DSH_HOME）。
3. **clone 失败时地址进输出**（它的探针 walk_probe.py）：本地路径不存在时，git 的 fatal: repository '<路径>' does not exist 进了 00-clone.txt；https://…/r.git?token=… 这种，查询串里的令牌原样写进 S0.1 那一行，git 的报错也写进 00-clone.txt。
4. **清单不自己比对**：第 11、12 步克隆到的提交和汇总头 repo 那一行对不对，只靠人读。
5. **README:43 对不上**：说 red-1 的明细在 red-1b，其实 red-1b 是另一遍（15 failed, 1 passed；带 subTest 的那条父测试记成了通过，H-190）。
6. 它记下、作者这样处置的：ssh://git@主机/路径（只有用户名）也被归到「不写」（保守，不算错，库的头注释里写明了）；「收之前数不到只打注意、不判不过」和原设计一致，但只看 RESULT 行的人看不到（返修：结论行后面也带上那句话）；KNOWN-ISSUES 里 K-048 那一行有没转义的竖线（基线就有的毛病，这一轮顺手改掉）；m26/patches/ 里有 6 行开发机的个人路径（K-055 同类：写着 key 文件的位置，不含 key，这一轮没动）。
7. 它核过没问题的：入库的数逐个对上（变异 27 项、全量 404 条、先红后绿的 7 个输出、20 单元、清单 14 步、m25 的两个数、六个目录的 SHA256SUMS、截图 24 张）；文档计数（pytest 404 条、已知缺陷 77 条、幻觉日志 195 条）；K-075 的证据够；24 张截图看了 6 张，画面上没有不该出现的东西；对新增的 4475 行做模式扫描，只命中测试里的假令牌。

## 返修之后

返修（提交见 ../README.md）之后另请了一位只读审查者把返修和整个 PR 看一遍（recheck-1.md，有了才收）。
