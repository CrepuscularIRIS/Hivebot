# 演示脚本（DEMO-SCRIPT）

[Local 3 两分钟讲解、三遍实测和回退步骤](../../work/p10-product-polish/demo-local/mvp1-demo-script.md) · DS-Bot 0.4.15 + DSH 0.3.0-rc.5 · Linux 回环模型。

## 历史脚本 · DS-Bot 0.4.7

> **状态：草稿**（2026-12-09 第 20 轮起草，随每轮更新）。验收项以 `work/p10-product-polish/PLAN.md` §1 为准，本文件对应 AC-8（演示）和 AC-9（文档）里的「演示脚本」一项；哪些验收过了、证据在哪，见 `docs/product/ACCEPTANCE.md`；文中 K-xxx 是 `docs/product/KNOWN-ISSUES.md` 里的编号。
>
> **版本行**（本套文档共用；任何一份的版本行和这里不同，以最新的为准）：
> 基座 DS-Bot **0.4.7**（AppImage sha256 `9b6162a6…cef0`）· 内嵌 DSH **0.2.2-rc.5** · 插件 dsh-superagent **0.1.0** · 演示脚本 `scripts/demo/demo-run.sh`、安装器与健康检查：仓库 `main`（提交号记在 ACCEPTANCE.md 表头）。

**来源标注。** 每一步后面方括号里写的是这一步的东西是谁的。**[DS-Bot]** 是上游的：桌面程序、界面、Chief、成员 Bot、群聊、团队工作区、内置工具。**[Hivebot]** 是我们的：安装器、撤销脚本、模型路由、SuperAgent 插件、健康检查、模型检查、演示脚本本身。

## 1. 这份脚本是什么

同一串步骤（S1 到 S8），两种用法：

| | 人工版 | 自动版 |
|---|---|---|
| 给谁用 | 课堂上演示的人、验收组 | 想留下可复核证据的人 |
| 怎么跑 | 照第 3、4 节在真桌面上点 | 一条命令，见第 8 节 |
| 谁来点 | 人 | 脚本，经调试接口代替人点（和 AC-1 实走用的是同一套「手」） |
| 能说明什么 | 流程在真桌面上走得通、讲得清 | 这条路上没有需要人来解决的步骤；每一遍的结果可以重放 |

**边界，演示前自己先知道。** 自动版在 Xvfb 里跑：没有系统托盘，也没有窗口管理器，所以「完全退出」用调试接口代替（等同托盘菜单的 Quit DS Bot），隐私框和更新框由脚本点掉。自动版通过，说明的是「这条路从头到尾不卡人，每一步的结果都对」，**不能代替**真桌面上的人工演练——照本文件在真桌面上完整排练并计时，这件事还没做（第 10 节）。用时也会变：模型的回答每次不一样，成员写文件有快有慢（第 9 节）。

## 2. 课前准备（不计时）

1. **机器。** Linux x64 桌面。实测用的是开发机上的 Ubuntu 24.04.5（见 PLAN 的「实测机」一行），不是课堂机器。自动版另需 `curl git Xvfb xwd bc python3 sha256sum`，以及测试员用的 `node` 和 `ffmpeg`（Ubuntu：`sudo apt install git xvfb x11-apps ffmpeg bc`）。模拟出来的「干净机器」里不需要 node。
2. **DS-Bot。** 从上游下载 0.4.7 的 AppImage（424,589,857 字节），在下载目录里核对 sha256，命令见安装教程「准备」一节；自动版会自己核对。下载不计时：本机 2026-12-09 实测 178 秒（2.38 MB/s），课堂的网络没有测。
3. **仓库。** `git clone https://github.com/CrepuscularIRIS/Hivebot`。仓库 0.5 GB 上下，本机 clone 约 60 秒。Linux 上现在没有发行包，只能 clone（K-043）。
4. **网关 key。** 用自己的，只放进环境变量 `DSH_LITELLM_API_KEY`，不写进任何会提交的文件。网关不随仓库分发；默认地址 `http://127.0.0.1:4001/v1`、模型 `glm-5.3-flash`，不一样就在第 3 步带 `--base-url` / `--model`。
5. **先确认回滚方式，再开始。** 三层，见第 5 节：撤销接入、还原数据目录备份、还原快照。
6. **预装，还是现场装。** 现场装要看网络：第一次安装要从 npm 源下载依赖、构建插件，本机 27 到 29 秒；遇到过外网中断，约 12 分钟后才报错（安装教程的排障表里有这一条）。课堂建议课前预装，并在课前跑一遍第 5 步的健康检查，演示时说明「安装发生在课前」。想现场装，先把这一段单独计时排练一次。

