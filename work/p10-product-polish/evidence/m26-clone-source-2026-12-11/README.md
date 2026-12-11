# m26 · 第 38 轮：合并前的验收清单测得到被测的提交了（K-075）；20 单元判据只数自己起的引擎（K-078）（2026-12-11 07:23–09:18，分支 `p10-r38-clone-source`，PR #70；@@TITLE_REVIEW@@）

**一句话结论**：K-075、K-078 都改了，只动验收脚本和它们的测试，产品代码、安装器和教程没动。合并前跑的入库验收清单 14 步全部和期望一致（作者跑的，被测 `d22d100f`），这一遍第 11、12 步克隆到的就是 `d22d100f`——K-075 说的那一处（合并前跑的清单，第 11、12 步测的是公开仓库当时的主干，不是被测提交）修好了。20 单元判据也过了（20/20，621.4 秒），收引擎那一行现在写的是「只数这个试验 home 的引擎」的两个数。@@ONE_REVIEW@@

## 怎么做的

| 项 | 内容 |
|---|---|
| 被测 | 分支 `p10-r38-clone-source`（基于 main `08b0d635`）上的两个提交，见下一节 |
| 检出 | 变异、全量、20 单元和清单都在同一个干净检出 /tmp/bot-wt/r38m（`d22d100f`，每一段起跑之前 `git status --porcelain` 为空）上，一件跑完再起下一件 |
| 驱动 | 变异和全量：`patches/mut-b.sh`；20 单元：`patches/soak-b.sh`；清单：`patches/accept-run.sh`（在 m23、m24、m25 归档的那一份上加了 `ACCEPT_CLONE_URL` 透传，和「输出目录里已有记录就拒绝」）。key 只进环境变量，不打印、不落盘 |
| 时间 | 07:23 开工；变异 08:06:53–08:11:23；全量 08:11–08:15；20 单元 08:15:32–08:27:50；清单 08:27:50–08:48:18 |
| 平台 | Linux，DS-Bot 0.4.7（AppImage），无界面（Xvfb） |

## 改了什么

| 提交 | 时间 | 内容 |
|---|---|---|
| `3daccf77` | 08:04:58 | 五份脚本和三份测试；ACCEPTANCE 的 pytest 行 393 → 404；三个脚本被改了的证据目录重生成 SHA256SUMS |
| `d22d100f` | 08:05:43 | 测试里故意写的假令牌换了个扫凭证的模式不会命中的写法；清单多一条 scp 写法的测试 |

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

**两个取舍，为什么这样定**：

- 清单的默认值取「被测的检出」，不取公开地址。以前默认公开地址，合并前跑的清单第 11、12 步悄悄测了旧主干（就是 K-075）；要测公开仓库，设 `ACCEPT_CLONE_URL` 就行。默认取本地的最坏情况只是克隆方式不同、代码相同。
- 收引擎之前先数一次。只看「收完是 0」分不清「真收干净了」和「筛选坏了、从来没数到过」；收之前数到不少于 1 个、收之后是 0，两个数一起才是干净。

## 先红后绿

| 哪一遍 | 文件（tdd/ 下） | 结果 |
|---|---|---|
| K-075 的第一版测试（那时 7 条）对着没改的脚本 | red-1-first-version-of-the-tests.txt | 7 failed in 0.09s；明细在 red-1b-first-version-detail.txt |
| K-078 的测试（库带 home、收引擎那一段）对着没改的脚本 | red-2.txt | 3 failed, 7 passed, 4 subtests passed in 7.07s |
| 实现之后跑全量：测试自己还有错（见幻觉日志这一轮的行） | green-1-seven-tests-failed.txt | 7 failed, 133 passed, 4 subtests passed in 185.68s |
| 改测试之后，三个文件 | green-2.txt | 17 passed, 4 subtests passed in 9.11s |
| 又跑全量，还剩 1 条 | green-3.txt | 1 failed, 181 passed, 4 subtests passed in 193.76s |
| 最后那版测试，三个文件 | green-4.txt | 11 passed, 4 subtests passed in 8.72s |
| 三个文档守卫 | guards-after-implementation.txt | 32 passed in 2.03s |
| 最后那版测试对着「五份脚本还原成 `08b0d635`」（变异 M00） | ../mutations/on-d22d100f-mut-r38.txt | 12 failed, 7 passed, 4 subtests passed in 7.78s |

说明：red-1b-first-version-detail.txt 里有 4 处 `ghp_NOTAREALSECRET0123456789@example.invalid`，是测试第一版里故意写的假令牌（域名是 .invalid；提交 B 换成了扫凭证的模式不会命中的写法，见幻觉日志 H-194），不是凭证。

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

## 全量

