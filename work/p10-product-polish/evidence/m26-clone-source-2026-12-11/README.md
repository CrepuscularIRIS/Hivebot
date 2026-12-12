# m26 · 第 38 轮：合并前的验收清单测得到被测的提交了（K-075）；20 单元判据只数自己起的引擎（K-078）（2026-12-11 07:23–20:54:13，分支 `p10-r38-clone-source`，PR #70；合并前的只读审查没有写完结论，照它的笔记返修，返修之后另请一位审查者复核了六次，见「只读审查」一节）

**一句话结论**：K-075、K-078 都改了，只动验收脚本和它们的测试，产品代码、安装器和教程没动。合并前跑的入库验收清单 14 步全部和期望一致（作者跑的，被测 `d22d100f`），这一遍第 11、12 步克隆到的就是 `d22d100f`——K-075 说的那一处（合并前跑的清单，第 11、12 步测的是公开仓库当时的主干，不是被测提交）修好了。20 单元判据也过了（20/20，621.4 秒），收引擎那一行现在写的是「只数这个试验 home 的引擎」的两个数。合并前的只读审查写到一半，那一段会话就结束了，结论段没有写（它的笔记原样收在 reviews/）；作者照笔记返修，返修之后变异、全量、20 单元和清单都在 `fa85326b` 的干净检出上又跑了一遍，见各节的「返修之后」。返修之后另请的一位只读审查者复核了返修和整个 PR：通过，必改 1 条、不阻塞 10 条，都处置了（提交 `b9abbf4e`）。处置之后那一遍清单第 5 步不过，查出是第 2 步的判据停引擎太早、留下的状态在第 5 步被撞上（K-081，不是这次改动引入的，也不是崩溃恢复的问题）；改了判据（提交 `c246752e`）之后整套重来：变异、全量和清单都在 `c246752e` 的干净检出上跑过，清单 14 步全部和期望一致，见各节的「只读复核之后」。 第二次复核（通过，必改 0 条、不阻塞 8 条）之后又改了出错时的两处说明并补 5 条测试（`27e718e3`）；第六遍在 `d5ed77e4` 的干净检出上整套重来，清单 13 步一致、1 步不一致——不过的是第 7 步：界面核对第 3 项点错了一行（K-082，判据脚本自己的毛病，见「第七遍」）；重跑时查出补的断言里有一条钉不住轮询间隔，提交 `e95721d1` 改了那一行测试，用到它的三批变异和全量在它的干净检出上又跑了一遍；提交 `a92f74d1` 修了第 7 步的那一下之后，第七遍在最终提交 `a92f74d1` 上整套重来，清单 14 步全部和期望一致；第三次复核（通过，必改 0 条、不阻塞 7 条）之后又给 goto_team 的测试加了钉（提交 `a592d613`），第八遍在最终提交 `a592d613` 上第 2 步不过（A4-worker 偶发：Chief 在 180 秒里没把第一件活派出去，K-019 那一类），第九遍在同一个提交上整套重来，清单 14 步全部和期望一致。

## 怎么做的

| 项 | 内容 |
|---|---|
| 被测 | 分支 `p10-r38-clone-source`（基于 main `08b0d635`）上的提交，见下一节（第一版两个；只读审查之后返修三个，审查者的记录入库一个，补清单一个，开场判据一处，只读复核之后两个：处置一个，第 4 遍清单第 5 步不过之后改判据一个）；第二次复核之后三个：出错时的说明和测试一个，它的文档守卫一个，钉住轮询间隔的断言一个 |
| 检出 | 变异、全量、20 单元和清单都在同一个干净检出 /tmp/bot-wt/r38m（`d22d100f`，每一段起跑之前 `git status --porcelain` 为空）上，一件跑完再起下一件；返修之后的变异、全量、20 单元和清单在 /tmp/bot-wt/r38k（`fa85326b`）上，同样；只读复核之后的变异、全量和清单，第四遍在 /tmp/bot-wt/r38l（`b9abbf4e`）上，改判据之后的第五遍在 /tmp/bot-wt/r38n（`c246752e`）上，同样（20 单元没有重跑，它的脚本没动）；第二次复核之后第六遍的清单和前几批变异在 /tmp/bot-wt/r38q（`d5ed77e4`）上，同样（20 单元同样没有重跑）；之后用到 crash_probe_test.py 的三批变异和全量在 /tmp/bot-wt/r38q2（`e95721d1`，只改了一行测试）上；第七遍、第八遍、第九遍在同一个检出（`a92f74d1`；第八遍之前换成 `a592d613`）上 |
| 驱动 | 变异和全量：`patches/mut-b.sh`；20 单元：`patches/soak-b.sh`；清单：`patches/accept-run.sh`（在 m23、m24、m25 归档的那一份上加了 `ACCEPT_CLONE_URL` 透传，和「输出目录里已有记录就拒绝」）；返修之后：`patches/rerun-3.sh`（依次跑变异、开场判据的变异、全量、清单、20 单元；去掉了继承的 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR——它们指向真实的数据目录，判据用不着）；只读复核之后：`patches/rerun-4.sh`、`patches/rerun-5.sh`（第四遍、第五遍：变异三批、全量、清单；20 单元不重跑）。key 只进环境变量，不打印、不落盘；第二次复核之后：`patches/rerun-6.sh`（第六遍：以前各批变异原样重跑、作者新的一批、全量、清单；20 单元不重跑）；第七遍：`patches/rerun-7.sh`、第八遍和第九遍：`patches/rerun-8.sh`（都是全量、清单） |
| 时间 | 07:23 开工；变异 08:06:53–08:11:23；全量 08:11–08:15；20 单元 08:15:32–08:27:50；清单 08:27:50–08:48:18。返修：11:16 接手，改和测试到 11:45（提交 `bbcce844`、`ab2c911a`、`b5a91a57`、`8bbd5bc7`）；补清单 `e1de334c`（12:11）、修开场判据 `fa85326b`（12:56）；第三遍：变异 12:56:23–13:11:36、开场判据的变异到 13:11:40；全量到 13:15:24；清单到 13:36:40；20 单元到 13:46:43。只读复核 13:55–14:40；处置提交 `b9abbf4e`（14:48）；第四遍 14:48:52 起跑：变异到 15:02:15、开场判据的变异到 15:02:17、复核那几处的变异到 15:04:12；全量到 15:07:50；清单到 15:30:02（第 5 步不过）；改判据 `c246752e`（15:45）；第五遍 15:46:05 起跑：变异到 15:59:35、开场判据的变异到 16:01:14、复核那几处的变异到 16:01:32；全量到 16:05:09；清单到 16:25:30。第二次复核 16:40–16:58；处置 17:00–17:04（提交 `27e718e3`、`d5ed77e4`）；第六遍 17:05:22 起跑：四批 87 项到 17:18:48、开场判据的变异到 17:18:51、复核第一轮那 9 处到 17:20:48、它的 33 项到 17:26:52、重做的 2 项到 17:27:26；清单到 17:51:27；钉住轮询间隔的断言（提交 `e95721d1`，17:36）之后第二段 17:36:50 起跑：第二轮 18 项到 17:37:02、补做 3 项到 17:37:04、E01–E06 到 17:37:10；全量到 17:41:50。第七遍（提交 `a92f74d1` 修了第 7 步，K-082）18:05:14 起跑：全量到 18:08:52、清单到 18:28:49。第三次复核 18:39–18:46；提交 `a592d613`（18:53）；第八遍 18:53:59 起跑：全量到 18:57:37、清单到 19:13:03；第九遍 19:13:59 起跑：全量到 19:17:35、清单到 19:39:14 |
| 平台 | Linux，DS-Bot 0.4.7（AppImage），无界面（Xvfb） |

## 改了什么

| 提交 | 时间 | 内容 |
|---|---|---|
| `3daccf77` | 08:04:58 | 五份脚本和三份测试；ACCEPTANCE 的 pytest 行 393 → 404；三个脚本被改了的证据目录重生成 SHA256SUMS |
| `d22d100f` | 08:05:43 | 测试里故意写的假令牌换了个扫凭证的模式不会命中的写法；清单多一条 scp 写法的测试 |
| `bbcce844` | 11:39:36 | 返修：新 `scripts/lib/clone-source.sh`（`clone_kind`、`clone_failed_note`），走查、演示、清单三份都从它取；地址后面带着 ? 或 # 的也不写；clone 失败而地址不进输出时不收 git 的报错；清单结尾自己核对第 11、12 步克隆到的提交；20 单元的 RESULT 行后面带上那句话；三份测试 19 → 37 条；ACCEPTANCE 的 pytest 行 404 → 422；三个脚本被改了的证据目录重生成 SHA256SUMS |
| `ab2c911a` | 11:41:34 | 测试再补两处：假的走查、演示脚本各多打一行更早的 RESULT（清单读的是最后一行）；演示脚本在地址可以写时 clone 失败的报错引得到。pytest 行 423 |
| `b5a91a57` | 11:44:22 | 测试再补一处：ac1-lib.sh 取库之后两个函数都要认 |
| `8bbd5bc7` | 11:45:06 | 只读审查者的进度笔记和变异记录入库（reviews/；它没有写结论） |
| `e1de334c` | 12:11:29 | 补 m26 的 SHA256SUMS：上一个提交收了 reviews/ 的 9 个文件，却没有重生成清单——在它的干净检出上全量是 1 failed（evidence_checksums_test）。只重生成清单，脚本和测试没动。第二批的第二遍在这个提交的干净检出上跑完了四段（清单第 8 步不一致，见下一行） |
| `fa85326b` | 12:55:54 | 开场判据 A3（`scripts/fresh_boot_evidence.py`）：Chief 在首条人类消息之前开过场时，后面回答里的「Chief of Staff」不再当成迟到的开场——第二遍重跑清单第 8 步的假 FAIL（K-080）；测试多 3 条，pytest 行 423 → 426。第二批（第三遍）的数都在这个提交的干净检出上 |
| `b9abbf4e` | 14:48:30 | 只读复核之后（通过，必改 1 条、不阻塞 10 条）：`scripts/lib/clone-source.sh` 的 scp 写法后面带着 ? 或 # 时也不写地址；验收清单结尾的核对读得到走查的不通过行、读不到被测的提交时不说一致；测试多 5 条（`clone_source_test.py` 25 → 29、`fresh_boot_evidence_test.py` 66 → 67），pytest 行 426 → 431。第四遍（清单第 5 步不过）的数在这个提交的干净检出上 |
| `c246752e` | 15:45:30 | 第四遍第 5 步不过之后改判据（K-081）：`fresh-boot.sh` 停引擎之前等 worker 接的第一件委派做完（A4.1）；`fresh_boot_evidence.py` 多 `--work-status`；探针 `newpart-idle` 超时带最后一次返回；测试多 11 条，pytest 行 431 → 442。第五遍的数在这个提交的干净检出上 |

| `6e5d3d69` | 16:40:16 | 第四遍、第五遍的证据入库；只读复核的记录和 10 条意见的处置表；K-081 的诊断材料和已知缺陷那一行；幻觉日志 H-200 到 H-202 |
| `27e718e3` | 17:03:50 | 第二次复核之后改判据的两处出错说明（读不到委派状态时那一行说「读不到」并带原因；连接出错也算读不到、退出码 4），测试多 5 条，pytest 行 442 → 447。**这个提交带着一条红的全量推上去了**（文档守卫 1 条，见下一行和幻觉日志 H-203） |
| `d5ed77e4` | 17:04:25 | 修 ACCEPTANCE 的 pytest 行（同一行里 crash_probe_test.py 的旧说法和新的条数矛盾）；文档守卫 32 passed |
| `e95721d1` | 17:36:39 | 钉住轮询间隔的那条断言连着换行符一起比（之前「3000」是「30000」的子串，复核者的 M15 照样存活；先红后绿）。只动一行测试，收集到的条数不变 |
| `a92f74d1` | 18:04:46 | 界面核对的第 3 项：打开 Team 页的那一下改成按左栏那一项的坐标点、点错会再点（K-082，第六遍清单第 7 步不过的原因）；新测试 3 条，pytest 行 447 → 450。产品代码没动 |
| `a592d613` | 18:53:30 | 界面核对的第 3 项（续）：goto_team 的测试钉住成功的条件、点的坐标和等的次数（第三次复核第 6 条）；同名的钮取页面顺序里最后一个；测试 3 → 8 条，pytest 行 450 → 455。产品代码没动 |

再往后的提交只收证据、补文档，见 PR #70 的正文。

| 文件 | 改法 |
|---|---|
| scripts/lib/`engine-pids.sh` | `engine_pids [<home 目录>]`：给了 home 目录，就只数 DSH_HOME（两边都过 `readlink -f`）等于 `<home>/.ds-bot` 的引擎进程；不带参数时的行为一字不变 |
| m3-soak-20-2026-12-08/scripts/`soak-20.sh` | 收引擎之前先数一次（`BEFORE`），收之后再数一次，两次都只数这个试验 home 的引擎；汇总那一行写两个数；收之前就数不到时打一行「注意」 |
| m1-clean-install-2026-12-09/scripts/`ac1-lib.sh` | `user()` 把后面的参数原样交给命令（`"$@"`），不再拼成一个字符串 |
| m1-clean-install-2026-12-09/scripts/`ac1-walk.sh` | 开关 `AC1_CLONE_URL`（默认还是教程写的公开地址，新人照教程走不变）；地址当位置参数交给 git clone，不进模拟机的环境变量；S0.1 那一行和结论行写 clone 的来源：本地检出，或地址原样；带着用户名或令牌的地址不写 |
| m15-wait-window-2026-12-09/scripts/`accept.sh` | 开关 `ACCEPT_CLONE_URL`（默认 = 被测的检出）；传给第 11、12 步；汇总头多一行「第 11、12 步 clone 自：…」，本地的路径不写 |
| scripts/tests/`clone_source_test.py`（新，8 条） | 走查 4 条：默认还是公开地址；指向带空格的本地检出也克隆得到；地址原样写、带着令牌的不写；结论行写来源。清单 4 条：默认把被测的检出传给两步；给了地址也传得到；带令牌的地址传得到但不进汇总；scp 写法当路径 |
| scripts/tests/`engine_pids_test.py`（4 条） | 多 1 条：给了 home，只列出在那个 home 上起的引擎（符号链接、末尾斜杠、`.ds-bot-old` 的写法都认；别的 home 的、不带的、名字像的都不算） |
| scripts/tests/`verdict_rerun_findings_test.py`（7 条） | 多 2 条、改 1 条，都是 20 单元收引擎那一段：带着自己的引擎收完是 0、不出「注意」、旁观替身还活着；没有启动器时出「注意」；静态那条改成断言带 home 的写法 |
| docs/product/`ACCEPTANCE.md` | pytest 行：404 条全过 |

返修改的（提交 `bbcce844` 到 `b5a91a57`；都是只读审查者的笔记里指出和顺带查出来的，见 reviews/README.md）：

