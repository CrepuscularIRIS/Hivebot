# 已知缺陷与限制

更新到 2026-12-09（第 29 轮），基座 DS-Bot 0.4.7（上游 2026-12-08 发布了 0.4.8，之后又发了 0.4.9；第 25 轮评了 0.4.9，不建议现在换，见 K-051、K-052）。

怎么读：**归属**写明是 DS-Bot 的（上游，我们不改）还是我们的（插件、安装器、Windows 包、健康检查）。**状态**只有三种：未修、已修（写提交或 PR）、待定（要用户拍板）。每条给出处，没有出处的观察不写进来。

## 一、还没修的（归我们）

| 编号 | 现象 | 影响 | 状态 | 出处 |
|---|---|---|---|---|
| K-013 | SuperAgent 在 DS-Bot 里只记账，界面上看不到它做了什么 | 「插件做的事在界面上看得见」：第 28 轮做了最小的一步（侧栏「SuperAgent 记账」+ 只读面板，DS-Bot 0.4.7 上有判据）；要不要再给 Chief 一小组兜底工具（B / C）还没定 | 部分修（只读面板已做，`scripts/plugin-visibility-check.sh`）；B / C 待定 | `work/p10-product-polish/evidence/m14-plugin-visibility-2026-12-09/`；PLAN §6 |
| K-014 | 第 3 轮起的改动都没有经过独立审查：这个会话的审查通道在第 4 轮超时后被判为已用过，上一目标遗留的 12 条未核实项还挂在台账上 | 结论只有作者自己的实测和变异测试背书 | 部分解决（第 29 轮）：这个会话里审查子代理又能派了——PR #58 合并后请只读审查子代理审了一次（12 条意见，全部属实），返修在下一个 PR，并派整改复查和验收。第 3 到 28 轮的改动仍然没有补审 | work/LOG.md 第 4、5 轮；PLAN §6 |
| K-015 | Windows 增强包没在 Windows 上跑过：等价验证用的是 Linux 上的 pwsh 7.4.6；目标机的 PowerShell 5.1、注册表找安装目录、`DS Bot.exe` 以 Node 模式跑合并脚本都没验 | Windows 上可能装不上或行为不同 | 未修（排在 M4，需要 Windows 虚拟机） | work/p10-product-polish/evidence/m1-win-package-2026-12-08/README.md |
| K-018 | 被 0.4.7 写过的数据目录换回 0.3.8：无界面引擎上起过一次，健康检查全绿；图形界面上没试。0.4.8 也还没跟 | 回退优先还是回到「升级前备份」那个目录 | 未修 | 安装器 README「升级 DS-Bot」；evidence/m3-fault-injection-2026-12-08/README.md |
| K-019 | 自动回归 `fresh-boot.sh` 的 A4-worker 偶发判失败（2026-12-08 到第 7 轮为止 14 次里失败 1 次；观察到的两次都在 DS-Bot 0.3.8 引擎的回归里；0.4.7 上到第 14 轮为止，连跑 12 次加此前的各次都没再出现）：结果文件在，但会话记录里认不出是谁写的。原因没查清——那两次的现场没有留下来 | 合并门禁偶尔要重跑；可能是判据漏认某种写入方式（cp、mv、python 这类写法现有规则确实认不出，12 次里模型没这么写过） | 未修（低频、未复现）。第 13、14 轮起回归在 A4-worker 不是 PASS 时保留现场并逐会话打印原因，再出现时能直接定位 | work/p10-product-polish/evidence/m3-a4-flake-2026-12-08/README.md；那次失败的输出 evidence/m2-ui-footprint-2026-12-08/fresh-boot-a4-worker-fail-038.txt |
| K-030 | key 不对时 DS-Bot 界面只转述网关的原话：「LiteLLM (local) refused this request (400). No connected db.」，看不出是 key 的问题（根子在网关：LiteLLM 不配数据库时，对不认识的 key 就回这一句） | 新手会以为是数据库、插件或 DS-Bot 的毛病 | 未修（根子不在我们；已加 `scripts/model-check.sh`、教程第 8 步和排障表） | evidence/m3-fault-injection-2026-12-08/ |
| K-031 | 断网（请求发出去没有回音）时，DS-Bot 每 5 分钟才判一次超时，最多重试 5 次，最长约 25 分钟才出最终报错；期间只有计时和停止按钮 | 演示时像卡死 | 未修，要不要改默认值待定（我们模型路由的 `streamIdleTimeoutMs` 可以调小：实测 60000 时 61 秒出第一次重试提示；代价是慢加载、长静默的回答会被打断） | 同上 |
| K-043 | Linux 上没有发行包：要装只能 `git clone` 整个仓库。clone 下来 0.5 GB 上下（`work/` 324 MB、`app/` 90 MB、`.git` 135 MB，2026-12-09 本机量），其中真正装进 DS-Bot 的插件只有 1.3 MB 左右；本机 clone 用了 58 秒 | 网慢的人光 clone 就要好几分钟，也不像个产品该有的分发方式。Windows 那边已经是「下载增强包 zip」 | 待定（要你拍板：要不要给 Linux 也发一个增强包 zip，仓库只留源码和证据） | AC-1 实走 `work/p10-product-polish/evidence/m1-clean-install-2026-12-09/README.md` |
| K-046 | 判据脚本在前提不成立时可能打出通过或退出码 0：`main-path-walk.sh` 缺 key、参数个数不对时明明说了原因，退出码却是 0（自动化里会被当成通过）。独立调查（只读源码）还指出三处同类写法：`mp_evidence.py` 异常退出时不记失败、崩溃恢复判据 C8「忙时被拒」那一支没验到只打 WARN、演示脚本不检查「应用退干净了」的返回值。另外 `version-gate-check.sh` 不带参数或试验目录不存在时会带着空路径继续跑（建、删根目录下的名字；在默认的试验目录上真跑一遍回归） | 前提不成立的判据结果被当成通过；空变量落到根目录和默认路径上 | 修了一部分（第 21 轮）：新增共用判定库 `scripts/lib/verdict.sh`（RESULT 行、EXIT trap、退出码只由它出），`scripts/demo/demo-run.sh`、`main-path-walk.sh`、`crash-recovery-check.sh` 三份已接入，负向矩阵前后对照留证；`version-gate-check.sh` 只加了参数和目录的守卫（止血）。**其余七份判据脚本和 `fresh-boot.sh` 还没接入**，清单见证据 README 第 6 节。没有独立审 第 26 轮再修一份：故障注入判据改由仓库的 `scripts/fault-injection.sh` 出（空的隔离 home 也能跑，带断网整遍 13 项通过，`work/p10-product-polish/evidence/m12-fault-injection-verdict-2026-12-09/`）；还剩六份（`idle-look`、`uninstall-restore`、`version-gate`、`ac1-walk`、20 单元、`a4-flake-hunt`）和 `fresh-boot.sh`。| `work/p10-product-polish/evidence/m7-verdict-2026-12-09/README.md` |
| K-047 | 新 clone 的仓库里插件没有构建产物，首次安装必须联网下载开发依赖；外网中断时 pnpm 报 `ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION`（从 K-017 拆出来，现象没变） | 网络不通的人第一次装不上 | 未修（排障表里有说法；根治要么仓库带构建产物，要么发增强包 zip，见 K-043） | 安装器 README 排障表；work/LOG.md |
| K-048 | DS-Bot 0.4.7 自带自动更新，直接运行 AppImage（机器上有 FUSE）时第一次启动后约 15 秒就自动下载新版本、退出时换上：实测 0.4.7 的 AppImage 被删、原地换成 0.4.9（没验证过，安装器会拒绝）；解包后用 AppRun 启动不换、只弹更新框。我们所有的图形界面判据都设了 `DS_BOT_HOME`，从没走到这条路 | 照教程装好的人可能不知不觉换了基座，下次重跑安装器被版本门槛拦下 | 修了一部分（第 23、24 轮）：只提醒、不拦——安装器结尾一行 `update:`（已下载了没验证过的版本时是 **注意**），健康检查一行 `[更新]`（读法在 `scripts/lib/dsbot_update.sh`，0.4.7 和 0.4.9 的文件布局都认；第 25 轮起改 autoUpdate 时保留 0.4.9 新增的更新通道 channel）；教程新增 6b「自动更新」（第一次启动前关、下载后关、已被换三种情况都实测）。第 24 轮加：一条命令关掉或打开（`scripts/dsbot-provision/auto-update.sh status|off|on`，只写 DS-Bot 的那一个设置文件，和它自己写的格式相同；DS-Bot 开着时拒绝改——实测运行中绕过它改，退出时照样换版本），教程第 1 步之前和根 README 一键开始都加了这一条；`--appimage` 指的文件不存在而同一目录里有别的 DS-Bot AppImage 时，安装器说明多半是被自动更新换了版本并给两条出路（真机 13 项全过，work/p10-product-polish/evidence/m10-auto-update-trap-2026-12-09/）。没做：安装器默认替用户关掉它（改的是 DS-Bot 的偏好文件，要你拍板） | work/p10-product-polish/evidence/m9-first-run-2026-12-09/ |
| K-051 | DS-Bot 0.4.9：引擎崩在活做到一半（有工具调用正在跑）时，Try again 后这件委派在状态里是「暂停、等人决定」（interrupted_tools），但界面上没有任何提示——上游 0.4.9 自己去掉了输入框上方、收件箱、互聊里的暂停确认卡片；Chief 也不能原地续做（它的工具里只有取消后重派）；给 Chief 或 worker 发消息不会让它续跑 | 换到 0.4.9 的人遇到引擎崩溃后，这件活会一直挂着，不知道该干什么；只能请 Chief「取消再重派」，从头做一遍 | 待定（升不升 0.4.9 等用户定；不升就不影响 0.4.7 的用户。绕法：在 Chief 的聊天里说「取消 #Wn 再原样重派」，实测 61 秒后落盘） | work/p10-product-polish/evidence/m11-upstream-049-eval-2026-12-09/ |
| K-052 | DS-Bot 0.4.9：改了 Bot 的资料（比如建完成员后填职责）之后，它的聊天里不再当场出现「Profile updated」这一行；要等到下一次有人在它的聊天里说话（或它自己接了一轮）才出现。原因在上游：改资料的知会改成「零唤醒」下发（`wake: false`），只记进会话、不触发一轮。资料本身是立刻保存的（保存后第一次读状态就是新值） | 用 0.4.9 时，人改完资料看不到「已更新」的反馈；依赖这句话做判据的脚本（主路径判据的建成员一步）会停在那里 | 待定（升不升 0.4.9 等用户定）。主路径判据的改法已想好：改完资料后改成核对状态里的值，不再等提示条；等真要升 0.4.9 时再改 | work/p10-product-polish/evidence/m11-upstream-049-eval-2026-12-09/ |
| K-053 | 等 DS-Bot 团队窗口时用「调试口列表的响应里出现 127.0.0.1」当条件：列表里每一项的 `webSocketDebuggerUrl` 本来就是 `ws://127.0.0.1:…`，启动窗口一出现条件就成立。`scripts/fault-injection.sh`（第 26 轮新写）第一版因此把探针连到了启动窗口上 | 等窗口页的判据可能连错页，一路 `ERR no page`，看起来像桌面壳起不来 | 已修（第 29 轮）：等窗口的写法收成 `scripts/lib/wait-window.sh`，只认「类型是 page、地址以 `http://127.0.0.1` 开头」；找不到这个库就明确报错，不退回宽条件。四份 `gui-up.sh`（一份是软链）和 `ac1-lib.sh` 都改用它，39 条测试守着（`scripts/tests/wait_window_test.py`）。`ac1-walk.sh` 里判「直接启动 AppImage 到底起没起」的那一段有意用宽条件（`wait_any_page`：启动窗口出来就算，它要判的是 FUSE 在不在）；之后那几步用 cdp 的 `-` 连所有页，装了 FUSE 的机器走这条时 W2b 量的是壳窗口（读数里写明了），没有改。第一版有三处没做实（库找不到时不停、仓库默认写死开发机、新退出码没人接），`scripts/demo/demo-run.sh` 也漏了——都是合并后的独立审查指出、返修时改掉的 | `work/p10-product-polish/evidence/m12-fault-injection-verdict-2026-12-09/README.md`；`work/p10-product-polish/evidence/m15-wait-window-2026-12-09/` |

