# 更新说明

按主题记录 main 上的变化；逐条提交见 `CHANGELOG.md`（由 git log 生成）。

## 2026-12-10 · 判据脚本自己起的 Xvfb 会清掉；验收清单的汇总不再截出半个字符；故障注入的对照先等 home 安静

- **我们的（判据）**：上一节合并后回测查出三条，都在我们自己的测试脚本里，这一节都修了。K-058：五份判据脚本（安顿脚本、清单自己直接起界面的那一步、空闲观感、界面三处核对、故障注入）调启动器起出来的 Xvfb 以前不清，每跑一遍清单机器上多一个；现在清的那一下收成 `scripts/lib/xvfb.sh` 的一个函数，五处都接上，清单结尾多数一个 Xvfb、多出来就判不过。K-059：清单写汇总时按字节截 RESULT 行，截出过半个字符；现在按字符截。K-060（这一节重跑清单时才查出的）：故障注入判据的对照一步只等 Chief 空闲就发对照消息；worker 还在收上一份活时，它的回报会占掉 Chief 的下一轮，判据把那一轮当成了回答而误判。现在先等整个 home 安静（Chief 和别的 Bot 都没有在进行的一轮）。
- **证据**：`work/p10-product-polish/evidence/m17-xvfb-reap-2026-12-10/README.md`——13 项变异检查（目标测试都变红）；在本分支上重跑入库的验收清单两遍：`25d390b6` 上 13 步一致、第 10 步不一致（就是 K-060），`442f136b` 上 14 步一致，结束时应用 0、引擎 0、Xvfb 起跑 0 个结束 0 个。测试从 257 条增加到 273 条。这些都是主 agent 自己做的，没有第二家人复核过（见 work/LOG.md 第 32 轮）。
- **顺带查清的**：K-057（派活的消息紧跟在记忆更新通知后面时，Chief 偶尔不执行）的机制——通知是 DS-Bot 记忆模块排在用户消息前面的 user 角色消息，来源几乎都是「记忆复盘」（对话空闲 2 秒后跑一次），而且是攒着等下一轮，「等一等再发」没有用；0.4.9 没变。只读调查的报告在 `m18-k057-research-2026-12-10`。怎么处理还没定。
- **我们的更正**：AI 幻觉日志新增 H-107 到 H-111（共 111 条）——变异检查拆错了地方、清单在跑的时候又跑了一遍全量测试、补丁脚本连着两次犯同一个解包错、改脚本时只读了前 40 行就重写。
- **对你的影响**：产品行为没有变化；只是我们自己的验收脚本更干净、更不容易误判。

## 2026-12-09 · 等 DS-Bot 团队窗口的写法统一了：只认真正的团队窗口页

- **我们的（判据）**：DS-Bot 启动时先出一个壳窗口，两秒多以后团队窗口页才出现。以前几份判据等窗口的写法不一，有的是「调试口的列表里出现 127.0.0.1 就算到了」——列表里每一项的调试地址本来就有 127.0.0.1，壳窗口一出现就成立。现在收成一个函数 `scripts/lib/wait-window.sh`：只认「类型是 page、地址是 `http://127.0.0.1` 加可选的端口再加 `/`」；找不到这个函数就明确报错，不悄悄退回旧写法。起图形界面的四份 `gui-up.sh` 和干净安装实走都改用它。
- **证据**：启动后每 0.2 秒读一次调试口——壳窗口第 0.62 秒出现，团队窗口页第 2.83 秒才出现，旧写法会早 2.21 秒放行（第一版证据时的测量；返修第一轮重测是 0.29 秒 / 2.56 秒 / 早 2.27 秒，第二轮之后按验收清单重测是 0.28 秒 / 2.88 秒 / 早 2.60 秒，复验后的小修上又测是 0.29 秒 / 3.13 秒 / 早 2.84 秒，形状一致）。改完后两轮返修，七份判据（加上演示脚本、故障注入、启动时序采样）在 0.4.7 上按入库的验收清单重跑都通过（`work/p10-product-polish/evidence/m15-wait-window-2026-12-09/`）。
- **顺带修好一份**：界面三处核对的第 3 项（Bot 详情的预设下拉）这一轮复跑时点错了行——按文字找「File & shell」，点到的是侧栏里同名的会话行。现在只在设置窗的 Team 页里找那一行；装回修复之前的插件构建，三项都判不过（反例留着）。
- **我们的更正**：AI 幻觉日志新增 H-74 到 H-106（共 106 条）——留回退分支、命令写成字符串、把自己刚写错的坐标说成旧毛病、替换改坏表达式、反例的前提想错、重放时没照脚本的输入来、把旧截图当现状；独立审查之后又记四条：文档写了代码没做的事、读数和记录对不上、漏清点演示脚本、分类计数又数错一次；返修实走时又记四条：key 来源改来改去两个方向都只跑了一半、把命令行里带关键字的采样命令当成在跑的应用、两份判据在同一个 home 上并行、没干跑就把加了时限的探针放进判据（截图命令卡了 9 分钟）。整改复查和第二轮返修又记七条：缺库测试会杀掉别人的 Xvfb、替身没被认出来测试却全绿、留下十个替身进程、验收清单的排法和计数都错、读数又写错三处、故障注入只认探针的一种输出、安顿脚本截掉调用方的记录。
- **独立审查与返修**：这一节第一版合并之后才请只读审查子代理审，12 条意见（中 3、低 9），作者逐条复现属实，返修在下一个 PR：库找不到时启动器当场退出 2（以前照样起应用，再误报等不到窗口）；仓库默认取脚本所在的检出（以前写死开发机的主工作区）；等不到窗口时先关掉自己起的应用再退出 4；时限按墙钟算、参数不对立刻返回；演示脚本里两处旧写法一并改掉；测试从 7 条加到 39 条。返修后七份判据从返修分支实走都通过；启动时序重测：壳窗口第 0.29 秒、团队窗口页第 2.56 秒，旧写法会早 2.27 秒放行。
- **整改复查、验收与第二轮返修**：返修第一版（PR #59）又请了两个子代理：整改复查提 11 条（中 1、低 10），验收子代理把七份判据重跑 12 步，4 步不过。不过的原因查明两处：故障注入只认探针的一种输出（已改成两种都认）；fresh-boot 之后在同一个 home 上起了界面又很快退出两次，DS-Bot 就停下等人点 Continue，要求 worker 空闲的判据被拒（K-054、K-056）。返修第二轮加了「安顿 home」的脚本和入库的验收清单，在 2111bd37 上重跑，14 步都和期望一致；之后又补了一处（安顿脚本不再截掉调用方的记录），在 0f75a836 上重跑一遍，全部通过。三个子代理都走会话默认路由，是不是另一家厂商没有核实。带断网那一步的故障注入这两轮都没有重跑。
- **验收复验**：返修之后的验收子代理复验：通过（它自己把入库的验收清单从头跑了一遍，14 步都和期望一致；逐条核实两轮意见；做了三项变异检查）。它另提 9 条不阻塞的小问题：证据页三处说法和记录对不上（步数、演示脚本的退出码、重跑的提交号）、写死路径的行数漏数一处、安顿脚本在应用没退干净时仍退出 0、采样脚本在应用没启动时不做收尾（还留着一段死代码）、一条测试失败时不清理替身、崩溃恢复的提示没提安顿脚本。全部处理（改了行为的几处补了测试，做变异检查确认测试会变红；其中 3 条是证据页 README 的说法，随下一个提交改掉）；处理之后在 f5b9ed27 上又跑了一遍入库的验收清单，14 步都和期望一致。之后验收子代理又复验了一次：通过。它自己跑了测试和六项变异检查，核对了另一遍在 707b6720 上的清单记录（14 步都和期望一致；那一遍是它上一位跑的）。它提的 6 条不阻塞的小问题（两处旧的测试条数、提交归属写错、一处「没有改动」说得不严、两处措辞、一条测试失败时会留下 Xvfb）都已处理，其中加了一条测试守着 ACCEPTANCE 里 pytest 那一行的计数。
- **合并后回测**：PR #59 合并之后（3139bc12）从 main 把入库的验收清单又跑了一遍，14 步里 12 步一致。崩溃恢复、空闲观感两步没过，原因不在这次改动（合并没有碰产品代码），是 DS-Bot 的一个行为：派活的消息紧跟在一条「Memory update」通知后面送达时，Chief 偶尔把用户的指令当成通知里夹带的指令，不执行（K-057）；在同一个 home 上把两步重跑一遍都通过。真实使用里也可能遇到：记忆复盘刚存完东西时你发的消息，Chief 有可能回你「那不是你发的」，再说一遍就行。顺带查出我们自己的两处小毛病：清单跑完会留下一个 Xvfb（K-058），清单的汇总会截出半个字符（K-059），都还没修。证据在 `work/p10-product-polish/evidence/m16-post-merge-regression-2026-12-10/`。
- **对你的影响**：产品行为没有变化，只是我们自己的测试脚本更不容易连错页。

