审查 PR #76（范围 f00298eb..0f8bbc7d，两个提交 d4dee199、0f8bbc7d，25 个文件）：阻塞 0 条、不阻塞 5 条。它只动文档和证据（scripts/、app/ 0 个文件，19 个新文件都是 100644）；入库的 build-42.sh 从 d4dee199 整段重放，暂存出来的树和 0f8bbc7d 的逐字节相同；m31 的 verify-r41.sh（在 d4dee199 上）和 m32 的 verify-r42.sh（在 0f8bbc7d 上）在干净克隆里都 PASS，垫片让 mk32.py 失败时报 FAIL；m32 的来源文件和原件逐字节相同，README 和四个文档里的数、时刻、路径我逐个对过的都对。5 条不阻塞都是说法上的出入：README 的文件表把四个文档写成五个、README 开头两句说过头、merge.txt 里写的命令和实际跑的差一个字符、PR 正文「核对（都在干净检出上）」里有几项不是在干净检出上跑的、build-42.sh 的头注释把 put() 的规矩说成了整个脚本的。

下面 m32 指 work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/，m31 指 work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/。我的克隆是 /tmp/r42-review/copy（0f8bbc7d，git clone --shared 出来的；审完 git status --porcelain --ignored 是 0 行）和另一份一次性的共享克隆（d4dee199，核完删了）。我跑出来的输出留在 /tmp/r42-review/evidence/（m31-b1.out、v1.out 到 v7.out、mut1.out、mut2.out、build-replay.out、build-reject.out、build-rerun2.out、build-drift2.out、put-funcs.sh、put-test.sh、gitlog6.txt、mergetxt-block.txt）。审的检出 /tmp/bot-wt/r42-review 审前审后都是干净的；/tmp/r42-run、/tmp/r41-run、/tmp/r39-run、/tmp/r32-run 我没写（/tmp/r42-run/accept/ 是作者 08:21 起在跑的东西，不是我的）。

## 阻塞

无。

## 不阻塞（5 条）

1. m32 的 README 文件表把 build-42.sh 写成「五个文档先退回基线再重放」，实际是四个。这一句在 mk32.py:27 的 DESC 里，README.md:48 是它生成的。同一页的第 56 行、mk32.py:28、build-42.sh 自己（第 3、20、22、30 行）和 verify-r42.sh（第 2、21 行）写的都是四个；build-42.sh:31 只退回四个文件。README.md:18 和 mk32.py:112 的「五个文档」说的是 m31 的 verify-r41.sh，那两处是对的。

   ```
   $ cd m32 && grep -n '五个文档\|四个文档' README.md patches/mk32.py patches/build-42.sh patches/verify-r42.sh
   README.md:18:| m31 入库的核对脚本 `verify-r41.sh`（八个步骤：a、b、c、d 各先严跑再干跑，然后比五个文档、mk31 重出、还原） | …
   README.md:48:| patches/ | build-42.sh（入库脚本（往 reviews/ 放新文件之前先查目标路径；五个文档先退回基线再重放））；…
   README.md:56:bash work/…/m32-post-merge-75-2026-12-12/patches/verify-r42.sh . /tmp/m32-verify   # 这一轮的四个文档从 d4dee199 重放…
   patches/mk32.py:27:DESC = {… "build-42.sh": "入库脚本（往 reviews/ 放新文件之前先查目标路径；五个文档先退回基线再重放）", …
   patches/mk32.py:28:        "verify-r42.sh": "核对文档脚本：从 d4dee199 重放，四个文档要和提交里的逐字节相同", …
   patches/mk32.py:112:… （八个步骤：a、b、c、d 各先严跑再干跑，然后比五个文档、mk31 重出、还原） | …
   patches/build-42.sh:3:# 顺序：… 文档脚本 docs-r42a（四个文档先退回 d4dee199 再重放）→ 暂存 → …
   patches/build-42.sh:20:# 1) 前提：工作树里只有 m32 和四个文档可以不干净
   patches/build-42.sh:22:  || { echo "m32 和四个文档之外还有改动"; …
   patches/build-42.sh:30:# 4) 文档：四个文档先退回 d4dee199 的状态，从头重放
   patches/build-42.sh:31:git checkout d4dee199 -- work/LOG.md work/p10-product-polish/PLAN.md docs/product/ACCEPTANCE.md docs-public/RELEASE-NOTES.md
   patches/verify-r42.sh:2:# … 在干净检出里把四个文档退回 d4dee199 的状态 …
   patches/verify-r42.sh:21:if git diff --quiet HEAD -- $DOCS; then echo "四个文档和提交里的逐字节相同" …
   ```

   改法：mk32.py:27 一个词，重出 README 和 SHA256SUMS（第 39 轮的复查指出过同一种：verify-r39.sh 的说明写「四个」，实际五个）。

