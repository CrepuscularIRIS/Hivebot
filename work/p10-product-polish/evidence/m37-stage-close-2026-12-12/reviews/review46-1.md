通过；阻塞 0 条、不阻塞 9 条。

审查对象：PR #80 的第一个提交 `ba8a23b7`（`f86ad56a..ba8a23b7`，57 个文件），检出 `/tmp/bot-wt/r46-review`（审前、审后 `git status --short` 都是 0 行，HEAD 就是 `ba8a23b7`）。下文路径都相对这个检出；`M37` = `work/p10-product-polish/evidence/m37-stage-close-2026-12-12`，`GUARD` = `scripts/tests/evidence_readme_sources_test.py`，`E` = `work/p10-product-polish/evidence`。

**站得住的。** 「PR #79 合并之后在 `f86ad56a` 上回测通过」成立：合并记录和 git 一致；M37 里 30 份文件和 `/tmp/r44-run`、`/tmp/r45-run` 的原件逐字节相同（没有原件可比的只有 `merge.txt`，是对着 git 核的）；我在自己开的干净克隆里重跑 `old-gen-probe.sh`、`k086-regen.sh`、`verify-r43.sh`，输出和入库的相同，都是 PASS。守卫按它自己划的范围是准的：用它的 `gaps()` 自己算，`f86ad56a` 的树是 12 页 58 处（能补的六页 11 处），`ba8a23b7` 的树是 6 页 47 处，和 `KNOWN_GAPS` 逐项一样；表里多一项、少一项、把 m29 的 README 改回去都红。六个旧页新加的话，对着各自的 `mk*.py` 和 bwrap 实测都对。六个文档里抽的二十来组数，除了 B3、B4、B5、B6 点到的，回到 git 和证据页都对；四个文档守卫在检出里 42 passed。

不阻塞的九条。B1、B2、B3 建议在 PR #80 合并之前处理（都牵涉「K-086 修掉」这句话怎么说），其余随手改。

## B1（不阻塞）守卫的查法比它自己写的理由窄，更新说明因此说满了

- 文件和行号：`GUARD:13`、`:19`、`:30`、`:129`；`M37/README.md:29`；`docs-public/RELEASE-NOTES.md:4`；`docs/product/KNOWN-ISSUES.md:105`；`work/p10-product-polish/PLAN.md:123`。
- 现象：
  1. `GUARD:13` 写「别的脚本（build-*.sh 是当时的施工记录，accept-run.sh 是清单的驱动）不在内：README 不叫人重跑它们」。前半句属实（哪一页的「复现」都没有点到 `build-*.sh`）。后半句不属实：m23、m25 的「复现」一节第一条命令就是 `accept-run.sh`（`E/m23-post-merge-regression-2026-12-11/README.md:72`、`E/m25-post-merge-regression-2026-12-11/README.md:75`），m26 的「复现」一节（README:766 起）也点到。它里面写死 `ACCEPT_APPIMAGE=/tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage` 和同目录的 `squashfs-root`（m23 那一份 `patches/accept-run.sh:13–14`），这几页的 README 全文没有 `bot-demo-047`。GUARD:143 拿来当样板的 m35、m36 也有同一笔传递依赖：`E/m35-post-merge-77-2026-12-12/patches/post-merge-77.sh:45` 调的就是 `/tmp/r38-run/accept-run.sh`，m35 的「复现」让人跑这个驱动（README:189）。bot-demo-047 是二进制，不是运行目录的原件，性质和 K-086 说的不一样；但同样是照「复现」做的人会卡住、README 没写的树外目录。
  2. 「复现」的命令行点到、名字不在 `GUARD:30` 的正则里、脚本读了 README 没写的目录——不在 `KNOWN_GAPS` 表里的有三处：`/tmp/r37-run`（m26 的 `patches/rerun-3.sh` 到 `rerun-9.sh`，`rerun-3.sh:11` 是 `bash /tmp/r37-run/run-g.sh`；m26 那一行的 22 个目录里没有它）、`/tmp/bot-demo-047`（m22 的 `patches/rerun2.sh:12、:21`；m28 的 `patches/demo39.sh`；m23、m25、m26 的 `accept-run.sh`；m8 的 `scripts/eval-049.sh:21`）、`/tmp/dsbot-trial-049`（m8 的 `scripts/eval-049.sh:4`）。m22、m8 两页没有四类名字的脚本，守卫对它们整页是绿的，也不在表里。
  3. 所以 `RELEASE-NOTES.md:4`「照「复现」做的人不会再卡在没写的目录上」说满了：m23 到 m28 的 README 没补（表里记着），别的脚本读的目录守卫不管；`KNOWN-ISSUES.md:105`「缺的 47 处」只是四类名字的脚本读的那一部分。`GUARD:19`「新写的页不在这张表里，漏写就是红」同义，也只在四类名字里成立——B2 就是新页漏写、守卫照样绿的例子。
  4. 口径：`PLAN.md:123` 的 K-086 行写「必须写到，或者脚本对它有回退」，落成的守卫没有「或者」这一支（有回退的页也要写，`GUARD:11–12`、`M37/README.md:57` 写明了只查写没写到）。两边对一下。
  5. 两处现在没有实例、以后会漏的：`GUARD:129` 是子串判断，脚本读 `/tmp/r3`、README 只写了 `/tmp/r32-run` 也算写到（16 页里现在没有只靠前缀蒙过去的）；`GUARD:31` 的字符类不含 `{` 和 `$`，`f"/tmp/{x}/…"`、`Path("/tmp") / x` 这种写法看不见。
