# R35 验收报告（验收子代理独立复跑）

- 被测对象：仓库提交 f6c84a93（完整 f6c84a93038c0b5933d7f48f052e527b4332429a）。检出 /tmp/bot-wt/r35-accept，游离 HEAD，开工时 `git status --short` 为空；我没有改检出、没有在里面 commit。
- 基座：DS-Bot 0.4.7（`/tmp/bot-demo-047/squashfs-root/resources/app/package.json` 的 version 是 0.4.7；三个试验目录的 squashfs-root 都软链到它）。
- 时间：2026-12-10，机器时区 EST（America/New_York）。报告 19:03 EST 建立，每跑完一步更新一次；最后更新 19:46:06 EST。
- 过程随手记在 notes.md；各步原始输出在 out/（soak-20.log、restore.log、demo.log、对应的 .meta、proc-after-*.txt）。

## 结论

| 判据 | 结论 | 一句话原因 |
|---|---|---|
| AC-5 连续 20 个主路径单元（soak-20） | **通过** | 最后一行 `SOAK RESULT: PASS`、退出码 0；20/20 单元通过，1 次正常退出、2 次崩溃、3 次轮转都落在 worker 干活途中且活没丢 |
| AC-6 卸载后逐字节还原 | **通过** | `RESULT: PASS on DS-Bot 0.4.7（repo f6c84a93；试验目录 /tmp/bot-r35-restore）`、退出码 0；清单 A = B（两边都是 12 行 = 8 个文件 + 4 个目录），我自己 cmp 过整份清单，逐字节相同 |
| AC-8 演示脚本 3 遍 | **不通过** | 最后一行 `RESULT: FAIL (2) on DS-Bot 0.4.7 × 3（repo f6c84a9…）`、退出码 1；三遍都从头走到 S8、没有人管，第 2、3 遍通过，第 1 遍在主路径的会话证据上不过：Chief 的收尾只有 `[PASS]`、不含文件名 |

说明：AC-8 正式那一次的结论是上面这行的**不通过**。之后我原样补跑了一次到另一个目录，3 遍都通过（`RESULT: PASS on DS-Bot 0.4.7 × 3`、退出码 0）——两次合计 6 遍里 5 遍通过，第 1 遍那种失败不是必现。补跑只作参考，不改变「按要求跑一遍得到的是不通过」这个结论；详见 AC-8 一节末尾的「补跑」。

---

## AC-5 连续 20 个主路径单元（soak-20）

### 命令、起止、退出码、结论行

命令原文（经我自己写的包装 out/run-step.sh 执行：它只记起止时刻、负载、退出码，按 lead 给的原句 export key，跑完 unset；传给脚本的命令和参数不变。环境变量没有另外处理，是按 lead 给的原样跑的；我继承的 DSH_HOME / DSH_PROFILE / DSH_PROFILE_DIR 原样传了进去，见文末「我做了什么」里的环境处理）：

```sh
HIVEBOT_REPO=/tmp/bot-wt/r35-accept bash /tmp/bot-wt/r35-accept/work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh /tmp/bot-r35-soak
```

- 起止：19:04:29 → 19:14:30 EST，共 10 分 01 秒（其中 fresh-boot 约 2 分 04 秒，soak.mjs 自报 475 秒）。
- 起跑前负载：6.82 / 7.40 / 9.43，iowait 0；结束时 7.06 / 6.79 / 8.11。
- 退出码：0。
- 结论行原文（最后一行）：`SOAK RESULT: PASS`；它的上一行：`fresh-boot=0 soak=0 health-check=0 no-echo=0 chief-native=0 authorship=0`。
- 中间三条结论行原文：fresh-boot `RESULT: PASS on DS-Bot 0.4.7（repo f6c84a93；试验目录 /tmp/bot-r35-soak）`；soak.mjs `RESULT: PASS`；health-check `RESULT: 全链健康`。
- 前提核对：fresh-boot 的 A1 到 A10 全 OK，`prompt_chars=19801 tools=51`（README 里 0.4.7 的辨认依据）。

### 关键读数

20 个单元全部 OK。正常单元的「结果文件」从发出那句话算起；要中断的三个单元（11、15、16）从重启之后算起。

| 单元 | 类型 | 结果文件 | Chief 空下来 | 重启之后 |
|---|---|---|---|---|
| 1 | 正常 | 7.0 秒 | 1.0 秒 | — |
| 2 | 正常 | 5.0 秒 | 8.1 秒 | — |
| 3 | 正常 | 5.0 秒 | 1.1 秒 | — |
| 4 | 正常 | 5.0 秒 | 2.0 秒 | — |
| 5 | 正常 | 5.0 秒 | 3.0 秒 | — |
| 6 | 正常 | 4.0 秒 | 3.1 秒 | — |
| 7 | 正常 | 4.0 秒 | 3.0 秒 | — |
| 8 | 正常 | 6.0 秒 | 1.0 秒 | — |
| 9 | 正常 | 5.0 秒 | 7.1 秒 | — |
| 10 | 正常 | 4.0 秒 | 2.1 秒 | — |
| 11 | 正常退出 | 52.6 秒 | 1.0 秒 | worker 开工 4.1 秒后再等 20 秒才退出；launcher 退出码 0、state.lock 已清；重启后没有暂停的委派，活自己续跑完（不用人点）；worker 共 2 轮 |
| 12 | 正常 | 7.0 秒 | 6.1 秒 | — |
| 13 | 正常 | 5.0 秒 | 1.0 秒 | — |
| 14 | 正常 | 5.0 秒 | 7.1 秒 | — |
| 15 | 崩溃 | 57.0 秒 | 1.0 秒 | worker 开工 8.2 秒后再等 20 秒才 SIGKILL 引擎；launcher 退出码 1、state.lock 留着；重启后 0.1 秒出现暂停的委派（interrupted_tools）→ Continue ok；worker 共 2 轮 |
| 16 | 崩溃 | 51.0 秒 | 1.1 秒 | worker 开工 6.6 秒后再等 20 秒才 SIGKILL 引擎；launcher 退出码 1、state.lock 留着；重启后 0.0 秒出现暂停的委派（interrupted_tools）→ Continue ok；worker 共 2 轮 |
| 17 | 正常 | 8.0 秒 | 10.1 秒 | — |
| 18 | 正常 | 6.0 秒 | 2.0 秒 | — |
| 19 | 正常 | 7.0 秒 | 10.2 秒 | — |
| 20 | 正常 | 6.0 秒 | 2.0 秒 | — |

