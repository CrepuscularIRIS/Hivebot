通过；阻塞 0 条、不阻塞 3 条。

审查对象：PR #78 的第 2 个提交 b21575cf（e7bf9ef2..b21575cf，一个提交），它是对 review44-1 五条不阻塞的处置。检出 /tmp/bot-wt/r43-review（b21575cf，起止都是 git status --porcelain 0 行、--ignored 0 行）。改动 17 个文件：m35 里 14 个（README、SHA256SUMS、first/ 补三份、exp-rewrite-driver.py 和它的输出、build-48.sh、docs-r43f.py、msg-r43f.txt、verify-r38.sh、reviews/ 两份）加三个文档（work/LOG.md、PLAN、幻觉日志）；scripts/、app/ 没有文件被改。

## (1) N1 的答复 —— 对，重放和当时的命令都对得上

- `patches/exp-rewrite-driver.py` 是从入库的两份驱动出发的：两份驱动走命令行参数，我传的是检出里的那两份；脚本自己断言第一版 4436 字节、第二版 4859 字节、第 43 行之后的读出位置是 3792（`exp-rewrite-driver.py:32-33`）。我从这两份重跑（16:11:57，rc=0），输出和入库的 `exp-rewrite-driver.out` 相同（去掉时刻、inode、临时目录名、负载之后 diff 为空）。
- 「当时的第一条命令」在作者的会话记录里有原文（/tmp/r43-run/decompress-b56.txt，15:55:43 解出的那一段，覆盖 14:08:36–14:29:47；我只读）：`cp -p post-merge-77.sh post-merge-first.sh` 接一个 Python，把三处文本换掉后 `open(p, "w", encoding="utf-8").write(s)` 写回同一个文件，新写的头注释里就是「只适用于 a8f2bca」；脚本 `exp-rewrite-driver.py:20-31` 的三处替换和它一致，并断言「入库的第二版 = 中间那一版把 a8f2bca 补成 a8f2b8ca」（4858 + 1 = 4859）。第二条命令也在：`sed -i 's/a8f2bca/a8f2b8ca/' post-merge-77.sh && … ; date +%T`，输出是 `1`、`OK`、`14:27:57`。盘上的时间也对得上：副本 `post-merge-77-first.sh` 的 ctime 是 14:27:46.15（cp -p 建它的时候），`post-merge-77.sh` 的 mtime 和 ctime 都是 14:27:57.595（sed -i 换上新 inode 的时候）；两下都在清单 14:25:17–14:47:58 之内，sed 那条命令当时 `tail -n 3 run.out` 只看到 4 行（第 01 步还在跑）。
- 六行：重放的情形 A 六行（`exp-rewrite-driver.out:5-10`）和 `first/driver.out` 第 8 到 13 行逐行对得上。第 4、5 行在重放里是缩短的写法（`验收清单：rc=2`、`检出是否干净 负载 …`），因为脚本把带路径的那两行换短了（`exp-rewrite-driver.py:58,61`），输出文件里看得出来；「一一对应」是逐行对得上，不是逐字相同。
- 我换了个改法再核一遍（/tmp/r42-review/r44b/exp-rewrite-driver-variants.py，从入库的脚本拷出来，只换了跑哪几种情形；构造和等长替换的部分原样不动；输出 `variants.out`，16:13:09–16:13:29）。都是原地重写，读出位置都是 3792：

| 中间那一版相对入库的第二版 | 落点起头的那几个字节 | 结果 |
|---|---|---|
| 少 1 个字节（作者的中间版，第 4 行 a8f2bca） | ` "$VRC" = "verif` | 六行，含 `line 44: verify-r35 rc=1: command not found` |
| 少 1 个字节，改在第 4 行的别处（133 行→13 行） | 同上 | 同上 |
| 少 1 个字节，改在第 5 行（H-266→H-26） | 同上 | 同上 |
| 少 1 个字节，改在落点之后（第 44 行的注释） | `[ "$VRC" = "veri` | 没有那句报错（和入库的第二版一样） |
| 0（入库的第二版） | `[ "$VRC" = "veri` | 没有那句报错（上一轮我说的就是这个） |
| 少 2 个字节 | `"$VRC" = "verify` | 六行，报错那一句相同 |
| 少 3 个字节 | `$VRC" = "verify-` | `line 53: unexpected EOF while looking for matching \'"\'`，rc=2 |
| 少 4 个字节 | `VRC" = "verify-r` | 同上 |
| 多 1 个字节 | ` [ "$VRC" = "ver` | 没有那句报错 |
| 多 2 个字节 | `& [ "$VRC" = "ve` | `line 44: syntax error near unexpected token \x60&\x60`，rc=2 |

  也就是说：只有「落点之前少 1 个或 2 个字节」能重放出记录下来的六行；少 1 个落在引号前的空格上，少 2 个落在引号上，出的是同一句。到底是哪一个，重放本身分不出来，是会话记录里的笔误和那条 sed -i 把它定在「少 1 个字节」上的。上一轮我只试了「落在引号上」，说「差 2 个字节」，漏了「落在引号前的空格上」这一种；作者的重放补上了。
