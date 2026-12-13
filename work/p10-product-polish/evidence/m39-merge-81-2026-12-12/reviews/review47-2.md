通过；阻塞 0 条、不阻塞 4 条

审查对象：PR #82 的第二个提交 `dd32784e`（父提交 `c97ee0f5`），只读检出 `/tmp/bot-wt/r48-review`（已经挪到 dd32784e）。审前、审后 `git status --porcelain` 都是 0 行，HEAD 都是 `dd32784e`。会写文件的操作都在 `/tmp/r47-review/` 下（新开了一份克隆 `clone2`；上一份的 clone、clone-e 没再用）。路径和行号的说法同上一份：仓库路径相对于这个检出，行号是 `dd32784e` 里的，`m39/`、`m38/` 是两个证据目录。

**先说结论。** 上一次八条都处置了，处置写得也对；重放链这次原样跑就是 `VERIFY RESULT: PASS`。第二个提交带进来两处新错，都是一改就好的：① work/LOG.md 和 m39 的 README 把 review47-1 说成「在 e1f4c624 上」，其实是 c97ee0f5（e1f4c624 是 PR #81 的第一个提交，那一位是 review46-4）；② 更新说明第 20 行多了一个重复的括号。另外我上次的第 4 条还差一个目录。建议合并前再补一个小提交把这几处改掉（README 重出、六个文档重放就行，不牵涉读数）。

核对期间 /tmp/r47-run 的原件没动：十四份原件我在 22:55、22:59、23:02 各比一次，都和树里逐字节相同；我跑核对脚本那十秒里这个目录顶层变的只有 `pr-body-82.md`（22:58:53，PR #82 的正文，不是这一笔的原件）。

## 一、阻塞（0 条）

无。

## 二、不阻塞（4 条）

### 1. 新错：把 review47-1 说成「在 e1f4c624 上」（两处）

