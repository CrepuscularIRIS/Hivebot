复查 recheck42-3：PR #76 又进了第八个提交 a9c0ee39，处置你上次 5 条不阻塞。你的检出 /tmp/bot-wt/r42-review 已经挪到 a9c0ee39（别在里面改文件；要跑东西就 git clone --shared 一份到 /tmp/r42-review/copy5 再跑）。这是这一笔的最后一次复查：通过之后我合并；你再提的不阻塞意见我记进下一笔的日志，不在这里另开提交。

请逐条核这 5 条的处置（git diff aaaacc1e a9c0ee39）：
1. 来源清单的核对：mk32.py 现在拿 m32 的 patches/ 目录对来源清单（目录里有、清单里没有的就断言）。请在你的克隆里照原样跑一遍入库的 patches/src-check.sh（bash …/m32-…/patches/src-check.sh <你的克隆>；只写 /tmp/r42-run/src-check-run/，没带 --freeze 不碰入库的那一份），看「结论：拦住了」；也请你自己再做一次变异（拿掉来源清单里别的文件那一行，或多放一个文件进 patches/ 目录），看拦不拦得住。
2. H-242 现在写的是第六个提交（2c286ca7）；H-249 记了这件事。
3. gate-test.sh：默认只写 /tmp/r42-run/gate-test-run/，清的只是自己这一次建出来的 verify-tmp.*；表里现在是六条路（加了 SIGINT、SIGKILL）。请在你的克隆里照原样跑一遍入库的 patches/gate-test.sh（bash …/patches/gate-test.sh <你的克隆> 2c286ca7），看最后一行是不是「规范化后相同」，跑完 /tmp/bot-wt 下有没有留下 verify-tmp.*、gate-tmp.*；入库的那一份（gate-test/gate-test.txt、gate-test-rerun.txt）的 sha16 有没有变。
4. PR 正文（gh pr view 76 --repo CrepuscularIRIS/Hivebot --json body -q .body）：「核对」一节 d4dee199、0f8bbc7d 两条现在写了什么、是不是实话；空行去掉了没有。
5. 小处四条：work/LOG.md「处置（第七个提交）」里闸的说法、「处置（第八个提交）」里的事实；gate-test.sh 第 2 行的说法；H-250 到 H-253 的事实；分类计数（判据写错 83、事实记错 54、工具误用 81、共 253）。
另外请跑一遍入库的核对脚本 verify-r42.sh（现在是十二步），在 a9c0ee39 的干净克隆上应当 PASS。

省着用上下文：大文件用 grep / tail，先写骨架再填。结论写到 /tmp/r42-review/recheck-3.md：第一行写「通过」或「不通过」，然后分「阻塞」「不阻塞」两节，每条带命令和输出；最后列你核过的和没核的。
