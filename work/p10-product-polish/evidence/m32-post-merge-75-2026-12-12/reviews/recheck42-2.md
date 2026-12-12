通过——阻塞 0 条、不阻塞 5 条。上次 6 条的处置都做了：文件表补回三个文件；PR 正文补了地点和「作者的更正」；幻觉日志、LOG、PLAN 的说法在源头改准；闸加了 trap、改成跑暂存树里那份；注释改成五个。任务外那一处也核了：verify-r42.sh 在 aaaacc1e 的干净克隆上 PASS（十步）。不阻塞的 5 条：新加的「每个文件都要在 README 里点到」那道核对其实拦不住；H-242 把第六个提交写成了第四个；gate-test.sh 照原样再跑一遍会盖掉入库的原件（所以我没有原样跑）；PR 正文「核对」一节还差两处没写地点；几处小说法。

约定：M32 = work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12；我的克隆是 /tmp/r42-review/copy4（git clone --shared，aaaacc1e，跑前跑后都干净）；我的输出都在 /tmp/r42-review/rb-out2/ 下。没有跑全量和验收清单。

## 阻塞

无。

## 不阻塞

1. **新加的核对「patches/ 里每个文件都要在 README 里点到」拦不住它要防的那种错（H-242）。** 它查的是来源清单，不是目录：mk32.py 第 322 行 pat 从 SRC 来，第 324 行的文件表那一行和第 336 到 337 行的断言都用同一个 pat——来源清单里没有的文件，两边都没有，断言永远成立。提交说明、PR 正文、LOG 第 3128 行、H-242 都写加了这道核对。现在文件表本身是对的，这一条只影响以后。
   - 做法：copy4 的一次性 worktree（aaaacc1e）里，把 mk32.py 来源清单中 docs-r42b.py 那一行拿掉（sed 删掉含 "patches/docs-r42b.py", Q 的那一行），照作者的方式重出：python3 M32/patches/mk32.py . --write → rc=0，「这一页写了（162 行，59 个文件）」，输出里没有「没有在 README 里点到」。
   - git diff -U0 -- README.md → 只改了文件表 patches 那一行：701 字变成 611 字（三个文件没了）。
   - 就算改成按目录枚举，只查「整页里有没有这个名字」也查不出这三个：第 5 节和复查那段的第 1 条本来就点了它们（重出后 docs-r42b 在整页里还有 2 处，第 105、118 行）。要管用，得按目录（os.listdir 或 git ls-files）枚举，再查文件表那一行。
   - 顺带：这道断言在 mk32.py 里，不在 build-42.sh 里；LOG 第 3128 行写的「入库脚本之外加一道核对」才准，提交说明和 H-242 写的是「入库脚本加一道核对」。

2. **H-242 把丢文件的那个提交写错了：「第四个提交改 mk32.py 的来源清单时把这三行替换掉了」，实际是第六个提交（2c286ca7）。** README 第 116 行起的第 5 节、README 复查那段的第 1 条、PR 正文「作者的更正」写的都是第六个提交，只有幻觉日志这一行不对。
   - for rev in 7576d57f f299eb47 2c286ca7 aaaacc1e; do git show $rev:M32/patches/mk32.py | grep -n 'patches/docs-r42b.py'; done → 7576d57f 第 28 行、f299eb47 第 28 行有，2c286ca7 没有，aaaacc1e 第 31 行补回
   - README 的 patches 行里「docs-r42b.py（处置只读审查的文档脚本）」：7576d57f、f299eb47 有，2c286ca7 没有，aaaacc1e 有

