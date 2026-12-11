# m22 · 两处会让判据误报的竞态（K-067、K-068）：查清、修掉、重跑

**一句话结论**：第 35 轮留下的两处判据毛病都查清了，都在判据脚本里——不是环境差异，也不是产品不稳。修掉之后作者在 `b73afb84` 上重跑：20 单元 20/20，612.2 秒，引擎启动 4 次、会话段轮转 3 次；暖场 17.2 秒回了 PONG；正常单元的结果文件 6.0 到 18.0 秒落盘、中位数 8.0 秒；单元总耗时 8.2 到 28.4 秒、中位数 14.3 秒（脚本自己印的「耗时中位数 12.3 秒」是按时间顺序取的中间一个，它的中位数不排序，K-069；这几个数是只读审查者用 `soak.json` 复算的）；正常退出后 worker 自己续跑，56.6 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（60.1 秒、52.0 秒文件落盘）；演示 3 遍 3 遍全过（189.5、157.5、155.5 秒，从开始到结束 516.8 秒）。第一版有两处错，重跑时暴露，已更正（见「出过的错」）。这一版还没有请人审。

## 怎么查清的

| 毛病 | 读到的 | 结论 |
|---|---|---|
| K-067：20 单元的暖场 | 第 35 轮第二次重跑的输出（`m21` 的 `rerun/soak.out`）：20:16:58 列出 Bot 名单，20:17:32 判 FAIL——发话后 34 秒就判了「Chief 90 秒内没有回 PONG」。`soak.mjs` 的 `waitReplied`：轮次号比起点大、连着三次读到空闲就收工。DS-Bot 0.4.7 的 `parts.js`：轮次号在一轮开始时就前进，会话尾（`fillTail`）是异步从记录里加载的；`channel.js` 的 `botTailOf` 把两处合在一起放在 bot 条目上 | 是提前收工：Chief 还没开口，轮次号已经变了，末条还是上一句。第 35 轮说的「先只改 DSH_PROFILE 做对照」是多余的（`soak.mjs` 两边都是去掉这三个变量跑的，差别只在 fresh-boot 那一段） |
| 旧判断的另一头 | `parts.js` 里能当「末条」的条目包括人发的（`PREVIEWABLE` 里有 `user`）；暖场那句是「Reply with exactly the word PONG and nothing else.」 | Chief 没开口时，末条一换成我们发的那句，`/PONG/` 就命中——旧判断会误判「回了 PONG」 |
| K-068：建群后读群名 | `mp-hands.mjs` 的 `newgroup`：等侧栏里群那一行出现之后只读一次 `document.title`；`main-path-walk.sh` 把它当群名传给 `mp_evidence.py`（只有没给群名时才自己认） | 窗口切得慢时读到的是上一个会话的标题 |
| 在真引擎上量（`probe/`） | `tail-probe.mjs`：和 `soak.mjs` 同一个起法，引擎就绪后每 200 毫秒读一次 state，45 秒 219 次；只读，不发消息 | bot 条目 32 毫秒就出现，会话尾（`lastAt`、`preview`、轮次号、`lastBotAt`）241 毫秒才到；轮转之后的空会话，条目是 `lastAt` 0、`preview` 空、没有轮次号（负载 6 上下） |

第 35 轮那两遍暖场到底是「会话尾还没加载出来就记了起点」还是「轮次号在发话时前进」，没有当场的读数；两条路径现在都堵上了。

## 改了什么

