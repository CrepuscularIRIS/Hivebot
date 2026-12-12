# m27 · PR #70 合并后的回测（2026-12-11 20:30:48–20:54:13，main `5b536066`）

**一句话结论**：入库的验收清单 14 步里 14 步和期望一致。产品没有变（这个 PR 没有动产品代码、安装器和新人照着走的 README：`git diff --stat 08b0d635..5b536066 -- app/ scripts/dsbot-provision README.md` 为空）。这一遍第 11、12 步按新人走的路从公开仓库克隆（设了 `ACCEPT_CLONE_URL`），克隆到的就是合并提交 `5b536066`；clone 用了 82.59 秒和 73.79 秒——这才是新人从 GitHub 克隆的用时（合并前那一遍克隆的是本机的检出，1.7 到 1.9 秒，见 m26）。

## 怎么做的

| 项 | 内容 |
|---|---|
| 被测 | main 的合并提交 `5b536066`（08b0d635 之后 24 个提交，含合并提交；PR 一共 23 个提交加 1 个合并提交；产品代码、安装器、教程没动） |
| 检出 | /tmp/bot-wt/r38m2（游离，`5b536066`，跑之前 `git status --porcelain` 为空） |
| 驱动 | `patches/accept-run.sh`（在 m26 归档的那一份上没有再改）：key 只进环境变量；先记 Xvfb 数和负载，再跑 `m15-wait-window-2026-12-09/scripts/accept.sh`；第 11、12 步的 clone 地址设成 `https://github.com/CrepuscularIRIS/Hivebot` |
| 时间 | 20:30:48–20:54:13；起跑时负载 12.03, 10.95, 10.65，结束时 9.39, 10.63, 10.93；起跑时 Xvfb 0 个、结束时 0 个 |
| 顺序 | 先在主工作区跑全量 pytest 和 `model_check_test.sh`，跑完再起清单（两件事不同时跑；`patches/post-merge.sh`） |

## 结果

汇总头：`repo: 5b536066`、dirty 0 个文件；`第 11、12 步 clone 自：https://github.com/CrepuscularIRIS/Hivebot（没设 ACCEPT_CLONE_URL 时，结尾会核对这两步克隆到的提交）`。和期望一致的步骤 14，不一致 0；结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0。

| 步 | 结果 | 用时 |
|---|---|---|
| 01 pytest | 457 passed, 7 subtests passed in 217.66s | 218 秒 |
| 02 fresh-boot | PASS | 158 秒 |
| 02b 安顿 | 一致 | 12 秒 |
| 03 启动时序 | 第一个 page 0.27 秒；团队窗口页 3.08 秒（相差 2.81 秒） | 12 秒 |
| 04 退出码 4 | rc=4（期望 4） | 64 秒 |
| 04b 安顿 | 一致 | 30 秒 |
| 05 崩溃恢复 | PASS（点 Try again 后 54 秒结果文件落盘） | 139 秒 |
| 06 空闲观感 | PASS | 95 秒 |
| 07 界面三处核对 | PASS（输出里「注意」0 行；R1、R2、R3 各 1 行 OK） | 44 秒 |
| 08 fresh-boot（故障注入用的 home） | PASS | 95 秒 |
| 09 provision（故障注入用的 home） | 一致 | 0 秒 |
| 10 故障注入 | PASS（11 项通过） | 104 秒 |
| 11 干净安装实走 | PASS（clone 82.59 秒、安装 34.85 秒、出开场 6.047 秒、合计 170.1 秒；从公开仓库克隆，克隆到的提交就是合并提交） | 175 秒 |
| 12 演示 | PASS × 1（这一遍合计 172.6 秒；clone 73.79 秒；克隆到的提交就是合并提交；从开始到结束 251.5 秒） | 255 秒 |

### 第 11、12 步的输出里带「clone」和「repo」的行（原样）；设了 `ACCEPT_CLONE_URL`，清单自己不核对克隆到的提交，所以看 RESULT 行里的 repo 是不是 `5b53606`（RESULT 行里写的是 7 位短号，和合并提交是同一个）

