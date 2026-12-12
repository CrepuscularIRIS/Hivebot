# recheck-3 — PR #70 (p10-r38-clone-source) 第三次复核笔记（review-r38b）

状态：已审完。结论在文末（通过；必改 0 条，不阻塞 7 条）。

- 对象：6e5d3d69..分支头 五个提交（27e718e3、d5ed77e4、e95721d1、a92f74d1、e7ef6275）
- 检出：/tmp/bot-wt/r38-review4（游离）；输出 /tmp/r38-review4/out
- 不跑：全量 pytest、清单整遍、20 单元

## 过程记录


### 步骤 2–9（摘要；细节见各条）
- 基线实跑（e7ef6275，隔离 HOME/TMPDIR）：九个测试文件 160 passed, 7 subtests passed in 13.99s（clone_source 29、engine_pids 5、verdict_rerun_findings 8、fresh_boot_evidence 77、crash_probe 6、ui_footprint_goto_team 3、三个文档守卫 32），rc=0；model_check pass=15 fail=0。输出 /tmp/r38-review4/out/tests-baseline.txt。
- 我第二轮的 18 项（mut2.py）在 e7ef6275 上原样重跑：变红 16、存活 0、跳过 2（M08、M17 锚点不唯一），逐行和入库的 mutations/on-e95721d1-mut2.txt 相同。补做的 3 项（mut2b.py）：M08、M17 红，M19 存活——和入库的 on-e95721d1-mut2b.txt 相同。
- M19 的说法成立：它把一句不带原因的 4) 分支插在 *) 之前，而脚本里已经有带原因的 4) 分支在前面，插进去的那句轮不到执行。照原意重做（W01：把带原因的那一句换成不带原因的）变红；W02（4) 挪到 *) 后面）、W03（说成「还没有做完」）也红。
- 新写的 15 项（mut3.py，/tmp/r38-review4/out/mut3-on-e7ef6275.txt）：变红 13、存活 1、我的锚点不唯一跳过 1（W04；同一个意思的 M09 在 18 项里是红的）。
  - 红：W01–W03、W05（except 不认 sqlite3.Error）、W06（finally 里无条件 close）、W07（连接挪回 try 外面）；goto_team 的 G01（试 5 次）、G02（放宽成以 Team 开头）、G03（不点坐标）、G04（不等页面切过去）、G05（比整段文字）、G06（回到按文字点）、G08（不等就返回 0）。
  - 活：G07（每轮等页面切过去 10 次改成 1 次）。
- 补做 4 项（mut3b.py，out/mut3b-on-e7ef6275.txt）：G09（页面标题的判断恒为 team）、G10（点固定坐标 1 1）存活；G11、G12 红。
- 入库记录核对：on-d5ed77e4-mut2-before-the-pin.txt 是 15 红、M15 存活、跳过 2（和 rerun-6-driver.out、README:261 一致）；on-e95721d1-mut-r38e.txt 的 E01–E06 都红（基线 83 passed）；on-a92f74d1-pytest.txt 450 passed, 7 subtests passed in 217.05s；on-a92f74d1-model-check.txt pass=15 fail=0。
- K-082：ui-probe.mjs:23 的 FINDER 是 `all.find(e => label(e) === want) ?? all.find(e => label(e).includes(want))`（先整段、后退到包含），label 是整段 innerText；k082-diag/diag.txt：左栏 Team 那颗钮的文字是「Team\\n2」，点「Team」得到 Reply from TeamTools，之后可见标题里是 Connect 那一页。诊断成立。step07-rerun：改之前 3 遍都 R3 FAIL（17:53:12–17:55:42，被测提交 d5ed77e4，MEMBER=TeamTools），改之后 3 遍都 R3 OK（18:02:27–18:04:28）。修法不藏该红的：goto_team 只是导航，R3 的判据（Team 页列出成员、详情里有 Agent preset 下拉、选项里没有插件的预设）在它之后照旧判；三次都切不过去仍然返回 1 →「R3 FAIL: 设置窗里没有打开 Team 页」；点错了设置窗要是关了，Team 那颗钮找不到就不点、照样 FAIL。
- 文档的数：全量 450 ✓；第七遍 14 步一致（rerun-accept-7/summary.txt：18 步行… 用时 217/115/11/11/64/31/158/92/42/99/1/103/91/158 秒）✓；第六遍 13 一致 1 不一致（07 rc=1）✓；已知缺陷 81 行、最大 K-082 ✓；幻觉日志 205 行、最大 H-205，H-200…H-205 顺序对 ✓；README:651「共 652 个文件…（653 行）」实数 654 个文件、653 行 ✓；README:111 假令牌那一句是现算的（「别的 8 个文件里还有 12 行…本页自己有 1 行」= 9 个文件 13 行，和我按 ghp_NOTAREALSECRET 前缀数的一样）✓；文档里没有新的占位 ✓。
- 扫描（6e5d3d69..e7ef6275 新增 4371 行文本、174 个文件；png 47 张）：没有密钥、没有带密码的真地址；邮箱只有 git@github.com 和 example.invalid；IP 只有 127.0.0.1；/home/lingxufeng 8 行 6 个文件，都在 m26/patches 和我自己的记录里。
- 截图：看了 rerun-accept-7/shots/foot/03-bot-preset-dropdown.png（设置窗 Team 页里 TEAM_TOOLS 的 Agent preset 下拉：DS Bot default (Standard)、Standard mode、PTC mode、Minimal mode、Creator mode，没有插件的预设；左栏 Team 项亮着），和 README:510 对得上，画面上没有不该出现的东西。

