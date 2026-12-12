通过；阻塞 0 条、不阻塞 7 条（N1 到 N7）。m36 里 10 份输出和 /tmp/r43-run/postmerge78/ 的原件逐字节相同，merge.txt 和 git 一致，「PR #78 合并之后在合并提交 f095e31f 上回测通过」站得住；verify-r40.sh 我在 6db1ddb7 的干净检出里重跑是 PASS，三个文档守卫 37 passed，m36 的 SHA256SUMS rc=0；抽的 10 组数回到原件都对；PR 正文和提交说明没有说过头的硬伤。不阻塞的七条是：mk36.py 还吃一个没写明的 /tmp/r44-run（N1，和 PR #78 复查 M3／H-272 同一类）、「验收清单不用重跑」的依据写窄了（N2，结论仍成立）、四条幻觉日志里有三条的「何时」和「这一笔里白跑的」对不上盘上的时刻（N3）、pr-merge.txt 的说法（N4）、「十二个证据目录」的说法（N5）、两处该记而没记或待作者确认的（N6）、几处小处（N7）。建议 N1、N2 在合并前顺手改掉（都是文档和 mk36.py 的小改），其余随下一个提交处置。

路径约定：仓库里的路径都相对检出 /tmp/bot-wt/r45-review（6db1ddb7）；M36 = work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12。

## (1) 回测的证据够不够

**结论：够。** 逐字节、时间线、重跑三方面都对得上；「验收清单不用重跑」的结论成立，但 driver.out 头两行写出来的依据比实际的窄（N2）。

核过的：
- 逐字节：`cmp` 十组全是 SAME——pytest.txt、model-check.txt、doc-guards.txt、verify.txt、verify/verify.out、sums.txt 对 /tmp/r43-run/postmerge78/ 下的同名文件；driver.out 对 /tmp/r43-run/postmerge78.out；pr-merge.json 对 /tmp/r43-run/pr-merge-78.json；pr-merge.txt 对 /tmp/r43-run/pr-merge-78.txt；patches/post-merge-78.sh 对 /tmp/r43-run/post-merge-78.sh（这一份就是「驱动原样入库」）。
- 时间线自洽：mergedAt 21:43:28Z = 当地 16:43:28；pr-merge-78.json 16:43:32 落盘；游离检出 /tmp/bot-wt/r42pm78 的 reflog 是 `f095e31f HEAD@{2026-12-12 16:43:47 -0500}`（现在还在，HEAD 就是 f095e31f，porcelain 空）；pytest 头一行 16:43:50 起跑，218.38 秒之后是 16:47:28，model-check 16:47:29、文档守卫 16:47:30、verify-r39 16:47:32、收 16:47:34，原件的修改时刻依次是 16:47:29.399、:30.136、:34.044、:34.093、:34.168。
- 驱动自己核过的（patches/post-merge-78.sh:12–15）：先 `worktree remove --force` 再 `add --detach`（没有旧的被忽略文件），HEAD 的短号要等于参数，`status --porcelain` 要为空，否则退出。
- 我重跑的：在 /tmp/r44-review/r45a 下另开 f095e31f 的干净检出，跑 M36 里没改的 m35/patches/verify-r39.sh，VERIFY RESULT: PASS、rc=0；verify.out 和 M36/verify/verify.out 逐字节相同；docs-r43e/f/g 的四份输出、mk35.out 和原件相同；ext-test.out 只差一行里的时刻（原件 16:47:33、我这一遍 17:08:56，那一行记的本来就是「现在」）。
- 没重跑的：全量 pytest、model_check、post-merge-78.sh（它会把 /tmp/r43-run/postmerge78/ 的原件盖掉，我没有跑）。

## (2) 数对不对

**都对。** 抽的 10 组：