> S0.1 准备：git clone（Ubuntu 24.04.5 LTS；clone 来源：https://github.com/CrepuscularIRIS/Hivebot）
>   OK   W1a git clone 成功（82.59 秒）
> TIMES clone=82.59 秒  provision=34.85 秒  出开场=6.047 秒  从 clone 到 SuperAgent 就绪合计=170.1 秒（不含下载 AppImage；含测试员看界面的几秒）
> RESULT: PASS on DS-Bot 0.4.7（repo 5b53606；Ubuntu 24.04.5 LTS；运行目录 /tmp/bot-r38-postmerge/ac1-run；clone 来源：https://github.com/CrepuscularIRIS/Hivebot）
> D1 取仓库：git clone（https://github.com/CrepuscularIRIS/Hivebot；各遍共用）
> TIMES clone=73.79 秒；各遍合计（秒）：第1 遍=172.6；从开始到结束 251.5 秒（不含下载 AppImage）
> RESULT: PASS on DS-Bot 0.4.7 × 1（repo 5b53606；Ubuntu 24.04.5 LTS；运行目录 /tmp/bot-r38-postmerge/demo-run）
> 第 11、12 步 clone 自：https://github.com/CrepuscularIRIS/Hivebot（没设 ACCEPT_CLONE_URL 时，结尾会核对这两步克隆到的提交）

## 主工作区

- 主工作区 main 5b536066（带着另一个会话没提交的改动：CLAUDE.md、work/LOG.md、PLAN.md）；2026-12-11 20:27:08；负载 10.76 10.56 10.49
- 全量：457 passed, 7 subtests passed in 216.62s (0:03:36)（`pytest rc=0`）。
- pass=15 fail=0（`model_check rc=0`）。

## 截图

24 张，都在 run/ 下：清单的 shots/ 13 张，干净安装走查的 3 张，演示的 8 张。

- `clean-install-walk/shots/03-chief-opening.png`：从公开仓库克隆之后装好的 DS Bot 窗口，侧栏「SuperAgent 记账」、Chief〔Chief of Staff〕，8:49 PM 英语开场「Hi! I'm Chief, your team's Chief of Staff — I'll run the crew: creating specialists, handing out work, and reporting back. / Anything that needs a decision comes to me first, so you only have to make the call. / What should the team help with first?」——没有人格字样。
- `demo/run-1/main-path/shots/04-result.png`：群「You, Chief, Recorder-A」：人请 Chief 派 Recorder-A 建 classroom-A.txt（只写一行 HIVEBOT-A-OK），Chief 8:53 PM「收到，我把任务派给 Recorder-A。」并派出，Recorder-A「我来创建 classroom-A.txt 并写入 HIVEBOT-A-OK，然后在群里回复文件名。」「文件已创建。先确认内容无误，然后在群里回复文件名。」（1 file changed +1 classroom-A.txt），Chief「任务完成 ✅ classroom-A.txt 已在团队工作区创建，内容仅一行 HIVEBOT-A-OK（13 字节，含行尾换行）。我已亲自读回校验无误，Recorder-A 也在群里回复了文件名。」
- `shots/foot/02-plugins.png`：Plugins 页 5 installed，Installed plugins 里 SuperAgent（Hivebot's record-keeping plugin for your Bot tea…）开关开着。

## 只读审查

### 合并前的最后一次（第六次复核）

**第六次复核（同一位审查者，在 `dc7f6906` 上，只看第五次之后那一个提交和 PR 正文，20:21–20:26；结论在 reviews/recheck-6.md）：通过；必改 0 条，不阻塞 1 条，可以合并。** 第五次的 4 条都改到位：ACCEPTANCE 的 pytest 行写明 457 是收集到的条数（它实跑文档守卫 13 passed）；幻觉日志第 277 行是一个反斜杠；范围测试对着「缩回 docs/product」的改法变红，和作者的 red-17a 一致；PR 正文的提交表顺序、「数」的标题、第八遍和第九遍的起止都对。它顺手核过的：证据页和 LOG 里第五次那几段、H-209 和 H-210（幻觉日志 210 行，分类 29 + 27 + 74 + 73 + 7）、RELEASE-NOTES、KNOWN-ISSUES 第四节；`62818493..dc7f6906` 新增 655 行没有凭证、占位、坏表。它没核的：全量、清单、20 单元没有跑（全量就是这一页「主工作区」那一段，清单就是这一页的主体，都是作者跑的）。