## 二、归 DS-Bot 的限制与行为说明（不是我们能修的；演示和验收时要绕开或说明，其中写明「不是缺陷」的只是行为记录）

| 编号 | 现象 | 出处 |
|---|---|---|
| K-020 | 群里同时 @ 两个 Bot，实际是一个做完另一个才开始；Chief 作为群管理员全程不发言 | 走查 0.4.7 N01 |
| K-021 | 第一次启动的隐私框里「Anonymous usage statistics」默认开，点 Continue 当即发一次匿名日活上报（随机 ID、版本、系统、Bot 数量档位、用了哪些内置功能）；不想参与要点「Turn all off」 | 走查 0.4.7 N02；安装器 README 第 1 步 |
| K-022 | Chief 建一个 Bot 要 85 秒；手动建 Bot 点 Create 后右侧直接弹出这个 Bot 的 Settings；建群必须先点 Make admin、成员列表会重排、群没有名字；Settings 第一次打开的 5 步引导气泡挡点击；Models 页的「Local agents」扫的是真实机器的 PATH | 走查 0.4.7 N06、N07、N08、N09、N12 |
| K-023 | 引擎重启后 DS-Bot 自动续跑被打断的 turn（往会话里插一句「DeepSeek Harness restarted while you were working on this…」）；同一个 TEAM_TOOLS turn 被重启打断 3 次后不再自动续跑。`/new-part` 只在 Bot 空闲时可用：它忙着时被拒（`Wait for the current turn to finish before starting a new part`），空下来后实测可用（第 8 轮）。第 6 轮在一个 10 分钟内被重启 6 次的数据目录上看到的「一直被拒、重试 120 秒也是」那一次没有复现，原因仍未查 | work/p10-product-polish/evidence/m3-startup-convergence-2026-12-08/README.md；work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/README.md |
| K-024 | 每个 Bot 一条连续会话：它忙着时，后发的话先排队，等这一轮说完才进会话 | 同上（startup-race） |
| K-025 | 0.3.8 上看到、0.4.7 上没有复测的两条：Bot 没资料时会编日期；要求回一行却回两行 | 0.3.8 走查 F11 |
| K-026 | 上游出了新版本时，每次启动几秒后都弹「DS Bot x.y.z is out」更新对话框，焦点在 Download 上；点 Not now 只关这一次（2026-12-08 发布 0.4.8 后 0.4.7 上实测，三次启动三次弹） | work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/README.md；0.3.8 走查 F01；直接运行 AppImage 时不止弹框，还会自动换版本，见 K-048 |
| K-027 | Bot 详情的 Agent preset 下拉里，Minimal mode 的说明文字（红字）和上一项挤在一起；去掉插件的预设后依然如此 | 同上，截图 shots/03-bot-preset-dropdown.png |
| K-028 | 设置窗口里点左栏的 Plugins，整个设置窗口会关掉（要点底栏的插头才能进 Plugins）。用 CDP 真鼠标点击复现两次，人工点没试 | 同上（待复核） |
| K-029 | 引擎崩溃或被杀之后不会自己重启：启动窗口出现失败页「The local engine stopped … Try again」；点 Try again 约 2 秒引擎重新起来（实测 1.9 秒），干到一半的委派变成「Paused delegation … Paused for your decision」卡片，不点 Continue 不续跑（设计如此，不是缺陷）。演示时照「Try again → Continue」两步说法走，步骤见安装器 README 第 7 步 | work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/README.md。**更正（2026-12-09）**：这是引擎被杀时正有工具调用在跑的形态；没有在跑的工具调用时，Try again 后 worker 自己接着干，不出现这张卡片（K-033） |
| K-033 | 活做到一半时引擎重启（正常退出或崩溃），worker 恢复后是把整件事从头再做一遍，不是接着断点做：先等 40 秒的活会重新等 40 秒；有副作用的步骤可能执行两次 | 第 10 轮 `evidence/m3-soak-20-2026-12-08/README.md`（时间线 `timeline-run4-units-11-16.txt`）。第 14 轮看到恢复的另一种形态：引擎被杀时没有工具调用在跑，Try again 后 worker 自己开了新一轮接着干（会话里写「DeepSeek Harness restarted while you were working…」），先花约 50 秒弄清进度，再把 sleep 从头做一遍；有工具调用在跑时才变成要人点 Continue 的暂停卡片（K-029） |
| K-036 | Bot 在等后台任务（`job_output wait`）时，状态接口 `/api/bot` 的 `activity` 不能当「它在不在干活」的判据：图形界面里等待中途两次读到 `working`，第 10 轮在无界面引擎上读到的是空闲（键为空）。界面上的「On it…」不是从它来的；这段时间界面上并不像卡住——侧栏写「On it…」、会话页有带计时的状态行和停止键（第 12 轮复核）。另：等待期间状态行有时只写笼统的「On it…」，不说在等什么；Chief 派完活自己的页面上没有「正在等谁」的常驻标记，只有委派标记和它的说明。**说明**：归 DS-Bot，不是缺陷；写自动判据时看侧栏文字或会话事件，不看 `activity` | work/p10-product-polish/evidence/m2-idle-look-2026-12-08/README.md |
| K-039 | Chief 新建的 worker 在开场那一轮会向用户提一个问题（`ask_user`，带选项）；没人回答时侧栏一直显示「Waiting for your answer Nm」和问号角标，计时一直在走。它照常接活。**影响与处置**：用户可能以为它在等自己回答；也让「看侧栏判断在不在干活」的自动化判据误判（我们自己的判据已改成看别处的标记）。归 DS-Bot，模型的开场行为，我们不改 | work/p10-product-polish/evidence/m2-idle-look-2026-12-08/README.md 第 14 轮（时间线 2026-12-09 00:31:32 的 ask_user） |
| K-034 | Chief 刚空下来的几秒内 `/new-part` 被拒（Wait for the current turn to finish before starting a new part），等 10 秒重试即可。四次完整运行共 11 次轮转，第一下被拒 6 次，都紧跟在一个单元结束之后 | 同上；安装器 README 第 7 步已写 |
| K-042 | Linux 上 DS-Bot 没有应用菜单，也没有退出的快捷键：关窗口只是把它藏起来（留在系统托盘），引擎照常在跑；退出只能走托盘菜单的 Quit DS Bot。桌面上没有托盘图标时（有的 GNOME 桌面默认不显示），只能结束进程——给主进程发 SIGTERM 后约 10 秒引擎自己收干净、不留 `state.lock`（2026-12-09 实测一次） | 上游 `resources/app/src/main.mjs`:2398（非 macOS 上 `Menu.setApplicationMenu(null)`）、`shell.mjs`:331–332（«The app stays in the tray: a closed window is not a closed app»）、`tray.mjs`:220；AC-1 实走 `work/p10-product-polish/evidence/m1-clean-install-2026-12-09/README.md`。教程第 1 步已写明 |
| K-044 | 用 New… → Create new Bot 新建的成员，开场那一轮会向用户提一个问题（`ask_user`，每次问的不一样），侧栏标着「Waiting for your answer」和问号；没人回答时这个标记一直挂着。它照样接群里派来的活（三次实测）。**影响与处置**：想让成员安静待命的人会以为它卡住了；要消掉问号得去它的私聊里回一句。归 DS-Bot 的行为，不改。教程第 5b 节写明了 | `work/p10-product-polish/evidence/m1-main-path-2026-12-09/README.md`（`shots/02-new-bot.png`） |

