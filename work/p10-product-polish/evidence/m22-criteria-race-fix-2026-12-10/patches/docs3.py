"""第 36 轮文档补丁（第三段）：m22 的 README、work/LOG.md 的小节。用法：python3 docs3.py <检出> --write"""
import re, sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
exec(open("/tmp/r36-run/readings.py").read())
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
M22 = "work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10/"
README = """# m22 · 两处会让判据误报的竞态（K-067、K-068）：查清、修掉、重跑

**一句话结论**：第 35 轮留下的两处判据毛病都查清了，都在判据脚本里——不是环境差异，也不是产品不稳。修掉之后作者在 `b73afb84` 上重跑：20 单元 """ + SOAK_READING + """；演示 3 遍 """ + DEMO_READING + """。第一版有两处错，重跑时暴露，已更正（见「出过的错」）。这一版还没有请人审。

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
| `mp-hands.mjs`、`main-path-walk.sh`、`mp_evidence.py` | 建群后用 `settleTitle`；走查脚本不再把空群名写成「None」，记一条不过；会话证据脚本拿到的名字不以「You, 」开头时不当群名用，自己认 |

## 测试与变异

- **先红**：`scripts/tests/soak_wait_test.py` 对着原样搬出来的旧逻辑 9 条红（`tdd-red-soak.txt`）；`mp_group_title_test.py` 和 `main_path_evidence_test.py` 加的那一条 7 条红（`tdd-red-title.txt`）；读数函数改成异步的之后又红 2 条（`tdd-red-title-async.txt`，对应第一版没等它读完的错）。
- **绿**：`soak_wait_test.py` 14 条、`mp_group_title_test.py` 6 条、`main_path_evidence_test.py` 加 1 条；全量 356 条（`pytest-final.txt`）。
- **变异**：`patches/mutate.py` 24 项（等待函数 10 项、`soak.mjs` 的调用 6 项、标题和群名 8 项），全部变红（`mutation-e-final.txt`）。头两遍的记录也留着：20 项里 2 项存活（`mutation-a-first.txt`，两条断言当时没写进去）、22 项里 1 项存活（`mutation-b-second.txt`，第六个样例选得不对）。

## 重跑

驱动 `patches/rerun2.sh`（先跑 20 单元，再跑演示 3 遍；`env -u` 去掉继承的 `DSH_HOME`、`DSH_PROFILE`、`DSH_PROFILE_DIR`；key 只进环境变量）。

| 哪一遍 | 提交 | 20 单元 | 演示 3 遍 |
|---|---|---|---|
| 第一遍（21:17–21:37，`rerun-1-invalid/`） | `5956bc38` | 暖场 6.0 秒回了 PONG，单元 1 到 7 通过；**轮转之后 13 个单元全被挡住**（每条「30 秒内 Chief 或 worker 的会话尾没加载出来」）——第一版把空会话当成了没加载 | **3 遍都卡在建群**：读到的是「[object Promise]」——第一版没等异步的读标题函数读完 |
| 第二遍（""" + soak_start + """–""" + demo_end + """，`rerun-2/`） | `b73afb84` | """ + SOAK_READING + """。健康检查 `RESULT: 全链健康`，引擎收干净、`state.lock` 已清；插件只记账（trigger 多 21 条，正好一句一条；ticket 0、effect 0） | """ + DEMO_READING + """。三遍建群后读到的群名分别是「""" + "」「".join(groups) + """」（建群这一步 """ + "、".join(group_secs) + """ 秒），发出到文件落盘 """ + "、".join(drops) + """ 秒；三遍「首启后完全退出（应用和引擎都退干净）」都通过（""" + "、".join(exit_secs) + """ 秒） |

两遍都是作者跑的，负载 6 到 7 上下；起跑和结束时 Xvfb、应用都是 0。

## 出过的错

- **第一版的两处错**（`5956bc38`，重跑时暴露，`c4cbdf07` 更正）：见上表。两处都是替身造得不像真的——测试里假的状态没有「空会话」这一种，读标题的假函数是同步的。
- **更正提交的说明里多写了一句**：`c4cbdf07` 写「全量 356 passed」，当时那一遍其实有 3 条不过（证据目录的清单里混进了 `__pycache__`，和第 35 轮同一个错；pytest 行少一条）。`b73afb84` 更正，不改写历史（`pytest-after-fixes.txt` 是那一遍的输出）。
- **全量测试和重跑同时进行**：`engine_pids_test.py` 有一条断言「机器上正好两个引擎」，重跑起的那个真引擎把它弄红了（`pytest-d-while-soak-runs.txt`）；改成只管自己起的两个在（`ca6f77b8`）。
- 写测试时的小错（都当场改了）：假读数函数把自增写进了 `||` 的右边（读数永远停在第一条，5 条假红）；把 `before` 和时限两个参数写反；一次断言失败时把整份 `soak.mjs` 打进了输出。
- 这一轮没有在真机上抓到第 35 轮那两遍的读数；量到的只是负载 6 时的 0.24 秒。

## 没做的

- 这一版（第 35、36 轮的提交）还没有请人审；20 单元和演示的重跑都是作者做的。
- 入库的验收清单（14 步）这一轮没有重跑。
- 负载 14 上下时会话尾多久才到，没有量。

## 文件

| 文件 | 是什么 |
|---|---|
| `README.md` | 本页 |
| `tdd-red-soak.txt`、`tdd-red-title.txt`、`tdd-red-title-async.txt` | 改之前跑测试的红的汇总行 |
| `mutation-a-first.txt`、`mutation-b-second.txt`、`mutation-c-final.txt`、`mutation-d-after-tail-fix.txt`、`mutation-e-final.txt` | 变异检查的记录（一遍一份） |
| `patches/` | `fix-soak.py`、`fix-soak2.py`、`fix-title.py`（打补丁的脚本）、`mutate.py`、`rerun2.sh` |
| `probe/tail-probe.mjs`、`probe/tail-probe.json` | 在真引擎上量会话尾什么时候到 |
| `rerun-1-invalid/` | 第一遍重跑的驱动输出、20 单元和演示的输出（不过，原因是第一版的错） |
| `rerun-2/` | 第二遍重跑：驱动输出、20 单元和演示的输出、`soak-out/`、每一遍的主路径输出、步骤记录、六张截图 |
| `pytest.txt`、`pytest-after-fixes.txt`、`pytest-d-while-soak-runs.txt`、`pytest-final.txt` | 全量测试的输出（`pytest.txt` 是 355 条全过的那一遍；后三遍见「出过的错」） |

## 复现

```bash
# 测试和变异（在一个没有别的任务在用的工作区上）
python3 -m pytest -q scripts/tests/soak_wait_test.py scripts/tests/mp_group_title_test.py scripts/tests/main_path_evidence_test.py
python3 work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10/patches/mutate.py <检出> <输出文件>
# 重跑（先 20 单元，再演示 3 遍；约 22 分钟；试验目录里要有 squashfs-root）
bash work/p10-product-polish/evidence/m22-criteria-race-fix-2026-12-10/patches/rerun2.sh <检出> <soak 试验目录> <演示运行目录> <输出目录>
```
"""
LOG = """
## 2026-12-10 第 36 轮：查清并修掉两处会让判据误报的竞态（K-067、K-068）；修后重跑 20 单元和演示 3 遍都通过（PR #66 等审查；证据 m22）

**轮首（20:43）。** main = origin/main = f6c84a93（另一个会话没提交的 3 个文件 15 行和未跟踪的 classroom/ 没动）；worktree /tmp/bot-wt/r35 在 8f22e41b（草稿 PR #66）；负载 7 上下。

**查清（20:43–20:57）。** 读 `soak.mjs`、DS-Bot 0.4.7 的 `parts.js`（`fillTail`、`applyTail`、`PREVIEWABLE`）、`channel.js`（`botTailOf`）和第 35 轮两遍失败的输出。
- K-067：第二次重跑 20:16:58 列出 Bot 名单、20:17:32 判 FAIL——发话后 34 秒就判了「90 秒内没有回 PONG」，是提前收工：`waitReplied` 只看「轮次号比起点大、连着三次空闲」，而轮次号在发话那一刻就前进。第一次重跑是真的等满了（Chief 在处理两条重启通知，一步 79 秒）。上一轮说的「环境差异（带不带 DSH_PROFILE）」不成立：`soak.mjs` 两边都是去掉这三个变量跑的。
- 旧判断还会从另一头错：我们自己发的那句里就有 PONG，它显示为末条、Chief 没开口时会误判「回了 PONG」。
- K-068：`mp-hands.mjs` 的 `newgroup` 等侧栏里群那一行出现后只读一次 `document.title`，走查脚本把它当群名传给 `mp_evidence.py`。

**修（20:57–21:16）。** 等待函数先原样搬进 `soak-wait.mjs`，写 `scripts/tests/soak_wait_test.py` 看红（9 条红）；再改：暖场前和每个单元前后先等会话尾加载出来；回话看「新回话落进会话」（`lastBotAt`）；两个时限 60 → 120 秒、90 → 180 秒。`mp-title.mjs` 同样（7 条红）。全量 355 passed（193.58 秒）；变异 22 项全红；**提交 5956bc38**（23 个文件）。

**第一次重跑（21:17–21:37，作数但不过）。** 20 单元：暖场 6.0 秒回了 PONG，单元 1 到 7 通过，轮转之后 13 个单元全被「会话尾没加载出来」挡住——我把「加载完」的标志写成「有轮次号」，而轮转之后 Chief 的新会话是空的。演示 3 遍都卡在建群：`settleTitle` 没等异步的读标题函数读完，读到「[object Promise]」。两处都是替身不像真的。
- 在真引擎上量（`tail-probe.mjs`，21:37）：bot 条目 32 毫秒出现，会话尾 241 毫秒才到；空会话的条目是 `lastAt` 0、`preview` 空、没有轮次号。
- 更正：标志改成「条目上有 `lastAt`」；`settleTitle` 等它读完；测试里的读数函数改成异步的（改完先红 2 条）。变异 24 项全红。**提交 c4cbdf07**（说明里写了「全量 356 passed」，当时那一遍其实有 3 条不过——清单里混进了 `__pycache__`、pytest 行少一条；提交脚本里测试结果接了管道没拦住）→ **b73afb84** 更正。

**第二次重跑（21:42–22:04，`b73afb84`，负载 6 到 7 上下）。** 20 单元：""" + SOAK_READING + """；`SOAK RESULT: PASS`。演示 3 遍：""" + DEMO_READING + """，三遍建群后读到的群名都是「You, Chief, Recorder-A」；`RESULT: PASS on DS-Bot 0.4.7 × 3`。结束时 Xvfb、应用、引擎都是 0。

**中间的几件。** 全量测试和重跑同时进行，`engine_pids_test.py` 有一条断言「机器上正好两个引擎」红了——改成只管自己起的两个在（**ca6f77b8**）；收下那一遍的输出（**1d4d092f**）。写测试时的小错见 m22 的 README。

**文档与证据（22:04 起）。** 证据 `m22-criteria-race-fix-2026-12-10/`（红的输出、变异记录、探针、两遍重跑的输出、README）；KNOWN-ISSUES 里 K-067、K-068 挪到「已经修掉的」；ACCEPTANCE 的 20 单元行、演示那条、AC-10 行；PLAN；RELEASE-NOTES 新的一节；幻觉日志 H-155 到 H-158（共 158 条）；三份旧证据页（m21、m3-soak-20、m1-main-path）各加一段补记。

**数。** 全量 356 passed（最后一遍，见 m22 的 `pytest-final.txt`）；`model_check_test.sh` pass=15 fail=0；变异 24 项全红；scan 见提交说明。

**没做的。** 这一版（第 35、36 轮）还没有请人审；重跑都是作者做的；入库的验收清单这一轮没有重跑；负载 14 时会话尾多久才到没有量。

**等用户定的（不变，六件）。** K-057 怎么处理；K-058/059/060 要不要并进 K-054；bot-reap 白名单；CLAUDE.md 开头给新人的话；`~/.bash_history` 里的测试字符串要不要删；验收子代理的工具输出里出现过一次 key 的值，要不要换 key。

**教训。** 判据说「N 秒内没有」时先算实际等了多久；替身要照真东西的样子造（空会话、异步函数），拿不准就先在真引擎上量一遍；生成清单前先清 `__pycache__`；测试结果不接管道；同一段程序里对同一个文件连做几次编辑，要回读确认都写进去了。
"""
def put(rel, text):
    p = R / rel
    assert not p.exists() or rel.endswith("work/LOG.md"), rel
    print("ok", rel, len(text))
    if WRITE: p.write_text(text, encoding="utf-8")
put(M22 + "README.md", README)
log = (R / "work/LOG.md").read_text(encoding="utf-8")
assert "## 2026-12-10 第 36 轮" not in log and log.endswith("\n")
put("work/LOG.md", log + LOG)