- README 第 4 节（`README.md:58-62`）、H-267、H-268、PR 正文关于成因的说法，现在没有说过头的。还剩的时间上的小出入见 M2。

## (2) N2 到 N5 的处置 —— N3、N4、N5 对；N2 的处置改错了方向（M1）

- N3 对：`first/model-check.txt`、`first/doc-guards.txt`、`first/sums.txt` 和 /tmp/r43-run/postmerge77-first/ 里的三份 `cmp` 逐字节相同；README 第 4 节那张表的后三行现在都有原件（pass=15 fail=0、14:25:13；37 passed in 2.25s、14:25:13；11 行 rc=0）。
- N4 对：H-270 说的事实核实了——e7bf9ef2 入库的提交说明模板 `patches/msg-r43e.txt` 第 5 条里就是重复的，且和 e7bf9ef2 的提交说明逐字相同；第二个提交的说明里没有重复（`patches/msg-r43f.txt` 也和 b21575cf 的提交说明逐字相同）。「填占位的时候没删模板里那一句」是作者自述，这段记录不在我能看到的范围里。
- N5 对：`work/LOG.md:3162` 现在是「gh 报 MERGEABLE、CLEAN 之后（那一下没有留输出文件）`gh pr merge 77 --merge`」。
- N2：见 M1。

## (3) 重出和数 —— 都对

- 在 /tmp/r42-review/r44b/ 下 `git worktree add --detach … b21575cf`（起跑前 porcelain 为空），跑 `verify-r38.sh . /tmp/r42-review/r44b/verify38`（16:15:21–16:15:22），rc=0：
  `docs-r43e --strict-first：rc=0；已写 6 个文件；已改 10、新加 4、已有 0` ／ `docs-r43f --strict-first：rc=0；已写 6 个文件；已改 7、新加 2、已有 0` ／ `docs-r43f 再干跑：rc=0；干跑 6 个文件；已改 0、新加 0、已有 9` ／ `六个文档和提交里的逐字节相同` ／ `m35 重出（第一次，只比对）：这一页和重出来的一样（168 行，45 个文件）` ／ `m35 重出：rc=0；这一页和重出来的一样（168 行，45 个文件）` ／ `检出还原干净` ／ `VERIFY RESULT: PASS`。跑完检出还是干净的；和 PR 正文说的 16:08:33 那一遍相同（/tmp/r43-run/verify-r38.out/verify.out）。/tmp/r43-run 只读用了。
- `sha256sum -c --quiet SHA256SUMS`：m35 的 44 条 rc=0；m1 到 m34 另外十一个目录都是 rc=0。文件表 43 行，目录 45 个文件，差的是 README.md 和 SHA256SUMS 自己，一一对应。
- 三个文档守卫（在检出里跑，16:20:57）：`37 passed in 2.40s`，rc=0。留下的三个被忽略的 `__pycache__/`（28 个文件都是这一遍写的）我删掉了。
- 抽了 10 组数回到原件：
  - 4436 / 4858 / 4859 / 3792（`exp-rewrite-driver.out:2-3`）：两份入库驱动 `wc -c` 是 4436、4859；4858 和落点是我的重放、变体里量到的。
  - 情形 A 六行（`exp-rewrite-driver.out:5-10`）：重跑相同；对 `first/driver.out:8-13` 逐行。
  - 三份 first/ 原件：和原件相同；头行 14:25:13。
  - 任务书 sha16 `60e231d7db9f73b6`、mtime 15:25:15；结论 112 行、sha16 `a54290af14614619`、mtime 15:53:39（`README.md:87`）：现算相同；`reviews/review44-1.md` 和我那份结论文件逐字节相同，任务书和 /tmp/r43-run/review44-1-prompt.final.md 相同。
  - sed -i 的 14:27:57：stat 和会话记录里那条命令打印的时刻。
  - 168 行 45 个文件：`wc -l`、`find`。
  - verify-r38 的 16:08:33：/tmp/r43-run/verify-r38.out 的修改时刻。
  - build-48：`37 passed in 1.76s`、`提交前核对：PASS`、`BUILD RESULT: PASS`（/tmp/r43-run/build-48.out、verify-precommit.out）。
  - 这个提交带来源的 7 个新文件（exp-rewrite-driver.py 和 .out、build-48.sh、docs-r43f.py、msg-r43f.txt、verify-r38.sh、mk35.py）和 /tmp/r43-run 里的原件 `cmp` 都相同。