- 证据（`/tmp/r45-review/loophole_probe2.py`，在 `ba8a23b7` 的导出树上；判法是「复现一节里像命令的行点到这个脚本 + 脚本里有 `/tmp/…` + 这一节里没有这个目录」）：

```
PAGE m22-criteria-race-fix-2026-12-10   L118 patches/rerun2.sh    reads=['bot-demo-047']  UNDISCLOSED=['bot-demo-047']
PAGE m23-post-merge-regression-2026-12-11 L72 patches/accept-run.sh reads=['bot-demo-047'] UNDISCLOSED=['bot-demo-047']
PAGE m25-post-merge-regression-2026-12-11 L75 patches/accept-run.sh reads=['bot-demo-047'] UNDISCLOSED=['bot-demo-047']
PAGE m26-clone-source-2026-12-11        L12  patches/rerun-3.sh    reads=['bot-r38k-accept','bot-r38k-soak','r37-run','r38-run'] UNDISCLOSED=[…,'r37-run',…]
PAGE m28-post-merge-71-2026-12-12       L143 patches/demo39.sh     reads=['bot-demo-047']  UNDISCLOSED=['bot-demo-047']
PAGE m8-upstream-049-2026-12-09         L51  scripts/eval-049.sh    reads=['bot-demo-047','bot-demo-049','dsbot-trial-049'] UNDISCLOSED=['bot-demo-047','dsbot-trial-049']
$ grep -c bot-demo-047 <m22、m23、m25、m26、m28、m35、m36 的 README.md>   → 每一份都是 0
```

- 建议：二选一，最好在合并前定。(a) 把范围放宽到「复现一节命令行里点到的脚本 + `patches/` 下所有脚本」，m23 到 m28 多出来的目录照旧进 `KNOWN_GAPS`；(b) 范围不动，把 `GUARD:13`、`:19`、`M37/README.md:29`、`RELEASE-NOTES.md:4`、`KNOWN-ISSUES.md:105` 的说法改准（只管这四类名字；m23 到 m28 的 README 仍然缺），记一条新的 K 项（`accept-run.sh` 写死 `/tmp/bot-demo-047`；`rerun-*.sh`、`rerun2.sh`、`eval-049.sh` 读的目录没人管）。`GUARD:129` 加一个边界判断顺手就能做。

## B2（不阻塞）M37 的「复现」自己就漏了三个目录