| 文件 | 改法 |
|---|---|
| scripts/lib/`clone-source.sh`（新） | `clone_kind <地址>`：输出里怎么称呼 clone 的地址，只留这一份判断——地址原样（http、https、git、ssh 开头，不带用户名或令牌，后面没有 ? 或 #；scp 的写法）；本地检出；地址（带着用户名或令牌，不写）；地址（后面带着 ? 或 #，不写）。`clone_failed_note <退出码> <说法>`：clone 失败、而地址不进输出时，用它代替 git 的报错 |
| m1-clean-install-2026-12-09/scripts/`ac1-lib.sh` | 取这一个库，两个函数都要认，取不到退出 2 |
| m1-clean-install-2026-12-09/scripts/`ac1-walk.sh` | 自己那份判断删掉，改从库取；clone 失败而地址不进输出时，不收 git 的报错（里面带着路径、查询串里的令牌），改收一句；地址本来就可以写时报错照收 |
| scripts/demo/`demo-run.sh` | 同上。以前 D1 那一行原样写 clone 的地址——清单把被测的检出交给它之后，第 12 步的输出里就是本机的路径（就是上一批 rerun-accept/out/12-demo.txt 里那一行）；git 的报错也收进文件，失败时结论那一行引得到它 |
| m15-wait-window-2026-12-09/scripts/`accept.sh` | 自己那份判断删掉，改从库取；结尾自己核对第 11、12 步克隆到的提交（各自最后一行 RESULT 里的 repo）是不是被测的提交：对不上，每一步多算一步不一致；没读到只说一声，不重复算；设了 `ACCEPT_CLONE_URL` 时不比。这几行加在「结束时」之前（读汇总的脚本取最后两行） |
| m3-soak-20-2026-12-08/scripts/`soak-20.sh` | 收之前没数到这一遍的引擎时，两行 RESULT 的后面也带上那句话（以前只在上面另起一行，只看结论行的人看不到）；不进 PASS 条件 |
| scripts/tests/`clone_source_test.py`（8 → 25 条） | 库 4 条（18 种地址逐个认、失败那一句、被点进去只定义函数、三份脚本从库取且自己不留判断）；走查多 3 条（本地路径 clone 失败、查询串里的令牌、地址可以写时报错照收），「地址原样或带着令牌」那条改成把 18 种地址都过一遍（每一种都核对 clone 的命令是把地址当单独一个参数传的）；演示 6 条（默认地址、带空格的检出、带着令牌或查询串的地址不写、本地路径 clone 失败、地址可以写时报错照收、查询串里的令牌）；清单多 4 条（自己核对、测了别的提交要多算、没读到不多算、这几行在汇总最后两行之前），带令牌的那条换成 http 地址、查询串那条新加 |
| scripts/tests/`engine_pids_test.py`（4 → 5 条） | 多 1 条：名字以 DSH_HOME 结尾的另一个变量（真引擎的环境里有 `DS_BOT_USER_DSH_HOME`）排在前面也不算 |
| scripts/tests/`verdict_rerun_findings_test.py`（7 → 8 条） | 多 1 条（RESULT 行带话的静态断言）、改 3 条（演示 D1 那一行不写地址；两条行为测试多断言结论行带不带话） |
| scripts/`fresh_boot_evidence.py`（重跑清单时改的，`fa85326b`） | `judge_a3`：首条人类消息之前 Chief 开过场（有文字的一条 assistant 消息）之后，再出现带「chief of staff」的消息不判 FAIL，交给「kickoff relay 之后先于人开口」的第二锚；之前没有开过场的仍是 FAIL。只带工具调用、没有文字的 assistant 消息不算开场 |
| scripts/tests/`fresh_boot_evidence_test.py`（63 → 66 条） | 多 3 条：回答里带人格字样不算迟到的开场；人先说话、第一句回答才带人格字样仍是 FAIL；人之前只有一条没有文字的 assistant 消息不算开过场 |
| m15-wait-window-2026-12-09/scripts/`accept.sh`（只读复核之后改的，`b9abbf4e`） | 结尾的核对：读得到走查的不通过行（`RESULT: FAIL (3) on DS-Bot …`）才算读到；读不到被测的提交（这里不是 git 检出）时打一行「注意」，不说一致 |
| scripts/lib/`clone-source.sh`（同上） | `clone_kind`：scp 的写法后面带着 ? 或 # 的也不写（以前只管 http 那几种） |
| scripts/tests/`clone_source_test.py`（25 → 29 条，同上） | 多 4 条：演示脚本的结论行不写地址（静态断言）；走查不过的那一行也读得到；克隆到的提交缩写更长也认成同一个；读不到被测的提交不说一致。复核说「测试没钉住」的库和清单那几处（`git@` 那一支、同一个地址里多一个用户名、原样那支不能少 `ssh://`、缩写比较的两个方向、最后一行不能少 `FAIL_N` 的条件）用例补齐，见「只读复核之后的变异」 |
| scripts/tests/`fresh_boot_evidence_test.py`（66 → 67 条，同上） | 多 1 条：人之前 Chief 说过一句不带人格字样的话、人在前、带人格字样的回答在后，是 PASS（复核第 9 条说这一处比原来松：是有意的，见「只读审查」） |
| scripts/`fresh-boot.sh`（第四遍清单第 5 步不过之后改的，`c246752e`） | A4.1：标记文件出现之后、停引擎之前，等 worker 接的第一件委派（W1）离开 waiting，最多 120 秒；等不到只打一行注意，不算这一步不过 |
| scripts/`fresh_boot_evidence.py`（同上） | 多 `--work-status <委派号>`：读 DS-Bot 的协调库，做完（done / failed / stopped）是 0，还没有是 3，读不到是 4 |
| m3-crash-recovery-2026-12-08/scripts/`crash-probe.mjs`（同上） | `newpart-idle` 自己轮询；超时那一行带上最后一次 new-part 的返回（以前只打 timeout） |
| scripts/tests/`fresh_boot_evidence_test.py`（67 → 74 条）、`crash_probe_test.py`（新 4 条，同上） | 读库的三种结果和库不在；脚本里等在停引擎之前、等不到不改退出码；等待那一段拿假的探针跑两遍；探针那一段切下来用 node 跑：成功、超时带最后一次返回、页面求值一直出错、旧写法不在了 |

**两个取舍，为什么这样定**：

- 清单的默认值取「被测的检出」，不取公开地址。以前默认公开地址，合并前跑的清单第 11、12 步悄悄测了旧主干（就是 K-075）；要测公开仓库，设 `ACCEPT_CLONE_URL` 就行。默认取本地的最坏情况只是克隆方式不同、代码相同。
- 收引擎之前先数一次。只看「收完是 0」分不清「真收干净了」和「筛选坏了、从来没数到过」；收之前数到不少于 1 个、收之后是 0，两个数一起才是干净。

## 先红后绿

| 哪一遍 | 文件（tdd/ 下） | 结果 |
|---|---|---|
| K-075 的第一版测试（那时 7 条）对着没改的脚本 | red-1-first-version-of-the-tests.txt | 7 failed in 0.09s（只留了这个结尾；red-1b-first-version-detail.txt 是另一遍的明细：15 failed, 1 passed，带 subTest 的那条父测试记成了通过，H-190） |
| K-078 的测试（库带 home、收引擎那一段）对着没改的脚本 | red-2.txt | 3 failed, 7 passed, 4 subtests passed in 7.07s |
| 实现之后跑全量：测试自己还有错（见幻觉日志这一轮的行） | green-1-seven-tests-failed.txt | 7 failed, 133 passed, 4 subtests passed in 185.68s |
| 改测试之后，三个文件 | green-2.txt | 17 passed, 4 subtests passed in 9.11s |
| 又跑全量，还剩 1 条 | green-3.txt | 1 failed, 181 passed, 4 subtests passed in 193.76s |
| 最后那版测试，三个文件 | green-4.txt | 11 passed, 4 subtests passed in 8.72s |
| 三个文档守卫 | guards-after-implementation.txt | 32 passed in 2.03s |
| 最后那版测试对着「五份脚本还原成 `08b0d635`」（变异 M00） | ../mutations/on-d22d100f-mut-r38.txt | 12 failed, 7 passed, 4 subtests passed in 7.78s |
| 返修的第一版测试（三个文件，对着返修之前的脚本 `61fb02bc`） | red-3-rework-first-version.txt | 26 failed, 14 passed, 4 subtests passed |
| 返修实现之后，三个文件（之后又多 1 条） | green-5-rework-three-files.txt | 37 passed, 7 subtests passed |
| 返修之后的最后那版测试对着「六个脚本还原成 `61fb02bc`、删掉 clone-source.sh」（变异对照 R00） | ../mutations/on-fa85326b-mut-r38b.txt | 27 failed, 14 passed, 4 subtests passed in 10.86s |
| 开场判据的第一版测试（对着修之前的判据 `e1de334c`） | red-4-a3-first-version.txt | 1 failed, 65 passed（只留了这个结尾；红的就是「回答里带人格字样不算迟到的开场」那一条） |
| 修了之后，三个文件 | green-6-a3-three-files.txt | 92 passed |
| 对着第二遍那一遍的会话文件重判 | ../mutations/on-e1de334c-a3-rejudge.txt | 旧判据：A3=FAIL A3-reason=judged A4-worker=PASS A4-chief=PASS；修好的：A3=PASS A3-reason=judged A4-worker=PASS A4-chief=PASS |
| 只读复核之后补测试的第一版（两个测试文件，对着复核时的提交 `19465ef4`） | red-7-recheck-first-version.txt | 4 failed, 92 passed, 3 subtests passed in 2.35s（红的就是补的 4 条；钉住开场判据角上顺序的那一条对着现行判据本来就是绿的） |
| 改完之后，四个文件 | green-8-recheck-four-files.txt | 109 passed, 7 subtests passed in 11.07s |
| K-081 补测试的第一版（对着 `b9abbf4e`：判据还没有等、探针还只打 timeout） | red-9-work-status-first-version.txt | 11 failed, 67 passed in 0.23s（fresh_boot_evidence_test 7 条、crash_probe_test 4 条） |
| 改完之后，五个文件（连着 `fresh_boot_a10_test.py`、`wait_window_test.py`、`xvfb_reap_test.py`） | green-10-k081-five-files.txt | 178 passed in 158.25s |
| 第二次复核之后补测试的第一版（两个文件，对着复核时的提交 `6e5d3d69`） | red-11-pin-and-reason-first-version.txt | 2 failed, 81 passed in 0.49s（红的是「读不到时那一行说什么」「连接出错是 4 并说原因」；另 3 条是钉住时间常数和返回不清掉的，对着现行代码本来就是绿的） |
| 改完之后，两个文件 | green-12-pin-and-reason.txt | 83 passed in 0.45s |
| 提交 `27e718e3` 之后三个文档守卫（那一个提交是带着一条红的推上去的，H-203） | guard-after-q2.txt | 32 passed in 1.59s（这是 `d5ed77e4` 之后的） |
| 钉住轮询间隔的断言，对着复核者的 M15（3000 改成 30000）：改之前 | red-13-pin-interval-first-version.txt | 6 passed（钉不住：「3000」是「30000」的子串，H-204） |
| 改之后（不带变异；再对着同一个变异） | green-13-pin-interval.txt | 6 passed；对着变异 1 failed, 5 passed |
| 提交 `e95721d1` 之后三个文档守卫 | guard-after-q3.txt | 32 passed |
| 打开 Team 页的那一下（K-082），对着改之前的函数 | red-14-goto-team-first-version.txt | 3 failed in 0.05s（三条都红：还在按文字点、只点一次、不重试） |
| 改之后 | green-14-goto-team.txt | 3 passed in 0.04s |
| 提交 `a92f74d1` 之后文档守卫和这三条一起 | guard-after-q4.txt | 35 passed in 1.62s |
| goto_team 的测试加钉（第三次复核第 6 条），对着改之前的函数 | red-15-goto-team-pin-first-version.txt | 1 failed, 7 passed in 0.07s（红的：「同名取最后一个」还没改；另外 7 条对着当时的函数本来就是绿的） |
| 改之后（三个文件） | green-15-goto-team-pin.txt | 69 passed in 142.20s |
| 提交 `a592d613` 之后文档守卫和这 8 条一起 | guard-after-t.txt | 40 passed in 1.85s |

说明：red-1b-first-version-detail.txt 里有 4 处 `ghp_NOTAREALSECRET0123456789@example.invalid`，是测试第一版里故意写的假令牌（域名是 .invalid；提交 B 换成了扫凭证的模式不会命中的写法，见幻觉日志 H-194），不是凭证。别的 9 个文件里还有 14 行在引它（`patches/docs-r38d.py` 1、`patches/mk26readme.py` 1、`patches/recheck-prompt-final.md` 1、`patches/recheck-prompt.md` 1、`patches/review-prompt.md` 1、`reviews/recheck-1.md` 2、`reviews/recheck-3.md` 2、`reviews/review-1-notes.md` 1、`tdd/red-1b-first-version-detail.txt` 4），都是审查者的笔记、生成脚本的源码和测试第一版的输出在引；本页自己有 1 行。都不是凭证。

## 变异检查

27 项，都是作者写的（`mutate-r38.py`，入库在 patches/）：26 项变异（A01 到 A08、B01、C01 到 C08、D01 到 D03、E01 到 E06）加 1 项对照 M00（五份脚本还原成 `08b0d635`，实现都没有）。在 `d22d100f` 的干净检出上一项一项地改，每改一项跑三份测试（clone_source、engine_pids、verdict_rerun_findings，共 19 条）。基线 19 passed, 4 subtests passed in 9.37s。结果：KILLED 27，SURVIVED 0，SKIPPED 0。

| 编号 | 改了什么 | 结果 | 被测的那一处 |
|---|---|---|---|
| A01 | clone 的命令又写死公开地址 | 变红（测试不过） | 走查 ac1-walk.sh |
| A02 | 带着令牌的地址照写 | 变红（测试不过） | 走查 ac1-walk.sh |
| A03 | 本地路径照写 | 变红（测试不过） | 走查 ac1-walk.sh |
| A04 | 地址一律写成「本地检出」 | 变红（测试不过） | 走查 ac1-walk.sh |
| A05 | 默认值改没了 | 变红（测试不过） | 走查 ac1-walk.sh |
| A06 | 结论行不写 clone 的来源 | 变红（测试不过） | 走查 ac1-walk.sh |
| A07 | clone 那一步不写来源 | 变红（测试不过） | 走查 ac1-walk.sh |
| A08 | scp 写法的地址被当成路径 | 变红（测试不过） | 走查 ac1-walk.sh |
| B01 | user 又把参数拼成一个字符串 | 变红（测试不过） | ac1-lib.sh 的 user() |
| C01 | 清单不把 clone 地址传给第 11 步 | 变红（测试不过） | 清单 accept.sh |
| C02 | 清单不把 clone 地址传给第 12 步 | 变红（测试不过） | 清单 accept.sh |
| C03 | 清单的默认值又是公开仓库 | 变红（测试不过） | 清单 accept.sh |
| C04 | 汇总里原样写 clone 的地址 | 变红（测试不过） | 清单 accept.sh |
| C05 | 汇总里照写带着令牌的地址 | 变红（测试不过） | 清单 accept.sh |
| C06 | 汇总里照写本地的路径 | 变红（测试不过） | 清单 accept.sh |
| C07 | scp 写法的地址在汇总里被当成路径 | 变红（测试不过） | 清单 accept.sh |
| C08 | 汇总里不写 clone 的来源 | 变红（测试不过） | 清单 accept.sh |
| D01 | 给了 home 也不过滤 | 变红（测试不过） | 库 engine-pids.sh |
| D02 | 引擎记的 home 不先过 readlink | 变红（测试不过） | 库 engine-pids.sh |
| D03 | 要找的 home 不先过 readlink | 变红（测试不过） | 库 engine-pids.sh |
| E01 | 收后又数全机器的 | 变红（测试不过） | soak-20.sh 收引擎 |
| E02 | 收之前不数 | 变红（测试不过） | soak-20.sh 收引擎 |
| E03 | 收之前数不到也不出「注意」 | 变红（测试不过） | soak-20.sh 收引擎 |
| E04 | 「注意」的条件反了 | 变红（测试不过） | soak-20.sh 收引擎 |
| E05 | 收之前的个数写死成 1 | 变红（测试不过） | soak-20.sh 收引擎 |
| E06 | 只杀启动器，不杀它那一组 | 变红（测试不过） | soak-20.sh 收引擎 |
| M00 | 五份脚本还原成 08b0d635 的样子（实现都没有） | 变红（测试不过） | 五份脚本一起 |

### 返修之后（fa85326b 的干净检出 /tmp/bot-wt/r38k 上；`patches/mutate-r38b.py`）

四批，共 87 项，变红 70 项，存活 0 项，跳过 17 项。基线 38 passed, 7 subtests passed in 11.30s。

| 批 | 项数 | 变红 | 存活 | 跳过 | 说明 |
|---|---|---|---|---|---|
| A 老批·作者 27 项，原样重跑 | 26 | 15 | 0 | 11 | 上面那张表的清单，锚点一个字没改（M00 换成了下面的对照）。锚点对不上的 11 项是写法变了：判断挪进了库，或者那一行换成了别的写法 |
| B 老批·只读审查者 21 项，原样重跑 | 21 | 15 | 0 | 6 | 它两批的清单（reviews/mutate-review.py、mutate-review-b.py），锚点一个字没改。它存活的 3 项：R12 现在变红（测试补了名字以 DSH_HOME 结尾的另一个变量）；R02、R11 的写法变了，跳过 |
| C 新批·返修之后的写法 | 39 | 39 | 0 | 0 | N01 到 N39：跳过的老项按现在的写法重做，再加返修新带来的几处。脚本自己定退出码：这一批有存活或跳过就是 1 |
| D 对照 | 1 | 1 | 0 | 0 | R00：六个脚本还原成 `61fb02bc`、删掉 clone-source.sh（返修都没有），27 failed, 14 passed, 4 subtests passed in 10.86s |

跳过的 17 项和它们重做的新编号（老项原样重跑时跳过，不算「还守着」；要看重做的那些变不变红）：

| 老项 | 它改的是什么 | 重做 |
|---|---|---|
| A02 | 带着令牌的地址照写 | N01、N02 |
| A03 | 本地路径照写 | N06 |
| A04 | 地址一律写成「本地检出」 | N14、N32 |
| A08 | scp 写法的地址被当成路径 | N07 |
| C04 | 汇总里原样写 clone 的地址 | N29 |
| C05 | 汇总里照写带着令牌的地址 | N01、N02 |
| C06 | 汇总里照写本地的路径 | N31 |
| C07 | scp 写法的地址在汇总里被当成路径 | N07、N31 |
| C08 | 汇总里不写 clone 的来源 | N30 |
| E03 | 收之前数不到也不出「注意」 | N35 |
| E04 | 「注意」的条件反了 | N34 |
| R01 | 带令牌的那一支排到地址原样的后面 | N38 |
| R02 | 带令牌的那一支只剩 https | N02 |
| R04 | 结论行写地址不写来源 | N16 |
| R10 | 汇总里照写本地的路径 | N31 |
| R11 | 带令牌的那一支只剩 https | N02 |
| R16 | 带「注意」的那一行只剩两个字 | N39 |

新批 39 项，都变红：