- 在哪：[work/LOG.md:3228](</tmp/bot-wt/r48-review/work/LOG.md#L3228>)、[m39/README.md:59](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L59>)；生成它们的是 [m39/patches/docs-r47a.py:182](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/docs-r47a.py#L182>) 和 [m39/patches/mk39.py:200](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py#L200>)（都用了 `C1`；`C1` 在 docs-r47a.py:149、mk39.py:16 里是 `e1f4c624`）。
- 是什么：review47-1 审的是 PR #82 的第一个提交 `c97ee0f5`（我的任务书和结论、提交说明 msg-r47b.txt:3、README:108 写的都是 c97ee0f5）。`e1f4c624` 是 PR #81 的第一个提交，审它的是 review46-4（LOG:3220）。两份脚本里的断言 `C1 in …review47-1(-prompt).md` 能过，只是因为我的任务书和结论里为了说 PR #81 也提到了 e1f4c624。README 自己前后也不一致（:59 对 :108）。
- 证据：

```
work/LOG.md:3228:**第一个提交的只读审查（review47-1，在 `e1f4c624` 上，新请的一位）。** …
m39/README.md:59:### 4b. 第一个提交的只读审查（review47-1，在 `e1f4c624` 上，新请的一位）和第二个提交
m39/README.md:108:| `reviews/review47-1.md` | 这一笔第一个提交的只读审查（在 c97ee0f5 上；4b 节） |
$ git log --format=%h %p -n 2 dd32784e
dd32784e c97ee0f5
c97ee0f5 52ac7fd5
```

- 建议：两份脚本里这一处换成 `c97ee0f5`（给它起个常量），断言改成「c97ee0f5 出现在任务书和结论里」；README 重出、六个文档重放。

### 2. 新错：更新说明第 20 行多了一个重复的括号

- 在哪：[docs-public/RELEASE-NOTES.md:20](</tmp/bot-wt/r48-review/docs-public/RELEASE-NOTES.md#L20>)；生成它的是 docs-r47a.py 里 `rn.replace(OLDGAP, NEWGAP)` 那一段。
- 是什么：那一节原来的句子是「…README 仍缺（原件清掉了）」，整句换成 NEWGAP（带着同样一个括号）之后就重了。:6、:13 两处是对的。
- 证据：

```
$ sed -n 20p docs-public/RELEASE-NOTES.md
- **还没做的**：PR #80 的合并和合并后的回测（读数并进合并之后的那一次文档更新）；m23 到 m28 六页的「复现」补不了（原件清掉了）（原件清掉了）；要你拍板的 11 条等答复。
```

- 建议：替换之前先把旧句末尾那个括号去掉，或者那一处换成不带括号的写法。

### 3. 上一次第 4 条还差一个目录：/tmp/r44-run

- 在哪：[m39/README.md:123-129](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L123-L129>)（「复现」一节的目录清单）、[m39/patches/verify-r47.sh:5](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh#L5>)。
- 是什么：清单的标题是「脚本真正读的目录」，但没列 `/tmp/r44-run`。核对脚本第一步就是 m37 重出，`mk37.py` 的 `Q` 是 /tmp/r44-run/（PR #79 回测的原件和驱动，没有回退），少了它就停。verify-r47.sh:5 把 m37 写成「要 /tmp/r45-run 在」，也没提 /tmp/r44-run（这半句是从 verify-r46.sh 照抄的）。另外 README:126 说 /tmp/r45-run「m37 重出也要它」，实测 m38、m39 也要（verify-r47.sh:5 这半句是对的，README 这一条漏了两个）。
- 证据（在私有挂载命名空间里把目录换成空目录，只在 clone2 里跑各个脚本的只比对）：

```
              换掉 /tmp/r44-run                         换掉 /tmp/r45-run                         换掉 /tmp/r46-run                换掉 /tmp/r47-run   换掉 /tmp/r45-review
mk37.py       rc=1 FileNotFoundError: '/tmp/r44-run/    rc=1 FileNotFoundError: '/tmp/r45-run/    rc=0                             rc=0                rc=0
mk38.py       rc=0                                     rc=1 FileNotFoundError: '/tmp/r45-run/    rc=0                             rc=0                rc=0
mk39.py       rc=0                                     rc=1 FileNotFoundError: '/tmp/r45-run/    rc=1 FileNotFoundError: '/tmp/r46-run/   rc=0          rc=0
k086-regen.sh 换掉 /tmp/r38-run、/tmp/r39-run、/tmp/r39-review3、/tmp/r41-run、/tmp/r42-run、/tmp/r43-run 各是 rc=1；换掉 r44、r45、r46 是 rc=0
```

- 建议：README 的清单加一条 `/tmp/r44-run`（m37 重出要它，没有回退），/tmp/r45-run 那一条写成 m37、m38、m39 重出都要；verify-r47.sh:5 照着改。

### 4. 两处说法略宽（小处）

- 在哪：[work/LOG.md:3228](</tmp/bot-wt/r48-review/work/LOG.md#L3228>)、[m39/README.md:61](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L61>)；[m39/README.md:115](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L115>)（对 :74）。
- 是什么：
  - 「m38 的四个脚本改前、改后重放，九个文件逐字节相同」把我的核法说宽了：我重放的是 m38 的文档脚本 docs-r46a.py（52ac7fd5 里的一份、c97ee0f5 里的一份各一遍），mk38.py 只跑了只比对，另外两份（build-57.sh、pre-merge-81.sh）是驱动，没有重放。
  - README:115 说 build-59.sh「照 build-58.sh 改的，只换了前提里要求的提交」；README:74 和脚本自己的头注释都说还多一步 patch-drv81.py（build-59.sh:5、:34-35）。
- 证据：上一份 review47-1 的 E 节；build-59.sh:5、:34-35。
- 建议：前一句改成「m38 的文档脚本 docs-r46a.py 改前、改后各重放一遍，九个文件逐字节相同」；后一句补「多一步 patch-drv81.py」。

## 三、核过什么

**1. 上一次八条的处置。**

- ① 十四份「自己的」文件和 /tmp/r47-run 的原件 `cmp`：`patches/` 下 mk39.py、docs-r47a.py、verify-r47.sh、build-58.sh、build-59.sh、msg-r47a.txt、msg-r47b.txt、patch-m38b.py、patch-drv81.py、pre-merge-82.sh 十份，`reviews/` 下四份，22:55 和 23:02 两次都是 `SAME`。入库的 `reviews/review47-1.md` 和我写的 /tmp/r47-review/review47-1.md 逐字节相同。提交说明和 `patches/msg-r47b.txt` 逐行相同。
- ② mk39.py:111 改成只数到 m39。在 clone2 里临时放一个带空清单的 m40 目录、再加一个 m41，跑完删掉：

```
这一页和重出来的一样（139 行，35 个文件）
rc=0
这一页和重出来的一样（139 行，35 个文件）
rc=0（加了 m40 之后）
这一页和重出来的一样（139 行，35 个文件）
rc=0（再加一个 m41）
这一页和重出来的一样（108 行，33 个文件）
rc=0（m38，带着 m40、m41）
删掉探针以后 porcelain: 0
```

- ③ `m39/pr-body-81.md` 和 /tmp/r46-run/pr-body-81.md 逐字节相同（48 行）；第 17 行是「…（干净检出；21:14:51 起跑、21:18:46 收…）」；mk39.py:138-140 找到这一行（断言行号是 17）、用正则从它里面取出起跑时刻，README:36 用的就是这个数。README:36 写了「这个起跑时刻是作者当时记在 PR #81 正文里的，pr-body-81.md 第 17 行；没有单独的输出文件」，LOG:3226 也注明了。
- ④「复现」一节：/tmp/r46-run 那一条列的各项（pr-merge.json、pr-merge.txt、postmerge81/、postmerge81.out、premerge81.out、premerge81b.out、两个驱动、pr-body-81.md）和 mk39.py:15、:121-122、:138、:206 和 SRC 清单读的对得上；/tmp/r47-run 标了「可省」；k086-regen.sh 的六个目录和它自己的头注释一样；/tmp/r32-run 从核对脚本要的目录里拿掉了。README:138 改成「/tmp/r32-run/mksums.py（原件；…树里没有这个文件——只有入库脚本用，核对脚本不用）」：`git log --oneline --all -- '*mksums*'` 是空，确实从没入库。verify-r47.sh:5-6 现在写 /tmp/r47-run「可省」，对。差的 /tmp/r44-run 见不阻塞第 3 条。
- ⑤ 两份驱动：m38/patches/pre-merge-81.sh、m39/patches/pre-merge-81.sh、m39/patches/post-merge-81.sh 和 /tmp/r46-run 的原件逐字节相同（原件 22:51:00 被 patch-drv81.py 同步过）。和 c97ee0f5 比：pre-merge-81.sh（m38、m39 两份一样）只改了 :7 的用法行（/tmp/r46-run/premerge81/ 改成 /tmp/r45-run/premerge81/，和 :9 的 `RUN` 一致）；post-merge-81.sh 只改了 :2、:4、:6 三行头注释。去掉注释行以后三份都和 c97ee0f5 相同：

```
post-merge-81.sh：非注释行完全相同
m39 pre-merge-81.sh：非注释行完全相同
m38 pre-merge-81.sh：非注释行完全相同
```

  所以 `B=7ef6e23e`（:15）、grep 的名单（:18）、:23 的抬头都没动。README:18（第 2 节）和 :39（2b 节）各加了那一句，说的和实际相符；文件表 :97 也改了。
- ⑥ RELEASE-NOTES.md 里「README 仍缺」是 0 处；:6、:13、:20 都是「「复现」补不了（原件清掉了）」（:20 多一个括号，见第 2 条）。
- ⑦ H-307（:335）、H-308（:336）的「在哪」一格不再引自己；全表 313 行里「在哪」引到自己编号的只有 H-27（m1 的 README 里真的提到它）。
- ⑧ 版本行（:5）是「本表覆盖到 2026-12-12 晚上」，枚举加了「等审查的时候又查出一条，只读审查 review47-1 之后五条」。

**2. 第二个提交新加的内容。**

- work/LOG.md：四段在 :3222（第二次确认）、:3224（合并）、:3226（合并前后的回测）、:3228（只读审查），先后顺序对（review46-5 的任务书 21:43、结论 21:48 → 合并 21:49 → 回测 21:50–21:54 → review47-1 的任务书 22:11）；LOG 现在 3228 行，前 3221 行没动。新段的数：229 行、sha16 `e3c81c8081b2bc02`、任务书 37 行、阻塞 0 条不阻塞 8 条、18 份、九份原件、九个文件、42 passed，都和我那份一致；八条的列举和我的原文一致（说宽了的一处见第 4 条）；括号成对。:3222 那段补的 H-307、H-308 两句和 README:57、4b 表第 6 行一致。
- 幻觉日志：H-01 到 H-313 连续 313 行；按类别数是 事实记错 79、结论下早了 27、判据写错 93、工具误用 106、误操作 8，和 :15-:19 五行相同（79 + 27 + 93 + 106 + 8 = 313）；H-309 到 H-313 五行都是 8 格、没有空格，全表没有格数不是 8 的行。五行的「什么」和我上一份对得上：H-309 的 `AssertionError: 51` 就是我那次探针的输出，「何时」标的条号 2、1、3–4、5、7–8 合起来正好八条。H-308「为什么错」里说的交接第 133 行，确实写着 m23 到 m28 补不了「复现」。
- m39 README 4b 表（:63-72）逐行对我上一份的八条：转述一致；处置栏写的（同步原件、只数到 m39、pr-body-81.md 第 17 行、复现和头注释改准、patch-drv81.py 原件同步、更新说明三处、H-307 和 H-308 两格、版本行）都落实了，H-309 到 H-313 的编号也对。「一句话结论」第 4 点（:8）：229 行、sha16 `e3c81c8081b2bc02`、阻塞 0 条不阻塞 8 条，对。README 全文 139 行括号逐行成对，和 mk39.py 重出来的一样。

**3. 重放链（clone2，dd32784e，原样跑，没换原件，22:58:53–22:59:03）。**

```
$ bash work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh . /tmp/r47-review/verify2
docs-r47a --strict-first：rc=0；已写 7 个文件；已改 17、新加 4、已有 0
docs-r47a 再干跑：rc=0；干跑 7 个文件；已改 0、新加 0、已有 21
六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同
m37 重出（第一次，只比对）：rc=0；这一页和重出来的一样（188 行，71 个文件）
m38 重出（第一次，只比对）：rc=0；这一页和重出来的一样（108 行，33 个文件）
m39 重出（第一次，只比对）：rc=0；这一页和重出来的一样（139 行，35 个文件）
K-086 的守卫：rc=0；5 passed in 0.27s
五个重出的页、六个清单、m31 的方法：rc=0；REGEN RESULT: PASS
带清单的证据目录：50 个，不过的 0 个
检出还原干净
VERIFY RESULT: PASS
verify-r47.sh exit code: 0
```

（中间 docs-r45b、docs-r45c、docs-r46a 四行和第二次的三个重出行也都 rc=0，全文在 /tmp/r47-review/verify2.stdout。）七个文件和提交里的逐字节相同，就是「六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同」那一行。/tmp/r47-run/build-59.out（22:54:01）末尾也是 `VERIFY RESULT: PASS`、`19 files changed, 600 insertions(+), 68 deletions(-)`、`BUILD RESULT: PASS`，和提交对得上。

**4. m38。** `m38/README.md：52ac7fd5 和 dd32784e 之间没有改动`；m38 下动的还是 SHA256SUMS 和四个脚本（这一笔只又改了 pre-merge-81.sh 的用法行）；m38 的清单 `sha256sum -c` rc=0（33 条对 33 个文件），m39 的清单 rc=0（35 条对 35 个文件）；两份清单用 /tmp/r32-run/mksums.py 重出之后 clone2 还是干净的。

**5. 范围和敏感内容。** `git diff --name-only 52ac7fd5 dd32784e -- scripts app` 是 0；两个提交合起来 48 个文件 = m39 下 36 个 + m38 下 5 个 + 七个非证据文件（五个文档、交接、阶段报告），没有别的证据目录；第二个提交单独是 19 个文件（+600、−68）。第二个提交的 600 行新增我扫了：ghp_、github_pat_、gho_、ghs_、sk-、xox、AKIA、eyJ、hf_、AIza、Bearer、私钥开头、token=／api_key=／password= 这一类、带 @ ? # 的 :// 地址、UUID、邮箱、.dsh／.claude／.config／.local/share 下的会话路径，都是 0 命中，一个 URL 都没有。/home/ 下只有 /home/lingxufeng 和 /home/lingxufeng/bot（驱动里的，允许的）。新增的 6 个文件都是 100644。

**6. 四个文档守卫（clone2，Python 3.13.5、pytest 9.0.3，隔离的 HOME 和 TMPDIR）。**

```
$ env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py
..........................................                               [100%]
42 passed in 3.00s
guards exit code: 0
```

## 四、没核什么

- 全量 pytest、model_check、验收清单、演示、20 单元：没重跑。第二个提交自己的合并前整遍（/tmp/r47-run/premerge82b.out，22:58:27）不在任务书里，没看。
- H-308 的「为什么错」「怎么发现」是作者自述；H-313「什么」里说「H-308 的同一格也是」——H-308 第一次入库就是这一笔，c97ee0f5 里还没有它，那个中间版没提交过，核不到。
- 「build-58 第一遍停在这一步」还是只有作者的说法（README:57、H-307）。
- 「新请的一位」「review-r47a 那一位」：前者是我自己（这次确实是新请的），后者的名字树里没有旁证。
- 两份驱动的原件在 22:51:00 被 patch-drv81.py 改过：我只核了树里和现在的原件相同、非注释行没变；改之前的原件已经不在。
- 主工作区有没有快进、gh 的输出、用户答没答那 11 条：同上一份，没核。

## 五、我留下的东西

/tmp/r47-review/ 下：这一份（review47-2.md）；脚本 r2-cmp.sh、r2-dirs.sh、r2-verify.sh、r2-what-changed.sh、r2-checks.sh、r2-scope.sh、r2-guards.sh、r2-mask.sh、r2-final.sh；输出 verify2/ 和 verify2.stdout、guards2.out、added2.txt、added2-all.txt、mask.out、r47-run-hash-before.txt、r47-run-hash-after.txt；clone2/（干净）。上一份的 clone、clone-e、r47-run-snap 没再用。真目录 /tmp/r47-run、/tmp/r46-run、只读检出都没动。