| # | 数 | 原件 | 怎么核的 |
|---|---|---|---|
| 1 | `478 passed, 11 subtests passed in 218.38s (0:03:38)`、`pytest rc=0` | postmerge78/pytest.txt:9–10 | cmp SAME；sha256 前 16 位 `d983953c623e8218`，和 M36/SHA256SUMS 第 14 行相同 |
| 2 | 起跑 `16:43:50`、负载 `6.79 6.54 6.66` | postmerge78/pytest.txt:1 | 16:43:50 加 218.38 秒是 16:47:28，和下一项的 16:47:29 接得上 |
| 3 | model_check `pass=15 fail=0`、rc=0 | postmerge78/model-check.txt:17–18 | `grep -c '^ok '` 是 15，没有失败行 |
| 4 | 文档守卫 `37 passed in 2.24s`、`guards rc=0` | postmerge78/doc-guards.txt:3–4 | cmp SAME |
| 5 | verify-r39 的四行读数、`197 行，54 个文件`、PASS | postmerge78/verify.txt:2–12 | 我在 f095e31f 的干净检出里重跑，verify.out 逐字节相同 |
| 6 | 清单 `12 个目录 rc=0` | postmerge78/sums.txt（12 行）、postmerge78.out:7 | 我在 6db1ddb7 上 12/12 rc=0 |
| 7 | 收尾 `[] 负载 6.57 6.58 6.65 16:47:34`、POST-MERGE RESULT: PASS、driver rc=0 | postmerge78.out:8–10 | cmp SAME；原件修改时刻 16:47:34.168 |
| 8 | 合并：提交 f095e31f769d…、父提交 4eedec91c4eb… 和 f04799d89c99…、树 c0501548… 两边相同、提交时刻 2026-12-13T05:43:28+08:00、三个提交、60 个文件 = 54 + 6 | merge.txt:2–5 | `git rev-parse f095e31f f095e31f^ f095e31f^2` 和两个 `^{tree}`、`git log -1 --format=%cI f095e31f`、`git rev-list --reverse 4eedec91..f04799d8`、`git diff --name-only 4eedec91 f095e31f | wc -l`，全部一致；merge.txt:9–13 的五行 git log 和我重跑的逐字相同，:17 的 json 和 pr-merge.json 相同 |
| 9 | sha256 前 16 位：driver.out `d0197917bd7cb3b1`、pr-merge.json `a81a4670b5181b43`、post-merge-78.sh `2d0808fc6c908c2d` | 三份原件 | `sha256sum` 两边相同，和 SHA256SUMS 第 3、12、10 行相同 |
| 10 | 文档里的数：ACCEPTANCE「十三次」「218.38s」；PLAN「暂存区里还有 10 个文件」；幻觉日志 276 条、工具误用 89；m36「67 行 18 个文件」 | ACCEPTANCE.md:105、PLAN.md:120、AI-HALLUCINATION-LOG.md:5、:18 | 主工作区 `git -C /home/lingxufeng/bot diff --cached --name-only | wc -l` 是 10、HEAD 是 1f3f874c（没有快进）；`grep -c '^| H-[0-9]'` 是 276、编号不重不缺，按类别数是 89 / 89 / 63 / 27 / 8；README 67 行、目录里 18 个文件 |

- merge.txt：提交、父提交、树、git log、gh 的 json 都和 git、pr-merge-78.json 一致（上表第 8 行）。
- README 点到的入库文件 18 个都在。文件表 16 行对目录里的 16 个文件一一对应（`comm` 两个方向都没有多出来的）；不在表里的是 README.md 和 SHA256SUMS，m35 也是这样（52 行对 54 个文件）。
- 在检出里跑：`cd M36 && sha256sum -c --quiet SHA256SUMS; echo rc=$?` → `rc=0`（17 行全 OK）。
- 在检出里跑三个文档守卫：`python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py` → `37 passed in 2.26s`，rc=0（跑前跑后 `git status --porcelain --ignored` 都是 0 行）。
- PR 正文和 build-50.out 对得上：`37 passed in 1.94s`、十三个目录 rc=0、`命中 0 行`、`提交前核对：PASS`、`BUILD RESULT: PASS`（/tmp/r44-run/build-50.out:22–42）；提交之后的 `verify-r40 rc=0` 在 /tmp/r44-run/verify-r40.out/driver.out，文件时刻 16:56:35。

