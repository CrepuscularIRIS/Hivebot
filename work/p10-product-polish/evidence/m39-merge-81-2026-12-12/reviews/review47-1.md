通过；阻塞 0 条、不阻塞 8 条

审查对象：PR #82 的提交 `c97ee0f5`（父提交 `52ac7fd5`），只读检出 `/tmp/bot-wt/r48-review`。审前、每次在检出里跑完、审后 `git status --porcelain` 都是 0 行，HEAD 都是 `c97ee0f5`。会写文件的操作都在 `/tmp/r47-review/` 下（两份克隆 `clone`、`clone-e`，脚本和输出也在那里）。下面不带目录的仓库路径都相对于这个检出，行号是 `c97ee0f5` 里的；`m39/` 指 `work/p10-product-polish/evidence/m39-merge-81-2026-12-12/`，`m38/` 同理。

**先说一句（不是提交的错，但决定 B、D 两条怎么读）。** 这一笔自己的三份原件（`/tmp/r47-run` 下的 mk39.py、docs-r47a.py、verify-r47.sh）在提交之后被改了（22:17:53、22:18:41、22:18:54，是在备第二个提交）。所以 B、D 两条现在原样跑都不过，停在 `('树里入库的和 /tmp/r47-run 里的不一样', 'patches/mk39.py')`，其余各步都过；把 `/tmp/r47-run` 换回提交当时的九份就都过（只在我自己进程的挂载命名空间里换，真目录没动）。提交当时九份和原件逐字节相同（我在 22:17:53 之前比过，全是 SAME）。详见不阻塞第 1 条。

## 一、阻塞（0 条）

无。

## 二、不阻塞（8 条）

### 1. B、D 两条现在原样跑不过：这一笔自己的原件在提交之后被改了

