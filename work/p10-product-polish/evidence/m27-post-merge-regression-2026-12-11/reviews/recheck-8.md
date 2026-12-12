# recheck-8 — 日志 PR #71 (p10-r38-log) 第八次复核笔记（review-r38b 起头，review-r38c 审完）

状态：已审完。**不通过**——必改 1 条，不阻塞 3 条，现在不能合并。两条旧意见都改到位了（PR 正文的文件数、m27 README「## 截图」换行），但 1fc01747 **没有带上它提交说明里写的六处文档改动**：m26 README「没做的」那一句、work/LOG.md 末尾三段、幻觉日志 H-213（共 213 条）、RELEASE-NOTES、ACCEPTANCE、KNOWN-ISSUES 各一句——这六处和 af556adb 逐字节相同，任务书里让我核的「新写的几段」只有 m27 README 那一段真的在检出里。原因是 docs-r38n.py 的一处缩进，脚本只写了 1 个文件。详见文末「结论」。

- 对象：1fc01747（af556adb..1fc01747），第七次 2 条的处置
- 检出：/tmp/bot-wt/r38-review9（游离）；输出 /tmp/r38-review8-out
- 不跑：全量 pytest、清单整遍、20 单元
- 接手：review-r38c（上一位审到 21:14 会话结束，只写了这个开头）；21:17–21:35 审完。我的脚本和产物在 /tmp/r38-review2/tmp（chk8-*.py、gen8/、pr71-body-now.md）；HOME、TMPDIR 按任务书用 /tmp/r38-review2/home、/tmp/r38-review2/tmp；检出没有改（审完 `git status --short` 0 行，HEAD 还是 1fc01747），没有删。

## 过程记录

### 怎么核的（原样命令；都在检出上，只读）

```sh
git -C /tmp/bot-wt/r38-review9 diff --name-status af556adb..1fc01747        # 15 个文件，全在 work/p10-product-polish/evidence/ 下
git -C /tmp/bot-wt/r38-review9 diff --quiet af556adb..1fc01747 -- work/LOG.md docs/product/AI-HALLUCINATION-LOG.md docs-public/RELEASE-NOTES.md docs/product/ACCEPTANCE.md docs/product/KNOWN-ISSUES.md && echo IDENTICAL   # IDENTICAL
gh pr view 71 --repo CrepuscularIRIS/Hivebot --json body --jq .body
gh api 'repos/CrepuscularIRIS/Hivebot/compare/af556adb3c8ce061d7fd8dab81f2e3c6c2f5762c...1fc0174732684378a0737318d8c1fe1bc8a3a4b3'   # 远端也是 15 个文件，ahead_by 1
cd /tmp/bot-wt/r38-review9 && env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR HOME=/tmp/r38-review2/home TMPDIR=/tmp/r38-review2/tmp PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py
                                                                            # 34 passed in 2.10s，rc=0
(cd work/p10-product-polish/evidence/m26-clone-source-2026-12-11 && sha256sum -c --quiet SHA256SUMS); echo rc=$?    # rc=0，867 行
(cd work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11 && sha256sum -c --quiet SHA256SUMS); echo rc=$?    # rc=0，94 行
```

（守卫比任务书里的命令多了 `-p no:cacheprovider` 和 `PYTHONDONTWRITEBYTECODE=1`：只是不往检出里写 .pytest_cache 和 .pyc，收集和判定不变。）

### 核对记录