## (3) 重出

**PASS。** 在 /tmp/r44-review/r45a 下 `git -C /tmp/bot-wt/r45-review worktree add --detach …/wt 6db1ddb7`（游离、porcelain 空、被忽略的文件 0 个），跑 `bash M36/patches/verify-r40.sh <检出> <输出目录>`（17:05:09）：

```
docs-r44a --strict-first：rc=0；已写 6 个文件；已改 4、新加 5、已有 0
docs-r44a 再干跑：rc=0；干跑 6 个文件；已改 0、新加 0、已有 9
六个文档和提交里的逐字节相同
m36 重出（第一次，只比对）：这一页和重出来的一样（67 行，18 个文件）
m36 重出：rc=0；这一页和重出来的一样（67 行，18 个文件）
检出还原干净
VERIFY RESULT: PASS
verify-r40 rc=0
```

和作者的 /tmp/r44-run/verify-r40.out/ 比：verify.out、mk36-first.out、mk36.out、docs-r44a-strict.out、docs-r44a-dry.out、line.txt 六份逐字节相同。PR 正文说的「已改 4、新加 5、已有 0」「已有 9」「67 行 18 个文件」都对。

mk36.py：
- 来源清单 16 项（mk36.py:132–136）：merge.txt 是生成的；10 份来自 /tmp/r43-run（pr-merge-78.json、pr-merge-78.txt、postmerge78.out、postmerge78/ 下六份、post-merge-78.sh）；5 份来自 /tmp/r44-run（这一笔自己的 mk36.py、build-50.sh、verify-r40.sh、docs-r44a.py、msg-r44a.txt）。15 份原件现在都在；自己的五个脚本和 patches/ 里的逐字节相同。
- pr-merge.txt 是不是只有一行：是，17 字节，只有 `gh pr merge rc=0`；mk36.py:35 断言的也是这一行。
- 驱动里核对脚本那一步：patches/post-merge-78.sh:33 是 `bash $M35/patches/verify-r39.sh . "$RUN/verify"`；全文 `verify-r39` 出现 4 次、`verify-r37` 0 次，和 mk36.py:72 的断言相同。
- 十二个目录：名字和 sums.txt、post-merge-78.sh:35、mk36.py:87–88 一致，12 个目录都在、都有 SHA256SUMS；只是它们是 47 个带清单的目录里的 12 个（N5）。

## (4) 文档

逐份对着原件，**实质说法都准**：
- work/LOG.md:3176–3180 三段：合并时刻 16:43:28、父提交、树相同、三个提交、游离检出、16:43:50 起跑 16:47:34 收、各项读数、verify-r39 的四行、清单两遍 14 步一致，都和原件、git、m35 的第 3、4 节对得上。
- PLAN.md:120（快进的目标 f095e31f、之前是 4eedec91、暂存区 10 个文件）、PLAN.md:131（第 44 轮一行，没打勾）：对。
- ACCEPTANCE.md:105（最后一次整遍全过的是 f095e31f、十三次）、:164（§4 的 m36 一行，「代码、判据脚本相对 4eedec91 零改动」）：对。
- RELEASE-NOTES.md:1–6：「见下面 PR #77 那一节」指的那一节确实写着演示 3 遍、20 单元没有重跑；H-265 到 H-272 确实都是 PR #78 加的（`git diff 4eedec91 f095e31f` 里新加的 H 行就是这八条）。
- H-273：没有落盘的原件，核不了；16:35 和盘上时刻不矛盾（gen-docs-g.py 是 16:36:02）。报错原文 `invalid arguments: missing required property "new_string"` 的格式对（我这次把 description 放错位置时收到的是同一格式的报错）。
- H-274：没有落盘的原件，核不了；16:42 落在 pr-body-78.md（16:42:02）和 post-merge-78.sh（16:43:07）之间，合并只成功了一次。「H-265 那一类第四次」对（H-265 写的是三次）。报错原文 `Expected ',', got 'ident'` 对——我这次把一条带反引号的 grep 命令放进模板字符串，报的就是这一句。
- H-275：和盘上对得上——g-run.out、g-run2.out 是 0 字节（16:38:02）；build-49.sh:30–33 的结构是「脚本 rc=0 不拦、echo 一行、拷 strict-g.txt、下一行 `grep -v '已有' | tail`」，空文件让 grep 回 1，`set -euo pipefail` 在那里停（我用五行的小脚本试了，同样停在 grep，rc=1）；strict-g.txt 现在是 1072 字节（16:40:02，重跑时重新拷的）；build-49.out（16:40:09）是重跑那一份，BUILD RESULT: PASS。「何时」不对，见 N3。
- H-276：/tmp/r43-run/verify-r39.out/ 在（16:41:07），driver.out 末两行是 `VERIFY RESULT: PASS`、`verify-r39 rc=0`，对得上「建了目录重跑 rc=0」；失败那一次盘上没有痕迹，核不了。「何时」见 N3。
- 该记而没记的、待确认的：N6。