不阻塞的 1 条：新加的范围测试只钉住「两个路径在名单里」，没钉住「它们真的被查」——让真正查表的那条测试跳过 docs/product 以外的文档（它的 B1），或让 problems() 对这两个文件不读表（B3），13 条照样全过。记成 K-084（`docs/product/KNOWN-ISSUES.md`），没有再改：两种活法都要有人专门去改查表的那一段才会发生，合并前不再动。以后要钉得更死：在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来，再把逐文档的断言改成一个个文档比。

### 合并后（审这个日志提交）

**第七次复核（同一位审查者，在 af556adb 上，审这个日志提交，21:01–21:09；结论在 reviews/recheck-7.md）：通过；必改 0 条，不阻塞 2 条，可以合并。** 它逐个到入库的输出里核过这一页的数（14 步一致、repo、两步的 clone 用时和 RESULT 行里的短号、主工作区的全量和 model_check、驱动的起止和 Xvfb 0→0）；「产品没有变」（那个 git diff --stat 为空）和 24 个提交；三张截图它自己也打开看了，和说明逐句对得上，另看的 `02-first-screen-with-key.png` 画面上没有 key；m26 里第六次复核那两段和它写的一致，入库的 recheck-6.md 与它的文件逐字节相同；LOG 四段、PLAN 三处、KNOWN-ISSUES 83 行、幻觉日志 212 行和分类计数；H-212 说的三处错对着 5b536066 的版本逐处看过，都真的在、都改了；两个证据目录的 SHA256SUMS 列全、哈希全对；5b536066..af556adb 新增 2523 行没有凭证和带密码的地址。不阻塞的 2 条：(1) PR #71 正文写「证据页 m27（70 个原始文件，作者看过 3 张截图）」，70 是 mk27.py 入库时计划里的数（那时还没有 reviews/ 和多出来的 patches/），和最后的目录对不上——PR 正文改正；(2) 这一页「## 截图」那一段，计数句和第一条说明挤在同一行（生成脚本拼接时少了一个换行）——改了。它没核的：全量、清单、20 单元（只看了入库的输出）；24 张截图只看了 4 张；patches/ 里的生成脚本没有逐个读；K-079 仍然没有实测（这一遍用的是不带令牌的公开地址）。

**第八次复核（新派的 review-r38c，在 1fc01747 上；上一位审查者第八次审到一半会话结束了、没有写结论；结论在 reviews/recheck-8.md）：不通过；必改 1 条，不阻塞 3 条。** 必改的那条：1fc01747 的提交说明里写了改六处文档，实际只写出了这一页的 README——docs-r38n.py 被 patch-docs-n3.py 改 if/else 那几行时缩进掉了 4 格，非重算的那一支在 m27 之后被截断，脚本只写了 1 个文件、打印的也是「已写 1 个文件」。它预检过：缩进改回来再跑是「已写 7 个文件」，六处的文字可以用（H-213 是 8 格、分类 29 + 27 + 75 + 75 + 7 = 213）。不阻塞的 3 条：m26 的文件表没提这一批入库的脚本；ACCEPTANCE 那一句「作者做的」说了两遍、H-213 里「整个 93 个」是旧数；这次的漏和 H-213 是同一类。三条都在后续提交里改（第八次复核那时 m26 那一句还没落地，见下面第九次复核）。它核过没问题的：PR 正文的文件数和检出实数一致；「## 截图」计数句、空行、三条说明各在一行（用改过的生成脚本重跑，产物和入库的逐字节相同）；第七次复核那一段抽 10 处都对；入库的 recheck-7.md 和审查者的文件逐字节相同；新增 289 行没有凭证；坏表没有；两个证据目录的 SHA256SUMS 列全（sha256sum -c rc=0）；文档守卫 34 passed。它没核的：那六处是不是还留在主工作区没提交（任务书不让它碰主工作区；作者核过：不在）。另记两处旧问题，不在那次改动范围：m26 的 README 第 29 行一个空行把「改了什么」的表截成两段；这一页文件表里 run/ 那一行逐项加起来原来少了 2 个（shots/ 下的两个文本输出，第九次复核指出，已在文件表里补上）。

