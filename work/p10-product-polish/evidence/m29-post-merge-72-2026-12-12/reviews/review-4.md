# PR #73（第 39 轮的日志提交）只读审查 · 第 4 份（只审 2fcea2a2）

被审的提交：`2fcea2a2`（PR #73 唯一的提交；上一个提交 `ed3b560e` 是 PR #72 的合并提交，它的两个父提交是 `1f3f874c`、`c68f9fb5`）。检出 `/tmp/bot-wt/r39-review4` 游离在 `2fcea2a2`，审前、审后 `git status --porcelain` 都是 0 行。

## 结论：**不通过**

阻塞合并 1 条，记录不阻塞 1 条。这一笔的数和事实我都重算过，全部对得上；上一轮复查的两条不阻塞都落地了。不通过只因为一处：work/LOG.md 新加的「复查」那一段把复查结论的文件名写错了，指向的是第一次复核的结论。

下面 M28、M29 指 `work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12`、`…/m29-post-merge-72-2026-12-12`。探针在拷贝 `/tmp/r39-review3/tmp/probe4` 里做，2 个。

## 一、阻塞合并（1 条）

### 阻塞 1 · 「复查」那一段写「全文和任务书入 … reviews/review-1.md」，那个文件是第一次复核的结论
- **文件:行号**：`work/LOG.md:3050`；来源是 `M29/patches/docs-r39f.py:120`（m28 的 patches 里是同一份）。
- **原文**：「通过：阻塞 0 条、记录不阻塞 2 条（全文和任务书入 m28 的 reviews/review-1.md、recheck1-prompt.md）。」
- **事实**：复查的结论是 `M28/reviews/recheck-1.md`（57 行，和我那份 `cmp` 逐字节相同）；`M28/reviews/review-1.md` 是第一次复核（review-r39a，在 8996cd52 上）的结论。
- **证据**：`sed -n '3050p' work/LOG.md | grep -o 'reviews/[A-Za-z0-9._-]*'` 的输出是 `reviews/review-1.md`。同一件事在别处写对了：`M28/README.md:114`、`M29/README.md:16`、提交说明、PR #73 正文都是 `recheck-1.md`。
- 为什么要改了再合：这一句唯一的作用就是告诉人全文在哪，照着它打开的是另一份复核。和第一次复核必改 1（README 里写错文件名）是同一类。改一个词就行：`docs-r39f.py:120` 和 `work/LOG.md:3050`。

## 二、记录不阻塞（1 条）

1. **`docs-r39f.py`、`verify-r39.sh` 在 m28、m29 的 patches/ 下各存了一份。** 两份现在逐字节相同（`cmp` 没有输出）。`M29/README.md:46` 自己写着各份文档用 m28 的 `docs-r39a.py` 到 `docs-r39f.py`、核对用 m28 的 `verify-r39.sh`，所以 m29 那两份是重复的；以后只改一处就会不一样。

## 三、上一轮复查的两条不阻塞

| 条 | 落没落地 | 在哪 |
|---|---|---|
| verify-r39.sh 还写着「四个文档脚本」 | 落地 | `M28/README.md:131`「verify-r39.sh（核对六个文档脚本的四条路）」、`:100`「六个脚本都由 … 核对」、`:152`「核对改文档的六个脚本」；来源 `M28/patches/mk28.py` 的 DESC 和复现那两处也改了。脚本现在是六个（`verify-r39.sh` 的循环是 `for tag in a b c d e f`） |
| 「两处小话」的括号里只列了一处 | 落地 | `M28/README.md:112`：「两处小话（docs-r39d.py 开头的说明写…；work/LOG.md 上一段写「三处小话改掉」，实际两处）」 |

## 四、核过没问题的

