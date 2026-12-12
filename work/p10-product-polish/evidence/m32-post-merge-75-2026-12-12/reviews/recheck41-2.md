复查 PR #75 的提交 df62f178（范围 cd8975ed..df62f178，14 个文件）：阻塞 0 条、不阻塞 2 条（一条在 PR 正文，一条是脚本里的一处注释）。检出 /tmp/bot-wt/r41-review 在 df62f178，审前、审后 `git status --porcelain` 都是空的；要跑的都在 /tmp/r41-review/copy3（git clone --shared 出来的独立一份，跑完也干净）里跑，/tmp/r41-run、/tmp/r39-run 只读、没改。上次的 4 条都改对了；verify-r41.sh 在 df62f178 的干净克隆上 PASS，「输出目录沿用、mk31 失败」现在报 FAIL。下面 m31 指 work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/。

## 阻塞

无。

## 不阻塞（2 条）

1. PR 正文（`gh pr view 75 --json body -q .body`）的排法错位：「提交」表里 df62f178（5/5）那一行排在 cd8975ed（4/4）前面（正文第 14、15 行），而 cd8975ed 那一行的复查栏写「处置在下一行」——它下面已经没有行，处置它的那一行在上面；「核对」里 df62f178 那条同样排在 cd8975ed 前面（第 38、39 行），cd8975ed 那条末尾的「没有在这两个提交上重跑」现在指不清（合并后已经是三个提交）。原因在 /tmp/r41-run/fix-pr2.py:13（新行接在 b76d0504 那一行后面）、:15、:19。填 __R3__ 时把 df62f178 那一行、那一条挪到 cd8975ed 后面，或者把「处置在下一行」改成「处置在 df62f178」。
2. m31 的 patches/build-41.sh:61 行尾两句注释叠在一起（`…连正文的开头一起认     # 第 40 轮也有「处置（第五个提交）」一段，认正文`）：改注释时旧的那句没删。只是注释，不影响执行。

## 核过的

- 范围：`git diff --stat cd8975ed df62f178` → 14 个文件，是 RELEASE-NOTES、AI-HALLUCINATION-LOG、work/LOG.md、PLAN 加 m31 的 10 个；scripts/、app/、m30 都没动；4 个新文件都是 100644，没有改权限的。
- 上次的 4 条：
  - (1) RELEASE-NOTES.md:5 现在是「定向（clone_source_test.py 整份 39 条加三个文档守卫 37 条）76 passed, 7 subtests」。在 copy3 里重跑：`clone_source_test.py` → `39 passed, 7 subtests passed in 2.50s`；三个文档守卫 → `37 passed in 2.26s`；39 + 37 = 76。
  - (2) m31 的 README.md:85 改成「拼脚本 build-docs.py 放在 /tmp/r41-run，不入库…（头上已经有这句自查就不再加）」；/tmp/r41-run/build-docs.py:23 确实是「已经有了就不加」；docs-r41c.py 只删了重复的那一句 assert（`git diff` 是 -1 行），它的输出没变：c 严跑仍是「已写 1 个文件；已改 0、新加 1、已有 0」（我重放出来的和 /tmp/r41-run/postmerge75-d/docs-r41c-strict.out 逐字节相同）。
  - (3) m31 的 patches/verify-r41.sh:14 一开始 `: > "$O/verify.out"`；:31–33 mk31 那一步把当遍的退出码和当遍那一行写进 line.txt，只查 line.txt。
  - (4) PR 正文第 29 行（「LOG、README 分开写；更新说明只写到分钟 06:17」）、第 31 行（「见下面『核对』的第三条」）都改了。
