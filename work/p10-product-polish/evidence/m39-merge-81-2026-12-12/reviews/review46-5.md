通过；阻塞 0 条、不阻塞 5 条。

核对对象：提交 eca93cbc（e1f4c624..eca93cbc，17 个文件：m38 里 11 个、文档 6 个）。只读检出 /tmp/bot-wt/r47-review 审前审后 `git status --porcelain` 都是 0 行，HEAD eca93cbc；会写文件的操作都在 /tmp/r45-review/r46-5/clone（--shared，eca93cbc）里做，做完 status 0 行。行号都是 eca93cbc 里的。

## 一、核过的

**十条的处置：十条都照说的改了。**
- ① work/LOG.md:3214 现在是「证据目录里 97 个，六个文档 6 个，`work/` 下四份 4 个」。根因也改了：m38/patches/docs-r46a.py:144 改成 `NALL, NEV, ND, NW, NT = …`，加了断言 `(ND, NW, NT) == (6, 4, 1)` 和四类之和等于总数。
- ② work/p10-product-polish/PLAN.md:120 是「- [ ] 主工作区快进到 PR #81 的合并提交…」，没有打勾，目标还是 PR #81；docs-r46a.py 里这一段的逻辑不再换勾选框，并断言它是 `- [ ] `。和 HANDOFF.md:22、:115、m38 README:57、RELEASE-NOTES.md:6 一致。
- ③ m38 README:7、:35 都是 `4eedec91`（mk38.py:157、:185）。只剩 mk38.py:4 的说明里还有一处（第三节第 1 条）。
- ④ work/LOG.md:3216 改成「依据是这一回的改动范围：…（m38 第 3 节）」。
- ⑤ work/LOG.md:3218 末句改成「那一遍的读数只写进 PR 正文和给用户的状态」。
- ⑥ docs/product/ACCEPTANCE.md:5「（」「）」各 3 个，句末是「…见第 3 节 pytest 那一行。」。
- ⑦ m38 README:31（2b 节末尾）点出原件抬头把 `8ddf36e5` 写成「第二个提交」、实为第三个、原件不改；和 premerge/pytest.txt:1、patches/pre-merge-80c.sh:24、:2 对得上。
- ⑧ work/HANDOFF.md:113 改成「收完 PR #80：已做完（…）；接着是收完收尾那一笔 PR #81…」。
- ⑨ 阶段报告 :38「PR #74 到 #80 七次合并后的回测都通过，最近一次 `7ef6e23e` 上…（m38 的 driver.out）」「最近三次合并后没有重跑」、:89「之后三次合并没有重跑」；:6 的更正段补了一句。
- ⑩ m38/patches/pre-merge-81.sh:4 改成「只动证据和文档（外加顺手改的阶段报告、交接）…先核相对 7ef6e23e 的改动」，:20 的「六个文档、六个文档」去重。

**新加的三处**
- work/LOG.md:3220「第四次核对」一段：74 行、sha16 79d5418b4c52c4fe、通过／阻塞 0 条／不阻塞 10 条（新错 7、残留 3）、它核过的六件、十条的处置，都和入库的 reviews/review46-4.md 一致；入库的那份和我写的 /tmp/r45-review/review46-4.md sha256 相同。
- m38 README:50-52 的 4b 节：任务书 23 行、sha16 c653c5c86c846fb1（和 /tmp/r46-run/review46-4-prompt.md 相同），其余同上。
- 幻觉日志：H-1 到 H-305 连续 305 行；按类数是 事实记错 77、工具误用 100（另三类 27、93、8 没变），和表头 :15、:18 相同；版本行加了「第四次核对 review46-4 之后三条」。H-303（第 1、3 条）、H-304（第 2、6、8、9、10 条，归「工具误用」）、H-305（第 4、5、7 条）的事实格、纠正格都和树对得上。H-303 的「在哪」一格有一处不准（第三节第 2 条）。