2. README.md:3 两句说过头。
   - 「都是作者跑的、在合并提交 f00298eb 的干净检出上出的」：三样里只有合并后回测是这样。合并记录是 mk32.py 用 git 和 gh pr view 75 的输出生成的；第二次复查是 review-r41a 在 df62f178 上做的（同一句的括号里自己写着）。
   - 「数都从输出文件和 git 里读」：「MERGEABLE、CLEAN」（mk32.py:101）、「五个提交，9eb7fa4d 到 df62f178」（:102）、「07:54 起跑，07:58 收」（:105）是脚本里写死的，不是读出来的。我对过：「MERGEABLE、CLEAN」核不了（见「没核的」），其余三个都对，如下。

   ```
   $ sed -n '3p' README.md
   这一页（第 42 轮第一笔）记三样，都是作者跑的、在合并提交 `f00298eb` 的干净检出上出的：PR #75 的合并记录；合并之后的回测；第 41 轮第二次复查（review-r41a，在 `df62f178` 上）的结论和任务书。数都从输出文件和 git 里读（`patches/mk32.py`）。…
   $ grep -n 'MERGEABLE、CLEAN\|五个提交\|07:54 起跑' patches/mk32.py | cut -c1-110
   101:A("1. **合并提交 " + T(MC) + "**（提交时刻 07:53:10，gh 记的 mergedAt 也是 07:53:10；父提交 " + …
   102:A("2. **它并进来的是第 41 轮第一笔**（五个提交，" + T("9eb7fa4d") + " 到 " + T(SH) + "）：…
   105:A("## 2. 合并后回测（都在 " + T(MC) + " 的干净检出上；07:54 起跑，07:58 收）")
   $ git rev-list --count 51523a64..df62f178
   5
   $ git ls-tree -r --name-only 0f8bbc7d -- work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/shots | wc -l
   20
   $ stat -c '%y %n' /tmp/r41-run/postmerge75/sums.txt /tmp/r41-run/postmerge75/verify.stdout /tmp/r41-run/postmerge75/pytest.txt /tmp/r41-run/postmerge75/driver.out | cut -c12-19,36-
   07:54:07 /tmp/r41-run/postmerge75/sums.txt
   07:54:07 /tmp/r41-run/postmerge75/verify.stdout
   07:58:31 /tmp/r41-run/postmerge75/pytest.txt
   07:58:35 /tmp/r41-run/postmerge75/driver.out
   $ tail -n 2 driver.out
   检出是否干净：[] 负载 7.64 7.79 10.22 07:58:35
   rc=0
   ```

3. merge.txt:6 写的命令和实际跑的不一样：写的是 --date=format:%m-%d_%H:%M:%S（下划线），mk32.py:83 实际跑的是 --date=format:%m-%d %H:%M:%S（空格）。照第 6 行的格式跑，结果是 12-12_20:53:10，和它下面记的 12-12 20:53:10 对不上；照空格的跑，六行和 merge.txt 的第 7 到 12 行逐字节相同。README.md:9 说 merge.txt 是「git 和 gh 的原样输出」：输出是原样的，命令行不是。m31 的 merge.txt:6 和 mk31.py:152 是同一种写法。

   ```
   $ sed -n '6p' merge.txt
   $ git log --format=%h %p %ad %s --date=format:%m-%d_%H:%M:%S -n 6 f00298eb      （merge.txt:6 写的命令行，原样敲）
   fatal: ambiguous argument '%p': unknown revision or path not in the working tree.   （引号也没写，照着敲跑不起来）
   $ sed -n '82,83p' patches/mk32.py
       "$ git log --format=%h %p %ad %s --date=format:%m-%d_%H:%M:%S -n 6 " + MC,
       git("log", "--format=%h %p %ad %s", "--date=format:%m-%d %H:%M:%S", "-n", "6", MC),
   $ git log "--format=%h %p %ad %s" --date=format:%m-%d_%H:%M:%S -n 6 f00298eb | head -n 1 | cut -c1-48      （只把引号补上，日期格式照 merge.txt:6）
   f00298eb 51523a64 df62f178 12-12_20:53:10 Merge
   $ git log "--format=%h %p %ad %s" "--date=format:%m-%d %H:%M:%S" -n 6 f00298eb > /tmp/r42-review/gitlog6.txt
   $ sed -n '7,12p' merge.txt > /tmp/r42-review/mergetxt-block.txt
   $ cmp /tmp/r42-review/gitlog6.txt /tmp/r42-review/mergetxt-block.txt && echo "byte-identical"
   byte-identical
   ```

   （这两份现在在 /tmp/r42-review/evidence/ 里。）改法：mk32.py:82 那一行的显示串改成和 :83 一致，重出 merge.txt。