## 2026-12-09 · 侧栏里有了「SuperAgent 记账」面板：插件做的事看得见了

- **我们的（插件）**：按 DS-Bot 0.4.7 自己的界面插件约定（`package.json` 的 `dsBot.ui`）加了一个只读面板。侧栏最上面多一个「SuperAgent 记账」：显示 24 小时内记下的条数和最近记下的每一句；给 Chief 说一句话，几秒内条数多 1。不加工具、不改 Chief 的行为、不往对话里发东西。
- **为什么之前没有**：0.4.7 的窗口不是 DSH Web 的前端，我们给 DSH Web 写的面板在那里整块不会被加载——从 0.4.7 起一直是 0，不是被藏起来。
- **我们的（判据）**：`scripts/plugin-visibility-check.sh` 在真窗口里核对十条（条目、面板、改状态界面跟着变、观感）；`fresh-boot.sh` 加 A10 守着「插件声明了桌面入口」。
- **还没定的**：要不要再给 Chief 一小组兜底工具（默认关）。

## 2026-12-09 · 「在 DS-Bot 设置里粘 key」这条路有了能重放的判据

- **我们的（判据）**：新增 `scripts/stored-key-walk.sh`——照「一键开始」的顺序，从全新的 home 走一遍：不带环境变量首启 → 安装 → 在 DS-Bot 自己的设置里粘 key → 选模型 → 建成员、建群、派活、拿结果 → 两条验证命令 → 完全退出再启动 → 撤销接入 → 重新接入。DS-Bot 0.4.7 上 24 项通过；前提不成立时拒绝、不假通过。
- **我们的（共用的手）**：建成员那一步在 0.4.7 和 0.4.9 上都能用了（不再等「Profile updated」提示条，改成读状态核对职责）。
- **DS-Bot 的行为（不是缺陷）**：撤销接入只还原我们的配置，使用者的 Bot、会话、凭据都还在；Chief 选过的模型也还在，重新接入后直接可用。
- **我们的更正**：AI 幻觉日志新增 H-65 到 H-67（共 69 条）——改共用的手时删错一行、判据把撤销后的样子想错了、补丁脚本连出错。

## 2026-12-09 · 故障注入判据接到判定库：前提不成立不假通过，空的隔离 home 也能跑

范围：第 26 轮的提交。证据在 `work/p10-product-polish/evidence/m12-fault-injection-verdict-2026-12-09/`。

- 我们的（判据）：三种模型故障（网关停、key 错、断网）的界面反馈与恢复，现在由仓库的 `scripts/fault-injection.sh` 判定：参数、工具、key 逐项校验，前提不成立时退出码非零、最后一行 `RESULT: REFUSED …`；中途做不下去是 `ABORTED`、退出码 4；收尾一定跑（界面、引擎、转发、虚拟显示器都会清掉）。
- 我们的（判据）：隔离 home 是空的也能跑——先让 DS-Bot 自己首启一次，再装插件、给 Chief 选模型。带断网的整遍 13 项通过（网关停 17.1 秒出卡片；key 错立刻出卡片；断网 300.6 秒才出第一行重试提示，恢复后 4 秒自动回话）。
- DS-Bot 的（上游，我们不改）：网关停时 Chief 先重试 5 次（约 8 秒）才出「Could not reach the model service.」卡片；断网时 5 分钟才判一次超时（K-031，要不要改默认值待定）。
- 我们的（更正）：AI 幻觉日志新增 H-60 到 H-63（判据写错 3、工具误用 1）。
## 2026-12-09 · 评了上游 DS-Bot 0.4.9：现在不升基线；关自动更新的命令认得更新通道

范围：第 25 轮的提交。证据在 `work/p10-product-polish/evidence/m11-upstream-049-eval-2026-12-09/`。