| 编号 | 改了什么 | 结果 |
|---|---|---|
| N01 | 库：带令牌的那一支删了（令牌地址原样写） | 变红（测试不过） |
| N02 | 库：带令牌的那一支只剩 https（审查者存活的 R02、R11 按现在的写法重做） | 变红（测试不过） |
| N03 | 库：查询串那一支删了 | 变红（测试不过） |
| N04 | 库：查询串那一支连路径也算（带着 ? 的路径被说成地址） | 变红（测试不过） |
| N05 | 库：查询串那一支排到了地址原样的后面 | 变红（测试不过） |
| N06 | 库：本地检出那一支照写路径 | 变红（测试不过） |
| N07 | 库：scp 写法的那一支删了（当成路径） | 变红（测试不过） |
| N08 | 库：失败时那一句不写「里面会带着地址」 | 变红（测试不过） |
| N09 | 库：失败时那一句不写退出码 | 变红（测试不过） |
| N10 | ac1-lib.sh：不取 clone-source.sh（走查、演示脚本里 clone_kind 没有定义） | 变红（测试不过） |
| N11 | ac1-lib.sh：不认 clone_failed_note 在不在 | 变红（测试不过） |
| N12 | 走查：clone 失败时 git 的报错照收（本地路径、令牌进了输出） | 变红（测试不过） |
| N13 | 走查：地址可以写时 clone 失败也不收 git 的报错 | 变红（测试不过） |
| N14 | 走查：自己又留一份判断，一律说「本地检出」 | 变红（测试不过） |
| N15 | 走查：来源那一栏照写地址 | 变红（测试不过） |
| N16 | 走查：三处「clone 来源」都照写地址（审查者 R04 按现在的写法重做） | 变红（测试不过） |
| N17 | 走查：clone 那一步不写来源（作者 A07） | 变红（测试不过） |
| N18 | 演示：D1 那一行照写地址（返修之前的样子） | 变红（测试不过） |
| N19 | 演示：clone 失败时 git 的报错照收 | 变红（测试不过） |
| N20 | 演示：地址可以写时也不收 git 的报错 | 变红（测试不过） |
| N21 | 演示：clone 的报错不收进文件（地址可以写时那一行引不到它） | 变红（测试不过） |
| N22 | 演示：clone 的命令又写死公开地址 | 变红（测试不过） |
| N23 | 清单：结尾不核对了 | 变红（测试不过） |
| N24 | 清单：设了 ACCEPT_CLONE_URL 也核对 | 变红（测试不过） |
| N25 | 清单：对不上也不多算不一致 | 变红（测试不过） |
| N26 | 清单：缩写长短要一模一样才算同一个提交 | 变红（测试不过） |
| N27 | 清单：读的是第一行结论，不是最后一行 | 变红（测试不过） |
| N28 | 清单：没读到结论行也算不一致 | 变红（测试不过） |
| N29 | 清单：汇总头照写 clone 的地址（作者 C04） | 变红（测试不过） |
| N30 | 清单：汇总头不写进汇总（作者 C08） | 变红（测试不过） |
| N31 | 清单：来源那一栏照写本地的路径（审查者 R10、作者 C06） | 变红（测试不过） |
| N32 | 清单：来源那一栏一律说「本地检出」（作者 A04 的清单版） | 变红（测试不过） |
| N33 | soak：没数到引擎也不往结论行上带话 | 变红（测试不过） |
| N34 | soak：带话的条件反了 | 变红（测试不过） |
| N35 | soak：上面另起一行的那句「注意」删了（作者 E03） | 变红（测试不过） |
| N36 | soak：PASS 那一行不带话 | 变红（测试不过） |
| N37 | soak：FAIL 那一行不带话 | 变红（测试不过） |
| N38 | 库：带令牌的那一支排到了地址原样的后面（审查者 R01 按现在的写法重做） | 变红（测试不过） |
| N39 | soak：带「注意」的那一行只剩两个字，说明在另一行（审查者 R16 按现在的写法重做） | 变红（测试不过） |

### 开场判据（A3）的变异（同一个检出上；`patches/mutate-a3.py`）

4 项，都变红；基线 66 passed。只改 `judge_a3` 的判定，改完按字节还原：

| 编号 | 改了什么 | 结果 |
|---|---|---|
| J01 | 首条人类消息之后不再判 FAIL（拿掉那两行判断） | 变红（测试不过） |
| J02 | 开过场不看有没有文字（只带工具调用的空消息也算开场） | 变红（测试不过） |
| J03 | 有 kickoff relay 就当开过场 | 变红（测试不过） |
| J04 | 第一锚也放松：人格字样在人之后直接算 PASS | 变红（测试不过） |

只读复核之后又跑了两遍（第四遍 `b9abbf4e`、第五遍 `c246752e`），4 项都变红；基线第四遍 67 passed、第五遍 74 passed（第五遍多 7 条 K-081 的测试）；mutations/on-b9abbf4e-mut-a3.txt、on-c246752e-mut-a3.txt；抬头的提交号现在从 git 读（复核第 7 条）。第五遍的驱动里这一段第一次 rc=1：变异脚本只拷了判据和它的测试两个文件，新加的测试要读 `scripts/fresh-boot.sh`，基线就挂了（幻觉日志 H-202）；脚本补上这一个文件之后，在同一个提交的另一个干净检出 /tmp/bot-wt/r38k 上重跑（rerun-5b-driver.out），入库的是重跑的那一份。

### 只读复核之后的变异（第四遍在 `b9abbf4e` 的干净检出 /tmp/bot-wt/r38l 上、第五遍在 `c246752e` 的干净检出 /tmp/bot-wt/r38n 上；`patches/rerun-4.sh`、`patches/rerun-5.sh` 先原样跑上面三批，再跑 `patches/mutate-r38c.py`）

四批原样重跑，两遍的数相同、也和第三遍相同：共 87 项，变红 70 项，存活 0 项，跳过 17 项（mutations/on-b9abbf4e-mut-r38b.txt、on-c246752e-mut-r38b.txt）。复核第 10 条说的 D01、E01 两遍红的条数差 1：那两项数的是全机器的引擎，和当时机器上有没有别人的引擎有关，不是写法的问题。

复核说「测试没钉住」的几处，补了测试之后每处改一下都变红（`patches/mutate-r38c.py`，9 项，两遍都变红；基线第四遍 109 passed, 7 subtests passed in 11.16s、第五遍 116 passed, 7 subtests passed in 11.14s）：

| 编号 | 改了什么 | 结果 |
|---|---|---|
| K01 | 库：scp 写法后面带着 ? 或 # 的那一支删了（复核第 2 条） | 变红（测试不过） |
| K02 | 库：scp 那一支放宽成 *@*（复核第 3 条 a） | 变红（测试不过） |
| K03 | 库：scp 那一支多认一个 deploy@（复核第 3 条 b） | 变红（测试不过） |
| K04 | 库：地址原样那一支少了 ssh://（复核第 3 条 c） | 变红（测试不过） |
| K05 | 演示：结论行里写地址（复核第 3 条 d） | 变红（测试不过） |
| K06 | 清单：缩写的比较只留一个方向（复核第 3 条 e） | 变红（测试不过） |
| K07 | 清单：最后一行不看 FAIL_N（复核第 3 条 f） | 变红（测试不过） |
| K08 | 清单：结论行只认 PASS 的写法，读不到走查的不通过行（复核第 1 条） | 变红（测试不过） |
| K09 | 清单：读不到被测的提交时不设防，照旧往下比（复核第 1 条的后半） | 变红（测试不过） |

复核者自己写的 33 项（reviews/recheck-1-mut-mine.py）：它在 `19465ef4` 上跑是变红 27、存活 6（Y04、Y05、Y07、Y17、Y23、Y26）；作者在 `c246752e` 的干净检出上原样重跑是变红 31、存活 0、跳过 2（Y24、Y33；这两项的锚点被提交 `b9abbf4e` 改掉了那一行），照原来的意思对着现在的写法重做，2 项都变红（reviews/recheck-1-mut-mine-on-c246752e.txt、recheck-1-mut-mine-redo-on-c246752e.txt）。它原样重跑作者的 87 项，数逐行一致（reviews/recheck-1-mut-r38b-mine.txt：变红 70、存活 0、跳过 17）。

### 第二次复核之后的变异（第六遍：`d5ed77e4` 上是清单和前几批；`e95721d1` 上是第二轮的 18 + 3 项、E01–E06 和全量）

以前各批原样重跑（`d5ed77e4` 的干净检出 /tmp/bot-wt/r38q 上）：四批 87 项变红 70、存活 0、跳过 17（跳过的是老批里锚点过期的，意思都重做进了新批）；开场判据 4 项都变红（基线 77 passed）；复核第一轮的 9 处 9 项都变红（基线 119 passed, 7 subtests passed in 11.32s）；复核者的 33 项变红 31、存活 0、跳过 2（Y24、Y33；照原意重做 2 项都变红）。

复核者第二轮的 18 项（reviews/recheck-2-mut2.py）先在 `d5ed77e4` 上跑过一遍：变红 15、存活 1、跳过 2——活的是 M15（轮询间隔 3000 → 30000）：我补的那条断言比的是子串「3000」，「30000」里也带着它，钉不住（H-204）；跳过的 M08、M17 是它的脚本里锚点不唯一，由它补做的 3 项（recheck-2-mut2b.py）覆盖。提交 `e95721d1` 把断言改成连着换行符一起比之后，在它的干净检出 /tmp/bot-wt/r38q2 上重跑：18 项变红 16、存活 0、跳过 2；补做的 3 项里 M08（只等一次）、M17（求值出错时清掉上一次的返回，现在有用例了）都红；M19（读不到时不说原因）原样重跑时是存活——它的改法是把一句不带原因的 4) 分支插在 *) 之前，而 27e718e3 已经先加了一句带原因的 4) 分支，插入的那句被它挡在后面、根本轮不到执行，不是测试没守住；同一个意思作者的 E02（把带原因的那一句删掉）变红。

作者的一批 E01–E06（patches/mutate-r38e.py；基线 83 passed）在 `e95721d1` 上：6 项都变红（连接挪回 try 外面、删掉「读不到」那一行、每次等 30 秒、最多等 400 次、成功时只带回返回的前 10 个字、读不到时不打原因）。这一批的脚本第一次跑（在 `d5ed77e4` 上）自己报错了：E01 改出来的是缩进错，pytest 报的是 error，脚本取汇总行时取空了；脚本改过才有这一份。记录：mutations/on-e95721d1-*.txt、on-d5ed77e4-*.txt、rerun-6-driver.out、rerun-6b-driver.out。

## 全量

`d22d100f` 的干净检出上：404 passed, 4 subtests passed in 213.96s；pass=15 fail=0（mutations/on-d22d100f-pytest.txt、on-d22d100f-model-check.txt）。比上一轮多 11 条：`clone_source_test.py` 8 条（新文件）、`engine_pids_test.py` 多 1 条、`verdict_rerun_findings_test.py` 多 2 条。

fa85326b 的干净检出上：426 passed, 7 subtests passed in 222.90s；pass=15 fail=0（mutations/on-fa85326b-pytest.txt、on-fa85326b-model-check.txt）。比返修之前多 22 条：`clone_source_test.py` 8 → 25 条、`engine_pids_test.py` 多 1 条、`verdict_rerun_findings_test.py` 多 1 条、`fresh_boot_evidence_test.py` 多 3 条（开场判据）。第一次是在 `8bbd5bc7` 的干净检出上跑的：1 failed, 422 passed, 7 subtests passed in 221.62s——红的就是漏清单那一条（evidence_checksums_test：reviews/ 的 9 个文件不在 m26 的 SHA256SUMS 里；尾部在 rerun-stopped-1/）；那一遍起跑的清单停掉了，数不用（见幻觉日志 H-198）。

`b9abbf4e` 的干净检出上：431 passed, 7 subtests passed in 216.26s；pass=15 fail=0（mutations/on-b9abbf4e-pytest.txt、on-b9abbf4e-model-check.txt）。比返修之后多 5 条：`clone_source_test.py` 25 → 29 条、`fresh_boot_evidence_test.py` 66 → 67 条。

`c246752e` 的干净检出上：442 passed, 7 subtests passed in 216.65s；pass=15 fail=0（mutations/on-c246752e-pytest.txt、on-c246752e-model-check.txt）。比 `b9abbf4e` 多 11 条：`fresh_boot_evidence_test.py` 67 → 74 条、新的 `crash_probe_test.py` 4 条。

`e95721d1` 的干净检出上：447 passed, 7 subtests passed in 278.15s；pass=15 fail=0（mutations/on-e95721d1-pytest.txt、on-e95721d1-model-check.txt）。比 `c246752e` 多 5 条：`fresh_boot_evidence_test.py` 74 → 77 条、`crash_probe_test.py` 4 → 6 条。`d5ed77e4` 上也有一遍全量（同一批测试，447 passed；那一遍的 M15 还活着，见上面）。第六遍的第二段和这一遍的清单是同时在跑的：它收尾时数到的 Xvfb=1、应用=6、引擎=1 是清单那边的，不是它留下的（第三次复核第 3 条）。

## 重跑（都是作者做的）

### 20 单元（`m3-soak-20-2026-12-08/scripts/soak-20.sh`）

| 项 | 读数 |
|---|---|
| 结论 | SOAK RESULT: PASS，20 个单元里 20 个通过 |
| 时间 | 08:15:32–08:27:50；soak.mjs 622 秒（总耗时 621.4 秒）；负载 6.71 → 5.04；起跑和结束时 Xvfb 0 个 |
| 引擎 | 启动 4 次、轮转 3 次；暖场 Chief 7.1 秒回 PONG |
| 正常单元 17 个 | 结果文件 6.0 到 25.0 秒落盘、中位数 9.0 秒；单元总耗时 8.2 到 26.3 秒、中位数 10.3 秒（脚本自己印的，现在排序；patches/readings38.py 从 soak.json 复算相同） |
| 三次中断 | 正常退出（单元 11，worker 开工后 4.1 秒，结果文件 57.6 秒落盘；重启后活被自动续跑完，不要人点）；崩溃（单元 15，worker 开工后 6.7 秒，结果文件 56.0 秒落盘；重启后出暂停的委派，点一次 Continue）；崩溃（单元 16，worker 开工后 6.2 秒，结果文件 54.0 秒落盘；重启后出暂停的委派，点一次 Continue） |
| 轮转 | 3 次里每次第一次都被拒（bot/refused：Wait for the current turn to finish…），10 秒后重试成功（K-034） |
| 收引擎（K-078 改的那一行） | launcher=2645244 alive=no state.lock=已清 engines=0（应为 no 已清 0；收之前数到 1 个，应不少于 1）；这一行输出里「注意」0 行 |
| 健康检查 | RESULT: 全链健康 |

跑的中途（08:17）作者另开一个 shell 用新库数了一次：带 home 和不带参数数到的是同一个引擎——这一下没有留输出文件，只是当时的读数；留了输出的是上面那一行。

### 入库的验收清单（`m15-wait-window-2026-12-09/scripts/accept.sh`）

汇总头：`repo: d22d100f`、dirty 0 个文件；`第 11、12 步 clone 自：这个检出（不写本地的路径）`。和期望一致的步骤 14，不一致 0；结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0。起跑和结束时 Xvfb 0 个，负载 5.04 → 6.49。

| 步 | 结果 | 用时 |
|---|---|---|
| 01 pytest | 404 passed, 4 subtests passed in 211.37s | 212 秒 |
| 02 fresh-boot | PASS | 98 秒 |
| 02b 安顿 | 一致 | 18 秒 |
| 03 启动时序 | 第一个 page 0.27 秒；团队窗口页 2.61 秒（相差 2.34 秒） | 12 秒 |
| 04 退出码 4 | rc=4（期望 4） | 64 秒 |
| 04b 安顿 | 一致 | 30 秒 |
| 05 崩溃恢复 | PASS（点 Continue 后 58 秒结果文件落盘） | 191 秒 |
| 06 空闲观感 | PASS | 98 秒 |
| 07 界面三处核对 | PASS（输出里「注意」0 行；R1、R2、R3 各 1 行 OK；预设页带「Set as new task default」的卡片 3 张） | 42 秒 |
| 08 fresh-boot（故障注入用的 home） | PASS | 90 秒 |
| 09 provision（故障注入用的 home） | 一致 | 1 秒 |
| 10 故障注入 | PASS（11 项通过） | 113 秒 |
| 11 干净安装实走 | PASS（clone 1.710 秒、安装 30.95 秒、出开场 13.62 秒、合计 91.25 秒；clone 来源：本地检出；克隆到的提交 d22d100f） | 96 秒 |
| 12 演示 | PASS × 1（这一遍合计 148.5 秒，其中主路径 52.73 秒；clone 1.910 秒；克隆到的提交 d22d100f；从开始到结束 155.5 秒） | 159 秒 |

### K-075 修好的证据

清单汇总里的一行，和第 11、12 步输出里带「clone」的行（原样）：

