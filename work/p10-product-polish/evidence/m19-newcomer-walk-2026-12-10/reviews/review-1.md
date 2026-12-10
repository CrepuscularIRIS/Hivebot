不通过——1 条要改完才能合（R1：合并后 `scripts/tests/model_check_test.sh` 变红）；另有 4 条中等（R2–R5）、13 条轻微（R6–R18），不阻塞。

对象：CrepuscularIRIS/Hivebot PR #63，分支 p10-r33-newcomer，头 dab2b29c，基线 d8fb3a4a，一个提交，46 个文件 +1452/−33。全部在只读 worktree `/tmp/bot-wt/r33-review`（dab2b29c）上做。

## 一、意见

### R1 高（阻塞）改了 model-check.sh 的输出，没改钉着它的旧测试

- 位置：`scripts/model-check.sh:51-52`；`scripts/tests/model_check_test.sh:56`
- 问题：`model-check.sh:52` 现在输出 `用的是 DS-Bot 设置里存的那条`（`case "$KEY_FROM" in DS-Bot*) KEY_SP=" "`），但 `model_check_test.sh:56` 仍要求输出里有 `用的是DS-Bot 设置里存的那条`（无空格）。这个 PR 没动这条测试，合并后它就是红的。
- 证据（头 dab2b29c）：
  ```
  $ bash scripts/tests/model_check_test.sh ; echo rc=$?
  FAIL 环境里没有 key、DS-Bot 设置里存了（流式，排第一）→ 0：rc=0（应为 0），应含「用的是DS-Bot 设置里存的那条」
  pass=14 fail=1
  rc=1
  ```
  基线 d8fb3a4a（git archive 出来单跑）：`pass=15 fail=0`、rc=0。它不在 pytest 的收集范围里，所以「315 passed」管不到它；而合并后回测是跑它的（`work/LOG.md:2001`「合并后回测（main 86e9616f）… `model_check_test.sh` pass=15 fail=0」）。PR 说明里「新增测试全过」漏了这一条。
- 建议：把 `model_check_test.sh:56` 的期望串改成带空格的 `用的是 DS-Bot 设置里存的那条`，本 PR 一起提；`dsbot_update_test.py:114-119` 只查这个文件里的环境变量名拼法，改期望串不会牵动它。

### R2 中　新人用时四处写成「从下载 AppImage 算起」，实际是从任务开始（clone 之前）算的

- 位置：`scripts/dsbot-provision/README.md:10`（「从下载 AppImage 开始算）：装好 10 分 43 秒，健康检查通过 14 分 20 秒…约 17 分 42 秒」）；`docs/product/ACCEPTANCE.md:13`（AC-1 证据栏「…约 17 分 42 秒，从下载 AppImage 算起」）；`work/p10-product-polish/PLAN.md:103`（「从下载 AppImage 算起装好 10 分 43 秒…」）；`README.md:5`（「从下载 DS-Bot 算起，装好并验证大约 15 分钟，再走一遍主路径 3 分多钟」）。基线里没有「从下载 AppImage 算起」这个说法（`git show d8fb3a4a:docs/product/ACCEPTANCE.md | grep -c` = 0），是本 PR 新写的。
- 证据（m19 的 `cmdlog.txt`、`provision-out.txt`）：
  - `cmdlog.txt:1` 13:34:58 开始；`:12` 13:36:02 才 clone；`:15` 13:37:47 才开始 curl 下载 AppImage
  - `provision-out.txt:1`/`:26` 13:45:08 → 13:45:41 装好；`cmdlog.txt:64` 13:49:18 健康检查；主路径结束约 13:52:40
  - 从任务开始算：10 分 43 秒 / 14 分 20 秒 / 17 分 42 秒（m19 `README.md:3`、`ACCEPTANCE.md:31`、`docs-public/RELEASE-NOTES.md:8`、`work/LOG.md:2708` 写的都是「从开始算」，对的）
  - 从下载开始算：装好 7 分 54 秒，健康检查通过 11 分 31 秒，主路径约 14 分 53 秒
  - 根 README 的「主路径 3 分多钟」：13:49:40 开始、约 13:52:40 结束，是 3 分 00 秒（m19 `README.md:36` 写「约 3 分钟」）