| 文件 | 改动 |
|---|---|
| `m3-soak-20-2026-12-08/scripts/soak-wait.mjs`（新） | `soak.mjs` 里「等」的函数都搬到这里，不自己去读状态（读数、时钟、停顿都由调用方传），所以能用假的状态序列测。`tailReady` 看 bot 条目上有没有 `lastAt`；`turnOf` 在会话尾没加载出来时回 `undefined`、加载出来的空会话回 0；`waitReplied` 等「它的新回话落进会话」（`lastBotAt` 比发话前晚），干过活且末条换了也算收工 |
| `m3-soak-20-2026-12-08/scripts/soak.mjs` | 自己不留等待函数的副本。暖场：先等会话尾加载出来（上限 30 秒），等 Chief 空下来（60 → 120 秒），记下发话前的 `lastBotAt` 和末条，发话，等新回话（90 → 180 秒）。每个单元记起点之前、收尾读数之前也先等会话尾 |
| `m1-main-path-2026-12-09/scripts/mp-title.mjs`（新） | `settleTitle`：等到窗口标题就是新群（以「You, 」开头、带着两个成员的名字）为止；等不到 `title` 留空、`seen` 记读到的。读标题的函数可以是异步的 |
| `mp-hands.mjs`、`main-path-walk.sh`、`mp_evidence.py` | 建群后用 `settleTitle`；走查脚本不再把空群名写成「None」，记一条不过；会话证据脚本拿到的名字不以「You, 」开头时不当群名用、自己认（走查脚本在后面还留着基线的默认群名，所以「自己认」在走查里走不到，见 K-072） |

## 测试与变异

- **先红**：`scripts/tests/soak_wait_test.py` 对着原样搬出来的旧逻辑 9 条红（`tdd-red-soak.txt`）；`mp_group_title_test.py` 和 `main_path_evidence_test.py` 加的那一条 7 条红（`tdd-red-title.txt`）；读数函数改成异步的之后又红 2 条（`tdd-red-title-async.txt`，对应第一版没等它读完的错）。
- **绿**：`soak_wait_test.py` 14 条、`mp_group_title_test.py` 6 条、`main_path_evidence_test.py` 加 1 条；全量 356 条（`pytest-final.txt`）。
- **变异**：`patches/mutate.py` 24 项（等待函数 10 项、`soak.mjs` 的调用 6 项、标题和群名 8 项），全部变红（`mutation-e-final.txt`）。头两遍的记录也留着：22 项里 2 项存活（`mutation-a-first.txt`，两条断言当时没写进去）、22 项里 1 项存活（`mutation-b-second.txt`，第六个样例选得不对）。

## 重跑

驱动 `patches/rerun2.sh`（先跑 20 单元，再跑演示 3 遍；`env -u` 去掉继承的 `DSH_HOME`、`DSH_PROFILE`、`DSH_PROFILE_DIR`；key 只进环境变量）。

| 哪一遍 | 提交 | 20 单元 | 演示 3 遍 |
|---|---|---|---|
| 第一遍（21:17–21:37，`rerun-1-invalid/`） | `5956bc38` | 暖场 6.0 秒回了 PONG，单元 1 到 7 通过；**轮转之后 13 个单元全被挡住**（每条「30 秒内 Chief 或 worker 的会话尾没加载出来」）——第一版把空会话当成了没加载 | **3 遍都卡在建群**：读到的是「[object Promise]」——第一版没等异步的读标题函数读完 |
| 第二遍（21:42:43–22:03:55，`rerun-2/`） | `b73afb84` | 20/20，612.2 秒，引擎启动 4 次、会话段轮转 3 次；暖场 17.2 秒回了 PONG；正常单元的结果文件 6.0 到 18.0 秒落盘、中位数 8.0 秒；单元总耗时 8.2 到 28.4 秒、中位数 14.3 秒（脚本自己印的「耗时中位数 12.3 秒」是按时间顺序取的中间一个，它的中位数不排序，K-069；这几个数是只读审查者用 `soak.json` 复算的）；正常退出后 worker 自己续跑，56.6 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（60.1 秒、52.0 秒文件落盘）。健康检查 `RESULT: 全链健康`，引擎收干净、`state.lock` 已清；插件只记账（trigger 多 21 条，正好一句一条；ticket 0、effect 0） | 3 遍全过（189.5、157.5、155.5 秒，从开始到结束 516.8 秒）。三遍建群后读到的群名分别是「You, Chief, Recorder-A」「You, Chief, Recorder-A」「You, Chief, Recorder-A」（建群这一步 3.381、3.399、3.397 秒），发出到文件落盘 33.05、29.81、33.00 秒；三遍「首启后完全退出（应用和引擎都退干净）」都通过（16.93、16.67、16.68 秒） |

