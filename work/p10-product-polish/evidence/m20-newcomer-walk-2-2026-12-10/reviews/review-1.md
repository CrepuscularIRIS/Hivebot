# PR #64 只读审查报告

审查者：review-r34（只读）。2026-12-10。

对象：分支 `p10-r34-newcomer2` → `main`，头提交 `fa64d6e3`，基线 `e30948cd`，一个提交、50 个文件（+1367 / −24）。
**下面的行号都以 `fa64d6e3` 为准**（在自建的只读 worktree `/tmp/bot-wt/r34-review` 里看，看完已删）。
没有碰 `/tmp/bot-wt/r34` 和 `/home/lingxufeng/bot` 的工作区；没有读 `/tmp/r34-newcomer`、`/tmp/r33-newcomer`、`/tmp/r34-run` 和任何凭证文件；没有启动 DS-Bot；没有 push、没有改 PR。
我自己的产出都放在 `/tmp/r34-review`（变异脚本和输出、粘贴实验），见文末。

## 结论：不通过（都是一两句话的改动）

要改完才能合的 4 条：

**R1（必须改）教程 5b 的新句子方向写反了。** `scripts/dsbot-provision/README.md:149`（5b「三点说明」第二条，就排在四步后面）写的是「走完**下面**的第 5b 步，那里多半还是 0 条」——这句本身就在 5b 的末尾，下面没有第 5b 步了。改成「走完上面这四步」或「走完这一节」。内容本身站得住（见 §2.3），只是指错了方向；这句正是回答新人第 2 条意见的，新人最可能在这句上犯迷糊。
来源：`work/p10-product-polish/evidence/m20-newcomer-walk-2-2026-12-10/patches/fix-docs-r34.py:41` 原文就写的「下面」。

**R2（建议改，中等）第 8 步新示例的两行写法，整块粘贴时会把 key 亮在屏幕上并送进 history，和它自己的注释相反。** `scripts/dsbot-provision/README.md:199-200`：
```
read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY   # 粘完回车；key 不进 shell 历史
scripts/model-check.sh
```
我在伪终端里用 bash 5.2.21（本机 Ubuntu 24.04，`readlink /bin/sh` 是 dash）配一个桩 `model-check.sh`（只打印 key 的长度）试了五种粘法（脚本 `/tmp/r34-review/paste/paste_test.py`、`paste_test2.py`）：

| 用户怎么粘 | 结果 |
|---|---|
| 整块粘进来，**先回车**，再粘 key、回车 | 对：key 长度 26，脚本跑了，key 不上屏 |
| 整块粘进来，接着粘 key，再回车（Ubuntu 默认的括号粘贴） | **错**：key 明晃晃留在命令行上；回车只是把缓冲区交出去，`read` 静静等着，用户再回车 → 拿到空 key → 脚本带着空 key 跑 → 然后 key 被当成命令执行：`bash: DUMMY-KEY-…: command not found`（上屏、进 history） |
| 粘贴以击键方式到达（括号粘贴关着、部分终端 / 旧 tmux）：整块，再粘 key、回车 | **错**：`read` 把第二行 `scripts/model-check.sh` 当成 key（长度 22），脚本根本没跑；接着粘的 key 被当成命令执行，上屏、进 history |
| **单行写法**（新人原建议）：`read -rs …; export …; scripts/model-check.sh`，整行粘、回车、再粘 key | 对（长度 26） |
| 单行写法，击键方式：整行 + key + 回车 | 对（长度 26） |

建议：改回新人建议的单行写法（`read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh`），或至少写明「先只运行这一行，光标停住（不回显）后再粘 key、回车」。新人报告的建议本来就是单行（`report.md:185`），作者拆成了两行。
说明两点：① 第 2 步方法 B（教程 `scripts/dsbot-provision/README.md:83-84`）是同一个形状，同样的坑早就有，不是这一轮带进来的；② `read -s` 不是 POSIX：在这台机器的 `/bin/sh`（dash 0.5.12）下报 `read: Illegal option -s`，变量是空的；bash 下正常。代码块标的是 `sh`，Ubuntu 默认终端是 bash，所以能用，但别在 `sh` 里照抄。