4. PR 正文「核对（都在干净检出上）」一节（第 19 到 22 行）里，两个提交各自的「三个文档守卫 37 passed」和「m1、m26 到 m32 八个证据目录 sha256sum -c 都是 rc=0」不是在干净检出上跑的：d4dee199 那一遍是 /tmp/r42-run/run-b1b.sh 第 4 行在提交之前的施工工作区 /tmp/bot-wt/r42 里跑的（guard-b1.txt，08:01）；0f8bbc7d 那一遍是 build-42.sh:39 到 44 在 git add -A 之后、同一个施工工作区里跑的（guard.txt，08:09）。run-b2.sh 在干净检出 /tmp/bot-wt/r42p 里只跑了 verify-r42.sh。数本身属实，我在干净克隆里重跑是同样的数。填 __R1__ 的时候把「都在」改成实情，或者把这几项挪出这一节。

   ```
   $ grep -n 'pytest -q' /tmp/r42-run/run-b1b.sh | cut -c1-90
   4:env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/product_docs_tables_test.py …
   $ grep -n 'guards | tee' m32/patches/build-42.sh
   40:guards | tee $Q/guard.txt
   $ grep -n 'r42p\|verify-r42\|guards' /tmp/r42-run/run-b2.sh | cut -c1-110
   7:cd /tmp/bot-wt/r42p && git fetch -q origin && git checkout -q --detach origin/p10-r42-log && …
   8:rm -rf /tmp/r42-run/verify-b2; bash work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches/verify-r42.sh . /tmp/r42-run/verify-b2 …
   ```

   我在干净克隆里重跑：0f8bbc7d → 37 passed in 2.48s；d4dee199 → 37 passed in 2.21s；两个提交上八个证据目录 sha256sum -c 都是 rc=0。

5. build-42.sh:2 说「可以重跑：已经一样的不动，有一份不一样的就拒绝」，实际只有 reviews/ 的两个文件走 put() 会拒；patches/ 的六个文件、merge.txt、README 和各输出文件由 mk32.py --write（mk32.py:153 到 158）直接覆盖。我在一次性克隆里试的（HEAD 的树和 0f8bbc7d 的相同；build-42.sh、mk32.py 只把运行目录常量指到一份 scratch 拷贝，再把拷贝里 docs-r42a.py 的说明改了一个词）：重跑 rc=0、BUILD RESULT: PASS，暂存区里多了 4 个和 HEAD 不一样的文件。不影响这个提交（第一次入库；见下面「核过的」，重放出来的树逐字节相同），只是头注释说大了。

   ```
   $ bash /tmp/r42-review/q3/build-42.sh /tmp/r42-review/copy-b1 > /tmp/r42-review/evidence/build-drift2.out 2>&1; echo "rc=$?"
   rc=0
   $ grep -n '已在\|拒绝\|files changed\|BUILD RESULT' /tmp/r42-review/evidence/build-drift2.out
   2:已在（HEAD 里，相同）  reviews/recheck41-2.md
   3:已在（HEAD 里，相同）  reviews/recheck41-2-prompt.md
   35: 4 files changed, 6 insertions(+), 6 deletions(-)
   36:BUILD RESULT: PASS
   $ git -C /tmp/r42-review/copy-b1 diff --cached --name-only
   work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/SHA256SUMS
   work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches/build-42.sh
   work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches/docs-r42a.py
   work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/patches/mk32.py
   ```