**演示数据。** 一套数据是一个成员名、一个结果文件名、一行内容，三者后缀一致：

| 套 | 成员名 | 职责（设置页 Instructions） | 结果文件（团队工作区 `~/DS Bot/`） | 文件内容 |
|---|---|---|---|---|
| A | Recorder-A | 记录验收结果 | classroom-A.txt | HIVEBOT-A-OK |
| B | Recorder-B | 记录验收结果 | classroom-B.txt | HIVEBOT-B-OK |
| C | Recorder-C | 记录验收结果 | classroom-C.txt | HIVEBOT-C-OK |

群里发的那句话（A 套；B、C 套把两处 A 换掉）：「请派 Recorder-A 在团队工作区创建 classroom-A.txt，文件只写一行 HIVEBOT-A-OK。完成后请 Recorder-A 在本群回复文件名。」

自动版每一遍都是一个全新的 home，所以三遍都用 A 套。人工版在同一台机器上重复演示时换 B、C 套，免得和上一次的成员、文件撞名。
## 3. 计时表

| 步骤 | 做什么 | 来源 | 通过时看到什么 |
|---|---|---|---|
| S1 | 首启 DS-Bot 一次，然后完全退出 | [DS-Bot] 程序、界面、退出方式 | `~/.ds-bot/profiles/ds-bot/` 下有 `package.json`、`pnpm-workspace.yaml`、`cordis.patch.yml` |
| S2 | 让 DS-Bot 进程看得到网关 key | [Hivebot] 约定的变量名 | 自检读数是 `1` |
| S3 | 安装：`provision.sh "$HOME" --appimage "$APPIMAGE"` | [Hivebot] 安装器 | `version: DS-Bot 0.4.7（验证过）`、`plugin:  installed …`、`record:  wrote …` |
| S4 | 启动；关掉两个对话框；给 Chief 选模型；等开场 | [DS-Bot] 界面和 Chief；[Hivebot] 模型路由（LiteLLM (local) 这一组） | Chief 的第一条消息 |
| S5 | 健康检查；模型检查 | [Hivebot] | `RESULT: SuperAgent 就绪`；`RESULT: 模型链路通` |
| S6 | 建成员 → 建群 → 提及 Chief 派活 → 拿到结果 | [DS-Bot] Chief、成员 Bot、群聊、团队工作区、内置工具 | 团队工作区里的结果文件；群里成员回报文件名 |
| S7 | 撤销接入（回滚演示） | [Hivebot] 撤销脚本 | `undone: …`；成员、群里的对话、结果文件都还在 |
| S8 | 撤销之后再启动一次 | [DS-Bot] | 界面出来，Chief 还在 |

每一遍的实测用时见第 9 节。S1 到 S5 就是安装教程的第 1 到 5 步，S6 是第 5b 节，S7 是「以后」一节里的撤销。

## 4. 每一步：在哪点，怎么说，留什么

### S1 [DS-Bot] 首启一次，然后完全退出

