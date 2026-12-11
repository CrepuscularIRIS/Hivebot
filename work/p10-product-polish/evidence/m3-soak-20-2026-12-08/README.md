# 连续 20 个主路径单元：不卡死、不丢状态（AC-5）

2026-12-08 第 10 轮。基座 DS-Bot 0.4.7（Linux AppImage，无界面引擎，由 `scripts/engine-host.mjs` 起），插件为仓库当前构建，模型 glm-5.3-flash（本机 LiteLLM 网关）。最终一次运行 `SOAK RESULT: PASS`，全程 632 秒。

## 结论

- 20 个单元全部通过：每一步都是「向 Chief 发一句话 → Chief 派给 worker → worker 把结果文件写进团队工作区 → Chief 空下来」。20 份结果文件内容全对，而且每一份都是 worker 会话里写的，Chief 没有自己动手。
- 中途 1 次正常退出、2 次引擎崩溃、3 次会话段轮转，前后 Bot 名单没变，之前落盘的结果都在。
- 每次轮转后插件约 0.5 秒绑到 Chief 的新会话，旧会话不再挂着；全程只有 1 个 master 会话，权限一直是 profile 默认（workspace-write / ask），Chief 没被插件装饰，内部预设没有泄露。
- 插件只记账：向 Chief 发了 21 句话（含 1 句暖场），trigger 从 2 条涨到 23 条，正好一句一条；ticket 0、effect 0；Chief 会话里没有插件插的话；Chief 的系统提示和工具清单仍是 DS-Bot 原生的。
- 没有越来越慢的迹象，也没有状态膨胀：17 个正常单元从发出那句话到 Chief 空下来，整段中位数 11.2 秒；按时间先后取前 6 个（第 1 到 6 单元）中位数 10.2 秒、后 6 个（第 13、14、17、18、19、20 单元）14.3 秒，慢了四成，离「 3 倍加 30 秒」的门槛很远——慢的三个（17、18、20）紧跟在崩溃和重启之后。`bot/state.json` 2147 → 3131 字节；会话目录 3 → 6 个。
- 收尾时引擎还开着，健康检查全链健康（进程数 1、web 401、面板 OK、SuperAgent ready 且绑定一致、权限 OK）。

## 用户该知道的两种形态（实测）

| 中途发生了什么 | 重开之后 | 要不要人点 | 实测 |
|---|---|---|---|
| 你正常退出了应用，worker 正在干活 | worker 自己接着干；没有暂停的卡片 | 不要 | 重开后 76.8 秒结果文件落盘 |
| 引擎崩溃或被强杀，worker 正在干活 | 出一条暂停的委派（原因 `interrupted_tools`） | **要点 Continue**；不点不会续跑 | 两次都是重开后立刻出现；点完 61.0 秒和 55.1 秒结果文件落盘 |

两种情况下 worker 都是把这件活**从头再做一遍**，不是接着上次断的地方做（单元里 worker 先 `sleep 40` 再写文件；重做时重新等 40 秒）。所以交给 worker 的活最好能重复执行；有副作用的步骤可能被执行两次。

再问 Chief 同一件事，它会答「已经派了、还在做」，不会重复派（见 `timeline-run4-units-11-16.txt` 20:12:25）。

## 会话段轮转（/new-part）

- 3 次轮转全部成功，插件 507 毫秒左右跟上。其中第 3 次在两次崩溃之后，一次成功——第 6 轮看到的「被反复重启的 home 上轮转一直被拒」这次没有复现，原因仍未查清（K-023 保留）。
- Chief 刚空下来的几秒内调 `/new-part` 会被拒：「Wait for the current turn to finish before starting a new part」。四次完整运行（第 2、3、4 次和最终一次）共 11 次轮转，第一下被拒 6 次，都紧跟在一个单元结束后；等 10 秒重试就好。脚本因此重试 3 次、间隔 10 秒。

## 怎么测的

`scripts/soak-20.sh <试验目录>`：先跑 `fresh-boot.sh` 建干净 home，再由 `scripts/soak.mjs` 驱动，最后在还开着的引擎上跑健康检查、收引擎、读文件层证据。