- 我们的（评估）：在上游 DS-Bot 0.4.9 上跑了首启回归（PASS）、崩溃恢复（一遍 PASS、一遍 FAIL）、主路径（FAIL，停在建成员）；结论是**现在不升基线**，等用户定。原因写在已知缺陷 K-051、K-052。
- 我们的（安装器）：`scripts/dsbot-provision/auto-update.sh` 认得 0.4.9 新增的更新通道（`channel`：stable / alpha）——改 autoUpdate 时保留它；通道的值不是这两个、或文件里还有别的键时照旧不动它。
- 我们的（实走脚本）：演示脚本和安装实走脚本不再把 AppImage 的文件名写死成 0.4.7，sha256 按文件名取；给别的文件名会说明不认识。
- DS-Bot 的（上游，我们不改）：0.4.9 去掉了暂停确认卡片。它的后果（被打断的委派在界面上看不见、也续不上）记在 K-051。

## 2026-12-09 · 一条命令关掉 DS-Bot 的自动更新；被换过版本时安装器说清楚

范围：第 24 轮的提交。证据在 `work/p10-product-polish/evidence/m10-auto-update-trap-2026-12-09/`。

- 我们的（安装器）：新增 `scripts/dsbot-provision/auto-update.sh status|off|on [<home>]`——只写 DS-Bot 的一个设置文件（与 DS-Bot 自己写的格式相同），DS-Bot 正在这个 home 上运行时拒绝改，文件里有别的内容时不覆盖。
- 我们的（安装器）：`--appimage` 指的文件不存在、同一目录里又有别的 DS-Bot AppImage 时，说明多半是被自动更新换了版本，并给出两条出路（留在验证过的版本 / 试新版本）。
- 我们的（教程）：第 1 步之前加「先关掉自动更新」这一条命令；根 README 一键开始加第 ⓪ 行；6b 和排障表相应改写。原因：装了 FUSE 的机器上，第 ① 步首启后退出时 DS-Bot 已经把 AppImage 换成了没验证过的版本，第 ③ 步的文件就没了。
- DS-Bot 的（上游，我们不改）：自动更新本身——直接运行 AppImage 时自动下载、退出时换上；解包后用 AppRun 启动只弹更新框。
- 我们的（证据）：21 个证据目录的 SHA256SUMS 由单测守着（`scripts/tests/evidence_checksums_test.py`）；9 份不准的按现在的文件重新生成，新旧差别见 `work/p10-product-polish/evidence/SHA256SUMS-2026-12-09-regenerated.md`。

## 2026-12-09 · 第一次上手：不用配环境变量也能装；自动更新说清楚

范围：第 23 轮的提交。证据在 `work/p10-product-polish/evidence/m9-first-run-2026-12-09/`。判据脚本的修复（第 21 轮）写在本页安装器一节。

### key 可以直接粘在 DS-Bot 的设置里

- 教程第 2 步原来只有「环境变量」一种给法。实测 DS-Bot 0.4.7 自己就能存这把 key：Settings → Models → LiteLLM (local) → API key，不用重启。教程把它列为第一种给法，根 README 和安装器结尾同步改。
- `scripts/model-check.sh`：环境里没有 key 时读 DS-Bot 存的那条（`~/.ds-bot/.credentials.yaml`，不打印）；[1/3 网关] 对 401 / 500 多一句解释。用例 15 条。
- 这条路（不带环境变量、另起一个网关、模型名不是默认的）从空 home 走到第 5 步、主路径通过（K-016、K-017 转已修）。

### 自动更新：DS-Bot 会自己换版本（K-048）

- 查清并实测：直接运行 AppImage 时第一次启动后约 15 秒自动下载新版本、退出时换上（0.4.7 → 0.4.9，原文件被删）；解包后用 AppRun 启动只弹更新框、不换。
- 安装器结尾多一行 `update:`，`scripts/health-check.sh` 多一行 `[更新]`：已下载了没验证过的版本时提醒。只提醒、不拦。读法在 `scripts/lib/dsbot_update.sh`。
- 教程新增 6b「自动更新」：第一次启动前关、下载后关、已被换三种情况。
- 没做：安装器替用户关掉它（改的是 DS-Bot 的偏好文件，待你拍板）。

## 2026-12-08 · 基座换到 DS-Bot 0.4.7；权限与安装器修复

范围：自 `cbcb8dc2`（2026-12-08，上次推送）以来的提交。证据在 `work/p10-product-polish/evidence/`。

### 基座（Linux 桌面，DS-Bot 0.4.7 AppImage）

- 实证的基座从 DS-Bot 0.3.8 换到 0.4.7（上游 2026-12-04 发布，仓库已迁到 Fei-Craft/DS-Bot）。安装器、撤销、健康检查在 0.4.7 上原样可用；装好插件的 0.3.8 数据目录不重跑安装器、直接用 0.4.7 启动也通过（插件、模型路由、Chief 选过的模型都保留）。
- `health-check.sh` 取 web 端口改为多候选取：0.4.x 不再在日志里打印 `dsh web` 行，端口改从数据目录里的 `host-port.json` 取。

### 插件不再放宽会话权限

- 此前插件把 Chief（和它建的 worker）会话设成 `danger-full-access`：工作区外写文件不提示。现在插件不给任何会话设权限，跟 DS-Bot 的 profile 默认走（工作区内可写、其余先问）；旧数据目录升级后自动收回。
- `/orchestrator/api/state` 多一栏 `permissions`（每个会话的沙箱模式与审批策略）；`health-check.sh` 多一行 `[5/5 权限]`，Chief 会话的权限不等于 profile 默认时不算健康。

### 安装器

