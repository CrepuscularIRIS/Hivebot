复查 recheck42-2：PR #76 又进了第七个提交 aaaacc1e，处置你上次 6 条不阻塞。你的检出 /tmp/bot-wt/r42-review 已经挪到 aaaacc1e（别在里面改文件；要跑东西就像上次那样 git clone --shared 一份到 /tmp/r42-review/copy4 再跑）。

请逐条核这 6 条的处置（git show aaaacc1e --stat；git diff 2c286ca7 aaaacc1e）：
1. m32 的 README 文件表是否补回 docs-r42b.py、msg-r42b0.txt、msg-r42b.txt，页里有没有这三个文件；新加的核对（patches/ 里每个文件都要在 README 里点到）管不管用——可以在你的克隆里拿掉一行试。
2. PR 正文（gh pr view 76 --repo CrepuscularIRIS/Hivebot --json body -q .body）：「核对」一节各条有没有写在哪里跑的、写得对不对；「作者的更正」一节。
3. 幻觉日志：H-236、H-240、H-241 现在的措辞对不对；H-242 到 H-247 说的事实对不对；分类计数（事实记错 51、判据写错 81、共 247）。
4. PLAN 第 42 轮一行。
5. 入库脚本的闸（m32 的 patches/build-42.sh 第 6 步）：trap、改成跑暂存树里那份核对脚本；README 第 6 节那张表的说法和 gate-test.txt 原件对不对；patches/gate-test.sh 可以在你的克隆里自己跑一遍（bash …/patches/gate-test.sh <你的克隆> 2c286ca7；它只动 /tmp/bot-wt 下的 gate-tmp.*、verify-tmp.* 和 /tmp/r42-run/gate-test/）。
6. 「四个文档」的注释；verify-r42.sh 第 3 行的注释。

另外一处：第二个、第三个提交的文档脚本（docs-r42b.py、docs-r42c.py）这次在源头改了措辞，五个文档从 d4dee199 重放——请在 aaaacc1e 的干净克隆里跑一遍入库的核对脚本 verify-r42.sh，看是不是 PASS（十步）。

省着用上下文：大文件用 grep / tail，先写骨架再填。结论写到 /tmp/r42-review/recheck-2.md：第一行写「通过」或「不通过」，然后分「阻塞」「不阻塞」两节，每条带命令和输出；最后列你核过的。