- 建议：四处改成「从开始算（clone、下载之前）」，或者按下载起点重算数字；根 README 的「3 分多钟」改「约 3 分钟」。

### R3 中　「6 条测试守着」说大了：我做的 17 项变异只抓住 4 项

- 位置：`docs/product/AI-HALLUCINATION-LOG.md:159`（H-131「都已改正，6 条测试守着」）；`docs/product/ACCEPTANCE.md:31`（「…6 条守着」）；m19 `README.md:59`、`:76`。
- 做法：在 worktree 里逐项把改好的说法换回旧的或改成错的，只跑 `python3 -m pytest -q -p no:cacheprovider scripts/tests/newcomer_docs_test.py`，跑完 `git checkout -- .`（变异脚本是 `/tmp/r33-review/mutate.py`，结束时 `git status` 干净）。基线 6 passed。
- 结果：

| # | 改了什么 | 结果 |
|---|---|---|
| M1 | 教程第 1 步代码块换回旧顺序（首启在前） | 红 |
| M2 | 代码块里 `auto-update.sh off` 改成 `on` | 红 |
| M3 | 教程 5b 换回「侧栏底部的 New…」 | 红 |
| M4 | 教程 5b 名字框换回「预填」 | 绿（存活） |
| M5 | 教程 5b 建群那几句换回旧的 | 绿 |
| M6 | 教程 5b「Waiting for your answer」那句换回旧的 | 绿 |
| M7 | 教程「完全退出」段换回 `pkill -f` | 绿 |
| M8 | 更新框那两句反着说（「先关了自动更新这个框照样弹」） | 绿 |
| M9 | 健康检查段改错 `[4/4 SuperAgent]` 行、`[更新]` 行、退出码 | 绿 |
| M10 | 带 token 分支的末行「RESULT: 全链健康」写错 | 绿 |
| M11 | 删掉「约 140 MB」那句 | 绿 |
| M12 | 第 10 行新人的三个用时数字写错 | 绿 |
| M13 | 第 8 行「142 秒」去掉「不含下载」 | 红 |
| M14 | 根 README 删掉给新人的两段 | 绿 |
| M15 | 演示脚本建群、Waiting 两句换回旧的 | 绿 |
| M16 | `model-check.sh` 改成恒加空格 | newcomer 测试不抓；`model_check_test.sh:64` 会抓 |
| M17 | 演示脚本名字框换回「预填」 | 绿 |

- 没有测试守着的说法（存活项对应的）：名字框是占位文字（教程 :137、演示脚本 :100）；建群对话框三句（教程 :138、演示脚本 :101）；「用了提问工具才有 Waiting 标记」（教程 :144、演示脚本 :106）；`pgrep`/`kill` 那段（:50）；「先关了自动更新这个框就不弹」的正向说法（:54、:163——测试 `newcomer_docs_test.py:59-68` 只查那几行里有没有「自动更新」四个字）；健康检查段的 `[4/4 SuperAgent]` 行、`[更新]` 行、退出码、带 token 分支的末行（:125-127，测试 :49-56 只查三个子串）；「约 140 MB、删掉仓库不影响」（:101）；新人的三个用时（:10）；根 README 两段（:3、:5）；「编号混用不是出错」（:127）。
- 建议：要么补断言，要么把三处措辞改成「其中 6 处有测试守着」。`work/LOG.md:2724` 和 PR 说明里老实写了「没有做变异检查」——上面这张表就是。

### R4 中　PLAN 的「测试与验收记录」行没跟着改，和 ACCEPTANCE 打架

- 位置：`work/p10-product-polish/PLAN.md:70`
- 问题：本 PR 把 `docs/product/ACCEPTANCE.md:22` 的 AC-10 从「未做」改成「部分通过」，并改了 `PLAN.md:103`（「整遍清单第 29 轮由验收子代理从头复跑过一次」），但 `PLAN.md:70` 原样没动，仍写「…AC-3 未通过（没做），AC-10 未做；复跑人全是执行者本人（AC-10 未做）」。
- 证据：`git diff d8fb3a4a..dab2b29c -- work/p10-product-polish/PLAN.md` 只动第 69、103 行；`PLAN.md:70` 原文如上。
- 建议：这一行改成和验收表一致（AC-10 部分通过，复跑人写清；AC-3 那半句也是旧的，一并改）。