## 三、已经修掉的（留档）

| 编号 | 现象 | 修在 |
|---|---|---|
| K-001 | 插件把 Chief 和 worker 的会话设成 `danger-full-access`：工作区外写文件不提示 | PR #5（63e56e27） |
| K-002 | 引擎重启后插件把 Chief 当成自己的会话来装饰：系统提示从 19.8K 字的原生内容换成 41.9K 字的插件提示，16 个工具被收走 | PR #10（a8376d5c） |
| K-003 | 你在 Chief 对话里发的第一句话就让插件往会话里投一张 candidate 卡 | PR #10 |
| K-004 | 重跑安装器不更新已经装着的插件文件（pnpm 把 file: 依赖当成已满足） | PR #7（a1e97e95） |
| K-005 | 先装增强包再第一次启动时，插件最长 60 秒绑不到 Chief（实测 57.8 秒） | PR #13（8d49caa4），现在 259 毫秒 |
| K-006 | 升级或崩溃后，上一进程留下的进行中评估要等 120 秒才重判 | PR #13，现在 44 毫秒 |
| K-007 | `health-check.sh` 在引擎刚起来时、以及 Chief 换过一段之后误报「绑定漂移」 | PR #13 |
| K-008 | 安装器结尾不提 `DSH_LITELLM_API_KEY` | PR #7 |
| K-009 | 0.3.8 每次启动都弹更新框、焦点还在 Download 上 | 0.4.7 在没有新版本时不弹；有新版本时照弹，见 K-026 |
| K-010 | 插件自带的两个预设（「dsh-superagent 执行器」等）出现在 Settings → Agent presets 和每个 Bot 的 Agent preset 下拉里，写着「不供手动选择」却能「Set as new task default」 | PR #15：插件启动时滤掉预设登记处列表里的这两个 |
| K-011 | 插件在 Plugins 页的描述还是「监听一个 GitHub 仓库…」 | PR #15（名字 SuperAgent、描述改成现在做的事；「没有版本号」是上游列表的样式，所有插件都不显示，不算缺陷） |
| K-012 | `health-check.sh` 的 `[1/4 引擎] processes=N` 数的是全机的引擎进程 | PR #15：只数监听选中端口的进程 |
| K-032 | 安装器不检查 DS-Bot 的版本：对没验证过的版本照装，也不记录「装的时候是哪个版本」 | 第 11 轮：动手之前先读版本，不在验证过的清单里就停下、什么都不动（放行开关 Linux 是 `--allow-unverified`、Windows 是 `-AllowUnverified`）；装完把版本记进 profile 的 `.hivebot-install.json`，健康检查第一行 `[0/5 版本]` 拿它和运行中的版本比。证据 work/p10-product-polish/evidence/m1-version-gate-2026-12-08/ |
| K-016 | 模型的 key 靠环境变量 `DSH_LITELLM_API_KEY`。桌面启动的 DS-Bot 看不到它时，首屏只有「Sign in to DeepSeek / Open settings…」，没有任何提示；安装器会在结尾提示，但界面里仍然没有 | 第 23 轮改成不用配环境变量也能走通：实测在 DS-Bot 自己的 Settings → Models → LiteLLM (local) 里粘 key 即可（存进 `~/.ds-bot/.credentials.yaml`，不用重启），教程第 2 步把它列为第一种给法，根 README 与安装器结尾同步改；`scripts/model-check.sh` 环境里没有 key 时改读 DS-Bot 存的那条（单测 5 条）。界面里「我们的模型缺 key」仍然没有任何提示——那是 DS-Bot 的界面，我们不改（出处：0.3.8 走查 F03；0.4.7 走查 N03；work/p10-product-polish/evidence/m9-first-run-2026-12-09/） |
| K-017 | 实证用的是本机私有网关（127.0.0.1:4001）；验收方自带环境时要换成他们自己的 OpenAI 兼容网关和模型，这条路没有走过 | 第 23 轮走过：另起一个 LiteLLM 当「验收方自带的网关」（地址 127.0.0.1:4002、模型名 hb-review-model），照教程带 `--base-url` / `--model` 从空 home 走到第 5 步、再走主路径，都通过。work/p10-product-polish/evidence/m9-first-run-2026-12-09/。原条目里「首次安装要联网构建，外网中断会报 `ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION`」仍成立，挪到 K-047（出处：安装器 README 排障表；work/LOG.md） |
| K-035 | 回归脚本 `fresh-boot.sh` 不写明跑在哪个 DS-Bot 版本上：第 7 到 10 轮的合并后回测实际跑在 0.3.8 引擎上，证据被标成 0.4.7 | 第 11 轮：加基线守卫——试验目录里的版本不是 `verified-versions.txt` 的最后一个（当前基线）就直接判失败，第一行和最后一行都写明版本；六份标错的证据改名为 `-038.txt` 并在各目录 README 里更正。证据同上 |
| K-037 | 回归里 A4-worker 判失败时不保留现场、不说明是哪一种情况，只能重跑碰运气（K-019 因此一直没抓到） | 第 13、14 轮：失败时把会话记录存到试验目录的 `a4-fail-scenes/`，并逐会话打印原因（counted / orchestration-in-session / not-recognized / no-marker-call）；6 条单测；证据 work/p10-product-polish/evidence/m3-a4-flake-2026-12-08/ |
| K-038 | 两份图形界面判据（崩溃恢复、等后台任务）的输出不写被测的 DS-Bot 版本，留证事后核对不了版本；另外四处毛病：中止时按「不通过数 0」误报 PASS、探针打印完不退出、引擎刚重启时读状态立刻报错、按侧栏文字猜在不在干活 | 第 14 轮：加基线守卫（第一行写版本，不是基线就拒绝）；没跑完只报 ABORTED；探针显式退出、轮询容错；改看 ds-bot 自己的侧栏标记。两份都在 0.4.7 上重跑通过，输出带版本行，见 evidence/m3-crash-recovery-2026-12-08/ 与 evidence/m2-idle-look-2026-12-08/ |
| K-041 | 撤销接入后 profile 的 `package.json` 与接入前不逐字节相同：DS-Bot 首启写的文件里有 `"dependencies": {}`，Linux 接入用 `pnpm add`、撤销用 `pnpm remove`，pnpm 把空的 `dependencies` 键整个删掉（语义相同、字节不同；之后引擎再启动也不写回）。Windows 增强包不走 pnpm，没有这个问题 | 第 16 轮：`provision.sh` 第一次接入时把 `package.json` 原件备份成 `package.json.pre-hivebot`；`uninstall.sh` 用 `manifest-restore.mjs` 在「现在的文件去掉安装器加的两处后与备份内容相同」时放回原件，使用者接入后改过别的条目则保留现在的文件。判据：evidence/m6-uninstall-restore-2026-12-09（旧安装器必红，新安装器通过；8 条单测） |
| K-040 | 接入 DS-Bot 时，插件在 DS-Bot 的会话库里自建了一个没人用的「编排」会话：`sessions/--<状态目录>--/orchestrator-<hash>/`（空的，三百多字节），`storages/workspace.json` 多一条指向插件状态目录的工作区。成因是时序：引擎起来约 0.3 秒插件就初始化完了，DS-Bot 要再过 0.2 到 1.7 秒才建好 Chief（两次实测），这段空窗里插件发现不到主 bot，就按独立部署在自己的状态目录里建会话；Chief 出现后改绑过去，空会话一直留着，撤销接入后也在（第 16 轮是从撤销后的残留发现它的）。有没有 key、选没选模型都一样：DS-Bot 首启就会建 Chief（没 key 只是模型不可用），空窗只在引擎起来后的头一两秒 | 第 17 轮：`app/superagent/src/app/master-id.ts` 新增 `ensuresMaster()`，`runtime.ts` 初始化与改绑两处 ensure 改走 `ensureMaster()`——配了发现目录（安装器写的 `dataDir`）就不建兜底会话，等巡检改绑；独立部署（没配发现目录）、已发现 / 已存 / 钉定的主会话照旧。判据：`fresh-boot.sh` 的 A9（旧插件在 DS-Bot 0.4.7 上必红：`fallback-residue=fail`；新插件通过）与 AC-6 判据的 R3b（旧插件多出 9 项、FAIL (1)；新插件为空、PASS，撤销后整个 `.ds-bot` 12 个文件 A = B）；不带 key 的 home 上 `health-check.sh` 全链健康、插件绑在 Chief 上；5 条单测。**没有做的**：已经用旧插件接入过的 home 里那个空会话不会自动清（不去动 DS-Bot 的会话库）；Windows 增强包要等 PR #29 合并后用新插件重打，重打前那边还是旧行为；等 Chief 出现的这段时间里状态接口仍显示 `ready`、`masterId` 是兜底 id（与修之前一样），没有单列「在等主程序」的状态。证据 work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/README.md（第 17 轮一节） |
| K-049 | 「不带环境变量、在 DS-Bot 设置里粘 key」这条路没有能重放的判据，再回归只能靠人手重走 | 第 27 轮：`scripts/stored-key-walk.sh`（从全新的 home 一遍走通，24 项，DS-Bot 0.4.7 上 `RESULT: PASS`）；只在 0.4.7 上跑过。证据 `work/p10-product-polish/evidence/m13-stored-key-walk-2026-12-09/` |
| K-050 | 证据目录的 `SHA256SUMS` 不准：21 份里 9 份——m10 用的是 worktree 的绝对路径（合并后打不开）；第 21 轮改过判据脚本的 4 个目录清单没跟上；两份漏登记文件；两份登记着没入库的本地日志。之前每轮只查当轮新建的目录，没有工具兜住 | 第 24 轮修：9 份按现在的文件重新生成（新旧差别逐个记在 work/p10-product-polish/evidence/SHA256SUMS-2026-12-09-regenerated.md，旧清单在 git 历史里）；单测 `scripts/tests/evidence_checksums_test.py` 守住全部 21 份（出处：work/LOG.md 第 24 轮合并后补记；AI-HALLUCINATION-LOG H-57、H-58） |

