复查 PR #75 新进的两个提交 b76d0504、cd8975ed（范围 301be4ee..cd8975ed，17 个文件）：阻塞 0 条、不阻塞 4 条。检出 /tmp/bot-wt/r41-review 在 cd8975ed，审前、审后 `git status --porcelain` 都是空的；要跑的都在 /tmp/r41-review/copy2（git clone --shared 出来的独立一份）里跑，/tmp/r41-run、/tmp/r39-run 只读、没改。上次的 6 条都改对了，H-233 各栏属实，verify-r41.sh 在 cd8975ed 上 PASS、b76d0504 那一版确实 FAIL（两样都重放出来了）。下面 m31 指 work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/。

## 阻塞

无。

## 不阻塞（4 条）

1. docs-public/RELEASE-NOTES.md:5（最上面新加那一节的「重跑」；源头是 m31 的 patches/docs-r41b.py:241）：「定向（clone 失败那 10 条加三个文档守卫）`76 passed, 7 subtests passed in 5.49s`」——括注里的数加不出 76（10 + 37 = 47）。那一遍定向是 clone_source_test.py 整份加三个文档守卫：在 copy2 里 `python3 -B -m pytest -q -p no:cacheprovider scripts/tests/clone_source_test.py` → `39 passed, 7 subtests passed in 2.31s`，三个守卫 → `37 passed`，39 + 37 = 76（scripts/ 从 51523a64 起没动）。work/LOG.md:3082 和 PR 正文第 19 行写的都是「clone_source_test.py 加三个文档守卫」，只有这一处不准。
2. m31 的 README.md:85 写「用法那一行按输出文件名生成（`patches/build-docs.py`）」：库里 m31 的 patches/ 没有这个文件（`git ls-tree --name-only cd8975ed work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/patches/` → build-41.sh、cleanup-guard.sh、docs-r41a.py、docs-r41b.py、docs-r41c.py、mk31.py、msg-r41a.txt、msg-r41b.txt、msg-r41c.txt、verify-r41.sh），同一页第 111 行自己写的是「放在 /tmp/r41-run，本身不入库」。源头是 m31 的 patches/mk31.py:208。连带一处：m31 的 patches/docs-r41c.py:7–8 同一句自查 assert 写了两遍（/tmp/r41-run/build-docs.py:23–26 的 --self-check 在已经有这句的头上又加一遍；docs-r41b.py 只有一句），无害，但照这个拼法以后每个新脚本都会多一行。
3. m31 的 patches/verify-r41.sh:16、:26–27：输出目录里上一遍的 verify.out 不清（tee -a），mk31 那一步只在整个 verify.out 里找那一行。同一个输出目录用第二次时，mk31 失败也会报 PASS。试法：用一个只拦 mk31.py 的 python3 垫片（/tmp/r41-review/shim/python3，其余原样交给真的 python3），在 cd8975ed 的 copy2 上跑——新目录：`mk31 重出：rc=1；shim: forced failure for mk31.py`、`VERIFY RESULT: FAIL`、rc=1；沿用上一遍 PASS 留下的目录（拷贝 /tmp/r41-review/verify2-c）：末尾同样一行 rc=1，却 `VERIFY RESULT: PASS`、rc=0。作者的两遍用的都是新目录（/tmp/r41-run/postmerge75-b、postmerge75-c），记下的结果不受影响。改法：这一步直接看 rc，或者只查 mk31.out。
4. PR 正文（`gh pr view 75 --json body -q .body`）两处小不准，填 __R2__ 时顺手改：第 30 行「见下面『核对』第一条」——b76d0504 那条 FAIL 是「核对」的第三条（第 36 行），第一条是 9eb7fa4d；第 28 行「b76d0504 起 LOG、README、更新说明都分开写」——更新说明没有分开写，RELEASE-NOTES.md:15 还是「2026-12-12 06:17」（到分钟是对的）。

## 核过的

