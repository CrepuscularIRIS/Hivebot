被审的提交 `23f98d44`（PR #74 的第五个提交，上一个提交 `8420f345`）；检出 `/tmp/bot-wt/r40-review1` 游离在 `23f98d44`，工作区干净（审前、审后 `git status --porcelain` 都是 0 行）。结论只对这个提交有效。

# PR #74（第 40 轮）第五个提交的只读复查 · 第 4 份

## 结论：**通过**

阻塞合并 0 条，记录不阻塞 1 条。

上一份的 1 条阻塞、1 条不阻塞都落地。被盖掉的那一份回来了（和第 39 轮入库时是同一个 blob），这一轮的两份复查各在不重名的路径上；新加的两道自查我都对着真实出过的那一次试了，都响；入库脚本里「目标路径已经有了就不放」那一段挡得住。

下面 m30 指 `work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/`。重放和试验都在拷贝 `/tmp/r40-review1/copy/r40`（已挪到 23f98d44）里做，输出在 `/tmp/r40-review1/verify-23f9/`、`/tmp/r40-review1/guard30-out/`。没动被审的检出，没动作者的 `/tmp/r39-run`（只读），没有留下进程。

## 一、上一份 2 条落没落地

| 条 | 落没落地 | 在哪、依据 |
|---|---|---|
| 阻塞 1（m30 的 reviews/recheck-2.md 被盖掉） | 落地 | 见第二节：旧文件逐字节回来了，我的那份改名 recheck40-2.md，文件表和各处引用跟着改，mk30.py 去掉重复的键并加自查 |
| 不阻塞 1（「哪个脚本做的」两处不准） | 落地 | m30 `README.md:67`「前两条在第四个提交里用 `patches/docs-r40e.py` 改掉，verify 那一条是 `mk30.py` 改的」；`work/LOG.md:3078`「（这一条是 mk30.py 改的；前两条是 docs-r40e.py 改的）。docs-r40e.py 里加了一道自查」 |

## 二、盖掉的那一份回来了

- `reviews/recheck-2.md` 和 `1bcc33eb` 里的逐字节相同：39 行，标题「PR #73（第 39 轮的日志提交）只读复查 · 第 2 份（只审 3f4d5fab…）」，sha256 前 16 位 `7f31e574fdff8b17`。blob 是 `1cc0ce6980`，和 9cb10cef、bf8fbe82、1bcc33eb 里的同一个（8420f345 里是 `10208a404a`）。
- 引这个路径的句子现在都指它：m30 `README.md:7`、`work/LOG.md:3062`（收第 39 轮的尾）、`reviews/review-1.md:96`。
- 这一轮的第三次复查在 `reviews/recheck40-2.md`，和 `/tmp/r40-review1/recheck-2.md` 逐字节相同（50 行）；第四次复查 `reviews/recheck40-3.md` 和我那份逐字节相同（46 行）；`recheck40-3-prompt.md` 和任务书逐字节相同。
- 跟着改的引用：`README.md:67`、`:77`（文件表列了十个文件，任务书各跟在各的结论后面）、H-228（`docs/product/AI-HALLUCINATION-LOG.md:256`）、`work/LOG.md:3076`，引的都是 recheck40-2.md。
- 旧脚本 `docs-r40e.py` 这一笔没动，`README.md:76` 写明它引错的路径由 docs-r40f.py 改正。

## 三、记录不阻塞（1 条）

1. **docs-r40f.py 的用法那一行写成了 docs-r40e.py。** m30 `patches/docs-r40f.py:4`「用法：docs-r40e.py <检出> [--write] [--strict-first]」；`README.md:96`、`verify-r40.sh:24` 调的都是 docs-r40f.py。照这一行跑，跑的是第四个提交的脚本，不是这一个。

## 四、核过没问题的