两遍都是作者跑的，负载 6 到 7 上下；驱动在起跑和结束时各记了一次 Xvfb 数（都是 0），结束时引擎 0 见 20 单元和演示的输出，应用 0 是跑完之后数的；起跑时没有直接数应用，只有驱动的前提检查通过这一条间接证据。

## 出过的错

- **第一版的两处错**（`5956bc38`，重跑时暴露，`c4cbdf07` 更正）：见上表。两处都是替身造得不像真的——测试里假的状态没有「空会话」这一种，读标题的假函数是同步的。
- **更正提交的说明里多写了一句**：`c4cbdf07` 写「全量 356 passed」，当时那一遍其实有 3 条不过（证据目录的清单里混进了 `__pycache__`，和第 35 轮同一个错；pytest 行少一条）。`b73afb84` 更正，不改写历史（`pytest-after-fixes.txt` 是那一遍的输出）。
- **全量测试和重跑同时进行**：`engine_pids_test.py` 有一条断言「机器上正好两个引擎」，重跑起的那个真引擎把它弄红了（`pytest-d-while-soak-runs.txt`）；改成只管自己起的两个在（`ca6f77b8`）。
- 写测试时的小错（都当场改了）：假读数函数把自增写进了 `||` 的右边（读数永远停在第一条，5 条假红）；把 `before` 和时限两个参数写反；一次断言失败时把整份 `soak.mjs` 打进了输出。
- 这一轮没有在真机上抓到第 35 轮那两遍的读数；量到的只是负载 6 时的 0.24 秒。
- **截图丢了**：`patches/archive.py` 里列了演示截图的 5 个文件名却没拷（脚本只遍历了另一张清单；走查脚本每一遍出 4 张，三遍应有 12 张，实际有多少张没法再数），README 原稿却写了「六张截图」。入库后逐字节核对，这五行都报「不同」，我当成路径打错没细看；复查又显示 5 张不同，还是在同一个脚本里把原件删了。找不回来。文字输出都在（29 个文件逐字节核对过）。

## 只读审查（合并前，22:15–23:30）与返修

审查者 review-r36（只读子代理，走会话默认路由，是不是另一家厂商没有核实）审 `68b26811`，结论 **不通过：必改 2 条，不阻塞 12 条**（`reviews/review-1.md`）。它没有启动 DS-Bot，没有重跑判据；五个测试文件 48 passed，`model_check_test.sh` 15 过 0 挂，入库的 24 项变异它在干净的检出上重跑全红，另外自己做了 45 项（`reviews/mutations-reviewer.txt`）。

| # | 它说的 | 处理 |
|---|---|---|
| 必改 1 | 「中位数 12.3 秒」不是结果文件落盘时间的中位数：那是脚本印的单元耗时按时间顺序取的中间一个（`med()` 不排序）；文件落盘的中位数是 8.0 秒，单元耗时的真中位数 14.3 秒 | 8 处改成写真数；`med()` 不排序记成 K-069 |
| 必改 2 | 「Chief 只回一句 `[PASS]`」在界面上不显示，用户看到的是 Chief 没有出声 | 10 处改掉；判据口径不动并写明理由 |
| 1 | K-068 说「等不到时由会话证据脚本自己认群」，走查脚本后面还留着基线的默认群名，走不到 | 说法改成实际流程；那一行记进 K-072 |
| 2 | 验收子代理在 20 单元下面的三条疑点没有处置记录 | 补进 `m21` 的处置表，记成 K-070 |
| 3 | 测试没钉住的几处（它 45 项变异里存活 10 项） | 记成 K-071，下一轮补 |
| 4 | `soak-wait.mjs` 的注释「报错卡也算回话」在源码里找不到依据 | 记进 K-072 |
| 5 | PLAN 自相矛盾、两句过时 | 改了 |
| 6 | 幻觉日志两处 | 改了 |
| 7 | 本页三处小的 | 改了 |
| 8 | 三个证据页的补记里 40 个占位符没换回去 | 改了（8 行） |
| 9 | 「六张截图」和归档脚本对不上（列的是 5 个文件名） | 改了 |
| 10 | 验收表的标点 | 改了 |
| 11 | `soak.mjs` 两处残留 | 记进 K-072 |
| 12 | 入库的变异记录都是在没提交的工作区上跑的 | 审查者在干净的检出上重跑 24 项全红（`reviews/mutation-author-rerun.txt`）；返修之后作者又在干净检出上把两份都跑了一遍（`reviews/mutation-after-rework.txt`，入库的 24 项：变红 24、存活 0（`reviews/mutation-after-rework-mine.txt`）；审查者的 45 项：变红 35、存活 10——存活的还是它自己指出的那 10 项，这一版没有补（K-071；`reviews/mutation-after-rework-reviewer.txt`）；全量 pytest 356 passed, 3 subtests passed in 195.44s（`reviews/pytest-after-rework.txt`）） |