## 四、说明

- 「已修」的依据是作者自己的实测加对照（把修复拿掉或换回旧构建，判据必须变红），没有第二家人复核过（见 K-014）。
- K-016、K-017 的「已修」和 K-048 的提醒都只有作者本人的实测（自带网关是一条 LiteLLM 配置，不是别家的网关产品；自动更新用的是 AppImage 运行时的 `APPIMAGE_EXTRACT_AND_RUN=1` 代替 FUSE 挂载，最后一步换文件在真 FUSE 下没有实测）；第 24 轮的 `auto-update.sh` 和安装器的提示也是同一种模拟下的作者实测（work/p10-product-polish/evidence/m10-auto-update-trap-2026-12-09/）。
- K-051、K-052 与 m11 的评估只有作者本人的实测（开发机、Xvfb、一个网关）。K-052 的原因是读上游代码加实测得出的（`wake: false` 的知会只记进会话）；上游 0.4.9 的更新说明没有提这一条。
- K-046 的修复同样没有第二个人复核：调查是独立子代理做的（只读源码，没有运行复现），判定库、三份迁移和负向矩阵都是执行者本人做的。
- 这份清单随每轮更新；演示脚本里对 K-021、K-022、K-023、K-026、K-029、K-033 要有对应的说法或绕法。第 20 轮起逐条写在 `docs/product/DEMO-SCRIPT.md` 第 7 节，连同 K-031、K-042、K-044。
- 这几张表每一行的列数由 `scripts/tests/product_docs_tables_test.py` 核对（第 20 轮加，是 pytest 的一部分）。加它的时候查出本文件有 3 行不对，已改正：K-036、K-039、K-044 比 3 格的表头多出单元格，渲染时「出处」一列跟着错位，多出的内容并回了「现象」。K-030、K-031 补上了行尾的竖线（不算错，求整齐）。