> 第 11、12 步 clone 自：这个检出（不写本地的路径）（这两步克隆到的提交应当等于上面 repo 那一行的）
> S0.1 准备：git clone（Ubuntu 24.04.5 LTS；clone 来源：本地检出）
>   OK   W1a git clone 成功（1.710 秒）
> TIMES clone=1.710 秒  provision=30.95 秒  出开场=13.62 秒  从 clone 到 SuperAgent 就绪合计=91.25 秒（不含下载 AppImage；含测试员看界面的几秒）
> RESULT: PASS on DS-Bot 0.4.7（repo d22d100f；Ubuntu 24.04.5 LTS；运行目录 /tmp/bot-r38-accept/ac1-run；clone 来源：本地检出）
> D1 取仓库：git clone（/tmp/bot-wt/r38m；各遍共用）
> TIMES clone=1.910 秒；各遍合计（秒）：第1 遍=148.5；从开始到结束 155.5 秒（不含下载 AppImage）
> RESULT: PASS on DS-Bot 0.4.7 × 1（repo d22d100f；Ubuntu 24.04.5 LTS；运行目录 /tmp/bot-r38-accept/demo-run）

要说明的：这一遍 clone 用 1.7 秒和 1.9 秒，是本地检出；从公开仓库克隆是 60 多秒（m25 那一遍：第 11 步 clone 64.96 秒、第 12 步 67.17 秒）。新人安装用的时间仍以从公开仓库克隆的那几遍为准。演示脚本的输出原样写着检出的路径（`scripts/demo/demo-run.sh` 没改），所以清单要在 /tmp 下的检出上跑。

**第二批跑了三遍。** 第一遍在 `8bbd5bc7` 上：被测提交自己带着一条红的全量（m26 的 SHA256SUMS 漏了 reviews/），清单起到第 1 步就停了，数不用（rerun-stopped-1/）。第二遍在 `e1de334c` 上，四段都跑完了（rerun-2-prev-driver.out、mutations/on-e1de334c-*、rerun-accept-2-prev/、rerun-soak-2-prev/）：变异 87 项变红 70、存活 0、跳过 17；全量 423 passed, 7 subtests passed in 223.32s；pass=15 fail=0；20 单元 20/20、SOAK RESULT: PASS；入库的清单 11 步一致、1 步不一致——第 8 步「08-fresh-boot-fi       rc=1（期望 0）不一致  用时 113 秒  RESULT: FAIL on DS-Bot 0.4.7（repo e1de334c；试验目录 /tmp/bot-r38i-accept/trial-fi）」，evidence: A3=FAIL A3-reason=judged A4-worker=PASS A4-chief=PASS，第 10 步因此没有跑。查下来是开场判据的假 FAIL，不是产品的问题（K-080）：Chief 的开场（12:43:29，「你好！我是 Chief，你的首席管家 Bot」）比首条人类消息（12:43:31）早 2 秒，只是没有 "chief of staff" 字样；剧本重启引擎后用英语问它「who are you」，它答 "I'm Chief, your Chief of Staff Bot"——旧判据把首条人类消息之后第一句带人格字样的消息当成迟到的开场。对着那一遍的会话文件：旧判据 A3=FAIL A3-reason=judged A4-worker=PASS A4-chief=PASS，修好的 A3=PASS A3-reason=judged A4-worker=PASS A4-chief=PASS（mutations/on-e1de334c-a3-rejudge.txt）。判据修掉（`fa85326b`）之后第三遍整套重来；下面各节的数都是第三遍的。

### 返修之后的 20 单元（fa85326b；RESULT 行带话那一句改了之后）

| 项 | 读数 |
|---|---|
| 结论 | SOAK RESULT: PASS，20 个单元里 20 个通过（结论行后面没有带话） |
| 时间 | 被测提交 fa85326b；起跑时 Xvfb=0 负载 9.12, 9.78, 12.69 13:36:40；soak 跑完 Xvfb=0 负载 8.95, 8.68, 10.60 13:46:43；soak.mjs 500 秒 |
| 引擎 | 启动 4 次、轮转 3 次；暖场 Chief 5.0 秒回 PONG |
| 正常单元 17 个 | 结果文件 5.002 到 12.01 秒落盘、中位数 6.001 秒；单元总耗时 6.214 到 21.366 秒、中位数 13.313 秒 |
| 三次中断 | 正常退出（单元 11，worker 开工后 3.6 秒，结果文件 51.6 秒落盘；重启后活被自动续跑完，不要人点）；崩溃（单元 15，worker 开工后 10.2 秒，结果文件 55.0 秒落盘；重启后出暂停的委派，点一次 Continue）；崩溃（单元 16，worker 开工后 6.6 秒，结果文件 50.0 秒落盘；重启后出暂停的委派，点一次 Continue） |
| 轮转 | 3 次里 0 次第一次被拒，重试成功（K-034） |
| 收引擎（K-078 改的那一行） | launcher=2605075 alive=no state.lock=已清 engines=0（应为 no 已清 0；收之前数到 1 个，应不少于 1）；这一行输出里「注意」0 行 |
| 健康检查 | RESULT: 全链健康 |

### 返修之后的入库的验收清单（fa85326b；没有设 `ACCEPT_CLONE_URL`，第 11、12 步走默认：clone 这个检出）

汇总头：`repo: fa85326b`、dirty 0 个文件；`第 11、12 步 clone 自：本地检出（…）`。和期望一致的步骤 14、不一致的步骤 0，accept rc=0；结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0。13:15:24 到 13:36:40。

| 步 | 结果 | 用时 |
|---|---|---|
| 01 pytest | 426 passed, 7 subtests passed in 216.95s | 218 秒 |
| 02 fresh-boot | rc=0（期望 0）一致 | 121 秒 |
| 02b 安顿 | rc=0（期望 0）一致 | 25 秒 |
| 03 启动时序 | 第一个 page 0.29 秒；团队窗口页 2.90 秒（相差 2.61 秒） | 11 秒 |
| 04 退出码 4 | rc=4（期望 4）一致 | 64 秒 |
| 04b 安顿 | rc=0（期望 0）一致 | 30 秒 |
| 05 崩溃恢复 | PASS（点 Continue 后 58 秒结果文件落盘） | 179 秒 |
| 06 空闲观感 | rc=0（期望 0）一致 | 98 秒 |
| 07 界面三处核对 | PASS（输出里「注意」0 行；预设页带「Set as new task default」的卡片 3 张） | 42 秒 |
| 08 fresh-boot（故障注入用的 home） | rc=0（期望 0）一致 | 97 秒 |
| 09-provision-fi | rc=0（期望 0）一致 | 0 秒 |
| 10 故障注入 | PASS（11 项通过） | 111 秒 |
| 11 干净安装实走 | PASS（clone=1.813 秒  provision=29.18 秒  出开场=7.244 秒  从 clone 到 SuperAgent 就绪合计=83.29 秒；clone 来源：本地检出；克隆到的提交 fa85326b） | 88 秒 |
| 12 演示 | PASS × 1（这一遍合计 176.3 秒，其中主路径 89.51 秒；clone 1.852 秒；克隆到的提交 fa85326b；从开始到结束 183.2 秒） | 186 秒 |

### 返修之后 K-075 的证据（清单自己核对的两行，和第 11、12 步输出里带 clone 的行）

> 第 11-clean-install-walk 步克隆到的提交：fa85326b；被测的提交：fa85326b；一致
> 第 12-demo 步克隆到的提交：fa85326b；被测的提交：fa85326b；一致
> S0.1 准备：git clone（Ubuntu 24.04.5 LTS；clone 来源：本地检出）
>   OK   W1a git clone 成功（1.813 秒）
> RESULT: PASS on DS-Bot 0.4.7（repo fa85326b；Ubuntu 24.04.5 LTS；运行目录 /tmp/bot-r38k-accept/ac1-run；clone 来源：本地检出）
> 本地检出
>   OK   clone 好了（1.852 秒；提交 fa85326b）
> RESULT: PASS on DS-Bot 0.4.7 × 1（repo fa85326b；Ubuntu

要说明的：clone 用 1.813 秒和 1.852 秒，还是本地检出（从公开仓库克隆是 60 多秒，见上一节）。演示脚本 D1 那一行现在写的是「本地检出」——上一批的同一行写的是检出的路径。入库脚本（patches/mk26b.py）查过：这一遍清单、走查、演示的输出里，被测检出的路径 /tmp/bot-wt/r38k 出现在 0 个文件里（查的是走查、演示的输出和清单自己的汇总；第 2、8 步的输出里安装器打印了插件的源码路径，在这个检出里，那是另一回事，不在查的范围）。新人的计时仍以从公开仓库克隆的那几遍为准。

### 只读复核之后的入库的验收清单：第四遍（b9abbf4e；第 5 步不过）

汇总头：`repo: b9abbf4e`、dirty 0 个文件；`第 11、12 步 clone 自：本地检出（…）`。和期望一致的步骤 13、不一致的步骤 1，accept 自己的 rc=1（外层包装 `accept-run.sh` 的退出码是 0——驱动里「清单那一段 rc=0」记的是它，幻觉日志 H-200）；结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0。15:07:50 到 15:30:02。

| 步 | 结果 | 用时 |
|---|---|---|
| 01 pytest | 431 passed, 7 subtests passed in 215.03s | 215 秒 |
| 02 fresh-boot | rc=0（期望 0）一致 | 166 秒 |
| 02b 安顿 | rc=0（期望 0）一致 | 15 秒 |
| 03 启动时序 | 第一个 page 0.27 秒；团队窗口页 2.83 秒（相差 2.56 秒） | 12 秒 |
| 04 退出码 4 | rc=4（期望 4）一致 | 64 秒 |
| 04b 安顿 | rc=0（期望 0）一致 | 30 秒 |
| 05 崩溃恢复 | rc=1（期望 0）不一致——OK   C8-busy  Chief 忙时 new-part 被拒：busy=thinking {"ok":false,"error":{"code":"bot/refused","message":"Wait for the current turn to finish before starting a new part","details":{}}}；FAIL C8  Chief 空下来后 new-part 还是不可用：timeout；RESULT: FAIL (1) on DS-Bot 0.4.7（repo b9abbf4e；试验目录 /tmp/bot-r38l-accept/trial） | 215 秒 |
| 06 空闲观感 | rc=0（期望 0）一致 | 92 秒 |
| 07 界面三处核对 | PASS（输出里「注意」0 行；预设页带「Set as new task default」的卡片 3 张） | 43 秒 |
| 08 fresh-boot（故障注入用的 home） | rc=0（期望 0）一致 | 114 秒 |
| 09-provision-fi | rc=0（期望 0）一致 | 0 秒 |
| 10 故障注入 | PASS（11 项通过） | 114 秒 |
| 11 干净安装实走 | PASS（clone=1.892 秒  provision=29.66 秒  出开场=6.066 秒  从 clone 到 SuperAgent 就绪合计=84.72 秒；clone 来源：本地检出；克隆到的提交 b9abbf4e） | 89 秒 |
| 12 演示 | PASS × 1（这一遍合计 148.6 秒，其中主路径 63.72 秒；clone 1.933 秒；克隆到的提交 b9abbf4e；从开始到结束 155.6 秒） | 159 秒 |

第 2 步这一遍的输出里有 `A4-marker OK` 之后紧跟 `boot-check exit: 0`——那时判据在标记文件一出现就停引擎（下面 K-081）。

### 第四遍第 5 步不过的原因（K-081；产品代码没动）

C8 这一项看的是「Chief 空下来以后 new-part 可用」。第四遍里 Chief 回完探针的问题（15:18:44.56–15:18:54.74，10 秒）之后 60 秒内没有再跑过任何一轮，new-part 每次都被拒；探针那时只打 timeout，不带被拒的原文。作者读这一遍的协调库（`.ds-bot/bot/coordination.sqlite`）和 Chief、worker 两个会话的会话文件，和第 3 遍（过）逐项对照（k081-diag/）：

- worker 接的第一件委派 W1 停在 waiting（第 3 遍是 done）。第 2 步里，worker 在问候那一轮用 `ask_user` 提了「Where should I start?」（15:13:35；卡留在界面上，没人回答）；W1 的那一轮（第 2 轮）写完文件 0.3 秒后就被第 2 步停引擎切断，重启后的第 3 轮读完文件又被切断；之后到第 5 步它都没有再被续跑。
- Chief 的前台工作因此留着一个打开的必需等待（等 W1 的回话），W1 上还有一个没回答的提问。DS-Bot 0.4.7 的手动 New part 在「还有活动」时拒绝，这一支把「这件 Bot 名下没做完的委派有打开的必需等待」也算作活动（`node_modules/ds-bot/src/host/parts.js` 2064–2073、6455–6456，引文在 k081-diag/refusal-code.txt），提示语和「正在跑一轮」是同一句 `Wait for the current turn to finish before starting a new part`。

所以不是崩溃恢复的问题，也不是这次改动引入的（提交 `b9abbf4e` 没碰产品代码和第 2、5 步的判据），是第 2 步的判据在标记文件出现后立刻停引擎、留下的状态在第 5 步被撞上。worker 的问候词本来就要它「问一句从哪儿开始」，用不用 `ask_user` 卡看模型：第 3 遍没用，这一遍用了。**（第二次复核之后补正）**两遍的 02b 安顿都点过 1 次 Continue（`rerun-accept-2/out/02b-settle.txt`、`rerun-accept-4/out/02b-settle.txt`；引文和读法在 k081-diag/02b-settle-continue.txt）：第 3 遍的 W1 是在那次安顿里了结的（13:21:22，安顿 13:21:03–13:21:28），不是原来写的「在下一次启动时续跑完」；第 4 遍点过之后 W1 还是没有做完。所以更准确的说法是：带着没回答的提问时，点 Continue 也不续跑——这是推断（那一次 Continue 是不是点在 W1 这件委派上，入库材料里看不出来）。

**改的（提交 `c246752e`；先红后绿 11 failed, 67 passed → 178 passed）：**

| 文件 | 改了什么 |
|---|---|
| scripts/`fresh-boot.sh` | A4.1：标记文件出现之后、停引擎之前，等 W1 离开 waiting（最多 120 秒）；等不到只打一行注意，不算这一步不过（这一步判的是启动） |
| scripts/`fresh_boot_evidence.py` | 多 `--work-status <委派号>`：只读打开协调库；做完（done / failed / stopped）是 0，还没有是 3，读不到是 4。对着第 3 遍、第 4 遍两套试验目录现读：第 3 遍 `W1=done`、第 4 遍 `W1=waiting` |
| m3-crash-recovery-2026-12-08/scripts/`crash-probe.mjs` | `newpart-idle` 自己轮询（3 秒一次）；超时那一行带上最后一次 new-part 的返回 |
| 测试 | `fresh_boot_evidence_test.py` 多 7 条（读库的三种结果、库不在、脚本里等在停引擎之前、等待那一段拿假的探针跑两遍）；`crash_probe_test.py` 新 4 条（把探针那一段切下来用 node 跑） |
| scripts/`fresh_boot.sh`、scripts/`fresh_boot_evidence.py`（第二次复核之后，`27e718e3`） | A4.1 读不到这件委派的状态（退出码 4）时单独一行「读不到……」并带原因；work_status 把连接也放进 try，连接出错是 4 并说原因。测试多 5 条（`fresh_boot_evidence_test.py` 74 → 77、`crash_probe_test.py` 4 → 6） |

**没修的（K-081，基座行为，记进已知缺陷清单第二节）：** worker 提了问、没人回答，应用又在它干活中途被关掉，这件委派会一直停在 waiting，下一次启动也不续跑（带着没回答的提问时，安顿里点 Continue 也不续跑——推断）；这时 Chief 手动 New part 一直被拒，提示语说的是「等当前这一轮结束」。正常使用里 worker 做完 W1 回了话就没事；要在它做到一半时关掉应用（或崩溃）才会留下这个状态。

### 第五遍（c246752e；K-081 的判据修正之后整套重来；没有设 `ACCEPT_CLONE_URL`，第 11、12 步走默认：clone 这个检出）

汇总头：`repo: c246752e`、dirty 0 个文件；`第 11、12 步 clone 自：本地检出（…）`。和期望一致的步骤 14、不一致的步骤 0，accept 自己的 rc=0；结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0。16:05:09 到 16:25:30。第 2 步这一遍多了一行「A4.1 OK: W1=done（等到 worker 把 W1 做完才停引擎）」。

| 步 | 结果 | 用时 |
|---|---|---|
| 01 pytest | 442 passed, 7 subtests passed in 216.46s | 217 秒 |
| 02 fresh-boot | rc=0（期望 0）一致 | 112 秒 |
| 02b 安顿 | rc=0（期望 0）一致 | 11 秒 |
| 03 启动时序 | 第一个 page 0.28 秒；团队窗口页 2.36 秒（相差 2.08 秒） | 11 秒 |
| 04 退出码 4 | rc=4（期望 4）一致 | 64 秒 |
| 04b 安顿 | rc=0（期望 0）一致 | 31 秒 |
| 05 崩溃恢复 | PASS（点 Continue 后 56 秒结果文件落盘） | 161 秒 |
| 06 空闲观感 | rc=0（期望 0）一致 | 96 秒 |
| 07 界面三处核对 | PASS（输出里「注意」0 行；预设页带「Set as new task default」的卡片 3 张） | 43 秒 |
| 08 fresh-boot（故障注入用的 home） | rc=0（期望 0）一致 | 102 秒 |
| 09-provision-fi | rc=0（期望 0）一致 | 0 秒 |
| 10 故障注入 | PASS（11 项通过） | 111 秒 |
| 11 干净安装实走 | PASS（clone=1.819 秒  provision=30.09 秒  出开场=11.30 秒  从 clone 到 SuperAgent 就绪合计=90.52 秒；clone 来源：本地检出；克隆到的提交 c246752e） | 95 秒 |
| 12 演示 | PASS × 1（这一遍合计 152.1 秒，其中主路径 67.38 秒；clone 1.909 秒；克隆到的提交 c246752e；从开始到结束 159.3 秒） | 163 秒 |