事件（按时间）：

- 19:08:11 轮转 1（第 7 单元后）：Chief 会话 session-eba2ddd9 → session-c277bb24，插件 509 毫秒跟上。
- 19:09:01 正常退出（第 11 单元）：200 毫秒，launcher {code:0}，state.lock 已清；19:09:04 引擎第 2 次启动就绪（3013 毫秒）。
- 19:10:33 轮转 2（第 14 单元后）：session-c277bb24 → session-e5dffd08，插件 507 毫秒跟上。
- 19:11:01 崩溃（第 15 单元）：SIGKILL 引擎 pid 2045184，launcher {code:1}，state.lock 留着；19:11:04 第 3 次启动（3012 毫秒）。
- 19:12:31 崩溃（第 16 单元）：SIGKILL 引擎 pid 2067548，launcher {code:1}，state.lock 留着；19:12:34 第 4 次启动（3009 毫秒）。
- 19:14:28 轮转 3（第 20 单元后）：session-e5dffd08 → session-d6853fc7，插件 509 毫秒跟上。

汇总行原文（节到「会话目录」为止，后面还有插件库各表的读数）：`汇总：20 个单元里 20 个通过；引擎启动 4 次；轮转 3 次；总耗时 475.1 秒；正常单元耗时中位数 12.2 秒（前 6 个 7.2 秒，后 6 个 8.2 秒）；正常退出后自动续跑 1/1，崩溃后出现暂停的委派 2/2；state.json 2180 → 3164 字节；会话目录 2 → 5`。

- 崩溃和轮转的次数：正常退出 1 次、崩溃 2 次、会话段轮转 3 次、引擎启动 4 次，与事件表一致。三次中断都落在 worker 开工之后（4.1 / 8.2 / 6.6 秒）、再等 20 秒才动手，这时结果文件还没写出来：文件是重启后 52 到 57 秒才落盘的，worker 都重做了 2 轮。
- 五个检查点（开始、单元 11 后、15 后、16 后、结束）读数一致：master 会话数 1，插件 masterId 与 Chief 当前会话一致，权限 workspace-write/ask/decorated=false，泄露的预设 0；Bot 名单前后相同（TEAM_TOOLS + Chief）。
- 插件库：trigger 2 → 23（多 21 条，正好等于发出去的 21 句话，含 1 句暖场），ticket 0 → 0，effect 0 → 0。
- 20 份结果文件：soak-1.txt=ok-1 … soak-20.txt=ok-20，内容全对。
- 文件层证据原文：`no-echo=ok plugin_messages=0 triggers=23 tickets=0 effects=0 problems=[]`；`chief-native=ok problems=[] requests=8 prompt_chars=19801 tools=51`；`worker-wrote: 20 files` / `chief-wrote: none` / `no-author: none` / `AUTHORSHIP: PASS`。
- health-check 原文：`[1/4 引擎] processes=1`、`[2/4 web] port=43104 code=401`、`[3/4 面板] chief=OK eba2ddd9`、`[4/4 SuperAgent] orchestrator=ready masterId=d6853fc7 bind=CONSISTENT`、`[5/5 权限] chief=workspace-write/ask default=workspace-write/ask OK`、`RESULT: 全链健康`。
- 收引擎一行原文：`launcher=2084296 alive=no state.lock=已清 engines=0（应为 no 已清 0）`。
- 跑完盘点（19:14:55）：Xvfb 0、DS-Bot 应用 0、host.mjs 引擎 0（DSH_HOME 在 /tmp/bot-r35-* 下的 0）、我起的其余进程 0。
- 留下的文件：/tmp/bot-r35-soak 共 258M（home-fresh 254M、sa-upgrade-src 3.0M、sa-state-fresh 208K、soak-out 60K、app-unverified 20K）；我这边 out/soak-20.log、soak-20.meta、proc-after-soak.txt 合计不到 100K。

### 判定条件是怎么读的

`SOAK RESULT: PASS` 的条件（soak-20.sh 第 65 行）：soak.mjs、health-check.sh、`fresh_boot_evidence.py --no-echo`、`--chief-native`、`soak-authorship.py` 五个退出码都是 0（fresh-boot 不过会更早以退出码 2 停下）。

soak.mjs（退出码 0 = 一条 FAIL 都没记）：

- 一个单元算过：结果文件内容逐字等于 `ok-N`（发话前驱动先删掉旧文件，所以必须有人重新写）、Chief 连续两次读到空闲、Chief 的轮号至少前进 1、Chief 末条不像报错卡、收尾时没有剩着暂停的委派。
- 整体：20 份文件内容全对；Bot 名单没变；轮转至少 3 次（每次要求会话真的换了、插件 10 秒内跟上、master 会话数 1、权限串和开始时相同）；「重启后到上限也没落盘」的单元为 0；「点了 Continue 没恢复」的单元为 0；trigger 增量等于发出的话数、ticket 和 effect 增量为 0；结束时绑定和权限与开始一致；state.json 不超过开始时的 5 倍加 500K；正常单元按时间先后取前 6 个和后 6 个的中位数，后者不超过前者的 3 倍加 30 秒。
- 每次重启和轮转后的检查点还要求：插件 masterId 等于 Chief 当前会话、master 会话数恰好 1、`presets.leaked` 为空。