- 一个单元：向 Chief 发「让 worker 建 soak-N.txt，内容一行 ok-N；不要自己建，不要建、改名、删 Bot」；等文件出现且内容逐字相符；等 Chief 连续两次读到空闲。
- 中途事件表（按单元号）：第 7、14、20 个之后轮转；第 11 个在 worker 开工 20 秒后正常退出（只给 engine-host.mjs 发 SIGTERM，由它给引擎发 shutdown——与桌面壳退出应用同一条路）；第 15、16 个在 worker 开工 20 秒后 SIGKILL 引擎进程。要中断的单元任务里多一句「worker 必须先跑 sleep 40」，否则普通单元 7 到 10 秒就做完了，中断落在活干完之后。
- 重启后：先等「暂停的委派出现」或「结果文件自己落盘」谁先来（正常退出等 240 秒，崩溃等 60 秒）；有暂停就调 `resume-work`（等于点 Continue）；然后等结果文件（上限 360 秒）。
- 每次重启和轮转之后一个检查点：Bot 名单、Chief 当前会话与插件 masterId 是否一致、master 会话数、成对权限、泄露的预设数、state.json 字节数、会话目录数、插件库各表行数。重启后的检查点还核对之前的文件都在。
- 开工前：取消 fresh-boot 留在这个 home 上的一条暂停委派（它的 A7 是在 worker 干活途中重启引擎留下的，原因 `repeated_restart_interruption`；真实用户第一次用不会碰到）；发一句 PONG 暖场，Chief 不回就停下（引擎进程没带 key 时它每一轮立刻出错，不先验会白等）。
- 收尾判据：20 份文件内容全对；Bot 名单没变；轮转够 3 次；没有「重启后到上限也没落盘」的单元；Continue 点了没恢复的单元为 0；trigger 的增量等于发出去的话数；ticket、effect 增量为 0；结束时的绑定和权限与开始一致；state.json 不超过开始时的 5 倍加 500K；正常单元前后半段的中位数不超过 3 倍加 30 秒。
- 包装脚本再叠三层：健康检查 exit 0；`fresh_boot_evidence.py --no-echo`（Chief 会话里没有插件插的话、记账正确）与 `--chief-native`（Chief 仍原生）；`soak-authorship.py`（每份结果文件在会话记录里找得到 worker 的写入调用，Chief 没有写入调用）。

## 证据表

| 文件 | 内容 |
|---|---|
| `soak-20.txt` | 最终一次运行的完整输出（含 fresh-boot、驱动、健康检查、文件层证据） |
| `soak.log`、`soak.json` | 驱动的逐行日志与结构化结果（每个单元的耗时、轮次、暂停与 Continue；每个检查点的读数） |
| `sessions-run4.tgz` | 第 4 次运行的原始会话记录与 `bot/state.json`（解释那一次误判用） |
| `timeline-run4-units-11-16.txt` | 第 4 次运行 20:10:50 到 20:16:10 的事件时间线：谁在哪一秒说了什么、调了什么工具 |
| `runs/run0-no-key-in-engine-env.txt` | 第 0 次：驱动进程没把 key 传给引擎，Chief 每轮立刻出错，单元白等 7 分钟 |
| `runs/run1-warm-up-undetected.txt` | 第 1 次：暖场的 PONG 其实回了，驱动没认出来 |
| `runs/run2-20-units-interrupts-too-early.txt`、`runs/run3-20-units-interrupts-too-early.txt` | 第 2、3 次：20 个单元通过，但三次中断都落在 worker 开工之前或活干完之后（没有真的打断） |
| `runs/run4-two-false-alarms.txt` | 第 4 次：真的打断了，两个崩溃单元被驱动误判成「停住了」 |
| `scripts/soak-20.sh`、`scripts/soak.mjs` | 判据脚本 |
| `scripts/soak-authorship.py`、`scripts/soak-timeline.py` | 作者判据；事件时间线 |

最终一次每个单元的结果（「结果文件」从发出那句话算起）：

| 单元 | 类型 | 结果文件 | 重启之后 |
|---|---|---|---|
| 1 | 正常 | 24 秒 | — |
| 2 | 正常 | 7 秒 | — |
| 3 | 正常 | 7 秒 | — |
| 4 | 正常 | 8 秒 | — |
| 5 | 正常 | 6 秒 | — |
| 6 | 正常 | 7 秒 | — |
| 7 | 正常 | 10 秒 | — |
| 8 | 正常 | 10 秒 | — |
| 9 | 正常 | 7 秒 | — |
| 10 | 正常 | 6 秒 | — |
| 11 | 正常退出 | 77 秒 | 不要人点，自己续跑完 |
| 12 | 正常 | 10 秒 | — |
| 13 | 正常 | 7 秒 | — |
| 14 | 正常 | 10 秒 | — |
| 15 | 崩溃 | 61 秒 | 暂停的委派（interrupted_tools）→ Continue ok |
| 16 | 崩溃 | 55 秒 | 暂停的委派（interrupted_tools）→ Continue ok |
| 17 | 正常 | 15 秒 | — |
| 18 | 正常 | 10 秒 | — |
| 19 | 正常 | 7 秒 | — |
| 20 | 正常 | 6 秒 | — |