- **范围**：`git diff --stat ed3b560e 2fcea2a2` 是 23 个文件，1009 增 36 删，全在 docs、docs-public、work 下。`git diff --stat ed3b560e 2fcea2a2 -- scripts app README.md` 是空；`docs-public/` 下只有 `RELEASE-NOTES.md`。
- **三个文档守卫**（检出里，HOME、TMPDIR 设在 /tmp/r39-review3 下）：`36 passed in 2.08s`，rc=0。
- **PR #72**（`gh pr view 72 --json commits,mergeCommit,headRefOid,state,mergedAt`）：MERGED；5 个提交 ea2e08fb、8996cd52、4dd590b5、b85a11c3、c68f9fb5；头 `c68f9fb5a9af0e9fde5ea873397712e5acca2623`（和 `git rev-parse c68f9fb5` 一样）；合并提交 `ed3b560e`；mergedAt 08:48:13Z，就是机器时间的 03:48:13。
- **树**：`git rev-parse 'ed3b560e^{tree}' 'c68f9fb5^{tree}'` 都是 `2b4cbc92…`。
- **代码没动**：`git diff --stat 1f3f874c 2fcea2a2 -- scripts/lib scripts/demo app` 是空（对 ed3b560e 也是空）；`1f3f874c..ed3b560e` 的 scripts/ 下只有 `product_docs_tables_test.py`（+87）。
- **m29 的三份输出**和文档里写的逐个相同：`pytest.txt` 末行 `459 passed, 7 subtests passed in 214.76s (0:03:34)`、`pytest rc=0`，第一行「合并提交 ed3b560e（…游离检出 /tmp/bot-wt/r39m，跑之前 git status --porcelain 为空）；2026-12-12 03:49:19；负载 7.06 7.27 7.17」；`model-check.txt` 15 行 ok、`pass=15 fail=0`、`model_check rc=0`（03:52:54）；`doc-guards.txt` `36 passed in 2.07s`、`guards rc=0`（03:52:55）。work/LOG.md:3052、ACCEPTANCE:104、PLAN:119、RELEASE-NOTES:5、m29 README:3 和 :9 引的就是这些数。
- **主工作区**（只读看的，`GIT_OPTIONAL_LOCKS=0`）：头是 `1f3f874c`；`git diff --cached --name-only` 是 10 个文件——CLAUDE.md、work/LOG.md、PLAN.md、classroom/ 下 7 个，和 work/LOG.md:3052、m29 README:7 写的一样。`/tmp/r32-run/ff-main.py:45–46` 确实是暂存区非空就 `raise SystemExit("主工作区的暂存区里有东西，停。")`。
- **回测的检出**：`/tmp/bot-wt/r39m` 在，头 `ed3b560e`，`git status --porcelain` 0 行。
- **驱动的毛病照实记了**：`M29/patches/post-merge72b.sh` 最后一行引号没闭合，`bash -n` 报「line 30: unexpected EOF while looking for matching `"'`」、rc=2；和 H-222、work/LOG.md:3054、m29 README:11、提交说明、PR 正文说的一致。
- **合并前核对**：`M29/patches/pr-body-72.md:34–36` 有那三行；这个文件和现在 PR #72 的正文逐行相同。
- **四个目录的 SHA256SUMS 列全了**：m26 898 个文件 898 行、m27 104 和 104、m28 218 和 218、m29 10 和 10；逐个对过，没有没列的，也没有列了不存在的；`sha256sum -c --quiet` 四个都是 rc=0。
- **m29 的文件表**：9 个文件（README 之外、SHA256SUMS 之外），和目录里的相同。
- **幻觉日志**：主表 222 行，H-1 到 H-222 连续；逐行数出来 误操作 7、事实记错 34、结论下早了 27、判据写错 76、工具误用 78，合计 222，和分类表相同。版本行 1 行，枚举末尾是「…第三次复核之后一条，写第 39 轮的日志提交时又一条」。H-222 在 `:250`，9 个竖线，工具误用，内容和 work/LOG.md:3054 一致。
- **work/LOG.md:3050 里转述我上一份的话**：221 条、四处都点了另外三处、k079 行是行数、两行还是 7 位、36 passed、只改头注释、5 个探针——都对；「结论文件的修改时间是 03:46」对上我那份文件的修改时间 03:46:30。
- **提交说明**：和 `M29/patches/msg-r39log.txt` 逐行相同。「docs-r39f 已改 9、新加 4」按代码数出来一样（没有跑）。
- **凭证和个人路径**：新增的行里像令牌的 0 处。个人路径只在 `post-merge72b.sh` 里 1 处（回测驱动写死了主工作区的位置，K-055 那一类）。
- **探针（2 个）**：§4 新加的 m29 一行，`repo ed3b560e` 改成 `ed3b560f` 会红；`0.4.7` 改成 `0.4.8` 会红。基线过。

## 五、没核的

- `verify-r39.sh`、`docs-r39f.py` 干跑、`mk28.py` 和 `mk29.py`（不带 --write）没有重跑（会读作者的 /tmp 下的目录、会跑 `git status`；规矩只许跑三个文档守卫）。「四条路逐字节相同」「再干跑五个文件内容没变」「两页都能逐字节重出」只读了代码。
- 全量、model_check 没有重跑；只核了 m29 三份输出文件自己带着的读数、rc 行和时间先后（起跑 03:49:19，用时 214.76 秒，后两项在 03:52:54、03:52:55）。
- ff-main.py 当时是不是真的停了、作者有没有动暂存区，只核到脚本里有那一句、现在暂存区里还是那 10 个文件。
- `reviews/recheck1-prompt.md` 是不是任务书原文，只看了开头一句。
- PR #73 的评论和评审记录没看，只看了正文。