外面三层：health-check 要 web 回 401/302、Chief 在、编排面 ready、绑定一致、Chief 权限等于 profile 默认且不是 danger-full-access；`--no-echo` 要求 Chief 的会话里没有插件投进来的 user/message（来源标 dsh-superagent 或 id 带 dsh-superagent: 前缀），并且插件库里主会话每条 trigger 恰好一个判定且是 ignore/watchOnly、没有工单、没有排队卡片；`--chief-native` 要求 Chief 最新一条 request/header 的系统提示不以插件提示开头、含 `How your Bot team works`、带 bash/write/web_search 三个原生工具、没有 `orchestrator_` 开头的工具；`soak-authorship.py` 要求每个 soak-N.txt 在非主会话里有写入调用（write/edit 看路径参数，bash 只看 重定向/tee 的目标），主会话里一个都没有。

### 疑点

1. **「中断真的打断了活」不是通过条件。** 驱动对第 11、15、16 单元无条件做正常退出和 SIGKILL；如果 150 秒内没等到 worker 开新一轮，它只打一行日志就「照样中断」，不记 FAIL。也就是说三次中断都落在活干完之后，这个判据照样能过。这一遍我从日志和 soak.json 核对了：三个单元的 worker 都已开工（4.1 / 8.2 / 6.6 秒），中断在开工 20 秒后，文件是重启后 52 到 57 秒才落盘的，worker 都是 2 轮——确实打断了。同理，「正常退出后自动续跑 1/1、崩溃后出现暂停的委派 2/2」只出现在汇总行里，不进 FAIL 计数（README 写明两种形态都接受）。
2. **正常退出和崩溃的返回值没人看。** `stopGracefully()` 40 秒退不出会升级成 SIGKILL 进程组；`crash()` 找不到引擎子进程时只打一行带 FAIL 字样的日志（用的是 log 不是 fail，不计入失败数）；两个函数的返回值都没人看，launcher 的退出码只写进日志。这一遍日志里是 `{code:0}`（正常退出）和两次 `{code:1}`（崩溃），和 README 描述一致。
3. **健康检查里的两行读的不是试验 home。** soak-20.sh 第 42 行调 health-check.sh 时只给了 DSBOT_TRIAL 和 DSH_HOME，而 health-check.sh 认的是 DSBOT_HOME，没设就退回 `$HOME`——也就是调用方的真实 home。所以输出里 `[0/5 版本] 没有安装记录（没装插件，或是旧安装器装的）；现在运行的 DS-Bot 0.4.7` 和 `[更新] Automatic updates 开着…` 两行描述的是真实 home 下有没有这些文件，不是 /tmp/bot-r35-soak/home-fresh（那里的安装记录其实在，`dsBotVersion: 0.4.7`、`versionState: verified`）。这两行只提醒、不改退出码，所以不影响 PASS；但「装插件时的版本和运行版本一致」这一项在这次 soak 里实际上没读到。副作用：脚本因此对真实 home 下的 `~/.ds-bot/profiles/ds-bot/.hivebot-install.json`、`~/.config/DS Bot/` 下的几个文件做了只读的 sed/grep（我没有去看这些文件在不在）。
4. **`presets.leaked` 是插件自报的数。** leaked 为空这一条，字段确实存在（我在 19:09:25 只读地探了一次运行中引擎的 `/orchestrator/api/state`：`presets.internal` 是 worker、router 两个预设，`presets.listed` 是 standard、ptc、minimal、cordis，交集为空）。但 leaked 是插件自己算的；插件算错的话这个判据看不出来——没核实插件的算法。
5. **`--chief-native` 只看最新一条 request/header。** 整个 soak 里 Chief 收了 21 句话，`requests` 只有 8，说明这个事件不是每次问模型都记一条（没核实 DS-Bot 什么时候写它）。它比的是「最新一条」：系统提示只查一个标记、三个原生工具、没有插件工具，不是整段提示逐字相等。旁证是 prompt_chars 前后都是 19801、tools 都是 51。
6. **退化的门槛很宽。** 前半段中位数 7.2 秒时，门槛是 51.6 秒；state.json 的门槛是开始时的 5 倍加 500K（2180 字节起，即约 511K）。这一遍是 8.2 秒对 7.2 秒、3164 字节，离门槛很远。
7. **「收引擎」那行的 engines=0 数的是启动器，不是引擎。** 它数的是全机 engine-host.mjs 的个数；启动器死了、引擎子进程还活着的话它也是 0。所以我另外按 host.mjs + environ 里的 DSH_HOME 盘点了一遍，是 0。
8. **Bot 等后台任务时 activity 可能显示空闲**（README 自己记的）：这只影响「Chief 空下来」的计时读数，不影响文件内容判定。

## AC-6 卸载后逐字节还原

### 命令、起止、退出码、结论行

命令原文（同样经 out/run-step.sh；另外在包装里加了 `env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR`，原因见文末「我做了什么」；脚本自己第 28 行也会 unset 这三个，所以结果不受影响）：

```sh
HIVEBOT_REPO=/tmp/bot-wt/r35-accept bash /tmp/bot-wt/r35-accept/work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh /tmp/bot-r35-restore /tmp/bot-r35-accept/out/restore
```

- 起止：19:14:57 → 19:15:57 EST，共 60 秒。起跑前负载 7.11 / 6.82 / 8.07，iowait 0。不需要模型 key。
- 退出码：0。
- 结论行原文（最后一行）：`RESULT: PASS on DS-Bot 0.4.7（repo f6c84a93；试验目录 /tmp/bot-r35-restore）`。全文 21 行：17 行 `OK`、0 行 `FAIL`，3 行是 base 和两份清单的行数，最后一行是结论。
- 第一行原文：`base: DS-Bot 0.4.7（基线 0.4.7；试验目录 /tmp/bot-r35-restore）`——基线守卫通过。

