# recheck-4 — PR #70 (p10-r38-clone-source) 第四次复核笔记（review-r38b）

状态：已审完。结论在文末（通过；必改 0 条，不阻塞 5 条）。

- 对象：e7ef6275..b33d3703（第三次复核之后新增的部分）
- 检出：/tmp/bot-wt/r38-review5（游离）；输出 /tmp/r38-review4-out
- 不跑：全量 pytest、清单整遍、20 单元

## 过程记录


### 步骤 2–9（摘要）
- 基线实跑（b33d3703，隔离 HOME/TMPDIR）：九个测试文件 165 passed, 7 subtests passed in 13.98s（多出的 5 条是 goto_team 的），rc=0；model_check pass=15 fail=0。输出 /tmp/r38-review4-out/baseline-and-mut4.txt。
- goto_team 的改法（gui-footprint-check.sh:81-82）：找「第一行正好是 Team」的可见钮，取页面顺序里最后一个（`all[all.length - 1]`），点它的中心；等标题（10 × 0.5 秒），没切过去再点，最多 3 轮。
- 三条旧测试原来恒真的地方现在钉住了（都是原文断言）：成功条件 `return h.some(t => t === "Team") ? "team" : "no"`；中心坐标 `Math.round(r.x + r.width / 2) + " " + Math.round(r.y + r.height / 2)`；`for i in 1 2 3; do`、恰好一处 `for _ in $(seq 1 10); do T=`、恰好一处 `sleep 0.5`。行为那三条也补了读标题的次数：慢切换 polls=7、重点 polls=11、放弃 polls=30。我上一轮活的 G07、G09、G10 现在都红（作者的 on-a592d613-mut3.txt、on-a592d613-mut3b.txt；我在 b33d3703 上重跑 mut3b：G09 红 1 条、G10 红 3 条）。
- 作者重做的 G01、G02、G05（patches/mutate-r38f.py:13-15；mutations/on-a592d613-mut3-redo.txt）：改法和我原来的意思一样（3 轮改 5 轮；`=== "Team"` 改 `startsWith("Team")`；去掉按第一行比），3 项都红。我的 15 项在 a592d613 上是 11 红、0 活、4 跳过（W04、G01、G02、G05 的锚点对不上），和入库记录一致。
- 我新做的 10 项（/tmp/r38-review2/mut4.py，输出 /tmp/r38-review4-out/mut4-on-b33d3703.txt）：6 红、2 活、2 项我的锚点没对上。
  - 红：改回取第一个（H01）、钮找不到时乱点（H05）、每轮 20 次（H07）、坐标取左上角（H08）、第一行改成包含（H09）、标题改成包含（H10）。
  - 活：找钮时不看可见（H02）、找标题只看 h1（H03）。
  - 没结论：标题不看可见（H04，锚点 0 处）、每次等 5 秒（H06，锚点 2 处——脚本里别处也有 sleep 0.5；test_the_waits_are_pinned 数的是 goto_team 里恰好一处，应该会红）。
- 第八遍（rerun-accept-8/）：第 2 步 rc=1，A4 FAIL: marker not written in 180s；逐会话诊断只有 Chief 的一个会话：marker_calls 是空的、orchestration 只有 list_bots、tools 里只有 list_bots / list_capabilities / list_connectors / list_secrets / plugin_manager，reason=no-marker-call；A4.1 打的是「读不到……no-such-work（协调库里没有 W1 这件委派）」——这一行第一次在真的清单里出现。汇总 6 一致 1 不一致，02b 到 07 没跑，accept rc=1；原样入库。
- 第九遍（rerun-accept-9/）：14 步一致，accept rc=0，清单 19:17:35–19:39:14。
- 数：全量 455 passed（on-a592d613-pytest.txt 216.66s、-pytest-2.txt 215.68s；清单里 217.65s、216.86s）；README「共 805 个文件…（806 行）」，实数 807 个文件、806 行；假令牌那一句「别的 9 个文件里还有 14 行……本页自己有 1 行」，实数 10 个文件 15 行，逐个文件对得上；文档里没有占位。
- 扫描（e7ef6275..b33d3703 新增 2706 行、127 个文本文件；png 38 张）：没有密钥、没有带密码的地址；邮箱只有 git@github.com 和那个假令牌；IP 只有 127.0.0.1；/home/lingxufeng 只在 patches/mk26e.py（2 行）、reviews/recheck-3.md（1）、reviews/recheck3-prompt.md（1）。
- 表：README、KNOWN-ISSUES、ACCEPTANCE、RELEASE-NOTES、work/LOG.md 的表列数都对；PLAN.md:69 和 AI-HALLUCINATION-LOG.md:271 两行不对（见结论）。
- 我第三次复核的记录入库是原样（reviews/recheck-3.md、recheck-3-mut*.py 和我的文件逐字节相同；recheck-3-out/ 里 mut2、mut2b、mut3、tests-baseline 相同；mut3b-on-e7ef6275.txt 是 e7ef6275 上的那一份，我这次在 b33d3703 上的重跑另存在 /tmp/r38-review4/out/mut3b-on-b33d3703.txt）。