- 在哪：`/tmp/r47-run` 的 mk39.py、docs-r47a.py、verify-r47.sh；提交里比它们的地方是 [m39/patches/mk39.py:35-50](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py#L35-L50>)（`own()`，「在就比」）。
- 是什么：提交是 22:10:18 打的。三份原件在 22:17:53、22:18:41、22:18:54 被改，同目录 22:18–22:19 多了 build-59.sh、msg-r47b.txt、build-59.out、docs-r47b.out（改后的 mk39.py 多了 build-59.sh、msg-r47b.txt 两项和「H-308」那一段）。`own()` 只要比出不同就断言，于是 `mk39.py .` 只比对和 `verify-r47.sh` 都在 m39 重出这一步停住。
- 证据：
  - 提交当时九份和原件相同：原件被改之前（同一次输出的目录列表里 mk39.py 还是 22:08、没有 build-59 的文件）`cmp` 的九行都是 `SAME`；现在再比是 `DIFF mk39.py`、`DIFF docs-r47a.py`、`DIFF verify-r47.sh`，其余六份仍 `SAME`。/tmp/r47-run/build-58.out（22:10:18）末尾三行是 `VERIFY RESULT: PASS`、`42 files changed, 1358 insertions(+), 22 deletions(-)`、`BUILD RESULT: PASS`。
  - 原样跑（22:27–22:28）：

```
$ python3 work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py .        # 只读检出
AssertionError: ('树里入库的和 /tmp/r47-run 里的不一样', 'patches/mk39.py')
rc=1
$ bash work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh . /tmp/r47-review/verify-asis     # 克隆 c97ee0f5
m39 重出（第一次，只比对）：rc=1；AssertionError: ('树里入库的和 /tmp/r47-run 里的不一样', 'patches/mk39.py')
m39 重出：rc=1；AssertionError: ('树里入库的和 /tmp/r47-run 里的不一样', 'patches/mk39.py')
VERIFY RESULT: FAIL
verify-r47.sh exit code: 1
```

  - 换回提交当时的九份再跑（`unshare -Urm` 里 `mount --bind` 到 `/tmp/r47-run`；九份用 `git show c97ee0f5:…` 取，和我在 22:17 之前比过的原件是同一内容）：

```
$ bash work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh . /tmp/r47-review/verify     # 克隆 c97ee0f5，22:29
docs-r45b --strict-first：rc=0；已写 6 个文件；已改 24、新加 3、已有 0
docs-r46a --strict-first：rc=0；已写 7 个文件；已改 22、新加 4、已有 0
docs-r47a --strict-first：rc=0；已写 7 个文件；已改 15、新加 4、已有 0
docs-r47a 再干跑：rc=0；干跑 7 个文件；已改 0、新加 0、已有 19
六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同
m37 重出（第一次，只比对）：rc=0；这一页和重出来的一样（188 行，71 个文件）
m38 重出（第一次，只比对）：rc=0；这一页和重出来的一样（108 行，33 个文件）
m39 重出（第一次，只比对）：rc=0；这一页和重出来的一样（107 行，29 个文件）
K-086 的守卫：rc=0；5 passed in 0.23s
五个重出的页、六个清单、m31 的方法：rc=0；REGEN RESULT: PASS
带清单的证据目录：50 个，不过的 0 个
检出还原干净
VERIFY RESULT: PASS
verify-r47.sh exit code: 0
```

  - 同样换过之后单跑 `mk39.py .`（只读检出里、克隆里各一次）都是 `这一页和重出来的一样（107 行，29 个文件）`、rc=0；只读检出跑完仍是 0 行。
- 建议：① 第二个提交推上去之后在新的头上重跑 `verify-r47.sh` 并把输出留住（/tmp/r47-run/verify-precommit.out 现在已经是第二个提交那一遍的了）；② 只合并 c97ee0f5 一个提交的话，合并后回测里 `verify-r47.sh` 那一步会红（同一个原因），要等第二个提交；③ 审查在跑的时候别改原件目录，或者告诉审查者用快照。

### 2. mk39.py 自己数带清单的证据目录时又数了全树（H-307 同一种读数）

- 在哪：[m39/patches/mk39.py:111](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py#L111>)。
- 是什么：这一笔把 m38 的生成脚本改成只数到 m38（数全树的话加了下一页就红），但这一页自己的 mk39.py:111 还是数全树的 `*/SHA256SUMS` 再减去自己那一份、断言等于 49。下一页入库时 m39 重出会在这里红，和这一轮 build-58 第一遍停住的是同一种读数。H-307 的「为什么错」一格写的正是「没有搜别的生成脚本里有没有同一种会跟着树长的读数」，这一回没搜到自己这份。
- 证据（在 clone-e 里临时放一个带空清单的 m40 目录，跑完删掉，`porcelain` 仍是 0 行）：

```
--- 不动树：命名空间里只比对（应过）
这一页和重出来的一样（107 行，29 个文件）
rc=0
--- 临时加一个带空清单的 m40 目录（未跟踪）之后再只比对
AssertionError: 51
rc=1
```

- 建议：下一个提交里照 [m38/patches/mk38.py:122](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/patches/mk38.py#L122>) 的写法改成只数到 m39（不带 m 编号的目录照算），m39 重出。

### 3. 「21:14:51 起跑」没有原件，是脚本里写死的

- 在哪：[m39/patches/mk39.py:121](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py#L121>)、[m39/patches/docs-r47a.py:175](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/docs-r47a.py#L175>)；写进了 [m39/README.md:35](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L35>) 和 [work/LOG.md:3224](</tmp/bot-wt/r48-review/work/LOG.md#L3224>)。
- 是什么：第一个提交合并前那一遍的起跑时刻在两份脚本里都是字面量 `21:14:51`；同一格里的全量、守卫、收的时刻、负载都是从 `premerge/first-out.txt` 读的。[README.md:9](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L9>) 说「读数都是脚本从输出文件和 git 里读出来的」，对这一个数说过头。README:35 说了逐项输出被第二遍盖掉，但没说起跑时刻因此没有原件。
- 证据：`grep -rIn 21:14:51 /tmp/r45-run /tmp/r46-run /tmp/r47-run` 只命中 `/tmp/r46-run/pr-body-81.md:17`（PR 正文，带着起跑时负载 8.82 8.40 8.16）和这两份脚本，没有一份输出文件。旁证对得上：/tmp/r45-run 的 mtime 是 21:14:48.7（`premerge81/` 建出来的时刻），21:14:51 起跑加 219.64 秒再加后面四步正好 21:18:46 收；但核不到原件。
- 建议：README 2b 那一格和 LOG 那一句注明「起跑时刻是作者当时记下的（见 PR 正文），逐项输出没有留」。

### 4. 「复现」一节有几处和脚本真正读的不一致

- 在哪：[m39/README.md:99](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L99>)、[README.md:103](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L103>)、[README.md:106](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L106>)、[m39/patches/verify-r47.sh:5](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh#L5>)。
- 是什么：
  - README:99 写「两遍合并前整遍的逐项原件和驱动的输出在 /tmp/r45-run」。两遍的驱动输出（premerge81.out、premerge81b.out）在 /tmp/r46-run（[mk39.py:15](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py#L15>) 的 `Q`、:206、:121-122），/tmp/r45-run 下只有第二遍的逐项原件（`premerge81/`）。
  - README:103 把 /tmp/r32-run 列成 `verify-r47.sh` 要的目录；verify-r47.sh、mk37.py、mk38.py、k086-regen.sh 都不读它，只有入库脚本重出清单时用。README:106 说「m32 入库的 mksums.py」，树里没有这个文件，只有原件 /tmp/r32-run/mksums.py（这句是从 m38 的 README 照抄的）。
  - verify-r47.sh:5 说「m39 重出还要 /tmp/r47-run 在」，它是可省的（下一行自己和 mk39.py:34-50 都说「不在就只用树里的」）；m39 真正少不了的是 /tmp/r46-run 和 /tmp/r45-run。
- 证据：mk39.py:15 的四个目录是 /tmp/r46-run/、它下面的 postmerge81/、/tmp/r45-run/premerge81/、/tmp/r47-run/；`ls /tmp/r45-run | grep -c premerge81.*out` 是 0，/tmp/r46-run 里有 premerge81.out、premerge81b.out；`git ls-files | grep -i mksums` 是空。
- 建议：照 mk39.py 实际读的写一遍。不影响重放。

### 5. 入库的 pre-merge-81.sh 不是跑那两遍的那一份；两份驱动里还有照抄的旧话

- 在哪：[m39/patches/pre-merge-81.sh:20](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/pre-merge-81.sh#L20>)、[pre-merge-81.sh:7](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/pre-merge-81.sh#L7>)（对 :9）；[m39/patches/post-merge-81.sh:4](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/post-merge-81.sh#L4>)、[post-merge-81.sh:6](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/post-merge-81.sh#L6>)；[m39/README.md:31](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L31>)、[README.md:17](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L17>)。
- 是什么：
  - review46-5 第 4 条的处置把 :20 的提示句改了，并且「原件同步」（README:53），入库进 m39 的就是改后的那份。可 `premerge/driver.out:3`、`premerge/first-out.txt:3` 印出来的是改之前的两句（第一遍还是带重样的那一句）。照入库的这份重跑，第 3 行和存着的输出对不上。README:31 只说「驱动是 patches/pre-merge-81.sh」，没点出这一点。
  - 同一份 :7 的用法行写「输出在 /tmp/r46-run/premerge81/」，:9 实际是 /tmp/r45-run/premerge81（照 pre-merge-80c.sh 改的时候漏的）。
  - post-merge-81.sh:4「这一笔只动证据、文档、一条测试和三份工作文件（阶段报告、交接、LEARNINGS.md）……先核相对 f86ad56a 的改动」是从 post-merge-80.sh:4 原样抄来的；脚本用的基准是 :15 的 `B=7ef6e23e`，PR #81 也没动测试和 LEARNINGS.md。:6「用法：post-merge-80.sh」也是旧名。README:17 只点了「一个提交」。
- 证据：

```
premerge/driver.out:3     …不在证据目录、六个文档和这一笔顺手改的阶段报告、交接里的个数：0（0 就是清单不用重跑的依据；相对 PR #80 的合并提交，scripts/、app/ 一个文件都没动）
premerge/first-out.txt:3  …不在证据目录、六个文档、六个文档和这一笔顺手改的阶段报告、交接里的个数：0（0 就是清单不用重跑的依据；…）
pre-merge-81.sh:20        …不在证据目录、六个文档、阶段报告和交接里的个数：$NCRIT（0 就是清单不用重跑的依据；grep 的名单还放行了那一条测试、LEARNINGS.md 和 T28b.md 的回执——这一笔没动它们；…）
```

  /tmp/r46-run/pre-merge-81.sh 的 mtime 是 22:00:23（两遍是 21:14 和 21:43 跑的），它和树里 m38、m39 的两份逐字节相同；`git diff 52ac7fd5 c97ee0f5 -- m38/patches/pre-merge-81.sh` 只有 :20 这一行。
- 建议：README 2b 加一句「入库的驱动是提示句改过之后的，跑的时候印出来的第 3 行见两份输出」；三处旧话下一笔顺手改准（原件同步、m39 重出）。都不影响读数。

### 6. 更新说明里「m23 到 m28 六页的 README 仍缺」说得不准

- 在哪：[docs-public/RELEASE-NOTES.md:6](</tmp/bot-wt/r48-review/docs-public/RELEASE-NOTES.md#L6>)（:13、:20 是以前留下的同一句）。
- 是什么：六页都有 README.md，缺的是「复现」要读的原件（清掉了，重不出来）。:20 那一句带着「（原件清掉了）」，意思是对的；:6 没有这半句。
- 证据：m23 到 m28 六个目录各有 1 个 README.md（m24 的没有「复现」一节，其余五个有）。作者已经在备第二个提交改这三处（/tmp/r47-run 里改过的 mk39.py 多了「H-308」那一段，build-59.out 是 `BUILD RESULT: PASS`）。
- 建议：等第二个提交，合进来之后这一条不用再处置。

### 7. H-307 的「在哪」一格里写「幻觉日志 H-307」是自己引自己

- 在哪：[docs/product/AI-HALLUCINATION-LOG.md:335](</tmp/bot-wt/r48-review/docs/product/AI-HALLUCINATION-LOG.md#L335>)。
- 是什么：这一格记错在哪、改在哪；H-307 的错在 m38 的 mk38.py、改在 patch-m38b.py，把自己这一行也列进去没有信息。全表 307 行里「在哪」一格引到自己编号的只有这一行（H-27 那一行是因为 m1 的 README 里真的提到它）。
- 证据：脚本数出来 `自己引自己的行: 2 [('27', …), ('307', 'm38 的 patches/mk38.py、m39 的 patches/patch-m38b.py；幻觉日志 H-307')]`。
- 建议：去掉末尾那半句。

### 8. 幻觉日志版本行还写「覆盖到 2026-12-12 下午」

- 在哪：[docs/product/AI-HALLUCINATION-LOG.md:5](</tmp/bot-wt/r48-review/docs/product/AI-HALLUCINATION-LOG.md#L5>)。
- 是什么：这一笔新加的两条是 21:43（review46-5 的任务书）和 22:10 前后（入库时）的；H-303 到 H-305 也是晚上加的，「下午」早就偏了。这一行这次改过，顺手可以只写日期或改成「晚上」。
- 证据：/tmp/r46-run/review46-5-prompt.md 的 mtime 21:43:15，/tmp/r47-run/review46-5.md 是 21:48:55，提交是 22:10:18。
- 建议：顺手改；守卫只比日期，不改也不红。

## 三、核过什么

**A. m39 入库的输出对原件（cmp）。** 18 份逐字节相同：pr-merge.json、pr-merge.txt、patches/post-merge-81.sh、patches/pre-merge-81.sh ← /tmp/r46-run；driver.out ← /tmp/r46-run/postmerge81.out；pytest.txt、model-check.txt、doc-guards.txt、verify.txt、verify/verify.out、sums.txt ← /tmp/r46-run/postmerge81/；premerge/driver.out ← premerge81b.out；premerge/first-out.txt ← premerge81.out；premerge/ 下其余五份 ← /tmp/r45-run/premerge81/。九份「自己的」文件（patches 七份、reviews 两份）在原件被改之前和 /tmp/r47-run 逐字节相同；reviews 两份和 /tmp/r45-review/review46-5.md、/tmp/r46-run/review46-5-prompt.md 也相同。提交说明和 patches/msg-r47a.txt 逐行相同。merge.txt 对 git：

```
$ git rev-parse 52ac7fd5 52ac7fd5^ 52ac7fd5^2 7ef6e23e eca93cbc
52ac7fd56d543ef344bdcd0ef0d84914a4ab142c
7ef6e23e9508cd7a20e9977bc1bcd9abd308950a
eca93cbcfa893310f60ac53c1250e41912ea910b
$ git rev-parse '52ac7fd5^{tree}' 'eca93cbc^{tree}'
3ff0884a74ecfd327d092bfb70850c3ce039aeb4
3ff0884a74ecfd327d092bfb70850c3ce039aeb4
$ git log -1 --format=%cI 52ac7fd5
2026-12-13T10:49:54+08:00
$ date +%Z%z
EST-0500
```

PR #81 的两个提交是 eca93cbc、e1f4c624（`git log --format=%h %p 7ef6e23e..eca93cbc`）；`git diff --name-only 7ef6e23e 52ac7fd5 | wc -l` 是 46，证据目录 39 个，另外七个是 RELEASE-NOTES、ACCEPTANCE、AI-HALLUCINATION-LOG、HANDOFF、LOG、PLAN、STAGE-REPORT（六个文档里的五个 5 个加 work/ 下两份 2 个）；带 `-- scripts app` 是 0。merge.txt:9-13 的五行和 `git log … -n 5 52ac7fd5` 相同。02:49:54Z 减 5 小时是当地 21:49:54，和提交时刻（+08:00 的 10:49:54）同一秒。README 的数逐个对原件：

- 46 = 39 + 5 + 2：git，同上。
- `483 passed, 11 subtests passed in 220.18s (0:03:40)`、rc=0：pytest.txt:9-10。
- `21:50:26`、负载 `8.14 9.33 9.06`：pytest.txt:1。
- `pass=15 fail=0`、rc=0、`21:54:07`：model-check.txt:1、:17-18。
- `42 passed in 2.57s`、rc=0、`21:54:08`：doc-guards.txt:1、:3-4。
- 核对脚本「已改 22、新加 4、已有 0」「干跑 7 个文件；已改 0、新加 0、已有 26」、`21:54:11`：verify.txt:1、:6-7。
- 49 个目录 rc=0（入库后 50 个）：sums.txt 49 行都以 `sha256sum -c rc=0` 结尾；52ac7fd5 上 49 个、c97ee0f5 上 50 个 SHA256SUMS。
- `21:54:21`、负载 `8.70 9.02 9.00`、开头三行：driver.out:1-3、:9。
- 第二遍 `220.77s`、`42 passed in 2.83s`、`21:43:18` 起跑、`21:47:14` 收、负载 `11.29 9.81 9.08`：premerge/pytest.txt:1、:9；premerge/driver.out:4、:6、:9。
- 第一遍 `219.64s`、`42 passed in 2.67s`、`21:18:46` 收、负载 `8.23 8.42 8.23`：premerge/first-out.txt:4、:6、:9。
- 第一遍 `21:14:51` 起跑：没有原件（不阻塞第 3 条）。

**B. mk39.py 只比对。** 原样（真目录）rc=1，停在不阻塞第 1 条那一处；换回提交当时的九份之后，只读检出里和克隆里都是 rc=0、`这一页和重出来的一样（107 行，29 个文件）`。「复现」一节的 /tmp 目录：:102 写的对；:99、:103、:106 和 verify-r47.sh:5 有出入（不阻塞第 4 条）。

**C. 七个文档的改动（一共 29 行新增）。**

- [work/LOG.md](</tmp/bot-wt/r48-review/work/LOG.md#L3222-L3226>)：只在末尾加了三段（:3222、:3224、:3226），三段里的数都对上原件（见 A）；review46-5 的 48 行、sha16 `af7bfa5ce2a4d508`、任务书 12 行对上；「premerge/ 下七份」对上（driver.out、first-out.txt、pytest.txt、model-check.txt、doc-guards.txt、verify.txt、sums.txt）。
- [work/p10-product-polish/PLAN.md:120](</tmp/bot-wt/r48-review/work/p10-product-polish/PLAN.md#L120>)：仍是 `- [ ]`，主线 `52ac7fd5`，没打勾。
- [docs/product/ACCEPTANCE.md:5](</tmp/bot-wt/r48-review/docs/product/ACCEPTANCE.md#L5>) 表头换成 `52ac7fd5`；:105 pytest 行「整遍跑过的二十次」我数了是 20 条（52ac7fd5、eca93cbc、e1f4c624 新加在最前，带着 220.18s、220.77s、219.64s 和各自的证据文件）；§4 加的 m39 一行在 m38 行后面，版本格 `0.4.7（repo 52ac7fd5）`。
- [docs-public/RELEASE-NOTES.md:1-7](</tmp/bot-wt/r48-review/docs-public/RELEASE-NOTES.md#L1-L7>)：新的一节在顶上，四句里的数都和原件对上（除了不阻塞第 6 条那半句）。
- [docs/product/AI-HALLUCINATION-LOG.md](</tmp/bot-wt/r48-review/docs/product/AI-HALLUCINATION-LOG.md#L331-L335>)：H-01 到 H-307 连续 307 行；按类别数是 事实记错 77、结论下早了 27、判据写错 93、工具误用 102、误操作 8，和 :15-:19 五行相同（77 + 27 + 93 + 102 + 8 = 307）；H-303、H-306、H-307 都是 8 格、没有空格，全表没有格数不是 8 的行；版本行（:5）加了「第二次确认 review46-5 之后一条，第 46 轮入库时自己又查出一条」。H-303 的「在哪」改成「m38 的 README 开头第 3 点和第 3 节」：m38 的 README:7 是开头第 3 点、:35 是第 3 节，两处都是 `4eedec91`，m38 的 README 里已经没有 `f095e31f`。H-306、H-307 说的五条小处和入库时碰到的那一处，和 review46-5.md:40-48、patch-m38b.py、mk38.py:122 对得上。
- [work/HANDOFF.md](</tmp/bot-wt/r48-review/work/HANDOFF.md#L6-L113>)：:6 更正段、:14 主线提交（PR #74 到 #81 八次合并后的回测都在 ACCEPTANCE 的 pytest 行里：51523a64、f00298eb、80aeb909、4eedec91、f095e31f、f86ad56a、7ef6e23e、52ac7fd5）、:19 测试行、:113 待办第 1 条，数都对上；交接里提到 PR #81 的只有这四处，说法一致。
- [work/p10-product-polish/STAGE-REPORT-2026-12-12.md:38](</tmp/bot-wt/r48-review/work/p10-product-polish/STAGE-REPORT-2026-12-12.md#L38>) 和 :89 两处补了 `:3216`；:6 更正段补了半句和「阶段快照」那一句。它里面的「PR #74 到 #80 七次」「最近三次合并」从这一笔起不跟着改，和那一句一致。
- 行号引用：LOG.md:3164 是 PR #77 合并后的回测那一段（含「14 步一致」）、:3178 是 PR #78「合并和回测」（「验收清单没有重跑」）、:3196 是 PR #79「合并后的回测 PASS」、:3216 是 PR #80「合并后的回测 PASS（7ef6e23e…）」；四行在 52ac7fd5 和 c97ee0f5 里 sha 相同（f3dc1b4a57e5129c、ecf17a97e76695cf、18b4334ba5aa284e、646477b977384879），LOG 只在末尾加行。PLAN.md:126-133 是第 40 轮收尾到第 45 轮那八行（PR #74 到 #80 的合并记录都在里面），:133 是第 45 轮那一行、已打勾。ACCEPTANCE.md:105 是 pytest 那一行。交接的待办顺序是第 4 节（:109 起），:113 是第 1 条，docs-r46a.py:270 的备注改成「交接第 4 节」是对的。
- 括号：七个文档里新增的 29 行，全角括号、半角括号和「」逐行成对；m39 的 README 107 行也逐行成对。
- 没说过头：m39 README:3 写明「都是作者跑的」；ACCEPTANCE 的「复跑人」那段没动；review46-5 在 README:46 和 LOG:3226 里都写成请来的确认，写它核过的内容没有超出 review46-5.md 自己写的（:7-30）。
- README 第 3 节的依据：accept.sh 第 1 步是 `python3 -m pytest -q scripts/tests`，第 2 到 12 步调的脚本在 m1-clean-install、m1-main-path、m15-wait-window、m2-idle-look、m2-ui-footprint、m3-crash-recovery、m3-fault-injection 七个目录和 scripts/ 下（10 处调用，和 mk39.py:74-76 的断言一样）；这七个目录和 scripts/demo、整个 scripts/ 相对 7ef6e23e 和相对 52ac7fd5 改了的文件都是 0；这些脚本里没有一份读改动的文件（唯一对上的是 crash-recovery-check.sh:107 一句报错话里提到 KNOWN-ISSUES，不是读文件）。m35 的第 3、4 节是 4eedec91 上的两遍清单、都是 14 步一致，m35 入库了 accept-run.sh。

**D. 重放链。** 原样跑 `VERIFY RESULT: FAIL`（只在 m39 重出那两步，原因见不阻塞第 1 条）；换回提交当时的九份之后 `VERIFY RESULT: PASS`、退出码 0（输出见上）。docs-r47a.py 严跑「已写 7 个文件；已改 15、新加 4、已有 0」、干跑「干跑 7 个文件；已改 0、新加 0、已有 19」，`git diff --quiet HEAD -- 六个文档 阶段报告 交接 T28b` 通过，也就是七个文件和提交里的逐字节相同；这一步两次跑（原样、换回）都一样，因为它不读 /tmp/r47-run。克隆跑完 `porcelain` 0 行。

**E. m38 的四个脚本。**
- docs-r46a.py 改前（52ac7fd5 里的一份，sha16 `ab670caf6d034b64`）、改后（c97ee0f5 里的一份，sha16 `1c29beb7d5c59042`）只差 :270 一行备注。各从退回去的状态（六个文档退回 ba8a23b7、三份退回 0a080610）依次重放 docs-r45b.py、docs-r45c.py、docs-r46a.py：

```
--- E1 改前的脚本（52ac7fd5 里的一份）重放
已写 7 个文件；已改 22、新加 4、已有 0
干跑 7 个文件；已改 0、新加 0、已有 26
OLD==52ac7fd5  （九个文件都是）
--- E2 改后的脚本（c97ee0f5 里的一份）重放
NEW==52ac7fd5  （九个文件都是）
--- E3 九个文件：改前重放 vs 改后重放
九个文件逐字节相同（9 个）
```

- mk38.py 的新计数在当前树上：

```
全树带清单的目录: 50   旧式断言 NMAN-1 == 48 -> 49
只数到 m38: 49   新式断言 NMAN-1 == 48 -> 48
被新式排除的目录: ['m39-merge-81-2026-12-12']
```

  只比对：`这一页和重出来的一样（108 行，33 个文件）`、rc=0。mk37.py:192 有同一类的改法（只数到这一页）。
- README 没变：`m38/README.md: 52ac7fd5 和 c97ee0f5 之间没有改动`。m38 下动的只有 SHA256SUMS 和四个脚本（5 个文件，9 行换 9 行）；SHA256SUMS 只换了四条的哈希，`sha256sum -c` rc=0（33 条对 33 个文件）。m39 的清单 29 条对 29 个文件，rc=0。两份清单用 /tmp/r32-run/mksums.py 重出之后 `git status --porcelain` 还是 0 行。/tmp/r46-run 里这四个脚本的原件和树里的逐字节相同（「原件同步」）。build-57.sh:17 的注释、docs-r46a.py:270 的备注、pre-merge-81.sh:20 的提示句、mk38.py:4 的说明都改准了；全树 `git grep`「f095e31f 上跑过两遍」只剩审查结论和描述这一条的句子。

**F. review46-5 的五条都处置了，没有写错或写少。** 逐条对 /tmp/r45-review/review46-5.md:40-48（和入库的那份相同）：① mk38.py:4 的说明改成 4eedec91；② AI-HALLUCINATION-LOG.md:331 的「在哪」改成「开头第 3 点和第 3 节」；③ STAGE-REPORT:38、:89 都补了 `:3216`，:6 加了「阶段快照」那一句；④ pre-merge-81.sh:20 的提示句照 grep 的名单说了（那一笔确实没动 `scripts/tests/evidence_readme_sources_test.py`、LEARNINGS.md、T28b.md：46 个文件里没有）；⑤ build-57.sh:17、docs-r46a.py:270 都改准。README:48-54 的表和 LOG:3226 对这五条的转述和 review46-5.md 的原话一致；额外的那一处（mk38.py 数全树）在 README:56、LOG:3226、H-307 里说法一致，并且我复现了（见 E）。

**G. 范围和敏感内容。** `git diff --name-only 52ac7fd5 c97ee0f5 -- scripts app` 是 0；42 个文件 = m39 下 30 个 + m38 下 5 个 + 七个非证据文件（五个文档、交接、阶段报告），没有别的证据目录。1358 行新增里我扫了：ghp_、github_pat_、gho_、ghs_、sk-、xox、AKIA、eyJ、hf_、AIza、Bearer、私钥开头、token=／api_key=／password= 这一类、带 @ ? # 的 :// 地址、UUID、邮箱、.dsh／.claude／.config／.local/share 下的会话路径，都是 0 命中；新增行里一个 URL 都没有。40 位的十六进制串 4 个（1 个树号、3 个提交号，都在 git 里查得到），其余是清单里的 sha256。/home/ 下只有 `/home/lingxufeng/bot` 三处（两份驱动的 `cd`，允许的）；/tmp/ 下都是 r3x-run、r4x-run、r47-run 这些工作目录。新增的 30 个文件都是 100644。作者的 scan-staged.py 只查四种形状（build-58.out 里 `命中 0 行`），我的比它宽。

**H. 四个文档守卫。** 克隆 c97ee0f5，Python 3.13.5、pytest 9.0.3，`HOME=/tmp/r47-review/home TMPDIR=/tmp/r47-review/tmp`，DSH_ 三个变量都空：

```
$ env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py
..........................................                               [100%]
42 passed in 2.73s
guards exit code: 0
```

## 四、没核什么

- 全量 pytest、model_check、验收清单、演示、20 单元：按要求没重跑。
- 主工作区有没有快进、暂存区里有没有别的会话的文件（README:17、:61，PLAN:120 的「10 个文件」，HANDOFF:22）：不碰主工作区，没核。
- 「还是 review-r47a 那一位（接着上一次的上下文）」（README:46）：树里只有这一句这么说，任务书只写「你上一次（review46-4）」，没核。
- 「build-58 第一遍停在 m38 重出那一步」（README:56、H-307 的「何时」）：/tmp/r47-run/build-58.out 是后来跑成的那一遍，第一遍的输出没有留，没核。
- gh 的 mergedAt、pr-merge.json 是不是 gh 的原样输出：只核了它和 merge.txt 一致、和提交时刻对得上，没有自己查 GitHub。
- PR #82 自己的合并前整遍（/tmp/r47-run/premerge82/）：不进这一页，没核。
- review46-5.md 里的结论本身：只核了行数、sha16 和 README、LOG 对它的转述，没有重做它做过的核对。
- 「要你拍板的 11 条等答复」「M1 出口的补审还没有答复」（RELEASE-NOTES:6、README:62）：只核了交接:21、PLAN:82、阶段报告:197 里确实有这两件，用户答没答没核。

## 五、我留下的东西

都在 /tmp/r47-review/ 下：这一份（review47-1.md）；脚本 a2-own-cmp.sh、b-misc.sh、c-brackets.sh、c-extra.sh、c-misc.sh、d-snap.sh、d-verify-asis.sh、d-verify-snap.sh、e-check.sh、e-check2.sh、e-mksums.sh、g-scan.sh、g-scan2.sh、h-guards.sh、probe-mk39-count.sh；输出 verify-asis/ 和 verify-asis.stdout（原样跑，FAIL）、verify/ 和 verify.stdout（换回提交当时的原件，PASS）、guards.out、b1.out、e/nine-old.sha、e/nine-new.sha、added-lines.txt；r47-run-snap/（提交当时的九份）；clone/ 和 clone-e/（都还原干净）。真目录 /tmp/r47-run、只读检出和各处原件都没动。