## 核过的

- **范围。** git diff --stat f00298eb 0f8bbc7d → 25 files changed, 756 insertions(+), 8 deletions(-)；git diff --name-only f00298eb 0f8bbc7d | grep -c '^scripts/\|^app/' → 0（grep 退出码 1）；git diff --raw → 19 个新文件都是 100644，6 个改动的文件 100644 到 100644，没有改权限的。25 个文件是 docs-public/ 1 个、docs/product/ 1 个、work/ 23 个（LOG.md、PLAN.md、m31 的 2 个、m32 的 19 个）。
- **d4dee199 只动两个文件。** git diff --numstat d4dee199^ d4dee199 → m31 的 SHA256SUMS 1 1、m31 的 patches/build-41.sh 1 1；diff 里 build-41.sh 只动第 61 行，删掉行尾叠着的那句旧注释。新的 sha256（03048c62…）和 sha256sum 算出来的一样，m31 sha256sum -c rc=0；入库的 build-41.sh 和源头 /tmp/r41-run/build-41.sh 逐字节相同（cmp）。README 没动（m31 的 mk31.py 干跑：这一页和重出来的一样，136 行，50 个文件）。
- **m31 的 verify-r41.sh 在 d4dee199 的干净克隆上。** rc=0；八步都是 rc=0，「五个文档和提交里的逐字节相同」「mk31 重出：rc=0；这一页和重出来的一样（136 行，50 个文件）」「检出还原干净」「VERIFY RESULT: PASS」；verify.out、八份步骤输出、mk31.out、line.txt 和 stdout 跟 /tmp/r42-run/verify-m31-b1/、verify-m31-b1.out 逐字节相同（cmp，12 个文件都是 SAME）。输出在 evidence/m31-b1.out、evidence/m31-b1/。
- **m32 的来源文件。** pytest.txt、model-check.txt、doc-guards.txt、driver.out、sums.txt、verify.stdout、verify-r41.out（就是 postmerge75/verify/verify.out）、pr-merge.json 和 /tmp/r41-run/postmerge75/ 的原件逐字节相同；reviews/recheck41-2.md、recheck41-2-prompt.md 和 /tmp/r39-run/keep/ 的逐字节相同（cmp 10 对，都是 SAME）。README.md:27 的两个 sha256 前 16 位（2baf011679e3f8e5、d3a9b776eb577dd0）和 sha256sum 的前 16 位一样。/tmp/r42-run 里的六个脚本和入库的 patches/ 逐字节相同。
- **README 里的数和时刻，逐个对到来源文件。**
  - pytest.txt：进度行 65、68、72、72、72、72、49 个点，加起来 470；470 passed, 11 subtests passed in 218.90s (0:03:38)；pytest rc=0；第一行是 f00298eb、游离检出 /tmp/bot-wt/r41pm、porcelain 为空、2026-12-12 07:54:52、负载 6.76 8.53 11.11。
  - model-check.txt：15 行 ok，pass=15 fail=0，rc=0。doc-guards.txt：37 passed in 2.28s，guards rc=0。
  - sums.txt 7 行，都是 sha256sum -c rc=0，头 m1-clean-install、尾 m31-post-merge-74。verify-r41.out 11 行（八步 rc=0、五个文档、mk31 136 行 50 个文件、还原），verify.stdout 12 行、末行 VERIFY RESULT: PASS。
  - driver.out 第一行「scripts/ app/ 相对 51523a64 的改动：[]」，末行 rc=0，倒数第二行「检出是否干净：[] … 07:58:35」。所以「07:54 起跑，07:58 收」属实（第一遍的 sums.txt、verify.stdout 是 07:54:06 到 07:54:07）。
  - 复查那一段和 reviews/recheck41-2.md 逐条一致（阻塞 0、不阻塞 2、它核过的、没核的；复查的是 df62f178，cd8975ed..df62f178，git diff --stat → 14 files changed）。