**第九次复核（review-r38c，在 d70740c8 上，21:48–21:58；结论在 reviews/recheck-9.md）：不通过；必改 3 条，不阻塞 5 条。** 必改：(1) 上一个提交说的六处只落了五处——m26 的 README「没做的」那一句还是旧的（文档脚本末尾又从磁盘重读，把改过的那一份盖掉了），f3769235 的提交说明（标题是「补上 1fc01747 漏写的六处文档」）和 H-213 第 7 格（写的是「六处都写了」）却都算写上了（第九次复核点名的是 H-213 第 7 格、work/LOG.md、这一页和那份提交说明；第十次复核核过：字面是「六处都写了」的只有 H-213 第 7 格）；(2) 这一页里第八次复核那一段放错了小节（在「没做的」下面），括号里对文件数的解释也不对（run/ 从 af556adb 起一直是 65 个；文件表那一行少的 2 个是 shots/ 下的文本输出）；(3) PR 正文还是 212 条、没写后面三个提交。不阻塞 5 条：ACCEPTANCE 那句「作者做的」还是两遍；work/LOG.md 那一段段尾多一个加粗记号；这一页的 reviews 行没列 recheck-8.md、m26 文件表里的补丁名不是实际文件名；文档脚本还有两条睡着的路，「+0 行」也证明不了内容没变；d70740c8 的提交说明把 f3769235 做的事写成了自己做的。它核过没问题的：H-213 是 8 格、分类 29 + 27 + 75 + 75 + 7 = 213、主表 213 行；文档脚本干跑两遍 +0 行、带 --write 跑两遍内容不变；这一页的生成脚本重跑加文档脚本，产物和入库的逐字节相同；af556adb..d70740c8 新增 930 行没有凭证；SHA256SUMS 列全；文档守卫 34 passed。它没核的：全量、清单、20 单元、截图；m26 那六处是不是还留在主工作区没提交（作者核过：不在）。

**第十次复核（新派的 review-r38d，在 69bdfc30 上，22:17–22:45；只看第九次那 8 条的处置；结论在 reviews/recheck-10.md）：不通过；必改 2 条，不阻塞 5 条。** 必改：(1) 第九次的不阻塞 2 没有落地——work/LOG.md 第八次复核那一段段尾还多一个加粗记号：文档脚本里那一对锚点的旧文本抄错了一个标点（把句号写进了括号），找不到旧锚点时的兜底判断（「新文本已经在」）恰好被真文本开头的一截满足，函数原样返回；ACCEPTANCE、KNOWN-ISSUES、work/LOG.md、PR 正文和 69bdfc30 的提交说明五处却写着已去掉；(2) H-213 第 7 格和 H-214 第 3、7 格三处说法不实：被脚本丢掉的改动是 m26 的 README「没做的」那一句，不是文件表那一行（文件表那一行 f3769235 就落了）；「末尾改成从这一遍的结果里取」没有做过（入库的 docs-r38n.py 从 d70740c8 起一个字节没动）。不阻塞 5 条：m26 文件表里的补丁名只对了一半（patch-o*.py 不在 m26 里，新加的 patch-p11 到 p13.py 没有名字）；work/LOG.md 第八次那一段的「三条都改了」没跟着这一页改；「三份文档里写着六处都写了」说多了（字面这样写的只有提交说明和 H-213 第 7 格）；三个入库的补丁脚本和落地的文字对不上；两个计数脚本数的是磁盘上的文件、不是 git 跟踪的。它核过没问题的：第九次的必改 1 到 3 都落地（m26 的 README「没做的」那一句是实情；第八次那一段在「合并后」小节；run/ 实数 65、文件表那一行把 shots/ 下的 2 个文本数了进去；PR 正文五个提交、共 214 条）；ACCEPTANCE 只说一遍；reviews 行列全；docs-r38o.py 幂等——在独立副本上干跑七个文件「内容没变」，从 d70740c8 状态带 --write 从头跑，产物和入库的 69bdfc30 逐字节相同；H-214 是 8 格、分类加起来 214、主表 214 行；两个证据目录的 SHA256SUMS 列全（sha256sum -c rc=0）；5b536066..69bdfc30 新增 3717 行没有凭证（ghp_、token= 各几处都是结论原文里列扫描模式名的句子）；文档守卫 34 passed；提到第七、八、九次复核的 17 行逐句对过。它没核的：全量、清单、20 单元、截图；主工作区；PR 的评论和评审记录。