- 范围：`git diff --stat 301be4ee cd8975ed` → 17 个文件，是 work/LOG.md、work/p10-product-polish/PLAN.md、docs/product/AI-HALLUCINATION-LOG.md、docs-public/RELEASE-NOTES.md 加 m31 的 13 个；`git diff --name-only 51523a64 cd8975ed | grep -c '^scripts/'` → 0，app/ 也没动；6 个新文件都是 100644（`git diff --summary`）。
- 上次的 6 条：
  - (1) docs-r41a.py 第 4 行：`git diff 301be4ee cd8975ed -- …/patches/docs-r41a.py` 只动这一行，现在是「用法：docs-r41a.py <检出> [--write] [--strict-first]」。
  - (2) README「复现」：第 119 行写明 verify-r40.sh「只在 9eb7fa4d…的干净检出里跑才 PASS」，第 120 行的命令改成 `<9eb7fa4d 的干净检出>`（上一轮实测：301be4ee 上 FAIL、9eb7fa4d 上 PASS）。
  - (3) 合并时刻：`git show -s --format=%ct 51523a64` → 1797074253，机器当地时间 2026-12-12 06:17:33（作者时区 19:17:33 +0800）；`gh pr view 74` 的 mergedAt 2026-12-12T11:17:34Z → 06:17:34，差 1 秒。work/LOG.md:3082、m31 的 README.md:5、:16、merge.txt:2、PR 正文第 18 行都分开了，互相一致。还把 06:17:34 当提交时刻的只剩 docs-r41a.py:189（初稿原文，docs-r41b.py:159 改掉）、msg-r41a.txt:3 和那个提交自己的说明（改不了，PR 正文第 28 行更正）。
  - (4) RELEASE-NOTES.md:16「第 40 轮后来又记了 H-225 到 H-230，第 41 轮第一笔记了 H-231 到 H-233，现在共 233 条」：224 + 6 + 3 = 233。
  - (5) PLAN.md:126 改回「- [ ] 第 41 轮（进行中）…」，写上了审查的结果。
  - (6) work/LOG.md:3092、m31 的 README.md:87、AI-HALLUCINATION-LOG.md:260（H-232）：都是「第一个提交之后、第二个提交之前」「恢复件 9 行、带结论，多半比被删的原件多最后一句；那一版脚本没有留底，不能逐字节证明」——和上一轮核到的一致（verify-2.out 9 行；postmerge40b/verify/verify.out 8 行、末行「检出还原干净」；docs-r40d.py 只查其中几句）。
- H-233（AI-HALLUCINATION-LOG.md:261）各栏：错在哪——301be4ee 的 docs-r41a.py:4 是 docs-r40f.py；为什么——/tmp/r41-run/build-docs-r41a.py:4–15 证实：头一段取自 /tmp/r39-run/docs-r40f.py，只换了 head[1]、head[2] 和 SA，第 10 行还断言 head[3] 是「用法：docs-r40f.py」却没换它；谁发现——只读审查者；怎么纠正——/tmp/r41-run/build-docs.py:18 按输出文件名生成用法行，m31 的 docs-r41b.py:7、docs-r41c.py:7 起跑先自查。幻觉日志：主表 233 行，编号连到 233；分类 事实记错 41、结论下早了 27、判据写错 77、工具误用 80、误操作 8，加起来 233；第 15 行计数表是 41；版本行末尾多了「只读审查之后一条」。
- verify-r41.sh（cd8975ed）：在 copy2（cd8975ed，干净）上跑 → 六步都 rc=0，`五个文档和提交里的逐字节相同`、`mk31 重出：rc=0；这一页和重出来的一样（124 行，46 个文件）`、`检出还原干净`、`VERIFY RESULT: PASS`；verify.out 和六份步骤输出跟 /tmp/r41-run/postmerge75-c/ 里的逐字节相同（cmp）。六步的期望写死在脚本里（a 严跑 已写 5；已改 9、新加 8、已有 0；a 干跑 已有 23；b 严跑 已写 4；8、3、0；b 干跑 已有 11；c 严跑 已写 1；0、1、0；c 干跑 已有 1），和重放出来的一样；顺序就是入库的顺序，合理。
- b76d0504 那一版确实 FAIL：copy2 切到 b76d0504，跑那一版的脚本 → `docs-r41a 再干跑：rc=1；AssertionError: ('LOG 第 41 轮 又出的错', '**又出的错（…这一次提交之前自己查出来）。** ', 0)`、`VERIFY RESULT: FAIL`、rc=1，和 /tmp/r41-run/postmerge75-b.out 是同一条（它出在 07:16:28，提交在 07:16:21）。我这一遍 mk31 那一步另报 `AssertionError: ('入库之后被换掉了', 'patches/mk31.py')`：/tmp/r41-run 的脚本已经换成第四个提交的版本，旧提交的核对脚本过了一个提交就不能原样重放；作者当时那一步 rc=0（122 行、44 个文件），和那一笔的树对得上。
- build-41.sh（cd8975ed）：
  - put()（第 12–20 行取出来在 copy2 里试）：目标在 HEAD 里、源文件相同 → `已在（HEAD 里，相同）` rc=0；在 HEAD 里、源文件不一样 → `拒绝：… 在 HEAD 里已经有了，而且和源文件不一样` rc=1；不在 HEAD、工作区有一份不一样的 → 拒绝 rc=1；不在 HEAD、工作区相同 → `已在（相同）` rc=0；都没有 → `放入` rc=0、权限 600。没有放过「HEAD 里有、源文件不一样」。
  - 一个边角：在 HEAD 里、源文件相同、但工作区那一份被改过 → put() 仍回 0，不动工作区那一份；入库脚本的下一步 mk31 --write 会拦（试了：`AssertionError: ('reviews/review-1.md 入库之后被换掉了：入库时是 39fc9bdfd9946157，现在是 8dde3024e5cc9937', …)`，rc=1）。
  - 五个文档先退回 51523a64：`git show b76d0504:…/build-41.sh | grep -c 'checkout 51523a64'` → 1（301be4ee 那一版是 0）；重放一遍之后五个文档和提交里的逐字节相同（上面的 verify-r41.sh）。
  - strict 开关认正文：work/LOG.md 里「6 条都改掉」「更正（第四个提交）」两句话，在 51523a64 是 0 处、0 处，b76d0504 是 1、0，cd8975ed 是 1、1——第一次跑带 --strict-first，重跑不带，分得开。
