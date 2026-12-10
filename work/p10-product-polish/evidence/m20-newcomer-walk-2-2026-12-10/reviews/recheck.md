# PR #64 返修复核报告（3100c9d7）

复核者：review-r34（只读）。2026-12-10。上一轮审查的原文在 m20 的 `reviews/review-1.md`（我的原件在 `/tmp/r34-review/review.md`）。

对象：分支 `p10-r34-newcomer2` → `main`，头提交 `3100c9d7`（父 `fa64d6e3`），基线 `e30948cd`。返修提交 31 个文件（+987 / −46），其中 9 个在证据目录之外：两份 README、更新说明、ACCEPTANCE、幻觉日志、教程、`newcomer_docs_test.py`、`work/LOG.md`、PLAN。产品代码和判据脚本没动。
**下面的行号都以 `3100c9d7` 为准**（在自建的只读 worktree `/tmp/bot-wt/r34-review` 里看，看完已删）。
没有碰 `/tmp/bot-wt/r34` 和 `/home/lingxufeng/bot` 的工作区；没有读 `/tmp/r34-newcomer`、`/tmp/r33-newcomer`、`/tmp/r34-run` 和任何凭证文件；没有启动 DS-Bot；没有 push、没有改 PR。为了核两处引用，只读了 `/home/lingxufeng/bot/repos/DS-Bot` 的 git 远端地址，并从上游公开仓取了 3 个文件（见 4.2）。

## 结论：通过（可以合）

- 上一轮 4 条必改（R1–R4）都改到位，我逐条对着原文和 m20 证据核过。
- 返修时新写的说法（AppRun 那句、单行写法、「主进程」的依据、「Everyone」、「10 条」、H-139 到 H-143）都和事实对得上；计数都对。
- 测试：三份 32 passed；收集到 325 条；`newcomer_docs_test.py` 16 条；两份变异记录我在 `3100c9d7` 上重跑，和记录逐行相同。
- 不阻塞的意见 8 条（M1–M8），都是一两句话的事。其中 **M2、M3 建议合并前顺手改**：M2 是证据页里两句没跟上的旧话，M3 是把「key 为什么会漏」的原因说偏了。

## 一、上一轮 R1–R4 改得怎么样

