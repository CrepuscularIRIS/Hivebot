通过；阻塞 0 条、不阻塞 7 条（M1 到 M7）。N1 到 N7 的处置方向都对、实质都落到了文件里：mk36.py 的 own()/own_rd()/own_mt() 做到了「/tmp/r44-run 里在就以它为准、不在就只用树里入库的那一份」（我另换了八种情形，该拦的都拦下、该回退的都回退）；第 3 节的依据换成了更宽的那一个，调到的脚本确是从 accept.sh、demo-run.sh 里读出来的，没有漏；verify-r41.sh 在 038728a7 的干净检出里重跑 PASS，三个文档守卫 37 passed，m36 的 SHA256SUMS rc=0，抽的 6 组数回到原件都对。不阻塞的七条里最要紧的是 M1：ext-test.py 的情形 B 自己硬读 /tmp/r44-run/docs-r44a.py，/tmp/r44-run 一清掉，verify-r41.sh 整个是 FAIL（我用 bwrap 把那个目录挡成空目录实测的；m35 的 verify-r39.sh 是同一个毛病）——README「它清掉之后这里照样跑得通」和 verify-r41.sh 头注释「不在也跑得通」现在不成立。其余六条是：第 3 节「都不读这些」说满了（清单第 1 步的全量 pytest 读）、「幻觉日志共 280」实际是 279、PR 正文「五个文档」在这个提交之后不对（改了六个）、「gh pr merge 自己的输出是空的」核不了、H-279 里留着一个占位和三处指错的段名、一次没记的白跑（改 PR 正文的补丁脚本第一遍断言失败）和两处小处。建议 M1 在合并前改掉（ext-test.py 一行的事，README 和头注释两句话跟着改准）；M3 的两处在 PR 正文里改；其余随下一个提交处置。

路径约定：仓库里的路径都相对检出 /tmp/bot-wt/r45-review（038728a7）；M36 = work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12。

## (1) N1 的处置

**mk36.py 这一层是对的；整条核对脚本在 /tmp/r44-run 清掉之后跑不通（M1）。**

核过的：
- own()（M36/patches/mk36.py:37–49）：原件不在 → 用树里的（树里也没有才断言）；在、和树里逐字节相同 → 过；在、不一样 → 不带 --write 断言「树里入库的和 /tmp/r44-run 里的不一样」，带 --write 以原件为准盖回树里；在、树里没有 → 不带 --write 断言「树里还没有这一份，要先 --write」。own_rd()（:50–51）先过 own() 再读树里的那一份；own_mt()（:52–56）原件在就取它的修改时刻、要和记下的相同，不在就用记下的值。OWN（:33–36）12 项，:132 先逐项过 own()。
- 我换的八种情形（都在 /tmp/r44-review/r45b/ 下，改的是我自己的检出和拷贝）：
  - 只把树里入库的 msg-r44b.txt 改一个字节、干跑 → rc=1，`AssertionError: ('树里入库的和 /tmp/r44-run 里的不一样', 'patches/msg-r44b.txt')`；
  - 只把树里那一份删掉、干跑 → rc=1，`('树里还没有这一份，要先 --write', …)`；
  - 树里那一份被改掉、--write → rc=0，树里那一份又和 /tmp/r44-run 的原件逐字节相同，检出干净；
  - 假的原件目录（cp -p，保留修改时刻）里只把 verify-r41.sh 改一个字节 → rc=1，`(…, 'patches/verify-r41.sh')`；只把 msg-r44b.txt 改一个字节 → rc=1，`(…, 'patches/msg-r44b.txt')`；
  - 字节全对、只把审查结论的修改时刻动一下 → rc=1，`('reviews/review45-1.md', '17:42:29', '17:12:23')`；没带 -p 拷的一整个目录（修改时刻都是现在）→ rc=1，同一条；
  - 原件目录不在、树里那一份也不在 → rc=1，`('树里入库的那一份和 /tmp/r44-run 里的都不在', …)`。
- ext-test.py 的三种情形（M36/patches/ext-test.py:27–34）各说明一件事：A（:27–28）把 W 换成不存在的目录，重出来的一样；B（:29–32）原件里 docs-r44a.py 多一行，拦下；C（:33–34）把 Q 换成不存在的目录，`FileNotFoundError`、rc=1——是明确失败，verify-r41.sh:26 靠汇总行判，不会悄悄过。我重跑三行和 /tmp/r44-run/verify-r41.out/ext-test.out 逐字节相同。
- README:88 和 verify-r41.sh:5 都写了（/tmp/r43-run 必须在；/tmp/r44-run 在就逐字节比、不在用树里的）。写是写了，最后半句不对，见 M1。