- verify-r41.sh（df62f178）在 copy3 的干净克隆上跑：八步都 rc=0（d 严跑「已写 4 个文件；已改 6、新加 4、已有 0」，d 干跑「已有 10」，其余七步和上一遍一样），`五个文档和提交里的逐字节相同`、`mk31 重出：rc=0；这一页和重出来的一样（136 行，50 个文件）`、`检出还原干净`、`VERIFY RESULT: PASS`；verify.out 和八份步骤输出跟 /tmp/r41-run/postmerge75-d/ 里的逐字节相同（cmp）。八步的期望写死在脚本里，和重放出来的一样。
- 垫片（/tmp/r41-review/shim/python3，只拦 mk31.py）：
  - [a] 新目录、mk31 被拦 → `mk31 重出：rc=1；shim: forced failure for mk31.py`、`VERIFY RESULT: FAIL`、rc=1。
  - [b] 沿用上一遍 PASS 留下的目录（verify.out 11 行）、mk31 被拦 → `VERIFY RESULT: FAIL`、rc=1；verify.out 里只有当遍的 11 行，没有上一遍的。
  - [c] 沿用目录、不拦 → PASS、rc=0；verify.out 11 行，和第一遍逐字节相同（README 第 133 行「输出目录可以沿用」属实）。
  - [d] 另一个垫片拦 d 的干跑 → `docs-r41d 再干跑：rc=1；…`、`VERIFY RESULT: FAIL`、rc=1。
- H-234、H-235（AI-HALLUCINATION-LOG.md:262、:263）：H-234「错在哪」是 RELEASE-NOTES.md:5 原来那句（上一轮已核），「怎么纠正」是现在的括注；H-235「错在哪」是上一轮垫片造出来的那个情形，「怎么纠正」就是上面 [a][b][c] 试出来的。主表 235 行，编号连到 235；分类 事实记错 42、结论下早了 27、判据写错 78、工具误用 80、误操作 8，加起来 235；第 15、17 行计数表是 42、78；版本行末尾是「只读审查之后一条，复查之后两条」。
- work/LOG.md：3102「复查」、3104「处置（第五个提交）」两段的说法和我上一轮的结论文件、和上面核到的一致；第 1 到 3100 行和 cd8975ed 逐字节相同（cmp），第 3080 行第 40 轮自己的「处置（第五个提交）」还在、没被改。
- m31 重出：patches/mk31.py 在 copy3 里干跑和 --write 都是「这一页和重出来的一样（136 行，50 个文件）」，--write 之后 `git status --porcelain` 是空的。reviews/recheck-1.md 和 /tmp/r39-run/keep/recheck41-1.md、和我上一轮的 /tmp/r41-review/recheck-1.md 逐字节相同；reviews/recheck41-1-prompt.md 和 keep/recheck41-1-prompt.md、/tmp/r41-run/recheck41-1-prompt.md 逐字节相同；REV_SHA 记的 de117f8d5af9cee8、30a4a22878da2515 和算出来的一样；原来四份 reviews 没动。README 第 91 行（第五个提交那一段）、第 105–113 行（复查一段）的事实都对。
- build-41.sh：新加的两行 put() 在 copy3 里试——源文件相同 → `已在（HEAD 里，相同）` rc=0，源文件不一样 → 拒绝 rc=1。d 这一步 strict 开关的键带正文：「`**处置（第五个提交）。** 4 条都改掉`」在 cd8975ed 的 work/LOG.md 里 0 处、df62f178 里 1 处；不带正文的那一句在 cd8975ed 里已经有 1 处（第 40 轮的），所以键必须带正文，第一次跑带 --strict-first、重跑不带，分得开。
- PLAN.md:126、RELEASE-NOTES.md:5–6 两条：写的都是「复查（recheck41-1，在 cd8975ed 上）不阻塞通过，阻塞 0 条、不阻塞 4 条，第五个提交处置」，属实。
- 三个文档守卫 `37 passed`；m1、m26 到 m31 七个证据目录 `sha256sum -c` 都是 rc=0（m31 的 SHA256SUMS 49 行）。
- PR 正文其余：df62f178 那一行、「核对」里那一条的数（八步、136 行 50 个文件、postmerge75-d）属实；「只读审查」三条的顺序对，__R3__ 留给这一次。

## 没核的

- 全量、model_check、清单没有重跑（任务书不让；这个提交也没动 scripts/、app/）。
- build-41.sh 整个脚本没有重跑（它会覆盖 /tmp/r41-run 下的 guard.txt、strict-*.txt）；只把 put() 单独拿出来试（第一次试的时候我把目标路径写错，在 copy3 里放错了两个文件，已删，copy3 干净）。
- H-234、H-235「为什么」那一栏是作者自己的解释，只能核到「和别处不矛盾」，没有独立的证据。
- 以前没核的仍然没核：clean-install、demo 七张截图的原件已经不在；「其余都是 DS-Bot 自己的界面」没有对着 0.4.7 原版逐项核。

结论：不阻塞通过