### R5 中　被列为「给使用者」第一项的 `docs-public/README.md` 是旧版，正好缺这次修的那一步

- 位置：`README.md:56`（「公开 README（发布树）：`docs-public/README.md`」，本 PR 在它上面加了「给使用者」的小标题）；`docs-public/README.md:21-29`
- 问题：`docs-public/README.md` 的「一键开始」没有 ⓪ `auto-update.sh off`，② 写的还是环境变量的给法，和根 README 的同一段（`README.md:22-31`）已经不一样。它最后一次改是 2026-12-08 的 c55cd0d3（第 9 轮）。新人照它走，装了 FUSE 的机器会在第一次退出时被换掉 AppImage——就是本 PR 第 1 步要防的事。
- 证据：两段代码块逐行对照（上面两个行号）；`git log -1 --format='%h %ad' -- docs-public/README.md` = c55cd0d3 2026-12-08；`scripts/publish-hivebot.sh:42` 是 `cp "$SRC/docs-public/README.md" "$DST/README.md"`——发布出去的根 README 就是它。
- 建议：把根 README 的一键块同步过去（⓪ 和 ②），或在这一项旁注明「以根 README 为准」。

### R6 低　「它不在侧栏底部」写死了；侧栏收成窄条时 ＋ 就在底部

- 位置：`scripts/dsbot-provision/README.md:137`；`scripts/tests/newcomer_docs_test.py:44-46`
- 证据（0.4.7，`ui/dist/assets/index-CKMo4uNS.js`）：同一个 `button.bt-round`（`aria-label`/`title` 都是 `New…`）渲染在两处——展开态在 `div.bt-side-top`（Search、New…、Collapse），收起态在 `div.bt-leftcol-foot bt-leftcol-foot-rail`（New…、Am、Bm；偏移 234041），侧栏类名是 `O ? 'bt-side' : 'bt-side bt-rail'`。新人的 shot1 和作者第 19 轮的 `m1-main-path/shots/02-new-bot.png` 都是展开态，所以原文「侧栏底部」当时确实错；但改成「不在侧栏底部」是把另一个状态说反了。窗口多窄会收起我没有查（推断：和窗口宽度有关）。
- 建议：写成「侧栏展开时在顶部工具条；侧栏收成窄条时在窄条底部」，测试的正则跟着放宽。

### R7 低　m19 README 对「Waiting for your answer」的出处写错，核对脚本等于没核

- 位置：m19 `README.md:50`；`checks/verify-session2.py:8-10`、`:12`
- 问题一：README 说这是 `ask_user_question` 这个工具的状态文字（`node_modules/ds-bot/src/host/parts.js`）。`parts.js:5833` 的 `STEP_LABELS.ask_user_question` 是聊天里工具步骤的标签，不是侧栏的；而且 Bot 根本用不了这个工具（`tools.js:3163`「Bots cannot use ask_user_question」）。侧栏那句来自界面包 `index-CKMo4uNS.js` 的 `yf.question`/`yf.view`（都是 `Waiting for your answer`），由 `bf()` 贴在侧栏行上，条目是 host 给未答的 ask_user 卡片生成的（`api/runs.js:999-1004`「Open ask_user question cards」）。
- 问题二：`verify-session2.py` 只数会话里 `ask_user_question` 出现几次——Bot 用不了，当然是 0，证明不了「它那一遍没有提问卡片」；要看的是 `ask_user`。
- 问题三：`checks/` 两个脚本的输出都没入库（`README.md:45` 引的「`verify-src.sh` 的输出」在目录里找不到）。
- 教程 :144 和演示脚本 :106 的用户话本身没错（`show_view` 也会出这个标记，演示脚本 :106 还提到问号，不深究）。
- 建议：改 README:50 的出处；脚本改数 `ask_user`；把两个脚本的输出存进证据目录。