### 关键读数

- 清单 A 12 行，清单 B 12 行；R3 一行原文：`R3 安装器管的位置逐字节还原：profiles/ds-bot 下 4 个文件、2 个目录，A = B`。
- 我自己复核：`cmp manifest-A.txt manifest-B.txt` 相同（各 806 字节）；双向 `diff` 无差异；清单 C（卸载后再起停一次之后）也与之相同。
- 「12」是 8 个文件加 4 个目录行：.credentials.yaml、bot/state.json、profiles/ds-bot/{cordis.patch.yml, cordis.yml, package.json, pnpm-workspace.yaml}、profiles/office.patch.yml、storages/workspace.json；目录 storages/、bot/、profiles/、profiles/ds-bot/。
- 其余各条原文：`R3b .ds-bot 其余位置没有多出来的文件/目录（插件没有留下自建的会话或工作区登记）`；`R4 卸载后安装痕迹清干净`；`R5a 插件状态目录默认保留（/tmp/bot-r35-restore/sa-state-restore）`；`R5b 重新接入 rc=0`；`R5c --purge-state 卸载 rc=0`；`R5d --purge-state 删掉了状态目录`；`R6 卸载后的引擎首启正常（清单 C 12 个文件；会话数据不在 A/B 口径内）`；`R6b 卸载后 package.json 里没有 dsh-superagent`。
- 安装确实发生过（R2-provision.out）：`plugin:  installed dsh-superagent from /tmp/bot-wt/r35-accept/app/superagent (source 2288e30a…505fc3)`、`bundle:  registered dsh-superagent into dsh.profile.bundles`、patch 重写、`record:  wrote ….hivebot-install.json`；重装一次是 `plugin:  up to date (source 2288e30a…)`。插件源摘要与 AC-5 里安装记录的 pluginDigest 相同。
- 卸载做了什么（R3-uninstall.out）：`pnpm remove dsh-superagent`、`bundle:  unregistered`、`bundle:  restored …/package.json from package.json.pre-hivebot（逐字节回到接入前）`、删插件目录、删 superagent-src、删安装记录、`profile: no dependencies left — removed node_modules/ and pnpm-lock.yaml`、patch 从备份还原、`state:  kept /tmp/bot-r35-restore/sa-state-restore（加 --purge-state 一并删除）`。
- 卸载后剩下的东西：`.ds-bot` 下与接入前逐字节相同，没有剩；插件状态目录 `/tmp/bot-r35-restore/sa-state-restore` 默认保留（R5a），`--purge-state` 那次删掉了（R5d）；试验目录里还有引擎日志 restore-engine.log。
- 跑完盘点（19:16:41）：Xvfb 0、应用 0、引擎 0、我的进程 0。
- 留下的文件：/tmp/bot-r35-restore 共 9.8M（home-restore）；out/restore/ 里三份清单（A、B、C）和五个原始输出，不到 40K。

### 判定条件是怎么读的

退出码 0 的条件：脚本走到末尾（DONE=1）且 FAIL 计数为 0，由 EXIT trap 打出 `RESULT: PASS`；没走到末尾打 `RESULT: ABORTED`、退出码 2。基线守卫：squashfs-root 的版本必须等于 verified-versions.txt 最后一行（这里是 0.4.7），否则记一条 FAIL、退出码 1。

- R1：空 home 首启、退出后无 state.lock、有 cordis.patch.yml 骨架，记清单 A（每个普通文件一行：权限 + sha256 + 相对路径；每个子目录一行 `d路径/`，不比目录权限和修改时间）。
- R2：provision、重装各 rc=0；接入后引擎起停一次。
- R3：uninstall 后记清单 B，只取 `profiles/ds-bot` 下的行，`cmp` 要求两边逐字节相同。
- R3b：A、B 去掉 profile 目录的行之后做 diff，B 里多出来的行（`>`）必须为空。
- R4：`.ds-bot` 下 5 层以内 find 指定名字（dsh-superagent、superagent-src、.hivebot-install.json、*.pre-hivebot*、pnpm-lock.yaml、node_modules、*.new、*.old、*.uninstall-tmp）一个都没有。
- R5：状态目录默认还在；重新接入 rc=0；`--purge-state` 卸载 rc=0 且状态目录没了。R6：卸载后引擎还能起停；package.json 里没有 dsh-superagent。

### 疑点

1. **脚本自己不断言「中间真的装过」。** 它没有在装好之后记一份清单；如果 provision.sh 什么都没装就回 0，A = B 会自然成立，R6b 也自然成立——这是这个判据里最像「空转通过」的地方。脚本靠的只是 provision.sh 的退出码，重装那行括号里的 `installed|up to date` 是 grep 出来看的，不是断言。这一遍我从 R2-provision.out 和 R3-uninstall.out 核对过，装和卸都真的发生了（见上）。
2. **R3b 只查「多出来的」，不查「少掉的」。** 卸载要是删掉了接入前就有、又不在 profiles/ds-bot 下的文件，R3b 不会报。这一遍我自己做了双向 diff，两个方向都没有差异。
3. **「12 个文件」其实是 12 行**（8 个文件 + 4 个目录行）；目录只比有没有，不比权限和修改时间（README 的口径说明里写了）。
4. **口径比标题窄。** 清单只覆盖 `.ds-bot`；插件状态目录按真实默认位置是 `<home>/.ds-bot/superagent-state`（本判据放在试验目录下的 sa-state-restore），默认卸载会保留它——也就是说真实使用里，默认卸载后 `.ds-bot` 并不是字面上的「整个目录回到接入前」，这是 SPEC §10 的有意设计（R5 单独验），验收时要照这个口径说。R4 的 find 也只到 5 层、只认列出来的名字。
5. **R3b 的前提是「期间 DS-Bot 自己不往 sessions/、storages/ 写」**，依据是作者做过的对照实验（只起停两次、差异 0 行）；我没有重做这个对照——没核实。
6. **R6 那条 `step … 0` 恒为 0**：走到那里就一定记 OK（起不来会在 boot_once 里 exit 1）。

