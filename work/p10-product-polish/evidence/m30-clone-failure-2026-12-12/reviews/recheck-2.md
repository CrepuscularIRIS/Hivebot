# PR #73（第 39 轮的日志提交）只读复查 · 第 2 份（只审 3f4d5fab，对 review-4 的处置）

被审的提交：`3f4d5fab`（PR #73 的第二个提交；上一个提交 `2fcea2a2`）。检出 `/tmp/bot-wt/r39-review4` 游离在 `3f4d5fab`，审前、审后 `git status --porcelain` 都是 0 行。

## 结论：**通过**

阻塞合并 0 条，记录不阻塞 1 条。上一份的 1 条阻塞、1 条不阻塞都落地；这一笔改动的行逐句对过，没有和事实对不上的。

下面 M28、M29 指 `work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12`、`…/m29-post-merge-72-2026-12-12`。探针 3 个，是把 `docs-r39f.py` 里新加的自查复刻出来、对着 work/LOG.md 三段的拷贝做的（`/tmp/r39-review3/probes4.py`），没有跑脚本本身。

## 一、上一份 1 条阻塞、1 条不阻塞的处置

| 条 | 落没落地 | 在哪、依据 |
|---|---|---|
| 阻塞 1（「复查」那一段把 recheck-1.md 写成 review-1.md） | 落地 | `work/LOG.md:3050` 现在是「全文和任务书入 m28 的 reviews/recheck-1.md、recheck1-prompt.md」。这一段里没有 review-1.md 了。work/LOG.md 第 39 轮里还写着 review-1.md 的只有两处，都是对的：`:3038`（第一次复核那一段，引的本来就是第一次复核的结论）、`:3056`（新段里引述旧错误）。来源 `M28/patches/docs-r39f.py:135` 也改了 |
| 不阻塞 1（两份脚本重复入库） | 落地 | `git show --name-status 3f4d5fab` 里 `M29/patches/docs-r39f.py`、`M29/patches/verify-r39.sh` 是 D；`M29/patches/` 现在是 mk29.py、msg-r39log.txt、msg-r39log2.txt、post-merge72b.sh、pr-body-72.md 五个。`mk29.py` 的 SRC、DESC 去掉了这两项 |

## 二、记录不阻塞（1 条）

1. **新加的自查不看段落里写的「m28 的」「m29 的」。** `M28/patches/docs-r39f.py:171–181`：`cited()` 只取「reviews/」到「）。」之间的文件名，去哪个目录找是循环里写死的（第三段 m28、复查 m28、日志提交审查 m29）。探针 3：把「复查」那一段拷贝里的「入 m28 的 reviews/recheck-1.md」改成「入 m29 的…」，自查没响。文件名写错它能拦（探针 2），目录写错拦不住。

## 三、这一笔新写的话，核过没问题的

- **自查读到的文件名是对的**（你点名要看的）。三段读出来分别是 review-3.md、review3-prompt.md（去 m28 找）；recheck-1.md、recheck1-prompt.md（m28）；review-4.md、review4-prompt.md（m29），六个文件都在。探针 2：把「复查」拷贝里的 recheck-1.md 改回 review-1.md，报「新段落里引的复核文件不对」——上一份那条阻塞，这一道自查能拦。提交说明和 H-223 说的「只钉这三段，不通用」和代码一致（第一次复核、第二次复核两段不在里面）。
- **范围**：13 个文件——docs/product 1（幻觉日志）、docs-public 1、work/LOG.md、m28 2 个（SHA256SUMS、patches/docs-r39f.py）、m29 9 个。`scripts app README.md`、ACCEPTANCE、KNOWN-ISSUES、PLAN 这个提交没碰。
- **三个文档守卫**（检出里，HOME、TMPDIR 设在 /tmp/r39-review3 下）：`36 passed in 2.09s`，rc=0。
- **幻觉日志**：主表 223 行，H-1 到 H-223 连续；逐行数出来 误操作 7、事实记错 35、结论下早了 27、判据写错 76、工具误用 78，合计 223，和分类表相同。版本行 1 行，枚举末尾是「…第三次复核之后一条，写第 39 轮的日志提交时两条」。H-223 在 `:251`，9 个竖线，事实记错；引的那句和 2fcea2a2 的 `work/LOG.md:3050` 一样。
- **work/LOG.md 新加的两段**（`:3056`、`:3058`）：对得上我上一份结论——1 条阻塞、1 条不阻塞，重算过的十三项，没核的；「结论文件的修改时间是 04:12」对上我那份文件的修改时间 04:12:49。「全文和任务书入 m29 的 reviews/review-4.md、review4-prompt.md」两个文件都在，入库的那份和我那份 `cmp` 逐字节相同。
- **m29 的 README**：文件表写 10 个文件，目录里除 README.md、SHA256SUMS 外正好 10 个（三份输出、patches/ 5 个、reviews/ 2 个）；patches/ 一行 5 个名字、reviews/ 一行 2 个名字，都和目录对得上。一句话结论的 (4)、「只读审查」那一段（`:54`）和实情一致。
- **更新说明**：「作者的更正」改成共 223 条；「没做的」加了「主工作区还没有快进到 ed3b560e」和日志提交审查那两句。主工作区的头只读看过，还是 `1f3f874c`。
- **SHA256SUMS**：m26 898、m27 104、m28 218、m29 11，都列全（没有没列的，也没有列了不存在的）；`sha256sum -c --quiet` 四个都是 rc=0。m28 只换了 docs-r39f.py 那一行。
- **提交说明**：和 `M29/patches/msg-r39log2.txt` 逐行相同。「docs-r39f 已改 10、新加 5、已有 0」按代码数出来一样（没有跑）。
- **凭证**：新增的行里像令牌的 0 处。

## 四、没核的

- `verify-r39.sh` 四条路、`docs-r39f.py` 和 `mk29.py` 干跑没有重跑（规矩只许跑三个文档守卫）。「六个文档脚本串起来逐字节相同」「再干跑五个文件内容没变」「m28、m29 两页都能逐字节重出」只读了代码。
- `docs-r39f.py` 这次是原地改的（产出 2fcea2a2 的那一版在 2fcea2a2 里还查得到）；它从旧状态起跑是不是还走得通，只读了代码里的 `steps()`（旧样子直接换成新样子、停在第一个提交的换成新的、已是新的算「已有」）。
- PR #73 的正文这次没有重看；评论和评审记录没看。
