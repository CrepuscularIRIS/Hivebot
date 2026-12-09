# 已知缺陷与限制

更新到 2026-12-08（第 12 轮），基座 DS-Bot 0.4.7（上游当天发布了 0.4.8，还没跟）。

怎么读：**归属**写明是 DS-Bot 的（上游，我们不改）还是我们的（插件、安装器、Windows 包、健康检查）。**状态**只有三种：未修、已修（写提交或 PR）、待定（要用户拍板）。每条给出处，没有出处的观察不写进来。

## 一、还没修的（归我们）

| 编号 | 现象 | 影响 | 状态 | 出处 |
|---|---|---|---|---|
| K-013 | SuperAgent 在 DS-Bot 里现在只记账：界面上看不到它做了什么，主路径里它没有任何存在感 | 「插件做的事在界面上看得见」这条验收还没达标 | 待定（三个方向：只记账加只读面板 / 给 Chief 一小组兜底工具默认关 / 都要） | 0.3.8 走查 F08；0.4.7 走查「主路径零插件卡片」；PLAN §6 |
| K-014 | 第 3 轮起的改动都没有经过独立审查：这个会话的审查通道在第 4 轮超时后被判为已用过，上一目标遗留的 12 条未核实项还挂在台账上 | 结论只有作者自己的实测和变异测试背书 | 待定（换新会话再派，或用户侧安排人复核） | work/LOG.md 第 4、5 轮；PLAN §6 |
| K-015 | Windows 增强包没在 Windows 上跑过：等价验证用的是 Linux 上的 pwsh 7.4.6；目标机的 PowerShell 5.1、注册表找安装目录、`DS Bot.exe` 以 Node 模式跑合并脚本都没验 | Windows 上可能装不上或行为不同 | 未修（排在 M4，需要 Windows 虚拟机） | work/p10-product-polish/evidence/m1-win-package-2026-12-08/README.md |
| K-016 | 模型的 key 靠环境变量 `DSH_LITELLM_API_KEY`。桌面启动的 DS-Bot 看不到它时，首屏只有「Sign in to DeepSeek / Open settings…」，没有任何提示；安装器会在结尾提示，但界面里仍然没有 | 第一次用最容易卡住的一步 | 未修（界面内提示做不到，只能靠文档）；`scripts/model-check.sh` 能一句话报出「没有 key」 | 0.3.8 走查 F03；0.4.7 走查 N03 |
| K-017 | 实证用的是本机私有网关（127.0.0.1:4001）；验收方自带环境时要换成他们自己的 OpenAI 兼容网关和模型，这条路没有走过。首次安装还需要联网构建（仓库里没带构建产物时），外网中断会报 `ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION` | 别人照教程自装时可能卡在网关或构建 | 未修 | 安装器 README 排障表；work/LOG.md |
| K-018 | 被 0.4.7 写过的数据目录换回 0.3.8：无界面引擎上起过一次，健康检查全绿；图形界面上没试。0.4.8 也还没跟 | 回退优先还是回到「升级前备份」那个目录 | 未修 | 安装器 README「升级 DS-Bot」；evidence/m3-fault-injection-2026-12-08/README.md |
| K-019 | 自动回归 `fresh-boot.sh` 的 A4-worker 偶发判失败（2026-12-08 约 12 次里 1 次；观察到的两次都在 DS-Bot 0.3.8 引擎的回归里，0.4.7 的回归输出里还没见到）：结果文件在，但会话记录里认不出是谁写的。原因没查清 | 合并门禁偶尔要重跑；可能是判据漏认某种写入方式 | 未修 | work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/fresh-boot-a4-worker-fail.txt |
| K-030 | key 不对时 DS-Bot 界面只转述网关的原话：「LiteLLM (local) refused this request (400). No connected db.」，看不出是 key 的问题（根子在网关：LiteLLM 不配数据库时，对不认识的 key 就回这一句） | 新手会以为是数据库、插件或 DS-Bot 的毛病 | 未修（根子不在我们；已加 `scripts/model-check.sh`、教程第 8 步和排障表） | evidence/m3-fault-injection-2026-12-08/
| K-031 | 断网（请求发出去没有回音）时，DS-Bot 每 5 分钟才判一次超时，最多重试 5 次，最长约 25 分钟才出最终报错；期间只有计时和停止按钮 | 演示时像卡死 | 未修，要不要改默认值待定（我们模型路由的 `streamIdleTimeoutMs` 可以调小：实测 60000 时 61 秒出第一次重试提示；代价是慢加载、长静默的回答会被打断） | 同上

## 二、还没修的（归 DS-Bot，演示和验收时要绕开或说明）