### R8 低　m19 README 引错了记录：「pkill -f 会一起杀别的 DS-Bot，这个亏作者自己吃过，H-17」

- 位置：m19 `README.md:57`
- 证据：`docs/product/AI-HALLUCINATION-LOG.md:45` 的 H-17 是「用不带方括号的 `pgrep -f` 模式数残留进程…模式匹配到了承载命令串的 bash 自己」，零副作用，和 pkill 杀错进程无关；幻觉日志全文没有一处「pkill」。作者吃过的 pkill 亏记在 `work/LOG.md:231`、`work/LEARNINGS.md:34-37`（2026-11-01 `pkill -x -P 1` 杀掉 systemd --user，机器重启）。
- 建议：改引 LOG:231 或 LEARNINGS:34-37。

### R9 低　「它提了 10 条别扭，都已改进本页 / 都改了」两处不准

- 位置：`scripts/dsbot-provision/README.md:10`；`docs/product/ACCEPTANCE.md:31`；`docs-public/RELEASE-NOTES.md:5`（「文档改了十处」）、`:7`；`work/LOG.md:2710`；m19 `README.md:3`、`:41`（标题「10 条」，表 11 行）
- 证据：`report.md:245-255` 的修改建议是 11 条（卡点标签 10 个，第 11 条「补一句 138 MB」没有卡点）。「都已改进本页」不对的地方：第 3 条里的「统一 `0/5` 与 `x/4` 的编号」没改，记成了 K-061（`KNOWN-ISSUES.md:26`「未修（只改文案）」）；第 7 条在 `model-check.sh`，第 9 条在根 README，不在教程这一页。
- 建议：写「10 个卡点、11 条建议；教程页改了 9 条，其余在 model-check.sh 和根 README；编号统一没改，记 K-061」。

### R10 低　m19 README 的文件清单和行号有几处对不上

- `README.md:87`「`patches/` 两份文档补丁」：目录里是 3 份（fix-docs.py、fix-docs2.py、fix-docs3.py）。
- `README.md:83-87` 没列 `pytest.txt` 和 `SHA256SUMS`（都在清单里，`sha256sum -c` 34 项全 OK）。
- 「改在哪」一列里教程的行号是改之前的：`:52` 写第 55 行（现 :54）、`:54` 写第 8 行（不变）、`:55` 写第 102 行（现 :101）、`:50` 写第 143 行（现 :144）。演示脚本的行号（100、101、106）是对的。
- `README.md:64`「十几个小脚本」：实际 14 个，没问题。

### R11 低　幻觉日志版本行还是「覆盖到 2026-12-10 一早」

- 位置：`docs/product/AI-HALLUCINATION-LOG.md:5`
- 证据：同一句里刚加了「第 33 轮四条」，而第 33 轮是 13:27–14:25（`work/LOG.md:2706`）。

### R12 低　「都是第 18、19 轮写的时候没对着界面逐字核」对演示脚本不成立

- 位置：`docs/product/AI-HALLUCINATION-LOG.md:159`；`docs-public/RELEASE-NOTES.md:10`
- 证据：`docs/product/DEMO-SCRIPT.md` 是 2026-12-09 07:50 的 828b94a5 新增的（`work/LOG.md:1864`），晚于教程第 5b 节的 ff53338d（06:05）——它是照教程写的，错话是从教程抄过去的。

### R13 低　ACCEPTANCE §2 的 ③ 对新人这一遍不准

- 位置：`docs/product/ACCEPTANCE.md:32`「③ 没有托盘、没有窗口管理器，退出用调试接口代替托盘菜单」
- 证据：新人两次退出都是按进程号 `kill`（`report.md:84`、`:167`；`cmdlog.txt:30`、`:167`）；用调试接口（Browser.close）的是判据脚本 `ac1-walk.sh:5`。
- 建议：改成「退出靠结束进程（教程『看不到托盘图标时』那条路），托盘菜单的 Quit 没验证」。

### R14 低　教程两处措辞

