通过——R1 已改到位（411f5e83 上 `bash scripts/tests/model_check_test.sh` pass=15 fail=0、rc=0），其余 17 条里 16 条改了、2 条（R16、R17）没改但写明了理由且写得基本如实。另有 9 条不阻塞的意见（N1–N9），都是说法和措辞，没有要改完才能合的。

对象：PR #63 的返修提交 411f5e83（父提交 dab2b29c，基线仍是 d8fb3a4a）。只读 worktree `/tmp/bot-wt/r33-recheck`。规矩同第一遍。

## 一、R1–R18 逐条

| 条 | 结论 | 在 411f5e83 上怎么核的 |
|---|---|---|
| R1 高 | 改到位 | `scripts/tests/model_check_test.sh:56` 期望串改成带空格的；头上跑：`pass=15 fail=0`、rc=0 |
| R2 中 | 改到位 | 四处都改成「从开始做算起」：`scripts/dsbot-provision/README.md:10`、`docs/product/ACCEPTANCE.md:13`、`work/p10-product-polish/PLAN.md:103`、`README.md:5`；根 README 的「3 分多钟」改成「约 3 分钟」。H-134 里「从下载算要各减 2 分 49 秒」对（13:34:58 → 13:37:47） |
| R3 中 | 改到位（守的还是关键词，见 N5） | 测试 6 → 14 条；29 项变异我在 411f5e83 上重跑全红（见第二节） |
| R4 中 | 改到位 | `PLAN.md:70` 改成「AC-3 最小版通过（第 28 轮，见 K-013），AC-10 部分通过…其余各项的复跑人仍是执行者本人」；对得上 `ACCEPTANCE.md:15`（AC-3「通过（最小版；只在 0.4.7 上）」）和 `KNOWN-ISSUES.md:11`（K-013「第 28 轮做了最小的一步」） |
| R5 中 | 改到位 | `docs-public/README.md:24` 加了 ⓪、`:26` 的 ② 换成和根 README 一样的话；两份一键块逐行比过，只剩注释（「记得 chmod +x」）和对齐空格的差别。`newcomer_docs_test.py:194-202` 钉住两份 README 里 ⓪ 都在 `"$APPIMAGE"` 之前 |
| R6 低 | 改到位 | 教程 `:137` 写成「侧栏展开时它在顶部的工具条上，侧栏收成窄条时它在窄条底部的图标里」；测试 `:47` 禁止再出现「它不在侧栏底部」（遗留见 N4） |
| R7 低 | 改到位 | m19 `README.md:50` 重写：出处改成界面给未答的 `ask_user` 卡片贴的标签，明写「『它那一遍没有调用提问工具』这一条没有核实」 |
| R8 低 | 改到位 | m19 `README.md:57` 改引 `work/LEARNINGS.md` 2026-11-01 那几行 |
| R9 低 | 改到位 | 教程 `:10`、`ACCEPTANCE.md:31`、`PLAN.md:103`、`docs-public/RELEASE-NOTES.md:5`/`:7`、m19 `README.md:3`/`:41` 都改成「10 个卡点（11 条建议）…编号的统一没改，记成 K-061」；「9 条改在教程里」数过是对的（第 1、2、3、4、5、6、8、10、11 条） |
| R10 低 | 改到位 | 文件清单改了（`README.md:89-91`），「改在哪」里的行号换成了节名（`:50`、`:52`、`:55`）；遗留见 N8 |
| R11 低 | 改到位 | `docs/product/AI-HALLUCINATION-LOG.md:5`「覆盖到 2026-12-10 下午…第 33 轮八条」 |
| R12 低 | 改到位 | `AI-HALLUCINATION-LOG.md:159`、`RELEASE-NOTES.md:10` 写「演示脚本（第 20 轮）是照教程抄的」；`work/LOG.md:1858` 的标题就是「第 20 轮：AC-8 计时版演示脚本」 |
| R13 低 | 改到位 | `ACCEPTANCE.md:32` ③ 写明「作者那几遍退出用调试接口…新人那一遍是按进程号结束进程…托盘菜单里的 Quit 没有验证」 |
| R14 低 | 改到位 | 教程 `:127`（面板那行「会变成」、权限「多出一行」）、`:163`（「照下面『想留在验证过的版本』第 1 条」，标题在 `:165`） |
| R15 低 | 改到位 | 教程 `:50` 改成 `pgrep -af 'squashfs-root/dsbo[t]'` 并解释了为什么；`newcomer_docs_test.py:160-164` 钉住 |
| R16 低 | 没改，写明理由 | m19 `README.md:103`、`work/LOG.md:2746`、`KNOWN-ISSUES.md:25`（K-055）。**写得如实**，数也对：`git grep -F '/home/lingxufeng/bot'`，去掉 .md/.txt/.json 和 3 个 `.sha256` 清单，正好 23 行、21 个文件（m11 的 `run-rest-049.sh` 和 m10 的 `t6.py` 各 2 行；本 PR 多的是 `m19/harness/setup.sh:5` 一行）。提醒一句：K-055 讲的是脚本里写死的路径；用户名还出现在 `report.md`、`prompt.md`、`cmdlog.txt`、`tdd-red.txt` 这些文字文件里，这次入库的 `reviews/review-1.md` 又带了 4 处（命令里的 `git -C /home/lingxufeng/bot`）——「记在 K-055」只覆盖脚本那一行 |
| R17 低 | 没改，写明理由 | m19 `README.md:39`、`:78`、`work/LOG.md:2746`。**大意如实**（明写「没有存档」「假家目录随后删除，无法重跑」），有两处说过头（N1、N2） |
| R18 低 | 改到位 | `ACCEPTANCE.md:22` 改成「整遍从头复跑过两遍」，复跑人「验收子代理两遍」。我回到 `m15-wait-window-2026-12-09/reviews/` 核了 40d34f9b 那一遍：`acceptance-2-verdict.md:5`（复验人 accept-r29，01:56–02:30）、`:11`「入库的验收清单在 40d34f9b 上从头跑了一遍：14 步都和期望一致」；`acceptance-2-run/summary.txt`（repo 40d34f9b、dirty 0、一致 14、不一致 0）；`reviews/README.md:10`。707b6720 那一遍同前（`acceptance-3-verdict.md:4`、`:16`，`acceptance-3-run/summary.txt` 一致 14、不一致 0）。`PLAN.md:70`、`:103` 的「两遍」也对。（acceptance-1 是 12 步、4 步不过，不算。） |