## (5) PR 正文和提交说明

没有说过头的硬伤。「scripts/、app/ 一个文件都没改」对（`git diff --name-only f095e31f 6db1ddb7 -- scripts app` 是 0 行；23 个文件里 18 个在 m36、5 个是文档）。「提交前闸那一段没有重抄、原样取 m33 的 build-43.sh」对（build-50.sh:41–44 用 sed 取 `# 6) 提交之前先核对` 到文件末尾，核了样子再 eval）。「没有新增测试」对。「没做的」和「主工作区还没有快进、暂存区 10 个文件」对。提交说明和 patches/msg-r44a.txt 相同。说过头或说不准的只有下面 N2 到 N5、N7 的措辞。

## 逐条

### N1（不阻塞；问 3、4）mk36.py 还吃一个没写明的 /tmp/r44-run，和 PR #78 复查 M3／H-272 是同一类
- 文件和行号：M36/README.md:58、:66；M36/patches/verify-r40.sh:4（头注释）、:12、:25；M36/patches/mk36.py:13（`W = "/tmp/r44-run/"`）、:132–136、:162（`assert os.path.isfile(src)`）、:172–174。
- 证据：README:58 和 verify-r40.sh:4 都只写「要 /tmp/r43-run 在」。我把 mk36.py 拷到 /tmp/r44-review/r45a/probe/ 下、只把 W 换成不存在的目录，在我的干净检出里干跑：`rc=1`，`AssertionError: ('要入库的文件不在', 'patches/mk36.py', '…/no-r44/mk36.py')`。这五个脚本树里 patches/ 都有，mk36.py 不改读树里的。verify-r40.sh:12、:25 两次都要跑 mk36.py，所以 /tmp/r44-run 一清掉，干净检出里的核对就是 FAIL。上一页为同一件事改过（m35 的 mk35.py:32–39 的 ext()：在就逐字节比，不在就只用树里的；H-272 的纠正写的是「以后加树外的来源，复现那一节同步写」）。
- 建议：自己的五个脚本照 mk35.py 的 ext() 处理；README:58 和 verify-r40.sh:4 写明。会失败得很明白（是 FAIL 不是假 PASS），所以不阻塞。