- **git 和 gh。** f00298eb 的父提交是 51523a64、df62f178；树 2445a6bc75bd79b1b33b3ec6b386da635fa3f1b5，和 df62f178 的相同；作者时刻 2026-12-12T20:53:10+08:00，%ct 1797079990 在这台机器（EST）上是 07:53:10、UTC 12:53:10。gh pr view 75（现场）的 JSON 和 pr-merge.json 一个字节不差，mergedAt 是 2026-12-12T12:53:10Z；commits 是 9eb7fa4d、301be4ee、b76d0504、cd8975ed、df62f178（五个）。git rev-list --count 51523a64..df62f178 → 5。git diff --numstat 51523a64 f00298eb -- scripts/ app/ → 0 行（51523a64 到 f00298eb 整个是 59 files changed，只在 docs/、docs-public/、work/ 下）。
- **merge.txt。** git log 那六行和实际跑的那条命令的输出逐字节相同（见不阻塞第 3 条）；第 16 行和 pr-merge.json 的内容、键序都一样；第 2、3、4 行的提交号、父提交、树和 git rev-parse 对得上。mk32.py 干跑会拿重出来的 merge.txt 和入库的比（:163），过了。
- **mk32.py 干跑逐字节可复现。** 在 /tmp/r42-review/copy（干净）里：python3 -B m32/patches/mk32.py /tmp/r42-review/copy → 「这一页和重出来的一样（58 行，19 个文件）」rc=0；README 58 行，m32 下 19 个文件，SHA256SUMS 18 行，sha256sum -c rc=0。--write 之后工作区不变（重放里跑过，git status 是 0 行）。
- **用法行的文件名。** mk32.py:4「用法：mk32.py <检出> [--write]」、docs-r42a.py:4「用法：docs-r42a.py <检出> [--write] [--strict-first]」（第 7 行自己查 basename）、verify-r42.sh:4「用法：verify-r42.sh <检出> <输出目录>」，都对。README 里点到 m32 的文件都在库里；post-merge-full.sh 不在库里（在 /tmp/r41-run，归档包 r41-run.tar.gz 里有），README 没说它在 patches/ 下。
- **verify-r42.sh 在 0f8bbc7d 的干净克隆上。**
  - 新目录：rc=0，「docs-r42a --strict-first：rc=0；已写 4 个文件；已改 6、新加 8、已有 0」「docs-r42a 再干跑：rc=0；干跑 4 个文件；已改 0、新加 0、已有 13」「四个文档和提交里的逐字节相同」「mk32 重出：rc=0；这一页和重出来的一样（58 行，19 个文件）」「检出还原干净」「VERIFY RESULT: PASS」；verify.out、docs-r42a-strict.out、docs-r42a-dry.out、mk32.out、line.txt 和 stdout 跟 /tmp/r42-run/verify-b2/、verify-b2.out 逐字节相同（evidence/v1.out）。
  - 期望写死在 :19、:20、:24，逐条看了是合理的：docs-r42a.py 严跑记 14 条（已改 6、新加 8），干跑记 13 条（add_section 严跑记两条、干跑记一条）；每一步只看当遍写进 line.txt 的那一行，开头 :11 清空 verify.out。
  - 沿用输出目录第二次跑（不加垫片）：PASS、rc=0，verify.out 还是那 5 行（evidence/v2.out）。
  - 只拦 mk32.py 的 python3 垫片（PATH 前置；同一个垫片下 docs-r42a.py 照常、mk32.py rc=1）：沿用上一遍 PASS 留下的目录 → 「mk32 重出：rc=1；shim: forced failure for mk32.py」「VERIFY RESULT: FAIL」，rc=1，verify.out 里只有当遍的 5 行、没有上一遍的（evidence/v3.out）；新目录加垫片同样 FAIL、rc=1（evidence/v4.out）；垫片拦 docs-r42a.py → FAIL、rc=1（evidence/v5.out）；检出不干净 → rc=2「检出不干净」（evidence/v6.out）；之后不加垫片再跑一遍 → PASS（evidence/v7.out）。每跑完检出都是干净的。
  - 变异（一次性克隆里另提交）：改 ACCEPTANCE 的 m32 那一行 → 「四个文档和提交里的不一样」FAIL、rc=1（evidence/mut1.out）；改 m32/README.md → 「mk32 重出：rc=0；这一页写了（58 行，19 个文件）」FAIL、rc=1（evidence/mut2.out）。
  - README「复现」那两条命令照原样跑（相对路径、检出写「.」）：PASS；evidence_checksums_test.py 单跑 5 passed。
  - 小出入，不单列：头注释写「输出目录一开始清空」，实际只清 verify.out，其余文件每一步覆盖；不影响结果。