## 二、我自己跑的

- `python3 -m pytest -q -p no:cacheprovider scripts/tests/newcomer_docs_test.py scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py` → `30 passed in 1.60s`（14 + 11 + 5），rc=0。
- `bash scripts/tests/model_check_test.sh` → `pass=15 fail=0`，rc=0。
- `pytest --collect-only scripts/tests` → `323 tests collected`；逐文件条数和 `ACCEPTANCE.md:95` 那一行一致（`newcomer_docs_test.py` 14 条，其余不变）。
- m19 的 `sha256sum -c SHA256SUMS`：40 项全 OK；目录里除清单本身外 40 个文件都在清单里（新入库 6 个：`checks/verify.sh`、`reviews/` 下 5 个）。
- 幻觉日志：主表 136 行，编号 1–136 无空号；五类 事实记错 18 / 结论下早了 20 / 判据写错 49 / 工具误用 46 / 误操作 3 = 136；第 33 轮八条（H-129 到 H-136）。H-133 到 H-136 四行都是 8 格，和表头对得上。
- `reviews/review-1.md` 和我第一份报告逐字节相同（204 行、24647 字节）；`reviews/mutate-reviewer.py` 和我的 `mutate.py` 相同（cmp）。
- 变异：
  - 把作者的 `reviews/mutate-after.py` 拷一份、只把仓库路径从 `/tmp/bot-wt/r33` 改成我的 worktree，在 411f5e83 上原样重跑：**29 项变红 29、存活 0、出错 0**；A29 是 newcomer 测试 14 passed、`model_check_test.sh` pass=14 fail=1；跑完 `git status --short` 0 行。
  - 我另做 12 项「意思错了、关键词还在」的变异（`/tmp/r33-review/recheck_mut2.py`），10 项存活，见 N5。
- 对 `reviews/mutate-after.py` 和 `mutation-after.txt` 的判断：我 R3 表里的 17 项（M1–M17）一一都有对应（A1–A29 里），没有漏；没有自欺的地方——A29 明写 newcomer 测试不抓、是 `model_check_test.sh` 抓的；每项按字节快照还原并核 sha256；输出末行 `git status：'11'` 是当时工作区里 11 个没提交的改动，不是残留。

