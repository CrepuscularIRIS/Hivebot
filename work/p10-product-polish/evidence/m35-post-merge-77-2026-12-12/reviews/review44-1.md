通过；阻塞 0 条、不阻塞 5 条。

审查对象：PR #78（分支 p10-r43b-log），一个提交 4eedec91..e7bf9ef2。检出 /tmp/bot-wt/r43-review（e7bf9ef2，起止都是 git status --porcelain 0 行、--ignored 0 行）。改动 40 个文件：证据页 m35 34 个 + 六个文档，scripts/、app/ 没有文件被改（git diff --name-only 过滤后为空）。

## (1) 回测的证据够不够 —— 够

核过、没有问题的：
- 第二遍的裁决和各项对得上。`driver.out` 第 11–12 行 `POST-MERGE RESULT: PASS`、`driver rc=0`；第 2–6 行的数和 `pytest.txt:9`（478 passed, 11 subtests passed in 217.79s）、`model-check.txt:17`（pass=15 fail=0）、`doc-guards.txt:3`（37 passed in 2.27s）、`verify.txt:10-11`（PASS、verify-r36 rc=0）、`sums.txt`（11 行都是 rc=0）一致。
- 「入库的验收清单 14 步一致」有原件。`accept/run.out`：`repo: 4eedec91`、`dirty: 0 个文件`、`DS-Bot: 0.4.7`，14 条步骤行都是「rc 和期望一致」（第 04 步 rc=4、期望 4），`和期望一致的步骤：14；不一致的步骤：0`，`结束时：app=0 engines=0 Xvfb :96=0（起跑时 0）`；第 11、12 步 RESULT 里是 `repo 4eedec9`（4eedec91 的缩写）。`accept/summary.txt` 的 14 条步骤行和 run.out 逐字相同。第一遍的 `first/accept/` 同样，14 步一致。
- 入库的输出是原件。m35 里带来源的 31 个文件（24 个输出、6 份入库脚本、build-47.sh、verify-r37.sh 里的另 3 份脚本合计）跟 /tmp/r43-run/ 里那一份 `cmp` 全部相同（accept-run.sh 对的是 /tmp/r38-run/accept-run.sh）；只有 merge.txt 是 mk35.py 生成的，没有原件可比。原件的修改时刻和文件头的起跑时刻对得上（例如 postmerge77/accept/run.out 15:18:25、postmerge77-first/accept/run.out 14:47:58）。
- 能重跑的我重跑了（都在 /tmp/r42-review/r44a/ 下的干净检出里）：verify-r36.sh 在 4eedec91 上 PASS、rc=0，输出和入库的 `verify.txt` 第 2–10 行逐行相同；三个守卫 37 passed；m1 到 m35 十二个目录 sha256sum -c 都是 rc=0；`pytest --collect-only` 收集到 478 条。全量和验收清单没有重跑（要 key、要起界面，不在这次的许可里）。
- 第一遍的 FAIL 不是只有一个原因，是两个，README 第 5、52–60 行写的「有两个原因」是准的。驱动的裁决条件里有两处会把 OK 置 0：`VRC` 不等于 `verify-r35 rc=0`（核对脚本调错），以及收尾读乱之后第二次调用被拒、`ARC`=2 不等于 0。两处都是驱动自己的错；回测的各项（全量、model_check、守卫、清单、验收清单自己的输出）第一遍都过了。
- `first/verify.txt:3` 的 AssertionError 和 verify-r35.sh 在合并提交上碰到的情况对得上，但对比的对象要说准。我在 4eedec91 的干净检出上重跑了 `m34/patches/verify-r35.sh`：rc=1，输出和 `first/verify.txt` 第 2–9 行逐行相同，AssertionError 原样：`(9, '9 failed, 27 passed in 16.42s', {0: 0, 1: 5, 2: 5, 3: 3, 4: 1, 5: 1, 6: 1})`。它是 `docs-r43c.py:143` 的断言。头两个数（红 9 条、'9 failed, 27 passed'）在合并提交上都成立；对不上的是七个变异各自的红数：脚本要的是第五个提交 a8f2b8ca 的 `[0, 5, 5, 3, 1, 4, 1]`，合并提交上是 `[0, 5, 5, 3, 1, 1, 1]`（mut-5 在第六个提交改对了，红 4 → 1；两边的数我用 git show 从两个提交的 mut/*.txt 里数过）。「红 6 条」是第四个提交 a695af73 的数（6 failed, 27 passed in 16.64s），不是这一步比的对象。「133 行 51 个文件」对 a8f2b8ca、「139 行 59 个文件」对 4eedec91：`git show … | wc -l` 和 `git ls-tree -r` 数过，对。verify-r35.sh 是 a8f2b8ca（13:47:41）加的、verify-r36.sh 是 63eea6ba（14:19:58）加的，第一版驱动的修改时刻 13:50:42 落在两者之间——README:54–56、H-266 的「第五个提交之后、第六个提交之前」是准的。

不阻塞的：

**N1｜不阻塞｜第一遍 `driver.out` 第 9 行那串报错，按入库的两份驱动复现不出来；README 和 H-267 把它写成了已经查清的事**
- 文件和行号：`work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/README.md:58`（「先执行到半截的一句（verify-r35 rc=1: command not found）」）、`:62`；`first/driver.out:9`；`docs/product/AI-HALLUCINATION-LOG.md:295`（H-267）；PR 正文「作者的更正」第二条。
- 证据（bash 5.2.21；脚本在 /tmp/r42-review/r44a/exp2-rewrite-driver.py、exp3-rewrite-driver.py）：把入库的第一版驱动每一行换成等长的空操作（只有第 43 行的调用换成假的 accept-run.sh，路径等长），字节布局不变；趁它在第 43 行等着的时候用 Python open(…,"w") 原地重写成同样处理的第二版（同一个 inode）。
  - 读出位置是 3792（/proc/<pid>/fdinfo 量的），也就是第二版第 41 行的行首。重写之后 bash 悄悄执行了 `[ "$VRC" = "verify-r36 rc=0" ] && … || OK=0`，没有报错；其余五行都复现出来了：
    `验收清单起跑 <t1>` → `验收清单：rc=2 RESULT: PASS …（repo 4eedec9 和期望一致的步骤：14；不一致的步骤：0  accept rc=0 14:47:58` → `检出是否干净：[]` → `POST-MERGE RESULT: FAIL` → rc=1；accept-driver.out 里只剩「…里已经有跑过的记录，换一个目录」。
  - 要出现第 9 行，读出位置得是 3794，正好落在第 41 行 `"$VRC"` 的引号上：把第一版在第 43 行之前加 2 个字节再跑，输出是 `…post-merge-77.sh: line 44: verify-r35 rc=1: command not found`，后面五行同上，和 `first/driver.out` 第 9–14 行一样。
  - 入库的第一版一共 4436 个字节，按它算第 43 行之后的读出位置就是 3792；第二版 4859 个字节（头注释多两行）。子进程不继承脚本的 fd 255（试过），所以不是下一层挪了位置。两份驱动和 /tmp/r43-run/ 里的原件 cmp 相同，修改时刻是 13:50:42.387 和 14:27:57.595。也就是说：当时真正在跑的第一版、或者 14:47:58 那一刻盘上的第二版，和入库的这两份差 2 个字节的错位；哪一份差、为什么，从现有的文件里定不下来。
  - 影响面：只涉及这一行的成因。第一遍的收尾不能当数、第二遍 PASS、两遍清单自己的输出是 14 步一致，这些不受影响。`exp-rewrite.sh` 我重跑过，两种情形和入库的 `exp-rewrite.out` 一样（只有时刻和 inode 不同）——它证明的是机制，不是这一份驱动的重放。
- 建议：不阻塞合并。把 README:58–62、H-267 和 PR 正文里的说法降一格：「第 10、11 行复现得出；第 9 行那一串按入库的两份驱动复现不出（读出位置差 2 个字节），原因没有查清」。要改 README 和 H-267 就得重跑 mk35.py --write、重出 SHA256SUMS、再过一遍 verify-r37.sh（新提交）；不想再动文件，就只在 PR 正文的审查栏里记这一句。

**N3｜不阻塞｜第一遍的 model-check、文档守卫、清单三项只有汇总行，原件没有入库**
- 文件和行号：README:67–69（第一遍那张表的后三项）；`first/driver.out:3,4,6`。
- 证据：m35 的 first/ 下只有 pytest.txt、verify.txt、verify/、driver.out、accept/ 和 accept-driver.out；`first/model-check.txt`、`first/doc-guards.txt`、`first/sums.txt` 不在。原件在 /tmp/r43-run/postmerge77-first/ 里（941、200、512 字节，14:25:13–14:25:17），是易失的。
- 建议：可以把这三份补进 first/（README 第一遍那张表的每一行就都有原件了）；不补也不影响裁决，因为定数的是第二遍。

## (2) 数对不对 —— 抽了 12 组，都对

README 里的数是 mk35.py 从输出文件里读的；输出文件和原件 cmp 相同。回到原件核的：

| 数（README 位置） | 原件 | 怎么核的 |
|---|---|---|
| 第二遍全量 217.79s；14:50:58 起跑；负载 6.33 7.14 6.86（:19） | pytest.txt:1,9 | 逐字相同；点数 478（每行 65 68 72 72 72 72 57） |
| model_check pass=15 fail=0；14:54:36（:20） | model-check.txt:1,17 | 相同 |
| 守卫 37 passed in 2.27s；14:54:37（:21） | doc-guards.txt:1,3 | 相同 |
| 核对脚本 14:54:40；PASS rc=0（:22） | verify.txt:1,10,11 | 相同；我在 4eedec91 上重跑，输出一样 |
| 清单 11 个目录 rc=0（:23） | sums.txt | 11 行，都是 rc=0 |
| 第二遍 14:54:41–15:18:25、用时之和 23 分 41 秒、第 7 步 42 秒（:29,41） | accept/run.out:1,15,23 | 14 步用时相加 1421 秒 |
| 第一遍 216.50s；14:21:36；负载 5.93 5.93 5.80（:66） | first/pytest.txt:1,9 | 相同；点数 478 |
| 第一遍清单 14:25:17–14:47:58、22 分 36 秒、第 7 步 43 秒（:50,71） | first/accept/run.out | 相加 1356 秒 |
| 驱动 14:27:57 改的、第一版 13:50:42 写的（:54,58） | stat /tmp/r43-run/post-merge-77.sh、post-merge-77-first.sh | 14:27:57.595、13:50:42.387；前者落在 14:25:17–14:47:58 里，后者早于第二遍起跑 |
| 合并 14:21:10；父提交 80aeb909、63eea6ba；树相同（:9） | pr-merge.json；git log -1、git rev-parse | mergedAt 2026-12-12T19:21:10Z；两个树都是 fddd7059… |
| 预跑 216.40s；13:51:45；负载 6.43 6.16 6.34（:25） | pre-merge-pytest.txt:1,9 | 相同 |
| sha256 前 16 位 | SHA256SUMS | 现算：README.md 47345df27f22097a、accept/run.out b7c8027d98881206、first/driver.out 89fc564cc93b587b、patches/post-merge-77.sh 6f2d96afe975f25f、patches/mk35.py 9428aa358043973f，都和清单里的相同 |

- README 点到的入库文件都在：mk35.py 的来源清单 31 个来源文件 + merge.txt 共 32 项，磁盘上都在。
- 文件表和目录一一对应：文件表 32 行，目录 34 个文件，差的是 README.md 和 SHA256SUMS 自己；没有多的、没有少的、没有重复的。
- `sha256sum -c --quiet SHA256SUMS`（在检出里跑）：rc=0，没有输出；清单 33 条，名字和目录里的文件一致（清单带 ./ 前缀）。
- 三个守卫（在检出里跑）：`37 passed in 2.58s`，rc=0。这条命令会在检出里留下三个被 .gitignore 忽略的 `__pycache__/`（scripts/、scripts/tests/、m1-main-path-2026-12-09/scripts/；是测试自己起的子进程写的 pyc，-B 管不到），28 个文件都是 15:37:37 写的；我删掉了，之后 porcelain 和 --ignored 都是 0 行。

## (3) 重出 —— PASS

- 在 /tmp/r42-review/r44a/ 下 `git worktree add --detach … e7bf9ef2`（起跑前 porcelain 为空），跑 `bash …/m35…/patches/verify-r37.sh . /tmp/r42-review/r44a/verify37`（15:37:16–15:37:17），rc=0，输出：
  `docs-r43e --strict-first：rc=0；已写 6 个文件；已改 10、新加 4、已有 0` ／ `docs-r43e 再干跑：rc=0；干跑 6 个文件；已改 0、新加 0、已有 14` ／ `六个文档和提交里的逐字节相同` ／ `m35 重出（第一次，只比对）：这一页和重出来的一样（140 行，34 个文件）` ／ `m35 重出：rc=0；这一页和重出来的一样（140 行，34 个文件）` ／ `检出还原干净` ／ `VERIFY RESULT: PASS`。
  跑完检出还是干净的。和 PR 正文说的 15:24:41 那一遍一致（/tmp/r43-run/verify-r37.out/verify.out 相同）。/tmp/r43-run 只读用了，没有往里写。
- mk35.py 解析 run.out 的那一段（`patches/mk35.py:27-49`）核过，另做了反例：
  - 步骤行的正则 `^(\d\d[a-z]?-[a-z0-9-]+)\s+rc=(\d+)（期望 (\d+)）(\S+)\s+用时 (\d+) 秒\s*(.*)$`：`\d\d[a-z]?-` 认 02b、04b；「04 之后：…」那一行没有连字符，不会被当成步骤。
  - 14 步的名字逐个对 `STEPS14`（`mk35.py:28-29,40`）；每一步比的是 `rc == want` 加「一致」两个字（`mk35.py:41`），不是都要求 0——第 04 步的期望是 4。另查「14；0」那一行、结束状态那一行、driver.out 起跑和收尾都是 Xvfb=0（`mk35.py:42-46`）、summary.txt 的步骤行要和 run.out 相同（`mk35.py:48`）。
  - 反例（把 mk35.py 拷到沙箱、只把读数目录换成沙箱里的副本，喂改坏的 run.out）：不改 → 「这一页和重出来的一样（140 行，34 个文件）」rc=0；第 04 步 rc 4→0 → AssertionError；第 05 步「一致」改「不一致」→ AssertionError；抽掉 04b-settle 一行 → AssertionError（列出的名字少了 04b）；02b-settle 改名 02c → AssertionError；第 12 步用时 259→260 → 被入库前后的逐字节比较拦下。
- 顺手在 4eedec91 的干净检出上重跑了 verify-r36.sh（PASS）和 verify-r35.sh（FAIL，见 (1)），跑完检出都干净。

## (4) 文档 —— 主体是准的，有两处不准

核过、没有问题的：
- `work/LOG.md:3162`（合并）：合并提交、父提交、树相同、预跑 216.40s / 13:51:45 / 负载 6.43、merge.txt 在 m35、主工作区没有快进——都对（主工作区在 1f3f874c）。
- `work/LOG.md:3164`（合并后的回测）：217.79s / 14:50:58 / 负载 6.33 7.14 6.86、pass=15 fail=0、37 passed in 2.27s、verify-r36.sh PASS、11 个目录 rc=0、两遍清单的时刻和结果、第 1 步 217.28s、第 7 步 43 秒和 42 秒——都和原件一致。
- H-266（`AI-HALLUCINATION-LOG.md:294`）：13:50 写的、第五个提交之后第六个提交之前、verify-r35.sh → verify-r36.sh、133 行 51 个文件对 139 行 59 个文件、前四项和清单都过、整遍 FAIL——每一条都对得上（见 (1)）。
- H-267（:295）：14:25:17 起跑、14:27:57 改的、另存第一版再原地重写、第二次调用被拒退出码 2、提示盖掉了第一遍的 accept-driver.out、清单自己的输出没被碰、mv 盖上来不受影响——对得上。只有「先执行到半截的一句」这一句见 N1。
- PLAN:120、:121、:130，ACCEPTANCE:105（十二次 = 原来的十次加 4eedec91 和 a8f2b8ca 两次）、:108、:163，KNOWN-ISSUES:101，RELEASE-NOTES 第 1–7 行和第 13 行：里面的数都对；演示 3 遍、20 单元没有重跑这件事在这几处都写明了。
- 幻觉日志共 267 条，编号到 267，没有重号；分类计数 87 → 88、82 → 84 和新加的三条对得上。

不阻塞的：

**N2｜不阻塞｜H-265 的「何时」写成「写第六个提交的脚本时」，和别处对不上**
- 文件和行号：`docs/product/AI-HALLUCINATION-LOG.md:293`（由 `m35…/patches/docs-r43e.py:195` 写入）；对照 PR 正文「作者的更正」第三条、提交说明（「幻觉日志 H-265（把 Python 写进 JS 模板字符串的三次载体错）」）、版本行「收尾时三条」。
- 证据：PR 正文和提交说明都说这三次是「这一段」的事；这一笔的脚本修改时刻是 mk35.py 14:25 → 15:24、build-47.sh 14:31（里面有 sed 的 s 命令）、docs-r43e.py 14:26 → 15:23，都在合并（14:21）之后；第六个提交是 63eea6ba（14:19:58）。「三次都整段没有解析、没有落盘」本身没有东西可核，只能作者自述。
- 建议：请作者确认这三次是写哪一笔的脚本时出的；是这一笔就把「何时」改成「写 PR #78 第一笔的脚本时」。随下一笔改掉即可。

**N5｜不阻塞｜LOG 里「gh 报 MERGEABLE、CLEAN 之后 gh pr merge」写成既成事实，没有说明那一下没留输出**
- 文件和行号：`work/LOG.md:3162`；README:9 自己写了「作者在屏幕上看到的，没有留下输出文件」。
- 证据：/tmp/r43-run 里只有合并之后读的 pr-merge.json（14:21:17，state MERGED），没有合并前那一下的输出。
- 建议：LOG 那句后面补半句「（那一下没有留输出文件）」，或者不动——README 已经交代了。

可记可不记：第二版驱动头注释里「第五、六个提交把核对脚本换成 verify-r36.sh」不准（只有第六个提交换了），README:56 已经说明并保留原样，不必再进幻觉日志。

## (5) PR 正文和提交说明有没有说过头 —— 没有影响结论的

- 「对用户的影响：没有变化」「scripts/、app/ 一个文件都没改」「PR #77 一共六个提交」「合并提交的树和 63eea6ba 的相同」「m1 到 m35 十二个目录 rc=0」「H-265 到 H-267（共 267）」「演示 3 遍、20 单元这一轮没有重跑」——都对。
- 说过头的一处就是 N1：PR 正文「两件事都原样入库，机制另做了实测」——实测是对一个 6 行的小脚本做的，不是对这一份驱动的重放；按入库的驱动重放，第 9 行出不来。
- 两处小的不精确，不单列：①「驱动只改那一处」——实际改的是调用行和裁决比较行两处（同一个错），另外头注释多了两行（第二版因此多 423 个字节）；②提交说明里「第 7 步 RESULT: PASS（42 秒）。」连着写了两遍。

**N4｜不阻塞｜提交说明里有一句重复**
- 文件和行号：e7bf9ef2 的提交说明第 3 条末尾：「…第 7 步 RESULT: PASS（42 秒）。 第 7 步 RESULT: PASS。」
- 证据：`git log -1 --format=%B e7bf9ef2 | grep -o '第 7 步 RESULT: PASS（42 秒）。 第 7 步 RESULT: PASS。'` 有命中。
- 建议：合并前能改就改（amend 会换提交号，要同步 PR 正文和 README:139 的重出说明）；不改也不影响内容。

## 我实际做了什么核验

都在 /tmp/bot-wt/r43-review（只读）、/tmp/r42-review/r44a/（实验）和 /tmp/r43-run（只读）里做，时间 2026-12-12 15:25–15:53（美东），负载 6 上下。
1. 读 PR 正文 /tmp/r43-run/pr-body-78.md；`git log --stat 4eedec91..e7bf9ef2`（一个提交，父提交 4eedec91，40 个文件）；`git diff --name-only` 过滤证据页和六个文档之后为空；六个文档的 diff（LOG、PLAN 用 -U0；ACCEPTANCE 用 difflib 逐段比）；m35 的 README 全文 140 行。
2. 数和原件：`ls`、`find`、`cat -n` 看 m35 的各个输出文件；对 /tmp/r43-run（和 /tmp/r38-run）里的原件逐个 `cmp` 31 个带来源的文件（全部相同）；`stat` 量两份驱动的修改时刻；`git log --diff-filter=A` 查 verify-r35.sh、verify-r36.sh 是哪个提交加的；`git show` 数 a695af73、a8f2b8ca、4eedec91 三个提交上 m34 的 README 行数、文件数和 mut/*.txt 的红数；`git rev-parse ^{tree}`、`git diff --stat 80aeb909 4eedec91 -- scripts app`。
3. 在检出里：`sha256sum -c --quiet SHA256SUMS`（rc=0）；`env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py`（37 passed in 2.58s，rc=0）；跑前跑后 `git status --porcelain`、`--ignored`；pytest 留下的三个 `__pycache__/` 用绝对路径 rm 掉了。
4. 在 /tmp/r42-review/r44a/ 下开了两个干净检出（e7bf9ef2、4eedec91，跑完都用 `git worktree remove` 撤了，`git worktree list` 里没有 r44a）：verify-r37.sh（PASS）、verify-r36.sh（PASS）、verify-r35.sh（FAIL，和 first/verify.txt 相同）、十二个目录的 sha256sum -c（都 rc=0）、`pytest --collect-only`（478 条）、exp-rewrite.sh（输出和入库的一样，写到沙箱）。
5. mk35.py 的反例：拷到 /tmp/r42-review/r44a/mk35test/，只改读数目录（和一处跟着目录走的路径字面量），读数目录是沙箱里的副本，其余用符号链接指向 /tmp/r43-run（只读）；输出留在 /tmp/r42-review/r44a/。
6. 「读乱」的重放：exp-rewrite-driver.py、exp2-rewrite-driver.py、exp3-rewrite-driver.py（见 N1），用的假 accept-run.sh 是 /tmp/r42-review/r44a/ff.sh，输出都写在沙箱里；没有用网关 key，没有起界面，没有碰 /tmp/bot-wt/r42pm77。
7. 没有做的：全量 pytest 和验收清单没有重跑（要 key、要界面）；「三次 JS 模板字符串解析失败」没有东西可核；合并前那一下 gh 的输出不存在。
收尾：/tmp/bot-wt/r43-review 的 HEAD 是 e7bf9ef2，`git status --porcelain` 0 行、`--ignored` 0 行；没有提交、没有推送。