- 文件和行号：`M37/README.md:98`；`M37/patches/k086-regen.sh:4`；`M37/patches/verify-r43.sh:4`。
- 现象：三处都写「k086-regen.sh 要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在——五个重出的页的原件在那下面」。那三个目录是五个 `mk*.py` 原件的所在（`patch-mk-old.py` 的 JOBS），属实。但 `k086-regen.sh` 是带着这五个脚本只比对重出，它们还要读 `/tmp/r39-review3`（`E/m29-post-merge-72-2026-12-12/patches/mk29.py:25`，`review-4.md`）、`/tmp/r38-run`（`E/m30-clone-failure-2026-12-12/patches/mk30.py:23`，`accept-run.sh`）、`/tmp/r41-run`（`E/m32-post-merge-75-2026-12-12/patches/mk32.py:15`，`postmerge75/`）。这三个目录 M37 的「复现」一个都没写，而 m29、m30、m32 三页这一笔刚刚各自补上。守卫对 M37 是绿的：`k086-regen.sh` 不在四类名字里，`mk37.py` 自己不读这三个目录。这是 K-086 说的那一种错，在落成 K-086 的这一页上又出了一次（第三次：m35、m36、m37）。
- 证据（bwrap 把目录挡成空的再跑；根文件系统只读，只把 /tmp 留成可写；在 /tmp/r45-review/clone 里）：

```
$ bash M37/patches/k086-regen.sh <克隆>              → REGEN RESULT: PASS（输出和入库的 tdd/regen.out 逐字节相同）
$ bwrap … --tmpfs /tmp/r39-review3 … k086-regen.sh <克隆>
mk29.py 只比对：AssertionError: ('要收的文件不在', '/tmp/r39-review3/review-4.md')
$ bwrap … --tmpfs /tmp/r41-run …
mk32.py 只比对：FileNotFoundError: [Errno 2] No such file or directory: '/tmp/r41-run/postmerge75/pytest.txt'
$ bwrap … --tmpfs /tmp/r38-run …
mk30.py 只比对：这一页写了（99 行，73 个文件）       → REGEN RESULT: FAIL（为什么不是报错，见 B9 第 3 条）
```

- 建议：两处头注释和 README 第 98 行补上三个目录；按 B1 的 (a) 放宽之后这一条自然被拦。

## B3（不阻塞）「第一遍误报 4 页」不对，五处都写成了四页

- 文件和行号：`M37/README.md:31`（「报出 13 页。其中 4 页是误报」）；`GUARD:21–22`（docstring）、`GUARD:92–94`（`headings()` 的注释，「四页好好的被报成缺目录」）；`docs/product/AI-HALLUCINATION-LOG.md:314`（H-286：「m29、m30、m31、m33 四页被报成缺目录（第一遍报出 13 页，4 页是误报）」）；`work/LOG.md:3200`（「m29、m30、m31、m33 四页被误报」）；提交说明 `M37/patches/msg-r45a.txt`（「误报四页」）。生成的地方是 `M37/patches/docs-r45a.py:201`。
- 现象：入库的 `M37/tdd/red-first-version.out` 自己列的 13 页是 m20、m23 到 m34；最终版在 `f86ad56a` 上报的 12 页是 m20、m23 到 m30、m32 到 m34——两份只差 m31 一页。整页误报的只有 m31。13 − 4 = 9，也和同一句后头的「一共 12 页」对不上。m33 根本没有被多报（两版报的都只有 `bot-wt`）；被多报而没点到的是 m26、m27、m28。
- 证据（`/tmp/r45-review/first_version_probe.py`：把第一版的查法复原——`headings()` 不跳围栏——在 `f86ad56a` 的导出树上逐页跑；各页报出的目录和入库的 `red-first-version.out` 逐项相同）：

```
v1 pages: 13 [m20 m23 m24 m25 m26 m27 m28 m29 m30 m31 m32 m33 m34]   v2 pages: 12   （v1 共 73 处 = 58 + 15）
  m26 多报 4 处：accept-out、mut-out.txt、soak-out、soak-trial
  m27 多报 1 处：r38-run
  m28 多报 2 处：r38-run、r39-k079
  m29 多报 1 处：r39-run
  m30 多报 3 处：m30-mut、m30-verify、r39-run
  m31 多报 4 处：m30-verify、m31-verify、r39-run、r41-run（整页）
pages flagged only by v1: ['m31']
```

- 建议：五处改成「第一遍报出 13 页 73 处；整页误报的只有 m31，m26、m27、m28、m29、m30 另多报了 11 处；m33 没有多报」。提交说明不回改，在 LOG 里带一句。

## B4（不阻塞）work/LOG.md 第 45 轮的「Xvfb 0」没有出处