**重出和核对**
- mk38.py 只比对 rc=0「这一页和重出来的一样（108 行，33 个文件）」；mk37.py 只比对 rc=0（188 行，71 个文件）。跑完 status 0 行。
- verify-r46.sh 在干净克隆里 rc=0，`VERIFY RESULT: PASS`：docs-r46a 严跑「已改 22、新加 4、已有 0」、干跑「已有 26」（期望值跟着改了），其余各步和上次一样；49 个带清单的目录 0 个不过；还原干净。
- 我自己又重放了一遍：六个文档退回 ba8a23b7、三份退回 0a080610，跑完 docs-r45b.py、docs-r45c.py 九个文件和 8ddf36e5 相同（0 个不同），再跑 docs-r46a.py 和 eca93cbc 相同。
- 守卫那一条 `5 passed in 0.22s`（只读检出里，前后 status 0 行）。m38 的清单 33 条对 33 个文件，rc=0。
- m38 这一笔动过的九份（docs-r46a.py、mk38.py、verify-r46.sh、pre-merge-81.sh、build-57.sh、msg-r46b.txt、patch-2.py、review46-4.md、review46-4-prompt.md）和 /tmp/r46-run 的原件 sha256 相同；msg-r46b.txt 和提交说明相同。
- 范围和凭证：17 个文件都在 m38 和六个文档里；`git diff --name-only 7ef6e23e eca93cbc -- scripts app` 是空。新增的 355 行凭证扫描 0 命中（唯一命中的是我上次报告里列扫描词的那一句），没有 URL。

## 二、没核的
- 全量 pytest、model_check、另三个守卫文件、验收清单、演示、20 单元：没跑（任务书不让）。
- 「上一位审查者这次上下文用满了、没有看完」（m38 README:52）：没法核。
- H-303 到 H-305 里「为什么错」「怎么发现」两格是自述；这个提交自己的合并前整遍（提交之后才跑）没看。
- patch-2.py、build-57.sh 只看了头尾和它们同上一份的差异（build-57.sh 和 build-56.sh 差 4 行），没有逐行读。

## 三、改出新错的 / 残留的（不阻塞 5 条，都是小处）

**1（③ 没改完）m38/patches/mk38.py:4。** 说明里还写「清单在 f095e31f 上跑过两遍（m35）」；README 里两处已经是 4eedec91。核法：`sed -n 4p`；全树 `git grep` 这一句只剩这一处。

**2（新错，一格）docs/product/AI-HALLUCINATION-LOG.md:331（H-303 的「在哪」）。** 写「m38 的 README 第 1、3 节」。第一处其实在 m38 README:7，是开头「一句话结论」的第 3 点，不在第 1 节（第 1 节是「合并」）；第二处 README:35 是第 3 节。核法：读 m38 README 的标题行和 :7。

**3（残留）阶段报告 :38、:89。** 次数改成三次了，引的段落还是 PR #78（`work/LOG.md:3178`）、PR #79（`:3196`）的；PR #80 那一段 `work/LOG.md:3216` 没引。核法：读 LOG 这几行的开头。

**4（⑩ 改了一半）m38/patches/pre-merge-81.sh:20。** 提示句去重了，但还是没提 :19 的 grep 实际放行的 `scripts/tests/evidence_readme_sources_test.py`、`work/LEARNINGS.md`、`T28b.md`——这三样要是动了，`$NCRIT` 仍是 0。这一笔没动它们（改动名单里没有），数不受影响。核法：读 :19、:20，对改动名单。

**5（脚本里的旧话）m38/patches/build-57.sh:17、docs-r46a.py:270。** build-57.sh:17 的注释还是「HEAD 是 PR #80 的合并提交」，下一行要求的是 e1f4c624；docs-r46a.py:270 的备注写「交接 §6：待办第 1 条跟上」，待办顺序是 HANDOFF 的第 4 节（:109），第 6 节是「不要做的事」（:137）。两处只在脚本和它的输出里，不进文档。核法：读这几行。