- **提交的范围**：af556adb..1fc01747 一共 15 个文件、+289 −11 行，全部在 work/p10-product-polish/evidence/ 下（m26 的 10 个、m27 的 5 个；新增 9 个、改动 6 个）。work/LOG.md、docs/product/AI-HALLUCINATION-LOG.md、docs-public/RELEASE-NOTES.md、docs/product/ACCEPTANCE.md、docs/product/KNOWN-ISSUES.md 这五个文件在两个提交上是同一个 blob（work/LOG.md 是 c0437be7，幻觉日志是 2953c8b6），远端 compare 接口返回的也是这 15 个。
- **第 1 条 (a) PR 正文**：和第七次复核时的快照（/tmp/r38-review7-out/pr71-body.md）逐段比，只有一处不同——「证据页 m27（70 个原始文件，作者看过 3 张截图）」现在是「证据页 m27（run/ 下 65 个文件，其中截图 24 张；作者看过 3 张）」。对着检出数：m27 的 run/ 下被跟踪的文件 65 个，其中 png 24 张（清单的 shots/ 13、干净安装走查 3、演示 8）、文本 41 个，都对。正文里没有「70 个原始文件」了，没有占位，没有表。正文还是只写了第一个提交（没有第七次复核，仍写「共 212 条」）——见必改那一条的第 2 点。
- **第 1 条 (b) m27 README「## 截图」**：m27 README:61 是计数句，:62 空行，:63、:64、:65 三条说明各一行，对的。来源也核了：m27 patches/mk27readme2.py:144–147 改成「计数句之后空一行，再按行写说明」，m27 patches/patch-mk27readme10.py 就是这一处补丁。我把改过的生成脚本复制一份到 /tmp/r38-review2/tmp/gen8（只把产物路径从 /tmp/r38-run 换走，别的没动）对着检出重跑：产物 93 行、没有占位；再加 docs-r38n.py 的 27-1、27-2 两处替换和现算，和入库的 m27 README 逐字节相同——这一页确实是生成脚本重出来的，没有手改。
- **第 2 条，m27 README:67–69「只读审查（合并后，审这个日志提交）」**：对着 /tmp/r38-review2/recheck-7.md 抽了 10 处，都对得上：
  1. 通过、必改 0 条、不阻塞 2 条、可以合并；在 af556adb 上、审日志提交（recheck-7.md:3、:5、:49）。「21:01–21:09」recheck-7.md 里没有写，对得上文件时间（/tmp/r38-review2/chk7.py 21:02:20 最早，recheck-7.md 21:08:29）。
  2. 逐个核过的数：14 步一致、repo、两步的 clone 用时和 RESULT 行里的短号、全量和 model_check、驱动的起止和 Xvfb 0→0（recheck-7.md:14–18）。
  3. 「产品没有变」和 24 个提交（recheck-7.md:19–20）。
  4. 三张截图它自己打开看了；另看的 02-first-screen-with-key.png 画面上没有 key（recheck-7.md:21–25）。
  5. m26 里第六次那两段、recheck-6.md 逐字节相同（recheck-7.md:28）。
  6. LOG 四段、PLAN 三处、KNOWN-ISSUES 83 行、幻觉日志 212 行和分类计数（recheck-7.md:29–33、:62）。
  7. H-212 三处错对着 5b536066 的版本看过（recheck-7.md:34–38）。
  8. 两个 SHA256SUMS 列全、哈希全对；5b536066..af556adb 新增 2523 行没有凭证（recheck-7.md:40–41）。
  9. 不阻塞的 2 条的原话（recheck-7.md:55–56），引的旧 PR 正文和快照里的字一样。
  10. 它没核的四样（recheck-7.md:64–69）。
  - 这一段里 recheck-7.md 没有的一句「70 是 mk27.py 入库时计划里的数」也核了：m27 patches/mk27.py:13–19 的 EXTRA 是 5 个，加 run/ 的 65 个正好 70；/tmp/r38-run/mk27-dry.out 第 3 行是「入库 70 个文件（计划 70）」。
  - 入库的 m27 reviews/recheck-7.md 和 /tmp/r38-review2/recheck-7.md 逐字节相同（10822 字节）。
- **第 2 条，其余五处：都不在检出里**（见必改）。我把「脚本本来要写出来的文字」在临时副本上预检了一遍（做法见必改），结果可以直接用：
  - work/LOG.md 末尾三段（第七次复核、处置、又出的错）：和 recheck-7.md 对得上，段落的写法和 :2986–2992 前几段一样。
  - H-213 一行 8 格，插在 H-212 后面；分类计数表 29 + 27 + 75 + 75 + 7 = 213，主表 213 行，两样相等；版本行（AI-HALLUCINATION-LOG.md:5）补了「第七次复核（日志提交）之后一条」。H-213 里说的数（run/ 下 65 个、整个 93 个）是 af556adb 时的实数。
  - RELEASE-NOTES「作者的更正」句尾改成「…又新增一条（H-213：…），共 213 条」；docs/、docs-public/、PLAN.md、work/LOG.md 里写总数的只有这一处（work/LOG.md:92 的「212 行」是别的）。
  - ACCEPTANCE、KNOWN-ISSUES 那两句和 recheck-7.md 的结论一致；四份文档的表用守卫的切法数过，没有坏行；都没有占位。