- 文件和行号：`work/LOG.md:3196`（「检出干净、Xvfb 0」）；`M37/patches/docs-r45a.py:184`（这一句是写死在脚本里的，不是从哪个文件读的）。
- 现象：这一遍的回测驱动不数 Xvfb。M37 全目录只有 `docs-r45a.py` 里出现「Xvfb」，就是这一句；`patches/post-merge-79.sh`、`driver.out`，以及原件 `/tmp/r44-run/postmerge79.out` 和 `/tmp/r44-run/postmerge79/` 里都没有。第 44 轮的驱动（m36 的 `post-merge-78.sh`）也不数，那一轮的 LOG 没有写这一句。
- 证据：`grep -rn Xvfb M37` 只命中 `patches/docs-r45a.py`；`grep -rn Xvfb /tmp/r44-run/postmerge79 /tmp/r44-run/postmerge79.out` 是空。
- 建议：删掉「Xvfb 0」，或者把数 Xvfb 的那一行加进驱动、重跑之后留证据。

## B5（不阻塞）「483 条全过」先于入库的证据

- 文件和行号：`docs/product/ACCEPTANCE.md:105`（行首「483 条全过（最后一次整遍全过的是 `f86ad56a`，见下…」）；`work/LOG.md:3198`（「文档脚本改掉这一行之后才全过」）。
- 现象：这一笔的树里没有 483 条整遍全过的读数。有的是 `f86ad56a` 上的 478 passed（`M37/pytest.txt`）和第一遍的 `1 failed, 482 passed`（`M37/pytest-first.out`）；`M37/README.md:58` 自己写了「全量 pytest 的整遍通过读数在提交之后才有」。f86ad56a 那一次是 478 条，撑不起行首的「483 条全过」。提交说明末尾也写了读数「在合并前后的两遍里（m37 之后的那几笔）」。
- 证据：提交 `ba8a23b7` 的时刻是 18:48:12。全过的那一份是提交之后才有的：`/tmp/r45-run/premerge80.out`（18:53:29 收）里是「全量：483 passed, 11 subtests passed in 217.19s (0:03:37) pytest rc=0」。这一份没有进树，也没有哪份文档点到它。收集到的条数是 483，我自己核了（`pytest --collect-only -q`：483 tests collected）。
- 建议：下一笔把合并前预跑的那一份补进 ACCEPTANCE 那一串和 LOG；或者这一笔里把行首写成「收集到 483 条」。

## B6（不阻塞）「m1 到 m36 的清单｜13 个目录」把 M36 里补的那半句丢了

- 文件和行号：`M37/README.md:22`；`docs-public/RELEASE-NOTES.md:5`；`work/LOG.md:3196`。
- 现象：review45-1 的 N5 指过同一个说法，m36 照建议在 `E/m36-post-merge-78-2026-12-12/README.md:27` 补了「名单沿用上一页；其余 35 个带清单的目录由 `scripts/tests/evidence_checksums_test.py` 的 `test_every_manifest_verifies_inside_its_own_directory` 管」。新页这一行没有带过来。
- 证据：树里带 `SHA256SUMS` 的证据目录是 48 个，`M37/sums.txt` 只有 13 个（m1-clean-install、m2-ui-footprint、m26 到 m36）。我在 `ba8a23b7` 上 48 个都跑了 `sha256sum -c --quiet`：`ok=48 bad=0`。清单没有不准的，只是说法比实际查的窄。
- 建议：照 m36 的写法补那半句（现在是其余 35 个）。

## B7（不阻塞）K-054 的状态过时了

- 文件和行号：`docs/product/KNOWN-ISSUES.md:24`；`work/p10-product-polish/PLAN.md:165`。同一件事的另一半在 `KNOWN-ISSUES.md:52` 和 `PLAN.md:112` 的 K-081 行。
- 现象：两处都还写「fresh-boot 自己收尾前等 worker 空闲这件事没做」「[ ] K-054：`fresh-boot.sh` 收尾前等 worker 空闲」。第 38 轮 `c246752e` 起，`scripts/fresh-boot.sh:259–271` 的 A4.1 在停引擎之前等 worker 接的第一件委派（W1）做完，最多 120 秒（`scripts/fresh_boot_evidence.py:498–508` 的 `--work-status`）；那里的注释写的就是 K-054 的那一句「以前标记文件一出现就停，worker 的那一轮被切断」。K-081 行自己也写着「现在停引擎之前等第一件委派做完」。
- 说明：A4.1 等的是「W1 做完」，不等于「worker 空闲」，K-054 可以仍然不勾；但状态栏要写上这一笔，别让两张表里同一件事的两行互相矛盾。
- 建议：K-054 的状态补一句「第 38 轮起停引擎前等 W1 做完（`c246752e`）；整个 home 安静仍靠 `settle-home.sh`」。

