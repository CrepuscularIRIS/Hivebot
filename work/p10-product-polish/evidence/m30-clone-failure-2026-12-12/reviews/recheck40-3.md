被审的提交 `8420f345`（PR #74 的第四个提交，上一个提交 `1bcc33eb`）；检出 `/tmp/bot-wt/r40-review1` 游离在 `8420f345`，工作区干净（审前、审后 `git status --porcelain` 都是 0 行）。结论只对这个提交有效。

# PR #74（第 40 轮）第四个提交的只读复查 · 第 3 份

## 结论：**不通过**

阻塞合并 1 条，记录不阻塞 1 条。

上一份的 1 条阻塞、2 条不阻塞都落地；这一笔新写的话里，数和出处都重算过，对得上。阻塞的 1 条不在文字里：把我的第三份复查入库成 `reviews/recheck-2.md` 时，盖掉了同一个路径下 review-r39c 对 `3f4d5fab` 的复查结论。

下面 m30 指 `work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/`。重放在拷贝 `/tmp/r40-review1/copy/r40`（已挪到 8420f345）里做，输出在 `/tmp/r40-review1/verify-8420/`。没动被审的检出，没动作者的 `/tmp/r39-run`（只读），没有留下进程。

## 一、上一份 3 条落没落地

| 条 | 落没落地 | 在哪、依据 |
|---|---|---|
| 阻塞 1（work/LOG.md 和 H-226 把「相对 c9c39f0e 只多了…」那一句安在 bf8fbe82 头上） | 落地 | `work/LOG.md:3074`「(2) 同一行里说 9cb10cef 相对 c9c39f0e…」；`docs/product/AI-HALLUCINATION-LOG.md:254`（H-226 的（2））同样改成 9cb10cef，并注明「是第四个提交改的，见 H-228」。两份里「同一行写 bf8fbe82」都没了。来源 m30 `patches/docs-r40e.py:130–133`、`:156–162` |
| 不阻塞 1（版本行「第 40 轮只读审查之后四条」） | 落地 | `AI-HALLUCINATION-LOG.md:5`：「只读审查之后一条，第二次复查之后两条，第三次复查之后一条」。数对：H-225 一行；H-226、H-227 两行；H-228 一行。「第二次复查」是 bf8fbe82 那一次，和这份表第 38 轮「只读复核之后…，第二次复核之后…」的数法一样 |
| 不阻塞 2（verify-2.out 和入库的 verify-r40.sh 不是同一版） | 落地 | m30 `README.md:10`、`:55` 写明三个版本；新收 `verify-3.out`（四步版 a、c、b、d 的输出，m30 重出「89 行，58 个文件」，是 1bcc33eb 的状态）；`README.md:72` 的输出行 |

## 二、阻塞合并（1 条）

1. **m30 的 `reviews/recheck-2.md` 被覆盖：review-r39c 对 `3f4d5fab` 的复查结论没了，同一个路径现在指两份不同的文件。**
   - `1bcc33eb` 里这个文件是 review-r39c 的结论：39 行，「通过」，标题「PR #73（第 39 轮的日志提交）只读复查 · 第 2 份（只审 3f4d5fab…）」，是 9cb10cef「收第 39 轮的尾」入的库（当时的 SHA256SUMS 里是 `7f31e574…`）。`8420f345` 里同一个路径是我的第三份复查：50 行，「不通过」，审的是 `1bcc33eb`，和 `/tmp/r40-review1/recheck-2.md` 逐字节相同。`git diff --stat 1bcc33eb 8420f345 -- …/reviews/recheck-2.md` 是 36 行加、25 行减。旧内容在 `8420f345` 的整棵树里找不到了（`git grep "只审 3f4d5fab，对 review-4 的处置" 8420f345` 没有命中），只剩历史里有。
   - 连带对不上的行：m30 `README.md:71` 的文件表写「recheck-2.md（第三个提交（1bcc33eb）的复查结论（review-r40a））；recheck2-prompt.md（它的任务书）」。`recheck2-prompt.md` 是 `3f4d5fab` 那次复查的任务书（第一行「请对日志提交只读审查的处置做一次很短的只读复查（PR #73…）」），我的任务书是 `recheck40-2-prompt.md`；review-r39c 的结论在表里没了。原因在 `patches/mk30.py:43` 和 `:46`：REV 里 `recheck-2.md` 这个键写了两次，后一个盖住前一个；`:182` 的自查只比文件名的集合，看不出。
   - 这个提交没改、但现在指错的行：`README.md:7`、`work/LOG.md:3062` 还写着 `3f4d5fab` 的复查「通过，阻塞 0 条、记录不阻塞 1 条（…reviews/recheck-2.md、recheck2-prompt.md）」，打开这个文件看到的是「不通过」和另一个提交。`reviews/review-1.md:96` 也引了它。
   - 改法：`git checkout 1bcc33eb -- …/reviews/recheck-2.md` 把旧文件恢复；我的那份换成不重名的（比如 `recheck40-2.md`，和 `recheck40-2-prompt.md` 对上）；mk30.py 的 REV 去掉重复的键；`README.md:63`、H-228（`AI-HALLUCINATION-LOG.md:256`）、`work/LOG.md:3076`、`docs-r40e.py:136`、`:168` 里引的路径跟着改；重出 README 和 SHA256SUMS。