---

## 结论（第三次复核；对象 6e5d3d69..e7ef6275，分支头 e7ef6275）

**通过。必改 0 条，不阻塞 7 条。** 五个提交都没碰产品代码、安装器、教程（判据脚本三处：fresh-boot.sh 多一行、fresh_boot_evidence.py 的 work_status、gui-footprint-check.sh 的 goto_team；测试多 8 条；其余是文档和证据）。上一轮 8 条不阻塞意见：6 条文档的都改对了，2 条脚本的改到位、补的 5 条测试都钉住了要钉的；M19 那个说法成立。K-082 的诊断成立、修法不藏该红的。基线我实跑：九个测试文件 160 passed、7 subtests，model_check pass=15 fail=0。

### 不阻塞的 7 条

1. **证据页把我的第二次复核记在错的提交上**（m26 README.md:574、576、587）。三处都写「在 `d5ed77e4` 上」：我是 16:41–16:58 在 `6e5d3d69` 上做的（reviews/recheck-2.md 开头；reviews/recheck-2-out/ 里的文件名都是 `*-on-6e5d3d69.txt`；d5ed77e4 是 17:04 才有的提交）。work/LOG.md:2948 和 RELEASE-NOTES.md:16 写的 6e5d3d69 是对的，三处要改成和它们一样。README:587 还写「它那 21 项在 d5ed77e4 的干净检出上原样重跑：18 项那一批 16 项都变红」——d5ed77e4 上是 15 红、M15 存活（mutations/on-d5ed77e4-mut2-before-the-pin.txt；README:261 自己也是这么写的），16 项都红是 e95721d1 上的。
2. **第六遍、第七遍两张步骤表是坏的**（README.md:461-476、488-503）。每一行都是「| 01-pytest | 0 | 一致 秒 |」：用时是空的，结果那格只剩退出码（第四遍、第五遍的表里有 pytest 的条数、RESULT 行和用时）。汇总里有：rerun-accept-6/summary.txt 是 216 秒、447 passed…，rerun-accept-7/summary.txt 是 217 秒、450 passed…。生成它的 patches/mk26facts-d.py 只取了名字、退出码、一致不一致三个字段。
3. **README.md:459「之后在 e95721d1 上…重跑了…全量（17:36:50–引擎=1）」**：括号里取错了字段；而 rerun-6b-driver.out 最后一行是「结束时 Xvfb=1 应用=6 引擎=1」（17:41:50），别的驱动结尾都是 0/0/0。这是全机器口径的数，证据页、work/LOG.md、幻觉日志都没有说明那是不是别人的；读的人会以为那一遍留下了东西。写一句（是别人的就说是什么，不知道就说不知道）。
4. **README 的「## 截图」标题丢了**（6e5d3d69 时在 :431）。第一遍到第六遍的截图说明（README.md:513-536）现在挂在「### 第七遍」底下、没有自己的标题，排在第七遍自己的截图说明（:505-510）后面。另外 :531 写第六遍「构成相同」，:535 又写「这一遍界面核对只有这 2 张」。
5. **RELEASE-NOTES.md:4、:17 多了标点**：`- **改了什么**：；第六遍清单第 7 步不过之后：…`（冒号后面多一个分号），`…合并后的回测另记。；第四遍安顿里…`（句号后面多一个分号）。这是对外那一页最上面一节，合并前顺手改掉。
6. **goto_team 的三条测试没钉住成功条件和点哪儿**（scripts/tests/ui_footprint_goto_team_test.py）。假的探针按片段回话，页面标题那段表达式根本不执行：G09（把「有标题正好是 Team」改成恒真）和 G10（坐标固定成 1 1）都存活；G07（每轮等 10 次改成 1 次）也存活。建议对那两段表达式也做原文断言，或者给一个最小的假页面。另：成员 Bot 要是正好叫「Team」，侧栏里它的会话行排在左栏那一项前面（k082-diag/diag.txt 的左栏各钮列表），还是会被先点到——用例行里提一句，或者点的时候排除侧栏。
7. **step07-rerun/after-fix-1 到 3.txt 抬头的「被测提交 e95721d1」不准**：三次是 18:02:27–18:04:28 跑的，带着当时还没提交的改动（a92f74d1 是 18:04:46）。README.md:484 说「改之后…重跑这一步 3 遍都过」没错，但读记录的人会以为 e95721d1 本身就过；在 README 或那个目录里写明是「e95721d1 加未提交的改动」。

