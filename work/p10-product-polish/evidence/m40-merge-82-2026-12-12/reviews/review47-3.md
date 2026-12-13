通过；阻塞 0 条、不阻塞 2 条

审查对象：PR #82 的第三个提交 `7bdfd468`（父提交 `dd32784e`），只读检出 `/tmp/bot-wt/r48-review`。审前、审后 `git status --porcelain` 都是 0 行，HEAD 都是 `7bdfd468`。会写文件的操作都在 `/tmp/r47-review/` 下（新开了一份克隆 `clone3`）。只看这一笔增量（12 个文件，+349、−39）；路径和行号的说法同前两份。

**先说结论。** 上一份四条都处置了，处置写得也对；重放链原样跑是 `VERIFY RESULT: PASS`，四个文档守卫 42 passed。这一笔没有带进新错，只剩两处无伤大雅的小处：一处是「复现」里 /tmp/r47-run 那一条还写「两份审查结论」（现在是三份），一处是 /tmp/r46-run 把 m38 也写成少不了的（其实 m38 的只比对不要它）。都不挡合并。

核对期间 /tmp/r47-run 的 18 份原件没动：23:17:29 逐份比过都和树里相同，跑核对脚本前后 18 份的合计哈希相同（411afa9c675e1bfd）。

## 一、阻塞（0 条）

无。

## 二、不阻塞（2 条）

### 1. 「复现」里 /tmp/r47-run 那一条还写「两份审查结论」，现在是三份