## 三、记录不阻塞（1 条）

1. **「哪个脚本做的」有两处说得不准。** m30 `README.md:63`「都在第四个提交里改掉（`patches/docs-r40e.py`）」：版本行是 docs-r40e.py 改的；verify-2.out、verify-3.out 那一条是 mk30.py 改的（README `:10`、`:55`、`:72` 和新文件；docs-r40e.py 只写 work/LOG.md 和幻觉日志两个文件）。`work/LOG.md:3078`「这个脚本里加了一道自查」前面刚说的是「四步版核对脚本」，而那道自查在 `docs-r40e.py:123–124`，`verify-r40.sh` 里没有。

## 四、核过没问题的

- **范围**：11 个文件，文档 2 个（work/LOG.md、幻觉日志）、m30 9 个。PLAN、ACCEPTANCE、KNOWN-ISSUES、RELEASE-NOTES、`scripts/`、`app/` 没动（PLAN 在这一笔里没有改动的行）。
- **重放**：入库的 `verify-r40.sh`（五步：a、c、b、d、e，最后一步 e）在拷贝（8420f345）里跑：a 9/4/0、c 12/1/0、b 5/2/0、d 12/2/0、e「已写 2 个文件；已改 5、新加 2、已有 0」，六个文档和提交里的逐字节相同，e 再干跑 7 个全是「已有」，m30 重出「一样（92 行，62 个文件）」，检出还原干净，`VERIFY RESULT: PASS`。提交说明里「docs-r40e.py…已改 5、新加 2、已有 0，再干跑全是已有」「m30 能逐字节重出」对。
- **三个版本**：`verify-2.out` 只有 a、c、b（「81 行，49 个文件」，bf8fbe82 的状态）；`verify-3.out` 有 a、c、b、d（「89 行，58 个文件」，1bcc33eb 的状态；原件 `/tmp/r39-run/postmerge40c.out`，05:41:19）；入库的脚本是五步。README `:10`、`:55`、`:72`、`:83`、`:89` 的说法都对。
- **H-228 和数**：幻觉日志主表 228 行，分类 38、27、77、79、7 合计 228，逐类和主表相同；H-226、H-228 都是 9 个竖线。H-228 引的数对：`git diff --name-only c9c39f0e 9cb10cef` 31 个文件、证据 21；`c9c39f0e..bf8fbe82` 65 个、55。`docs-r40e.py:123–124` 确实用 git 现算 31 和 21。
- **转述我的第三份复查**：`work/LOG.md:3076`、README `:63` 写的（1bcc33eb、05:48、不通过、阻塞 1 条不阻塞 2 条、核过和没核的清单）和我那份一致（我的文件修改时间 05:48:07）。`reviews/recheck40-2-prompt.md` 和我收到的任务书逐字节相同。
- **其余**：三个文档守卫 37 passed；m1、m26、m27、m28、m29、m30 的 `sha256sum -c` 都是 rc=0（21、898、104、218、11、61 行）；m30 62 个文件、SHA256SUMS 61 行，`sha256sum -c` rc=0；收集 470；`patches/msg-r40d.txt` 和提交说明相同（只差末尾一个空行，和 msg-r40c.txt 一样）；新加的行里像凭证的串 0 处命中。

## 五、没核的

- 8420f345 自己的全量、清单（按规矩没跑；这一笔只动文档和证据）。
- PR #74 的正文（「五个脚本…结果记在 PR 正文里」）。
- verify-3.out 是哪一版脚本、在哪个检出上出的：只核了它的步骤和数同 1bcc33eb 的状态相符，没有重跑那一版脚本。