## (2) N2 的处置

**依据比原来的站得住；取调用的那一段是真的；没有漏。**

核过的：
- 第 3 节（README:33）现在的依据是「相对 4eedec91 的全部改动只有 m35 的 54 个文件和六个文档（共 60 个），清单不读它们」。60 = 54 + 6 上一轮核过；mk36.py:42–46 有断言。
- mk36.py:79–86：`ACC`、`DEMO` 是从检出里的 m15-wait-window-2026-12-09/scripts/accept.sh 和 scripts/demo/demo-run.sh 读出来的，:80 用正则取「证据目录/脚本」对，:81–84 断言正好是那 10 对，:85 断言 7 个目录，:86 断言这 7 个目录加 scripts/demo、scripts、app 相对 4eedec91 的改动数是 0。我用同一个正则独立跑了一遍，也是这 10 对、7 个目录；再往下查一层（这 10 个脚本、fresh-boot.sh、provision.sh、scripts/lib 里引到的证据脚本）只多出 m2-ui-footprint 的 close-browser.mjs 和 settle-home.sh，都在这 7 个目录里。上一轮我列的调用和它一样，没有漏的。
- ACCEPTANCE:164、LOG:3182 的说法和第 3 节一致。
- 说满了的一处和一处括号：M2。

## (3) N3 到 N7 的处置

逐条对过：
- N3：H-274、H-275、H-276 的「何时」改成「第 43 轮收尾……（记在第 44 轮第一笔）」（AI-HALLUCINATION-LOG.md:302–304），和盘上的时刻一致；LOG:3180 的小标题改成「这一笔记下的四次白跑」；第一个提交的说明和 docs-r44a.py 不回改、README:45 记了一句。对。
- H-275 并进 --help 那一次（:303）：和 /tmp/r43-run/g-help.out（16:37:46，FileNotFoundError 找 --help/work/LOG.md）对得上。对。
- N4：README:5、:64 和 LOG:3176、:3184 改成「只留下退出码那一行」——前半句对；后半句见 M4。
- N5：README:6、:27、:71，RELEASE-NOTES:5，LOG:3178 都加了「名单沿用上一页；其余 35 个由 evidence_checksums_test 管」；mk36.py:126–127 断言 47 个和那条测试名在。对。
- N6：--help 并进 H-275；build-50 第一遍写明是作者在屏幕上看到的（README:48），strict-a.txt 和第二遍的 docs-r44a.out 逐字节相同（上一轮核过）。说法是老实的。
- N7：LOG:3176 第一段点全了第一个提交的 16 个文件。对。「PR 正文改成五个文档」这一处现在不对了，见 M3。
- K-086：KNOWN-ISSUES:3（头一行加了第 44 轮、K-086）、:28（在第一节「还没修的」里）、PLAN:123 三处说法一致；「一个小时内又犯」对得上（H-272 记在 16:40 前后的第三个提交里，mk36.py 是 16:53:59 写的）。「m35、m36 各自改成『原件不在就只用树里入库的那一份』」只对 mk35.py、mk36.py 成立，见 M1。

## (4) 重出和数

- 在 /tmp/r44-review/r45b/ 下 `git -C /tmp/bot-wt/r45-review worktree add --detach …/wt 038728a7`（游离、porcelain 空、被忽略的文件 0 个），17:41:35 跑 `bash M36/patches/verify-r41.sh <检出> <输出目录>`：

```
docs-r44a --strict-first：rc=0；已写 6 个文件；已改 4、新加 5、已有 0
docs-r44b --strict-first：rc=0；已写 6 个文件；已改 17、新加 4、已有 0
docs-r44b 再干跑：rc=0；干跑 6 个文件；已改 0、新加 0、已有 21
六个文档和提交里的逐字节相同
m36 重出（第一次，只比对）：这一页和重出来的一样（98 行，25 个文件）
m36 重出：rc=0；这一页和重出来的一样（98 行，25 个文件）
检出还原干净
树外原件的核对：rc=0；EXT TEST: PASS
VERIFY RESULT: PASS
verify-r41 rc=0
```

  和作者的 /tmp/r44-run/verify-r41.out/ 比，verify.out、mk36-first.out、mk36.out、docs-r44a-strict.out、docs-r44b-strict.out、docs-r44b-dry.out、line.txt、ext-test.out 八份逐字节相同。