### 第五遍 K-075 的证据（清单自己核对的两行，和第 11、12 步输出里带 clone 的行）

> 第 11-clean-install-walk 步克隆到的提交：c246752e；被测的提交：c246752e；一致
> 第 12-demo 步克隆到的提交：c246752e；被测的提交：c246752e；一致
> S0.1 准备：git clone（Ubuntu 24.04.5 LTS；clone 来源：本地检出）
>   OK   W1a git clone 成功（1.819 秒）
> RESULT: PASS on DS-Bot 0.4.7（repo c246752e；Ubuntu 24.04.5 LTS；运行目录 /tmp/bot-r38n-accept/ac1-run；clone 来源：本地检出）
> 本地检出
>   OK   clone 好了（1.909 秒；提交 c246752e）
> RESULT: PASS on DS-Bot 0.4.7 × 1（repo c246752e；Ubuntu

第四遍那两行也是一致的（`第 11-clean-install-walk 步克隆到的提交：b9abbf4e；被测的提交：b9abbf4e`；`第 12-demo 步克隆到的提交：b9abbf4e；被测的提交：b9abbf4e`）。入库脚本（patches/mk26c.py）查过：第四遍、第五遍走查、演示的输出和清单自己的汇总里，被测检出的路径（/tmp/bot-wt/r38l、/tmp/bot-wt/r38n）出现在 0 + 0 个文件里（查的范围和返修那一遍相同）。

### 第六遍（`d5ed77e4`；第二次复核之后，出错时的说明改了之后整套重来）

17:05:22 起跑；四批 87 项、开场判据、复核第一轮那 9 处、它的 33 项和重做的 2 项到 17:27:26；清单 17:31:19–17:51:27：和期望一致的步骤 13、不一致的步骤 1，accept 自己的 rc=1；结束时 Xvfb=0 应用=0 引擎=0。之后在 `e95721d1` 上（只改了一行测试）重跑了第二轮的 18 + 3 项、E01–E06 和全量（17:36:50–17:41:50）。

| 步 | 结果 | 用时 |
|---|---|---|
| 01-pytest | rc=0，一致；447 passed, 7 subtests passed in 216.12s (0:03:36) | 216 秒 |
| 02-fresh-boot | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo d5ed77e4） | 116 秒 |
| 02b-settle | rc=0，一致 | 12 秒 |
| 03-startup-timing | rc=0，一致 | 11 秒 |
| 04-exit-code-4 | rc=4，一致 | 64 秒 |
| 04b-settle | rc=0，一致 | 30 秒 |
| 05-crash-recovery | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo d5ed77e4） | 155 秒 |
| 06-idle-look | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo d5ed77e4） | 95 秒 |
| 07-ui-footprint | rc=1，不一致；RESULT: FAIL | 52 秒 |
| 08-fresh-boot-fi | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo d5ed77e4） | 105 秒 |
| 09-provision-fi | rc=0，一致 | 0 秒 |
| 10-fault-injection | rc=0，一致；RESULT: PASS（11 项通过） | 108 秒 |
| 11-clean-install-walk | rc=0，一致；17:48:54	T+85.10	RESULT: PASS on DS-Bot 0.4.7（repo d5ed77e4） | 89 秒 |
| 12-demo | rc=0，一致；[17:51:27 T+149.3s] RESULT: PASS on DS-Bot 0.4.7 × 1（repo d5ed77e4） | 150 秒 |

第 2 步 02b 安顿那一行：settle-home.sh：安顿好了（worker 空闲、没有暂停的委派；用了 7 秒；点过 0 次 Continue）。第 11、12 步克隆核对的两行：第 11 步克隆到的提交 d5ed77e4，被测的提交 d5ed77e4，一致；第 12 步克隆到的提交 d5ed77e4，被测的提交 d5ed77e4，一致。这一遍正常路径的输出和第五遍逐项相同——`27e718e3` 改的只是出错时的说明，有测试守着（「读不到」那一行在入库的几遍里没有真的出现过）。清单是在 `d5ed77e4` 上跑的；之后提交 `e95721d1` 只改了一行测试，脚本相同。第 7 步不过的原因和第七遍见下一节。

### 第七遍（`a92f74d1`；第 7 步不过之后，在最终提交上整套重来）

**第六遍第 7 步不过的原因（K-082，判据脚本自己的毛病，不是产品的问题）。** 第六遍清单第 7 步（界面三处核对）rc=1，R3 FAIL「设置窗里没有打开 Team 页」；之后在同一个试验 home 上把这一步单独重跑 3 遍，3 遍都是同一个结果（step07-rerun/before-fix-1.txt 到 3.txt；驱动 step07-run.sh）。原因：`m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh` 的 goto_team 用探针的「按文字点」，它先比整段文字，比不上再退到「包含」；设置窗左栏那一项的文字是「Team」加换行加角标，整段比不上，于是退到「包含」——那一遍 Chief 给成员 Bot 起的名字是 TeamTools，侧栏里它的会话行先被命中，点过去开的是聊天页（诊断脚本 r3-debug.sh 的输出在 k082-diag/diag.txt：点之前可见的标题里有「Team」，点「Team」之后开的是 Connect 那一页）。成员叫 TEAM_TOOLS、Worker、Ops 的那几遍，「包含」命中的才是左栏那一项，所以以前一直没露出来。

修法（提交 `a92f74d1`）：按「第一行正好是 Team」找左栏那一项的坐标再点（和认设置窗开没开是同一个比法）；点了页面没切过去就再点，最多三次。新测试 scripts/tests/ui_footprint_goto_team_test.py 3 条（把函数切下来接在假的探针上用 bash 跑）：对着改之前的函数 3 failed（tdd/red-14-goto-team-first-version.txt），改之后 3 passed（tdd/green-14-goto-team.txt）；文档守卫和它一起 35 passed（tdd/guard-after-q4.txt）。改之后在同一个试验 home 上单独重跑这一步 3 遍都过（step07-rerun/after-fix-1.txt 到 3.txt：R3 OK，Bot 的预设下拉里没有插件的预设）。那三遍是 18:02–18:04 带着当时还没提交的改动跑的（提交 `a92f74d1` 是 18:04:46 才打的）；文件抬头的「被测提交 e95721d1」是改动之前的提交。产品代码没动。

第七遍在 /tmp/bot-wt/r38q2（`a92f74d1`）上：18:05:14 起跑；全量 450 passed, 7 subtests passed in 217.05s；model_check pass=15 fail=0；清单 18:08:52–18:28:49：和期望一致的步骤 14、不一致的步骤 0，accept 自己的 rc=0；结束时 Xvfb=0 应用=0 引擎=0。

| 步 | 结果 | 用时 |
|---|---|---|
| 01-pytest | rc=0，一致；450 passed, 7 subtests passed in 216.39s (0:03:36) | 217 秒 |
| 02-fresh-boot | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo a92f74d1） | 115 秒 |
| 02b-settle | rc=0，一致 | 11 秒 |
| 03-startup-timing | rc=0，一致 | 11 秒 |
| 04-exit-code-4 | rc=4，一致 | 64 秒 |
| 04b-settle | rc=0，一致 | 31 秒 |
| 05-crash-recovery | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo a92f74d1） | 158 秒 |
| 06-idle-look | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo a92f74d1） | 92 秒 |
| 07-ui-footprint | rc=0，一致；RESULT: PASS | 42 秒 |
| 08-fresh-boot-fi | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo a92f74d1） | 99 秒 |
| 09-provision-fi | rc=0，一致 | 1 秒 |
| 10-fault-injection | rc=0，一致；RESULT: PASS（11 项通过） | 103 秒 |
| 11-clean-install-walk | rc=0，一致；18:26:08	T+86.56	RESULT: PASS on DS-Bot 0.4.7（repo a92f74d1） | 91 秒 |
| 12-demo | rc=0，一致；[18:28:49 T+157.5s] RESULT: PASS on DS-Bot 0.4.7 × 1（repo a92f74d1） | 158 秒 |

第 2 步 02b 安顿那一行：settle-home.sh：安顿好了（worker 空闲、没有暂停的委派；用了 6 秒；点过 0 次 Continue）。第 7 步：R3 {"options":["DS Bot default (Standard)","Standard mode","PTC mode","Minimal mode","Creator mode"],"hasOurs":false}；R3 OK: Bot 的预设下拉里没有插件的预设；RESULT: PASS。第 11、12 步克隆核对的两行：第 11 步克隆到的提交 a92f74d1，被测的提交 a92f74d1，一致；第 12 步克隆到的提交 a92f74d1，被测的提交 a92f74d1，一致。变异记录沿用第六遍的两段（d5ed77e4 和 e95721d1 上）：那些脚本和测试在 `a92f74d1` 上没有变；K-082 的三条新测试对着改之前的函数是红的。第七遍的截图 24 张（rerun-accept-7/），构成相同。作者打开看过 4 张：

- `clean-install-walk/shots/03-chief-opening.png`：新人的 DS Bot 窗口，侧栏「SuperAgent 记账」、Chief〔Chief of Staff〕，6:26 PM 英语开场「Hey! I'm Chief — I'll be running your Bot team from here. 👋 / Bring me anything that needs a decision: I'll pick the right Bot for the job, hand off the work, and report back with results. For quick questions or small fixes, I'll just handle them myself. / What would you like the team to help with first?」——没有人格字样，A3 靠第二锚。
- `demo/run-1/main-path/shots/04-result.png`：群「You, Chief, Recorder-A」：人请 Chief 派 Recorder-A 建 classroom-A.txt（只写一行 HIVEBOT-A-OK），Chief 派活，Recorder-A「✅ 已创建 classroom-A.txt(团队工作区)，内容一行：HIVEBOT-A-OK，已验证无误。验收结果已记录。」（1 file changed +1 classroom-A.txt），Chief 6:28 PM「✅ 完成：Recorder-A 已创建 classroom-A.txt，我也核验过了，内容正是 HIVEBOT-A-OK 一行。」
- `shots/foot/02-plugins.png`：Plugins 页 5 installed，SuperAgent 开关开。
- `shots/foot/03-bot-preset-dropdown.png`（作者多看的一张）：设置窗 Team 页里成员 TEAM_TOOLS（Tools & File Tasks）的 Agent preset 下拉开着：DS Bot default (Standard)✓、Standard mode、PTC mode、Minimal mode（红字）、Creator mode——没有插件的预设。第 7 步的第 3 项这次就是靠它过的（K-082）。


### 第三次复核之后（提交 `a592d613`）

**第三次复核（同一位审查者，在 `e7ef6275` 上，18:39–18:46）：通过；必改 0 条，不阻塞 7 条**（结论在 reviews/recheck-3.md；逐条和处置见「只读审查」）。第 6 条：`a92f74d1` 补的三条测试没钉住 goto_team 的成功条件、点的坐标和每轮等的次数（把条件改成恒真、把坐标固定成 1 1，测试照样过），成员 Bot 要是正好叫「Team」还是会先点到侧栏里它的会话行。处置（提交 `a592d613`）：找左栏那一项时取页面顺序里最后一个同名的钮（设置窗画在侧栏之后）；测试 3 → 8 条——成功的条件、点的坐标、每轮 10 次（每次 0.5 秒）、最多 3 轮都钉住，页面切得慢（点了之后第 7 次读才看到）也算这一轮成功、不再重点。假探针不执行页面里的表达式，所以条件和坐标靠静态断言钉。先红后绿：对着改之前的函数 1 failed, 7 passed（tdd/red-15-goto-team-pin-first-version.txt），改之后 69 passed（tdd/green-15-goto-team-pin.txt）；提交之后文档守卫和这三条一起 40 passed（tdd/guard-after-t.txt）。

**变异（`a592d613` 的分支工作树上，提交之前跑的，内容相同；作者做的）。** 复核者的 15 项（reviews/recheck-3-mut3.py）在 `a592d613` 上：变红 11、存活 0、跳过 4——跳过的 4 项里 G01、G02、G05 是 goto_team 的写法变了、它的锚点对不上，照原意对着现在的写法重做（patches/mutate-r38f.py）3 项都变红；W04（每次等 30 秒）在它自己的记录里（在 `e7ef6275` 上）也是跳过——锚点对不上，不是活了；「sleep 3」由 test_the_wait_is_at_most_two_minutes 钉着。它的补做 4 项（reviews/recheck-3-mut3b.py）在 `a592d613` 上：G09（成功条件恒真）、G10（坐标固定成 1 1）变红（1 failed、3 failed）；G11、G12 的锚点因为写法变了对不上、被跳过，没有重跑——那份输出只有 G09、G10 两行（第四次复核第 2 条：以前这里写的是「[2, 2, 0, 0]」，对不上记录）。加上 15 项里原来活的 G07（每轮只等 1 次），三项现在都变红（mutations/on-`a592d613`-mut3.txt、on-`a592d613`-mut3b.txt、on-`a592d613`-mut3-redo.txt）。它第二轮的 18 项和补做的 3 项在 `e7ef6275` 上原样重跑（它自己做的，reviews/recheck-3-out/）：18 项 变红 16、存活 0、跳过 2，补做的 3 项 变红 2、存活 1（M19），和入库记录逐行相同。

**第八遍（最终提交 `a592d613` 的干净检出 /tmp/bot-wt/r38q2）：清单第 2 步不过。** 18:53:59 起跑；全量 455 passed, 7 subtests passed in 216.66s；model_check pass=15 fail=0；清单 18:57:37–19:13:03：和期望一致的步骤 6、不一致的步骤 1（02-fresh-boot），accept 自己的 rc=1——02b 到 07 没有跑（没有可用的 home）；结束时 Xvfb=0 应用=0 引擎=0。

| 步 | 结果 | 用时 |
|---|---|---|
| 01-pytest | rc=0，一致；455 passed, 7 subtests passed in 217.65s (0:03:37) | 218 秒 |
| 02-fresh-boot | rc=1，不一致；RESULT: FAIL on DS-Bot 0.4.7（repo a592d613） | 245 秒 |
| 08-fresh-boot-fi | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo a592d613） | 103 秒 |
| 09-provision-fi | rc=0，一致 | 0 秒 |
| 10-fault-injection | rc=0，一致；RESULT: PASS（11 项通过） | 109 秒 |
| 11-clean-install-walk | rc=0，一致；19:10:18	T+85.32	RESULT: PASS on DS-Bot 0.4.7（repo a592d613） | 90 秒 |
| 12-demo | rc=0，一致；[19:13:02 T+160.7s] RESULT: PASS on DS-Bot 0.4.7 × 1（repo a592d613） | 160 秒 |

不过的是 A4-worker：「A4 FAIL: marker not written in 180s」。逐会话诊断：Chief 的会话（main）里只有 list_bots、list_capabilities、list_connectors、list_secrets 这些查询，marker_calls 是空的，reason=no-marker-call；A4.1 读不到 W1（协调库里没有这件委派，no-such-work）。也就是这一次模型在 180 秒里没把第一件活派出去——不是判据漏认写入方式，也不是提交 `a592d613` 的问题（它只动了第 7 步的脚本和那条测试，没碰第 2 步的）。这是 K-019 那一类偶发（本轮 9 遍里出现 1 次）；现场：rerun-accept-8/out/02-fresh-boot.txt。同一个提交整套重来见下面。

**第九遍（同一个提交 `a592d613`；干净检出 /tmp/bot-wt/r38q2）。** 19:13:59 起跑；全量 455 passed, 7 subtests passed in 215.68s；model_check pass=15 fail=0；清单 19:17:35–19:39:14：和期望一致的步骤 14、不一致的步骤 0，accept 自己的 rc=0；结束时 Xvfb=0 应用=0 引擎=0。

| 步 | 结果 | 用时 |
|---|---|---|
| 01-pytest | rc=0，一致；455 passed, 7 subtests passed in 216.86s (0:03:36) | 217 秒 |
| 02-fresh-boot | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo a592d613） | 136 秒 |
| 02b-settle | rc=0，一致 | 12 秒 |
| 03-startup-timing | rc=0，一致 | 11 秒 |
| 04-exit-code-4 | rc=4，一致 | 64 秒 |
| 04b-settle | rc=0，一致 | 31 秒 |
| 05-crash-recovery | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo a592d613） | 179 秒 |
| 06-idle-look | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo a592d613） | 93 秒 |
| 07-ui-footprint | rc=0，一致；RESULT: PASS | 42 秒 |
| 08-fresh-boot-fi | rc=0，一致；RESULT: PASS on DS-Bot 0.4.7（repo a592d613） | 107 秒 |
| 09-provision-fi | rc=0，一致 | 1 秒 |
| 10-fault-injection | rc=0，一致；RESULT: PASS（11 项通过） | 114 秒 |
| 11-clean-install-walk | rc=0，一致；19:35:56	T+89.28	RESULT: PASS on DS-Bot 0.4.7（repo a592d613） | 93 秒 |
| 12-demo | rc=0，一致；[19:39:14 T+194.5s] RESULT: PASS on DS-Bot 0.4.7 × 1（repo a592d613） | 195 秒 |