- 修复「重跑安装器不更新已装插件」：源码重新构建后重跑 `provision.sh`，此前输出打了 installed、装进去的还是旧构建。现在每次重装都把已装目录整个换成源码副本并核对摘要；装好的文件被删改过也会重装。
- 安装器结尾先讲 `DSH_LITELLM_API_KEY`；当前终端里没有这个变量时多一行提示。
- 修复「撤销后 `package.json` 与接入前不逐字节相同」（2026-12-09）：`pnpm remove` 会把 DS-Bot 首启写下的空 `dependencies` 键整个删掉。现在第一次接入时把 `package.json` 原件备份成 `package.json.pre-hivebot`，撤销时只要文件里除我们加的两处外没变，就逐字节放回；你接入后改过别的条目则保留现在的文件并留档。Windows 增强包不走 pnpm，没有这个问题。判据与对照见 `work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/`。
- 已修（2026-12-09）：撤销后 `.ds-bot` 里留着插件自建会话文件的问题（K-040，见下面「Chief 会话不再被插件接管」一节）。撤销后整个 `.ds-bot` 与接入前逐字节相同（AC-6）。
- 教程照着实走改了五处（2026-12-09）：第 1 步写明 Linux 上怎么才算完全退出——关窗口不算，要点托盘菜单的 Quit DS Bot；看不到托盘图标时怎么结束进程（K-042）。缺 FUSE 挪到排障第一行，写清 Ubuntu 24.04 的包名是 `libfuse2t64`，以及在下载目录里解包的办法。sha256 在下载目录里核对；隐私框点 Turn all off 就关，不用再点 Continue；更新框的版本号不再写死。实走记录在 `work/p10-product-polish/evidence/m1-clean-install-2026-12-09/`（两次通过，从 clone 到 SuperAgent 就绪 142 秒）。
- 教程加了第 5b 节「走一遍主路径」（2026-12-09）：建成员、建群、用成员选择器提及 Chief 派活、到团队工作区看结果——界面上在哪一点、哪一步要等一下，都按 DS-Bot 0.4.7 实测写了；自动走这条路的脚本三次通过（`work/p10-product-polish/evidence/m1-main-path-2026-12-09/`）。这一段里 Hivebot 的插件不做任何事，派活和写文件是 DS-Bot 自己的 Chief 和 TEAM_TOOLS。

### Windows 增强包（按 DS-Bot 0.4.7 重做；Windows 真机实测还没做）

- 增强包换成 DS-Bot 0.4.7 的官方安装器（sha256 钉死）。旧包按 0.3.8 制作，替 DS-Bot 预建 profile 时写的是 0.3.8 的清单（含 0.4.x 已经没有的 `@deepseek-ai/dsh-web-app`，缺 `dsbot-engine`），不能用于 0.4.7。
- 安装、合并、撤销改成和 Linux 同一套语义：`install.ps1` 不再整份覆盖 `cordis.patch.yml`，只并入安装器管的三项（与 Linux 同一个 `patch-merge.mjs`），第一次接入时备份原文件；DS-Bot 正在运行时拒绝执行；新增 `uninstall.ps1`（只摘安装器写的条目，没改过配置时逐字节还原；`-PurgeState`、`-PurgeKey`）。
- 合并配置要用 DS-Bot 自带的运行环境：Windows 上让 `DS Bot.exe` 以 Node 模式跑（DS-Bot 自己也是这样跑引擎的），安装目录自动找（注册表的卸载项、默认位置），找不到时用 `-InstallDir` 或 `-NodeExe` 指定；找不到就停下，不覆盖配置。
- 验证：`scripts/win-package/verify-overlay-linux.sh` 在 Linux 上用 pwsh 跑包里的真脚本，逐项断言安装、幂等、条目级合并、撤销（含逐字节还原）、运行中拒绝、找不到运行环境时停下、撤销后引擎回到未接入，并在 DS-Bot 0.4.7 上起引擎确认插件激活。
- 没做的：0.4.7 包在 Windows 真机上还没实测（上一版 0.3.8 包 2026-11-22 实测过一次）；注册表找安装目录、`DS Bot.exe` 以 Node 模式跑合并脚本这两处只有到真机上才能验。

### 启动后立刻绑到 Chief；升级后遗留的评估立刻重判

- 「没启动过就装」的首启（Windows 一键流程就是先装增强包、再第一次启动 DS-Bot），DS-Bot 在引擎起来约 1.6 秒后才建 `bot/` 目录，插件这时还监听不上，此前只能等 60 秒巡检再补：Chief 出现后插件最长 60 秒绑不到它（实测 57.8 秒），期间 `health-check.sh` 报「绑定漂移」。现在装不上时每 250 毫秒重试，实测 Chief 出现后 259 毫秒绑上。先启动一次再装的 Linux 流程本来就快，不受影响。
- `health-check.sh` 的绑定读数改为最多等 10 秒，并且按 Chief 当前的会话段比：它自己问 Chief 的那一下才让 DS-Bot 生成 Chief，立刻读会把几百毫秒报成漂移；Chief 换过一段（`/new-part`）之后此前永远报漂移。
- 升级或崩溃后重启时，上一进程留下的「进行中评估」此前要等它的 120 秒截止时间才重判，其间同一会话的新消息在插件库里只能排队。评估跑在内存里，重启后没人会再给它结论，所以现在插件启动时直接重排（不算超时）。实测旧版本留下的评估 44 毫秒重判完；不带这项改动的构建是 105.9 秒。

### 插件在界面上的样子

- 插件自带的两个 Agent preset（「dsh-superagent 执行器」「dsh-superagent 主 Session」）此前出现在 Settings → Agent presets 和每个 Bot 的 Agent preset 下拉里，选了会让 Bot 失去 DS-Bot 的原生工具。DS-Bot 0.4.7 的预设登记处没有「内部、别列出」的标记，所以插件启动时把登记处的列表换成滤掉这两个的版本；会话照常按 id 领用预设。登记处不让改时插件退回原样（界面照旧列出），`fresh-boot.sh` 的 A8 会报。
- 插件在 Plugins 页的名字是 SuperAgent，描述改成它现在做的事；此前写的是「监听一个 GitHub 仓库……」。
- `health-check.sh` 的 `[1/4 引擎] processes=N` 只数监听选中端口的进程；此前数的是全机的引擎，机器上还有别的 DS-Bot 时读数偏大。
- 已知：上游出了新版本时（2026-12-08 发布 0.4.8），0.4.7 每次启动都会弹更新对话框，点 Not now 只关这一次。演示和走查脚本要把它点掉。

### 模型出故障时界面怎么说（实测）；新增 model-check