### N2（不阻塞；问 1、4、5）「验收清单不用重跑」的依据写窄了，「这三个目录」数不上
- 文件和行号：M36/README.md:7、:33；M36/patches/post-merge-78.sh:16–19；M36/patches/mk36.py:47–50；PR 正文「入库的验收清单没有重跑」那一条、提交说明第 2 条。
- 证据：头两行本身没错（我核了：`git diff --name-only 4eedec91 f095e31f -- scripts app` 0 行，加 m2-ui-footprint、m15 的 scripts 两个目录还是 0 行；四个路径在两个提交上的树哈希相同）。但清单 m15-wait-window-2026-12-09/scripts/accept.sh 调的判据脚本还在 m3-crash-recovery（:64、:69）、m2-idle-look（:74）、m3-fault-injection（:78）、m1-clean-install（:80）的 scripts 目录里，scripts/demo/demo-run.sh:83、:119 还从克隆下来的库里用 m1-clean-install、m1-main-path 的；驱动查的两个目录只是其中一部分。README:33 说「都在这三个目录里」，驱动查的其实是四个路径。结论仍然成立，靠的是另一个更宽的事实：`git diff --name-only 4eedec91 f095e31f` 一共 60 个文件，全是 m35 的 54 个和六个文档（mk36.py:42–46 有断言），清单和它调的脚本里没有一处读这六个文档或 m35（grep 过 scripts/ 和这七个证据目录）。另两处小的：清单第 11、12 步克隆的是公开仓库当时的主干（m35 README:29），现在重跑克隆到的是 f095e31f 而不是 4eedec91，代码相同，不影响结论；post-merge-78.sh:16 用 `git diff --stat | tail -n 1`，git 报错时也是空串，一样会印出 `[]`。
- 建议：§3 把依据写成「相对 4eedec91 的全部改动只有 m35 的 54 个文件和六个文档，清单不读它们」；「这三个目录」改成实际查的四个路径，或者把清单真正调用的几个 scripts 目录都列进 CRIT。

### N3（不阻塞；问 4、5）「这一笔里白跑的四次」的时间归属，H-275、H-276 的「何时」
- 文件和行号：docs/product/AI-HALLUCINATION-LOG.md:301（H-273）、:303（H-275）、:304（H-276）；work/LOG.md:3180；M36/patches/msg-r44a.txt:1（提交说明的标题）；M36/patches/docs-r44a.py:3。
- 证据：四条里 (1) 16:35、(3) 约 16:38 到 16:40、(4) 16:41 都在 PR #78 合并（16:43:28）之前，是第 43 轮收尾的事——盘上的时刻是 gen-docs-g.py 16:36:02、g-run.out 16:38:02、docs-r43g.py 16:38:25、f04799d8 提交 16:40:49、verify-r39.out/ 16:41:07。H-273 自己写的是「第 43 轮收尾」，同一段事里的 H-275、H-276 写的是「第 44 轮第一笔」。版本行的「PR #78 第三个提交前后自己又查出四条」和 PR 正文的「这一笔新记四条」是对的；提交说明标题、LOG:3180 的小标题、docstring 的「这一笔里作者白跑的四次」不准。
- 建议：H-275、H-276 的「何时」改成「第 43 轮收尾…」（H-274 写「合并 PR #78 时」可以不动）；LOG 和 docstring 改成「这一笔记下的四次」；提交说明按 H-270 的老规矩不 amend，在 PR 正文里记一句。

### N4（不阻塞；问 4、5）pr-merge.txt 的说法
- 文件和行号：M36/README.md:5、:41。
- 证据：文件只有一行 17 字节，`gh pr merge rc=0`，是外面那一层记的退出码；gh pr merge 自己的输出没有留。合并这件事靠的是 pr-merge.json（state MERGED、mergeCommit.oid）和 git。
- 建议：改成「合并那一段只留了退出码这一行」。

### N5（不阻塞；问 2、4、5）「m1 到 m35 十二个证据目录」
- 文件和行号：M36/README.md:6、:27、:48；docs-public/RELEASE-NOTES.md:5；docs/product/ACCEPTANCE.md:164；work/LOG.md:3178；PR 正文「回测的读数」第 5 点。
- 证据：带 SHA256SUMS 的证据目录一共 47 个；名单是沿用的 12 个（m1-clean-install、m2-ui-footprint、m26 到 m35）。其余 35 个由 evidence_checksums_test.py 的 test_every_manifest_verifies_inside_its_own_directory 管，在 37 passed 里。我在 6db1ddb7 上 47 个都跑过，47/47 rc=0，没有漏的。
- 建议：加半句「名单沿用上一页；其余目录由文档守卫里的 evidence_checksums_test 管」。