## 复现

```sh
# 试验目录里要有 squashfs-root（DS-Bot 0.4.7 的解包，或指向它的软链）；约 12 分钟
bash work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh /path/to/trial
# 3 个单元的小跑（轮转、正常退出、崩溃各一次），先把脚本调通
bash work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh /path/to/trial --fast
# 解释某一段
python3 work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-timeline.py <home> 20:26:00 20:28:10
```

网关 key 默认从仓库的 `app/ui/.env` 读（`DSBOT_KEYFILE` 可换），只进环境变量，不进命令行参数、不打印。

## 六次运行怎么走到最终这一次

1. 第 0 次：驱动进程没带 `DSH_LITELLM_API_KEY`（fresh-boot 只在自己的进程里 export），引擎一起动就没有凭据。Chief 每一轮立刻以「no credential for provider route …」结束，驱动按 240 秒的上限干等。→ 包装脚本给驱动 export key；驱动开工前先暖场。
2. 第 1 次：暖场其实成功了（Chief 末条就是 PONG），驱动却等满 90 秒——我用 `exchangeTurns` 当轮次计数，它只列「一问一答」式的轮次，这句话没让它变。→ 改用 Bot 条目的 `latestTurn`。
3. 第 2 次：`--fast` 只改了事件表、没改单元数，于是跑成了完整的 20 个单元并通过。但三次「中断」都不成立：其中两次的「worker 已开工」是上一件活的 work 记录晚一点才从 running 改成完成造成的假象，Chief 那时还没派活；三次重启后都没有暂停的委派，文件在重开后 60 秒内落盘。→ 严格等 worker 的新一轮；要中断的单元让 worker 先 `sleep 40`。
4. 第 3 次：按完整事件表跑，通过；但正常退出那次仍落在开工前，两次崩溃仍在活干完之后。→ 中断挪到 worker 开工 20 秒后。
5. 第 4 次：三次都真的打断了。正常退出后 worker 自己续跑，66 秒后文件落盘，而我 60 秒没看到暂停也没看到文件就判「活丢了」并补发；两次崩溃后暂停的委派立刻出现、Continue 也点了，worker 重新等 40 秒，而我看到「两个 Bot 都空闲、没有暂停、文件不在」持续 25 秒就判「停住了」。两次都是误判：**Bot 在等后台任务（`job_output wait`）时 `activity` 显示空闲**。文件分别在 Continue 后 55 秒和 48 秒落盘。→ 去掉「看起来停住了」的提前结论和补发，只按时间等；时间线见 `timeline-run4-units-11-16.txt`。
6. 第 5 次（最终）：按上面的判据通过。

## 第 36 轮补记：暖场的两处竞态（K-067）

第 35 轮作者两次重跑都停在暖场。第 36 轮查清是判据自己的两处竞态，不是环境差异，也不是产品不稳：

- 「回完了」只看轮次号变大再连着三次空闲，而轮次号在发话那一刻就前进——Chief 还没开口时就会拿上一句的末条判「没回 PONG」（第二次重跑发话后 34 秒就判了）；我们自己发的那句（里面就有 PONG）显示为末条时，还会误判「回了 PONG」。上面第 1 次运行（`runs/run1-warm-up-undetected.txt`）是同一个地方的前一版毛病。
- 会话尾（轮次号、末条、上一条回话的时间）是 DS-Bot 异步加载的，引擎刚起来时还没有值，旧代码把它当成第 0 轮记了起点。

现在：等待函数在 `scripts/soak-wait.mjs`（`soak.mjs` 不再留副本）；暖场前、每个单元前后都先等会话尾加载出来；回话看「它的新回话落进了会话」；等 Chief 空下来 60 → 120 秒、等回话 90 → 180 秒。测试 `scripts/tests/soak_wait_test.py` 14 条。

修后作者重跑（2026-12-10 21:42:43–21:55:15，`b73afb84`，负载 6.84 上下）：20/20，612.2 秒，引擎启动 4 次、会话段轮转 3 次；暖场 17.2 秒回了 PONG；正常单元的结果文件 6.0 到 18.0 秒落盘、中位数 8.0 秒；单元总耗时 8.2 到 28.4 秒、中位数 14.3 秒（脚本自己印的「耗时中位数 12.3 秒」是按时间顺序取的中间一个，它的中位数不排序，K-069；这几个数是只读审查者用 `soak.json` 复算的）；正常退出后 worker 自己续跑，56.6 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（60.1 秒、52.0 秒文件落盘）。记录在 `m22-criteria-race-fix-2026-12-10/`。