- **第 2 条，m26 README 的「没做的」**：m26 README:706 还是「- 合并后的回测（m27）和 457 条的整遍是作者做的，没有再请复核。」——这个提交对 m26 README 只改了 :764 的计数那一行。见必改。
- **第 3 条，文件数和 SHA256SUMS**：m26 被跟踪 868 个，清单 867 行 = 868 减去清单自己，没有多的、没有漏的、没有重复，顺序是 C 排序；m27 被跟踪 95 个，清单 94 行，同样。两个目录里没有被忽略的 leftover。README 的计数句都是现算：m26 README:764「共 866 个文件，另有本页和 SHA256SUMS（867 行）」、m27 README:89「共 93 个文件…（94 行）」。清单里变的行正好是这次变过的 README、mk26h.py、mk27readme2.py 和新增的 9 个文件（其中 patch-mk27readme10.py 在 m26、m27 各有一份，逐字节相同）。m27 README:83、:87 两个 patches 行：:83 列 19 个（22 个减去 mk27.py、accept-run.sh、post-merge.sh），:87 列 22 个，和 patches/ 目录一致，都带上了 patch-mk27readme10.py；:86 的 reviews 行 4 个文件都在。
- **第 3 条，凭证**：新增的 289 行里没有 sk-、ghp_、token=、x-api-key、带密码的地址、JWT、私钥（值一律没有打印，命中的只记了位置和形状）；15 个文件全文（2365 行）再扫一遍，只命中 m26 README:115 里一个 `ghp_` 开头的串——那是测试第一版故意写的假令牌（域名是 .invalid，:115 这一句自己就是这么说明的，d51fd512 起就在，不是这次新增的行）。邮箱 0；IP 只有 127.0.0.1（recheck-7.md:41 的引文）；个人路径只在 patches/ 和 reviews/ 里。
- **第 3 条，占位**：新增行里 `@@大写@@` 只有 1 处——m27 reviews/recheck-7.md:41，是第七次复核的笔记里引用生成脚本默认值的那一句（`os.environ.get("M27_SHOTS", "@@SHOTS@@")`），不是等着填的占位；这一份必须和审查者的文件逐字节相同，只能留着（m26 的 reviews/recheck-1.md:68、:92 和 recheck-2.md:44 里也是这样引用的）。真正的默认值只有 m27 patches/mk27readme.py:132、mk27readme2.py:143 两处，都在 patches/ 里，也都不是这次新增的行。全仓其它的 `@@…@@` 都在生成脚本和各份复核笔记的引文里，docs/、docs-public/、work/LOG.md、各 README 里没有。
- **第 3 条，坏表**：m27 README 3 张表 31 行，按文档守卫的切法逐行数，格数都和表头一样；recheck-7.md 没有表；五份文档没动，守卫管着（见下）。
- **第 3 条，文档守卫**：34 passed in 2.10s，rc=0（13 + 5 + 16）。

---

## 结论（第八次复核；对象 af556adb..1fc01747，日志 PR #71）

**不通过。必改 1 条，不阻塞 3 条。现在不能合并。**

两条旧意见都改到位了，m27 README 新加的第七次复核那一段和 recheck-7.md 对得上，新加的行里没有凭证和坏表，两个 SHA256SUMS 列全，守卫 34 passed。问题在别处：这个提交的说明（m26 patches/msg-log2.txt:7–8）说改了 ACCEPTANCE、KNOWN-ISSUES、RELEASE-NOTES、幻觉日志 H-213（共 213 条），任务书里还有 m26 README「没做的」那句和 work/LOG.md 三段——这六处一个都没进提交。

### 必改（1 条）

1. **1fc01747 没有带上六处文档改动，提交说明却写了。**
   - 现状（检出 = 远端 PR 头）：
     - work/p10-product-polish/evidence/m26-clone-source-2026-12-11/README.md:706 仍是「…是作者做的，没有再请复核。」（第七次复核看过日志提交以后这句就不对了）
     - work/LOG.md 末尾停在 :2992「又出的错（第六次复核指出一条…）」，没有第七次复核、处置、又出的错三段
     - docs/product/AI-HALLUCINATION-LOG.md 没有 H-213（:240 是 H-212；主表 212 行；分类表 :13 起，工具误用那行 :18 还是 74，合计 29 + 27 + 75 + 74 + 7）
     - docs-public/RELEASE-NOTES.md:19 仍是「…（H-212：…），共 212 条。」
     - docs/product/ACCEPTANCE.md:7 仍是「…合并后的回测（…m27…）没有再请复核。」
     - docs/product/KNOWN-ISSUES.md:109 仍停在「第六次（在 dc7f6906 上…）…（记成 K-084）。重跑都是作者做的。」
   - 原因（复现了）：work/p10-product-polish/evidence/m26-clone-source-2026-12-11/patches/docs-r38n.py:53–57 这五行少了 4 格缩进，`b = …`、`if a in r26:`、`else:` 落到第 0 列（是 patches/patch-docs-n3.py:5–12 改的：替换文本的第 2 到第 6 行没带缩进；我把存档的四个补丁 n、n2、n3、n4 原样重放，结果和入库的 docs-r38n.py 逐字节相同）。这样 `if a in r26:`（:54）把 `if RECOUNT:` 的 else 分支在 :52 截断，:59–100（m26 的写入、LOG、幻觉日志、RELEASE-NOTES、ACCEPTANCE、KNOWN-ISSUES）全掉进「m26 那句已经改过」才走的那一支——头一回真跑走不到。我在 /tmp/r38-review2/tmp 里用 af556adb 版的七个文件干跑这个入库的脚本，输出只有「m27…/README.md +4 行」「干跑 1 个文件」；加 --write 之后那六个文件和 af556adb 逐字节相同，m27 README 和入库的只差后来生成脚本补的两处。也就是说脚本当时打印的是「已写 1 个文件」。
   - 预检：把 :53–57 缩回 4 格再跑，是「已写 7 个文件」；写出来的六处我核过（记录在上面的「第 2 条」），文字是对的，可以直接用。
   - 补的时候注意三点：(1) 不能在现在的树上原样再跑非 --recount 模式——m27 README 已经有「只读审查（合并后…）」一节，27-1 要找的 `## 没做的` 还能匹配，会把这一节再插一遍；要么写一个只做剩下六处的新脚本，要么先给 27-1 加「已经有了就不插」的判断。(2) PR 正文现在只改了文件数那一句，没有写第二个提交；六处落地后正文要补第七次复核那一条，「共 212 条」也要跟着改。(3) docs-r38n.py 再改或者新增补丁脚本以后，m26 的 SHA256SUMS 和 m26 README:764 的计数要重生成；提交说明（msg-log2.txt:7–8）到时候才是真的。
   - 那六处现在是不是还留在主工作区没提交，我没有看（任务书不让碰 /home/lingxufeng/bot），要你自己 `git status` 核。