**R3（必须改）work/LOG.md 漏了占位符。** `work/LOG.md:2777`：「输出在 m20 的 ¤pytest.txt¤）；¤bash scripts/tests/model_check_test.sh¤ pass=15 fail=0」——两对 ¤ 应是反引号（同一段上文用的是反引号）。渲染出来是两个 ¤ 字。证据目录的 `patches/*.py` 里 ¤ 是有意的代称，没问题；只有这一处漏进了正文。

**R4（必须改）两处说法过了头 / 过了期。**
- (a)「没有命令跑不通或路径不存在」（`docs/product/ACCEPTANCE.md:34`；同一句也在 PR 正文、提交说明、`work/LOG.md:2769`、m20 `README.md:3`）。事实是：一键块 ① 的 `"$APPIMAGE"` 这一行第一次就失败了（缺 FUSE，`report.md:25` 时间线自己写「失败：缺 FUSE」；`cmdlog.txt:14`），之后三次启动全是 `"$HOME/squashfs-root/AppRun" --remote-debugging-port=9333`（`cmdlog.txt:16,21,32`），**直接运行 AppImage 那条路这一遍一步都没走成**（`report.md:228`「没直接运行成功过 AppImage」）。教程排障表早就写了、新人照它走通了，这没问题；但 (i) ①④ 两行的字面命令这一遍没有被验证，(ii) m20 README 的「它证明不了什么」「没做的」（`README.md:7`、`:84-90`）都没写这条——m19 的「没做的」里是有的。建议 ACCEPTANCE §2 那条改成：「除了 ① 直接运行 AppImage 因缺 FUSE 失败（教程排障表第一行已写、照它解包后走通）之外，没有命令跑不通或路径不存在；这一遍全程用解包后的 AppRun 启动，直接运行 AppImage 的那条路没有走」，m20 README 的「没做的」补一条。
- (b) 同一条 AC-1 线上两处还是「一次」：`docs/product/ACCEPTANCE.md:32`「① 作者之外只走过这一次」；`work/p10-product-polish/PLAN.md:103` 同一行里前半句写「另一个『新人』…又走了一遍」、后半句还是「**真人**照文档走（现在只有子代理走过一次）」。都改成「两次」。

## 不阻塞的意见

- **N1「9 处」和自己的清单对不上。** PR 标题、提交说明、ACCEPTANCE:34、PLAN:103、RELEASE-NOTES:1 都说「11 条意见改了 9 处」，但 `docs-public/RELEASE-NOTES.md:4` 用分号列了 11 处之后写「共 9 处」；m20 `README.md:54-67` 的表 12 行里第 1–10 条都有改动（第 4 条只做了一半）。「9」只能读成「整条采纳的有 9 条」。建议写成「采纳了 9 条（第 4 条只做了一半），落到文字上是 11 处」之类。
- **N2 m20 README:3 的归类不对。**「它提了 11 条文档上的别扭（外加一条关于仓库的观感）」：报告第 4 节实际是 10 条【文档】+ 1 条【仓库·观感】（第 11 条）+ 1 条【工具】（第 12 条）。
- **N3 RELEASE-NOTES:8「缺 FUSE 时不用再翻排障表」说过头。** 两份 README 的 ① 那行只写了症状和「照教程排障表第一行解包后再跑」（`README.md:26`、`docs-public/README.md:25`），命令还得去排障表拿；而且「解包后再跑」有歧义——再跑 `"$APPIMAGE"` 还是同样的错。建议 README 写「解包后改用 `"$HOME/squashfs-root/AppRun"` 启动（见教程排障表第一行）」，RELEASE-NOTES 写「缺 FUSE 时当场知道去哪看」。
- **N4 测试对新写法的守卫比「守新改的写法」窄。** 我自己做了 17 项变异（`/tmp/r34-review/mutations-mine.txt`），11 项存活，其中和这一轮直接相关的：
  - 第 8 步示例只钉死了旧的那一行字面：只把第 8 步的 `read -rs` 改成 `read -r`（会回显）→ 不红；换成 `export DSH_LITELLM_API_KEY=sk-…` → 不红；删掉「key 不进 shell 历史」→ 不红。原因是断言 `"read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY" in s`（`newcomer_docs_test.py:196`）被第 2 步方法 B 的同一行满足了。
  - 这一轮新写的数字没人守：教程第四次记录的 14 分 49 秒 / 26 分 08 秒 / 约 8 分钟（`README.md:19`）、ACCEPTANCE AC-1 行的 26 分 08 秒、RELEASE-NOTES 的数字，改错都不红；ACCEPTANCE §2 的「这一遍没有验证到在设置里粘 key」删掉也不红。
  - 建议补三条：取第 8 步那个代码块本身断言两行原文；断言教程第四次记录含这三个数；断言 ACCEPTANCE §2 含「没有验证到」。