- **build-42.sh。**
  - 整段重放：在 d4dee199 的干净克隆上跑一份 scratch 拷贝（只把第 8 行的 Q=/tmp/r42-run 改成 scratch 目录，mk32.py 和 docs-r42a.py 不改）→ 「放入」两份 reviews、「这一页写了（58 行，17 个文件）」、「docs-r42a --write --strict-first：已写 4 个文件；已改 6、新加 8、已有 0」、干跑「已有 13」、37 passed in 2.26s、八个目录 sha256sum -c rc=0、scan-staged「命中 0 行」、BUILD RESULT: PASS。git write-tree → 2fd9f9f51d421527a088d1b9a8b7009868ed7f93，和 git rev-parse 0f8bbc7d^{tree} 一样（23 个文件，逐字节相同）。输出在 evidence/build-replay.out。
  - 开关的方向：build-42.sh:31 把四个文档退回 d4dee199 之后，work/LOG.md 里没有「## 2026-12-12 第 42 轮」（grep -c → 0）→ 第 32 行给 --strict-first；0f8bbc7d 的 work/LOG.md 里这一节正好 1 处。在已经是改完样子的文档上带 --strict-first 跑（干跑）→ rc=1，AssertionError「第一遍就已是改完的样子：这一处没有真的改到，去看原文」。
  - 提交之后重跑：在树和 0f8bbc7d 相同的一次性克隆上再跑一遍 → 「已在（HEAD 里，相同）」两条、BUILD RESULT: PASS，跑完暂存 0、未暂存 0、未跟踪 0（evidence/build-rerun2.out）。
  - put()（按提交的那份第 11 到 19 行抽出来，放在 set -euo pipefail 的脚本里；evidence/put-funcs.sh、put-test.sh）：HEAD 里有、源相同 → rc=0；HEAD 里有、源不一样 → 「拒绝：… 在 HEAD 里已经有了，而且和源文件不一样」rc=1，脚本停（exit=1）；源文件不在也是这一句、rc=1；HEAD 里没有、工作区里相同 → rc=0；HEAD 里没有、工作区里有一份不一样的 → 「拒绝：… 工作区里已有一份不一样的」rc=1、exit=1；新文件 → 「放入」，权限 600，再放一次「已在（相同）」。整段脚本里：HEAD 里有 recheck41-2.md、源改动过 → 停在 put 那一步，rc=1，后面一步没跑，库里的那份没被换（evidence/build-reject.out）。