- 在检出里：`cd M36 && sha256sum -c --quiet SHA256SUMS` → rc=0；三个文档守卫 → `37 passed in 2.21s`、rc=0（跑前跑后 `git status --porcelain --ignored` 都是 0 行）。在我的干净检出里 13 个目录 13/13、47 个带清单的目录 47/47。
- 抽的数：
  1. 结论 `reviews/review45-1.md`「118 行，sha16 `6e33da93c00fa047`，mtime `17:12:23`」（README:37）→ /tmp/r44-run/keep/review45-1.md：sha256 前 16 位相同、118 行、17:12:23；树里那一份和它逐字节相同。
  2. 任务书「sha16 `23176c050c06880f`，mtime `16:58:07`，13 行」→ /tmp/r44-run/review45-1-prompt.final.md：相同。
  3. 「98 行 25 个文件」→ README 98 行、目录 25 个文件；文件表 23 行对 23 个文件一一对应，不在表里的是 README.md 和 SHA256SUMS。
  4. build-51.out:50–53 的四行（A、B、C、EXT TEST: PASS）→ 我的重跑逐字相同。
  5. 「37 passed in 1.85s」「命中 0 行」「16 files changed, 662 insertions(+), 46 deletions(-)」（build-51.out:34、:48、:57）→ guard-b.txt 相同；和 `git log --stat 6db1ddb7..038728a7` 的合计相同。
  6. 「17:31:32」→ /tmp/r44-run/verify-r41.out 的文件时刻 17:31:32；「工具误用 89 → 91、判据写错 89 → 90」→ 按行数是 91 和 90；「47、35、12」→ 47 个带清单的目录。
- 新记的三条：H-278（AI-HALLUCINATION-LOG.md:306）说的和核过的一致（N1 的做法、rc=1、纠正的办法）。H-277（:305）、H-279（:307）没有落盘的原件，只核了不矛盾：H-277 那一次之后 pr-body-79.md 和任务书是同一秒写成的（16:58:07）；H-279 的 `ReferenceError（PIPESTATUS is not defined）` 就是 JS 模板把美元符号加花括号当插值时会报的，时刻和 patch-mk36b.py、fix-patch.py（都是 17:26:26）对得上。
- 说过头的、记错的：M3、M4。该记而没记的：M6。

## 逐条

### M1（不阻塞；问 1、3）ext-test.py 自己硬读 /tmp/r44-run，/tmp/r44-run 清掉之后 verify-r41.sh 是 FAIL
- 文件和行号：M36/patches/ext-test.py:29（情形 B 无条件 `shutil.copyfile("/tmp/r44-run/docs-r44a.py", …)`）；M36/patches/verify-r41.sh:32–35（最后一步无条件跑 ext-test.py，不是 PASS 就 FAIL）；M36/README.md:88（「它清掉之后这里照样跑得通」）、verify-r41.sh:5（「/tmp/r44-run 不在也跑得通」）、README:80（文件表里的说法）；docs/product/KNOWN-ISSUES.md:28、work/p10-product-polish/PLAN.md:123（「m35、m36 各自改成……」）。
- 证据：把入库的 verify-r41.sh 原样在 bwrap 的挂载名字空间里跑，/tmp/r44-run 挡成空目录（只对这一个进程有效，外面数过还是 50 项）：前七行全过（mk36 的回退是好的），然后 `树外原件的核对：rc=1；FileNotFoundError: [Errno 2] No such file or directory: '/tmp/r44-run/docs-r44a.py'`、`VERIFY RESULT: FAIL`、rc=1。ext-test.py 停在 :29，情形 A 之后的 B 没跑完。同样的做法跑 m35 的 verify-r39.sh、把 /tmp/r39-run 和 /tmp/r38-run 挡掉：也是 `VERIFY RESULT: FAIL`（停在 m35 的 ext-test.py:29，找不到 /tmp/r39-run/keep/review44-2.md）。失败得很明白，不是假 PASS。
- 建议：情形 B 改成从树里入库的那一份拷到临时目录、再改一个字节，不去读 /tmp/r44-run（这样 A、B、C 三种情形都不依赖那个目录在不在）；m35 的那一份一起改，可以并进 K-086 那一笔。改好之前 README:88 和 verify-r41.sh:5 的后半句先改准（「mk36 重出不依赖它；ext-test.py 的情形 B 要它在」）。K-086 的「未修」里补一句：两页的核对脚本整体在运行目录清掉之后还是 FAIL。