## (4) H-268 到 H-270、该记没记、说过头

- H-268（`AI-HALLUCINATION-LOG.md:296`）：引我的说法准确（第 9 行出不来、其余五行出来了、读出位置差 2 个字节），成因和纠正也对；只有「一分钟后 sed -i」这个数不准（M2）。
- H-270（:298）：准（见 (2)）。
- 幻觉日志共 270 条，编号到 270，没有重号；分类「事实记错」60 → 62、「工具误用」84 → 85 和新加三条对得上；版本行「PR #78 只读审查之后三条」对。
- H-269（:297）和 H-265 改过的「何时」（:293）不准，见 M1。
- 该记而没记的：M1 里的事本身——审查推错、作者没有对照记录就照改——该进日志（把 H-269 的内容换成实际发生的这件事就行）。另有一处可留可改：`patches/mk35.py:114` 的注释还是旧说法「驱动先执行到半截的一句」，和 README 第 4 节现在的说法不一致，不影响生成出来的文字。
- PR 正文和第 2 个提交的说明：除了 M1、M2 两处，没有说过头的。`__R2__` 是留给这次复查的占位。

不阻塞的三条：

**M1｜不阻塞｜H-265 的「何时」和 H-269 现在的说法不对——是我上一轮 N2 推错造成的**
- 文件和行号：`docs/product/AI-HALLUCINATION-LOG.md:293`（H-265 的「何时」改成「写 PR #78 第一笔的脚本时」）、`:297`（H-269）；`m35…/README.md:94`；`work/LOG.md:3168`；PR 正文提交表和「作者的更正」里的 N2。
- 证据：上一轮我拿这一笔脚本的修改时刻（14:25 到 15:24）去推那三次失败出在什么时候——可是那三次都没有落盘，修改时刻说明不了它们的时间；当时的证据是弱的，建议里只写了「请作者确认」。作者照我的推断改了，H-269 把它记成了「事实记错」：那三次「出在合并（14:21）之后、写 PR #78 第一笔的脚本时」。作者的会话记录（/tmp/r43-run/decompress-b56.txt）里看得到的一次不是这样：14:08:36 到 14:18:43 之间，给第六个提交的页面脚本打补丁的那一次调用（说明是 Apply sixth-commit changes to page builder）报 `Unterminated template`——正是 H-265 说的「正文里带了一个反引号」那一次，出在合并之前、写第六个提交的脚本的时候。这一段里 14:22:49 之后到 14:29:47 没有这一类的失败（只有一次不相干的 TypeError）；H-265 那一行本身就是 14:22:49–14:28:18 之间写的。另外两次不在这段记录里（更早的块我没有解出来），看不到。
- 影响：只涉及幻觉日志里的时刻和 H-269 这一条的说法；现象、原因、纠正三栏不受影响。
- 建议：合并前顺手改掉为好。H-265 的「何时」改回「写第六个提交的脚本时」（至少反引号那一次是；另两次请作者按记录确认）；H-269 改成记实际发生的事——只读审查 N2 拿脚本的修改时间去推没落盘的失败，推错了，作者没有对照记录就照改——编号留着免得再动 H-270；README:94、LOG:3168、PR 正文同步。这要重跑 docs-r43f、重出 README 和 SHA256SUMS、再过一遍核对脚本（新提交）。