## AC-8 演示脚本 3 遍

### 命令、起止、退出码、结论行

命令原文（在检出 /tmp/bot-wt/r35-accept 里执行；经包装 out/run-step.sh，并在包装里加了 `env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR`）：

```sh
bash scripts/demo/demo-run.sh /tmp/bot-r35-demo /tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage 3
```

- 起止：19:16:44 → 19:26:03 EST，共 9 分 19 秒（脚本自己报「从开始到结束 553.6 秒」）。起跑前负载 6.42 / 6.68 / 7.89，iowait 0；端口 9336、9337 空闲，没有 Xvfb，没有 DS-Bot 进程；curl git Xvfb xwd bc python3 sha256sum node ffmpeg ss 都在。
- 退出码：**1**。
- 结论行原文（最后一行）：`RESULT: FAIL (2) on DS-Bot 0.4.7 × 3（repo f6c84a9；Ubuntu 24.04.5 LTS；运行目录 /tmp/bot-r35-demo）`。它上面一行：`FAIL 有 1 遍没通过（见上面带 [n] 的 FAIL 行）`。
- **与预期对不上**：预期是 RESULT: PASS × 3、退出码 0。实际第 2、3 遍通过，第 1 遍不过。没有 REFUSED、没有 ABORTED，三遍都从 S1 走到了 S8，中途没有人管。
- 被测对象核对：脚本 clone 的是公开仓库，日志 `clone 好了（65.70 秒；提交 f6c84a9）`，结论行里 `repo f6c84a9`，与被测提交相同（我 19:06 用 `git ls-remote` 看过远端 HEAD 和 main 也是 f6c84a93…）。三遍安装的插件源摘要都是 2288e30a…505fc3，与 AC-5、AC-6 里相同。

### 关键读数

每遍一行的 TIMES，原文：

```
TIMES [1] 首启并退出=16.97 安装=57.83 选模型到开场=8.485 健康与模型检查=1.485 主路径=84.61 撤销=1.545 撤销后启动=10.82 这一遍合计=198.1（单位：秒）
TIMES [2] 首启并退出=16.70 安装=13.08 选模型到开场=6.033 健康与模型检查=3.839 主路径=59.99 撤销=1.553 撤销后启动=10.79 这一遍合计=127.2（单位：秒）
TIMES [3] 首启并退出=17.74 安装=17.29 选模型到开场=8.366 健康与模型检查=4.630 主路径=74.55 撤销=1.604 撤销后启动=10.82 这一遍合计=150.8（单位：秒）
TIMES clone=65.70 秒；各遍合计（秒）：第1 遍=198.1 第2 遍=127.2 第3 遍=150.8；从开始到结束 553.6 秒（不含下载 AppImage）
```

| 遍 | 首启并退出 | 安装 | 选模型到开场 | 健康与模型检查 | 主路径 | 撤销 | 撤销后启动 | 合计 | 结果 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 16.97 | 57.83（含构建插件） | 8.485 | 1.485 | 84.61 | 1.545 | 10.82 | 198.1 | **不过**（主路径） |
| 2 | 16.70 | 13.08 | 6.033 | 3.839 | 59.99 | 1.553 | 10.79 | 127.2 | 通过 |
| 3 | 17.74 | 17.29 | 8.366 | 4.630 | 74.55 | 1.604 | 10.82 | 150.8 | 通过 |

主路径判据自己的计时（建成员 / 建群 / 发出到文件落盘 / 发出到群里安静 / 从启动到拿结果）：第 1 遍 .7415 / 3.407 / 45.22 / 66.89 / 84.50 秒；第 2 遍 .6367 / 3.395 / 25.70 / 42.86 / 59.87 秒；第 3 遍 .7206 / 3.407 / 34.14 / 57.33 / 74.42 秒。

第 1 遍不过的三行原文：

```
FAIL [1] 主路径：  FAIL 会话证据：main-path wrapup=FAIL  Chief 发过带文件名的收尾=0 条
FAIL [1] 主路径：  FAIL mp  会话证据脚本没有正常结束（退出码 5），见 /tmp/bot-r35-demo/run-1/main-path/mp-evidence.txt（退出码 5）
FAIL [1] 主路径没走通（看 /tmp/bot-r35-demo/run-1/main-path.txt）
```

- 八项会话证据里 writer、delegated、reported、plugin、native、human、toolerr 七项 ok，只有 wrapup 不过。
- 第 1 遍其余步骤都 OK：文件落盘（发出后 45.22 秒，内容就是 HIVEBOT-A-OK）、群里安静、页面上文件名出现 7 次、页面上没有报错字样、撤销成功（1.545 秒）、Recorder-A 和 classroom-A.txt 都还在、撤销后启动正常（10.82 秒）、这一遍结束时退干净。
- 三遍的 S3 到 S5 读数相同：`version: DS-Bot 0.4.7（验证过）`、`plugin:  installed dsh-superagent from …/Hivebot/app/superagent (source 2288e30a…)`；health-check `[0/5 版本] 装插件时 DS-Bot 0.4.7，现在运行的也是 0.4.7`、`RESULT: SuperAgent 就绪（绑定一致性未核对）`；model-check `RESULT: 模型链路通（http://127.0.0.1:4001/v1，glm-5.3-flash）`。三遍撤销的输出与 AC-6 里看到的逐项相同，状态目录按默认保留在各自 home 的 `.ds-bot/superagent-state`。
- 三遍都是 `NOTE AppImage 直接启动没出窗口（dlopen(): error loading libfuse.so.2）` 之后解包启动（6.668 / 6.403 / 7.432 秒，1.4G）——与留证那次一致。
- 跑完盘点（19:27:28）：Xvfb 0、DS-Bot 应用 0、host.mjs 引擎 0、我的进程 0；端口 9336、9337 无监听。
- 留下的文件：/tmp/bot-r35-demo 共 2.6G（home0 918M（clone 的仓库和 AppImage 副本）；run-1/home 1.7G 是没过的那一遍的现场，按脚本设计保留；run-2、run-3 的 home 脚本已删）；shots/ 里 12 张截图。