- **N5「不带 `--type=` 的那一个才是主进程」（`scripts/dsbot-provision/README.md:54`）：结论站得住，但 PR 里的证据只是新人的一句话。** `cmdlog.txt:18,31,65` 只记了命令，pgrep 的输出没有存档；m20 README:60「作者怎么核的」写的是「和解包目录里进程的命令行一致」，没有输出。我另外核了两处：① 上游桌面壳在 Linux 上用自带的普通 node 起引擎（参考仓 `repos/DS-Bot/app/src/host-process.mjs:9-13`、`:55-56`，0.3.8 版；本仓库 `scripts/dsbot-provision/runtime.sh:5` 的注释说 0.4.7 同样是「<自带 node> --expose-internals pnpm」），引擎的命令行里没有 `squashfs-root/dsbot`，不会被这条 pgrep 列出来，Chromium 的子进程都带 `--type=`，所以列出来的里面只有主进程不带；② 新人三次按这个判断 `kill -TERM`，12 秒内 7 个进程全退（`cmdlog.txt:19,32,67`）。建议把一份 `pgrep -af` 的输出（没有 key）收进 m20，或把上面这两处出处写进「作者怎么核的」。
- **N6 没存档的两个数。** m20 README:57「`~/.ds-bot/bot/ledger/` 里有 17 行」没有输出存档（`checks/verify-out.txt` 里没有这一项）。
- **N7 变异记录的小毛病。** `patches/mutation-r34.txt:2` 的「返修的改动还在工作区、没提交」是第 33 轮的原话；`mutate-r34.py:3` 的用法还写着 `/tmp/r33-newcomer/mutate-after.py`；记录末尾 `git status：'4'` 说明它是在只有 4 个文件改动的工作区上跑的（ACCEPTANCE、PLAN、LOG、RELEASE-NOTES 那时还没改），不是提交里的那棵树。我在 `fa64d6e3` 上重跑，53 项逐项一致（见 §3），所以不影响结论。
- **N8 ACCEPTANCE.md:54 写「wait_window_test.py 54 条」，:97 和实际收集都是 55 条。** 不是这一轮带进来的。
- **N9 PR 正文「文案和输出都和文档逐字一致」要打折。** 新人自己的第 8 条就是根 README ⑤ 的末行和实际差一个括号（已改）；「● Key set」「✓ Saved」两句这一遍没验证到。
- **N10 AC-1 行的「约 8 分钟耗在作者的界面上」（ACCEPTANCE.md:13）容易被读成产品的界面慢。** 建议写「耗在作者的界面操作工具上」。
- **N11 小的格式和措辞。** ACCEPTANCE.md:35-36 多了一个空行；教程:25 的下载命令里 `<上面的下载地址>` 是占位，照抄不能跑（全文的惯例如此，可以接受）；第 2 步方法 A（教程:75）仍然把 key 写在命令行里（`printf … '<你的 key>'`，会进 history），新人的第 1 条只覆盖了第 8 步——不是这一轮带进来的，可以下次一并处理。
- **N12 作者的按值查 key 没覆盖二进制文件。** `checks/verify2.sh:7-8` 用的是 `grep -rIlF`（-I 跳过二进制），所以「按值命中 0 个文件」不含 16 张 PNG；截图靠人眼看。我看了 8 张（shot1、2、3、4、8、10、15、16），没有 key、token 或个人信息。

## 1. PR 和文档里的说法是不是真的

