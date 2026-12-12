被审的提交 `1bcc33eb`（PR #74 的第三个提交，上一个提交 `bf8fbe82`）；检出 `/tmp/bot-wt/r40-review1` 游离在 `1bcc33eb`，工作区干净（审前、审后 `git status --porcelain` 都是 0 行）。结论只对这个提交有效。

# PR #74（第 40 轮）第三个提交的只读复查 · 第 2 份

## 结论：**不通过**

阻塞合并 1 条，记录不阻塞 2 条。

上一份的 2 条阻塞、4 条不阻塞都落地。这一个提交只动文档和证据（18 个文件：文档 5 个、m30 13 个，`scripts/`、`app/` 没动），全量、87.87、幻觉日志、m30 的数都重算过，对得上。阻塞的 1 条是幻觉日志新加的 H-226 和 work/LOG.md 里同一个安错了提交号的说法，各改一个词。

下面 m30 指 `work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/`。拷贝 `/tmp/r40-review1/copy/r40` 已挪到 1bcc33eb，核对脚本的输出在 `/tmp/r40-review1/verify/`。没动被审的检出，没动作者的 `/tmp/r39-run`（只读），没有留下进程。

## 一、上一份 6 条落没落地

| 条 | 落没落地 | 在哪、依据 |
|---|---|---|
| 阻塞 1（「这些之后在 ed3b560e 上…」挂在第 40 轮两句后面） | 落地 | `docs/product/ACCEPTANCE.md:104`：这半句现在紧跟第 39 轮「只跑过三个文档守卫」那一句；第 40 轮另起一句，末尾是「这 11 条在 `bf8fbe82` 上跟着全量整遍跑过」。连带的 `work/p10-product-polish/PLAN.md:125`、m30 `README.md:59`、`:61`、`docs-public/RELEASE-NOTES.md:8` 改成逐条写清哪一笔处置 |
| 阻塞 2（「只多了…测试和文档」漏了证据） | 落地 | `docs/product/ACCEPTANCE.md:104`：`9cb10cef` 那一处是「判据脚本 clone 失败那一支、测试、文档和证据」 |
| 不阻塞 1（87.88 和 87.87） | 落地 | `work/LOG.md:3070`、m30 `README.md:8`、`:53`：87.87 秒（走查自己计的合计；RESULT 行的 T+ 是 87.88） |
| 不阻塞 2（「新加的 10 条都用 K-079 的报错」） | 落地 | `docs-public/RELEASE-NOTES.md:4`：「新加的 10 条里 7 条用的是…」 |
| 不阻塞 3（转述结论两处走样） | 落地 | m30 `README.md:59`、`RELEASE-NOTES.md:8`：「3 条在文档里，1 条是脚本里的报错话」；H-225 的（1）改成 work/LOG.md 写「全红」、README 和提交说明写「9 failed」 |
| 不阻塞 4（两处小地方） | 落地 | `work/LOG.md:3070`「收尾时 app=0…」不重复了；m30 `patches/docs-r40b.py:3` 的说明补上了 docs-r40c.py |

## 二、阻塞合并（1 条）

1. **H-226 和 work/LOG.md 把「只多了…」那一句安错了提交。**
   - `docs/product/AI-HALLUCINATION-LOG.md:254`（H-226 的（2））：「同一行写 bf8fbe82 相对 c9c39f0e「只多了判据脚本 clone 失败那一支、测试和文档」，漏了证据（31 个改动文件里 21 个是证据）」；`work/LOG.md:3074` 是同样一句（来源 m30 `patches/docs-r40d.py:188`、`:162`）。
   - 事实：ACCEPTANCE 里那一句说的是 `9cb10cef`——「`9cb10cef`（PR #74 的第一笔…相对 `c9c39f0e` 只多了…）」（`git show bf8fbe82:docs/product/ACCEPTANCE.md`）。`git diff --name-only c9c39f0e 9cb10cef` 是 31 个文件、证据 21 个；换成 `c9c39f0e..bf8fbe82` 是 65 个文件、证据 55 个。我上一份阻塞 2 写的也是「说 `9cb10cef` 的那一处」。
   - 改法：两处的 bf8fbe82 改成 9cb10cef（`docs-r40d.py` 两行）。