### 不阻塞（3 条）

1. **m26 README 的文件表没有提这次新入库的 7 个 patches**（docs-r38n.py、patch-docs-n.py、n2、n3、n4、msg-log2.txt，以及 patch-mk27readme10.py 在 m26 的那一份）：上一次（af556adb）在同一行 m26 README:757 的末尾补过「合并之后（日志 PR）：docs-r38m.py、mk26h.py、recheck6-prompt.md 等」，这次照那个做法该补「第七次复核之后：docs-r38n.py 等」。行尾有「等」，不算错。
2. **待落地的那两句措辞**（都在 docs-r38n.py 的字面量里）：:94 给 ACCEPTANCE 的那句是「重跑都是作者做的；合并后的回测（…）是作者做的，记它的那个日志提交…」，「作者做的」说了两遍，可以并成一句；:84 的 H-213 写「和最后的目录对不上（run/ 下 65 个、整个 93 个）」，93 是 af556adb 时的数，这个提交之后 m27 是 95 个，建议写成「af556adb 上…」。
3. **这次的漏按惯例该记一笔**：脚本明明打印了「已写 1 个文件」，提交说明照写了七个文件的内容——和 H-213「写完没有回读」是同一类。并进 H-213 还是另记一条，由你定。

### 核过没问题的（要点见上面的记录）

- PR 正文的文件数（run/ 下 65 个，其中截图 24 张）= 现算；旧的那句没有了。
- m27 README「## 截图」计数句和第一条说明分开了，是生成脚本重出来的（重跑产物 + 记录在案的两处替换 = 入库的那一页）。
- m27 README:69 那一段抽 10 处都和 recheck-7.md 对得上；「70 是计划里的数」也对；入库的 recheck-7.md 和审查者的文件逐字节相同。
- 两个证据目录的 SHA256SUMS 列全、哈希全对；README 的计数句是现算。
- 新增的行里没有凭证；占位只有复核笔记里的一处引文；没有坏表；文档守卫 34 passed。

### 顺带看到（不在这次改动的行里，不计入）

- m26 README:29 是一个空行，把「改了什么」那张表（:17–18 是表头）截成两段，:30 起的行没有表头和分隔行，GitHub 上不会渲染成表（e7ef6275 起就这样：那一次把新行加在了表后那句「之后的提交只收证据…」前面的空行后面）。
- m27 README:85 run/ 那一行逐项加起来是 63 个（3 + 14 + 13 + 10 + 3 + 20），实数 65：shots/ 下除 13 张截图还有 2 个文本（run/shots/crash/gui-up.out、run/shots/idle/gui-up.out），m27 patches/mk27readme2.py:165 只数了 png（af556adb 时就有）。

### 没核的

- 全量 pytest、清单整遍、20 单元没有跑；24 张截图一张没打开（这次的任务书没有让我看截图）。
- 六处没进提交的改动，我只核了「脚本本来要写出来的文字」（在临时副本上），没有核到你实际补的版本；补进来以后那六处要再看一眼。
- m26 patches/mk26h.py 只看了这次加的 3 行（PLAN 里多三个路径），没有重跑它。
