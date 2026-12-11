PR #68（分支 p10-r37-criteria-residue，仓库 CrepuscularIRIS/Hivebot，公开仓；基线 main = a16da02c）在合并前已经走过一遍只读审查——就是你 04:04–04:45 审 `6a1b916f` 的那一遍（通过，必改 0 条、不阻塞 11 条）。现在要你复核返修。只读，不改任何东西、不启动 DS-Bot。只找真问题，每条意见带文件和行号、附证据。请用中文写结论。

先自己建一个只读的检出：`git -C /home/lingxufeng/bot fetch origin` 之后 `git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r37-recheck 5a7a836b`（审完 `git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r37-recheck`）。不要碰 /tmp/bot-wt/r37d、r37f、r37h，主工作区里没提交的改动，/tmp/bot-r37-*，和任何凭证文件（app/ui/.env 不读）。/tmp/r37-review 是你自己的目录，可以接着用。**一开始就建 /tmp/r37-review/recheck.md，每一步都往里写**（上下文用完也要留下结论）。

（说明：你 04:04 建检出时 `git worktree list` 里的 r37m、r37n、r37p、r37q，是我 04:02–04:05 在各自跑完之后删的，不是别人。你第 10 条说的空目录 `origin/` 我已经删了。）

## 要你复核的范围
- 提交区间 `6a1b916f..5a7a836b`，三个提交：`3a851ca0`（判据三处小修 + 补五处测试缺口）、`87661a7b`（文档和证据）、`5a7a836b`（全量测试输出入库）。
- 你那 11 条不阻塞的意见的处置表，在 `work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/README.md` 的「只读审查（合并前，04:04–04:45）与返修」一节。

## 请核这些（每条写明你实际做了什么、看到了什么；没核的就说没核）
1. **11 条是不是都按处置表说的改了、改得对不对**：逐条到文件里核。第 4、11 条是「没改、只记下」（K-078；入库的 `mutate-r37.py` 那一版补不回来），看记得对不对。
2. **`3a851ca0` 改的判据**：`scripts/lib/page-wait.sh`（探针自己退出 1 时回 125）、`gui-footprint-check.sh`（等菜单 8 秒）、`soak.mjs`（没做成那一步先把旧的 launcher 清掉、把引擎拉起来；轮转前 `waitQuiet` 的结果有人接）。有没有带进新的空过、永远等不到、或者误报；返回 125 会不会和 `ui-probe.mjs` 自己的退出码撞上；清旧 launcher 那一步会不会误杀别的东西。
3. **新补的测试守不守得住**：你那 5 项存活的变异（A3、B8、C4、D4、E3）现在变不变红——请在你自己的检出上重做这 5 项（按字节还原）；另外再想至少 6 项新的变异，重点放在这次改的三处上。入库的 `m24/mutations/on-3a851ca0-mut-*.txt`（新的一批 F01–F16，和老五份在 `3a851ca0` 上的重跑）可不可信；老批次里有 3 项「锚点过期跳过」，作者说对应的新写法是 F09、F16、F15——对不对。你可以跑这几个测试文件和 `bash scripts/tests/model_check_test.sh`（都很快）：page_wait_test.py、soak_wait_test.py、verdict_library_test.py。**不要跑全量 pytest，不要跑 wait_window_test.py。**
4. **返修之后的重跑（都是作者做的）**：入库清单第 07 步单独重跑 3 遍（`m24/rerun4/foot*`）、20 单元（`m24/rerun4/soak/`）。文档里的说法和入库文件对不对得上；20 单元里那一次「轮转第 1 次没成：bot/refused」说明什么（等 Chief 空下来的那一步并没有超时）。
5. **文档和计数**：已知缺陷 77 条（最大 K-078）、幻觉日志 184 条（五类合计）、验收表 pytest 行 390 且逐文件条数和 collect-only 一致、PLAN、RELEASE-NOTES 最上一节、work/LOG.md 第 37 轮那一节新加的几段、五个证据页（m1、m3、m21、m22、m23）的「第 37 轮补记」。还有没有前后不一致的，或者同一句在别处没改的。RELEASE-NOTES 和 work/LOG.md 里留着 `@@REVIEW@@`、`@@REVIEW_LOG@@` 两个占位（等你的复核结论之后才填），不算错。
6. **不该进公开仓的东西**：对 `6a1b916f..5a7a836b` 新增的行做模式扫描；`m24/reviews/` 是你自己的记录，也扫一遍（用户名、本机路径之外的东西）。
7. **新错**：这一轮返修新写的文字、脚本、补丁（`m24/patches/fix-f*.py`、`docs-r37f*.py`、`readme24-r2.py`、`mutate-r37f.py`、`rerun07-f.sh`、`soak-f.sh`、`rerun-f.sh`、`mut-f.sh`）里有没有错；H-174 到 H-184 的说法和它引的出处对不对得上。

## 结论怎么写
开头一段：**通过 / 不通过**（不通过要写清哪几条必须改完才能合），然后是必改的（每条带文件、行号、证据）、不阻塞的、你核过没问题的、你没核的。不确定的写成不确定。审完删掉 /tmp/bot-wt/r37-recheck，并在最后的回复里给出结论全文（至少：通过还是不通过、必改几条、不阻塞几条、/tmp/r37-review/recheck.md 的路径）。