- `scripts/dsbot-provision/README.md:127`「会多出 `[3/4 面板] chief=OK …` 和 `[5/5 权限] … OK` 两行」：面板那一行是换了内容不是多出，多出的只有权限一行，`[4/4 SuperAgent]` 行也换了格式（`scripts/health-check.sh:121`、`:135`、`:139`）。
- `:163` 表里写「照上面第 1 条先关了自动更新就不弹」，「第 1 条」的编号列表在表下面（`:167`）。

### R15 低（推断）教程新给的 `pgrep -af squashfs-root/dsbot` 会匹配承载它的 shell

- 位置：`scripts/dsbot-provision/README.md:50`
- 依据：这正是 H-17 记过的坑（不带方括号的 `-f` 模式会匹配到命令串里含这个模式的 bash 自己）；`-f` 对整条命令行匹配。人在终端里直接敲不会撞上（shell 的命令行里没有这句话），放进脚本或 `bash -c` 里跑就会多出一行。新人是在 `dt`（`bash -c "$*"`）里跑的，cmdlog 不记输出，我没法确认它当时看到几行——所以标推断。
- 建议：按项目自己的规矩写成 `pgrep -af 'squashfs-root/dsbo[t]'`。

### R16 低　开发机的用户名和凭证文件所在路径进了公开仓

- 位置：m19 `harness/setup.sh:5`（从 `/home/lingxufeng/bot/app/ui/.env` 读 `LITELLM_MASTER_KEY`）、`prompt.md`、`report.md`、`tdd-red.txt`、`cmdlog.txt:1`。
- 说明：只有路径，没有值；没有 key、token、带 token 的地址（见第三节）。按本仓库的口径（排除凭证、配对码、带 token 的地址和个人会话）不算违规，提醒一下：它把网关主密钥放在哪台机器哪个文件这件事公开了。

### R17 低　「作者事后核对过的」那一段没有任何记录留在证据目录

- 位置：m19 `README.md:39`（结果文件内容、应用 0 引擎 0、9333 没监听、key 只在两处、clone 的 `git status` 为空）、`:64`（mytools「按值查过不含 key」）、`work/LOG.md:2708`
- 问题：证据目录里没有这些核对的命令和输出（`checks/` 只有两个脚本，没有输出）。我按规矩不读 `/tmp/r33-newcomer`，无法复核；以后清理了 /tmp 就谁也复核不了。
- 建议：把核对用的命令和输出（遮掉 key）存进 `checks/`，更新 `SHA256SUMS`。

### R18 低　AC-10 改「部分通过」说得对，复跑人一栏少数了一次

- 位置：`docs/product/ACCEPTANCE.md:22`
- 核实：「整遍清单由非执行者从头复跑过一次并署名」属实——`m15-wait-window-2026-12-09/reviews/acceptance-3-verdict.md:4` 写明 accept3-r29 接手 accept-r29；`reviews/README.md:12-14` 和 `acceptance-3-run/`：accept-r29 在 707b6720 的干净检出上 03:42–04:05 从头跑、14 步一致 0 步不一致，接手的核对了记录后署名。措辞准确（验收表把「跑的人」和「署名的人」分开写了）。和 `SPEC.md:92`「关键验收项至少一次由非执行者按脚本复跑并署名」对得上，判「部分通过」不虚。
- 出入：「验收子代理一次（第 29 轮）」——第 29 轮还有 acceptance-2（`reviews/README.md:10`，验收子代理在 40d34f9b 上从头重跑 14 步），所以是从头复跑过两遍。PR #59、#61 合并前有只读子代理（`work/LOG.md:2360`、`:2608`），#60、#62 只改文档和证据（`gh pr view` 核过）——验收表这半句也对。

## 二、核实为真的（新写的说法，逐条对过）