第 2 步 02b 安顿那一行：settle-home.sh：安顿好了（worker 空闲、没有暂停的委派；用了 7 秒；点过 0 次 Continue）。第 7 步：R3 {"options":["DS Bot default (Standard)","Standard mode","PTC mode","Minimal mode","Creator mode"],"hasOurs":false}；R3 OK: Bot 的预设下拉里没有插件的预设；RESULT: PASS。第 11、12 步克隆核对的两行：第 11 步克隆到的提交 a592d613，被测的提交 a592d613，一致；第 12 步克隆到的提交 a592d613，被测的提交 a592d613，一致。变异记录：第六遍的两段加上 `a592d613` 上 goto_team 的那一批；别的脚本和测试没有变。第九遍的截图 24 张（rerun-accept-9/），作者打开看过 4 张：

- `clean-install-walk/shots/03-chief-opening.png`：新人的 DS Bot 窗口，侧栏「SuperAgent 记账」、Chief〔Chief of Staff〕，7:35 PM 英语开场「Hi! I'm Chief, your Chief of Staff. 👋 / I'll run your Bot team — assigning work to specialists, creating new ones when you need them, and reporting back to you. Anything that needs a decision or a delegation, just bring it to me. / So, what would you like the team to help with first?」——没有人格字样；句子里带着「Chief of Staff」，K-080 之后 A3 不再把它当成迟到的开场。
- `demo/run-1/main-path/shots/04-result.png`：群「You, Chief, Recorder-A」：人请 Chief 派 Recorder-A 建 classroom-A.txt（只写一行 HIVEBOT-A-OK），Chief 7:38 PM「收到，这就派给 Recorder-A。」并派出，Recorder-A「已创建 classroom-A.txt，文件内容为一行：HIVEBOT-A-OK（本条即群通知）。」（1 file changed +1 classroom-A.txt），Chief「任务完成 ✅ Recorder-A 已在团队工作区创建 classroom-A.txt，内容为一行 HIVEBOT-A-OK，路径：…，并已读回校验无误。」
- `shots/foot/02-plugins.png`：Plugins 页 5 installed，SuperAgent 开关开。
- `shots/foot/03-bot-preset-dropdown.png`（作者多看的一张）：设置窗 Team 页里成员 TEAM_TOOLS（Worker · file ops）的 Agent preset 下拉开着：DS Bot default (Standard)✓、Standard mode、PTC mode、Minimal mode（红字）、Creator mode——没有插件的预设。第 7 步的第 3 项这次是按「同名的钮取最后一个」点开的（提交 a592d613）。

## 截图

24 张，都在 rerun-accept/ 下：清单的 shots/ 13 张（crash 4、fi 3、foot 3、idle 3），干净安装走查的 3 张，演示的 8 张。作者打开看过 3 张：

- rerun-accept/clean-install-walk/shots/03-chief-opening.png：新人的 DS Bot 窗口，侧栏「SuperAgent 记账」和 Chief（Chief of Staff），8:45 AM 的开场白，输入框 Message Chief；
- rerun-accept/demo/run-1/main-path/shots/04-result.png：群「You, Chief, Recorder-A」，Chief 派给 Recorder-A，Recorder-A 建了 classroom-A.txt（1 file changed +1），Chief 回「完成：classroom-A.txt 已创建…」；
- rerun-accept/shots/foot/02-plugins.png：Plugins 页，5 installed，Installed plugins 下 SuperAgent 一行、开关开着。

返修之后那一遍又收了 24 张，在 rerun-accept-2/ 下，构成相同。作者打开看过 3 张，和第一批相同的三处：

- rerun-accept-2/clean-install-walk/shots/03-chief-opening.png：新人的 DS Bot 窗口，侧栏「SuperAgent 记账」和 Chief（Chief of Staff），1:33 PM 的开场白——这一遍是英语：「Hi! I'm Chief, your Bot team's Chief of Staff. I'll run the team for you … What would you like the team to help with first?」（第 8 步那一遍的开场是中文「首席管家」，见上面 K-080），输入框 Message Chief；
- rerun-accept-2/demo/run-1/main-path/shots/04-result.png：群「You, Chief, Recorder-A」，Recorder-A 建了 classroom-A.txt（1 file changed +1），Chief 回「任务完成 ✅ Recorder-A 已在团队工作区创建 classroom-A.txt，我已亲自读取回验：文件内容仅一行 HIVEBOT-A-OK，确认无误。」（1:36 PM）；
- rerun-accept-2/shots/foot/02-plugins.png：Plugins 页，5 installed，Installed plugins 下 SuperAgent 一行、开关开着。

第四遍又收了 24 张（rerun-accept-4/），第五遍收了 24 张（rerun-accept-5/），构成相同。第四遍的 24 张作者没有逐张打开看（那一遍的第 5 步不过，结论不靠截图）。第五遍的 24 张里作者打开看过 3 张（同上三处）：

- rerun-accept-5/clean-install-walk/shots/03-chief-opening.png：新人的 DS Bot 窗口，侧栏「SuperAgent 记账」和 Chief（Chief of Staff），4:22 PM 的开场白「Hi! I'm Chief — I'll run your Bot team from here: routing work, creating specialists when you need them, and reporting back. … What would you like the team to help with first?」（这一遍的开场里没有人格字样，A3 靠第二锚判的），输入框 Message Chief
- rerun-accept-5/demo/run-1/main-path/shots/04-result.png：群「You, Chief, Recorder-A」，Recorder-A 建了 classroom-A.txt（1 file changed +1），Chief 回「我来快速核验一下文件确实存在，然后向群里确认结果。」和「已核验完成。文件名：classroom-A.txt…内容：仅一行 HIVEBOT-A-OK，我亲自读取确认无误。Recorder-A 完成得又快又准，任务关闭。」（4:24 PM）
- rerun-accept-5/shots/foot/02-plugins.png：Plugins 页，5 installed，Installed plugins 下 SuperAgent 一行、开关开着

第六遍又收了 24 张（rerun-accept-6/），构成相同；作者打开看过同样三处：

- `clean-install-walk/shots/03-chief-opening.png`：新人的 DS Bot 窗口，侧栏「SuperAgent 记账」、Chief〔Chief of Staff〕，5:48 PM 英语开场「Hi! I'm Chief, your Chief of Staff — I'll run your Bot team: deciding who does what, creating specialists when you need them, and reporting results back to you. / Come to me whenever something needs a decision or a task you don't want to juggle yourself. What would you like the team to help with first?」——没有人格字样；这一句里带着「Chief of Staff」，A3 靠 K-080 之后不再把它当成迟到的开场。
- `demo/run-1/main-path/shots/04-result.png`：群「You, Chief, Recorder-A」，人请 Chief 派 Recorder-A 建 classroom-A.txt，Recorder-A 建好（1 file changed +1 classroom-A.txt），Chief 5:50 PM「已完成 ✅ classroom-A.txt 已创建在团队工作区，内容正好一行 HIVEBOT-A-OK，我也亲自核对过了。」
- `shots/foot/02-plugins.png`：Plugins 页 5 installed，SuperAgent 开关开。这一遍界面核对只有这 2 张：第 3 项没走到截图那一步（K-082）。

## 只读审查（合并前）

**第一位审查者没有写结论。** 它是上一段会话请的只读子代理（任务书在 patches/review-prompt.md），09:23–09:40 在游离检出 /tmp/bot-wt/r38-review（头 `61fb02bc`）上做；审到一半那一段会话就结束了，最后那一段结论和最后的回复都没有拿回来。留下的是它边审边记的笔记和变异记录（reviews/，原样收进；reviews/README.md 是作者对这些记录的说明，不是它的结论）。笔记里写下、返修时处置的：

| 笔记里的发现（作者的编号，见 reviews/README.md） | 怎么处置 |
|---|---|
| 1 演示脚本原样写 clone 的地址（它记成 F1，待定级）：清单把被测的检出交给它之后，第 12 步的输出里是本机的路径 | 「输出里怎么称呼 clone 的地址」收成 scripts/lib/clone-source.sh 一份，三份脚本都从它取（`bbcce844`）；返修之后清单那一遍，走查、演示和清单的输出里没有被测检出的路径（入库脚本查过） |
| 2 它自己的变异存活 3 项：带令牌的那一支只剩 https（R02、R11）；库匹配 DSH_HOME 不认行首（R12） | 测试补上 http、git、ssh 的令牌地址（库、走查、清单三处）和名字以 DSH_HOME 结尾的另一个变量；重做的 N02、N38 和原样的 R12 都变红 |
| 3 clone 失败时地址进输出：本地路径不存在时 git 的报错进了 00-clone.txt；查询串里的令牌原样写进 S0.1 那一行 | 地址后面带着 ? 或 # 的也不写；地址不进输出的那几种，失败时不收 git 的报错，改收一句（`clone_failed_note`） |
| 4 清单不自己比对克隆到的提交，只靠人读 | 清单结尾自己核对，对不上多算一步不一致 |
| 5 README 说 red-1 的明细在 red-1b，其实那是另一遍 | 「先红后绿」那张表里改了 |
| 6 它记下、作者这样处置的：`ssh://git@主机/路径` 也归到「不写」（保守，库的头注释写明）；「收之前数不到只打注意、不判不过」和原设计一致，但只看 RESULT 行的人看不到（返修：结论行后面也带上）；K-048 那一行没转义的竖线（这一轮改掉）；patches/ 里的个人路径（K-055 同类，没动） | 见各行 |

它核过没问题的（笔记第 1、4、5、6 节）：入库的数逐个对上、文档计数、K-075 的证据够、截图抽看 6 张、新增行的凭证扫描。它没做完的：结论段（通过还是不通过、必改几条、不阻塞几条）。

**返修（11:16–11:45，提交 `bbcce844` 到 `b5a91a57`；重跑清单时又修了一处开场判据，`fa85326b`）。** 见上面「返修改的」那张表；先红后绿（第一版测试对着返修之前的脚本 26 failed, 14 passed, 4 subtests passed）；变异、全量、20 单元、清单都在 fa85326b 的干净检出上重跑，数见各节的「返修之后」（第一次在 `8bbd5bc7` 上起的，那一遍全量带着一条红，停掉了，见「全量」和幻觉日志 H-198）。

**复核（返修之后另请的一位只读审查者，看返修和整个 PR）。** 它是只读子代理 `review-r38b`（任务书在 patches/recheck-prompt.md，是实际发出去的那一份），13:55–14:40 在游离检出 /tmp/bot-wt/r38-review2（头 `19465ef4`）上做，结论在 reviews/recheck-1.md。**结论：通过；必改 1 条、不阻塞 10 条。**

必改的一条：六处占位没填——这一页、ACCEPTANCE、KNOWN-ISSUES、RELEASE-NOTES、work/LOG.md 和入库的任务书里，复核的结论当时还留着占位。这一批文档提交补上。

| 不阻塞的十条 | 怎么处置（提交 `b9abbf4e`；先红后绿：补的测试对着复核时的脚本是 4 failed, 92 passed, 3 subtests passed in 2.35s，改完四个文件 109 passed, 7 subtests passed in 11.07s） |
|---|---|
| 1 清单结尾的核对只认 `RESULT: PASS … on DS-Bot`，走查不过的那一行读不到，写成「没读到」；读不到被测的提交时后半的比较恒真 | 模式改成读得到不通过的那一行；读不到被测的提交时打一行「注意」、不说一致。各补一条测试 |
| 2 scp 写法带 ? 或 # 时地址原样写，和「后面带着 ? 或 # 的也不写」不一致 | `clone_kind` 加一支；补 2 种地址的用例 |
| 3 测试没钉住六处（`git@` 那一支放宽成 `*@*`；同一个地址里多一个 `deploy@`；原样那支少了 `ssh://`；演示脚本的结论行写地址；缩写的比较只留一个方向；最后一行去掉 `FAIL_N` 的条件） | 用例和断言补齐；每处改一下都变红（下面「只读复核之后的变异」的 K02 到 K07） |
| 4 PLAN 写「第 38 轮仍 77 条」，实际 79 条（最大编号 K-080） | 改了（之后又记了 K-081，是 80 条） |
| 5 这一页的文件数写 260/261，实际 263/262 | 改成最后现算 |
| 6 假令牌的说明不全：说 5 处，patches/ 里还有 3 处 | 说明改成现算的清单 |
| 7 on-fa85326b-mut-a3.txt 的抬头写死了上一个提交号 | 脚本改成从 git 读；换成本遍的那一份 |
| 8 第一位审查者笔记里「合并后用公开地址另跑」在 PLAN 里没有对应的未勾项 | PLAN 加了一条未勾项 |
| 9 开场判据角上的顺序比原来松：人之前 Chief 说过一句不带人格字样的话、人在前、带人格字样的回答在后——旧 FAIL，新 PASS | 是有意的（第二锚的本意：先于人开过场就不算迟到）；拿一条测试钉成 PASS |
| 10 两遍变异记录里 D01、E01 红的条数差 1 | 那两项数的是全机器的引擎，和机器上有没有别人的引擎有关，见「只读复核之后的变异」 |

它自己做的：基线 136 passed、model_check 15/0；`clone_kind` 试了 33 种地址；取不到库时走查 rc=2、清单 rc=2、演示 ABORTED rc=4；作者的 87 项变异原样重跑，逐行一致；自己写了 33 项变异（reviews/recheck-1-mut-mine.py），存活 6 项（Y04、Y05、Y07、Y17、Y23、Y26），都是第 3 条说的那几处，补测试之后在 `c246752e` 上都变红；各文档的数逐个对上；新增的 9624 行扫过凭证；截图看了 4 张。它的探针输出在 reviews/recheck-1-probes/。它没核的：全量、wait_window_test、20 单元和清单的重跑、其余 44 张截图。

处置之后变异、全量和清单在 `b9abbf4e` 的干净检出上重跑：变异和全量都过了，清单第 5 步不过（上面 K-081）；改判据（`c246752e`）之后整套重来，数见各节的「只读复核之后」。
**第二次复核（同一位审查者，在 `6e5d3d69` 上，16:40–16:58；结论在 reviews/recheck-2.md）：通过；必改 0 条，不阻塞 8 条。** 它实跑的基线：八个测试文件 152 passed、model_check 15/0。它核过没问题的：上一轮 10 条的处置（8 条到位、2 条是说明）；它自己的 33 项在 `6e5d3d69` 上原样重跑是变红 31、存活 0、跳过 2，逐行和作者的记录相同；作者的 87 项、开场判据 4 项和 K01–K09 在它的检出上都红；A4.1 不藏该红的（它在第一次停引擎之前，这一步的结论在它之前就判完了）；探针 newpart-idle 以前其实每 1 秒试一次（头注释写错了）、现在才是 3 秒，60 秒的超时和成功时的输出没变，读它的脚本不会读错；K-081 的诊断成立（引的 DS-Bot 源码几行和 0.4.7 一致）；各文档的数对得上；三个提交新增 4692 行扫描没有密钥。它没核的：全量、20 单元、清单整遍、wait_window_test.py（只看了入库的输出）；第 3、4 遍的试验目录不许碰；新收的 48 张截图只看了 2 张。

它自己又对 K-081 那三处改动做了 21 项变异（reviews/recheck-2-mut2.py、recheck-2-mut2b.py；它在 `6e5d3d69` 上的输出在 reviews/recheck-2-out/）：变红 14、存活 5——活的都是时间常数和说明文字（去掉 sleep 3、轮询间隔、默认超时、求值出错时清掉上一次的返回没有用例、读不到时那一行不说原因）。

不阻塞的 8 条和处置：

| # | 意见 | 处置 |
|---|---|---|
| 1 | work/LOG.md 写「33 项变异在 b9abbf4e 上重跑，31 项都变红」：入库的记录是 c246752e，而且是变红 31、跳过 2 | work/LOG.md 改对了 |
| 2 | 本页假令牌「一共 8 处」不对：是在收它的笔记之前算的 | 改成定稿时现算的（「先红后绿」那张表下面） |
| 3 | K-081 的诊断漏了两条入库证据（两遍的 02b 安顿都点过 1 次 Continue；第 3 遍的 W1 是在安顿里了结的，不是「在下一次启动时续跑完」）；「有没回答的提问就不续跑」是推断 | 「第四遍第 5 步不过的原因」、work/LOG.md、已知缺陷 K-081 那一行都改了；补 k081-diag/02b-settle-continue.txt（引文和读法） |
| 4 | KNOWN-ISSUES 里 K-081 的出处路径重复了一段 | 改了 |
| 5 | 幻觉日志三条新行的顺序是 H-200、H-202、H-201 | 调成 H-200、H-201、H-202 |
| 6 | K-081 那三处改动没有入库的变异记录；它那 21 项里活了 5 项 | 测试多 5 条钉住（提交 `27e718e3`，先红后绿）；其中钉轮询间隔的那一条第一次没钉住（H-204，提交 `e95721d1` 改）；它那 21 项原样重跑：18 项那一批先在 `d5ed77e4` 上是变红 15、存活 1（M15），提交 `e95721d1` 改了那条断言之后在它的干净检出上是 16 项都变红，补做的 3 项里 M08、M17 都红（M19 见上面「第二次复核之后的变异」）；作者又补一批 E01–E06（patches/mutate-r38e.py）：6 项都变红 |
| 7 | 「第四遍的作者」「第五遍的作者」读起来像两个人 | 改了 |
| 8 | fresh_boot_evidence.py 的 sqlite3.connect 在 try 外面，连接出错时是 traceback、退出码 1 | 改了（提交 `27e718e3`）：连接出错也是 4 并说原因；fresh-boot.sh 读不到时那一行也说「读不到」并带原因 |