## 三、不阻塞的意见

- **N1 低　把我的做法说过头了。** m19 `README.md:39`「只读审查者后来对入库的文件做了模式扫描、**逐个看了文本**和三张截图」。我对文本做的是 diff 新增行的模式扫描加 m19 全部文本文件的启发式扫描（15 个候选都是路径和测试名）；全文读过的只有 README、report、cmdlog、prompt、tdd-red、pytest、provision-out、checks 两个脚本和 harness 两个准备脚本，`patches/`、`ui.mjs`、`dt`、`ui`、`newcomer-mytools/` 没有逐个读（第一份报告「没有核对的东西」里写了）。建议改成「做了模式扫描和启发式扫描、读了主要几份，三张截图逐张看过」。
- **N2 低　「没有 key」说成了事实。** `work/LOG.md:2743`、m19 `README.md:104` 写「入库的文件里没有 key、token 或带 token 的地址」。我的结论是「没有发现，不能按值查」；`README.md:39` 的写法（「没有发现 key…它按规矩不能按值查」）才是对的。
- **N3 低　「18 条全部处理」。** `docs-public/RELEASE-NOTES.md:11`、`work/LOG.md:2743`、m19 `README.md:99`、PR 正文第 12 行。R16、R17 没有改，只是写明；`RELEASE-NOTES.md:11` 把它们归进「说法和出处的更正」不对。建议写「16 条改了，2 条写明理由没改」。
- **N4 低　`RELEASE-NOTES.md:7` 仍写「『New…』是侧栏顶部的 ＋ 图标按钮，不在侧栏底部」**，和改过的教程 `:137` 不一致；`scripts/tests/newcomer_docs_test.py:41` 的 docstring 也还是这句，而同一条测试 `:47` 禁止教程里出现它。
- **N5 低　测试守的是关键词，不是意思。** 我做的 12 项里 10 项存活（跑的是 newcomer + 文档表格 + 校验和三个文件，基线 30 passed）：
  - 教程 `:10`「装好 10 分 43 秒」和「健康检查通过 14 分 20 秒」对调 → 存活
  - `ACCEPTANCE.md:13`、`PLAN.md:103` 写回「从下载 AppImage 算起」→ 存活（R2 的四处里这两处没有测试）
  - 根 README `:5`「约 3 分钟」改「约 30 分钟」、「大约 15 分钟」改「大约 50 分钟」→ 存活
  - 教程 `:137` 窄条态写成「窄条顶部的图标里」→ 存活
  - 教程 `:144`、演示脚本 `:106` 把标记写成「Paused」→ 存活
  - `docs-public/README.md:26` 的 ② 换回环境变量给法 → 存活（`newcomer_docs_test.py:194-202` 只钉 ⓪）
  - 教程 `:10`「9 条改在这一页」改「11 条」→ 存活
  - 只有 `kill -TERM` 改 `kill -9` 被抓住。
  不要求都补；至少把 `ACCEPTANCE.md:13`、`PLAN.md:103` 和发布树的 ② 纳入。各处「钉住这些写法」的说法（`ACCEPTANCE.md:31`、m19 `README.md:59`）是真的，只是钉到关键词这一层。
- **N6 低　`m19/checks/verify.sh`**：`:2` 笔误「新新手」；`:7` 写死了开发机当时的一个进程号 `203083`；m19 `README.md:39` 说它是「当时跑的脚本」——我没法核实它是不是 14:01 跑的那一份原件（输出没存档，入库时间看不出）。我没有跑它（它读 `key.txt`）。
- **N7 低　`reviews/mutation-after.txt` 的 A22** 名叫「三个用时写错」，实际只把「10 分 43 秒」改成了「7 分 54 秒」。
- **N8 低　m19 `README.md:91`** 列了 `reviews/` 的四个文件，漏了 `pytest-after-fix.txt`（`work/LOG.md:2749` 提到了它）。
- **N9 低（顺带发现，不是这个 PR 带进来的）** `docs/product/AI-HALLUCINATION-LOG.md:111` 的 H-83，第 7 格里有一个没转义的竖线（「不许 `| true`」），按 GFM 会把这一格切成三格、后面的格子错位。我第一份报告写「132 行全是 8 格」是按「 | 」切的，没发现它，在此更正。