- 第 1 步顺序和理由：`auto-update.sh` 只写 `~/.config/DS Bot/update-prefs.json`，`:77` 有 `mkdir -p`，首启前能跑；DS-Bot 开着会拒绝（`:54-58`）。被换版本第 24 轮查实（`PLAN.md:143`，m10）。「照第 2、3 条处理」指的列表在教程 `:167-169`，对。
- 「New…」是圆形图标按钮、`aria-label`/`title` 都是 New…：对（见 R6）。
- 名字框是占位文字：对。`create-bot-B0gQiJmq.js`：`G=de(e,a('New Bot'))`，input `value:v`（初值空）、`placeholder:G`，`K=v.trim()||G`——留空也能建，名字叫 New Bot / New Bot 2。作者说没搜到，是因为 `verify-session2.py:12` 只搜了 `settings-*.js`。
- 建群对话框：「先点进去的会成为群管理员」对。`new-chat-DLOsUe4E.js`：占位符 `Choose the group admin`；`me(e)` 里 `I ? B(e) : … pe(e)`，B 设管理员、pe 加成员；`Create group chat` 按钮只在选了管理员后渲染，加到第二个成员前 disabled；`Make admin` 只是高亮行上的提示字，不是按钮。m19 README:48、:79 老实写了「没在界面代码里核对」——这两条我核了，都成立。
- 「Waiting for your answer」：教程 :144 的说法对（见 R7）。
- 健康检查那段：`[0/5 版本]`、`[更新]`、`[1/4 引擎]`、`[2/4 web]`、`[3/4 面板] 跳过`、`[4/4 SuperAgent] … orchestrator=ready masterId=…`、末行 `RESULT: SuperAgent 就绪（绑定一致性未核对）`、退出码 0，逐字对得上 `scripts/health-check.sh:67`、`:86`、`:89-90`、`:97`、`:105-106`。
- 「先关了自动更新，这个框就不弹」：证据够，但引错了重点。`src/main.mjs:1961-1964`（`askDownloadNow`）和 `:2485-2486`（`offerUpdate`）在 `autoUpdate === false` 时直接返回；更新框是窗口内的卡片（`askInWindow`，`:1983`），所以读窗口文字看得到。最硬的证据是教程 `:167` 那次 2026-12-09 的「等了 180 秒没有更新框」；`:54` 括号里引的新人观察（只读文字、没截图）是最弱的一条。
- 「142 秒不含下载」：对，和 ACCEPTANCE §2 原来的说法一致。
- 「约 140 MB、删掉仓库不影响」：对。`du -sh app/superagent` = 138M（node_modules 135M），`.gitignore:2`、`:16` 忽略；`provision.sh:16`、`:283-294` 安装时把插件源复制到 `<home>/.ds-bot/superagent-src`，profile 引用这份副本（`:265` 的注释就是吃过这个亏）。没有实走删仓库。
- `pgrep`/`kill`：3 秒、无残留、无 `state.lock` 对（`report.md:167`，`cmdlog.txt:167-168`）；「2026-12-09 约 10 秒」没回原始记录去核。
- `model-check.sh` 两种输出：环境变量 → `用的是环境变量 DSH_LITELLM_API_KEY`（不留空格）；设置里存 → `用的是 DS-Bot 设置里存的那条（读自 …/.ds-bot/.credentials.yaml，不打印）`。
- ACCEPTANCE：AC-1 行和 §2 新段的数字（10 分 43 秒、14 分 20 秒、17 分 42 秒、16 秒落盘）对（起点见 R2）；pytest 行 315 条和逐文件条数与 `--collect-only` 一致；H-130 说的「AC-1 同一句重复三遍」基线里确实是 3 处，现在 1 处。
- K-061：`KNOWN-ISSUES.md:26`，「一、还没修的（归我们）」一节，5 格（该节都是 5 格）；`PLAN.md:69`「第 33 轮 60 条（最大编号是 K-061）」对（60 行，空号 K-045）。
- 幻觉日志：132 行都是 8 格；五类 17 / 19 / 47 / 46 / 3；第 32 轮 22 条、第 33 轮 4 条（H-129 到 H-132，`:157-160`），格子对得上表头。
- RELEASE-NOTES 新一节的时间线、`work/LOG.md:2708` 的数字、m19 `README.md:24-37` 的时间线：都和 `cmdlog.txt` 对得上。`tdd-red.txt` 末行 `6 failed in 0.60s`。
- 产品代码：diff 里 `app/` 一个文件没动；`scripts/` 下只有 `dsbot-provision/README.md`、`model-check.sh`、新增 `tests/newcomer_docs_test.py`；其余 43 个都是文档和证据。