- m31 重出：m31 的 patches/mk31.py 在 copy2 里干跑和 --write 都是「这一页和重出来的一样（124 行，46 个文件）」，--write 之后 `git status --porcelain` 是空的。reviews/review-1.md 和 /tmp/r39-run/keep/review41-1.md、和我上一轮的 /tmp/r41-review/review-1.md 逐字节相同（53 行；修改时间 07:04:06，和 work/LOG.md:3096 写的一致）；reviews/review41-1-prompt.md 和 keep/review41-1-prompt.md、/tmp/r41-run/review41-1-prompt.md 逐字节相同（26 行）。REV_SHA 记的 39fc9bdfd9946157、c66f381aecdb914e 和算出来的一样。README 的行数、文件数：301be4ee 是 116、40，b76d0504 是 122、44，cd8975ed 是 124、46，和 PR 正文一致。七个证据目录 `sha256sum -c` 都是 rc=0（m31 的 SHA256SUMS 45 行）。三个文档守卫 `37 passed in 2.26s`。
- work/LOG.md:3100「更正（第四个提交）」：哪一步（a 干跑 AssertionError）、在哪个提交的干净检出上跑出来的（b76d0504）、改成的顺序、「入库脚本的同一个毛病在第三个提交里就改了」，都对（见上）。
- PR 正文其余：提交表、「核对」四条里的数（116/40、122/44、124/46；各步的已改、新加、已有）、「没做的」（主工作区 1f3f874c、暂存 10 个文件；PR #29 是 OPEN；K-083 还在表里）都属实；「写它的时候没有在干净检出上先跑一遍就提交了」也属实——/tmp/r41-run 里 07:14 到 07:16:21（run-a3.sh 提交 b76d0504）之间没有核对输出。

## 没核的

- 全量、model_check、清单没有重跑（任务书不让；这两个提交也没动 scripts/、app/）。
- build-41.sh 整个脚本没有重跑（它会覆盖 /tmp/r41-run 下的 guard.txt、strict-b.txt 等）；只把 put() 单独拿出来试，「重放之后五个文档和提交里的一样」是用 verify-r41.sh 核的。
- b76d0504 那一遍 mk31 步骤当时的 rc=0 没有重放（运行目录里的脚本已经换版），只对了那一笔的 README 行数和文件数。
- 不阻塞第 3 条是我造出来的情形（垫片），作者自己的两遍没有碰到。
- 被删的三步版核对脚本确实没有留底——没有去找。
- 上一轮没核的仍然没核：clean-install、demo 七张截图的原件已经不在；「其余都是 DS-Bot 自己的界面」没有对着 0.4.7 原版逐项核。

结论：不阻塞通过