### 上一轮 8 条的处置（逐条）

| # | 处置 | 判断 |
|---|---|---|
| 1 | work/LOG.md:2938 改成「c246752e 上原样重跑是变红 31、存活 0、跳过 2」 | 到位 |
| 2 | README:111 改成定稿时现算：别的 8 个文件 12 行 + 本页 1 行；我数的是 9 个文件 13 行（按前缀 ghp_NOTAREALSECRET） | 到位 |
| 3 | k081-diag/02b-settle-continue.txt、README:411 的补正、work/LOG.md:2940、K-081 那一行 | 到位，读法对：引了两遍 02b 的输出（第 3 遍用了 20 秒、点过 1 次 Continue、rc=0 13:21:28；第 4 遍 10 秒、点过 1 次），说第 3 遍的 W1 是在安顿里了结的，点 Continue 也不续跑是推断、那一次点在哪条委派上看不出来——和入库材料一致 |
| 4 | KNOWN-ISSUES.md:53 的出处路径 | 到位 |
| 5 | 幻觉日志 H-200、H-201、H-202 的顺序 | 到位（:228-230） |
| 6 | 5 条测试（fresh_boot_evidence_test.py 多 3、crash_probe_test.py 多 2）+ E01–E06 一批 | 到位：我那 21 项里原来活的 5 项，M09、M15、M16、M17 现在都红，M19 按原意重做也红；E01–E06 的记录和我的 W01、W03 等对得上 |
| 7 | README:525 的措辞 | 到位 |
| 8 | fresh_boot_evidence.py:462-472 连接放进 try；fresh-boot.sh:270 多 4) 一支 | 到位，没有新问题：连接抛的 sqlite3.Error 落到 except、回 4 并带原因；finally 里 con 是 None 就不 close；W05、W06、W07 都红 |

### 核过没问题的

- **新加的 5 条测试钉住了**：A4.1 读不到（退出码 4）时那一行以「读不到」开头、带原因、没有「还没有做完」；`seq 1 40` 和 `sleep 3` 两个数；连接本身出错是 4 并说出原因；探针超时后仍带着上一次的返回（即使最后一次求值出错）；`const NEWPART_POLL_MS = 3000\n` 和 `Number(a2 || 60000)`。没钉住的只有次要的：等待的上限是按原文断言的（探针每次耗时没算进去，实际 120 秒多）。
- **H-203、H-204、H-205 的说法和出处对得上**：H-204 说 M15 在 d5ed77e4 上存活（on-d5ed77e4-mut2-before-the-pin.txt）；H-205 和 diag.txt 一致；H-203 的 ACCEPTANCE 那一行 d5ed77e4 改成了不带条数的写法（ACCEPTANCE.md:103 现在是「450 条全过…」）。
- **K-082 的改法**（gui-footprint-check.sh:77-86）：按「第一行正好是 Team」找可见的钮、取中心坐标、`$P xy`；和 open_settings 认设置窗开没开是同一个比法（:66）；等标题（最多 10 × 0.5 秒），没切过去再点，最多三次，仍然返回 1。三次用例：不按文字点、切不过去会再点（2 次）、三次之后放弃。
- **20 单元没重跑**：soak-20.sh 这五个提交没动，README「没做的」写明了。
- **数**：见上面步骤摘要；README:486 第七遍 18:05:14 起跑、清单 18:08:52–18:28:49、rerun-7-driver.out 一致；第六遍 17:05:22 起跑、清单 17:41:50–17:51:27、rerun-6-driver.out 一致。

### 没核的

- 全量 pytest（447、450）、清单整遍、20 单元：只看了入库的输出。
- 第七遍、第六遍的试验目录（/tmp/bot-r38q4-accept 等）不许碰。
- 新收的 47 张截图只看了 1 张。
- 17:41:50 机器上的 1 个 Xvfb、6 个应用进程、1 个引擎是谁的。
- 作者的 E01–E06、开场判据 4 项、K01–K09 这几批没有在 e7ef6275 上自己重跑（驱动里有，e7ef6275 只比 a92f74d1 多证据和文档，那些文件没变）。