3. **gate-test.sh 照它自己的用法再跑一遍，会盖掉入库的原件，作者之后再跑核对就过不了。** 我没有原样跑，跑的是改了两处输出路径的副本。
   - 第 7 行 rm -rf $OUT（/tmp/r42-run/gate-test/，作者那一遍的 run-*.log、wt-* 都在里面）；第 52 行 cp $OUT/gate-test.txt $Q/gate-test.txt（/tmp/r42-run/gate-test.txt）。
   - /tmp/r42-run/gate-test.txt 是 mk32.py 的来源（SRC 里 "gate-test.txt"，第 6 节那张表也从它重出）。再跑一遍内容就变（时刻那一行、施工工作区的路径、两个随机目录名，和我重跑的那份比差 4 行）。
   - 试法：沙盒 worktree 里把 mk32.py 那两处读接到我重跑的那份上，干跑 → rc=1，AssertionError: ('入库之后被换掉了', 'gate-test.txt')；对照原样干跑是「这一页和重出来的一样（162 行，59 个文件）」。也就是说再跑一遍 gate-test.sh 之后，verify-r42.sh 的 mk32 那一步会报 FAIL，build-42.sh 第 73 行在 set -euo pipefail 下会直接停。
   - 任务书说它「只动 /tmp/bot-wt 下的 gate-tmp.*、verify-tmp.* 和 /tmp/r42-run/gate-test/」，漏了第 52 行。
   - 我的副本只改第 6 行的 OUT 和第 52 行的 cp 目标（diff 就这两行，脚本在 /tmp/r42-review/rb-out2/gate-test-mine.sh）；跑前跑后 /tmp/r42-run/gate-test.txt 的 sha256 前 16 位都是 d8ed3bd84932effc，gate-test/ 还是 19 项。

4. **PR 正文「核对」一节还差两处没写地点**：d4dee199 那条的 verify-r41.sh（第 26 行，只用「这两项」反衬它不在施工工作区）、0f8bbc7d 那条的 verify-r42.sh（第 31 行）。其余都写了，写的地点和实际相符。标题「每一项写明在哪里跑的」对这两处还不成立。
   - gh pr view 76 --repo CrepuscularIRIS/Hivebot --json body -q .body → 9500 字节 63 行，头 aaaacc1e，updatedAt 2026-12-12T15:18:58Z

5. **小处四条。**
   - LOG 第 3128 行「不管怎么退出都删一次性的 worktree」：SIGKILL 不行。把新闸那一段（build-42.sh 第 88 到 96 行）原样拿到沙盒仓里，只给入库脚本发 SIGKILL → rc=137，worktree 条数 1 → 2，目录 1 个；发 SIGTERM → rc=143，条数 1 → 1，目录 0。
   - gate-test.sh 第 47 行 rm -rf 的是 /tmp/bot-wt 下所有 verify-tmp.*，不只是自己这一个；第 8 行只在起跑前查一次。别的会话的闸恰好在这十几秒里开出来，会被它删掉。
   - gate-test.sh 第 2 行「被 SIGTERM（按进程组杀，同 Ctrl-C）」：Ctrl-C 发的是 SIGINT，这里是 SIGTERM。
   - PR 正文第 32 行多一个空行，aaaacc1e 那条（第 33 行）和上面六条分成了两个列表。

## 核过的

1. **verify-r42.sh（任务外那一处）。** 在 copy4 上：bash M32/patches/verify-r42.sh /tmp/r42-review/copy4 /tmp/r42-review/rb-out2/d1 → 十步都是 rc=0，「五个文档和提交里的逐字节相同」，「mk32 重出：rc=0；这一页和重出来的一样（162 行，59 个文件）」，「检出还原干净」，VERIFY RESULT: PASS，rc=0。第二个、第三个提交的文档脚本在源头改了措辞，五个文档从 d4dee199 重放出来和提交里的一样。沿用这个输出目录、PATH 前置只拦 mk32.py 的垫片 → VERIFY RESULT: FAIL，rc=1。三个文档守卫 37 passed in 2.35s；m1、m26 到 m32 八个目录 sha256sum -c 都是 rc=0。

2. **文件表（第 1 条）。** README 第 152 行有 docs-r42b.py（处置只读审查的文档脚本）、msg-r42b0.txt、msg-r42b.txt；patches/ 里 16 个文件，整页没有点不到的；mk32.py 第 31 行补回了来源。新核对见「不阻塞」第 1 条。

3. **PR 正文（第 2 条）。**
   - 「作者的更正」三条都对：4e16220f 实际五个文件（H-240，正文里现在有了）；标题第四个提交改的、各条的地点第七个提交才补上（H-238、H-243）；2c286ca7 带进来的退步（H-242）。
   - 核对一节：三个文档守卫和 sha256sum -c 在第 26 到 31 行每一条后面都写了「入库脚本在施工工作区里跑的」，和审查一（review-1.md 第 4 条）查到的一样。aaaacc1e 那条：提交前 PASS（作者的 build-42.out 10:16:00「提交前核对：PASS」）；提交后 PASS 十步、162 行 59 个文件（我重跑一样）；八个 rc=0（我重跑一样）；37 passed 在施工工作区、10:16 前后（/tmp/r42-run/guard.txt 10:15:56）。
   - 提交表 aaaacc1e 那一行、只读审查一节（recheck42-1b 不阻塞通过、0 条阻塞、6 条不阻塞；__R3__ 留着）都对。