- 实测（DS-Bot 0.4.7，Linux 图形界面；判据脚本能重放，见 `work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/`）：
  - 网关停：发消息后约 20 秒出现「Could not reach the model service.」和 Retry 按钮，Chief 停下来等你；网关恢复后点 Retry，6 秒回话，不用重启。
  - key 错：1 秒左右出现「LiteLLM (local) refused this request (400). No connected db.」。这句是网关的原话，实际意思是 key 不对；改对 key、重启 DS-Bot 后点 Retry，5 秒回话。
  - 断网（请求没有回音）：头像旁只有计时，每 5 分钟才判一次超时并显示「Retried (n/5)」，最多 5 次；网络恢复后自动接上（实测 4 秒回话），也可以随时点停止。
  - DS-Bot 版本和装插件时不同：在 0.4.7 上装好的数据目录用 0.3.8 的引擎启动，健康检查全绿。
- 新增 `scripts/model-check.sh`：一条命令分清「网关连不上 / 没有 key / key 不对 / 网关上没有这个模型」，最后真发一句话。只读，key 不打印。用例 `scripts/tests/model_check_test.sh`（10 条，用假网关，不碰真实网关和真实 home）。
- 教程新增第 8 步「发了消息没回：先分清是哪一种」，排障表补三行；写明 `streamIdleTimeoutMs`（断网时多久判超时）的改法与代价——默认值没有改。

### 回归

- `fresh-boot.sh` 新增 A1.6（源码重建后重装，已装文件必须跟着变）、A5（Chief 会话权限等于 profile 默认）与 A8（插件自己的预设不出现在预设列表里）。
- `scripts/tests/model_check_test.sh`：`model-check.sh` 的 10 条用例（假网关按 key 给不同回答）。
- A2.5 现在从 Chief 出现起计时，超过 10 秒没绑上判失败；每次回归都在装完增强包后、启动引擎前删掉 `bot/`，按「先装后首启」的时序跑。
- `fresh-boot.sh` 新增 A1.7（安装记录写了装的时候的 DS-Bot 版本）与 A1.8（没验证过的版本被拦下、什么都不动；`--allow-unverified` 才照装并如实记成 unverified）；`scripts/tests/install_record_test.py`、`dsbot_version_test.py` 共 30 条。`health-check.sh` 多了第一行 `[0/5 版本]`。Windows 等价验证新增 W6b、W6c（版本门槛两条路径）。
- `fresh-boot.sh` 的 A4-worker 判失败时现在会保留现场（会话记录存到试验目录的 `a4-fail-scenes/`），并逐会话打印原因（`scripts/fresh_boot_evidence.py --a4-trace`：counted / orchestration-in-session / not-recognized / no-marker-call），不再只能重跑碰运气；`scripts/tests/fresh_boot_evidence_test.py` 多 6 条。2026-12-08 在 0.4.7 上连跑 12 次全过（每次 91 到 137 秒），此前那次偶发失败没有复现（K-019 仍未关）。
- 崩溃恢复和「等后台任务」两份图形界面判据加了和 `fresh-boot.sh` 相同的基线守卫：第一行写明被测的 DS-Bot 版本，不是基线就拒绝出结论；两份都在 DS-Bot 0.4.7 上重跑通过，留了带版本行的输出。
- 同一次顺带修了这两份判据的四处毛病，都是这轮重跑时自己撞上的：**中途被中止时会按「不通过数是 0」打出 RESULT: PASS**（现在没跑完只报 ABORTED、退出码 2，中止路径实测过）；探针打印完不退出，每次调用拖到 120 秒；引擎刚重启那一两秒读状态会抛错、判据立刻判失败；按侧栏文字猜 Bot 在不在干活（现在看 DS-Bot 自己写在按钮上的标记：`aria-label` 里的 Working、以「…」结尾的状态行，只在英文界面下验过）。
- 崩溃恢复判据现在认两种恢复形态，两种都实测到过：引擎被杀时正有工具调用在跑，Try again 后这条委派暂停、等人点 Continue（`interrupted_tools`）；没有工具调用在跑时，worker 自己开了新一轮接着干。判据对暂停的形态还要求界面上看得到带 Continue 的卡片（状态里有、屏幕上还是启动画面的情况出现过，所以等卡片出现再等 5 秒才截图）。完成标准里「引擎崩溃后能自动恢复」按哪种说法验收，仍待定。
- `fresh-boot.sh` 新增 A9：插件没有在 DS-Bot 的会话库里自建主会话（Chief 出现前的那段空窗里也不建）。旧插件在 DS-Bot 0.4.7 上必红（会话库里多一个空的 `orchestrator-…` 会话、工作区登记里多一条），新插件通过。

### Chief 会话不再被插件接管；本地消息只记账

- 实测（DS-Bot 0.4.7）：引擎重启后，插件把 Chief 当成自己的 orchestrator 装饰——Chief 实际用的系统提示从 19.8K 字的原生内容（人设、Bot team 怎么协作）换成 41.9K 字的插件提示，`bash`、`write`、`edit`、`web_search`、`schedule_*` 等 16 个工具被收走，另挂上 14 个 `orchestrator_*` 工具。现在插件不装饰 DS-Bot 的主会话：不换提示、不收工具、不种模型、不改预设。
- 你在 Chief 对话里发的消息，此前被当成给 SuperAgent 的指令：首条消息就让插件往 Chief 会话里投一张 candidate 卡。现在只记账（插件库里留一条 `ignore / watchOnly` 的判定），不评估、不开工单、不投卡片，和评估模式无关。
- 开工单、派 worker 的那套只在独立部署（钉 `masterSessionId`、主会话就是插件自己的会话）时生效，行为不变。
- `fresh-boot.sh` 新增 A6（不回灌：会话文件和插件自己的库两头查）与 A7（重启后读 Chief 实际用的系统提示和工具清单）；A5 同时断言插件没装饰 Chief。
- 接入 DS-Bot 时插件不再自建「兜底主会话」（第 17 轮，K-040）。此前引擎起来后的头一两秒 DS-Bot 还没建好 Chief，插件趁这段在自己的状态目录里建了一个空的编排会话，Chief 出现后改绑过去，空会话却一直留在 DS-Bot 的会话库和工作区登记里，撤销接入后也在。现在配了发现目录就等 Chief 出现再绑；独立部署不受影响。撤销接入后整个 `.ds-bot` 与接入前逐字节相同（AC-6 判据的 R3b 开始计分）。已经用旧插件接入过的目录里那个空会话不会自动清。

### 已知限制

- 在 DS-Bot 里 SuperAgent 不会自己开工单。要不要给 Chief 一个「点名让 SuperAgent 兜底」的入口，还没有定。

### 引擎崩溃后的恢复步骤（实测、文档与判据）