### 第 1 遍为什么不过（只读现场查到的）

我用自己写的只读脚本 out/dump-session.py 看了 run-1 的会话记录（没有改任何东西）：

- 19:20:05 Chief 在群会话里调了 `delegate_work`（to: Recorder-A，任务里带 classroom-A.txt），19:20:08 说「已派给 Recorder-A，等它创建好后会在群里回复文件名」。
- 19:20:42 Recorder-A 用 write 写了文件、读回核验、`post_to_group`，19:20:45 在群里回了带文件名的那句。
- 19:20:45 Chief 收到「Recorder-A finished the work you asked for」，19:20:49 回了一句 **`[PASS]`**——不含文件名。所以「Chief 发过带文件名的收尾=0 条」。
- 对照第 2 遍的截图（shots/result-2.png）：Chief 的收尾是「任务完成 ✅ Recorder-A 已在团队工作区创建 classroom-A.txt，内容确认为一行 HIVEBOT-A-OK，我已核实无误。」

所以不过的直接原因是 Chief 收尾那句话的内容：派活、写文件、群里回报、撤销都成了，收尾没有提到文件名。这更像模型回答的随机性（DEMO-SCRIPT 第 9、10 节写了回答有随机性），不是安装器或插件出错；但按判据原文，这一遍就是不过。

一个没查清的现象：Chief 那句 `[PASS]` 在 8 秒之后的页面文字和截图（shots/result-1.png）里都没有出现，群聊停在 Recorder-A 那条消息上。是界面没显示这句，还是显示成了我没认出的形式，我没核实。

### 判定条件是怎么读的

demo-run.sh 是驱动：clone 公开仓库一次、核对 AppImage 的 sha256，然后每一遍走 S1 到 S8。结论由 scripts/lib/verdict.sh 出：脚本显式走到最后（v_done）、没有记过任何失败、没被中断、退出码 0 → `RESULT: PASS`、退出码 0；记过失败 → `RESULT: FAIL (n)`、退出码 1；没跑完 → ABORTED、退出码 4；前提不成立 → REFUSED、退出码 2 或 3。最后还要求通过的遍数等于遍数。

每一遍里会记失败的主要条件：

- 开头：这台机器上已经有 DS-Bot 应用或引擎在跑、调试口 9336/9337 被占、缺工具或缺 key → REFUSED，什么都不起。
- S1：应用起不来；Browser.close 之后 40 秒内应用或引擎进程还在；state.lock 还在；profile 骨架没建出来。
- S3：安装 rc 不是 0，或输出里没有 `version: DS-Bot …（验证过）` 和 `plugin:` 行。
- S4：60 秒没有窗口页；首屏没有 glm-5.3-flash；点模型后 60 秒没出开场；引擎进程环境里带 key 的个数不是 1。
- S5：health-check rc 不是 0 或 RESULT 不是「SuperAgent 就绪」；model-check rc 不是 0；之后应用没退干净。
- S6：主路径判据 main-path-walk.sh rc 不是 0。它判界面步骤（建成员并落盘核对职责、建群、发消息、5 分钟内文件落盘且内容逐字相符、4 分钟内群安静 8 秒、页面上文件名不少于 3 次、没有报错字样、退出干净）加八项会话证据：结果文件是成员在群会话里写的且 Chief 没写过；Chief 调过 delegate_work 且点到成员；成员发过带文件名的回复；Chief 发过带文件名的收尾；所有会话里插件投进来的消息为 0；Chief 主会话最新一次请求是原生的；人发的带文件名的转投恰好 1 条、不重复；相关会话里 isError 的工具结果为 0。
- S7：撤销 rc 不是 0，或插件目录、安装记录还在；state.json 里没有 Recorder-A；classroom-A.txt 不在。
- S8：撤销后 60 秒没有窗口页、页面上没有 Chief、没退干净。任何计时读数为空或不是数字也记失败。

### 疑点