| 项 | 现在的写法 | 我怎么核的 |
|---|---|---|
| R1 方向写反 | 教程 `scripts/dsbot-provision/README.md:154`「走完上面这四步，那里多半还是 0 条」 | 5b 的四步在 `:146-149`，这句在后面的「三点说明」里，方向对了。测试 `scripts/tests/newcomer_docs_test.py:198-199` 钉住；我的变异 C19（「四步」→「三步」）变红 |
| R2 两行示例 | 第 8 步 `:203-205` 改成一行；第 2 步方法 B `:80-90` 也改成一行并写明怎么用；`:207` 加一段说明 | 见 4.1。照说明做两处都能用；不照说明做仍然会漏，有三句话把原因说偏了（M3，不阻塞） |
| R3 漏占位符 | `work/LOG.md:2777` 改回反引号 | 这几份文档里只剩 `docs/product/AI-HALLUCINATION-LOG.md:169` 一处 `，是 H-141 在说这个符号本身，应该留 |
| R4a「没有命令跑不通」 | `docs/product/ACCEPTANCE.md:13`、`:34`，`work/LOG.md:2769`，m20 `README.md:3` 和 `:88`，`docs-public/RELEASE-NOTES.md:3`、`:6`，教程 `:18`，PR 正文第 7 行 | 说法和 m20 证据一致：`cmdlog.txt:14` 第一次失败，`:16`、`:21`、`:32` 三次都是 `AppRun`；`report.md:25`、`:228`。`fa64d6e3` 的提交说明没改写，返修提交说明里明确更正了。m20 `README.md:80` 还有一句漏网（M2） |
| R4b「只走过一次」 | `docs/product/ACCEPTANCE.md:32`「只走过两次」；`work/p10-product-polish/PLAN.md:103`「只有子代理走过两次」 | 测试 `:273-277` 钉住；C13 变红 |

## 二、N1–N12 怎么处理的

- **N1、N2（计数）已改**：`docs/product/ACCEPTANCE.md:34`、`work/LOG.md:2771` 不再用「9 处」，改成「11 条意见里 10 条关于文档，都改了；另 1 条关于仓库的 `CLAUDE.md`」；m20 `README.md:3` 改成「12 条意见：10 条关于文档、1 条关于仓库、1 条关于作者的工具」。和我上一轮逐行对的表一致。m20 `README.md:53` 的小标题和 `:80` 的一格没跟上（M2）。
- **N3（「解包后再跑」）已改**：两份 README ① 和 `docs-public/RELEASE-NOTES.md:8`，见 4.3。
- **N4（守得窄）已改**：补两条测试（`scripts/tests/newcomer_docs_test.py:246`、`:265`），我的 17 项现在全部变红。
- **N5、N6（两个没存档的数）——这样处理可以**。家目录已删，数补不回来；m20 `README.md:61`、`:58` 和 `:88` 都写明了「当时读过、没有存档」，没有把它当成有据的数用。「主进程」那句的依据我另从上游源码核了，站得住（4.2）。
- **N7（变异记录表头）说清楚了旧的**（m20 `README.md:101`），但两份新记录的表头还是旧的（M7）。
- **N8、N9、N10、N12 已改**：`docs/product/ACCEPTANCE.md:53` 改成 55 条；`work/LOG.md:2769` 改成「安装器和健康检查的输出和文档逐字一致；根 README ⑤ 的末行差一个括号（它指出后已改）；「● Key set」「✓ Saved」两句这一遍没有验证到」，PR 正文里的「逐字一致」也删了；ACCEPTANCE `:13` 改成「耗在作者的界面操作工具上」；m20 `README.md:50` 写明 `grep -rIlF` 的 `-I` 跳过二进制、截图只靠人眼看。
- **N11（小项）改了一部分**：多出的空行删了。教程 :25 的 `<上面的下载地址>` 占位没动（无妨）。**第 2 步方法 A 没改，只在 `work/LOG.md:2785` 的末尾写了一句「没有改，记进待办」**——不在本 PR 范围里、新人也没提，不改可以接受；但「待办」里其实没有这一条，见 M5。

## 三、测试和变异记录

### 3.1 我自己跑的

- `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider scripts/tests/newcomer_docs_test.py scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py` → **32 passed in 1.67s**，退出码 0（16 + 11 + 5）。`newcomer_docs_test.py` 单独 `--collect-only`：**16 tests collected**。
- `pytest --collect-only scripts/tests`：**325 tests collected**。逐文件：auto_update_tool 10、dsbot_update 8、dsbot_version 12、evidence_checksums 5、fault_injection 9、fault_probe_quiet 10、fresh_boot_a10 4、fresh_boot_evidence 63、install_record 18、main_path_evidence 17、newcomer_docs 16、plugin_visibility 6、product_docs_tables 11、profile_manifest_restore 8、stored_key_walk 8、verdict_library 24、wait_window 55、xvfb_reap 41（合计 325）。`docs/product/ACCEPTANCE.md:96` 列的 12 个文件条数和总数 325 都对得上（那一行本来就只列其中 12 个文件）。
- `sha256sum -c`：m20 的 `SHA256SUMS` 56 条全部 OK（目录里除清单自身正好 56 个文件）；m19 的 42 条全部 OK。
- `bash scripts/tests/model_check_test.sh`：跑了三遍，**13/2、15/0、15/0**（pass/fail）。第一遍失败的两例都是「没有 `/models` 的网关」，脚本报 rc=2「[1/3 网关] 连不上」，即第二个假网关那一遍没起来（`scripts/tests/model_check_test.sh:9-10` 取了空闲端口后直接用 `PORT+1`，没检查它是否空闲；`:34-35` 等不到 `listening` 也照常往下跑）。这两份脚本从基线起没改，我上一遍在 `fa64d6e3` 上是 15/0，所以是这份测试自己偶发（当时机器负载 6 左右），和本 PR 无因（M6）。输出在 `/tmp/r34-review/modelcheck-rerun*.txt`。

### 3.2 两份变异记录可不可信（我在 `3100c9d7` 上重跑，两个脚本前后分开跑）

- `reviews/mutation-reviewer-rerun.txt`（我的 17 项）：`reviews/mutate-reviewer.py` 和我的原件逐字相同（diff 为空）；`reviews/mutate-reviewer-rerun.py` 只改了 B3、B5、B6、B7、B8、B15 六个锚点，都换成了返修后的原文，变异意图不变（B7 的锚点带换行，只会选中方法 B 那一行）。我把 `R` 指到自己的 worktree 重跑：**变红 17、存活 0**，去掉时间和表头后与记录逐行相同。
- `patches/mutation-r34b.txt`（作者的 62 项）：同样只改 `R` 重跑 `patches/mutate-r34.py`：**62 项全部变红、存活 0、出错 0**，规范化后与记录逐行相同。脚本对每项都断言「锚点恰好出现一次」（`mutate-r34.py:22`）和「变异确实改了文件」，没有空转的变异。
- 记录的表头写着「头提交 fa64d6e3」，因为是在提交前的工作区上跑的，末尾的 `git status` 行能看出当时有未提交改动（M7）。数字本身可信。
- 重跑后 `git status --porcelain` 为空。我的重跑输出：`/tmp/r34-review/rerun-17.txt`、`rerun-62.txt`。

### 3.3 我新做的 19 项变异（`/tmp/r34-review/mutate-mine2.py` → `mutations-mine2.txt`）

每项只动一个文件、跑三份测试、按字节还原并核对 sha256（19 项全部「还原后 sha256 一致」，结束时工作区干净）。**变红 9、存活 10。**

变红的 9 项：C2 根 README ①「排障表第一行」→「最后一行」；C4 第 8 步示例在同一块里拆成两行；C5 第 8 步 `read -rs` → `read -s`；C13 ACCEPTANCE「只走过两次」→「三次」；C14 教程记录「14 分 49 秒」→「59 秒」；C15「约 8 分钟」→「约 9 分钟」；C16 幻觉日志 H-139 改类别不动汇总数；C17「工具误用」汇总 49 → 50；C19 5b「走完上面这四步」→「三步」。两条新测试和幻觉日志计数测试都在干活。

存活的 10 项（都不阻塞，见 M1）：

| 项 | 弄坏的是什么 | 文件 |
|---|---|---|
| C1 | 根 README ① 删掉「（再跑这一行还是同样的错）」 | `README.md:26` |
| C3 | 教程第四次记录删掉「之后照排障表第一行用 AppRun 启动」 | `scripts/dsbot-provision/README.md:18` |
| C6 | 方法 B 删掉「不要和启动命令连着一起粘…」这句提醒 | `scripts/dsbot-provision/README.md:80` |
| C7 | 方法 B 说明去掉两个「回车」 | `scripts/dsbot-provision/README.md:80` |
| C8 | 方法 B 删掉「缺 FUSE 的机器改用 AppRun」 | `scripts/dsbot-provision/README.md:86` |
| C9 | 第 8 步删掉「这一行要整行一起粘，不要拆成两行…」整段 | `scripts/dsbot-provision/README.md:207` |
| C10 | ACCEPTANCE §2 删掉「唯一没走成的是一键块 ① 直接运行 AppImage…」 | `docs/product/ACCEPTANCE.md:34` |
| C11 | ACCEPTANCE AC-1 行删掉「一键块 ① 直接运行 AppImage 因缺 FUSE 没走成…」 | `docs/product/ACCEPTANCE.md:13` |
| C12 | RELEASE-NOTES 删掉「直接运行 AppImage 这条路这一遍也没有走成」 | `docs-public/RELEASE-NOTES.md:6` |
| C18 | 第 8 步代码块标记 `bash` 改成 `sh` | `scripts/dsbot-provision/README.md:203` |

## 四、新写和改掉的说法

### 4.1 单行写法能不能用（粘贴实验重做，bash 5.2.21 + 伪终端 + 桩 `scripts/model-check.sh`）

脚本 `/tmp/r34-review/paste3/paste_test5.py`，逐段时间线在 `paste3/paste-timeline.txt`。用的就是教程里现在的两行原文。括号粘贴按 Ubuntu 默认开着；从代码块复制整行时通常带换行。

| 做法 | 第 8 步单行 | 方法 B 单行 |
|---|---|---|
| 照说明：粘整行（带换行）→ 回车 → 光标停住 → 粘 key → 回车 | 桩脚本读到 26 个字符，子进程里也是 26；history 里只有示例那一行，没有 key | 变量 26 个字符，子进程里也是 26；history 里没有 key |
| 内容当击键到达：整行，接着 key、回车 | 正常，26 | 正常，26 |
| 不照说明：粘完整行不回车就粘 key，再回车 | key 当场显示在命令行上，随后 `bash: DUMMY-KEY-…: command not found`，history 里留下 key | 同样：key 显示出来、被当成命令执行、进 history |

- **照说明做，两处都能用**；单行写法确实比原来的两行强：两行时内容当击键到达，第二行 `scripts/model-check.sh` 会被 `read` 当成 key（上一轮 R3，长度 22），单行没有这个问题。
- **但「key 会留在命令行上、被当成命令执行」不是「拆成两行」造成的，而是「粘完不回车就粘 key」造成的**：一行写法照样漏；两行写法照「粘完整块 → 回车 → 再粘 key」做上一轮也是好的（S7）。见 M3。
- `read -rs` 不是 POSIX 的（dash 报 `Illegal option -s`，上一轮试过）；现在这一行标的是 `bash` 代码块，和它一致。
- 作者的重跑记录 `reviews/paste/paste-rerun.txt`：两个脚本和我的原件逐字相同，五项结果和我上一轮的一致。`tdd-red-3.txt` 是补了断言、还没改文档时跑的：两条新测试各红一处（第 8 步的块有两行；记录里没有「从开始做算」），14 passed，对得上。

### 4.2 「主进程」那句和「Everyone」那句的依据

- 「不带 `--type=` 的那一个才是主进程」（教程 `:54`，本轮没改字）。m20 `README.md:61` 新写的依据是「0.4.7 起引擎用的是另一条命令行（`src/main.mjs:899`、`:918`：`entry: join(here, 'host.mjs')`），里面没有 `squashfs-root/dsbot`」。本机没有 0.4.7 的源码（`repos/DS-Bot` 是 0.3.8），我从上游公开仓 `Fei2411/DS-Bot` 的 `v0.4.7` 标签取了原文核对：
  - `app/src/main.mjs:899` 是 `entry: join(here, 'host.mjs'),`，`:918` 是 `return new HostProcess({ entry: join(here, 'host.mjs'), …`，行号和引文都对。
  - `app/src/host-process.mjs:8-13`：`hostExecutable(runtimeDir, platform)` 在 linux 上返回 `join(runtimeDir, 'primary-runtime', 'dependencies', 'node', 'bin', 'node')`，其它平台才是 `process.execPath`；`:75` 用它 `spawn(…, ['--expose-internals', entry, pnpm], …)`。所以 Linux 上引擎的命令行以自带的 node 开头，不含 `squashfs-root/dsbot`，教程的 `pgrep -af 'squashfs-root/dsbo[t]'` 列不到它；列出来的只有 Electron 主进程和带 `--type=` 的 Chromium 子进程。**这句站得住。** 新人三次按它结束进程都是 12 秒退净（m20 `report.md:73`、`:104`、`:178`）。
  - 保留一点：上游标签下的源码和 AppImage 里的构建假设是同一份，我没有拆 AppImage 对。
- 「Everyone」：教程 5b 第 3 步仍只写「列表里还有一项 **Everyone**，这一步不用点」，没有把没查的东西写成事实。m20 `README.md:63` 新增的「在 0.4.7 的群聊代码里看到用户的 `@all` 是点名全体成员，`node_modules/ds-bot/src/host/groups.js:9`；列表里那一项是不是它，没有验证」——上游 `v0.4.7` 的 `ds-bot/src/host/groups.js:9` 原文是「`invite`: user message (`admin` mode / `everyone` ordered / user `@Name` or `@all`)」，引文属实，也如实写了没验证。

### 4.3 其余新写的说法

- **两份 README ①（`README.md:26`、`docs-public/README.md:25`）**「照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）」：和排障表第一行（教程 `:227`）一致——那一行写的是 `"$APPIMAGE" --appimage-extract > /dev/null` 之后用 `"$HOME/squashfs-root/AppRun"` 代替启动，安装器照旧带 `--appimage`。「再跑这一行还是同样的错」成立：缺 FUSE 不会自己好，新人这一遍就是第一次失败后三次都用 `AppRun`。安装器带 `--appimage` 在缺 FUSE 的机器上能用：`scripts/dsbot-provision/runtime.sh:122-124` 自己做 `--appimage-extract`，m20 的 `logs/provision-out.txt` 就是这么过的。
- **「没有一步要脱离文档」**（`docs/product/ACCEPTANCE.md:34`、`work/LOG.md:2769`、`docs-public/RELEASE-NOTES.md:3`、m20 `README.md:3`）：新人启动时加了 `--remote-debugging-port=9333`，文档没有这个参数，它自己在 `report.md:202` 写了是给 `ui` 工具用的。算工具需要，不算脱离文档。
- **「10 条文档意见都改了」**：m20 `README.md` 的表第 1–10 行都有改动，数对。其中第 4、10 条只改了一部分（表里写明了「编号没有统一」「拆分没有做」），所以是「每条都动过」，不是「每条都改完」（M8）。
- **幻觉日志 H-139 到 H-143 和事实一致**：
  - H-139（没有命令跑不通说过头）= R4a；H-140（方向词、9 处、12 条归类）= R1、N1、N2；H-141（两行示例、` 占位符）= R2、R3；H-142（断言守得窄，17 项存活 11 项）= N4。
  - H-143（两个变异脚本同时跑在同一个工作区上）：它说的两处残留对得上——「62 分 08 秒」是我的 B13，「预填」是作者脚本的第 A5 项（`patches/mutate-r34.py:34`、`:78`）；我的脚本确实不认参数、一跑就是整套。我按这些词在提交后的文档里搜了一遍（预填、62 分 08 秒、94 秒、18 分钟、20 分 08 秒、sk-FAKE、填进去），产品文档里没有残留；唯一一处「预填」在 `docs-public/RELEASE-NOTES.md:16`，是第 33 轮的原话「不是预填」，基线里就有。

## 五、有没有带进新的错；计数

- 幻觉日志：**143 行**（H-1 到 H-143 连续），**每行 8 格**；五类 事实记错 19 + 结论下早了 21 + 判据写错 51 + 工具误用 49 + 误操作 3 = 143，和汇总表（`:15-19`）一致；第 34 轮 7 条（H-137 到 H-143），和版本行的「第 34 轮七条」一致。五条新记录的类别和汇总数的增量一一对上。
- ACCEPTANCE 的 pytest 行（`:96`）：325 条、`newcomer_docs_test.py` 16 条，和 `--collect-only` 一致。KNOWN-ISSUES 60 条，本 PR 没动（K-045 缺号是原有的）。
- 新错没有发现；漏网的旧话两处（M2）、说法偏了三处（M3），列在下面。
- 锚点：除更新说明新一节的小标题（`docs-public/RELEASE-NOTES.md:1`）改了字、m20 `README.md` 多一节之外，没有动标题；仓里没有指向旧标题「又改了九处」的链接。新测试用「`### 8. `」「方法 B —— 」定位代码块，两处都唯一。

## 六、有没有不该进公开仓的东西

- 返修提交改动的 30 个文本文件按模式扫（sk-、ghp_、github_pat_、AKIA、xox、JWT、私钥块、Bearer、`key/token/password=` 赋值、带账号的地址、带 token 的地址参数）：命中 3 处，都不是真的——`work/LOG.md:2449` 的 `?token=SECRETT…` 是第 32 轮就有的测试替身；`reviews/mutate-reviewer.py:16` 的 `sk-FAKE…` 是我变异脚本里的假 key（提交说明里写了的那一处）；`reviews/paste/scripts/model-check.sh:3` 是桩脚本里的一句比较，误报。
- 没有新截图：`shots/` 还是那 16 张，哈希都在 `SHA256SUMS` 里、校验通过，内容上一轮看过 8 张。按值查 key 做不了（不许读那几个目录），m20 `README.md:50` 也写明了 `-I` 不查 PNG。

## 七、不阻塞的意见

**M1（建议补几句断言）新写的更正有一半没人守。** C10、C11、C12：`docs/product/ACCEPTANCE.md:13`、`:34` 和 `docs-public/RELEASE-NOTES.md:6` 里「直接运行 AppImage 没走成」的更正删掉不红——上一轮说过头的就是这几处；新测试（`scripts/tests/newcomer_docs_test.py:265` 起）只钉了 ACCEPTANCE 的「两次」和 RELEASE-NOTES 的两个用时。围着示例的三句说明（教程 `:80`、`:86`、`:207`）也没人守。

**M2（建议合并前改）m20 `README.md` 里两句旧话没跟上。**
- `:53` 小标题还是「它提的 11 条文档意见」，和 `:3` 新写的「12 条意见：10 条文档 + 1 条仓库 + 1 条工具」矛盾，改成「它提的 12 条意见」即可。
- `:80` 对比表那一格「10 条文档意见（另 1 条关于仓库），没有一条是命令跑不通」：它的第 3 条恰恰是「干净的 Ubuntu 24.04 上 `"$APPIMAGE"` 那行必然失败」。建议改成「没有一条是文档里的命令写错；缺 FUSE 那条 README 已指路」。
- `:70`「仍在 `newcomer_docs_test.py` 这 14 条里」是旧状态，后面才说补到 16 条，改成过去式。

**M3（建议合并前改）「key 为什么会漏」说偏了三处。** 实际原因是「粘完不回车就粘 key」，一行两行都一样（4.1 的 T3、U3）。
- 教程 `:207`「不要拆成两行…拆开的两行整块粘进来时，key 会留在命令行上、被当成命令执行」——建议改成「粘完这一行先回车，等光标停住再粘 key；不回车就粘 key，key 会留在命令行上、被当成命令执行」。单行真正的好处是「内容当击键到达时第二行不会被当成 key」，可以照这个写。
- 教程 `:80`「整块粘两行时，key 会留在命令行上、被当成命令执行」同理。
- `docs-public/RELEASE-NOTES.md:8`「改成了一行（整块粘贴也不会把 key 亮在屏幕上）」说过头了，PR 正文第 8、13 行也是这句。建议「照说明先回车再粘 key，就不会把 key 亮在屏幕上」。

**M4（措辞）「一键块 ①」这个叫法不准。** 新人走的是教程，不是根 README 的一键块；同一条命令在教程里是第 1 步的 ①（`:46`）。出现在 `docs/product/ACCEPTANCE.md:13`、`:34`，`docs-public/RELEASE-NOTES.md:3`，教程 `:18`，m20 `README.md:3`、`:88`，`work/LOG.md:2769`。另外「唯一没走成的一步」严格说也不止：在设置里粘 key 也没做成（各处另行写了「没验证到」），说「唯一没走成的命令」更准。

**M5（待办要落在清单上）方法 A 仍把 key 写在命令行里。** 教程 `:75` 标着「一次设好，推荐」，却让用户把 key 写进 `printf … '<你的 key>'`，会进 shell 历史——和新人第 1 条、和 R2 是同一类问题，而且在这条推荐路径上。本 PR 不改可以接受（不是本轮带进来的，改了也没人重走过）。但 `work/LOG.md:2785` 只写了「记进待办」，`work/HANDOFF.md`、PLAN、KNOWN-ISSUES、m20 `README.md` 的「没做的」里都没有这一条。建议开一张单，改法现成：先用 `read -rs DSH_LITELLM_API_KEY` 读进变量，再用 `printf 'DSH_LITELLM_API_KEY=%s\n' "$DSH_LITELLM_API_KEY"` 写文件。

**M6（和本 PR 无关）`scripts/tests/model_check_test.sh` 会偶发失败。** `:9-10` 取了空闲端口后直接用 `PORT+1` 当第二个假网关的端口，被占或起得慢时两例必红（3.1）。建议让假网关自己挑端口，或起不来就退出 2。

**M7（记录表头）两份新变异记录的表头是旧的。** `reviews/mutation-reviewer-rerun.txt:1`「头提交 fa64d6e3」，`patches/mutation-r34b.txt` 第 2 行「返修的改动还在工作区、没提交」——上一轮 N7 只说明了 `mutation-r34.txt` 的。下次在提交之后跑一遍，或在表头写明工作区状态。

**M8（小处）**
- `work/LOG.md:2785`「漏了 4 个 占位符」中间多一个空格（符号本身没写出来，H-141 里是写了的）。
- `docs-public/RELEASE-NOTES.md:1` 标题「照它提的 10 条文档意见都改了」多一个「照」字；`:4`「10 条」后面跟着 11 个分句（第 9 条有两处改动），容易再数岔。
- `docs/product/ACCEPTANCE.md:32`「走过两次，而且走的都是子代理…它读文档、点界面都靠工具，墙钟时间含它的思考」单复数不一致；`:34`「10 条关于文档，都改了」见 4.3。

## 我做了什么、没核对什么

做了：
- 自建只读 worktree `/tmp/bot-wt/r34-review`（`3100c9d7`），看完已删；全程只跑题目允许的命令。
- 读了返修提交的全部差异（9 个非证据文件逐行看；证据目录看 README、两份变异脚本和记录、粘贴实验、`tdd-red-3.txt`），PR 正文现稿（只按关键词搜了改动处），教程 `:42-60`、`:72-92`、`:199-210`、排障表第一行。
- 跑了三份 pytest、收集、`sha256sum -c`（m20、m19）、`model_check_test.sh` 三遍；重跑两份变异脚本；新做 19 项变异；重做粘贴实验 4 种序列，外加 4 个最小的行为探针。
- 数了幻觉日志、KNOWN-ISSUES；按模式扫了 30 个文本文件；从上游 `v0.4.7` 取了 `main.mjs`、`host-process.mjs`、`groups.js` 三个文件核对引用。

没核对：
- 没跑全量 pytest，也没跑 `xvfb_reap_test.py`、`wait_window_test.py`：「325 passed」是作者的说法，我只核到收集 325 条、其中 32 条通过。
- 没启动 DS-Bot，没拆 AppImage；上游 `v0.4.7` 标签和 AppImage 里的构建是否逐字相同，没有对。
- 没读 `/tmp/r34-newcomer` 等目录：按值查 key、`pgrep` 的真实输出、`bot/ledger` 的 17 行都核不了。
- `patches/fix-b/` 的六个补丁脚本没有重放（没有验证「在 `fa64d6e3` 上按顺序跑它们能否得到 `3100c9d7`」），我看的是提交后的差异。
- 截图没有重看（和上一轮相同，哈希没变）。
- 粘贴实验只做了 bash 5.2.21 和一种终端模拟；zsh、fish、别的终端、真桌面没试。
- PR 正文只搜了关键词，没有通读。