---

## 结论（第四次复核；对象 e7ef6275..b33d3703，分支头 b33d3703）

**通过。必改 0 条，不阻塞 5 条。** 两个提交都没碰产品代码、安装器、教程（a592d613：goto_team 取最后一个同名的钮、测试 3 → 8 条；b33d3703：文档和证据）。上一轮 7 条：第 1、2、4、5、6、7 条到位，第 3 条的说明对了但时间窗又写错了（见下面第 1 条）。goto_team 原来恒真的三处现在都钉住了，作者重做的三项改法对、都红。第八遍第 2 步不过的诊断站得住，原样入库。

### 不阻塞的 5 条

1. **第六遍清单的时间窗，两份文档各写错一个**。README.md:463 写「清单 17:41:50–17:51:27」，work/LOG.md 第六遍那一段写「清单 17:51:27–17:51:27」。实际是 17:31:19–17:51:27（rerun-accept-6/out/01-pytest.txt 的 start 17:31:19；rerun-6-driver.out「全量那一段 rc=0 17:31:19」；14 步用时合计 20 分 03 秒）。这和我上一轮第 3 条的说明（README.md:463、:644：那一段和第六遍的清单同时在跑，数到的 Xvfb、应用、引擎是清单那边的）对不上：按 17:41:50 起算，那一刻清单还在第一步 pytest，没有应用可数；按 17:31:19 起算，17:41:50 正在第 6 步前后（05 在 17:38:52–17:41:27，07 在 17:43:02 开始），说明才成立。
2. **README.md:521「它的补做 4 项在 a592d613 上：[2, 2, 0, 0]」对不上记录**。入库的 mutations/on-a592d613-mut3b.txt 只有两行：G09（1 failed）、G10（3 failed）；G11、G12 的锚点因为写法变了被跳过（我的脚本只把变红、存活打到屏幕上，跳过的只写进输出文件）。方括号里那四个数和记录对不上，也没说 G11、G12 没有重跑。我在 b33d3703 上重跑是同样的结果。
3. **PLAN.md:69 是坏行**：那一行结尾的竖线后面又接了一句「第六遍清单第 7 步不过之后又新增 K-082（判据脚本自己的毛病，当天修了）。」，三列的表里这一行成了四格。e7ef6275 时就是这样，这次没改。
4. **AI-HALLUCINATION-LOG.md:271 是坏行**：代码片段里的竖线（`( |$)`）没有转义，三列的表里这一行是五格。以前就有，不是这次加的；要写成 `\|`。
5. **goto_team 还没钉住的和没试过的**：
   - 没钉住：找钮时不看可见（H02）、找标题的范围缩小成只看 h1（H03）都照样过——两条表达式里除了被断言的那一小段，其余部分没钉；标题那一段去掉「可见」是同一类（H04，我的锚点没对上，没有结论）。
   - 测试的假探针把读标题的次数写在 /tmp/ui-footprint-goto-team-polls.$$（scripts/tests/ui_footprint_goto_team_test.py:16），不看 TMPDIR；正常结束会删，被打断会在 /tmp 留一个文件。
   - 成员正好叫「Team」：现在取页面顺序里最后一个同名的钮，侧栏排在设置窗之前（k082-diag/diag.txt 的左栏各钮列表），不会先点到侧栏。剩一种没试过：设置窗要是重新开在 Team 页上，页里名叫「Team」的成员行排在左栏那一项之后，会被取到——要成员正好叫 Team 才会撞上；没有对着真的界面试。

### 核过没问题的

- **上一轮 7 条的处置**：1（README.md:626、628、639 改成 6e5d3d69，d5ed77e4 上 15 红、e95721d1 上 16 红）✓；2（第六、七、八、九遍的表都是「rc=…，一致；RESULT 行」加用时）✓；4（「## 截图」在 :563）✓；5（RELEASE-NOTES 里「：；」「。；」没有了）✓；6（提交 a592d613）✓；7（README.md:488 写明那三遍带着没提交的改动）✓；3 的说明对、时间窗错（第 1 条）。
- **第八遍的诊断**：逐会话诊断支持「这一次模型在 180 秒里没把第一件活派出去」；a592d613 没碰第 2 步的脚本；K-019 那一行如实写「是另一种」。「本轮 9 遍里 1 次」对：编号的 9 遍都走到了第 2 步，停在第一步的那一遍没有编号。
- **第八遍原样入库**：02-fresh-boot.txt 里 FAIL、逐会话诊断、A4.1 那一行都在；汇总 6 一致 1 不一致；README 的表照写 rc=1 不一致。
- **第九遍**：14 步一致，核对两行都是 a592d613（rerun-accept-9/summary.txt）。
- **数**：见上面摘要；README.md:519 的「1 failed, 7 passed」「69 passed」「40 passed」和 tdd/red-15、green-15、guard-after-t 一致。
- **凭证和个人路径**：见上面摘要。

### 没核的

- 全量、清单、20 单元：只看了入库的输出。
- 新收的 38 张截图这次一张没看。
- 「取最后一个同名的钮」没有对着真的界面试，只有静态断言和假的探针。