### N6（不阻塞；问 4）该记而没记的、待作者确认的
- /tmp/r43-run/g-help.out（16:37:46，388 字节）：`python3 docs-r43g.py --help` 把 --help 当成了检出目录，`FileNotFoundError: … '--help/work/LOG.md'`。和 H-275 是同一段事、同一类白跑，盘上有、日志里没有。
- /tmp/r44-run：strict-a.txt（16:55:22）是 build-50 第一遍留下的（build-50.sh:28 只在文件不存在时拷），docs-r44a.py 在 16:56:08 重出，build-50.out（16:56:14）是第二遍的。第一遍是过还是没过，盘上看不出来；strict-a.txt 和第二遍的 docs-r44a.out 逐字节相同。如果第一遍没过，按这一笔自己的标准该记一条。
- 建议：g-help.out 并进 H-275；build-50 第一遍的结果请作者补一句。

### N7（不阻塞；问 4、5）小处
- work/LOG.md:3176「m36 收三样…这一笔自己的四个脚本」：没点到 pr-merge.json、driver.out、verify/verify.out，也没点到 patches/mk36.py（它也是这一笔自己的脚本）；msg-r44a.txt 是提交说明，不是脚本。
- PR 正文「+ 六个文档」：KNOWN-ISSUES.md 这一笔 +0 行，实际改了五个（/tmp/r44-run/docs-r44a.out:6）。
- 建议：随手改。

## 我实际做了什么核验

全部只读。在检出 /tmp/bot-wt/r45-review（6db1ddb7）里：读 PR 正文、`git log --stat f095e31f..6db1ddb7`、六个文档的 diff、m36 的 README 和 18 个文件、m35 的 verify-r39.sh、build-49.sh、README 第 3、4 节，m33 的 build-43.sh 那一段，m15 的 accept.sh；`cmp` 十组；`git rev-parse`、`git log`、`git rev-list`、`git diff --name-only`（4eedec91 对 f095e31f、f095e31f 对 6db1ddb7，含 scripts、app 和两个判据目录的树哈希）；M36 里 `sha256sum -c --quiet SHA256SUMS`；三个文档守卫（跑前跑后 `git status --porcelain --ignored` 都是 0 行）。在 /tmp/r44-review/r45a/ 下开了两个游离检出（6db1ddb7、f095e31f，都核过 porcelain 空和被忽略文件 0 个）：6db1ddb7 上跑 verify-r40.sh、mk36.py 干跑、12 个和 47 个目录的 `sha256sum -c`、自己的五个脚本对 /tmp/r44-run 的原件；f095e31f 上跑 verify-r39.sh 并和原件比；mk36.py 拷一份到 probe/ 下改了路径做两个探针，另用五行小脚本试了 H-275 说的那一步。两个检出做完已经 `git worktree remove`，输出留在 /tmp/r44-review/r45a/ 的 m36-verify/、m35-verify/、probe/。/tmp/r43-run、/tmp/r44-run 只读（看了 postmerge78/、pr-merge-78.*、postmerge78.out、post-merge-78.sh、build-49.out、g-help.out、g-run*.out、strict-g.txt、verify-r39.out/、r44 的 build-50.out、verify-precommit*、verify-r40.out/、docs-r44a.out、guard-a.txt、strict-a.txt）。主工作区只用了 `git rev-parse`、`git diff --cached --name-only | wc -l`、`git worktree list`。收尾：/tmp/bot-wt/r45-review 的 `git status --porcelain` 为空，HEAD 还是 6db1ddb7。没做的：全量 pytest、model_check、post-merge-78.sh、build-50.sh 没有重跑；H-273、H-274 和 H-276 失败的那一次没有落盘的原件，只核了和盘上时刻不矛盾。