### M2（不阻塞；问 2）第 3 节「都不读这些」说满了
- 文件和行号：M36/README.md:33；M36/patches/mk36.py:78（注释）。
- 证据：清单第 1 步就是全量 pytest（m15-wait-window-2026-12-09/scripts/accept.sh:58 `step 01-pytest 0 python3 -m pytest -q scripts/tests`），里面的 product_docs_tables_test.py、newcomer_docs_test.py 读六个文档，evidence_checksums_test.py 读 m35 的 SHA256SUMS。不读 m35 和六个文档的是清单的第 2 到 12 步和演示脚本。第 1 步读的那部分在合并提交上跑过（478 passed，就是这一页第 2 节），所以「清单不用重跑」的结论不变。另：README:33「验收清单（m15 的 …accept.sh 和演示脚本（…）」少一个右括号；PR 正文「回测的读数」里那一条还是驱动那个窄的说法。
- 建议：改成「清单的第 2 到 12 步、它调的脚本和演示脚本都不读这些；第 1 步的全量 pytest 读，那一步在合并提交上跑过了」；补上括号；PR 正文那一句指到 m36 第 3 节。

### M3（不阻塞；问 3、4）两处数字不对
- 文件和行号：M36/patches/msg-r44b.txt:9 和 PR 正文第 10 行「幻觉日志共 280」；PR 正文第 3 行「实际改了五个文档（KNOWN-ISSUES 这一笔 +0 行）」。
- 证据：幻觉日志 `grep -c '^| H-[0-9]'` 是 279（H-1 到 H-279，编号不缺），按类别 91 + 90 + 63 + 27 + 8 = 279，docs-r44b.py:188 断言的也是 `range(1, 280)`；新记的是三条（H-277 到 H-279），276 + 3 = 279。KNOWN-ISSUES 这一个提交改了（`git diff --stat 6db1ddb7 038728a7`：3 行，+2 −1；加了 K-086、头一行改了），整个 PR 六个文档都改了（`git diff --stat f095e31f 038728a7` 六个都有数）。
- 建议：提交说明按老规矩不回改，PR 正文里把 280 改成 279、「五个文档」改成「六个文档（第一个提交改了五个，第二个提交又改了 KNOWN-ISSUES）」；README:49、LOG:3184 里「PR 正文改成五个文档」那一句是当时的事，可以不动。

### M4（不阻塞；问 3、4）「gh pr merge 自己的输出是空的」核不了
- 文件和行号：M36/README.md:5、:46、:64；work/LOG.md:3176、:3184；PR 正文和提交说明的 N4 那一条。
- 证据：盘上只有 pr-merge.txt 那 17 个字节（`gh pr merge rc=0`）。gh 当时打印了什么、有没有被重定向进这个文件，取决于那一段命令是怎么写的，没有记录。能说的只有「文件里只有外面记的退出码那一行」。
- 建议：把「gh pr merge 自己的输出是空的」删掉，或者写成「gh 自己的输出没有留」。

### M5（不阻塞；问 4）H-277 到 H-279 和 K-086 里的四处小错
- 文件和行号：docs/product/AI-HALLUCINATION-LOG.md:307（H-279）、:305（H-277）、:301–304（H-273 到 H-276 的「参考」）；M36/patches/docs-r44b.py:178；docs/product/KNOWN-ISSUES.md:28；work/LOG.md:3180、:3182、:3184。
- 证据：H-279 的「发生了什么」里写着 bash 的 ``DL`{PIPESTATUS[0]}`——美元符号的位置留下了一个占位 DL（docs-r44b.py:178 写的就是它）。H-277 的「参考」写「work/LOG.md 第 44 轮「只读审查」一段」，可 H-277 只在「处置（第二个提交）」那一段里（LOG:3184；只读审查那段是 3182）；K-086 的「出处」也指到「只读审查」一段，同样只在 3184。H-273 到 H-276 的「参考」还是「「白跑的四次」」，那一段的小标题已经改成「这一笔记下的四次白跑」（LOG:3180）。
- 建议：H-279 那一处改成文字「美元符号加左花括号加 PIPESTATUS[0]」（占位在 B() 之外替换，别留在正文里）；两处段名改成「处置（第二个提交）」；四处「白跑的四次」改成「这一笔记下的四次白跑」。