1. **被测对象是 GitHub 上的 main，不是检出。** 安装器、主路径判据、健康检查都从 clone 下来的仓库里跑；检出只提供 demo-run.sh 和它 source 的 verdict.sh、ac1-lib.sh、wait-window.sh。这次 clone 到的是 f6c84a9，和被测提交一致；以后 main 一动，同一个检出演示测到的就不是它自己——结论行里的 `repo <短 sha>` 要每次对一下。
2. **「引擎」那一半的进程检查在这台机器上是空的。** demo-run.sh、main-path-walk.sh、ac1-lib.sh 里的 `engine_pids()` 要求 `ps -o comm=` 等于 node；DS-Bot 自带的 node 是 v24.21.0，它的进程 comm 是 MainThread（系统 node v22.23.4 才是 node）。我在 19:19:25 和 19:19:42 两次现场取样（out/proc-demo-mid.txt）：host.mjs 引擎明明在跑，按 `engine_pids()` 的口径得到的是空。所以「应用和引擎都退干净」这几条实际只看了应用进程，开头「已经有 DS-Bot 在运行」的守卫也只看得见图形应用。这几条能算数，是我事后自己按 host.mjs + environ 里的 DSH_HOME 盘点补证的：步骤之间和全部跑完，引擎都是 0。留证的那次也在同一台机器上跑，同样受影响。
3. **wrapup 这一项取决于 Chief 收尾的措辞。** Chief 回一句不带文件名的话就不过；三遍里出一遍的概率没有数据。README 第 10 节提到「Chief 的开场、成员的开场提问每次不一样」，没有把收尾列为会波动的点。
4. **页面上「文件名出现不少于 3 次」不等于三方面都说了。** 第 1 遍这条是过的（7 次），靠的是我发的那句、Chief 派活时转述的任务、Recorder-A 的话和侧栏预览；Chief 的收尾不含文件名，是会话证据那一项抓出来的。
5. **FAIL 后面的数字不是不过的检查项数。** 第 1 遍日志里有三行 FAIL，结论行却是 FAIL (2)：前两行是在管道的子 shell 里打的，计数器没加上；真正计数的只有「主路径没走通」和最后的「有 1 遍没通过」。不影响结论的方向，但数字和行数对不上。
6. **「没有人工干预」的口径**：脚本不接收任何输入，出错就停并报出来；隐私框、更新框由脚本点掉，退出用调试接口代替托盘菜单（Xvfb 里没有托盘和窗口管理器）。这是 README 写明的边界，不代替真桌面上的人工演练。
7. **桌面安装口径下的健康检查不查 Chief 和绑定**（`SuperAgent 就绪（绑定一致性未核对）`：拿不到 token）；查全链的是 AC-5 的无界面口径。
8. **第 1 遍的安装比后两遍慢 40 多秒**（57.83 对 13.08 / 17.29）：第一次在构建插件，后两遍的 clone 里已有构建产物——README 说明了。

### 补跑一次（只为看第 1 遍的失败是不是偶发；不替代上面的正式结论）

同一条命令，运行目录换成 /tmp/bot-r35-demo-2（同样在检出里执行、同样加了 `env -u` 那三个变量；脚本、文档、产品代码都没动）：

```sh
bash scripts/demo/demo-run.sh /tmp/bot-r35-demo-2 /tmp/bot-demo-047/DS-Bot-0.4.7-linux-x86_64.AppImage 3
```

- 起止：19:27:50 → 19:41:30 EST，共 13 分 40 秒（脚本自报 814.4 秒；其中 clone 303.5 秒，起头几分钟网络很慢，提交同样是 f6c84a9）。中途 1 分钟负载到过 17.5，没超过 25。
- 退出码：0。最后一行原文：`RESULT: PASS on DS-Bot 0.4.7 × 3（repo f6c84a9；Ubuntu 24.04.5 LTS；运行目录 /tmp/bot-r35-demo-2）`；上一行 `NOTE 每一遍都走完了（通过 3 遍，没通过 0 遍）`。日志里 0 行 FAIL、53 行 OK。
- 每遍的 TIMES 原文：

```
TIMES [1] 首启并退出=16.88 安装=55.82 选模型到开场=8.364 健康与模型检查=2.080 主路径=86.67 撤销=1.832 撤销后启动=11.95 这一遍合计=201.2（单位：秒）
TIMES [2] 首启并退出=17.08 安装=18.03 选模型到开场=8.411 健康与模型检查=4.459 主路径=66.95 撤销=1.617 撤销后启动=11.39 这一遍合计=145.1（单位：秒）
TIMES [3] 首启并退出=17.08 安装=18.40 选模型到开场=8.417 健康与模型检查=5.208 主路径=73.49 撤销=1.664 撤销后启动=11.38 这一遍合计=152.0（单位：秒）
```

- 主路径内部计时（建成员 / 建群 / 发出到文件落盘 / 发出到群里安静 / 共）：第 1 遍 .6934 / 3.387 / 43.59 / 69.27 / 86.48 秒；第 2 遍 .6926 / 3.400 / 25.05 / 49.73 / 66.82 秒；第 3 遍 .7297 / 3.400 / 31.51 / 55.70 / 73.37 秒。
- 怎么看：两次一共 6 遍，5 遍通过。第一次第 1 遍那种「Chief 收尾不带文件名」第二次没有再出现——所以它不是必现，但确实会发生。**这不改变正式结论**：按 lead 的要求从头跑一遍得到的就是上面那个 FAIL；补跑只是多一个数据点，说明这一项会受模型回答的影响而偶发不过。
- 跑完盘点（19:41:56）：Xvfb 0、应用 0、引擎 0、我的进程 0。/tmp/bot-r35-demo-2 共 1.1G（三遍都过了，home 都被脚本删掉；剩 home0 1.1G 里的 clone 和 AppImage 副本、steps/、shots/、demo.log）。

---

## 我做了什么、没核对什么、留下的进程和文件

**做了什么**