- **三个文档守卫和收集数。** 干净克隆 0f8bbc7d：37 passed in 2.48s；d4dee199：37 passed in 2.21s。pytest --collect-only -q scripts/tests → 470 tests collected（ACCEPTANCE 那一行写的「收集到的条数也是 470」）。
- **work/LOG.md。** git diff --numstat → 12 0（只加行，删 0 行；第 40、41 轮原有的段落没动）。「第二次复查」一段和 reviews/recheck41-2.md 逐条对得上；它引的两个文件在 m32 的 reviews/ 下（docs-r42a.py:159 的 check_cited 也查）。「合并」一段：合并提交、父提交、树、07:53:10（git 和 gh 都核了）；回测的数和各文件一样；scripts/、app/ 没动；主工作区 git -C /home/lingxufeng/bot rev-parse --short=8 HEAD → 1f3f874c，diff --cached --name-only | wc -l → 10，ls-remote main → f00298eb；归档 ~/bot-run-archive/2026-12-12-pr75/ 里有 HEAD.txt、SHA256SUMS、r39-run.tar.gz、r41-run.tar.gz，du -h → 56M、88K，sha256sum -c 两个 OK，HEAD.txt 是 df62f178 那一行。新开的第 42 轮一节：d4dee199 的事实和我重跑的一样；「只读审查：还没有请」是留给这一次的。
- **PLAN。** 快进目标 f00298eb（之前的目标 51523a64）属实；第 41 轮一行打勾，里面的数和 m31 的 reviews/ 一致（review-1.md 通过、0 阻塞 6 不阻塞；recheck-1.md 不阻塞通过、4 条；recheck41-2.md 不阻塞通过、2 条）；「PR 正文的排法已改正」属实：gh pr view 75（现场）提交表里 cd8975ed 在第 14 行、df62f178 在第 15 行，「核对」里第 38、40 行，「只读审查」里第 45、46 行。运行目录归档一行打勾、数对；新开的两行（「运行目录要不要常驻家目录」「第 42 轮（进行中）」）在。
- **ACCEPTANCE。** numstat 2 1：只动了 pytest 那一行和 §4 新加的一行。pytest 行：最后一次整遍跑过的是 f00298eb，列了八个（f00298eb、51523a64、bf8fbe82、9cb10cef、ed3b560e、1f3f874c、5b536066、a592d613），新加那项是 470 passed, 11 subtests passed in 218.90s (0:03:38)，路径 work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/pytest.txt 在、内容对。§4 的 m32 一行 4 个竖线，「0.4.7（repo f00298eb）」在这一页自己的文件里找得到（守卫过了）。
- **更新说明。** numstat 3 2：「只读审查」补了第二次复查、新加「合并」一条、「没做的」把归档那句改掉，三条的数和路径都对；这一节别的地方没动。
- **幻觉日志。** git diff --name-only f00298eb 0f8bbc7d -- docs/product/AI-HALLUCINATION-LOG.md → 0 个文件。H- 开头的行 235，编号 1 到 235 连着、不重复；分类 事实记错 42、结论下早了 27、判据写错 78、工具误用 80、误操作 8，加起来 235；第 15、17 行的计数表是 42、78。
- **PR #76 正文**（gh pr view 76 --json body，现场取的；和 /tmp/r42-run/pr-body-76.md 只差 gh 加的末尾一个换行）。头 0f8bbc7d、两个提交 d4dee199 和 0f8bbc7d、OPEN、CLEAN。提交表两条属实（d4dee199 的「复查」是「—」，0f8bbc7d 是 __R1__，顺序对）；「合并与合并后的回测」里的数和上面核过的一样；「没做的」四条属实（K-083 还没修；主工作区没快进、主线是 f00298eb；归档包在；gh pr view 29 → OPEN）。
- **新加的行里没有凭证。** 756 行新加的里 sk-、ghp_、gho_、github_pat_、token=、x-api-key、Bearer、password、secret、api key 都是 0 处；40 位以上的串 23 个，要么是提交号，要么是 m31、m32 里真文件的 sha256（19 个全对上）；没有 /home 路径和邮箱，带 @ 的地址 0 处；入库的 scan-staged.py 在重放里也是「命中 0 行」。

## 没核的

- 全量、model_check、入库的验收清单、20 单元、演示没有重跑（任务书不让）。470 passed、218.90s、15/0 是从 pytest.txt、model-check.txt 读出来的，我只核了文件之间、和 git、和时刻对得上，没有自己跑出来。
- 「合并之前核过：头是 df62f178，MERGEABLE、CLEAN」（README.md:7、work/LOG.md 合并一段）：合并之后 gh 给的 mergeStateStatus 是 UNKNOWN，运行目录里没有留下合并前那一次 gh 输出的文件，只有作者的说法。
- work/LOG.md「第二次复查」里的「结论文件的修改时间是 07:51」：原件 /tmp/r41-review/recheck-2.md 已经被 close.sh 删了；/tmp/r39-run/keep/ 那份的修改时间是 07:52:24，那是拷贝的时间。
- 第一遍回测（/tmp/r41-run/post-merge.sh：守卫、verify-r41.sh、sums.txt，07:54:06 到 07:54:07）自己的 stdout 没留文件。「在 f00298eb 的干净检出上」是从脚本（checkout origin/main）、verify-r41.sh 自带的干净检查和文件时刻推出来的。
- H-234、H-235 两行各栏（上一位复查核过；我只数了行数和分类）。m31 的 20 张截图没看。
- PR #75 正文只核了排法，其余没逐条核；f00298eb 之前的提交没看。
- 归档的两个包只核了大小、SHA256SUMS 和 r41-run.tar.gz 的文件清单（两个 post-merge 脚本在），没解包。

结论：不阻塞通过