## 四、这一版新写的说法，核对结果

- 计时起点四处：对（见 R2）。m19 `README.md:3`、`ACCEPTANCE.md:31`、`RELEASE-NOTES.md:8`、`work/LOG.md:2708` 原来的「从开始算」没动，对。
- AC-10「两遍」和证据栏：对（见 R18）。`ACCEPTANCE.md:22`「跑的那个子代理没留结论，接手的验收子代理核对记录后署名」对（`acceptance-3-verdict.md:4`：accept-r29 复验到一半上下文用完）。
- `PLAN.md:70`：对（见 R4）。
- `docs-public/README.md` 的 ⓪ 和 ②：对（见 R5）。
- K-055「23 行、21 个文件」：对（见 R16）。
- 幻觉日志 136 条、五类 18/20/49/46/3：对。`RELEASE-NOTES.md:10`「新增 H-129 到 H-136（共 136 条）」对。
- `RELEASE-NOTES.md:11`（只读审查与返修那一节）：时刻 14:25–14:53、「不通过——1 条要改完才能合」「4 条中等、13 条轻微」「15 过 0 败」「6 → 14 条」「29 项全部变红」都对；「18 条全部处理」见 N3。
- m19 README 更正过的说法：Waiting 的出处（`:50`，对）；pkill 的来历（`:57`，对，`LEARNINGS.md:34-37`）；文件清单（`:89-91`，对，N8 的遗漏除外）；最后一节（`:97-104`）除了 N1–N3 都对。`:59`「只读审查者做了 17 项变异，这 6 条只抓住 4 项…返修后补到 14 条，29 项变异全部变红」对。
- `newcomer_docs_test.py` 新增的 8 条我都读了，断言和教程、演示脚本、两份 README 的现有文字对得上；`model_check_test.sh:56` 的新期望串和 `model-check.sh:51-52` 的两种输出一致。
- diff 范围：411f5e83 一共 20 个文件，产品代码只有 `scripts/tests/model_check_test.sh` 一行期望串；`app/` 没动。
- 没有残留的旧数字：文档里剩下的「315」都是历史叙述（H-133、`work/LOG.md:2724`/`:2728`、m19 `README.md:89`）。

## 五、做了什么、没核对什么

做了：建 `/tmp/bot-wt/r33-recheck`（411f5e83）；读 411f5e83 相对 dab2b29c 的全部 diff；跑第二节的命令；重跑作者的 29 项变异并自做 12 项；回 m15 的 reviews/ 读三份结论的开头和三份 summary.txt；数 K-055、幻觉日志、m19 的清单；比两份一键块；`gh pr view 63` 看正文里的数。过程文件在 `/tmp/r33-review/`：`recheck.md`（本文件）、`recheck_mut1.py`、`recheck_mut2.py`、`recheck_chk*.py`、`mutate-after-on-411f.py`、`mct_recheck.txt`。

没核对：
- 全量 pytest 没跑（规定不许）：「323 passed in 186.13s」只核了 `reviews/pytest-after-fix.txt` 和收集到的条数。
- 没启动 DS-Bot；没读 `/tmp/r33-newcomer` 和任何凭证（`checks/verify.sh` 也没跑）。
- `checks/verify.sh` 是不是当时的原件、作者事后核对的几项是否做过，都无法核实。
- 15:09:01 全量测试结束到 15:10 提交之间有没有再改文档，没法从 git 看出来；只查了没有测试读 `work/LOG.md` 和 m19 的 README。
- K-055 的口径是按路径里不含 `/archive/`、文件不是 .md/.txt/.json/.sha256 来的；作者若另有口径，数会不同。
- PR 正文只看了和数字有关的几行。
- 我自己的 12 项变异里有一项（建群先点 Recorder-A）因为锚点没对上没有跑成，不计。

## 六、收尾

- 2026-12-10 15:19:45 执行 `git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r33-recheck`，rc=0（删之前 `git status --porcelain` 0 行）；`git worktree list` 里已没有它，`/tmp/bot-wt/` 下只剩 `r33`。
- `/tmp/bot-wt/r33`（现在在 411f5e83，`git status --porcelain` 0 行）和主工作区（main d8fb3a4a）没碰过；没 push、没改 PR、没启动 DS-Bot、没读 `/tmp/r33-newcomer` 和任何凭证。