提交 `27e718e3` 推上去的时候带着一条红的全量（文档守卫 1 条：我把它接了管道，退出码被盖住了），`d5ed77e4` 改掉，记幻觉日志 H-203；补的断言里有一条没钉住（H-204），`e95721d1` 改掉。之后第六遍在 `d5ed77e4` 的干净检出上整套重来（数见「第二次复核之后的变异」「全量」「第六遍」）。
**第三次复核（同一位审查者，在 `e7ef6275` 上，18:39–18:46；结论在 reviews/recheck-3.md）：通过；必改 0 条，不阻塞 7 条。** 它实跑的基线：九个测试文件 160 passed、7 subtests，model_check 15/0。它核过没问题的：上一轮 8 条都到位（K-081 诊断的补正读法对）；K-082 的诊断成立、修法不藏该红的（goto_team 只是导航，第 3 项的判据在它之后照旧判，三次都切不过去仍然判不过）；M19 的说法成立；它第二轮的 18 项在 `e7ef6275` 上原样重跑 16 红、0 活、2 跳过，补做的 3 项和入库记录逐行相同，原来活的 M09、M15、M16、M17 现在都红；各文档的数都对得上（全量 450、第七遍 14 步一致、第六遍 13 一致 1 不一致、已知缺陷 81 条、幻觉日志 205 条）；文件数和假令牌那一句是现算的；没有新占位；五个提交新增 4371 行没有密钥。它另写了 19 项针对新改动（reviews/recheck-3-mut3.py、recheck-3-mut3b.py）：15 红、4 活（G07、G09、G10 是 goto_team 的，第 6 条）、一项跳过（W04）。它没核的：全量、清单整遍、20 单元（只看了入库输出）；新收的 47 张截图只看了 1 张；17:41:50 机器上那 1 个 Xvfb、6 个应用进程、1 个引擎是谁的——是第六遍的清单，那一段和它同时在跑（见「第二次复核之后的变异」）。

不阻塞的 7 条和处置：

| # | 意见 | 处置 |
|---|---|---|
| 1 | 证据页把第二次复核记在 `d5ed77e4` 上（实际在 `6e5d3d69`）；「在 `d5ed77e4` 上 18 项那一批 16 项都变红」不对（那是 `e95721d1` 上的） | 改了：那三处写 `6e5d3d69`；第 6 行拆成 `d5ed77e4` 上 15 红、M15 存活和 `e95721d1` 上 16 红 |
| 2 | 第六遍、第七遍两张步骤表是坏的（用时是空的，结果只剩退出码） | 改了取数：每行是「rc=…，一致；RESULT 行」和用时 |
| 3 | 「（17:36:50–引擎=1）」取错了字段；那一段收尾数到的 Xvfb=1、应用=6、引擎=1 没说明是谁的 | 改了：结束时刻取对；写明那一段和第六遍的清单同时在跑，那些是清单那边的 |
| 4 | 「## 截图」的标题丢了，第一遍到第六遍的截图说明挂到了「第七遍」底下 | 标题补回来了 |
| 5 | RELEASE-NOTES 最上面一节多了标点（「改了什么：；」「另记。；」） | 改了 |
| 6 | goto_team 的三条测试没钉住成功条件和点哪儿；每轮等的次数没钉住；成员 Bot 要是正好叫「Team」还是会被先点到 | 提交 `a592d613`：同名的钮取页面顺序里最后一个；测试 3 → 8 条，先红后绿；它的 G07、G09、G10 现在都红，锚点对不上的 G01、G02、G05 照原意重做都红（见「第三次复核之后」） |
| 7 | step07-rerun/after-fix-*.txt 抬头的「被测提交 `e95721d1`」不准（那三遍是带着还没提交的改动跑的） | 在「第七遍」那一节写明了 |

**第四次复核（同一位审查者，在 `b33d3703` 上，19:45–19:56；结论在 reviews/recheck-4.md）：通过；必改 0 条，不阻塞 5 条。** 它实跑的基线：九个测试文件 165 passed、7 subtests，model_check 15/0。它核过没问题的：第三次复核的 7 条里第 1、2、4、5、6、7 条到位；goto_team 原来恒真的三处（成功条件、中心坐标、每轮 10 次 × 0.5 秒、最多 3 轮）现在都是原文断言，另补了读标题次数的行为断言（慢切换 7 次、重点 11 次、放弃 30 次）；它上一轮活的 G07、G09、G10 现在都红；作者照原意重做的 G01、G02、G05 改法对、3 项都红；它第二轮的 15 项在 `a592d613` 上 11 红、0 活、4 跳过，和入库记录一致。第八遍第 2 步不过的诊断站得住（逐会话诊断里只有 Chief 的会话、没有任何派出委派的调用，协调库里没有 W1；A4.1「读不到」那一行第一次在真的清单里出现；FAIL、rc=1、6 步一致 1 步不一致原样入库；「本轮 9 遍里 1 次」对）；第九遍 14 步一致，核对两行都是 `a592d613`。各文档的数对得上（全量 455 两遍、变异的合计、文件数、假令牌那一句点了名的文件逐个对得上）；没有占位；e7ef6275..`b33d3703` 新增 2706 行没有密钥。它另写了 10 项（reviews/recheck-4-mut4.py）：6 红、2 活（记成 K-083）、2 项它的锚点没对上。它没核的：全量、清单、20 单元（只看了入库的输出）；第八遍、第九遍新收的 38 张截图一张没看；「取最后一个同名的钮」没有对着真的界面试（只有静态断言和假的探针；第九遍的第 7 步在真界面上 R3 OK 是作者跑的）。

不阻塞的 5 条和处置：

| # | 意见 | 处置 |
|---|---|---|
| 1 | 第六遍清单的时间窗两份文档各写错一个：这一页写 17:41:50–17:51:27，LOG 写 17:51:27–17:51:27；实际是 17:31:19–17:51:27 | 改了两处。LOG 那一段的起跑时刻也取错了（写成第一段变异结束的 17:18:48，实际是 17:05:22），一并改了；PR #70 的正文里第六遍清单的起始时刻也错了，改正 |
| 2 | 「它的补做 4 项在 `a592d613` 上：[2, 2, 0, 0]」对不上记录：那份输出只有 G09、G10 两行，G11、G12 被跳过、没有重跑 | 改成照记录写（见「第三次复核之后」） |
| 3 | PLAN.md 第 69 行是坏行：第三次复核之后补进去的一句接在行尾竖线后面，三列的表成了四格 | 改了：那一句并进第三格 |
| 4 | AI-HALLUCINATION-LOG.md 第 271 行是坏行：行内代码里的竖线没转义，读的人看到的是 5 格（以前就有） | 改了：竖线转义 |
| 5 | goto_team 还没钉住的（找钮时不看可见、找标题只看 h1）和没试过的（设置窗重新开在 Team 页上、成员又正好叫 Team）；假探针把读标题的次数写在 /tmp，不看 TMPDIR | 记成 K-083，脚本没有再改（见「没做的」） |

第 3、4 条为什么以前没人看见：文档守卫 `scripts/tests/product_docs_tables_test.py` 按「行内代码里的竖线不算分隔符」数格（GitHub 不是这样切的，还有一条测试把这一点钉成对的），PLAN 的表也不在它的范围里。这次把守卫改成只认转义的竖线，PLAN 和更新说明里的表也一起数：先红后绿（tdd/red-16a-gfm-pipe-test-first.txt、tdd/red-16b-gfm-width-against-docs.txt、tdd/green-16-gfm-table-guard.txt），测试 11 → 12 条。顺着守卫又查出 PLAN 里 K-082 那一行、PR #70 的正文都把第九遍写成了第八遍，也改了（H-207）。

**第五次复核（同一位审查者，在 `62818493` 上，只看第四次之后那一个提交和 PR 正文，20:11–20:17；结论在 reviews/recheck-5.md）：通过；必改 0 条，不阻塞 4 条。** 它核过没问题的：第四次 5 条都处置了（两处时间窗对着 rerun-6-driver.out 和 01-pytest.txt 核过；「补做 4 项」和记录一致；PLAN 第 69 行并回第三格；K-083 和它自己的 10 项一致）；守卫按 GFM 数格的改法对，实跑 12 passed，没有误伤（七份文档 27 张表、552 行，没有别的行内代码里带没转义的竖线；RELEASE-NOTES 里一张表都没有）；它试的四种改法里三种被拦住（行内代码的豁免加回去、转义的竖线也算分隔符、不查分隔行），范围缩回 docs/product 拦不住（第 3 条）；新写的几段都和记录对得上（幻觉日志实数 208 行，分类 29 + 26 + 74 + 72 + 7）；「第八遍」「第九遍」在各文档和 PR 正文里没有再写反的；e7ef6275 之外新增的 777 行没有凭证、占位、坏表；文件数那一句和实数对。它没核的：全量、清单、20 单元没有跑；PR 正文只核了点名的几处和表的形状。

不阻塞的 4 条和处置：

| # | 意见 | 处置 |
|---|---|---|
| 1 | ACCEPTANCE 的 pytest 行写「456 条全过」，这个数没有整遍跑过（最后整遍跑过的是 a592d613 上的 455 条） | 改了：写明是收集到的条数、最后一次整遍跑过的是哪一个、整遍在合并之后的主线上跑（见「没做的」） |
| 2 | AI-HALLUCINATION-LOG 第 274 行的转义写了两个反斜杠（渲染是对的，代码里显示出来和别处不一样） | 改成一个 |
| 3 | 守卫的范围没有测试钉着：缩回 docs/product 照样全过，往 PLAN.md 里注入坏行也不报 | 加了一条断言 PLAN 和 RELEASE-NOTES 在范围里，测试 12 → 13 条；对着「缩回去」的改法那条是红的（tdd/red-17a-scope-not-pinned.txt），改回来是绿的（tdd/green-17-scope-pinned.txt） |
| 4 | PR #70 正文三处小错：提交表最后一行（e7ef6275）排在 62818493 之后；「数」的标题里「脚本和测试的最后一个提交」说了两遍；第八遍、第九遍写的是驱动的起止，不是清单的 | 都改了（patches/mkprbody6.py）：e7ef6275 挪到 a92f74d1 之前；标题重写；清单的起止改成 18:57:37–19:13:03 和 19:17:36–19:39:14 |

**第六次复核（同一位审查者，在 `dc7f6906` 上，只看第五次之后那一个提交和 PR 正文，20:21–20:26；结论在 reviews/recheck-6.md）：通过；必改 0 条，不阻塞 1 条，可以合并。** 第五次的 4 条都改到位：ACCEPTANCE 的 pytest 行写明 457 是收集到的条数（它实跑文档守卫 13 passed）；幻觉日志第 277 行是一个反斜杠；范围测试对着「缩回 docs/product」的改法变红，和作者的 red-17a 一致；PR 正文的提交表顺序、「数」的标题、第八遍和第九遍的起止（18:57:37–19:13:03、19:17:36–19:39:14）都对。它顺手核过的：这一页和 LOG 里第五次那几段、H-209 和 H-210（幻觉日志 210 行，分类 29 + 27 + 74 + 73 + 7）、RELEASE-NOTES、KNOWN-ISSUES 第四节；62818493..`dc7f6906` 新增 655 行没有凭证、占位、坏表。它没核的：全量、清单、20 单元没有跑。

不阻塞的 1 条：新加的范围测试只钉住「两个路径在名单里」，没钉住「它们真的被查」——让真正查表的那条测试跳过 docs/product 以外的文档（它的 B1），或让 problems() 对这两个文件不读表（B3），13 条照样全过（它试的三种绕法里这两种活着，记录在 reviews/recheck-6-out/scope-mut.txt）。记成 K-084，没有再改：两种活法都要有人专门去改查表的那一段才会发生。以后要钉得更死：在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来，再把逐文档的断言改成一个个文档比。

**合并和合并后的回测。** `gh pr merge 70 --merge`（20:26:23）合并，合并提交 `5b536066`，一共 23 个提交。主工作区用 ff-main.py 快进到 `5b536066`：work/LOG.md 和 PLAN.md 与另一个会话没提交的改动三方合并干净，CLAUDE.md 没动。回测在 `work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11`（另开日志 PR）：主工作区全量 457 passed, 7 subtests passed in 216.62s (0:03:36)、model_check pass=15 fail=0；合并提交 `5b536066` 的干净检出上，第 11、12 步从公开仓库克隆（设了 `ACCEPT_CLONE_URL`）：入库的验收清单和期望一致的步骤 14、不一致的步骤 0，两步 RESULT 行里的 repo 就是 5b536066；干净安装实走 clone 82.59 秒、安装 34.85 秒、出开场 6.047 秒、合计 170.1 秒；演示这一遍 clone 73.79 秒、主路径 172.6 秒、从开始到结束 251.5 秒；起止 20:30:48–20:54:13。 457 条到这里才整遍跑过（合并前 ACCEPTANCE 那一行写的是「收集到的条数」）。

## 没做的

- 重跑都是作者做的，不是审查者做的；复核（返修之后请的那一位）也是只读、不重跑。
- `b9abbf4e`、`c246752e`、`d5ed77e4` 上都没有重跑 20 单元：改的是清单结尾的核对、clone 地址的说法、第 2 步的判据和测试，20 单元的脚本没动。
- 复核第 9 条（开场判据角上的顺序比原来松）没有改回去：按第二锚的本意，先于人开过场就不算迟到；拿一条测试钉成有意的 PASS。
- K-081 是基座行为，没有修（也不该在插件里修）：worker 的提问没人回答、应用又在它干活中途被关掉，Chief 的 New part 会被那句「等当前这一轮结束」一直拒着。
- 清单结尾的核对读不到被测的提交时的那一行「注意」、第 2 步 A4.1「等不到」的那一行注意，都只有测试守着；入库的几遍里前一种没出现过，后一种第五遍没有出现（等到的是 `A4.1 OK: W1=done（等到 worker 把 W1 做完才停引擎）`）。
- 第四遍的截图（24 张）作者没有逐张打开看；那一遍的第 5 步不过，结论不靠截图。
- 第四遍安顿里那一次 Continue 是不是点在 W1 这件委派上，入库材料里看不出来；「带着没回答的提问时点 Continue 也不续跑」是推断。
- A4.1「读不到」那一行（第二次复核之后加的）只有测试守着，入库的几遍里没有真的出现过。
- 复核者第二轮的 M19（读不到时不说原因）在原样重跑里是存活：它的改法把一句不带原因的分支插在 *) 之前，被新加的带原因的那一句挡在后面、轮不到执行；同一个意思由作者的 E02 覆盖。
- 清单没有在 `e95721d1`（只改了一行测试）上再跑；第七遍在 `a92f74d1` 上 14 步一致，第八遍在最终提交 `a592d613` 上第 2 步不过（K-019 那一类偶发），第九遍在同一个提交上 14 步一致。
- 第四次复核第 5 条记成 K-083，脚本没有再改：goto_team 找钮时不看「可见」、等标题只看 h1，这两处测试没钉住（复核者新做的 10 项里活的 2 项）；假探针把读标题的次数写在 /tmp，不看 TMPDIR；设置窗要是重新开在 Team 页上、成员又正好叫「Team」，会不会点到成员行没有试。
- 第八遍、第九遍新收的 38 张截图没有逐张打开看（作者看过第九遍的 4 张，复核者一张没看）；结论不靠截图。
- 第四次复核之后只改了文档和文档守卫那一个测试文件，全量没有在这个提交上单独跑：合并之后在主线上跑（见 m27）。
- 第五次复核之后又改了一个提交（文档，加文档守卫里一条钉住范围的测试）：收集到 457 条，整遍同样没有单独跑，合并之后在主线上跑（见 m27）。这个提交请同一位审查者看过一眼，结论记在 m27 那一页和 work/LOG.md 里。
- 第六次复核那一条不阻塞的（范围测试只钉住名单、没钉住「真的被查」）记成 K-084，没有再改；它试的两种活法都要有人专门去改查表的那一段才会发生。
- 合并后的回测（m27）和 457 条的整遍是作者做的；日志提交请只读审查看了六次（第七次：通过，必改 0 条、不阻塞 2 条；换了一位之后第八次、第九次：不通过，必改 1、3 条；又换了一位第十次：不通过，必改 2 条；再换了一位第十一次：不通过，必改 1 条——不通过的四次指的都是日志提交自己漏写、放错、没改到的内容和说过头的话；第十次指的在 53a39d86 处置、第十一次复核确认，第十一次指的在 9cc786c8 处置、第十二次复核确认通过；第十二次的 2 条不阻塞在后面那个提交里处置、没有再请复核，见 m27 的「只读审查」）。
- 开场判据（K-080）改了之后，为证的只有第二遍那一遍会话文件的重判（旧 FAIL、新 PASS）和第三遍的整遍清单；没有收集到「人先说话、开场迟到」的真会话文件，那一条只有合成事件的测试守着。
- 第一位只读审查者的结论没有拿回来（那一段会话在它审到一半时结束）；这个 PR 合并前的结论由复核的那一位给（见「只读审查」一节）。
- 第 11、12 步这两遍克隆的都是本地检出；合并后从公开仓库克隆的那一遍另存一页（m27）。
- clone 成功时 git 的输出原样收：远程地址 clone 成功时 git 会不会把地址回显出来，没有实测（K-079）。本地检出和 `file://` 实测不会；失败的两种（本地路径、查询串里的令牌）不收 git 的报错。
- 「收之前数不到就出注意」那一支（连同结论行后面带话）只有假启动器的测试守着，20 单元里没见过它真的出现。
- 清单里别的全机器口径的读数没动（accept.sh 的 count()、演示脚本里几处 engines=）：它们是「这台机器上没有别的 DS-Bot」的前提，不是 K-078 说的那一行。
- 老批变异里锚点过期的 17 项原样重跑时跳过（不算「还守着」）；它们的意思都按现在的写法重做进了新批，对照表见「变异检查」。
- ACCEPTANCE 的 §4 证据索引没有加 m19 之后的目录（以前就没有加，这一轮也没补）。
- 合并后的回测另存一页（m27）。
- 等用户定的六件不变（K-057；K-058、K-059、K-060 是否并进 K-054；bot-reap 白名单；CLAUDE.md；~/.bash_history；要不要换 key）。