| 编号 | 现象 | 出处 |
|---|---|---|
| K-020 | 群里同时 @ 两个 Bot，实际是一个做完另一个才开始；Chief 作为群管理员全程不发言 | 走查 0.4.7 N01 |
| K-021 | 第一次启动的隐私框里「Anonymous usage statistics」默认开，点 Continue 当即发一次匿名日活上报（随机 ID、版本、系统、Bot 数量档位、用了哪些内置功能）；不想参与要点「Turn all off」 | 走查 0.4.7 N02；安装器 README 第 1 步 |
| K-022 | Chief 建一个 Bot 要 85 秒；手动建 Bot 点 Create 后右侧直接弹出这个 Bot 的 Settings；建群必须先点 Make admin、成员列表会重排、群没有名字；Settings 第一次打开的 5 步引导气泡挡点击；Models 页的「Local agents」扫的是真实机器的 PATH | 走查 0.4.7 N06、N07、N08、N09、N12 |
| K-023 | 引擎重启后 DS-Bot 自动续跑被打断的 turn（往会话里插一句「DeepSeek Harness restarted while you were working on this…」）；同一个 TEAM_TOOLS turn 被重启打断 3 次后不再自动续跑。`/new-part` 只在 Bot 空闲时可用：它忙着时被拒（`Wait for the current turn to finish before starting a new part`），空下来后实测可用（第 8 轮）。第 6 轮在一个 10 分钟内被重启 6 次的数据目录上看到的「一直被拒、重试 120 秒也是」那一次没有复现，原因仍未查 | work/p10-product-polish/evidence/m3-startup-convergence-2026-12-08/README.md；work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/README.md |
| K-024 | 每个 Bot 一条连续会话：它忙着时，后发的话先排队，等这一轮说完才进会话 | 同上（startup-race） |
| K-025 | 0.3.8 上看到、0.4.7 上没有复测的两条：Bot 没资料时会编日期；要求回一行却回两行 | 0.3.8 走查 F11 |
| K-026 | 上游出了新版本时，每次启动几秒后都弹「DS Bot x.y.z is out」更新对话框，焦点在 Download 上；点 Not now 只关这一次（2026-12-08 发布 0.4.8 后 0.4.7 上实测，三次启动三次弹） | work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/README.md；0.3.8 走查 F01 |
| K-027 | Bot 详情的 Agent preset 下拉里，Minimal mode 的说明文字（红字）和上一项挤在一起；去掉插件的预设后依然如此 | 同上，截图 shots/03-bot-preset-dropdown.png |
| K-028 | 设置窗口里点左栏的 Plugins，整个设置窗口会关掉（要点底栏的插头才能进 Plugins）。用 CDP 真鼠标点击复现两次，人工点没试 | 同上（待复核） |
| K-029 | 引擎崩溃或被杀之后不会自己重启：启动窗口出现失败页「The local engine stopped … Try again」；点 Try again 约 2 秒引擎重新起来（实测 1.9 秒），干到一半的委派变成「Paused delegation … Paused for your decision」卡片，不点 Continue 不续跑（设计如此，不是缺陷）。演示时照「Try again → Continue」两步说法走，步骤见安装器 README 第 7 步 | work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/README.md |
| K-033 | 活做到一半时引擎重启（正常退出或崩溃），worker 恢复后是把整件事从头再做一遍，不是接着断点做：先等 40 秒的活会重新等 40 秒；有副作用的步骤可能执行两次 | 第 10 轮 `evidence/m3-soak-20-2026-12-08/README.md`（时间线 `timeline-run4-units-11-16.txt`） |
| K-036 | Bot 在等后台任务（`job_output wait`）时，状态接口 `/api/bot` 的 `activity` 不能当「它在不在干活」的判据：图形界面里等待中途两次读到 `working`，第 10 轮在无界面引擎上读到的是空闲（键为空）。界面上的「On it…」不是从它来的；这段时间界面上并不像卡住——侧栏写「On it…」、会话页有带计时的状态行和停止键（第 12 轮复核）。另：等待期间状态行有时只写笼统的「On it…」，不说在等什么；Chief 派完活自己的页面上没有「正在等谁」的常驻标记，只有委派标记和它的说明 | 归 DS-Bot，不是缺陷；写自动判据时看侧栏文字或会话事件，不看 `activity` | work/p10-product-polish/evidence/m2-idle-look-2026-12-08/README.md |
| K-034 | Chief 刚空下来的几秒内 `/new-part` 被拒（Wait for the current turn to finish before starting a new part），等 10 秒重试即可。四次完整运行共 11 次轮转，第一下被拒 6 次，都紧跟在一个单元结束之后 | 同上；安装器 README 第 7 步已写 |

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
| K-035 | 回归脚本 `fresh-boot.sh` 不写明跑在哪个 DS-Bot 版本上：第 7 到 10 轮的合并后回测实际跑在 0.3.8 引擎上，证据被标成 0.4.7 | 第 11 轮：加基线守卫——试验目录里的版本不是 `verified-versions.txt` 的最后一个（当前基线）就直接判失败，第一行和最后一行都写明版本；六份标错的证据改名为 `-038.txt` 并在各目录 README 里更正。证据同上 |

## 四、说明

- 「已修」的依据是作者自己的实测加对照（把修复拿掉或换回旧构建，判据必须变红），没有第二家人复核过（见 K-014）。
- 这份清单随每轮更新；演示脚本里对 K-021、K-022、K-023、K-026、K-029、K-033 要有对应的说法或绕法。