对得上的：
- **14 分 49 秒** = 15:40:27（`cmdlog.txt:1`）→ 15:55:16 健康检查（`cmdlog.txt:34`）。**26 分 08 秒** = 15:40:27 → 16:06:35（`cmdlog.txt:65`）。起点取新人敲第一条命令，终点取「看到结果」那一步结束，都是保守取法（文件 16:06:06 前已落盘、Recorder-A 已回群）。
- clone 64 秒（15:40:59–15:42:03，`cmdlog.txt:2`）、下载 168 秒（15:43:49–15:46:37，`cmdlog.txt:8`）、首启 24 秒 / 退出 25 秒、安装 32 秒、粘 key 失败 3 分 41 秒、方法 B 41 秒、点 ＋ 4 分 38 秒、建成员 2 分 05 秒、建群 1 分 13 秒、派活 31 秒——逐项和 `report.md:17-43` 的时间线、m20 `README.md:22-41` 的表一致。
- **「约 8 分钟是工具」**：粘 key 3 分 41 秒 + 点 ＋ 4 分 38 秒 = 8 分 19 秒，已经够「约 8 分钟」；建成员那 2 分多钟里还有一部分也是工具（`report.md:190`）。这个数只少不多，说法成立。
- **「这一遍没有验证到在设置里粘 key」**：PR 正文、提交说明、ACCEPTANCE AC-1 行和 §2、RELEASE-NOTES:6、m20 README:5 和 :86、LOG:2771 都写了；证据是 `shots/shot1-3.png`（表单里 API key 是空的、写着 Needs an API key）和 `cmdlog.txt:24,26,28`（三次 `ui type "$K"` 都没打进去）。
- PLAN.md:103、RELEASE-NOTES:3、m20 README 的三个数和 report / cmdlog 一致。任务书和 m19 的只差目录名和一句「不看别的资料」（两份 `prompt.md` 做过 diff）。
- **323 passed in 185.87s** 有存档（`pytest.txt`，点数 72×4+35=323）；`model_check_test.sh pass=15 fail=0` 我自己跑的也是这个数。

过头或漏写的：R4(a)、R4(b)、N1、N2、N3、N9。

## 2. 9 处文档改动本身对不对

逐处（行号在 `scripts/dsbot-provision/README.md`，除非另说）：

1. **第 8 步示例（:199-200）**：和 `scripts/model-check.sh` 的用法一致（它只读环境变量 `DSH_LITELLM_API_KEY`，:30；`--base-url/--model/--no-chat` 是可选参数）；bash 下逐行能用。问题在粘贴方式，见 R2。
2. **「在本页后面的第 8 步」（:135）**：对，第 8 步在 :194。
3. **「SuperAgent 记账多半还是 0 条」（:149）**：**站得住**。面板读的是插件自己的两个接口 `/orchestrator/api/overview`（`flow.received` 就是「24 小时内记下的条数」）和 `/orchestrator/api/threads?filter=all&limit=8`（`app/superagent/src/dsbot-ui/ledger.ts:26-36`、`:97-101`）。插件那边，`app/superagent/src/sources/local.ts:71-91` 的 `watchLocalMaster` 监听所有会话的 `user/message`，但只有 `session.id === current`（主会话）的才交给 `receive`（:90），其它会话的只进补记缓冲（:91）、不切过去就永不入账。这一遍主会话是 `b9c8b0eb`（`logs/health-out.txt:6`；`checks/verify-out.txt:59` 它 0 次工具调用），派活发生在群会话 `05a017ab`（`verify-out.txt:56`，`delegate_work` 1 次）。所以 0 条是预期，「多半」留的余地也对（在 Chief 自己的对话里发过话就会有）。问题只是 R1 的「下面」。
4. **「不带 `--type=` 的那一个才是主进程」（:54）**：见 N5。没有把没查的东西写成事实——这句紧跟着还保留着「直接运行 AppImage 时主进程叫什么、怎么找，没有实测」。
5. **Create 按钮在首屏下面、回车也能建（:141）**：`shots/shot10.png`（1319×859 的窗口里表单到 Model 一栏就出屏，看不到 Create）和 `cmdlog.txt:56`（打名字直接回车就建成了）支持；措辞用了「窗口不够高时」，没有说死。
6. **菜单里另外两项（:141）、Everyone（:143）**：`shots/shot8.png` 里 New… 面板正好四项（Create new Bot / Create group chat / Add DSH Agent / Chief）；`shots/shot15.png` 的 @ 列表里有 Everyone（2 members）。文档只写「这一步用不到 / 不用点」，没有说它们是什么——没查的没写成事实，处理得当。
7. **两份 README 的一键块**：① 的 FUSE 半句（`README.md:26`、`docs-public/README.md:25`）见 N3；⑤ 的末行和 `scripts/health-check.sh:106` 逐字一致；主路径那一行（`README.md:32`、`docs-public/README.md:31`）指向的 5b 存在。
8. **下载命令（:25）、解包不刷屏（:221）**：`curl -L -o … <上面的下载地址>` 见 N11；`--appimage-extract > /dev/null` 对（文件名是打到标准输出的，错误仍在标准错误）。
9. **开头的「给维护者看的，可以跳过」（:6）**：位置对，在第一段引用块之前。第四次实测记录（:19）的数对。