- 实测（DS-Bot 0.4.7，Linux 图形界面）：引擎在 worker 干活途中被强制结束后，DS-Bot 不会自己重启，启动窗口给出「The local engine stopped … Try again」；点 Try again 后引擎约 2 秒回来，Chief、Bot、对话都不丢；干到一半的委派变成「Paused delegation … Paused for your decision」卡片，要点 Continue 才接着做（实测 16 到 76 秒后结果文件落盘并汇报）。恢复后插件仍绑在 Chief 当前会话段上，权限和预设的读数不变。
- 文档：安装器 README 新增第 7 步「引擎崩溃或被强制退出之后」；已知缺陷清单新增 K-029（上游的设计，演示时要有说法），K-023 改写（`/new-part` 只在 Bot 空闲时可用）。
- 判据：`work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh` 在图形界面里把这条路径自动走一遍，2026-12-08 在 0.4.7 上通过（C1 到 C7 与收尾全过；C8 的「忙时被拒」那次没碰上，探针随后单独验过）。
- 复核了一条第 10 轮的疑点（Bot 等后台任务时像不像卡住）：不像。worker 等后台任务时侧栏写「On it…」，它的会话页有带计时的状态行和停止键；Chief 派完活自己的页面是空闲的样子，留有委派标记和说明。判据 `work/p10-product-polish/evidence/m2-idle-look-2026-12-08/scripts/idle-look-check.sh`，2026-12-08 在 0.4.7 图形界面上通过（L1 到 L5 与收尾），说明和截图见同目录 README。状态接口的 `activity` 不能当判据（K-036）。

### 连续 20 个主路径单元：不卡死、不丢状态（实测）

2026-12-08 在无界面引擎（DS-Bot 0.4.7）上连跑 20 个「向 Chief 发一句话 → 派给 worker → 结果文件落盘」单元，中间 1 次正常退出、2 次引擎崩溃、3 次会话段轮转，全部通过。20 份结果文件都是 worker 写的；Bot 名单不变；插件每次轮转后约 0.5 秒绑到 Chief 的新会话，权限始终是 profile 默认，只记账不开工单、不往对话里插话；`bot/state.json` 只从 2.1K 字节涨到 3.1K。

两种恢复形态：**正常退出**后 worker 自己接着干，不要人点（实测重开后 77 秒结果落盘）；**崩溃**后出一条暂停的委派，要点 Continue（点完 55 到 61 秒落盘）。两种都是把这件活从头再做一遍。

判据与证据：`work/p10-product-polish/evidence/m3-soak-20-2026-12-08/`。

### 安装器的版本门槛与安装记录

- 安装器动手之前先读 DS-Bot 的版本。不在验证过的清单里（`scripts/dsbot-provision/verified-versions.txt`，现在是 0.3.8、0.4.7）就停下、什么都不动，并给出两条路：加 `--allow-unverified` 照装，或换用验证过的版本。读不到版本时（没带 `--appimage` / `--app-dir`，也没有正在运行的引擎）如实写「这次不核对」。
- 装完把「装的时候 DS-Bot 是哪个版本、验证过没有、什么时候装的」记进 profile 的 `.hivebot-install.json`。`scripts/health-check.sh` 第一行 `[0/5 版本]` 拿它和正在运行的版本比：不一致时在 RESULT 后面提醒（其余读数正常时退出码不变）。撤销时记录一并删掉。
- Windows 增强包同一套语义：包里带同一份清单，开关是 `-AllowUnverified`，`install.ps1` 写、`uninstall.ps1` 删同一个记录文件。
- 实测（DS-Bot 0.4.7，证据 `work/p10-product-polish/evidence/m1-version-gate-2026-12-08/`）：假的 9.9.9 被拦下，数据目录 850 多个文件前后逐字节相同；放行后记录如实写成 unverified；0.4.7 上装好的目录用 0.3.8 引擎启动，健康检查第一行报不一致、其余读数全绿。
- **更正**：`fresh-boot.sh` 现在只认当前基线版本，试验目录里不是它就直接判失败（第一行和最后一行都写明版本）。加这一条时发现，第 7 到 10 轮各自合并后的 fresh-boot 回测实际跑在 DS-Bot 0.3.8 的引擎上（本机默认试验目录里是 0.3.8 的解包目录，输出里没写版本），那六份证据已改名为 `-038.txt` 并更正。那些轮次的改动在 0.4.7 上的其它证据不受影响；0.4.7 上完整的 fresh-boot 在 main=037bcece 和 main=e6fb0872 各通过一次。

### 判据脚本不再假通过（第 21 轮）

- 已知缺陷 K-046：判据脚本在前提不成立时可能打出通过或退出码 0。独立调查（只读源码）指出 4 处；实测确认 2 处（`main-path-walk.sh` 缺 key、多一个参数都是退出码 0）。
- 新增共用判定库 `scripts/lib/verdict.sh`：RESULT 行、EXIT trap 和最终退出码只由它出；默认状态是「没结论」，只有走到最后、失败数 0、必需检查都有结论才是 `RESULT: PASS`；前提不成立打 `RESULT: REFUSED` 并保留退出码；找不到判定库就立刻退出。
- `scripts/demo/demo-run.sh`、`main-path-walk.sh`、`crash-recovery-check.sh` 已接入；最后一行的形状相应变成 `RESULT: PASS on DS-Bot <版本> × N（repo …）`。其余七份判据脚本还没接入（清单见证据 README）。
- `version-gate-check.sh` 不带参数或试验目录不存在时，原来会带着空路径继续跑（建、删根目录下的名字，并在默认的试验目录上真跑一遍回归）；已加守卫。
- 单测新增 `scripts/tests/verdict_library_test.py`（24 条，pytest 现在 151 条）；证据在 `work/p10-product-polish/evidence/m7-verdict-2026-12-09/`。另外修了一处同类的毛病：几份判据按「命令行里含有某段字」认应用进程，外壳的命令行里带着这段字时会被数成没退干净的应用（白等 20 到 45 秒、退出码还是 0 之外还可能误报）；现在看命令行的开头。没有独立审查。
- 另有上游 DS-Bot 0.4.9 的只读预评（`evidence/m8-upstream-049-2026-12-09/`）：回归在 0.4.9 上通过、安装器门槛生效；0.4.9 还没有升为基线。

### 计时版演示脚本（第 20 轮）