**第十一次复核（review-r38e，在 53a39d86 上，23:12–23:33；只看第十次那 7 条的处置；结论在 reviews/recheck-11.md）：不通过；必改 1 条，不阻塞 2 条。** 第十次的 7 条都落地了；工具说法里从 d70740c8 状态带 --strict-first 起跑、从 69bdfc30 状态直接跑两头逐字节相同、H-215 是 8 格且分类加起来 215 这三项，实测和作者说的一样。必改：「那一对错锚点现在起不来」说过了——拦住它的是 --strict-first，不是起跑前那道检查（那一对的新文本是真文本开头的一截、恰好 1 次，那一道放行、记「已有」；不带 --strict-first 它跑得完，段尾的记号原样留着）；同一句里还有两处说过头（「每一处改动起跑前先对一遍」——分类行的条数、这一页的三处插入、文件数那一行没有对旧提交；脚本说明里「第七、八次的文字原样取」——第八次那段取来后换了两句）。不阻塞 2 条：KNOWN-ISSUES 里「换了一位审查者又审了三次」不准（第八、九次是同一位，第十次换了一位）；三处引号里的话不是原文（提交说明的标题是「补上 1fc01747 漏写的六处文档」，没有字面的「六处都写了」；第九次复核的原话是一串文件和行号；PR 正文更正里引的 69bdfc30 提交说明有两处不是原文）。它核过没问题的：第十次的 7 条都在 53a39d86 上；H-215 是 8 格、分类加起来 215、主表 215 行、编号连续；两个证据目录的 SHA256SUMS 列全（rc=0）；三个文档守卫 34 passed；69bdfc30..53a39d86 新增 387 行没有凭证；提交说明 7 条和改动对得上（只有那半句不对）；提到第十次复核的 25 句里 22 句逐句对过；入库的 recheck-10.md 和审查者的文件逐字节相同。它没核的：全量、清单、20 单元、截图；主工作区；PR 的评论和评审记录；第七、八、九次的正文；docs-r38n.py 没有重跑；作者的两句过程说法重不出来。

**第十二次复核（review-r38f，在 9cc786c8 上，23:41–23:59；只看第十一次那 1 条必改、2 条不阻塞的处置，提交 53a39d86..9cc786c8；结论在 reviews/recheck-12.md）：通过；必改 0 条，不阻塞 2 条（都是这一遍新出的小处，不在第十一次的清单里）。** 第十一次的 3 条都落地了；它实测的六项和作者说的一样：那一对错锚点不带 --strict-first 也报「锚点对不上」、一个文件没写；从 d70740c8 的文档状态带 --strict-first 起跑 21 处 = 已改 13 + 新加 8，再干跑七个文件内容没变；从 69bdfc30、53a39d86 两个状态直接跑，七个文件逐字节相同，也和入库的 9cc786c8 相同；15 处 swap 的旧段落全部来自 git 历史。不阻塞 2 条：(1) m26 的 README 文件表 patches 那一行「第七次到第十次复核之后」写旧了一档（msg-log7.txt 是处置第十一次复核那个提交的说明），括号里「改 docs-r38o.py 的补丁（patch-p11 到 p13.py）」没包括最后一次改它的补丁（那一次没有入库）；(2) PR 正文 53a39d86 那一行更正里的引文「那一对错的锚点现在起不来」不是提交说明的原文（原文是「那一对错的锚点在两个旧提交里都找不到，现在起不来」）。它顺手核过没问题的：H-212 到 H-216 都是 8 格、主表 216 行都是 8 格、编号连续，分类 7 + 30 + 27 + 76 + 76 = 216；更新说明「共 216 条」、m26「897 个文件（898 行）」、m27「101 个文件（102 行）」对得上；两个证据目录的 SHA256SUMS 没有多、漏、重复，sha256sum -c 各 rc=0；三个文档守卫 34 passed；53a39d86..9cc786c8 新增 277 行里凭证模式都是 0（命中的只有 recheck-11.md 里引的假令牌）；提交说明 7 条逐条和改动对得上；提到第十一次复核的新句子逐句对过 recheck-11.md；入库的 recheck-11.md 和审查者的文件逐字节相同；work/LOG.md 各行的加粗记号都是偶数个。它没核的：全量、清单整遍、20 单元没跑，截图没看；主工作区没碰；PR 只看了正文和元数据；第七到十次复核的正文没重审；docs-r38n.py 没重跑，mk27readme2.py 重现干净产物没重跑；错锚点只试了两种错法。它指出的两处在下一笔里处置，没有再请复核（这一页之后的改动也还没有经过复核）。

## 没做的