**M2｜不阻塞｜「一分钟之后用 sed -i」不准，实际相差 11 秒**
- 文件和行号：`docs/product/AI-HALLUCINATION-LOG.md:295`（H-267「一分钟之后（14:27:57）」）、`:296`（H-268「一分钟后 sed -i」）；`work/LOG.md:3168`；PR 正文第 10 行、第 26 行。README:58 没有这个数，只写了 14:27:57。
- 证据：`stat -c %z /tmp/r43-run/post-merge-77-first.sh` 是 14:27:46.150（cp -p 建副本的时候，也就是原地重写的那条命令），`post-merge-77.sh` 的 mtime 和 ctime 是 14:27:57.595，会话记录里 sed -i 那条命令打印的也是 14:27:57。
- 建议：五处的「一分钟」改成「11 秒之后」或者不写时长、只留 14:27:57。可以和 M1 一起改。

**M3｜不阻塞｜复现的前提少写了一处：mk35.py 现在还要读 /tmp/r39-run/keep/review44-1.md**
- 文件和行号：`m35…/patches/mk35.py:136`（`rd("/tmp/r39-run/keep/review44-1.md")`）、`:249`；`README.md:157` 和 `patches/verify-r38.sh:4` 只写「要 /tmp/r43-run 在」。
- 证据：把 mk35.py 拷到沙箱、只把这个路径换成不存在的文件，不带 --write 在检出里跑，rc=1，`FileNotFoundError`。这个文件不在 /tmp/r43-run 里，是这次审查的输出目录；它一旦被清掉，verify-r38.sh 和「m35 重出」在任何干净检出里都会失败。/tmp/r38-run/accept-run.sh 这一处是第一个提交就有的依赖，上一轮我没有提。
- 建议：README 复现那一句和 verify-r38.sh 的头注释补上这两个路径；或者让 mk35.py 在 /tmp 的那一份不在时改读树里入库的那一份（它们本来就在树里，入库前后的逐字节比较照样做）。

## 我实际做了什么核验

都在 /tmp/bot-wt/r43-review（只读）、/tmp/r42-review/r44b/（实验）和 /tmp/r43-run、/tmp/r39-run/keep（只读）里做，时间 2026-12-12 16:09–16:23（美东），负载 6 上下。
1. 读 PR 正文 /tmp/r43-run/pr-body-78.md；`git log --stat e7bf9ef2..b21575cf`（一个提交，17 个文件）；`git diff --name-only` 过滤 m35 和三个文档之后为空；三个文档的 diff（LOG 用 -U0，幻觉日志的行按列拆开读 H-265、H-267 到 H-270 和 H-05）；m35 的 README 第 4 到 6 节和复现一节；`exp-rewrite-driver.py`、`verify-r38.sh` 全文，`mk35.py` 里重放和来源清单那几段。
2. 重放：从入库的两份驱动跑入库的 `exp-rewrite-driver.py`（输出 /tmp/r42-review/r44b/replay.out）；拷一份出来只换情形，跑 10 个变体（`gen-variants.py` 生成 `exp-rewrite-driver-variants.py`，输出 `variants.out`）。脚本自己建的 /tmp/rwd* 临时目录都由它自己清掉，跑完没有残留。
3. 两条命令和时间：只读 grep /tmp/r43-run/decompress-b56.txt（作者的会话记录）里 cp -p、open(..., "w")、a8f2bca、sed -i 的原文和输出；`stat` 量两份驱动的 mtime、ctime。第一次用 grep 带长上下文去搜这个 40 万字节的文件太慢，60 秒后被转到后台，我把它停掉（job bash-a0f8848f00bf4f7e，已确认 killed），改用 Python 按字节定位。
4. 原件：first/ 三份、这个提交带来源的 7 个新文件、reviews/ 两份，逐个 `cmp`；build-48.out、verify-precommit.out、verify-r38.out、guard-f.txt 看过。
5. 在 /tmp/r42-review/r44b/ 下开了干净检出（b21575cf，跑完 `git worktree remove` 撤了）：verify-r38.sh（PASS）、十二个目录的 sha256sum -c、m35 的 SHA256SUMS（44 条）。
6. 在检出里跑三个守卫（37 passed in 2.40s，rc=0）；留下的三个 `__pycache__/` 用绝对路径 rm 掉了。另在检出里用沙箱拷贝跑了一次 mk35.py 的反例（M3），只读，没有写任何东西。
7. 没有做的：全量 pytest 和验收清单没有重跑（要 key、要界面）；「三次 JS 模板字符串失败」里另外两次的时间看不到（更早的会话块没有解出来）；提交说明怎么填出重复的一句看不到。
收尾：/tmp/bot-wt/r43-review 的 HEAD 是 b21575cf，`git status --porcelain` 0 行、`--ignored` 0 行；没有提交、没有推送。