- `docs/product/DEMO-SCRIPT.md`（草稿）：同一串步骤 S1 到 S8 的两种用法——人工版（在真桌面上点；每一步写明在哪点、怎么说、留什么证据）和自动版。演示数据 A/B/C；回滚三层；出问题时怎么说（网关停、key 错、断网、版本不符、引擎崩溃）；已知缺陷在演示里的说法或绕法（K-021、K-022、K-023、K-026、K-029、K-031、K-033、K-042、K-044）。每一步标 [DS-Bot] 或 [Hivebot]。
- `scripts/demo/demo-run.sh`：一条命令在全新的 home 上从头到尾走一遍（clone → 首启退出 → 安装 → 选模型出开场 → 健康检查与模型检查 → 建成员、建群、@Chief 派活、拿到结果 → 撤销 → 撤销后照常启动）。界面上该人点的地方由调试接口代替，自带判据和计时；最后一行 `RESULT: PASS × N on DS-Bot <版本>`，没跑完写 ABORTED。
- 实测：在 DS-Bot 0.4.7 上连跑 3 遍全部通过（退出码 0），每遍 132 到 147 秒，不含 clone 和下载 AppImage。证据在 `work/p10-product-polish/evidence/m5-demo-2026-12-09/`。
- 边界：自动版在 Xvfb 里跑，退出用调试接口代替托盘菜单；复跑人是执行者本人；真桌面上的人工演练还没做。
- 新增 `scripts/tests/product_docs_tables_test.py`：`docs/product/*.md` 里每张表每一行的列数必须和表头一样。加它时查出并改正 7 行：`KNOWN-ISSUES.md` 的 K-036、K-039、K-044 多出单元格（渲染时「出处」一列跟着错位；多出的内容并回了「现象」），`AI-HALLUCINATION-LOG.md` 的 H-26 到 H-29 少了出处一栏（已补）。

### 文档集：规格说明、验收记录、AI 幻觉日志（草稿）

- `docs/product/SPEC.md`：产品是什么、哪些是 DS-Bot 的哪些是我们的（逐项标来源）、运行形态、功能与非功能需求、验收标准摘录；AC-3 的界面锚点等没定的事项列在 §10。
- `docs/product/ACCEPTANCE.md`：十项验收的结论、命令、证据、来源、复跑人。目前 4 项通过（主路径零回灌、最小权限、卸载逐字节还原、演示）、4 项部分通过（干净安装、稳、Windows、文档），「插件看得见」未通过（没做），独立复核未做；**复跑人全是执行者本人，没有独立复核**。
- `docs/product/AI-HALLUCINATION-LOG.md`：AI 助手在打磨过程中说错、判错、做错的 111 条记录，分五类，每条带出处和纠正办法；由犯错的同一个 AI 自行整理，不是独立审计。
- 整理验收表时核出十处读不通或互相矛盾的地方，八处已在证据说明里更正（见 ACCEPTANCE.md §5），包括：崩溃恢复的留证此前不写被测版本；一份被引用的输出文件其实是空的。

## 2026-11-24 · 安装收口：桌面形态可装、可验、可撤销

范围：自 `3e7b50d8`（2026-11-22，上次推送）以来的提交与本次改动。

### 安装（Linux 桌面，DS-Bot 0.3.8 AppImage）

- `provision.sh --appimage`：直接吃 AppImage，临时借用它自带的 node v24.21.0 / pnpm 11.7.0，目标机不用装 Node / pnpm（`runtime.sh`）。
- 新增 `uninstall.sh`：从 `cordis.patch.yml` 里摘掉安装器写的那些键（接入前就有的值按备份放回，接入后在设置界面里改的其它键照留；同样要借 DS-Bot 自带的 yaml 库）、注销 bundle、删插件与插件源副本；profile 里没有别的依赖时顺手清掉 `node_modules`。`--purge-state` 连编排数据一起删。
- 安装器加运行中引擎守卫：DS-Bot 没退干净就拒绝，不再和引擎的插件管理器对写同一个 profile。
- 不再要求给安装器传 `DSH_LITELLM_API_KEY`：它只把变量名写进模型路由，key 是 DS-Bot 进程启动时自己读的。
- 插件源安装时复制到 `~/.ds-bot/superagent-src`，profile 引用这份副本。此前引用的是仓库路径：仓库被挪走或删掉后，引擎再对该 profile 跑 `pnpm install` 会报 `[ENOENT] ENOENT: no such file or directory, scandir`。改后把源目录挪走，DS-Bot 照常启动、插件照常激活、`pnpm install` 通过。
- 修复撤销时 `pnpm remove` 不认 `--registry`（`[ERROR] Unknown option: 'registry'`）导致退回手工删除。
- 源码比构建产物新时（`git pull` 之后）自动重建插件再装。此前只在 `lib/` 缺失时构建，「更新 = 重跑安装器」装进去的可能是旧构建；开发依赖已按锁文件装好时不重复 `pnpm install`。
- 首次构建的开发依赖也走 npmmirror 镜像。此前只有装插件那一步带了镜像，构建的 `pnpm install` 直连 `registry.npmjs.org`（国内实测 2–47 KiB/s）；构建与安装两步统一，换源设环境变量 `NPM_CONFIG_REGISTRY`。
- `--state-dir` 给相对路径时补成绝对路径；`.ds-bot` 本身或它的上级目录直接拒绝。`uninstall.sh --purge-state` 先读接入时写下的 `stateDir` 再还原 patch：此前自定义 `--state-dir` 的接入撤销时会删错目录（删成默认路径）；路径不像状态目录（`/`、home、profile 的上级）时拒绝删除；`stateDir` 只认安装器写入的 `dsh-superagent` 条目，别的插件写进 patch 的同名键不采信。
- `cordis.patch.yml` 改为条目级合并（`patch-merge.mjs`）：DS-Bot 的设置界面和插件启停开关也写这个文件，此前重跑 `provision.sh` 会把它整份换成模板渲染结果、`uninstall.sh` 会用首启备份整份盖回去——界面里做的设置全丢。现在只并入 / 摘出安装器写的三项（`llm-pi-ai` 的 `providers.litellm`、`agent-default-model` 的 `provider`/`model`、`dsh-superagent` 的 `stateDir`/`dataDir`），其余条目与键（含 `!!js` 表达式和 `disabled` 开关）原样保留——文件经 yaml 库重新排版（换行统一成 LF、超长行重排），内容不变；并入后的文件权限 `0600`，里面有你自己 provider 的 key。合并与摘除都要借 DS-Bot 自带的 yaml 库：没带 `--appimage` / `--app-dir` 而文件里已有别的条目时，安装和撤销都拒绝并提示，不覆盖。
- 摘除改为按键还原（只读复审后改）：此前 `uninstall.sh` 拿接入前备份里的整条盖回同 id 的条目——接入后换过的 key、新加的 provider、插件开关写的 `disabled` 全丢。现在条目本身不动，只把安装器的键按备份放回。接入前有、现在没有的条目或键（多半是更早的安装器整份覆盖掉的）不自动放回：保留备份并打印提示，下次安装把旧备份改名留档、不覆盖。同 id 出现两条、固定键上带锚点别名时给一句人话报错，什么都不改。`--purge-state` 的目录改由 yaml 解析后按条目读出（行尾注释、空格不碍事）。
- patch 改为最后一步才替换：插件、skills、bundle 注册都成功后才动它；中途失败或 Ctrl-C 不留临时文件（进程被 `kill -9` 时除外），原 patch 不变。
- 插件源码摘要覆盖包的 `files` 清单全部文件（此前只算 `lib`、`package.json`、`skills`：只改 `prompts`、`locale`、包内 `cordis.patch.yml` 后重跑会判 up to date，装进去的还是旧的）。`up to date` 分支同时检查 `superagent-src` 副本还在。
- `--appimage` 给相对路径时按当前目录算；文件不存在、没有执行权限、解不出运行时各有一句直给的报错（此前都是「无法从 AppImage 里取出自带运行时」，且失败会留下约 134MB 的临时目录）。