> 第 36 轮只读审查（合并前）指出：上面「中位数 12.3 秒」把两个量拼成了一句（已按 `soak.json` 复算的真数改掉）；`soak.mjs` 的 `med()` 不排序（K-069）；这个判据还有三处没把住（K-070）、两处没改干净（K-072）。都留到下一轮处理。
> 第 37 轮补记：K-069、K-070、K-072 都改了（PR #68）；20 单元在 `9a737779` 上重跑 20/20（634.0 秒），脚本印的中位数现在和 `soak.json` 复算的一样。见 ``m24-criteria-residue-2026-12-11`/README.md`。

## 顺带发现

- Bot 在等后台任务时状态接口的 `activity` 是空闲。界面上这时候显示什么没有核对；如果界面上也像空闲，用户会以为卡住
  了。**更正（第 12 轮）：「activity 是空闲」不是规律**——图形界面里等待中途两次读到 working；界面上看得出在干活（侧栏「On it…」、带计时的状态行、停止键），不像卡住。见 K-036 和 `../m2-idle-look-2026-12-08/README.md`。
- DS-Bot 自己会往会话里插系统性质的话（「[Work #Wn from Chief …]」「[Work #Wn completed by … · closed; reply …]」「DeepSeek Harness restarted while you were working on this…」）。它们不是插件插的；作者判据和 no-echo 判据都把它们与插件消息分开。
- 崩溃后 `state.lock` 留在磁盘上，下次启动直接接管，不需要人工清锁；正常退出 0.2 到 5 秒退净，锁被清掉。
- 崩溃后launcher（engine-host.mjs）以退出码 1 结束；正常退出是 0。

## 没做的

- 图形界面下连跑 20 个单元（这次是无界面引擎；界面上的两次崩溃恢复在第 8 轮单独测过）。
- 连续两次以上的崩溃、多个 worker 并行、换模型或慢网关下的表现。
- 第 6 轮那次「/new-part 被拒 120 秒」的成因。

## 合并后回测（main=037bcece，PR #21 的合并提交）

用改好的脚本（耗时按时间先后比）又完整跑了一遍：`SOAK RESULT: PASS`，557.5 秒——20/20，4 次引擎启动，3 次轮转；正常单元中位数 16.3 秒（按时间先后，前 6 个 7.2 秒，后 6 个 10.3 秒）；正常退出后自动续跑 1/1，崩溃后出现暂停的委派 2/2；state.json 2149 → 3200 字节；会话目录 3 → 6；健康检查全链健康（`soak-20-post-merge.txt`）。同一轮：pytest 52 passed；model_check_test 10/10；`fresh-boot.sh` exit 0（`fresh-boot-post-merge-038.txt`）；残留引擎 0。本轮没有改插件和安装器代码，没有重打 Windows 包。

## 提交前改掉的一处判据写法

最终一次运行之后发现驱动的「耗时退化」一行写错了：先把正常单元按耗时排序再取头尾各 6 个，比的是「最快的 6 个」对「最慢的 6 个」，和时间先后无关（所以那一次的汇总行写着「前 6 个 9.2 秒，后 6 个 16.3 秒」）。已改成按时间先后取（上面结论里的 10.2 秒对 14.3 秒就是按正确算法从同一次运行的 `soak.json` 算出来的）；门槛不变。合并后回测用改好的脚本又完整跑了一遍，结果在 `soak-20-post-merge.txt`。

## 更正（2026-12-08 第 11 轮）：合并后回测里那一次 fresh-boot 跑在 DS-Bot 0.3.8 上，不是 0.4.7

`fresh-boot-post-merge-038.txt`（原文件名 `fresh-boot-post-merge-047.txt`）跑的是 **DS-Bot 0.3.8** 的引擎（默认试验目录 `/tmp/dsbot-trial` 的 `squashfs-root` 是 0.3.8；辨认依据 `prompt_chars=17464 tools=53`）。

20 单元判据本身不受影响：`soak-20.sh` 用自己的试验目录 `/tmp/bot-demo-047/soak`（squashfs-root 指向 0.4.7），里面的 fresh-boot 和 20 个单元都在 0.4.7 上（`prompt_chars=19801 tools=51`，见 `soak-20.txt` 和 `soak-20-post-merge.txt`）。`fresh-boot.sh` 现在遇到非基线版本直接判失败。