- **怎么做。** 终端里 `"$APPIMAGE"`。窗口出来后，隐私框点 **Turn all off**：「Anonymous usage statistics」默认是开的，点 Continue 会当即发一条匿名日活上报（K-021）。上游出了新版时，几秒后还会弹更新框，点 **Not now**；别直接回车，焦点在 Download 上（K-026）。然后点托盘图标 → **Quit DS Bot**。**关窗口不算退出**：DS-Bot 会留在托盘里，引擎照样在跑（K-042）。
- **没出窗口，报 `dlopen(): error loading libfuse.so.2`。** Ubuntu 23.04 起默认不带 FUSE。装上它（24.04 是 `libfuse2t64`，22.04 和 23.x 是 `libfuse2`）；或者在下载目录里 `./DS-Bot-0.4.7-linux-x86_64.AppImage --appimage-extract`，之后改用 `"$HOME/squashfs-root/AppRun"` 启动。解包约 7 秒，占 1.4 GB。
- **核对。** `ls "$HOME/.ds-bot/profiles/ds-bot"/{package.json,pnpm-workspace.yaml,cordis.patch.yml}`，三个文件都在。
- **自动版。** 没有托盘，用调试接口退出，等同 Quit；判据是退出后没有 `state.lock`、骨架文件在。

### S2 [Hivebot] 让 DS-Bot 进程看得到网关 key

- **怎么做。** 两种办法，命令见安装教程第 2 步。方法 A：写进 `~/.config/environment.d/`，重新登录后对整个桌面生效。它依赖桌面会话由 systemd 的用户实例管理，重新登录之后的端到端没有实测完，登录后请先跑自检。方法 B：每次从终端带着变量启动，变量只留在当前这个终端里。
- **自检**（DS-Bot 运行中执行）：

```sh
for p in $(pgrep -f 'resources/app/src/host[.]mjs'); do tr '\0' '\n' < /proc/"$p"/environ | grep -c '^DSH_LITELLM_API_KEY='; done
```

  每个正在运行的引擎输出一行：`1` 是传到了，`0` 是没传到，没有输出是没找到引擎。
- **怎么说。** 这一步最容易漏。没做对时，Chief 首屏只有「Sign in to DeepSeek」这类官方按钮，没有我们的模型。这是进程没读到变量，**不是 key 错**。
- **自动版。** key 只放在脚本进程的环境里，由「用户终端」带给 DS-Bot，不落文件、不打印；启动后跑同一条自检，读数不是 1 就判不过。

### S3 [Hivebot] 安装

- **怎么做。** `scripts/dsbot-provision/provision.sh "$HOME" --appimage "$APPIMAGE"`。DS-Bot 必须已经完全退出，否则安装器拒绝（`FAIL: DS-Bot 正在这个 home 上运行`），什么都不动。
- **看什么。** `version: DS-Bot 0.4.7（验证过）`：安装器先核对 DS-Bot 的版本，没验证过的版本不装。`plugin:  installed dsh-superagent from …`。`bundle:  backed up the original package.json …` 和 `patch:   backed up the original to cordis.patch.yml.pre-hivebot`：接入前的两份原件留了备份，撤销时放回。`record:  wrote …/.hivebot-install.json`：记下装的时候 DS-Bot 是哪个版本。
- **怎么说。** 安装器改的只有三处：模型路由和插件登记（并进 `cordis.patch.yml` 和 `package.json`）、插件文件、安装记录。Chief 仍是 DS-Bot 原生的主 bot，派活走 DS-Bot 自己的编排。新 clone 的仓库第一次会多一步 `building superagent (lib/ missing)`，时间花在下载依赖上。

### S4 [DS-Bot] 启动，选模型，等开场

- **怎么做。** `"$APPIMAGE"`，用了方法 B 就在同一个终端里。几秒后的更新框点 **Not now**。首屏是「Hi, I'm Chief. Pick a model for me first.」：点 **LiteLLM (local)** 分组里的 **glm-5.3-flash**，几秒后出 Chief 的第一条消息。开场的话每次不一样。
- **留什么。** 截图一张，Chief 的第一条消息。
- **自动版。** 判据：首屏文字里出现 `glm-5.3-flash`；点它之后「Pick a model for me first」消失、页面文字超过 200 字，算出开场。