### 文档

- 新教程 `scripts/dsbot-provision/README.md`：六步安装 + 排障 + 已知限制。根 README、`docs-public/README.md`、`docs/CONFIG-GUIDE.md`、`scripts/win-package/README.md` 里过期的命令（`--appimage-dir`、`engine.sh start`、给安装器传 key）全部更正。
- 写进教程的新坑：桌面启动的 DS-Bot 看不到终端里 `export` 的 `DSH_LITELLM_API_KEY`，表现是首屏没有模型按钮（只有 Sign in to DeepSeek / Enter a DeepSeek API key / Open settings…）。

### SuperAgent 插件

- 主会话身份跟 DS-Bot 的认定走：读 `bot/state.json` 的 bot 条目（当前段 + 名下全部会话），不再按「最近更新者胜」——后者在真实 DS-Bot 上两头都错绑（masterId 绑到 Chief 新建的 Worker 会话；换段后永远留在旧段）。
- 换段即时重绑：监听 `bot/state.json` 落盘即重算（300ms 后一次、3s 后再补一次，串行），不再只靠 60s 巡检；换段窗口内（120s、上限 200 条）先到的用户消息补记入账。
- 本地来源守卫：只有 `source.kind` 为 `user`、或带引擎固定框架行的定时消息才算用户请求；运行时上下文、kickoff、插件自己投的卡片不再被当成 trigger。
- 回归：新增 `b-rebind-scheduler`、`b1-local-source-guard`、`b2-rotation-catch-up`，`b-live-master-identity` 重写；全量 vitest 17 文件 89 用例通过。

### 上次推送后已提交的修复（`7fb79e9b` … `9b326787`）

- 锁互斥重写：跨进程互斥 + owner 验尸；锁回收靠 tombstone 原子收敛，占用者不可信时 fail-closed（`ECOMPROMISED`）。
- 工具参数的 JSON schema 修复：生成 schema 时剥离根上不可枚举的 `~standard` 字段，引擎不再拒收参数。
- work-tools 契约 fail-closed；A3/A4 判据模块化并抽成 `scripts/fresh_boot_evidence.py` 单一真源（pytest 40 用例）。

### 验收

- `fresh-boot.sh` 支持 `--app-dir`，不再要求 FUSE；r23、r24 全过 exit 0。
- `health-check.sh` 支持桌面安装：引擎日志里 token 是 `<hidden>` 时，只带 `x-orchestrator-request` 头查编排面，输出 `RESULT: SuperAgent 就绪`。
- 桌面端到端（AppImage 首启 → provision → 选模型 → Chief 开场 → 编排面 200）、安装/撤销往返、运行中引擎守卫、挪走插件源后的启动：证据在 `work/retest-4b922fde/evidence/provision-runtime/`。
- 教程在干净 clone 上逐条实走（`clean-clone-walk.txt`）：首启 → 带 key 启动 → 安装（含首次构建）→ 选模型 → Chief 开场 → 编排面 200 → 运行中安装被拒 → 健康检查 → 更新 / 撤销 / 重装。
- patch 合并夹具测试（`patch-merge-fixtures.txt`，105 项）与安装器集成测试（`installer-integration.txt`，77 项）：旧版接入的 home 跑新安装器不重写 patch；带用户条目的接入 → 撤销往返后文件逐字节相同；接入后在同一条目里改过的键在撤销后照留；被旧版安装器整份覆盖过的 home 撤销时保留备份并报出没放回的条目和键；`--purge-state` 的目录按 `dsh-superagent` 条目读（自定义路径、带空格、行尾注释都行）；相对路径 `--appimage`；PATH 模式遇用户条目时安装和撤销都拒绝；安装途中 Ctrl-C 不留临时目录、不动 patch；带用户条目的 home 起 GUI 编排面 200、DS-Bot 不重写 patch、日志无 ValidationError（`gui-recheck-after-second-review.txt`）。

### 已知限制

- **Chief 没有 SuperAgent 的编排工具。** Chief 是 DS-Bot 原生 Main Bot，多 bot 编排走原生 TEAM_TOOLS，不调用 `orchestrator_*`。
- **Chief 对话里的消息会触发 SuperAgent 评估并回灌卡片**，而 Chief 没有工具处理这些卡；同一张卡偶尔重复出现。
- **接入后 Chief 会话权限被放宽为 `danger-full-access`**（审批不再询问）——SuperAgent 主会话的既有设计，在 DS-Bot 里等于给 Chief 全权。

以上三条的改法待定。

- **安装器「源码比产物新就重建」按 mtime 判断**：系统时钟回拨或 `lib/index.js` 的 mtime 在未来时会漏重建。要保险就删掉 `app/superagent/lib` 再跑安装器（只读审查 #7，暂不改）。