4. **幻觉日志（第 3 条）。**
   - 主表 247 行，编号没有重复；事实记错 51、判据写错 81、工具误用 80、结论下早了 27、误操作 8，加起来 247；第 1 节计数表一样；版本行「复查（review-r42b）之后六条」。
   - H-236「文件表改成五个（第二个提交时入库脚本只退回四个）」、H-238「标题第四个提交改的；各条里的地点到第七个提交才补上（H-243）」、H-241「严跑的两步对不上，干跑的两步碰巧对得上」都对。H-240 没改，那句现在属实。
   - H-243 到 H-247 说的事实和我上次的 6 条对得上。H-242 除了「第四个提交」那一处，其余对。

5. **PLAN（第 4 条）。** 第 129 行现在是「第三个、第四个提交处置；…；复查（review-r42b，在 2c286ca7 上）不阻塞通过，阻塞 0 条、不阻塞 6 条，第七个提交处置」。

6. **闸（第 5 条）。**
   - build-42.sh 第 84 到 98 行：trap cleanup_verify_wt EXIT 在开 worktree 之前设好（第 91 行）；跑的是 "$TMPD/$M32/patches/verify-r42.sh"（第 94 行）；FAIL 分支里 cat、tail 都带 || true，exit 1；通过后 cleanup_verify_wt; trap - EXIT。
   - gate-test.sh 照跑一遍（副本，见「不阻塞」第 3 条）：rc=0，用时 21 秒；八行结果和入库的 gate-test.txt 把时刻、随机目录名、施工工作区路径换成占位之后逐行相同——改前 early-exit、missing、sigterm 三条都是「worktree 留下（1 → 2）；留下的 verify-tmp.* 目录 1」，改后四条都是「回到 1；目录 0」，rc 是 0、1、1、143，暂存的树八次前后都相同。new missing 那条最后一步是「bash: /tmp/bot-wt/verify-tmp.UT81AB/work…」，说明跑的确实是暂存树里那一份。
   - README 第 122 行起的第 6 节那张表就是 gate-test.txt 的 11 行；「读法」和表对得上。入库的 gate-test.txt 和 /tmp/r42-run/gate-test.txt 逐字节相同。
   - 主仓里游离的「tmp: 核对用的一次性提交」现在 7 个：原来的 3 个，加第七个提交的 4 个（10:11:03、10:14:33、10:15:20、10:15:56）；最后一个的树和 aaaacc1e 逐字节相同。/tmp/bot-wt 下没有留下的 verify-tmp.*。

7. **注释（第 6 条）。** build-42.sh 第 6 行「五个文档先退回 d4dee199 再重放；第二个提交时只有 docs-r42a、四个文档…→ 提交之前先核对（第 6 步）」，第 35 行「五个文档…（第二个提交时是四个）」；README 第 160 行复现那句是「五个文档」；verify-r42.sh 第 3 行「输出目录里的 verify.out 一开始清空（其余文件当遍重写）」。再 grep「四个文档」，剩下的都是讲这件错事的地方。

8. **入库的复查结论。** m32 的 reviews/ 里 recheck42-1b.md、recheck42-1b-prompt.md、recheck42-1-prompt.md 和 /tmp/r39-run/keep/ 下的、和原件逐字节相同；原件的修改时间 09:59:54、09:33:31、09:00:24，sha256 前 16 位和 mk32.py 的 REV_SHA 一样。

9. **work/LOG.md。** 第 3118 行「(4)」、第 3120 行的两处改动，和新加的第 3126 行「复查」、第 3128 行「处置（第七个提交）」，和事实对得上。

没核的：
- 作者提交之后那一遍 verify（PR 正文说的）没留输出（/tmp/r42-run 里没有），我自己在干净克隆上重跑的一样。
- d4dee199、0f8bbc7d 两条里核对脚本是在哪里跑的（前两个提交的事，没留输出）。
- f299eb47 那一遍 verify（同上次：运行目录在那之后变了，重跑不了）。
- 「git worktree add 失败」那条路没试。