## 文件

| 目录或文件 | 内容 |
|---|---|
| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |
| tdd/ | 先红后绿的输出（见上面那张表） |
| mutations/ | on-d22d100f-mut-r38.txt（27 项加 M00）、driver.out、on-d22d100f-pytest.txt、on-d22d100f-model-check.txt |
| rerun-2-driver.out | 返修之后那一次总驱动的输出（patches/rerun-2.sh：变异、全量、清单、20 单元四段的退出码和时刻） |
| mutations/（第二批） | on-fa85326b-mut-r38b.txt（四批，共 87 项）、on-fa85326b-pytest.txt、on-fa85326b-model-check.txt |
| rerun-stopped-1/ | 第二批的第一次（在 `8bbd5bc7` 上）：总驱动的输出、那一遍全量的尾部（1 failed：m26 的 SHA256SUMS 漏了 reviews/）。清单起到第 1 步就停了，这一遍的数不用 |
| rerun-2-prev-driver.out、rerun-accept-2-prev/、rerun-soak-2-prev/ | 第二遍（`e1de334c`）：总驱动的输出、清单的汇总和各步输出（这一遍没收截图）、20 单元的输出 |
| mutations/（第二遍和重判） | on-e1de334c-mut-r38b.txt、-pytest.txt、-model-check.txt；on-e1de334c-a3-rejudge.txt（同一批会话文件，旧判据 FAIL、修好的 PASS）；on-e1de334c-a3-diag.txt（逐会话看 A3 的诊断，脚本是 patches/a3-diag.py） |
| rerun-accept-2/、rerun-soak-2/ | 返修之后那一遍（fa85326b）：构成和 rerun-accept/、rerun-soak/ 相同 |
| rerun-accept-4/ | 只读复核之后那一遍（b9abbf4e）：构成和 rerun-accept-2/ 相同（没有 20 单元）；第 5 步不过 |
| rerun-accept-5/ | 改判据之后那一遍（c246752e）：构成相同；14 步都和期望一致 |
| rerun-4-driver.out、rerun-5-driver.out、rerun-5b-driver.out | 第四遍、第五遍总驱动的输出（patches/rerun-4.sh、rerun-5.sh：变异三批、全量、清单的退出码和时刻；第四遍那份里「清单那一段 rc=0」是外层包装的退出码，accept 自己的 rc 在 rerun-accept-4/accept.driver 末行；第五遍那份里开场判据那一段第一次 rc=1，rerun-5b-driver.out 是重跑的记录） |
| k081-diag/ | 第四遍第 5 步不过的诊断材料（脚本是 patches/mk-k081-diag.py）：coordination-works-and-waits.txt（第 3 遍、第 4 遍协调库里的委派和等待）、chief-session-window.txt、worker-session-window.txt（出问题那几分钟里两个会话的事件）、refusal-code.txt（DS-Bot 0.4.7 里拒掉 New part 的那几行） |
| tdd/（第四批） | red-7-recheck-first-version.txt、green-8-recheck-four-files.txt、red-9-work-status-first-version.txt、green-10-k081-five-files.txt |
| mutations/（只读复核之后，第四遍和第五遍） | on-b9abbf4e-mut-r38b.txt、on-c246752e-mut-r38b.txt（四批，共 87 项），on-b9abbf4e-mut-a3.txt、on-c246752e-mut-a3.txt（各 4 项），on-b9abbf4e-mut-r38c.txt、on-c246752e-mut-r38c.txt（复核指出的 9 处，各 9 项），on-b9abbf4e-pytest.txt、on-c246752e-pytest.txt、on-b9abbf4e-model-check.txt、on-c246752e-model-check.txt |
| tdd/（第二批） | red-3-rework-first-version.txt、green-5-rework-three-files.txt、red-4-a3-first-version.txt、green-6-a3-three-files.txt |
| rerun-soak/ | readings.txt（readings38.py 的复算）、driver.out（rerun-b.sh 的总驱动）、soak.driver、soak-driver.out、soak.out、soak-out/（soak.json 和各单元的结果文件） |
| rerun-accept/ | accept.driver、summary.txt、run.out、driver.out、out/（清单每一步的输出，14 个）、shots/（13 张）、clean-install-walk/（走查每一步的输出，00-clone.txt 起；3 张截图）、demo/（演示每一步的输出、run-1 的文本和 4 张截图、3 张） |
| patches/ | 这一轮的脚本：mutate-r38.py、mut-b.sh、soak-b.sh、rerun-b.sh、accept-run.sh、readings38.py、dbg-reap.py、fix-tests-a 到 fix-tests-e.py、mk26.py、mk26facts.py、mk26readme.py（本页的生成稿）、docs-r38.py（文档补丁）、scan-staged.py（提交前扫暂存行里的凭证模式）；提交说明 msg-a.txt、msg-c.txt、sha-a.txt、sha-b.txt；pr-body.md、review-prompt.md、recheck-prompt.md（有了才收） |
| patches/（第二批） | mutate-r38b.py（四批变异）、mutate-a3.py（开场判据的变异 4 项）、a3-diag.py（对着会话文件逐条看 A3 的诊断）、rerun-2.sh、rerun-3.sh（第二、第三遍的总驱动）、mk26b.py（入库，多查一条：被测检出的路径不许进输出）、mk26facts-b.py（取数）、docs-r38b.py（本页的返修补丁）、docs-r38c.py（其它文档的返修补丁）；提交说明 msg-e、msg-f、msg-g、msg-h、msg-i、msg-j.txt；sha-e、sha-f、sha-h、sha-i、sha-j.txt；recheck-prompt.md（复核的任务书，后来换成实际发出去的那一份） |
| patches/（第四批） | rerun-4.sh、rerun-5.sh（总驱动）、mutate-r38c.py（复核指出的 9 处的变异）、mutate-r38b.py 和 mutate-a3.py（现在的版本：后者的抬头从 git 读提交号）、mk26c.py（入库）、mk26facts-c.py（取数）、docs-r38d.py（这一页和其它文档的补丁）、recheck-prompt-final.md（实际发出的任务书）；提交说明 msg-l、msg-n.txt，sha-l、sha-n.txt |
| patches/（K-081） | fix-k081.py、fix-k081b.py（改判据和探针的补丁）、add-work-status-tests.py（先写的那 7 条测试）、mk-k081-diag.py（诊断材料）、acc-442.py（ACCEPTANCE 的 pytest 行） |
| mutations/（第六批）、rerun-6-driver.out、rerun-6b-driver.out、rerun-accept-6/ | 第六遍：清单和前几批变异在 `d5ed77e4` 上（87 项、开场判据、9 处、33 项、重做 2 项，和钉住之前那一遍 18 项的记录），第二轮的 18 + 3 项、E01–E06、全量和 model_check 在 `e95721d1` 上；两段驱动的输出；清单的汇总和各步输出与截图 |
| reviews/（第二次复核） | recheck-2.md（结论）、recheck2-prompt.md（实际发出的任务书）、recheck-2-mut2.py 和 recheck-2-mut2b.py（它的 21 项）、recheck-2-out/（它在 `6e5d3d69` 上的输出） |
| k081-diag/02b-settle-continue.txt | 第二次复核指出的两条入库证据的引文和读法 |
| step07-rerun/ | 第六遍清单第 7 步不过之后，在同一个试验 home 上单独重跑这一步的输出：before-fix-*.txt（改之前的脚本，3 遍都不过）、after-fix-*.txt（K-082 之后，3 遍都过）；驱动 step07-run.sh |
| k082-diag/、patches/r3-debug.sh | 诊断：设置窗刚打开时可见的标题和左栏各钮、按文字点「Team」之后开了哪一页（诊断脚本的输出和脚本） |
| mutations/（第七遍）、rerun-7-driver.out、rerun-accept-7/ | 第七遍在 `a92f74d1` 上：全量和 model_check 的输出、驱动的输出、清单的汇总和各步输出与截图 |
| patches/（第七遍） | rerun-7.sh、fix-k082.py、step07-run.sh、acc-450.py 等 |
| reviews/（第三次复核） | recheck-3.md（结论）、recheck3-prompt.md（实际发出的任务书）、recheck-3-mut2.py、recheck-3-mut3.py、recheck-3-mut3b.py（它的 18 + 15 + 4 项）、recheck-3-out/（它在 e7ef6275 上的输出） |
| mutations/（第三次复核之后、第八遍） | on-a592d613-mut3.txt、-mut3b.txt、-mut3-redo.txt（作者的 goto_team 变异重跑）；on-e7ef6275-pytest.txt、-model-check.txt（PR 头上的全量）；on-a592d613-pytest.txt、-model-check.txt（第八遍的全量）、on-a592d613-pytest-2.txt、-model-check-2.txt（第九遍的全量） |
| rerun-8-driver.out、rerun-accept-8/、rerun-9-driver.out、rerun-accept-9/ | 第八遍在 `a592d613` 上（清单第 2 步不过，02b 到 07 没跑）和第九遍（同一个提交，整套重来）：驱动的输出、清单的汇总和各步输出与截图 |
| patches/（第三次复核之后） | rerun-8.sh、rerun-9.sh、fix-k082b.py、mutate-r38f.py、mut3-on-T.py、mut3b-on-T.py、acc-455.py 等 |
| reviews/（第四次复核） | recheck-4.md（结论）、recheck4-prompt.md（实际发出的任务书）、recheck-4-mut4.py（它新做的 10 项）、recheck-4-out/（它在 b33d3703 上的基线和那 10 项的输出；它在这一遍重跑 mut3b 的那一份） |
| tdd/（第四次复核之后） | red-16a-gfm-pipe-test-first.txt（新测试对着旧的数格规矩）、red-16b-gfm-width-against-docs.txt（新规矩对着当时的文档：正好是复核者指出的两行）、green-16-gfm-table-guard.txt、guard-after-s2.txt |
| patches/（第四次复核之后） | docs-r38j.py（这一节的文档补正）、gfm-probe.py（数格的探针）、mk26f.py、recheck4-prompt.md、mkprbody5.py；第五次复核之后：docs-r38k.py、mk26g.py、scope-mut.py、mkprbody6.py；合并之后（日志 PR）：docs-r38m.py、mk26h.py、recheck6-prompt.md；第七次到第十一次复核之后（日志提交）：docs-r38n.py、docs-r38o.py、改 docs-r38n.py 的补丁（patch-docs-n*.py、patch-n*.py）、早先改 docs-r38o.py 的补丁（patch-p11 到 p13.py；它最后一次是整份重写后入库的，那一次的补丁没有入库）、patch-mk26h2.py、msg-log.txt 到 msg-log7.txt 等；第十二次复核之后（第 39 轮第一笔）：这一页的「没做的」和这一行由 m28 的 patches/docs-r39a.py 换 |
| reviews/（第五次复核） | recheck-5.md（结论）、recheck5-prompt.md（实际发出的任务书）、recheck-5-mut5.py、recheck-5-mut5b.py、recheck-5-mut5c.py（它试的改法）、recheck-5-out/（它的输出，另收它拿 GitHub 的渲染接口试转义写法的那两个文件） |
| tdd/（第五次复核之后） | red-17a-scope-not-pinned.txt（把范围缩回 docs/product 时新加的那条变红）、green-17-scope-pinned.txt、guard-after-s3.txt |
| reviews/（第六次复核） | recheck-6.md（结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录） |
| patches/（第二次复核之后） | rerun-6.sh、rerun-6b.sh、mutate-r38e.py、add-tests-r38f.py、fix-r38f.py、fix-pin-r38g.py、acc-447.py、docs-r38h.py、docs-r38i.py、mk26d.py、mk26facts-d.py、mkprbody3.py、recheck3-prompt.md、msg-q.txt、msg-q2.txt 等 |
| reviews/ | 第一位只读审查者的进度笔记（没有结论段）、它的两批变异的脚本和输出、作者 27 项的复跑、它的探针、README.md（作者的说明）；复核的记录：recheck-1.md（结论）、recheck-1-mut-mine.py 和它的三份输出（recheck-1-mut-mine.txt 是它在 `19465ef4` 上跑自己的 33 项，recheck-1-mut-mine-on-c246752e.txt 是作者在 `c246752e` 上原样重跑的，recheck-1-mut-mine-redo-on-c246752e.txt 是跳过的两项照原意重做的，recheck-1-mut-r38b-mine.txt 是它重跑作者 87 项的）、recheck-1-probes/（它的探针输出 8 个） |

共 897 个文件，另有本页和 SHA256SUMS（898 行）（这一页定稿时现算的；复核第 5 条：以前是在最后几个脚本入库之前写的）。.log 文件被 .gitignore 挡着没收（demo.log、walk.log 等），内容都在各自的输出里。

## 复现

```sh
# 变异（26 项 + 对照 M00）：第一个参数是干净检出，第二个是输出文件
python3 patches/mutate-r38.py /path/to/clean-checkout /tmp/mut-out.txt
# 20 单元：<检出> <试验目录> <输出目录>
bash patches/soak-b.sh /path/to/clean-checkout /tmp/soak-trial /tmp/soak-out
# 清单：<检出> <输出目录>（默认把被测的检出传给第 11、12 步；ACCEPT_CLONE_URL 可改成别的地址）
bash patches/accept-run.sh /path/to/clean-checkout /tmp/accept-out
# 返修之后（第二批）：变异四批（新批有存活或跳过就退出 1）；总驱动（变异、全量、清单、20 单元依次跑）
python3 patches/mutate-r38b.py /path/to/clean-checkout /tmp/mut-out-b.txt
python3 patches/mutate-a3.py /path/to/clean-checkout
bash patches/rerun-3.sh /path/to/clean-checkout
# 只读复核之后（第四批）：复核指出的 9 处的变异（有存活或跳过就退出 1，输出打在屏幕上）；总驱动（变异三批、全量、清单）
python3 patches/mutate-r38c.py /path/to/clean-checkout
bash patches/rerun-4.sh /path/to/clean-checkout     # 第四遍，提交 b9abbf4e
bash patches/rerun-5.sh /path/to/clean-checkout     # 第五遍，提交 c246752e
# 第二次复核之后（第六批）：作者对 K-081 那三处改动的变异（有存活就退出 1）；总驱动（以前各批变异原样重跑、这一批、全量、清单）
python3 patches/mutate-r38e.py /path/to/clean-checkout
bash patches/rerun-6.sh /path/to/clean-checkout
# 第六遍的第二段（只改了一行测试之后的提交）：第二轮的 18 + 3 项、E01–E06、全量
bash patches/rerun-6b.sh /path/to/clean-checkout
# 第七遍（K-082 修了之后，在最终提交上）：全量、清单
bash patches/rerun-7.sh /path/to/clean-checkout
# 第三次复核第 6 条之后：复核者的 goto_team 变异里锚点对不上的三项照原意重做；第八遍（最终提交 a592d613）：全量、清单
python3 patches/mutate-r38f.py /path/to/clean-checkout
bash patches/rerun-8.sh /path/to/clean-checkout
# 第九遍：第八遍的清单第 2 步不过（K-019 那一类偶发）之后，同一个提交整套重来
bash patches/rerun-9.sh /path/to/clean-checkout
# K-081 的诊断材料（读第 4 遍那套试验目录里的协调库和会话文件）
python3 patches/mk-k081-diag.py
```