## B8（不阻塞）版本行的提交号停在 30 多个 PR 之前

- 文件和行号：`docs/product/ACCEPTANCE.md:5`（「提交 **b9d13f2a**（本表建立时…）」）；`docs/product/SPEC.md:6`、`docs/product/DEMO-SCRIPT.md:6`、`docs/product/AI-HALLUCINATION-LOG.md:5`（「仓库 main（提交号记在／见 ACCEPTANCE.md 表头）」）。
- 现象：三个版本号（DS-Bot 0.4.7、内嵌 DSH 0.2.2-rc.5、插件 0.1.0）在根 README、验收表、更新说明、演示脚本、SPEC、KNOWN-ISSUES、PLAN 里写的都一样，0.1.0 和 `app/superagent/package.json` 对得上；0.4.8、0.4.9 只作为「上游发了、没跟」出现，不矛盾。来源标注也一致（根 README 第 3、18 行，SPEC §2 的表，DEMO-SCRIPT 每一步后面的 [DS-Bot]／[Hivebot]，KNOWN-ISSUES 的「怎么读」）。差的只有提交号：表头的 `b9d13f2a` 是 PR #28 的合并提交（2026-12-09 12:18，建表的时候）。从它到现在，`scripts/demo/demo-run.sh` 改过 9 个提交，`scripts/dsbot-provision/`、`health-check.sh`、`model-check.sh` 共 9 个文件 +674/−41（`auto-update.sh`、`manifest-restore.mjs` 是后来才有的）。照 DEMO-SCRIPT、SPEC 的版本行去找「安装器与脚本」是哪个提交，找到的那一个上安装器还没有版本记录还原，也没有关自动更新的命令。
- 建议：阶段收尾时把 ACCEPTANCE 表头的提交号换成这一阶段的最后一个合并提交（三份文档都指它），或者三处改成「见 work/LOG.md 最晚一轮」。

## B9（不阻塞）小处

1. `M37/README.md:41–42` 的表里 `mk25.py` 出现两行、报错一模一样，看着像抄重了。其实是 `m24/patches/mk25.py` 和 `m25/patches/mk25.py` 两份不同的脚本（sha256 不同；`M37/patches/old-gen-probe.sh:9–10` 各跑一次，`:15` 只打印文件名）。表里带上页目录就好。
2. `work/p10-product-polish/PLAN.md` 第 6 节有两行没跟上。`:120`「主工作区快进到 `f095e31f`」——主线已经是 `f86ad56a`（主工作区现在在 `1f3f874c`，RELEASE-NOTES 的「主工作区还没有快过」属实）。`:166` K-055 还写「剩下的 22 行（20 个文件）」，KNOWN-ISSUES:25 按同一数法已经写到「61 行、59 个文件」；我今天按同样的范围数是 64 行、61 个文件（连 patches/ 一起）。
3. 不是这一笔引入的，但和 K-086 的前提有关：`E/m30-clone-failure-2026-12-12/patches/mk30.py:206–211` 只比对而不一致的时候打印「这一页写了」，退出码是 0。把 `/tmp/r38-run` 挡掉，它不报缺文件（来源清单里还在的才收，`:150` 和 `:189` 的 `os.path.isfile`），只是 README 的 patches 表少一行，照样 rc=0。m32、m33、m34 的 `mk*.py` 末尾同形（`mk32.py:393–398`、`mk33.py:247–252`、`mk34.py:328–333`），只是它们缺原件时先抛异常。入库的核对（m30 的 `verify-r40.sh:35`、这一笔的 `k086-regen.sh`）都认「这一页和重出来的一样」那一句话，拦得住；单独照 README 跑 `mk30.py`、看退出码的人会被骗。K-086 说的是「干净检出里一跑就失败」，m30 这一份不会。建议改成 `mk29.py` 那样：不带 --write 而不一致就 `sys.exit(1)`。