### S5 [Hivebot] 健康检查和模型检查

- **怎么做。** 另开一个终端。DS-Bot 运行中执行 `DSBOT_HOME="$HOME" scripts/health-check.sh`，最后一行应是 `RESULT: SuperAgent 就绪`。再跑 `scripts/model-check.sh`（这个终端里也要有 key），最后一行 `RESULT: 模型链路通`。
- **看什么。** 健康检查的 `[0/5 版本]` 一行对的是「装插件时」和「现在运行」的 DS-Bot 版本；`[4/4 SuperAgent] … orchestrator=ready` 是插件的读数；`[3/4 面板] 跳过` 是桌面安装拿不到 token，属正常。模型检查不经过 DS-Bot，直接问网关三句：连得上吗、认不认这个 key、有没有这个模型；然后真发一句话。
- **怎么说。** **这是整个演示里唯一能「看见」插件的地方。** 下一步主路径里插件不做任何界面上的事，所以验收项 AC-3「界面上看得到插件做的事」到现在还没有通过。

### S6 [DS-Bot] 主路径：建成员，建群，派活，拿结果

1. **建成员。** 点侧栏**顶部**工具条上的 **＋** 圆形图标按钮（悬停提示是 **New…**）→ **Create new Bot** → 名字框里只有灰色的占位文字「New Bot」，打上 `Recorder-A` → **Create**。建好后直接打开它的设置页。这个表单里没有职责栏：职责在 **Profile → Instructions** 里填，填完点到页面别处才保存，会出一条「Profile updated」。
2. **建群。** 还是点那个 **＋**（**New…**）→ **Create group chat** → 顶上的输入框提示 **Choose the group admin**，先点 **Chief**（先点进去的会成为群管理员；它那一行右边的 **Make admin** 不用点），再点 `Recorder-A`，各成一个可以叉掉的小标签；选完第一个成员后才会出现 **Create group chat** 按钮，点它。下面那个消息输入框留空，填了字会当成这个群的第一条消息发出去。建好后 Chief 标着 **Admin**，它会先打一句招呼。
3. **派活。** 在这个群的输入框里打一个 `@`，弹出的成员列表里点 **Chief**，接着打任务，发送。Chief 刚打完招呼时，发送键暂时是「Stop generating」，等它说完再发。
4. **看结果。** 团队工作区 `~/DS Bot/` 里出现 `classroom-A.txt`，只有一行；群里 `Recorder-A` 回复文件名，Chief 核对后收尾。Chief 多半会接着说一句收尾、多半带上文件名；**有时它不出声**——那是 DS-Bot 的设计（没什么要告诉用户时，它只回一句界面上不显示的内部标记 `[PASS]`），不是丢了消息。讲的时候以群里的回报和文件为准；自动版的判据看的是成员交活之后 Chief 在群里的会话记录里回过话（回那句不显示的标记也算）。

