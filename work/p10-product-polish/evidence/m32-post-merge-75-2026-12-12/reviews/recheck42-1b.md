复查 recheck42-1b（PR #76，0f8bbc7d..2c286ca7 四个提交）：不阻塞通过——阻塞 0 条、不阻塞 6 条。任务书 8 条都核了：verify-r42.sh 在 2c286ca7 的干净克隆上 PASS，7576d57f 那版 FAIL，垫片让 mk32 失败时 FAIL；m32 的 2b 表、accept/ 四个文件、20 张截图、两页 merge.txt、五个文档里的数都对。不阻塞的 6 条是：m32 文件表漏了 patches/ 的三个文件（第六个提交带进来的）、H-238 的处置只做了一半、幻觉日志几栏措辞不准、PLAN 一处写错、build-42.sh 的闸有两条路会留下一次性 worktree（临时提交每次都留在对象库里）、「四个文档」的注释没跟上。

约定：M32 = work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12；我的克隆是 /tmp/r42-review/copy3（git clone --shared，2c286ca7，跑前跑后 git status 都是干净的）；我的输出都在 /tmp/r42-review/rb-out/ 下。没有跑全量和验收清单。

## 阻塞

无。

## 不阻塞

1. **m32 的 README 文件表漏了 patches/ 里的三个文件：docs-r42b.py、msg-r42b.txt、msg-r42b0.txt（第六个提交 2c286ca7 带进来的退步）。** docs-r42b.py 是往幻觉日志写 H-236 到 H-240 的那个脚本，文件表里现在没有它。原因在 mk32.py：SRC（第 22 到 31 行）没有这三行，第 276 行的 pat 和第 278 行的文件表都从 SRC 来；DESC 里那三个键文件表用不上。顺带：mk32.py --write 的「入库之后被换掉了」核对（第 305 行）也不再管这三个文件。
   - cd M32 && for f in patches/*; do grep -qF "$(basename $f)" README.md || echo 没点到 $f; done → 没点到 docs-r42b.py / msg-r42b0.txt / msg-r42b.txt（其余 10 个都点到）
   - git show <rev>:M32/README.md | grep -c docs-r42b → 7576d57f:1，f299eb47:1，2c286ca7:0（msg-r42b 同样 1、1、0）

2. **H-238 的处置只做了一半：PR 正文「核对」一节的标题说「每一项写明在哪里跑的」，但三个文档守卫和证据目录的 sha256sum -c 这两项，各条里还是没写在哪里跑。** 它们不在干净检出上：是 build-42.sh 第 67 到 71 行在施工工作区里、git add -A（第 66 行）之后跑的。work/LOG.md 第 3118 行「(4) PR 正文「核对」一节写明每一项是在哪里跑的」和 H-238 的「后果与纠正」都写成了已经做到。
   - gh pr view 76 --json body -q .body（头 2c286ca7，09:47 前后取，7249 字节）第 23 行是标题；4e16220f、7576d57f、f299eb47、2c286ca7 四条里核对脚本写了「在它的干净检出上」，守卫和 sha256sum 在第 25 到 30 行每一处后面都没有地点（d4dee199、0f8bbc7d 两条连核对脚本也没写）：grep -noE "三个文档守卫[^。；]{0,40}|sha256sum -c. 都是 rc=0[^。]{0,30}" → 每一处后面直接是句号或分号
   - /tmp/r42-run/build-42.out 第 71 到 79 行：37 passed in 2.20s、m1 到 m32 八个 sha256sum -c rc=0（入库脚本在 /tmp/bot-wt/r42 里打的）

3. **幻觉日志六行里有三栏措辞不准（事实本身都对）。**
   - H-240「后果与纠正」写「在 PR #76 正文和 work/LOG.md 里更正」。LOG 第 3118 行有（「H-240：4e16220f 的提交说明写「四个文件」，实际五个」）；PR 正文里没有：grep -nE "实际五个|五个文件|四个文件|README 里嵌|只动 m31" pr76-body-live.md → 没有输出，4e16220f 只出现在第 13、26、40 行，都没提文件数。
   - H-241 和 LOG 第 3120 行写「四步的 grep 都对不上」。实际只有两步对不上：7576d57f 那版第 17 行是 grep -qF "$N：rc=0；$2"，干跑时 $2 是「干跑」，而那一行是「docs-r42a 再干跑：rc=0；干跑 4 个文件；…」，正好是它的前缀，碰巧对得上。照那一版的串逐条试 → 对不上 docs-r42a --strict-first、匹配 docs-r42a 再干跑、对不上 docs-r42b --strict-first、匹配 docs-r42b 再干跑。结论「整遍必然 FAIL」不受影响（我重跑也是 FAIL）。
   - H-236「后果与纠正」写「文件表改成四个」。文件表现在写的是五个（README 第 110 行：「五个文档先退回基线再重放——第二个提交时是四个，第四个提交的文档脚本开始也改幻觉日志」）；LOG 第 3118 行的说法（写明第二个提交时只退回四个）才是准的。

4. **PLAN 第 129 行把「第三个、第四个提交处置」改成了「第三个到第五个提交处置」。** 只读审查的 5 条是在第三、四个提交处置的（PR 正文第 14、40 行「处置在 4e16220f、7576d57f」，LOG 第 3118 行的标题是「处置（第三个和第四个提交）」）；第五个提交是 H-241 的更正，不是审查意见。
   - git show <rev>:work/p10-product-polish/PLAN.md | grep '第 42 轮（进行中）' → 7576d57f、f299eb47：「第三个、第四个提交处置（…）」；2c286ca7：「第三个到第五个提交处置」

5. **build-42.sh 的「提交之前先核对」：两条路会留下一次性 worktree；临时提交每次都留在对象库里。暂存区不会被动（四种情况前后都一样），不过就 exit 1 也成立。**
   - 做法：把第 76 到 82 行原样拿出来（只把 /tmp/bot-wt/ 前缀换到沙盒目录，diff 只有第 76 行），在一个小仓里配四种核对脚本各跑一遍（脚本在 /tmp/r42-review/rb-out/pc-test.sh，输出里「游离提交」行数是累计的）
   - 核对脚本建了 verify.out 之后失败 → rc=1，worktree 条数回到 1 ✓；通过 → rc=0，条数 1 ✓
   - 核对脚本不存在、或者在建 verify.out 之前就退出（verify-r42.sh 第 10 行「检出不干净」就是这个时序：exit 2 在第 11 行建 verify.out 之前）→ rc=1，但 worktree 条数=2、.git/worktrees 里留着 verify-tmp.*。原因：第 81 行 else 分支的 cat "$Q/verify-precommit/verify.out" 在 set -e 下失败就退出，走不到后面的 git worktree remove；整个脚本没有 trap
   - 入库脚本跑到一半被 SIGTERM → rc=143，条数=2
   - 四种情况 git write-tree 前后都是同一个树（暂存区没动）
   - 主仓里现在就有三个：git fsck --unreachable --no-reflogs 查到 93628ace 08:44:49、2f8c7df8 08:57:33、4e6f59d3 08:58:08，都是「tmp: 核对用的一次性提交（不入库）」，不在任何分支上（git branch -a --contains 4e6f59d3 没有输出，git log --all 里 grep 不到；gc 才收）。93628ace 的树和 f299eb47 相同，4e6f59d3 的树和 2c286ca7 相同。/tmp/bot-wt/ 下没有留下的 verify-tmp.* 目录
   - 另：第 80 行跑的是主工作区里那份 verify-r42.sh（M32 是相对 R 的路径），不是暂存树里那份；这一次两者相同

6. **「四个文档」的注释没跟上（H-236 讲的就是这个四和五）。**
   - build-42.sh 第 6 行「文档脚本 docs-r42a（四个文档先退回 d4dee199 再重放）」、第 35 行「# 4) 文档：四个文档先退回 d4dee199 的状态，从头重放」，而第 36 行退回的是五个（多一个 AI-HALLUCINATION-LOG.md）；grep -nE "四个文档" M32/patches/build-42.sh → 6、35 两行。第 6 行的「顺序」也没写第 6 步（提交之前先核对）
   - README 第 118 行（复现）「这一轮的四个文档从 d4dee199 重放」，而 verify-r42.sh 第 2 行和 README 第 110 行写的都是五个
   - 小事一桩：verify-r42.sh 第 3 行注释「输出目录一开始清空」，代码只清 verify.out（第 11 行）。不影响结果：每个文件当遍都会重写，垫片实验里 mk32.out 被截成 0 字节

## 核过的

1. **范围。**
   - git diff --name-only 0f8bbc7d 2c286ca7 | wc -l → 49；git diff --shortstat → 49 files changed, 1236 insertions(+), 59 deletions(-)
   - git diff --name-only 0f8bbc7d 2c286ca7 -- scripts app | wc -l → 0
   - 49 个 = 20 张截图 + 5 个文档 + m31 的 5 个 + m32 的 19 个
   - gh pr view 76：OPEN，头 2c286ca7，底 main，updatedAt 2026-12-12T14:00:27Z

2. **verify-r42.sh。**
   - 2c286ca7 的干净克隆：bash M32/patches/verify-r42.sh /tmp/r42-review/copy3 /tmp/r42-review/rb-out/d1 → 八步都是 rc=0、「五个文档和提交里的逐字节相同」、「mk32 重出：rc=0；这一页和重出来的一样（120 行，52 个文件）」、「检出还原干净」、VERIFY RESULT: PASS、rc=0（real 0.884s）；检出前后 dirty=0。输出在 /tmp/r42-review/rb-out/d1.out、d1/verify.out
   - 7576d57f 那版：git worktree add --detach 到 7576d57f 上跑 → VERIFY RESULT: FAIL、rc=1。那一版第 17 行是 grep -qF "$N：rc=0；$2"（新的是 $3）。输出在 /tmp/r42-review/rb-out/d2.out
   - 作者留的输出：FAIL 那一行在 /tmp/r42-run/verify-b3b.out，不在任务书说的 verify-b3b/verify.out 里（那个文件只有七行过程，核对脚本不把结论行写进 verify.out）
   - 垫片（沿用 d1 这个输出目录，PATH 前置一个只拦 mk32.py 的 python3，别的照常转给真 python3）：S1 末行相同但 rc=1、S2 rc=0 但末行不同、S3 kill -9 → 三次都是 VERIFY RESULT: FAIL、rc=1，前八步照常 rc=0，检出干净；S3 时 mk32.out 是 0 字节（上一遍的不会被读到）。输出在 /tmp/r42-review/rb-out/d1-S1.out、d1-S2.out、d1-S3.out
   - 三个运行目录没被写：find /tmp/r39-run /tmp/r41-run /tmp/r42-run -newer /tmp/r42-run/recheck42-1b-prompt.md | wc -l → 跑前跑后都是 0

3. **build-42.sh 的「提交之前先核对」。** 正常的两条路是对的（不过 rc=1、worktree 删掉；通过 rc=0、删掉），暂存区四种情况都没动；漏洞见「不阻塞」第 5 条。作者的 /tmp/r42-run/verify-precommit.out 只有 08:58 那一遍（PASS，120 行 52 个文件）：08:57 那一遍被覆盖了（目录先 rm -rf，文件是 > 重定向）。

4. **幻觉日志。**
   - 主表：grep -cE '^\| *H-[0-9]+' → 241；编号 H-01 到 H-241，sort | uniq -d → 0（没有重复）
   - 类别（第 3 栏）：事实记错 46、判据写错 80、工具误用 80、结论下早了 27、误操作 8，加起来 241，和第 1 节计数表（第 15 到 19 行）一样；版本行写的是「只读审查之后五条，第四个提交之后自己又查出一条」
   - H-236：0f8bbc7d 的 README 第 48 行写「五个文档」，当时 build-42.sh 第 31 行只退回四个 ✓；开头两句和 review-1.md 第 2 条对得上 ✓；「起止时刻、提交数改成算的」✓（mk32.py 第 135、138、142 行有断言）
   - H-237：0f8bbc7d 的 m31、m32 merge.txt 写的都是 --date=format:%m-%d_%H:%M:%S（下划线）✓；现在 mk31.py 第 145 行、mk32.py 第 182 行各有一个 LOGCMD ✓；两页 merge.txt 在 4e16220f、7576d57f 各改 1 行 ✓
   - H-238：事实 ✓（上一份审查的第 4 条）；「更正」只做到一半，见「不阻塞」第 2 条
   - H-239：0f8bbc7d 的 build-41.sh 第 2 行、build-42.sh 第 2 行都是「可以重跑：已经一样的不动，有一份不一样的就拒绝」✓；现在两份头注释都改了 ✓；build-42.sh 在暂存之前打出 patches/ 相对 HEAD 的改动（2c286ca7 是第 64 行，7576d57f 是第 50 行）✓
   - H-240：git show --stat 4e16220f → 5 files changed（README.md、SHA256SUMS、merge.txt、patches/build-41.sh、patches/mk31.py），提交说明写的是「只动 m31 的四个文件」✓
   - H-241：7576d57f 的 verify-r42.sh 第 17 行 ✓；b76d0504 是 12-12 07:16「第 41 轮第一笔（3/3）」，动过 m31 的 verify-r41.sh ✓
   - 出处栏：LOG 第 3116 行「只读审查」、第 3118 行「处置（第三个和第四个提交）」、第 3120 行「更正（第五个提交）」都在 ✓；m32 的 reviews/ 两份和 /tmp/r42-review/review-1.md、/tmp/r42-run/review42-1-prompt.md 逐字节相同（cmp）✓；原件修改时间 stat → 08:36:24、08:10:55 ✓

5. **m32 的 README 和 accept/。**
   - 2b 表：README 第 31 到 44 行 14 行，和 accept/summary.txt 的步骤、rc、用时逐项相同（diff 是空的）✓
   - summary.txt 头一行「repo: f00298eb 」，末两行「结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0 08:44:32」「和期望一致的步骤：14；不一致的步骤：0」✓
   - 起止：README 第 25 行「08:21:51 起跑，08:44:32 收」= driver.out 两行、run.out 首末行（accept start 08:21:51 / accept rc=0 08:44:32）✓
   - 四个文件逐字节相同 ✓：summary.txt、run.out、driver.out 对 /tmp/r42-run/accept/ 下的原件；accept-driver.out 的原件在 /tmp/r42-run/accept-driver.out（不在 accept/ 里，mk32.py 第 22 行写的也是这个来源），cmp rc=0
   - merge.txt：m32 的 git log --format="%h %p %ad %s" --date="format:%m-%d %H:%M:%S" -n 6 f00298eb → 6 行逐字节相同；m31 的 -n 7 51523a64 → 7 行逐字节相同 ✓；两页 gh pr view 那一行和现在的输出也逐字节相同 ✓
   - SHA256SUMS 51 行、sha256sum -c rc=0；目录里除它自己正好 51 个文件（所以是 52 个）✓

6. **shots/。**
   - 20 张和 /tmp/r39-run/keep/shots42/ 逐字节相同（比了 20，不一样 0）✓
   - 再往上游对（collect-shots.sh 是从 /tmp/r42-run/accept/ 拷的）：13 张对 accept/shots/、3 张对 accept/ac1-run/shots/、4 张对 accept/demo-run/shots/，都相同；修改时间 08:30 到 08:44，在这一遍的起止里 ✓
   - 尺寸：17 张 1320×860，foot 三张 1319×859，和 README 第 50 行一样 ✓
   - 四张打开看了，README 第 2c 节的四行都没说错：
     - clean-install/03-chief-opening.png：Today 8:40 AM，开场三句逐字相同，Chief 的角标是星，输入框 Message Chief ✓
     - fi/03-wrong-key.png：8:37 AM，红点「LiteLLM (local) refused this request (400).」、灰框「No connected db.」、Retry、Technical details，左栏有「SuperAgent 记账」✓
     - demo/after-uninstall-1.png：左栏没有「SuperAgent 记账」，群「You, Chief, Recorder-A」和 Recorder-A 都在，8:43 AM 的开场逐字相同 ✓
     - foot/03-bot-preset-dropdown.png：Team → TEAM_TOOLS，下拉五项、打勾在 DS Bot default (Standard)、Minimal mode 的红字、Folder 是 Team workspace ✓

7. **文档。**
   - work/LOG.md 第 3122 行（重跑清单）：08:21:51、08:44:32、14 和 0、accept rc=0、结束时那一行、第 1 步 470 passed, 11 subtests passed in 217.12s (0:03:37)、第 11 步 164 秒 T+159.4、第 12 步 228 秒、起跑负载 6.14，都和 summary.txt、run.out、driver.out 相同 ✓
   - 第 3124 行（截图）：六组 3 + 4 + 4 + 3 + 3 + 3 = 20 ✓；开场那句和 README、截图相同，第 40 轮那句和 m31 的 README 相同 ✓；classroom-A.txt 在 README 里有 ✓
   - docs/product/ACCEPTANCE.md 第 107 行：还是 3 格；行尾是第 42 轮那一段（08:21:51–08:44:32、14 步一致 0 步不一致、app=0 engines=0、470 passed…217.12s、证据 m32 的 accept/、上一次是第 40 轮在 9cb10cef 上）✓
   - RELEASE-NOTES：「合并」一条的「没有重跑」里去掉了「入库的验收清单」；新加「重跑验收清单」一条，数和 summary.txt 一样 ✓
   - PLAN 第 129 行：验收清单那半句 ✓；审查那半句见「不阻塞」第 4 条
   - 三个文档守卫在 copy3 上：37 passed in 2.26s，rc=0 ✓；m1、m26 到 m32 八个目录 sha256sum -c 都是 rc=0 ✓

8. **PR 正文（7249 字节 53 行；和 /tmp/r42-run/pr-body-76.md 只差末尾一个换行）。**
   - 提交表：4e16220f（两处说法改正）✓；7576d57f（README 和断言、头注释、改动清单、reviews/、H-236 到 H-240）✓；f299eb47（第 2 个参数、必然 FAIL、闸、H-241）✓；2c286ca7（14 和 0、08:21:51–08:44:32、20 张、文档补记）✓
   - 核对一节：7576d57f 那条 ✓（FAIL、第 17 行）；2c286ca7 那条 ✓（提交前 PASS 是作者的输出，游离提交 4e6f59d3 佐证它跑过；提交后 PASS 八步、120 行 52 个文件我重跑一样；37 passed、八个 rc=0 我在 copy3 上重跑一样）；标题那半句没做到，见「不阻塞」第 2 条
   - 验收清单一节：驱动、起止、14 和 0、结束时、第 1、11、12 步的数、20 张 ✓
   - 只读审查一节：review-r42a 阻塞 0 条、不阻塞 5 条 ✓（review-1.md 第 1 行）；__R2__ 留着 ✓

## 没核的

- f299eb47 那一遍 verify（「六步…68 行、26 个文件」）只有作者的 /tmp/r42-run/verify-b3c.out。现在重跑不了：运行目录在那之后变了（我在 7576d57f 上重跑时，mk32 那一步就因为「入库之后被换掉了 patches/mk32.py」是 rc=1）。f299eb47 的改正本身是看代码确认的（第 17 行用 $3），2c286ca7 上的 PASS 是我重跑的。
- 作者 08:57 那一遍提交前核对的输出没留下（见「核过的」第 3 条）。只知道它存在：游离提交 2f8c7df8 和 2c286ca7 差 mk32.py 5 行、README、SHA256SUMS（都是 2b 表的写法），verify-r42.sh、docs-r42d.py 没差。
- 另外 16 张截图没打开（任务书只点了 4 张）；「作者逐张亲眼看过」没法核。
- 全量、model_check、验收清单没有重跑（任务书不让）；470 passed 等数是从 summary.txt 读的。
- PR 正文「核对」一节里 d4dee199、0f8bbc7d、4e16220f 那三条（verify-r41.sh 在 4e16220f 上「五个文档和提交里的不一样、整遍 FAIL」等）是前两个提交的事，只读了，没重跑。
- 「上一次整遍跑是第 40 轮在 9cb10cef 上」「20 单元上一次是第 37 轮在 9a737779 上」：只对了 ACCEPTANCE、LOG 里有这两个提交号，没有往回追。

结论：不阻塞通过