没有发现被改坏的锚点：仓库里活着的文档没有按行号引用教程；「排障表第一行」「第 5b 步」「第 8 步」「自动更新一节」都指得到。

## 3. 测试守不守得住

- 我自己跑：`python3 -m pytest -q -p no:cacheprovider scripts/tests/newcomer_docs_test.py scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py` → **30 passed in 1.65s，退出码 0**（其中 newcomer_docs_test.py 14 条）；`bash scripts/tests/model_check_test.sh` → **pass=15 fail=0，退出码 0**。
- **H-138 属实，已改正。** `scripts/tests/newcomer_docs_test.py:227-232` 的 6 行断言现在在 `for rel in ("README.md", "docs-public/README.md")` 里面（8 个空格缩进）。三个旁证：`tdd-red-2.txt:71-74` 记录改文档前这条测试是在 `README.md` 上先红的（:230）；我只把根 README 的 ② 改一个字（B1），现在变红；我把这 6 行退回循环外再跑这一轮的 15 项（`/tmp/r34-review/h138-check.py`），恰好 3 项存活、都在根 README（A39、A41、A43），和 H-138 写的一样。
- **作者的变异记录可信。** `patches/mutation-r34.txt` 的 53 项我在 `fa64d6e3` 上原样重跑（`/tmp/r34-review/mutation-rerun.txt`）：53 项全部变红、0 存活、0 出错，逐项的「变红的是哪条」和记录完全一致，只有耗时不同。脚本本身防了自欺：每项都断言原文恰好出现一次、改完和原来不同（`mutate-r34.py:22`、`:138`），锚点找不到会直接出错而不是算作变红。A29 那项 pytest 是绿的、靠 `model_check_test.sh` 变红，记录里如实分开写了。
- **盲区**见 N4。我自己 17 项：变红 6（B1、B2、B3、B4、B9、B10），存活 11。每项按字节还原、sha256 一致，跑完 `git status --porcelain` 为空。

## 4. 计数和一致性

- `docs/product/AI-HALLUCINATION-LOG.md`：H-01 到 H-138 共 **138 行**、编号连续不重复；按转义竖线拆，**每行 8 格**（H-83 那行的 `||` 已转义）；按行数出来的五类 = 事实记错 18、结论下早了 20、判据写错 50、工具误用 47、误操作 3，**合计 138**，和第 13-19 行的汇总表一致。H-137（:165）归「工具误用」、H-138（:166）归「判据写错」，各加 1，对。版本行加了「第 34 轮两条」。
- **H-137 和事实一致**：`harness/ui-wrapper-as-run` 里写的是 `exec /usr/bin/node /tmp/r33-newcomer/bin/ui.mjs`（上一轮的目录）；`harness/ui.mjs-as-run` 的 sha256 和 m19 入库的 `harness/ui.mjs` 相同（0124a07f…）；`ui.mjs-fixed-but-not-wired` 只差第 33 行（`click-at` 取 `nums[2]`）。「多花约 8 分钟（4 分 38 秒 + 3 分 41 秒）」和报告一致。「冒烟只试了 --help 和 pages」没有存档，核不了。
- **H-138 和事实一致**：见 §3。
- `docs/product/KNOWN-ISSUES.md`：60 条（K-001 到 K-061，K-045 号空缺，原来如此），这一轮没有改它，也没有新的 K 条目（三件待办记在 LOG 里）；没有哪份活着的文档写它的条数。
- ACCEPTANCE.md:97 的 pytest 行：总数 **323**，逐文件列的 12 个数（24、41、10、8、10、14、5、9、8、6、4、55）和 `pytest --collect-only -q scripts/tests` **逐个一致**；剩下 6 个文件 129 条没列（dsbot_version 12、fresh_boot_evidence 63、install_record 18、main_path_evidence 17、product_docs_tables 11、profile_manifest_restore 8），加起来 323。另见 N8。
- `sha256sum -c`：m20 的 38 项全 OK（目录里 39 个文件，除了清单本身全覆盖）；m19 的 42 项全 OK，README 改过之后清单跟着更新了。
- 前后矛盾：R1、R4(b)、N1、N2；没发现别的。