## 三、有没有不该进公开仓的东西

- diff 的新增行按模式扫（key / token / Bearer / sk- / http 带查询串）：命中的只有 SHA256SUMS 里的摘要和公开的 AppImage sha256；地址只有 `127.0.0.1` 和 GitHub 公开链接。
- m19 目录下所有文本文件（不含 png 和 SHA256SUMS）里 24 位以上、字母数字混合、不是纯十六进制的串：15 个候选，全是路径、端口号参数和测试名。没有像 key 的东西。
- 三张截图亲眼看过：只有 `/tmp/r33-newcomer/home/DS` 路径、机器人名和任务文本，没有 key。
- 约束所在：我没法按值查（不读 `/tmp/r33-newcomer` 和凭证），「key 只在两处」是作者的说法（R17）。用户名和凭证路径见 R16。

## 四、做了什么

- `git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r33-review dab2b29c`；`gh pr view 63`（另看了 60、62 的文件清单）；读全量 diff。
- 读 m19 全部证据：README、report（255 行）、cmdlog（170 行）、prompt、tdd-red、pytest、provision-out、harness、checks、patches、mytools；`sha256sum -c SHA256SUMS` 34 项 OK；三张截图和作者第 19 轮的截图用看图工具打开看过。
- 跑：`newcomer_docs_test.py` 6 passed、`product_docs_tables_test.py` 11 passed、`evidence_checksums_test.py` 5 passed、`pytest --collect-only` 315 条；`bash scripts/tests/model_check_test.sh` 头上 14/1、基线 15/0；17 项变异（R3）。
- 在 0.4.7 的解包目录里 grep 和读代码核对界面文字（`ui/dist/assets/*.js`、`src/main.mjs`、`node_modules/ds-bot/src/host/*`）；读 `health-check.sh`、`auto-update.sh`、`model-check.sh`、`model_check_test.sh`、`provision.sh` 相关段。
- 读 m15 的 reviews（README、acceptance-3-verdict、acceptance-3-run 的汇总）核 AC-10；数 KNOWN-ISSUES、幻觉日志、PLAN 的计数。
- 过程文件都在 `/tmp/r33-review/`：`review.md`（本文件）、`notes.md`、`mutate.py`、`show.py`、`chk.py`、`chk2.py`、`count.py`、`scan_update*.py`、`mct_head.txt`、`base/`（基线的两个脚本）。

## 五、没有核对的东西

- 没跑全量 pytest（规定不许）：「315 passed」只核了 `pytest.txt` 和收集到的条数。
- 没启动 DS-Bot：更新框、建群、名字框、健康检查的结论来自读 0.4.7 的代码加作者和新人的截图，不是我自己实走的。
- 没读 `/tmp/r33-newcomer/` 和任何凭证：「key 没进公开仓」只做到上面的模式扫描和启发式扫描。
- 作者事后核对的那几项（R17）无法复核。
- 旧证据只确认了仓库里有出处，没回原始记录：m10 的「被换版本」、2026-12-09 的「180 秒没有更新框」「约 10 秒退出」、K-044、K-048。
- 新人的报告 255 行没有逐句核，只核了被文档引用的数字和说法。
- `newcomer-mytools/` 的 14 个脚本只做了扫描、读了 `k`，没有逐个读；`harness/ui.mjs` 只扫了关键串。
- 没验证 `docs-public/README.md` 在发布树里的实际样子（没跑 publish 脚本）。
- 截图只看了画面，没查二进制里有没有夹带元数据。
- 侧栏什么时候收成窄条没查（R6 标了推断）。

## 六、收尾

- 2026-12-10 14:52:57 执行 `git -C /home/lingxufeng/bot worktree remove --force /tmp/bot-wt/r33-review`，rc=0；`git worktree list` 里已没有它，`/tmp/bot-wt/` 下只剩 `r33`。
- `/tmp/bot-wt/r33` 没碰过（删完后只读看了一眼：头 dab2b29c，`git status --porcelain` 0 行）；`/home/lingxufeng/bot` 没碰过；没 push、没改 PR、没启动 DS-Bot、没读 `/tmp/r33-newcomer` 和任何凭证。