## 核过的 / 没核的

**亲手跑命令核的**

- 只读检出 /tmp/bot-wt/r46-review 里：四个文档守卫（`evidence_readme_sources_test.py`、`product_docs_tables_test.py`、`evidence_checksums_test.py`、`newcomer_docs_test.py`）：42 passed in 2.55s，跑前跑后 `git status --short` 都是 0 行。git 只用了只读命令：`log`、`rev-parse`（`f86ad56a` 的父提交、树哈希）、`diff --name-only/--stat`（40 个文件的构成、六个旧页每页动了哪三个文件）、`grep`、`ls-files`（`mksums.py` 不在树里）、`archive`（把 `ba8a23b7` 和 `f86ad56a` 的 scripts、docs、docs-public、证据目录导出到 /tmp/r45-review/t-ba8a、t-f86，用 `gaps()` 算两棵树）。主工作区只用 `git rev-parse` 读了一次 HEAD（1f3f874c），没有进别的目录。
- `cmp` 三十组全是 SAME：M37 的 `pytest.txt`、`model-check.txt`、`doc-guards.txt`、`verify.txt`、`sums.txt`、`verify/verify.out` 对 `/tmp/r44-run/postmerge79/` 的同名文件；`driver.out` 对 `/tmp/r44-run/postmerge79.out`；`pr-merge.json`、`pr-merge.txt` 对 `/tmp/r44-run/` 的原件；`patches/post-merge-79.sh` 对 `/tmp/r44-run/post-merge-79.sh`；`tdd/` 下改过名的六份（green、mutate、old-gen-probe、red-first-version、red-on-f86ad56a、pytest-first）对 `/tmp/r45-run` 和 `/tmp/r45-run/tdd` 的原件，同名的五份对 `tdd/` 的原件；`patches/` 下九份对 `/tmp/r45-run` 的原件。M37 的 `SHA256SUMS` 在检出里 rc=0。
- 在自己开的共享克隆 /tmp/r45-review/clone（`git clone --shared`，游离在 `ba8a23b7`，不写源仓库）里：
  - `old-gen-probe.sh`：rc=0，输出和入库的 `tdd/old-gen-probe.out` 逐字节相同（10 个脚本都是 rc=1；用了 0 秒，README 写「约半分钟」）。
  - `k086-regen.sh`：REGEN RESULT: PASS，输出和 `tdd/regen.out` 相同。
  - `verify-r43.sh`：rc=0，VERIFY RESULT: PASS，verify.out 和 `/tmp/r45-run/verify-precommit.out` 的行逐条相同（文档严跑、干跑的那两行和入库的期望一样，六个文档逐字节相同，m37 重出一样 109 行 33 个文件）。
  - 守卫的变异：表里 m23 多一项 → 红（`test_known_gaps_match_the_tree_exactly`）；少一项 → 红；删掉 m29 的 README 新加的那一行 → 红（报的是 m29）；还原 → 5 passed。作者入库的两个变异我没有重跑。
  - bwrap 挡目录六组：B2 的四组；m32 挡 `/tmp/r38-run`、`/tmp/r42-review` 之后还是「这一页和重出来的一样（186 行，66 个文件）」（m32 README 新加的「这一页不读它们」属实）；m34 挡 `/tmp/r39-run/keep` 之后 `FileNotFoundError: …/keep/review43-2.md`（m34 README 新加的话属实）。
  - 48 个证据目录的清单 `sha256sum -c --quiet`：ok=48 bad=0。`pytest --collect-only -q`：483 条。五个单测文件（clone_source、engine_pids、verdict_library、profile_manifest_restore、xvfb_reap）：96 passed, 24 skipped, 34.80 秒。克隆做完 `git status --short` 是 0 行。