- 20 单元、演示 3 遍这两个不在清单里的判据，合并后没有重跑。合并前：20 单元最后一次是 `fa85326b` 上的 20/20（之后改的是开场和崩溃恢复两处判据，没动 20 单元的脚本；见 m26 的「返修之后的 20 单元」）；演示只跑了清单第 12 步那 1 遍。
- 主工作区的全量是带着另一个会话没提交的改动跑的（CLAUDE.md、work/LOG.md、PLAN.md 里各有一小段，不是这个 PR 的）；清单是在合并提交的干净检出上跑的。
- 合并后的回测是作者做的；合并前最后一次复核（第六次）那一条不阻塞的记成 K-084，没有再改（见上面「只读审查」）。
清单的 clone 地址设成了公开仓库的地址，所以汇总里写的就是这个地址；在个人目录下的检出上不设它时写的是「本地检出」。

## 文件

| 目录或文件 | 内容 |
|---|---|
| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |
| patches/（多出来的那一些） | docs-r38m.py、mk27readme.py、mk27readme2.py、patch-docs-m.py、patch-docs-m2.py、patch-docs-m3.py、patch-docs-m4.py、patch-mk27readme.py、patch-mk27readme10.py、patch-mk27readme2.py、patch-mk27readme3.py、patch-mk27readme4.py、patch-mk27readme5.py、patch-mk27readme6.py、patch-mk27readme7.py、patch-mk27readme8.py、patch-mk27readme9.py、patch-n14.py、patch-n15.py、recheck6-prompt.md、shots-m27.txt |
| pytest-main.txt、model-check-main.txt | 主工作区在 `5b536066` 上的全量和 model_check 的输出 |
| run/ | summary.txt、run.out、driver.out；out/（清单每一步的输出，14 个）、shots/（13 张）、clean-install-walk/（走查每一步的输出 10 个、3 张截图）、demo/（演示每一步的输出和截图：文件 20 个、其中截图 8 张）；另有 shots/ 下的文本输出 2 个 |
| reviews/ | recheck-6.md（第六次复核的结论）、recheck6-prompt.md（实际发出的任务书）、recheck-6-out/scope-mut.txt（它试的三种绕法的记录）；recheck-7.md（第七次复核）；recheck-8.md（第八次复核，另一位审查者）；recheck-9.md（第九次复核）；recheck-10.md（第十次复核，又一位审查者）；recheck-11.md（第十一次复核，再一位审查者）；recheck-12.md（第十二次复核，又一位审查者，通过）；recheck11-prompt.md、recheck12-prompt.md（第十一次、第十二次实际发出的任务书） |
| patches/ | accept-run.sh、docs-r38m.py、mk27.py、mk27readme.py、mk27readme2.py、patch-docs-m.py、patch-docs-m2.py、patch-docs-m3.py、patch-docs-m4.py、patch-mk27readme.py、patch-mk27readme10.py、patch-mk27readme2.py、patch-mk27readme3.py、patch-mk27readme4.py、patch-mk27readme5.py、patch-mk27readme6.py、patch-mk27readme7.py、patch-mk27readme8.py、patch-mk27readme9.py、patch-n14.py、patch-n15.py、post-merge.sh、recheck6-prompt.md、shots-m27.txt |

共 103 个文件，另有本页和 SHA256SUMS（104 行）（这一行定稿时现算）。.log 文件被 .gitignore 挡着没收，内容都在各自的输出里。

## 复现

```sh
# <合并提交> 先确认主工作区在它上面；输出目录里已有记录就拒绝
bash patches/post-merge.sh 5b536066
```

这一页本身分三步生成：mk27.py 把原始文件收进来 → mk27readme2.py 写出干净的这一页 → m28 的 patches/docs-r39a.py 在「只读审查」里叠上合并后的几段复核（第七到第十二次）、补 reviews 行（每次从头叠；第七、八次那两段取自 d70740c8 里的这一页，第九到十一次那三段取自 9cc786c8 里的这一页，第十二次那段写在脚本里）。干净的这一页只用库里的东西就能重出：`M27_DIR=<这一页所在的目录> M27_SHOTS="$(cat patches/shots-m27.txt)" python3 patches/mk27readme2.py <仓库> 5b536066 p10-r38-log`（它固定写到 /tmp/r38-run/m27-README.md）。三个脚本在 patches/、m26 的 patches/ 和 m28 的 patches/ 里。