- 核对检出：HEAD 是 f6c84a93038c0b5933d7f48f052e527b4332429a、游离、`git status --short` 为空（AC-5 之前、AC-8 之前、全部跑完各看一次，都是空）。
- 三个脚本按 AC-5 → AC-6 → AC-8 的顺序跑，一个跑完再跑下一个，没有同时跑。每步起跑前记了 uptime（1 分钟负载 6.4 到 7.1，iowait 0，都低于 25），跑完盘点了进程和文件大小。
- 自己写了四个仪器，都在 out/ 下：run-step.sh（包装：记起止时刻、负载、退出码；按 lead 给的原句 export key，跑完 unset；AC-8 那一步用 STEP_CWD 切到检出里执行）、count-proc.sh（只读盘点进程；environ 只取 DSH_HOME 和 HOME）、dump-session.py（只读会话记录，用来查第 1 遍为什么不过）、check-leak.sh（跑完后只数哪些文件里含 key，只列路径、不打印）。
- 环境处理（不动仓库）：AC-6 和 AC-8 的命令前面加了 `env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR`。原因：我这个子代理的 shell 继承了宿主 DSH 的这几个变量，指向真实数据目录（DSH_HOME=/home/lingxufeng/.dsh 等）；AC-6 的脚本第 28 行自己会 unset 这三个；AC-8 的 demo-run.sh 起应用那一处自己用 `env -i`（只传 HOME、PATH、LANG、DISPLAY、TMPDIR），其余子脚本按参数和各自的变量工作，我读到的代码里没有用这三个变量，所以加上它应当不改变脚本行为，只是不让真实路径传下去。AC-5 是按 lead 给的原命令跑的，没有加：soak-20.sh 给 soak.mjs 自己去掉了这三个变量，但 fresh-boot.sh 那一段只 export 了 HOME 和 DSH_HOME，我继承的 DSH_PROFILE=desktop、DSH_PROFILE_DIR=/home/lingxufeng/.dsh/profiles/desktop 原样传给了它（DSH_HOME、HOME 被 fresh-boot.sh 覆盖成试验目录）。
- 另外做了一次不在要求里的事：AC-8 第一次的结果与预期不符之后，原样不动地又补跑了一次到 /tmp/bot-r35-demo-2，只为判断是不是偶发（见上面「补跑」一节）。没有改脚本、文档或产品代码，没有重试到通过为止。
- 规矩：没有用 sudo、没有装系统包、没有 pkill/killall、没有手动起 DS-Bot、没有跑 pytest 和 accept.sh、没有 push/PR/发消息。

**没核对什么**

- 没有做变异：三个判据「该红的时候会不会红」只靠读脚本和看输出判断，没有用改坏的插件或安装器实际验证过。
- AC-6 里「期间 DS-Bot 自己不往 sessions/、storages/ 写」这个前提（作者的对照实验）没有重做。
- DS-Bot 什么时候写 `request/header` 事件、插件怎么算 `presets.leaked`，没有核实。
- 第 1 遍 Chief 那句 `[PASS]` 为什么没出现在页面上，没有查清。
- 没有在真桌面上看界面；截图只看了两张（第 1 遍和第 2 遍的结果页）。
- 补跑那一次的会话记录没有逐条看，只看了结论和日志。
- AC-5 的 fresh-boot 那一段是带着继承来的 DSH_PROFILE、DSH_PROFILE_DIR 跑的（见上面「环境处理」）。fresh-boot 起的引擎有没有读这两个变量、有没有因此碰真实的 profile 目录，我没有核实：没有去读引擎在这一点上的代码，按规矩也没有去看 /home/lingxufeng/.dsh。能确定的是 fresh-boot.sh 把 HOME 和 DSH_HOME 都指到了试验目录，后面 soak.mjs 那一段是不带这三个变量跑的。
- AC-8 的子脚本（安装器、健康检查、模型检查、主路径判据）有没有在哪个分支里读继承来的 DSH_HOME / DSH_PROFILE，没有逐行确认；能确认的是 demo-run.sh 起应用用的是 `env -i`，以及我跑的时候这些变量已经去掉了。

**要如实说的三件事**

1. AC-5 跑的时候，soak-20.sh 调 health-check.sh 没传 DSBOT_HOME，health-check.sh 退回去读了调用方真实 `$HOME` 下的几个路径（`~/.ds-bot/profiles/ds-bot/.hivebot-install.json`、`~/.config/DS Bot/update-prefs.json`，以及两个候选地址文件），都是只读的 sed/grep/ls；我没有去看这些文件在不在。这是 lead 给的原命令在宿主环境下的行为，我没有事先料到。AC-6、AC-8 的调用方式没有这个问题。
2. 我有一次读 soak 引擎的 /proc/<pid>/environ 时，过滤模式写成了 `DSH_[A-Z_]*`，把 `DSH_LITELLM_API_KEY` 的值也带出来显示在了我这一侧的工具输出里。它没有写进任何文件，也不在本报告里；但 key 在这个子会话的记录里出现过一次，要不要轮换请 lead 判断。
3. 判据脚本自己在检出里生成了一个被 .gitignore 忽略的文件：`/tmp/bot-wt/r35-accept/scripts/__pycache__/fresh_boot_evidence.cpython-313.pyc`（19:14，soak-authorship.py import 时产生的）。我没有删它，检出的 `git status --short` 仍为空。

**留下的进程**：没有。全部跑完的盘点（19:41:56）：Xvfb 0、DS-Bot 应用 0、host.mjs 引擎 0（DSH_HOME 在 /tmp/bot-r35-* 下的 0）、我起的其余进程 0。

**留下的文件**（都在 /tmp 下，都是我或三个脚本建的）：

| 路径 | 大小 | 内容 |
|---|---|---|
| /tmp/bot-r35-accept/ | 约 172K | verdict.md、notes.md、out/（三步的 .log/.meta、proc-after-*.txt、proc-demo-mid.txt、restore/ 清单与原始输出、四个仪器脚本） |
| /tmp/bot-r35-soak/ | 258M | AC-5 的试验目录：home-fresh 254M、sa-upgrade-src 3.0M、sa-state-fresh、soak-out |
| /tmp/bot-r35-restore/ | 9.8M | AC-6 的试验目录：home-restore、restore-engine.log；状态目录已被脚本的 --purge-state 删掉 |
| /tmp/bot-r35-demo/ | 2.6G | AC-8 第一次：home0（clone 的仓库 + AppImage 副本）、run-1/home 1.7G（没过那一遍的现场）、run-2、run-3 的 main-path 输出、steps/、shots/、demo.log |
| /tmp/bot-r35-demo-2/ | 1.1G | AC-8 补跑：home0（clone 的仓库 + AppImage 副本）、三遍的 main-path 输出、steps/、shots/、demo.log |