- 回到 git 核的数：mergedAt 23:00:31Z（当地 18:00:31）、合并提交的父母和树、PR #79 的三个提交、40 = 32 + 2 + 6、scripts/ 和 app/ 的改动是空、13 个目录的名单、全量 478 条 11 个子测试 218.16 秒、18:00:49 起跑 18:04:33 收、model_check 15/0、守卫 37 条 2.30 秒、m36 重出 129 行 32 个文件、第一遍 13 页、最终 12 页 58 处、能补的 11 处、补不了的 47 处、第一遍全量 1 failed 482 passed、每页只动三个文件、PLAN 第 6 轮抽到的提交短号都存在且题目对得上（K-075、K-078、K-080 到 K-085、K-058 到 K-060、第 42、43、44 轮，共二十来个短号）、幻觉日志 288 行且五个分类的数（66、27、92、95、8）和表头相同。
- 文档集：AC 表抽了 AC-1、AC-2、AC-6、AC-7、AC-8，各回到证据页（m5 的 `demo-run-final.txt` 三遍 146.7／137.5／131.7 秒、m28 的两遍 PASS × 3、m1-win-package 的 pass=81、m1-version-gate 的 pass=101、m6 的 4990d772 FAIL rc=1 和 3f8b263c「R3b 多出 9 项」、m1-chief-native 的 A6／A7 和 a6e2ed46 必红、m19 的 10 分 43 秒／14 分 20 秒／约 17 分 42 秒），都对。KNOWN-ISSUES 第三节抽了七条，代码在现在的树上、对应的单测过了：K-041（`uninstall.sh:128` 调 `manifest-restore.mjs`）、K-058（`scripts/lib/xvfb.sh` 和调用方）、K-059（`accept.sh:54` 按字符截）、K-075（`accept.sh:46`、`clone-source.sh`）、K-078（`engine_pids <home>`、`soak-20.sh:54、:61`）、K-084（`product_docs_tables_test.py:161–190`）、K-085（`clone_stderr_safe`）。第一节看了 K-013、K-014、K-019、K-043、K-046、K-047、K-048、K-054、K-055、K-061、K-062 十一行，状态和代码对的只有 K-054 对不上（B7）；K-046 的「还剩六份和 fresh-boot.sh」我数了，`verdict.sh` 的调用方确实只有那几份。版本号和来源标注见 B8。
- 代码抽查五处（只读代码，两处跑了样例）：`scripts/lib/clone-source.sh`（9cb10cef）——`clone_kind` 十种地址、`clone_stderr_safe` 八种输入都照注释走，调用处 demo-run.sh:113 的那一条链在四种情形下各走对各的支；`auto-update.sh` 和 `lib/dsbot_update.sh`（91aed46a、cd382090）——在临时 home 上跑了七种情形（status、off、on、保留 channel、channel 不是 stable/alpha 时拒绝、有别的键时拒绝、用法不对），退出码和注释一致；`fresh-boot.sh` 的 A4.1（c246752e）——只读了；`gui-footprint-check.sh` 的 `goto_team`（ae0bedae）——只读了；`engine-pids.sh` 和 `accept.sh` 的 clone 来源（3daccf77）——只读了。没有发现问题。

**没核的**

- 没有重跑：`post-merge-79.sh`（会盖掉 `/tmp/r44-run/postmerge79/` 的原件、在主仓库开游离检出）、全量 pytest、model_check、入库的验收清单、演示 3 遍、20 单元。全量只核了 `--collect-only` 的条数和提交之后那一份预跑的输出文件。
- `gh pr view` 没有重查，只对了入库的 `pr-merge.json` 和 git 里的合并提交。
- H-287（JS 模板里写 PIPESTATUS）那一次白跑本身没有留下文件，只核了 LOG 里有这一段、提交说明里有这一条。
- 内嵌 DSH 0.2.2-rc.5 和 AppImage 的 sha256 没有对着 AppImage 核，只核了各处写的相同、和 PLAN §0 一致。
- AC 表的 AC-3、AC-4、AC-5、AC-9、AC-10 只看了指向的目录和脚本在不在，没有回到证据页核结论。
- m20、m33 两页新加的话只对着脚本读了（m20 的 `mk-mutate.py` 5 行、m33 的 `mk33.py:53、:156–159`），没有做挡目录的实验。
- m23 到 m28「原件已经清掉」只信了 `old-gen-probe.sh` 报的那一个路径（各脚本停在第一个缺的文件上），没有逐个列全它们还要读什么。