### M6（不阻塞；问 4）该记而没记的、待作者确认的
- /tmp/r44-run/patch-pr79a.out（17:31:58）：改 PR 正文的补丁脚本第一遍断言失败——改了 7 处之后停在「只读审查一节的 __R1__」，`AssertionError: (…, 2)`（那个锚点在正文里出现两次）；fix-pr79a.py（17:32:16）改了补丁，patch-pr79b.py（17:35:42）才过。按这一笔给 H-273 到 H-279 定的标准，这是一次白跑，日志里没有。
- build-51 也跑过两遍：strict-b.txt（17:30:16）是第一遍留下的，docs-r44b.py 在 17:31:04 重出，build-51.out（17:31:12）是第二遍的；第一遍是过还是没过盘上看不出来（strict-b.txt 和第二遍的 docs-r44b.out 逐字节相同）。同 build-50 那一次，请作者补一句。
- 建议：第一条记一条或者并进已有的；第二条在 README:48 旁边补半句。

### M7（不阻塞；问 4）小处
- M36/README.md:57–58：「## 文件表」紧接在列表后面、没有空行（mk36.py 少了一个 A("")）。
- work/LOG.md:3178「合并和回测」那一段还是驱动那个窄的说法，没有指到 m36 第 3 节（处置段里有）。
- 建议：随手改。

## 我实际做了什么核验

全部只读。在检出 /tmp/bot-wt/r45-review（038728a7）里：读更新后的 PR 正文、`git log --stat 6db1ddb7..038728a7`、六个文档的 diff、m36 的 README 全文、mk36.py 和上一个提交的 diff、ext-test.py、verify-r41.sh、build-51.sh、docs-r44b.py 里带 /tmp 和占位的行、m35 的 ext-test.py、KNOWN-ISSUES 的表头和 K-086、PLAN:123；数幻觉日志的行数和类别；`git diff --stat f095e31f 038728a7`（六个文档）和 `-- scripts app`（0 行）；M36 里 `sha256sum -c --quiet SHA256SUMS`；三个文档守卫（跑前跑后 `git status --porcelain --ignored` 都是 0 行）。在 /tmp/r44-review/r45b/ 下开了两个游离检出（038728a7、f095e31f，都核过 porcelain 空）：038728a7 上跑 verify-r41.sh 并和作者的输出逐份比、单跑 ext-test.py、13 个和 47 个目录的 `sha256sum -c`、文件表对目录、自己的脚本和审查结论对 /tmp/r44-run 的原件（12 份都逐字节相同）、calls.py 独立取一遍调用、mk36.py 的八种情形（改的是我自己的检出和 /tmp/r44-review/r45b/fakew、fakew2 里的拷贝；每一步做完都 `git checkout` 还原，收尾 porcelain 空）；用 bwrap 的挂载名字空间把 /tmp/r44-run 挡成空目录，原样跑入库的 verify-r41.sh；同样办法在 f095e31f 上挡掉 /tmp/r39-run、/tmp/r38-run 跑 m35 的 verify-r39.sh（只为核 K-086 的说法）。/tmp/r43-run、/tmp/r44-run 只读（看了 build-51.out、verify-precommit.out、verify-r41.out/、ext-test-*.out、guard-b.txt、strict-b.txt、docs-r44b*.out、mk36-w.out、patch-pr79a.out、patch-pr79b.out、fix-pr79a.py、fix-patch.py、keep/review45-1.md、review45-1-prompt.final.md）。主工作区只用了 `git rev-parse`、`git diff --cached --name-only | wc -l`、`git worktree list`。收尾：两个检出 `git worktree remove`，/tmp/bot-wt/r45-review 的 `git status --porcelain` 为空、HEAD 还是 038728a7，/tmp/r44-run 在 bwrap 外面数过还是 50 项。没做的：全量 pytest、model_check、build-51.sh、post-merge-78.sh 没有重跑；H-277、H-279 和 build-51 第一遍没有落盘的原件。