- **怎么说。** 谁在干什么：接活和派活的是 Chief；写文件（`write`）、回群（`post_to_group`）的是成员 Recorder-A，用的都是 DS-Bot 自带的工具。成员干活时，侧栏它那一行写着「On it…」，它的会话页有带计时的状态行和停止键：是在忙，不是卡住。
- **可能会被问到的一点。** 新建的成员开场那一轮多半会向你提一个问题：它用了「向用户提问」那个工具时，侧栏它那一项标着「Waiting for your answer」和问号（K-044）；只是打一句话来问的，侧栏就没有这个标记（2026-12-10 两种都见过，演示前先看一眼是哪一种）。不用回答，它照样接群里的活；想让侧栏干净，就去它的私聊里回一句。
- **别做的事。** 成员干活途中不要退出或重启 DS-Bot：恢复之后它会把这件活从头再做一遍，有副作用的步骤可能做两遍（K-033）。演示数据是「创建文件、只写一行」，重做也是安全的。
- **留什么。** 截图三张：成员建好、群和那句话、群里的回报；结果文件的内容；健康检查的读数。
- **自动版。** 调主路径判据 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh`，判八项：结果文件是成员用自己的工具写的；Chief 委派过；群里成员回报了文件名；Chief 收了尾；插件没有往对话里插话；Chief 主会话最新一次请求是原生的；带文件名的人发消息（经群转投到 Chief 那一段）恰好 1 条，没有重复；没有工具报错。

### S7 [Hivebot] 撤销接入（回滚演示）

- **怎么做。** 完全退出 DS-Bot，然后 `scripts/dsbot-provision/uninstall.sh "$HOME" --appimage "$APPIMAGE"`。
- **看什么。** `bundle:  restored … package.json … （逐字节回到接入前）`、`patch:   restored … cordis.patch.yml …`、`record:  removed …`、`state:   kept … superagent-state`（编排数据默认留着）。
- **怎么说。** 撤销只摘安装器写的东西。DS-Bot 自己的数据不动：成员 Recorder-A、群里的对话、结果文件都还在。

### S8 [DS-Bot] 撤销之后照常启动

自动版在这一步先点掉更新框（Not now）再读页面、截图；更新框没点掉时打一行 NOTE。

- **怎么做。** `"$APPIMAGE"` → Not now → 界面出来，侧栏里 Chief 和 Recorder-A 都在。
- **怎么说。** 现在是接入前的 DS-Bot。要再接入，重跑第 3 步。
- **留什么。** 截图一张。

- **自动版（S7、S8）。** 逐项核对：插件目录和安装记录没了；`state.json` 里还有 Recorder-A；团队工作区里的 `classroom-A.txt` 还在；再启动一次，页面上有 Chief。
## 5. 回滚

先确认回滚方式，再开始演示。三层，按需要选：

| 层 | 什么时候用 | 怎么做 | 结果 |
|---|---|---|---|
| 撤销接入 | 演示完了，不想要插件和模型路由 | 完全退出 DS-Bot，`scripts/dsbot-provision/uninstall.sh "$HOME" --appimage "$APPIMAGE"` | 安装器写的东西摘干净，`profiles/ds-bot` 回到接入前（AC-6 的判据逐项比过）；DS-Bot 自己的会话、成员、设置照留；编排数据默认留着，加 `--purge-state` 才删 |
| 还原数据目录 | 装之前存过备份，想回到那一刻 | 装之前：`cp -a ~/.ds-bot ~/.ds-bot.bak-$(date +%F)`。还原：完全退出 DS-Bot，用备份换回 `~/.ds-bot` | 整个数据目录回到备份的时候。换回备份这一步本身没有单独实测 |
| 还原快照 | 用的是一次性账户或虚拟机 | 先把证据复制到快照之外，再还原课前快照 | 整台机器回到课前 |

重复跑安装器是安全的：它只更新自己写的那几项（安装教程第 3 步）。撤销后逐字节还原有单独的判据和证据：`work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/`。

## 6. 出问题时怎么说

都照安装教程第 7、8 节。每一种都有可重放的判据，证据在 `work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/` 和 `m3-crash-recovery-2026-12-08/`。演示前建议自己各制造一次，亲眼看一遍。

| 现场看到 | 实际是什么 | 怎么办 | 实测 |
|---|---|---|---|
| 「Could not reach the model service.」，上面一条「Retried (5/5) after 8s」 | 网关没起来，或地址写错 | 把网关启动好，回到对话点 **Retry**，不用重启 DS-Bot | 发消息后约 20 秒出现；Retry 后 6 秒回话 |
| 「LiteLLM (local) refused this request (400).」，下面一行「No connected db.」 | **key 不对** | 核对 `DSH_LITELLM_API_KEY`；改完要完全退出再打开 DS-Bot，它只在启动时读这个变量；再点 Retry | 发消息后 1 秒左右出现；Retry 后 5 秒回话 |
| 头像一直转，只有「Working out a plan… 3m 5s」这样的计时，没有报错 | 请求发出去没有回音：断网，或网关卡住 | 网络恢复后它自己接上；不想等就点输入框右边的停止按钮 | DS-Bot 每 5 分钟才判一次超时，是上游默认；恢复后 4 秒回话。见 K-031 |
| 首屏没有「glm-5.3-flash · LiteLLM (local)」这个按钮 | DS-Bot 进程没读到 key，第 2 步没生效 | 做第 2 步，完全退出后重新打开 | 和「key 错」不是一回事 |
| 安装器停下，说这个 DS-Bot 的版本还没验证过 | 拿到的 DS-Bot 不在验证清单里 | 换回安装教程「准备」里那个版本；或者加 `--allow-unverified` 照装，装完先跑健康检查 | 什么都不动就退出，退出码 2 |
| 装好之后又换了 DS-Bot 的版本 | 健康检查第一行 `[0/5 版本]` 写「不一致」 | 换回装的时候那个版本，或者在现在的版本上重跑第 3 步 | 其余读数正常时退出码不变，RESULT 后面跟一句提醒 |
| 界面回到启动窗口：「The local engine stopped … Try again」 | 引擎崩溃或被强制退出，它不会自己重启 | 点 **Try again**，约 2 秒起来；有活被打断时，Chief 的对话里有一张「Paused delegation」卡片，看一眼目标没问题就点 **Continue** | Try again 后 1.9 秒；Continue 后 16 到 64 秒结果文件落盘。不点 Continue 不会续跑，这是设计（K-029） |

## 7. 已知缺陷：演示里怎么说、怎么绕

| 编号 | 现象 | 演示里怎么办 |
|---|---|---|
| K-021 | 隐私框里「Anonymous usage statistics」默认开 | 首启点 Turn all off，并当场说明 |
| K-022 | 让 Chief 建一个 Bot 要 85 秒；手动建的 Bot 直接进设置页，表单里没有职责栏；建群对话框里成员列表会重排，群没有名字；Settings 第一次打开时有引导气泡挡点击 | 主路径里手动建成员，几秒；职责到设置页里填；不靠群名找群 |
| K-023 | 引擎重启后，DS-Bot 自动续跑被打断的 turn；同一个 turn 被打断 3 次后不再自动续跑；换会话段（`/new-part`）在 Chief 刚空下来时会被拒 | 演示里不重启引擎；要换会话段，等 10 秒再点 |
| K-026 | 上游出了新版时，每次启动都弹更新框 | 每次启动点 Not now；别回车 |
| K-029 | 引擎崩溃后不自己重启；被打断的委派变成要人决定的暂停卡片 | 照「Try again → Continue」两步走，见第 6 节 |
| K-031 | 断网时要等 5 分钟才出第一次超时提示，期间像卡死 | 演示前确认网络；不在演示里制造断网 |
| K-033 | 活做到一半时重启，成员把整件事从头重做，有副作用的步骤可能做两遍 | 成员干活途中不退出、不重启；演示数据选可重复执行的 |
| K-042 | Linux 上退出只走托盘菜单 | 课前确认托盘图标看得见；看不见时按安装教程第 1 步的办法结束进程 |
| K-044 | 新建的成员开场会提问，侧栏挂着问号 | 当场说明它照样接活；想干净，课前在它的私聊里回一句 |

**自动版怎么对待这些缺陷。** 脚本把能绕的都绕了，并且在日志里留一行说明：首启的隐私框点成 Turn all off（K-021）；更新框点 Not now（K-026，撤销后再启动那一步也点）；建群时输入框留空（见第 4 节 S6：输入框里有字会被当成首条消息发进群）；等结果落盘、群安静之后才退出（K-033）；派活时点名让 Chief 委派，不直接点名成员（验收表 AC-4 与主路径证据里的派活方式一致）。脚本绕不了、也不该绕的：K-044（成员的开场提问没人回答它照样接活）、K-023（引擎重启后自动续跑被打断的 turn）、K-029（引擎崩溃后不自己重启）、K-031（断网多久判超时要用户定）、K-042（Linux 退出只走托盘）。

## 8. 自动版：怎么跑，怎么读

```sh
git clone https://github.com/CrepuscularIRIS/Hivebot && cd Hivebot
DSH_LITELLM_API_KEY="<你的 key>" bash scripts/demo/demo-run.sh <运行目录> </路径/DS-Bot-0.4.7-linux-x86_64.AppImage> 3
```

- **前提**：Linux x64；`curl git Xvfb xwd bc python3 sha256sum`，以及测试员用的 `node` 和 `ffmpeg`；能访问 github.com、npm 源和网关。key 只进进程环境，脚本不读仓库里任何 `.env`，也不打印。
- **它模拟的「干净机器」**：每一遍一个全新的 home；PATH 里只有系统目录；不继承任何 `DSH_*` 变量；没有 DBus；用自己的 Xvfb（默认 `:96`）。
- **开头的两道守卫**：这台机器上已经有 DS-Bot 在运行、或者调试口（默认 `9336` 和它的下一个口）被占用时，脚本拒绝启动、什么都不动，退出码 2。它靠进程名和端口找自己起的那个，连错了就是别人的。
- **它做什么**：clone 公开仓库一次（各遍共用），在下载目录里核对 AppImage 的 sha256（期望值取安装教程里写的那个），然后每一遍走 S1 到 S8。
- **怎么读结果**：屏幕和 `<运行目录>/demo.log` 同步。每一遍一行 `TIMES [n] …`，是各步的用时。最后一行 `RESULT: PASS on DS-Bot <版本> × N（repo <短 sha>；<os>；运行目录 …）`（第 21 轮起这一行由判定库 `scripts/lib/verdict.sh` 出，语序和之前留证里的 `RESULT: PASS × N on DS-Bot …` 不同）。**只有最后一行是 `RESULT: PASS on DS-Bot <版本> × N`、进程退出码是 0，才算通过**；`RESULT: REFUSED` 是前提不成立；写 `ABORTED` 的是没跑完，不能当通过。
- **退出码**：0 每一遍都通过；1 跑完了、有判据不过；2 用法或前提不成立（上面两道守卫也在这里）；3 缺 key、缺文件；4 中途没跑完。
- **原始输出在哪**：`steps/` 是安装、健康检查、模型检查、撤销的输出，按遍编号；`run-N/main-path.txt` 和 `run-N/main-path/` 是主路径判据的输出、会话证据和四张截图；`shots/` 是每一遍挑出来的几张。没通过的那一遍不删 home，日志里写了现场路径。
- **可调**：`DISP`、`CDP_PORT`（主路径判据用它的下一个口）、`NODE`、`FFMPEG`；遍数 1 到 10。

## 9. 实测用时

自动版留证的那一次（2026-12-09，连跑 3 遍）的读数如下，单位是秒。跑这 3 遍的脚本比提交里的那一版早一处改动（撤销后启动时先点掉更新框再截图），见证据目录的「更正」。这是在开发机的 Xvfb 里跑出来的，只作量级参考：

| 步骤 | 第 1 遍 | 第 2 遍 | 第 3 遍 | 说明 |
|---|---|---|---|---|
| clone 仓库（三遍共用一次） | — | — | — | 58.01 秒 |
| S1 首启并退出 | 16.9 | 16.9 | 16.9 | 含缺 FUSE 之后解包的 6.5 到 7.1 秒 |
| S3 安装 | 28.5 | 10.4 | 11.4 | 第 1 遍含构建插件；后两遍的仓库里已经有构建产物 |
| S4 点模型到出开场 | 6.0 | 5.5 | 7.7 | 启动到窗口另计，约 1 秒 |
| S5 健康与模型检查 | 5.3 | 3.5 | 3.3 | 含模型检查的真发一句 |
| S6 主路径 | 62.3 | 73.8 | 65.0 | 建成员、建群、派活、等文件落盘、等群安静 |
| S7 撤销 | 1.7 | 1.6 | 1.6 | |
| S8 撤销后启动 | 8.6 | 8.6 | 8.6 | |
| 每一遍合计 | 146.7 | 137.5 | 131.7 | 不含 clone |

S2 不占时间，key 已经在环境里。整次运行 486.3 秒，是 clone 58.01 秒加三遍，不含下载 AppImage（本机另测 178 秒）。

读这张表要知道的三件事：

- 主路径一步波动最大：这次三遍是 62.3 到 73.8 秒，今天各次运行在 57.8 到 86.0 秒之间。快慢在模型：建成员、Chief 派活、成员写文件、群里回报，各要几轮对话。
- 第 1 遍的安装比后两遍多十几秒，那是在构建插件。三遍共用一次 clone，后两遍的仓库里已经有构建产物；真机上第一次安装就是第 1 遍的样子。
- 首启并退出一步里含「缺 FUSE 之后解包」的 6.5 到 7.1 秒。有 FUSE 的机器上没有这一段。

预装的机器上，照人工版从 S4 走到 S8，按这些读数是 84 到 93 秒。这只是自动版的量级，不是人工版的计时：人工版在真桌面上还没有排练过。

课堂 30 分钟怎么排，这里不给计时表，因为没有排练过。能确定的只有量级：预装的机器上，演示主体在 5 分钟以内；现场装另加 3 到 5 分钟，取决于网络。

## 10. 局限与没做的

- **人工版没有在真桌面上照着排练并计时。** 自动版的「手」和 AC-1 实走用的是同一套，但那是在 Xvfb 里，没有托盘和窗口管理器。
- **复跑人是写脚本的 AI 助手本人**（主 agent），没有独立复跑（AC-10）。
- **实测机是开发机**（Ubuntu 24.04.5，Xvfb），上面同时有 GPU 训练在跑。用时只作量级参考。
- **模型的回答有随机性**：Chief 的开场、成员的开场提问每次不一样；主路径一步在 57.8 到 86.0 秒之间。
- **仓库只 clone 一次、三遍共用**：「首次安装含构建插件」只走了第 1 遍。
- **只认 DS-Bot 0.4.7**。上游已经发了 0.4.8 和 0.4.9，都还没跟（见 KNOWN-ISSUES 开头）。
- **Windows 场次没有做。** 另一个会话有一份草稿在 PR #29 里，没有合并，本文不重复它。
- Linux 上没有发行包，装只能 `git clone` 整个仓库（K-043，待用户定）。

## 11. 出处

- 步骤和界面上的事实：安装教程 `scripts/dsbot-provision/README.md`（第 1 到 8 步、排障表）；主路径在界面上的走法 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/README.md`。
- 用时：`work/p10-product-polish/evidence/m5-demo-2026-12-09/`（第 20 轮，连跑 3 遍的原始输出）；安装段 `m1-clean-install-2026-12-09/`。
- 出问题时怎么说：`m3-fault-injection-2026-12-08/`、`m3-crash-recovery-2026-12-08/`。
- 回滚：`m6-uninstall-restore-2026-12-09/`（撤销逐字节还原）。
- 已知缺陷：`docs/product/KNOWN-ISSUES.md`。验收结论：`docs/product/ACCEPTANCE.md`。