`d22d100f` 的干净检出上：404 passed, 4 subtests passed in 213.96s；pass=15 fail=0（mutations/on-d22d100f-pytest.txt、on-d22d100f-model-check.txt）。比上一轮多 11 条：`clone_source_test.py` 8 条（新文件）、`engine_pids_test.py` 多 1 条、`verdict_rerun_findings_test.py` 多 2 条。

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

## 截图

24 张，都在 rerun-accept/ 下：清单的 shots/ 13 张（crash 4、fi 3、foot 3、idle 3），干净安装走查的 3 张，演示的 8 张。作者打开看过 3 张：

- rerun-accept/clean-install-walk/shots/03-chief-opening.png：新人的 DS Bot 窗口，侧栏「SuperAgent 记账」和 Chief（Chief of Staff），8:45 AM 的开场白，输入框 Message Chief；
- rerun-accept/demo/run-1/main-path/shots/04-result.png：群「You, Chief, Recorder-A」，Chief 派给 Recorder-A，Recorder-A 建了 classroom-A.txt（1 file changed +1），Chief 回「完成：classroom-A.txt 已创建…」；
- rerun-accept/shots/foot/02-plugins.png：Plugins 页，5 installed，Installed plugins 下 SuperAgent 一行、开关开着。

## 只读审查（合并前）

@@REVIEW@@

## 没做的

- 重跑都是作者做的，不是审查者做的。
- 第 11、12 步这一遍克隆的是本地检出；合并后从公开仓库克隆的那一遍另存一页。
- `scripts/demo/demo-run.sh` 没改，它的输出会原样写 clone 的地址；带用户名或令牌的地址如果直接交给演示脚本，会写进它的输出（清单的汇总不写，演示脚本自己那一行照写）。
- 「收之前数不到就出注意」那一支只有假启动器的测试守着，20 单元里没见过它真的出现。
- 清单里别的全机器口径的读数没动（accept.sh 的 count()、演示脚本里几处 engines=）：它们是「这台机器上没有别的 DS-Bot」的前提，不是 K-078 说的那一行。
- 这 27 项是作者自己写的；审查者另做的变异记在 reviews/。
- 合并后的回测另存一页（m27）。
- 等用户定的六件不变（K-057；K-058、K-059、K-060 是否并进 K-054；bot-reap 白名单；CLAUDE.md；~/.bash_history；要不要换 key）。

## 文件

| 目录或文件 | 内容 |
|---|---|
| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |
| tdd/ | 先红后绿的 8 个输出（见上面那张表） |
| mutations/ | on-d22d100f-mut-r38.txt（27 项加 M00）、driver.out、on-d22d100f-pytest.txt、on-d22d100f-model-check.txt |
| rerun-soak/ | readings.txt（readings38.py 的复算）、driver.out（rerun-b.sh 的总驱动）、soak.driver、soak-driver.out、soak.out、soak-out/（soak.json 和各单元的结果文件） |
| rerun-accept/ | accept.driver、summary.txt、run.out、driver.out、out/（清单每一步的输出，14 个）、shots/（13 张）、clean-install-walk/（走查每一步的输出，00-clone.txt 起；3 张截图）、demo/（演示每一步的输出、run-1 的文本和 4 张截图、3 张） |
| patches/ | 这一轮的脚本：mutate-r38.py、mut-b.sh、soak-b.sh、rerun-b.sh、accept-run.sh、readings38.py、dbg-reap.py、fix-tests-a 到 fix-tests-e.py、mk26.py、mk26facts.py、mk26readme.py（本页的生成稿）、docs-r38.py（文档补丁）、scan-staged.py（提交前扫暂存行里的凭证模式）；提交说明 msg-a.txt、msg-c.txt、sha-a.txt、sha-b.txt；pr-body.md、review-prompt.md、recheck-prompt.md（有了才收） |
| reviews/ | 只读审查者的记录（有了才收） |

共 112 个文件，另有本页和 SHA256SUMS（113 行）。.log 文件被 .gitignore 挡着没收（demo.log、walk.log 等），内容都在各自的输出里。

## 复现

```sh
# 变异（26 项 + 对照 M00）：第一个参数是干净检出，第二个是输出文件
python3 patches/mutate-r38.py /path/to/clean-checkout /tmp/mut-out.txt
# 20 单元：<检出> <试验目录> <输出目录>
bash patches/soak-b.sh /path/to/clean-checkout /tmp/soak-trial /tmp/soak-out
# 清单：<检出> <输出目录>（默认把被测的检出传给第 11、12 步；ACCEPT_CLONE_URL 可改成别的地址）
bash patches/accept-run.sh /path/to/clean-checkout /tmp/accept-out
```