- 在哪：[m39/README.md:143](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L143>)；生成它的是 [m39/patches/mk39.py:297](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py#L297>)。
- 是什么：`reviews/` 下现在是 review46-5、review47-1、review47-2 三份结论加三份任务书（mk39.py 的 OWN 里六份），这一条是上一笔写的，这一笔没跟着改。
- 证据：

```
$ ls work/p10-product-polish/evidence/m39-merge-81-2026-12-12/reviews/
review46-5.md  review46-5-prompt.md  review47-1.md  review47-1-prompt.md  review47-2.md  review47-2-prompt.md
README.md:143  - `/tmp/r47-run`：这一笔自己的脚本、说明和两份审查结论的原件（可省：不在就只用树里的）。
```

- 建议：改成「三份审查结论和任务书」，或者不写数（verify-r47.sh:6 就没写）。

### 2. /tmp/r46-run 把 m38 也写成少不了的（写多了，无害）

- 在哪：[m39/README.md:140](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L140>)（「m38 重出也要它」）、[m39/patches/verify-r47.sh:5](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh#L5>)（「m38、m39 重出要 /tmp/r46-run 和 /tmp/r45-run 在」）。
- 是什么：把 /tmp/r46-run 换成空目录，mk38.py 的只比对照样过——m38 自己的原件在那里，不在时用树里的（mk38.py:14 的 `W`）；只比对少不了它的只有 mk39.py。
- 证据：下面第三节里的换空目录表，「mk38.py 换掉 /tmp/r46-run -> rc=0」。
- 建议：可以不动；要动就把 m38 从这半句拿掉。

## 三、核过什么

**1. 上一份四条的处置。**

- ① [work/LOG.md:3228](</tmp/bot-wt/r48-review/work/LOG.md#L3228>) 和 [m39/README.md:59](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L59>) 都写「在 c97ee0f5 上」：

```
work/LOG.md:3228:**第一个提交的只读审查（review47-1，在 c97ee0f5 上，新请的一位）。** …
README.md:59:### 4b. 这一笔自己的两次审查：第一个提交的只读审查（review47-1，在 `c97ee0f5` 上，新请的一位）和第二个提交的确认（review47-2）
```

  [mk39.py:17](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/mk39.py#L17>) 定义 `C82 = "c97ee0f5"`，:137-141 的断言改成 `C82` 出现在 review47-1 的结论和任务书里（review47-2 那两份还要求出现 dd32784e），:204 的标题、:219 都用 C82；[docs-r47a.py:185](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/docs-r47a.py#L185>) 的 Q4 直接写 c97ee0f5，:172 任务书的断言改成 `"c97ee0f5" in …`。两份脚本里剩下的 `C1` 都是说 PR #81 的第一个提交（merge.txt、PR 正文第 17 行、LOG 的合并和回测两段、ACCEPTANCE 那一行），没有再拿它指 review47-1。
- ② RELEASE-NOTES.md：「README 仍缺」0 处，「（原件清掉了）（原件清掉了）」0 处；:6、:13、:20 都是「m23 到 m28 六页的「复现」补不了（原件清掉了）」。docs-r47a.py 改成先替换带括号的旧句（OLD1），:267 断言没有重复括号、没有旧说法。
- ③ [README.md:141](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L141>) 加了 `/tmp/r44-run`（m37 重出要它，没有回退），:142 的 /tmp/r45-run 写成 m37、m38、m39 重出都要；verify-r47.sh:5 改成「m37 重出要 /tmp/r44-run 和 /tmp/r45-run 在——……没有回退；m38、m39 重出要 /tmp/r46-run 和 /tmp/r45-run 在——……」。逐个换成空目录（clone3，私有挂载命名空间，只跑只比对）：

```
              换掉 (不换)   换掉 /tmp/r44-run   换掉 /tmp/r45-run   换掉 /tmp/r46-run   换掉 /tmp/r47-run
mk37.py       rc=0          rc=1                rc=1                rc=0                rc=0
mk38.py       rc=0          rc=0                rc=1                rc=0                rc=0
mk39.py       rc=0          rc=0                rc=1                rc=1                rc=0
k086-regen.sh 换掉 /tmp/r38-run、/tmp/r39-run、/tmp/r39-review3、/tmp/r41-run、/tmp/r42-run、/tmp/r43-run 各是 rc=1；换掉 r44、r45、r46 是 rc=0
```

  /tmp/r44-run 只有 m37 要，/tmp/r47-run 可省，/tmp/r45-run 三个都要：现在写的和脚本真正读的一致，只有第 2 条那处写多了。
- ④ [README.md:61](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L61>) 现在是「m38 的文档脚本 docs-r46a.py 改前、改后各重放一遍，九个文件逐字节相同（mk38.py 只跑了只比对；另外两份是驱动，没有重放）」，LOG:3228 是不带括号的同一句；文件表里 build-59.sh 那一格（:128）补了「多一步 patch-drv81.py」。

**2. 新加的内容。**

- README 4b 节：[README.md:76](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L76>) 那一段（任务书 28 行、结论 154 行、sha16 `011f5b0849142b42`、通过、阻塞 0 条不阻塞 4 条）和我那份一致；「它核过」那几句（原样跑 PASS、十四份相同、m40 和 m41 探针、两份驱动非注释行相同、313 行、0 命中、42 passed）都是我做过的。[README.md:78-83](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L78-L83>) 的四行表对着我上一份的四条，转述一致，处置栏和 H-314（第 1 条）、H-315（第 2、3、4 条）对得上。:85 说 build-60.sh「照 build-59.sh 改的，只换了前提里要求的提交」——我比了两份：差别只有头注释、:19 的注释、:21 要求的提交、:22 临时文件名、:33-34 的注释。[README.md:8](</tmp/bot-wt/r48-review/work/p10-product-polish/evidence/m39-merge-81-2026-12-12/README.md#L8>)（「一句话结论」第 4 点）两个结论的行数和 sha16 都对。
- 幻觉日志：H-01 到 H-315 连续 315 行；分类 事实记错 80、结论下早了 27、判据写错 93、工具误用 107、误操作 8，和表里五行相同（合计 315）；H-314（:342）、H-315（:343）都是 8 格、没有空格；全表没有格数不是 8 的行；「在哪」引到自己编号的只有 H-27。版本行的枚举是「……只读审查 review47-1 之后五条，确认 review47-2 之后两条；」，时段是「晚上」。
- 括号：这一笔在三个文档和 README 里新增的 28 行逐行成对，没有重了的括号；README 155 行逐行成对，六张表各行格数一致。

**3. 入库的审查结论和「自己的」文件。** `reviews/review47-2.md` 和我写的 /tmp/r47-review/review47-2.md 逐字节相同（154 行，sha16 `011f5b0849142b42`）；`reviews/review47-2-prompt.md` 和 /tmp/r47-run 的任务书逐字节相同（28 行）。mk39.py 的 OWN 现在是 18 份（patches 12、reviews 6），23:17:29 逐份和 /tmp/r47-run 的原件比都是 SAME。提交说明和 `patches/msg-r47c.txt` 逐行相同。

**4. 重放链（clone3，7bdfd468，原样跑，没换原件，23:17:52–23:18:02）。**

```
$ bash work/p10-product-polish/evidence/m39-merge-81-2026-12-12/patches/verify-r47.sh . /tmp/r47-review/verify3
docs-r47a --strict-first：rc=0；已写 7 个文件；已改 17、新加 4、已有 0
docs-r47a 再干跑：rc=0；干跑 7 个文件；已改 0、新加 0、已有 21
六个文档、阶段报告、交接、T28b 的回执和提交里的逐字节相同
m37 重出（第一次，只比对）：rc=0；这一页和重出来的一样（188 行，71 个文件）
m38 重出（第一次，只比对）：rc=0；这一页和重出来的一样（108 行，33 个文件）
m39 重出（第一次，只比对）：rc=0；这一页和重出来的一样（155 行，39 个文件）
K-086 的守卫：rc=0；5 passed in 0.27s
五个重出的页、六个清单、m31 的方法：rc=0；REGEN RESULT: PASS
带清单的证据目录：50 个，不过的 0 个
检出还原干净
VERIFY RESULT: PASS
verify-r47.sh exit code: 0
```

（中间 docs-r45b、docs-r45c、docs-r46a 四行和第二次的三个重出行也都 rc=0，全文在 /tmp/r47-review/verify3.stdout。）/tmp/r47-run/build-60.out（23:15:05）末尾也是 `VERIFY RESULT: PASS`、`12 files changed, 349 insertions(+), 39 deletions(-)`、`BUILD RESULT: PASS`。

**5. 范围和敏感内容。** `git diff --name-only 52ac7fd5 7bdfd468 -- scripts app` 是 0；这一笔的 12 个文件 = m39 下 9 个 + RELEASE-NOTES、AI-HALLUCINATION-LOG、work/LOG.md 三个；三个提交合起来 52 个文件 = m39 下 40 个 + m38 下 5 个 + 七个非证据文件（五个文档、交接、阶段报告），没有别的证据目录。m39 现在 40 个文件，清单 39 条，`sha256sum -c` rc=0。这一笔的 349 行新增我扫了：ghp_、github_pat_、gho_、ghs_、sk-、xox、AKIA、eyJ、hf_、AIza、Bearer、私钥开头、token=／api_key=／password= 这一类、带 @ ? # 的 :// 地址、UUID、邮箱、会话和配置目录，都是 0 命中；/home/ 下只有 /home/lingxufeng 和 /home/lingxufeng/bot（驱动里的，允许的）。新增的 4 个文件都是 100644。

**6. 四个文档守卫（clone3，Python 3.13.5、pytest 9.0.3，隔离的 HOME 和 TMPDIR）。**

```
$ env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py
..........................................                               [100%]
42 passed in 2.86s
guards exit code: 0
```

## 四、没核什么

- 全量 pytest、model_check、验收清单、演示、20 单元：没重跑；这一笔自己的合并前整遍（/tmp/r47-run/premerge82c.out，23:15:27）不在任务书里，没看。
- 「第二个提交推上去之后请同一位确认」（README:76）：dd32784e 是不是在请 review47-2 之前推上去的，没核（不查 GitHub）。
- H-314、H-315 的「为什么错」「怎么发现」是作者的自述（H-315 里说「它把各个目录逐个换成空目录跑了一遍」是真的，见上表）。
- 「build-58 第一遍停在这一步」等以前的自述，同前两份。
- 主工作区有没有快进、gh 的输出、用户答没答那 11 条：同前两份，没核。

## 五、我留下的东西

/tmp/r47-review/ 下：这一份（review47-3.md）；脚本 r3-checks.sh、r3-verify.sh、r3-rest.sh；输出 verify3/ 和 verify3.stdout、guards3.out、added3.txt、added3-all.txt、mask3.out；clone3/（干净）。前两份的 clone、clone-e、clone2、r47-run-snap 没再用。真目录 /tmp/r47-run、/tmp/r46-run、只读检出都没动。