它核过没问题的：数逐个对过（20/20、612.2 秒、演示三遍的秒数、0.24 秒、24 项全红、356 条、159 条、67 条）；修复的道理对照 `parts.js`、`channel.js`、`turns.js`；不该进公开仓的东西（新增的行模式扫描 0 命中，7 张 PNG 逐张看过）。

## 没做的

- 20 单元和演示的重跑都是作者做的；只读审查见上一节。
- 审查者存活的 10 项变异（K-071）、20 单元判据三处没把住（K-070）、判据脚本里的残留（K-072）和 `med()` 不排序（K-069）这一版没有改；改完要重跑 20 单元和演示。
- 入库的验收清单（14 步）这一轮没有重跑。
- 负载 14 上下时会话尾多久才到，没有量。

## 文件

| 文件 | 是什么 |
|---|---|
| `README.md` | 本页 |
| `tdd-red-soak.txt`、`tdd-red-title.txt`、`tdd-red-title-async.txt` | 改之前跑测试的红的汇总行 |
| `mutation-a-first.txt`、`mutation-b-second.txt`、`mutation-c-final.txt`、`mutation-d-after-tail-fix.txt`、`mutation-e-final.txt` | 变异检查的记录（一遍一份） |
| `patches/` | 打补丁的脚本 `fix-soak.py`、`fix-soak2.py`、`fix-title.py`；`mutate.py`（变异检查）、`rerun2.sh`（重跑的驱动）、`archive.py`（入库）；写本页和各份文档用的 `readings.py`、`docs1.py`、`docs1-const.py`、`docs2.py`、`docs3.py`、`docs4.py`、`fix-r1.py` |
| `reviews/` | 只读审查者的报告、它做的 45 项变异的记录和脚本、它在干净检出上重跑入库变异的输出；返修后作者在干净检出上重跑两份变异的记录、全量测试的输出 |
| `probe/tail-probe.mjs`、`probe/tail-probe.json` | 在真引擎上量会话尾什么时候到 |
| `rerun-1-invalid/` | 第一遍重跑的驱动输出、20 单元和演示的输出（不过，原因是第一版的错） |
| `rerun-2/` | 第二遍重跑：驱动输出、20 单元和演示的输出、`soak-out/`、每一遍的主路径输出、步骤记录。**这里原稿写了「六张截图」，其实一张也没收进来**（见「出过的错」） |
| `pytest.txt`、`pytest-after-fixes.txt`、`pytest-d-while-soak-runs.txt`、`pytest-final.txt` | 全量测试的输出（`pytest.txt` 是 355 条全过的那一遍；后三遍见「出过的错」） |

## 复现

```bash
# 测试和变异（在一个没有别的任务在用的工作区上）
python3 -m pytest -q scripts/tests/soak_wait_test.py scripts/tests/mp_group_title_test.py scripts/tests/main_path_evidence_test.py
python3 work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10/patches/mutate.py <检出> <输出文件>
# 重跑（先 20 单元，再演示 3 遍；约 22 分钟；试验目录里要有 squashfs-root）
bash work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10/patches/rerun2.sh <检出> <soak 试验目录> <演示运行目录> <输出目录>
```