## 5. 有没有不该进公开仓的东西

- 按模式扫了提交里 34 个文本文件（key / token 的常见前缀、JWT、私钥块、`Bearer`、`Authorization`、带 `token= / key= / sig=` 的地址、`DSH_LITELLM_API_KEY=` 后面跟值、`api_key=`、URL 里的用户名密码、非回环 IP、32 位以上的长十六进制、22 位以上的长串）：**没有命中**。命中的都是无害的：AppImage 的 sha256、插件源码摘要、`work/LOG.md:2449` 的测试夹具假值 `SECRETTOKEN123`（早就有）。带 token 的地址 0 个。
- `cmdlog.txt` 里 key 只以 `"$K"`、`$(tr -d … < key.txt)` 的形式出现，没有值；`report.md` 里没有。
- 截图我打开看了 8 张（shot1、2、3、4、8、10、15、16）：设置表单里 API key 是空的（占位文字 Paste the API key），群聊、New… 面板、@ 列表、Create Bot 表单，都没有 key、token、个人会话。界面里出现的路径都是 `/tmp/r34-newcomer/home/…`。
- 不算秘密但提一句：`checks/verify-out.txt:10-41` 的 `ls -la` 输出里有本机用户名，仓库里别处早就有。

## 6. 有没有带进新的错

有：R1（方向词）、R3（¤）、R4(b)（两处「一次」）；说法上过头：R4(a)、N3、N9；计数上对不上：N1、N2。其余 9 处文档改动的内容没有发现写错。

## 做了什么 / 没核对什么

做了：
- `git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r34-review fa64d6e3`；`gh pr view 64`；读了提交的全部 diff（非证据部分）和 m20 的 README、prompt、report、cmdlog、verify-out、tdd-red、pytest、logs、checks、harness、patches，以及 `ledger.ts`、`sources/local.ts`、`model-check.sh`、`health-check.sh`、`runtime.sh` 和参考仓 `repos/DS-Bot/app/src/host-process.mjs`（只读）。
- 跑了上面 §3、§4 的命令；变异：作者 53 项重跑、我的 17 项、H-138 复现；粘贴实验 5 种。
- 报告一开始就建，逐项更新。

没核对：
- 没跑全量 pytest（按规定）；「323 passed」只是核对了存档和收集条数。
- 没读 `/tmp/r34-newcomer`：所以没按值查 key，没复核 `bot/ledger` 的 17 行，没看 pgrep 的真实输出，没看 `app.log`、`extract.log`。
- 没启动 DS-Bot，没有界面上复核第 6、7 条（Create 按钮的位置、Everyone）；0.4.7 的 DS-Bot 源码没看，本地参考仓是 0.3.8。
- 16 张截图看了 8 张；m19 的证据只核了 SHA256SUMS 和任务书的 diff。
- GitHub 上 PR #64 的评审、复核状态没有看。

附：我留在 `/tmp/r34-review` 的东西：`mutations-mine.txt`、`mutate-mine.py`、`mutation-rerun.txt`、`mutate-rerun.py`、`h138-check.py`、`paste/`、`collect.txt`。