## 三、记录不阻塞（2 条）

1. **版本行「第 40 轮只读审查之后四条」按它自己的数法应是一条。** `docs/product/AI-HALLUCINATION-LOG.md:5`。版本行是按行数记的：H-219、H-220 各记了三处，都是「一条」；H-222 记了三处，也是「一条」。只读审查之后只有 H-225 一行（里面记了四处），分类表那一遍也只加了 1。这句是第二个提交带进来的，我上一份只记了「版本行多了这一句」，没核它的数。同一行新加的「复查之后两条」对（H-226、H-227）。

2. **verify-2.out 和入库的 verify-r40.sh 不是同一版。** m30 `README.md:10`、`:55` 把它们放在一起（「verify-2.out；脚本是 `patches/verify-r40.sh`」）。verify-2.out（05:39:18）是脚本只跑 a、c、b 的那一版出的：里面没有 docs-r40d，m30 重出写的是「81 行，49 个文件」。入库的脚本（05:40:47）多了 d 一步：在拷贝里跑是 PASS，多出「docs-r40d --strict-first…12、2、0」「docs-r40d 再干跑…已有 15」，m30 重出是「89 行，58 个文件」。`README.md:70` 已经写明 verify-2.out 是 bf8fbe82 那一遍，所以只是出处说得不够细。

## 四、核过没问题的

- **470 那一遍**：`pytest-2.txt`（# bf8fbe82；05:24:18）`470 passed, 11 subtests passed in 218.64s (0:03:38)`，`pytest rc=0`；`model-check-2.txt` `pass=15 fail=0`。`ACCEPTANCE.md:104`、`work/LOG.md:3070`、`PLAN.md:125`、`RELEASE-NOTES.md:5`、README `:10`、`:55`、提交说明引的都一样。收集 `470 tests collected`；三个文档守卫 `37 passed in 1.94s`。
- **87.87**：走查输出里是「从 clone 到 SuperAgent 就绪合计=87.87 秒」，RESULT 行 T+87.88；`docs-r40d.py:136` 取的就是合计那一行。
- **核对脚本**：入库的 `verify-r40.sh` 在拷贝（1bcc33eb）里跑——a 9/4/0、c 12/1/0、b 5/2/0、d 12/2/0，六个文档和提交里的逐字节相同，d 再干跑 15 个全是「已有」，m30 重出一样，检出还原干净，`VERIFY RESULT: PASS`。提交说明里「docs-r40d.py…已改 12、新加 2、已有 0，再干跑全是已有」对。
- **幻觉日志**：主表 227 行、H-01 到 H-227 连续；分类 37、27、77、79、7 合计 227，逐类和主表相同；H-225、H-226、H-227 都是 9 个竖线。H-225 改过的话（「第一笔里有四处」；「第 2 条只改了一半，第三个提交改完」）和事实一致。H-226 的（1）（3）、H-227 对 `git diff --quiet` 那个说法在技术上是对的（现在的脚本里是 `git diff --quiet HEAD --`）。
- **m30**：58 个文件；文件表（tdd/ 7、patches/ 19、reviews/ 6、输出 9 个加 `accept/out/` 15 个）和目录对得上。`SHA256SUMS` 列 57 个、目录里 57 个，`sha256sum -c` rc=0；41 个带 SHA256SUMS 的证据目录都是 rc=0。`mk30.py` 不带 `--write`：「这一页和重出来的一样（89 行，58 个文件）」。
- **其余**：`reviews/recheck-1.md` 和我那份逐字节相同；`work/LOG.md:3074`、README `:61` 写「结论文件的修改时间是 05:36」，我那份是 05:36:47。`reviews/recheck40-1-prompt.md` 是我收到的那份任务书。`patches/msg-r40c.txt` 和提交说明相同。K-084、K-085 还在 KNOWN-ISSUES 第三节（`:103`、`:104`）。新加的行里像凭证的串 0 处命中。

## 五、没核的

- 1bcc33eb 自己的全量、清单（按规矩没跑；这一笔只动文档和证据）。
- PR #74 的正文（「四个脚本…核对的结果记在 PR 正文里」）。
- H-227 说第一版脚本报过一次假的 FAIL：那份输出库里没有原件，只核了现在的脚本和 verify-2.out。