- **范围**：19 个文件，文档 3 个（work/LOG.md、幻觉日志、PLAN）和 m30 16 个；ACCEPTANCE、KNOWN-ISSUES、RELEASE-NOTES、`scripts/`、`app/` 没动。
- **重放**：入库的 `verify-r40.sh`（六步：a、c、b、d、e、f）在拷贝（23f98d44）里跑：a 9/4/0、c 12/1/0、b 5/2/0、d 12/2/0、e 5/2/0、f「已写 3 个文件；已改 8、新加 2、已有 0」，六个文档和提交里的逐字节相同，f 再干跑 11 个全是「已有」，m30 重出「一样（99 行，73 个文件）」，检出还原干净，`VERIFY RESULT: PASS`。`tdd/strict-f.txt` 记的 11 处和 f 的输出一致。
- **两道自查**：(1) 重复的键——拿 8420f345 里的 mk30.py 查，响（`['recheck-2.md']`）；现在的 mk30.py 和 1bcc33eb 里的都不响。(2) sha256——`mk30.py:52` 的 REV_SHA 十个值和 `reviews/` 里的十个文件逐个对得上，键的集合和 REV 相同；在拷贝里把 reviews/recheck-2.md 换成 8420f345 那份再干跑 mk30.py，`mk30.py:202` 的断言响（「入库时是 7f31e574fdff8b17，现在是 19b453baba09175d」）。入库的 `guard-30.sh` 在拷贝里跑，两行输出和 `tdd/guard-30.txt` 相同。
- **build-40e.sh 的 put()**（`build-40e.sh:11–17` 原样取出来，在拷贝里试五种）：目标在 HEAD 里已有，拒绝（rc=1；recheck-2.md、recheck40-2.md 都试了）；工作区里有一份不一样的，拒绝；暂存了但不在 HEAD、内容不一样，拒绝；已有且相同，「已在（相同）」；没有，「放入」。挡得住。
- **数**：幻觉日志主表 230 行，分类 39、27、77、79、8 合计 230，逐类和主表相同；H-228、H-229、H-230 都是 9 个竖线；版本行多的「第四次复查之后两条」对（H-229、H-230）。m30 73 个文件、SHA256SUMS 72 行，列的和目录里的集合相同，`sha256sum -c` rc=0。收集 470。
- **新收的输出**：`verify-4.out` 是五步（a 到 e），e 再干跑 7 个已有，m30 重出「92 行，62 个文件」（8420f345 的状态），和作者的原件 `/tmp/r39-run/postmerge40d.out` 逐字节相同；`guards-4.txt`「37 passed in 3.40s」，和 `postmerge40d-guards.txt` 相同。`README.md:12`、`:59`「只动了六个文档里的五个和 m30」对：`git diff --name-only bf8fbe82 8420f345` 是 ACCEPTANCE、幻觉日志、RELEASE-NOTES、work/LOG、PLAN 加 m30 的 18 个。
- **转述我的第四份复查**（`work/LOG.md:3078`、`README.md:69`）：05:58（我的文件 05:58:45）、11 个文件、五步 PASS、92 行 62 个文件、228、四个数、37 passed、六个目录 rc=0、470，都和我那份一致。`work/LOG.md:3080`、`PLAN.md:125`、H-229、H-230 的话和事实一致。
- **H-229「第四个提交把它发到了 PR 分支上」**：`origin/p10-r40-fixes` 含 8420f345；本机没有任何 main 分支含它，和「PR 没有合并」看到的一致。
- **其余**：`patches/msg-r40e.txt` 和提交说明相同（只差末尾一个空行）；三个文档守卫 37 passed；m1、m26、m27、m28、m29、m30 的 `sha256sum -c` 都是 rc=0（21、898、104、218、11、72 行）；新加的行里像凭证的串 0 处命中。

## 五、没核的

- 23f98d44 自己的全量、清单（按规矩没跑；这一笔只动文档和证据）。
- PR #74 的正文；PR 在 GitHub 上合没合并（只看了本机的分支）。
- 「和第 39 轮留下的原件相同」（`work/LOG.md:3080`）：review-r39c 自己那份原件在盘上没找到（/tmp 下只有我的那份）；核的是它和 9cb10cef 入库的是同一个 blob。
- verify-4.out、guards-4.txt 是在哪个检出上出的：只核了内容和作者的原件相同、同 8420f345 的状态相符。
