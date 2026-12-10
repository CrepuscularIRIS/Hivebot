# DS-Bot 预配置安装（Linux 桌面）

一条命令把 DSH SuperAgent 接进官方 DS-Bot（实证 0.3.8 与 0.4.7）：写好模型路由、装好插件、注册 bundle。
装完后 Chief 仍是 DS-Bot 原生主 bot，多 bot 编排走 DS-Bot 原生 TEAM_TOOLS；SuperAgent 盯着 Chief 会话做 watch 记账——只记账，不替 Chief 派活，也不往 Chief 的对话里插话。眼下的限制见文末「已知限制」。

**下面几段引用块是作者的实测记录，给维护者看的；第一次装可以跳过，从「准备」开始读。**

> 实证：2026-11-24，Ubuntu 24.04.5 + DS-Bot 0.3.8 AppImage，用本页命令从空 home 走通；证据在 `work/retest-4b922fde/evidence/provision-runtime/`。文中唯一没走到的一步（方法 A 重新登录）已单独标注。
>
> 2026-12-09：模拟一台干净机器（全新的 HOME、PATH 里没有 node / pnpm、不继承任何 DSH 变量）照本页从 clone 走到第 5 步，从 clone 到健康检查通过 142 秒（脚本的计时，不含下载 AppImage，也不含人读文档、点界面的时间；clone 58 秒、缺 FUSE 后解包 7 秒、首次安装含构建插件 27 秒、点模型后 11 秒出开场）；换一次重跑 134 秒。这一路撞到的几处别扭已经改进本页：怎么退出（第 1 步）、缺 FUSE（准备与排障第一行）、sha256 在哪个目录核对。证据与可重放的判据脚本见 `work/p10-product-polish/evidence/m1-clean-install-2026-12-09/README.md`。
>
> 2026-12-10（第三次，换一个没见过这个项目的「新人」——一个子代理——只照本页和根 README 走；下面的用时从开始做算起，clone 和下载都在内）：装好 10 分 43 秒，健康检查通过 14 分 20 秒，走完第 5b 步主路径约 17 分 42 秒。其中下载 424 MB 的 AppImage 196 秒、解包 91 秒（机器在跑别的任务），其余是读文档和界面操作。上面那个 142 秒是脚本的计时，不含下载 AppImage，也不含人读文档、点界面的时间。它一路没卡死，提了 10 个卡点（11 条建议），都处理了：9 条改在这一页（第 1 步先关自动更新、＋ 按钮在哪、建群对话框、健康检查在桌面安装上的输出等），其余在 `model-check.sh` 和根 README；行首编号的统一没改，记成 K-061。证据见 `work/p10-product-polish/evidence/m19-newcomer-walk-2026-12-10/README.md`。
>
> 2026-12-09（第二轮）：**不带任何环境变量**、在 DS-Bot 自己的设置里粘 key（第 2 步的「另一种给法」）、网关换成验收方自带的另一个 OpenAI 兼容网关（地址、模型名都和默认不一样），从第 1 步走到第 5 步通过，再走第 5b 步主路径通过（建成员、建群、派活，30 秒落盘）。同一天查清了自动更新的行为（见「自动更新」一节）。证据在 `work/p10-product-polish/evidence/m9-first-run-2026-12-09/`。
>
> 2026-12-08：换成 DS-Bot 0.4.7 AppImage 重走——空 home 从第 1 步走到第 5 步通过，0.3.8 的旧 home 不重跑安装器、直接用 0.4.7 启动也通过；证据在 `work/p10-product-polish/evidence/`（`base-eval-2026-12-08/`、`m1-installer-upgrade-2026-12-08/`）。本页按 0.4.7 写，和 0.3.8 不一样的地方单独标出。
>
> 2026-12-10（第四次，换另一个「新人」照改过的本页又走了一遍）：从开始做算（clone 和下载都在内）：装好并验证 14 分 49 秒（含 clone 64 秒、下载 168 秒），主路径拿到结果 26 分 08 秒——其中约 8 分钟是它和操作界面的工具较劲，不是文档的问题。它提的意见也改进了本页。唯一没走成的命令是第 1 步 ① 的直接运行 AppImage（这台机器缺 FUSE），之后照排障表第一行用解包目录里的 `AppRun` 启动。

## 准备

| 项 | 说明 |
|---|---|
| 系统 | Linux x64 桌面（实证 Ubuntu 24.04.5）。提醒：Ubuntu 23.04 起默认不带 FUSE，AppImage 直接运行会报 `dlopen(): error loading libfuse.so.2`、不出窗口——干净的 24.04 上第一次运行就会遇到。两条路见排障表第一行 |
| DS-Bot | 官方 0.4.7 AppImage（2026-12-04 发布，424,589,857 字节）：[DS-Bot-0.4.7-linux-x86_64.AppImage](https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.7/DS-Bot-0.4.7-linux-x86_64.AppImage)。下载后在它的目录里核对：`echo "9b6162a6e42b150586f9bb9537b7c0f0032bf5f5a753b024ce98cbf4f343cef0  DS-Bot-0.4.7-linux-x86_64.AppImage" \| sha256sum -c`（应打印 `…: OK`）。命令行下载：`curl -L -o DS-Bot-0.4.7-linux-x86_64.AppImage <上面的下载地址>`。上游仓库已从 Fei2411/DS-Bot 迁到 Fei-Craft/DS-Bot，旧链接会跳转。 |
| 模型网关 | 任意 OpenAI 兼容网关及其 key。默认 `http://127.0.0.1:4001/v1` + 模型 `glm-5.3-flash`，不一样就用 `--base-url` / `--model` 指过去。网关不随本仓库分发。 |
| 网络 | 能访问 npm registry（首次安装要先下载开发依赖构建插件，再下载插件依赖；都按锁文件走，默认 npmmirror 镜像；换源设环境变量 `NPM_CONFIG_REGISTRY`） |
| Node / pnpm | 不用装——`--appimage` 让安装器临时借用 AppImage 自带的 node v24.21.0 / pnpm 11.7.0 |

```sh
git clone https://github.com/CrepuscularIRIS/Hivebot && cd Hivebot
APPIMAGE="$HOME/DS-Bot-0.4.7-linux-x86_64.AppImage"   # 换成你的 AppImage 路径
chmod +x "$APPIMAGE"
```

下文的 `$HOME` 就是启动 DS-Bot 时用的 home（数据在 `~/.ds-bot`）。

仓库有 0.5 GB 上下（大半是历史证据和归档），clone 要一分钟上下；真正装进 DS-Bot 的插件只有 1.3 MB 左右。

## 安装

### 1. 首启 DS-Bot 一次，然后完全退出

```sh
bash scripts/dsbot-provision/auto-update.sh off   # ⓪ 先做这一行：关掉 DS-Bot 的自动更新（只写它的一个设置文件；想打开用 on，看状态用 status）
"$APPIMAGE"    # ① 窗口出来后完全退出 DS-Bot（关窗口不算退出，怎么退见下面）
ls "$HOME/.ds-bot/profiles/ds-bot"/{package.json,pnpm-workspace.yaml,cordis.patch.yml}
```

首启会生成 profile 骨架（上面三个文件），第 3 步就写在这份骨架上。跳过会报 `FAIL: DS-Bot profile skeleton missing`。

**先关自动更新，再首启**（原因见「自动更新」一节）：直接运行 AppImage 的机器上，DS-Bot 第一次启动后就开始下载新版本，第一次退出时把 AppImage 换成没验证过的新版本、删掉旧的，第 3 步里的 `$APPIMAGE` 就指向一个不存在的文件了。先做上面第一行就不会。已经先启动过了的，照「自动更新」一节第 2、3 条处理。

**「完全退出」怎么做。** 关掉窗口不算退出：DS-Bot 会留在系统托盘里，引擎照样在跑，这时去跑第 3 步会被拒绝（`FAIL: DS-Bot 正在这个 home 上运行`）。要点托盘图标 → **Quit DS Bot**。Linux 上 DS-Bot 没有菜单栏，也没有退出的快捷键——退出只走托盘菜单，这是上游的设计。桌面上看不到托盘图标（有的 GNOME 桌面默认不显示）时，只能结束进程。先看清主进程是哪一个：`pgrep -af 'squashfs-root/dsbo[t]'`（写成 `dsbo[t]` 是为了不让这条命令匹配到它自己）。列出来的有好几个，**不带 `--type=` 的那一个才是主进程**；对它的进程号发 `kill -TERM <进程号>`（上面是解包运行的写法；直接运行 AppImage 时主进程叫什么、怎么找，没有实测）。不要图省事用 `pkill -f squashfs-root/dsbot` 一把全杀——机器上同时跑着别的 DS-Bot 时会一起被杀。2026-12-09 实测：主进程收到 SIGTERM 后约 10 秒，引擎自己收干净，不留 `state.lock`；2026-12-10 再测是 3 秒。退出后跑上面那行 `ls`，三个文件都在就对了。

0.4.7 首启只弹一次「Help improve DS Bot」隐私框：「Anonymous usage statistics」默认是开的（点 **Continue** 当即发一条匿名日活上报：随机 ID、版本、系统、bot 数量档位、用了哪些内置功能），「Anonymous error reports」默认关。不想参与就点 **Turn all off**（0.4.7 上点完对话框就关了，不用再点 Continue）；以后可以在 Settings → About DS Bot → Privacy 改。

没先关自动更新的话，上游出了新版本时，0.4.7 每次启动还会在几秒后弹一个「DS Bot x.y.z is out」更新对话框（2026-12-09 是 0.4.9，上游出了新版就会变；焦点在 **Download** 上，别直接回车），点 **Not now** 关掉——只关这一次，下次启动还会弹。**上面第 1 步第一行先关了自动更新，这个框就不弹了**（2026-12-10 实测两次启动都没有）。这是解包启动时的样子；直接运行 AppImage 时它还会自己下载并换上新版本（见「自动更新」）。

> 还在用 0.3.8：首启弹的是「DS Bot 0.3.10 is out」更新对话框（默认焦点在 **Download** 上，别直接回车），点 **Not now** 关掉。

### 2. 把网关 key 交给 DS-Bot（两种给法，选一种）

key 有两种给法，**选一种**就行：

- **在 DS-Bot 的设置里粘进去（不用配环境变量；第 3 步之后、第 4 步启动后再做也来得及）。** 打开 DS-Bot → 首屏的 **Open settings to set up a custom model**（或侧栏底部的齿轮 → **Models**）→ **LiteLLM (local)** → **API key** 里粘进 key、回车，出现 **● Key set** 和 **✓ Saved** 即可，不用重启。0.4.7 把它存在 `~/.ds-bot/.credentials.yaml`（权限 600；文件里是明文，别把这个文件给别人）。
- **用环境变量** `DSH_LITELLM_API_KEY`（模型路由里写的就是「从这个变量取」）。这个变量得在 **DS-Bot 进程**的环境里；终端里临时 `export` 的值，桌面图标启动的 DS-Bot 是看不到的。开发验收（文末）走的是这一种。

用环境变量的话，做法如下：

方法 A —— 写进 systemd 用户环境，重新登录后对整个桌面会话生效（一次设好；**下面这条命令会把 key 留在 shell 历史里**，介意的话用方法 B；记成 K-062）：

```sh
mkdir -p ~/.config/environment.d
(umask 077; printf 'DSH_LITELLM_API_KEY=%s\n' '<你的 key>' > ~/.config/environment.d/50-hivebot.conf)
ls -l ~/.config/environment.d/50-hivebot.conf    # 权限应是 -rw-------
# 注销后重新登录
```

方法 B —— 每次从终端带着变量启动（变量只留在当前这个终端里，关掉终端就没了）。先只运行下面这一行并**回车**，等光标换到下一行（没有任何提示、也不回显）再粘 key、再回车。顺序不能反：命令还没回车就把 key 粘进去，key 会留在命令行上——屏幕上看得见，回车后被当成命令执行，还会进 shell 历史（一行、两行都一样）：

```bash
read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY
```

然后在同一个终端里启动（下面是装了 FUSE 的机器的写法；缺 FUSE 的机器改用解包目录里的 `AppRun`，见排障表第一行）：

```sh
"$APPIMAGE"
```

自检（DS-Bot 运行中执行；每个正在运行的 DS-Bot 引擎输出一行，`1` = 变量已传到该引擎，`0` = 没传到；没有任何输出 = 没找到引擎进程）：

```sh
for p in $(pgrep -f 'resources/app/src/host[.]mjs'); do tr '\0' '\n' < /proc/"$p"/environ | grep -c '^DSH_LITELLM_API_KEY='; done
```

> 实证范围：方法 B 与自检命令实测通过（不带变量时首屏只有 Sign in to DeepSeek 等官方按钮，没有我们的模型）。方法 A 依赖图形会话由 systemd 用户实例管理（本机 Ubuntu 24.04 X11 GNOME 确认如此，别的桌面环境未验证），**没做重新登录后的端到端实测**——登录后请跑自检，输出 `0` 就先用方法 B。

### 3. 安装

```sh
scripts/dsbot-provision/provision.sh "$HOME" --appimage "$APPIMAGE"
```

它做五件事：往 `cordis.patch.yml` 里并入三项（LiteLLM 模型路由 + 默认模型 + SuperAgent 的 stateDir/dataDir；接入前的原文件备份成 `cordis.patch.yml.pre-hivebot`，已有旧备份时先改名留档、不覆盖）→ 把插件源复制到 `~/.ds-bot/superagent-src` 并装进 profile → 注册进 `package.json` 的 `dsh.profile.bundles`（第一次接入时先把 `package.json` 原件备份成 `package.json.pre-hivebot`，撤销时逐字节放回）→ 把「装的时候 DS-Bot 是哪个版本」记进 profile 的 `.hivebot-install.json` → 打印结果。重复跑是安全的：插件源码变了就原地重装，patch 只更新安装器自己写的那三项。patch 是最后一步才替换的——前面任何一步失败，原文件都不动。

> `cordis.patch.yml` 不只安装器在写：DS-Bot 的设置界面、插件启停开关写的也是这个文件。安装器只并入/更新自己那三项（`patch-merge.mjs`），重跑和撤销都不碰其余条目。做条目级合并要借 DS-Bot 自带的 yaml 库——**没带 `--appimage` / `--app-dir`** 而文件里已经有 DS-Bot 写入的条目时，安装和撤销都会拒绝并提示加 `--appimage`（首启的空骨架不受影响）。并入后的文件由 yaml 库重新排版（换行统一成 LF、超长行重排），内容不变，权限是 `0600`（里面有你自己 provider 的 key）；安装器那几个键上的行尾注释会随键的替换丢掉，写在别处的不受影响。

新 clone 的仓库里插件还没有构建产物，第一次跑会先多一步，打印 `building superagent (lib/ missing)`：下载开发依赖、构建插件，耗时就花在这一步，取决于网速。构建会在仓库目录的 `app/superagent/` 下留下约 140 MB 的依赖和构建产物（已被 .gitignore 忽略，`git status` 看不到）；装进 DS-Bot 的是另一份拷贝，之后删掉仓库目录也不影响已装好的 DS-Bot。以后重跑直接跳过，除非源码比构建产物新（比如 `git pull` 之后）——那时会自动重建再装，装进去的不会是旧构建。

DS-Bot 必须已完全退出，否则脚本会拒绝：`FAIL: DS-Bot 正在这个 home 上运行`。

安装器动手之前先核对 DS-Bot 的版本，输出里有一行 `version: DS-Bot 0.4.7（验证过）`。验证过的版本列在 `scripts/dsbot-provision/verified-versions.txt`（现在是 0.3.8、0.4.7）。拿到的 DS-Bot 不在清单里（比如刚发布的 0.4.8）时，安装器停下、什么都不动，并给出两条路：加 `--allow-unverified` 照装——装完先跑第 5 步的健康检查，读数不对就换回验证过的版本；或者换用「准备」一节里的那个版本。没带 `--appimage` / `--app-dir`、又没有正在运行的引擎时它读不到版本，会如实写「这次不核对」。

### 4. 启动 DS-Bot，给 Chief 选模型

```sh
"$APPIMAGE"    # 用了方法 A 的话，桌面图标启动也行
```

用环境变量的话，装好后的第一次首屏是「Hi, I'm Chief. I don't have a model yet. How do you want to set one up?」——点 **Open settings to set up a custom model** 粘完 key、关掉设置后立刻变成下面这句（不用重启）；或者完全退出 DS-Bot，带着变量重新打开。

Chief 首屏是「Hi, I'm Chief. Pick a model for me first. You can change it later in my details.」，输入框提示「Pick a model and Chief can start.」——点这句话下面「LiteLLM (local)」分组里的 **glm-5.3-flash** 按钮，约 7 到 11 秒出开场（2026-12-09 三次实测 8 到 11 秒）。没带 key 时首屏写的是「Hi, I'm Chief. I don't have a model yet. How do you want to set one up?」，只有 Sign in to DeepSeek 这类官方按钮。看不到这个分组（只剩 Sign in to DeepSeek、Open settings to set up a custom model 这类按钮）= 第 2 步没生效，见排障第一行。

> 0.3.8：首屏是「Pick a model for me first」，先点 **Not now** 关掉更新对话框，再点 **glm-5.3-flash · LiteLLM (local)**。

### 5. 验证

```sh
DSBOT_HOME="$HOME" scripts/health-check.sh
```

DS-Bot 运行中执行，期望最后一行 `RESULT: SuperAgent 就绪`。你这样装在桌面上的 DS-Bot，它引擎的 token 日志里不打印、健康检查拿不到 token，所以只查得到编排面；**桌面安装实际看到的是这几行**（2026-12-10 实测；端口和 masterId 每台机器不一样）：`[0/5 版本] 装插件时 DS-Bot 0.4.7，现在运行的也是 0.4.7`、`[1/4 引擎] processes=1`、`[2/4 web] port=37425 code=401`（不带 token 问它，它拒绝，正常）、`[3/4 面板] 跳过（桌面安装拿不到 token；Chief 在不在场看界面）`、`[4/4 SuperAgent] http=200 orchestrator=ready masterId=…`，末行 `RESULT: SuperAgent 就绪（绑定一致性未核对）`，退出码 0。先做了第 1 步第一行的，会多一行 `[更新] Automatic updates 已关`。

这几行怎么读：`[4/4 SuperAgent]` 里的 `orchestrator=ready` 和 `masterId` 表示插件在线、并且认了一个主会话。「绑定一致性未核对」是说——「认的这个主会话就是 Chief」「Chief 会话的权限等于 profile 默认」这两项要读 DS-Bot 的面板接口才核得了，桌面安装读不到，所以这次没查；开发验收用的无界面引擎带着 token，那一类安装的面板那一行会变成 `[3/4 面板] chief=OK …`、多出一行 `[5/5 权限] … OK`，`[4/4 SuperAgent]` 那行也多一项绑定读数，末行是 `RESULT: 全链健康`。行首的编号一会儿 `/5` 一会儿 `/4`，是脚本自己的历史包袱（K-061），不是出错。

第一行 `[0/5 版本]` 拿「装插件时记下的 DS-Bot 版本」对「现在运行的版本」。两者不一致时 RESULT 后面会跟一句提醒（其余读数正常时退出码不变）：出问题先换回装的时候那个版本，或者在现在的版本上重跑第 3 步——重跑后记录跟着更新。显示「没有安装记录」说明是 2026-12-08 之前的安装器装的，重跑一次第 3 步就有。

发了消息没回、或者对话里出现红点卡片时，再跑 `scripts/model-check.sh`（在本页后面的第 8 步）——它直接问网关，分清是网关停了、key 不对，还是网关上没有这个模型。

### 5b. 走一遍主路径：建一个成员，建一个群，让它干活

装好、验证过之后，照下面走一遍，确认整个链路是通的（2026-12-09 在 DS-Bot 0.4.7 上照这四步实测三次都通；自动走这条路的脚本和读数见 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/README.md`）。

1. **建成员。** 点侧栏**顶部**工具条上的 **＋** 圆形图标按钮（没有文字，鼠标悬停时的提示是 **New…**；侧栏展开时它在顶部的工具条上，侧栏收成窄条时它在窄条底部的图标里）→ **Create new Bot** → 名字框是空的、只有灰色的占位文字「New Bot」，在里面打上你要的名字（下面以 `Recorder-A` 为例）→ **Create**（窗口不够高时这个按钮在首屏下面，要往下滚才看得到；在名字框里直接按回车也能建）。**＋** 菜单里另外两项（**Add DSH Agent**、**Chief**）这一步用不到。建好后直接打开它的设置页；这个表单里没有「职责」一栏，职责在设置页 **Profile → Instructions** 里填（填完点到页面别处才保存，会出一条「Profile updated」）。
2. **建群。** 还是点那个 **＋**（**New…**）→ **Create group chat** → 顶上的输入框提示 **Choose the group admin**：先点 **Chief**（它那一行右边的 **Make admin** 不用点；先点进去的会成为群管理员），再点 `Recorder-A`——各成一个可以叉掉的小标签；选完第一个成员后才会出现 **Create group chat** 按钮，点它。下面那个消息输入框留空——填了字就会当成这个群的第一条消息发出去。建好后 Chief 标着 **Admin**，它会先打一句招呼。
3. **派活。** 在这个群的输入框里打一个 `@`，弹出的成员列表里点 **Chief**（列表里还有一项 **Everyone**，这一步不用点），接着打任务，发送（发送键或回车）。例：「请派 Recorder-A 在团队工作区创建 classroom-A.txt，文件只写一行 HIVEBOT-A-OK。完成后请 Recorder-A 在本群回复文件名。」Chief 刚打完招呼时发送键暂时是「Stop generating」，等它说完再发。
4. **看结果。** 团队工作区（`~/DS Bot/`）里出现 `classroom-A.txt`；群里 `Recorder-A` 回复文件名，Chief 核对后收尾。

三点说明：

- 新建的成员开场那一轮多半会向你提一个问题（每次问的不一样）。它用了「向用户提问」那个工具时，侧栏它那一项标着「Waiting for your answer」；只是打一句话来问的，侧栏就没有这个标记（2026-12-10 两种都见过）。不用回答，它照样接群里的活。
- **这一步里 Hivebot 的插件不做任何事**：派活、写文件、回群都是 DS-Bot 自己的 Chief 和 TEAM_TOOLS。插件在后台只监听 Chief 会话；它做没做事，看第 5 步的健康检查里 `[4/4 SuperAgent]` 那一行的 `orchestrator=ready`，以及侧栏「SuperAgent 记账」那一项点进去的读数。走完上面这四步，那里多半还是 0 条——群里的派活是 DS-Bot 自己记的，不经过插件（插件只监听 Chief 自己的对话），不是没生效。
- 这一段只验「通不通」。要留下可复核的证据，用 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh`（需要一个走完第 1 到 5 步的全新 home）。

### 6. 以后

- **更新**：`git pull` 后完全退出 DS-Bot，重跑第 3 步（源码比构建产物新时会自动重建插件再装；已装的插件文件会整个换成新的并核对摘要，装好的文件被删改过也会重装）。
- **撤销**：`scripts/dsbot-provision/uninstall.sh "$HOME" --appimage "$APPIMAGE"`——从 `cordis.patch.yml` 里摘掉安装器写的那些键（接入前就有的值按备份放回；接入后你在 DS-Bot 设置界面里改的其它键照留）、注销 bundle、删插件。编排数据（watch 记账 / ticket / 评估库）默认保留，加 `--purge-state` 一并删。撤销同样要借 DS-Bot 自带的 yaml 库（见第 3 步下面的说明），所以也带 `--appimage`。
- **换网关或模型**：重跑第 3 步，带 `--base-url` / `--model`。
- **留在验证过的版本**：见下面「自动更新」一节——关掉 DS-Bot 自己的自动更新。
- **升级 DS-Bot**：换新版 AppImage 前先备份数据目录（`cp -a ~/.ds-bot ~/.ds-bot.bak-$(date +%F)`），完全退出后直接用新版启动，不用重跑安装器——0.3.8 → 0.4.7 实证：插件、模型路由、Chief 选过的模型都保留。新版若改了目录结构，以 `scripts/health-check.sh` 的读数为准。回退 = 还原那份备份并换回旧版 AppImage（旧数据被新版写过之后再降级，没有实测）。

### 6b. 自动更新：DS-Bot 会自己换版本

DS-Bot 0.4.7 带自动更新，而且**两种启动方式行为不一样**（2026-12-09 在 0.4.7 上实测，上游是 0.4.9；证据 `work/p10-product-polish/evidence/m9-first-run-2026-12-09/`）：

| 启动方式 | 它会做什么 | 后果 |
|---|---|---|
| 直接运行 AppImage（机器上有 FUSE） | 第一次启动后约 15 秒**自动下载**新版本，弹「DS Bot 0.4.9 has finished downloading. Restart now to update; if you don't, it installs the next time you quit.」；点 **Not now** 也没用——**退出时自动换上** | `DS-Bot-0.4.7-…AppImage` 被删，原地只剩 `DS-Bot-0.4.9-…AppImage`。装好的插件多半还能用，但 0.4.9 没在我们这里验证过，安装器会拒绝对它安装 |
| 解包后用 `Squashfs-root/AppRun` 启动（排障表第一行的做法） | 自动更新还开着时，每次启动几秒后弹「DS Bot x.y.z is out. This version can't update itself…」（照下面「想留在验证过的版本」第 1 条先关了自动更新就不弹） | 不下载、不换版本；点 **Not now** 关掉即可 |

**想留在验证过的版本**（推荐；新版本先单独测，通过了才加进 `verified-versions.txt`）：

1. **第一次启动之前**就关掉自动更新：`bash scripts/dsbot-provision/auto-update.sh off`（只写 DS-Bot 的一个设置文件 `~/.config/DS Bot/update-prefs.json`，内容 `{"autoUpdate": false}`，和 DS-Bot 自己写的格式相同；DS-Bot 开着的时候它不肯改——先完全退出。实测这样第一次启动就不会下载：等了 180 秒没有更新框、没有下载目录，退出后 AppImage 原样）。看当前状态：`… auto-update.sh status`；想打开：`… auto-update.sh on`。
2. **已经下载了才想起来**：打开 DS-Bot → 侧栏底部 **Account** → **Settings** → 跳过新手引导（**Skip**）→ 左栏 **About DS Bot** → **Updates** 下面的 **Automatic updates** 开关关掉。实测关掉后退出：日志写「Update will not be installed on quit because autoInstallOnAppQuit is set to false.」，AppImage 没被换。
3. 已经被换了版本（目录里只剩 `DS-Bot-0.4.9-…AppImage`；照旧文件名跑第 3 步会报 `FAIL: --appimage 文件不存在`，安装器会提示同一目录里有一份新版本）：先做第 1 条关掉自动更新（不关的话换回去还会被换掉），再重新下载验证过的那份（见「准备」），`APPIMAGE` 换成它的文件名，重跑第 3 步；数据目录不用动。

安装器结尾会打印一行 `update:`（已下载了没验证过的版本时是 **注意**），健康检查也多了一行 `[更新]`。这两个读数来自 DS-Bot 的偏好文件和下载目录，上游改了名字就不准——以界面为准。

### 7. 引擎崩溃或被强制退出之后

DS-Bot 不会自己重启引擎。界面会回到启动窗口，写着「The local engine stopped — The local engine stopped unexpectedly while running. Try again…」（Details 里是 `The DSH Host stopped (exit …, signal …)`）。恢复两步：

1. 点 **Try again**。引擎约 2 秒重新起来（2026-12-08 实测 1.9 秒），再过 1 秒多团队窗口回来，Chief、Bot、对话都在。
2. 回到 Chief 的对话。被打断的委派变成一张「#Wn Paused delegation from Chief to … — Paused for your decision」卡片，左上角的收件图标有数字角标。看一眼目标没问题就点 **Continue**（不想继续点 Cancel）；不点它不会自己续跑。点完 worker 接着做并汇报（2026-12-08 实测：Continue 后 16 秒结果文件落盘）。

然后跑一遍第 5 步的健康检查。这条路径的判据脚本是 `work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh`（2026-12-08 在 0.4.7 上实测通过）。

上游 0.4.9 不一样：它去掉了上面说的暂停卡片。引擎崩在活做到一半时，这件委派在界面上没有任何提示，Chief 也不能原地续做（它的工具里只有「取消后重派」）；给 Chief 或成员发消息不会让它续跑。要接着做，在 Chief 的聊天里说「取消 #Wn，再原样重派」，它会从头做一遍（2026-12-09 实测 61 秒后结果落盘）。这是我们暂不把 0.4.9 升为基线的原因之一（`docs/product/KNOWN-ISSUES.md` K-051）。

**正常退出时活还在进行**（你自己点了退出，worker 正在干活）：重新打开后 worker 自己接着干，不需要点任何东西，也没有暂停的卡片。它是把这件活从头再做一遍（先等 40 秒再写文件的活，会重新等 40 秒；2026-12-08 实测重开后 77 秒结果文件落盘）。已经做完的结果都在，Bot 名单不变。所以交给 worker 的活最好能重复执行，有副作用的步骤可能做两遍。

2026-12-08 无界面引擎上连跑 20 个「派活 → 落盘」单元（中间 1 次正常退出、2 次崩溃、3 次换会话段）全部通过，判据脚本是 `work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh`。

**换会话段（`/new-part`）**：Chief 刚空下来的几秒内会被拒（「Wait for the current turn to finish before starting a new part」），等 10 秒再点就好。

### 8. 发了消息没回：先分清是哪一种

Chief 的头像一直在转，或者对话里出现一张带红点的卡片时，先跑一条命令。它不经过 DS-Bot，直接问网关三句——连得上吗、认不认这个 key、有没有这个模型——最后真发一句话，用人话报出是哪一种。只读，不改任何东西；key 先看环境变量，环境里没有就读 DS-Bot 设置里存的那条（第 2 步第一种给法；`~/.ds-bot/.credentials.yaml` 的 `refs` 里的 `DSH_LITELLM_API_KEY`，不打印）。环境变量读，不打印。

```bash
read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh   # 整行粘进来、回车；光标停住（不回显）后再粘 key、回车：key 不进 shell 历史
```

这一行要整行一起粘，不要拆成两行（「read 一行、脚本一行」）。最容易错的是顺序：命令还没回车就把 key 粘进去，key 会留在命令行上——屏幕上看得见，回车后被当成命令执行，还会进 shell 历史；一行、两行都一样。写成一行而不是两行，是因为内容一个键一个键地送到终端时（有的终端或远程连接是这样，不是整块粘进来），两行会让 `read` 把第二行（脚本那一行）当成 key，接着 key 被当成命令执行，检查脚本根本不会运行；一行没有这个毛病。2026-12-10 在伪终端里用 bash 5.2.21 把这几种情况都试过（记录在 `work/p10-product-polish/evidence/m20-newcomer-walk-2-2026-12-10/reviews/paste-matrix.txt`）；别的终端和 bash 版本没有试。

不给参数时，它从 `~/.ds-bot/profiles/ds-bot/cordis.patch.yml` 读安装器写的网关地址和模型；退出码：0 通、2 网关连不上、3 没有 key、4 key 不对、5 网关上没有这个模型、6 试发一句话失败。2026-12-08 在本机网关上实测：通 1.3 秒；key 错时直接点出下面第二行那句「No connected db.」就是 key 的问题。

界面上的文字和它真正的意思（2026-12-08 在 DS-Bot 0.4.7 上逐个实测；判据脚本能重放，见 `work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/`）：

| 界面上看到的 | 实际原因 | 怎么办 |
|---|---|---|
| 「Could not reach the model service.」，上面一条「Retried (5/5) after 8s」；Technical details 里是 `TRANSPORT`、`connect ECONNREFUSED` | 网关没起来，或地址写错。发消息后约 20 秒出现，Chief 停下来等你 | 把网关启动好，回到对话点 **Retry**（实测 6 秒回话，不用重启 DS-Bot） |
| 「LiteLLM (local) refused this request (400).」，下面一行「No connected db.」 | **key 不对**。LiteLLM 没配数据库时，对不认识的 key 就回这一句，DS-Bot 原样转述。发消息后 1 秒左右出现 | 核对 `DSH_LITELLM_API_KEY`；改完要**完全退出再打开 DS-Bot**（它只在启动时读这个变量），再点 Retry（实测 5 秒回话） |
| 头像一直转，下面只有「Working out a plan… 3m 5s」这样的计时，没有报错 | 请求发出去没有回音（断网，或网关卡住）。DS-Bot 每等 5 分钟才判一次超时，然后显示「Retried (1/5)」接着再等，最多 5 次 | 网络恢复后它自己接上，不用点任何东西（实测恢复后 4 秒回话）；不想等就点输入框右边的停止按钮。想让它早点报错，看下面 |
| 首屏没有「glm-5.3-flash · LiteLLM (local)」这个按钮 | DS-Bot 进程没读到 key（第 2 步没生效）。注意这和「key 错」不是一回事 | 做第 2 步，完全退出后重新打开 |

**断网要多久才报错。** 这是 DS-Bot 的上游默认：模型这一路 5 分钟没有收到任何数据才算超时（`streamIdleTimeoutMs`，默认 300000）。想改，在 `~/.ds-bot/profiles/ds-bot/cordis.patch.yml` 里 `litellm` 那一项下、和 `baseURL` 平级加一行 `streamIdleTimeoutMs: 120000`，重启 DS-Bot 生效（实测写成 60000 时，61 秒出现第一行重试提示）。代价要说清楚：模型加载慢、或者一连几分钟不出字的那种长回答，也会被这个时限打断重发。我们没有替你改默认值。

第四种故障是 DS-Bot 的版本和装插件时不一样：实测在 0.4.7 上装好的数据目录，换 0.3.8 的引擎启动，健康检查仍然全绿（`RESULT: 全链健康`）；反过来 0.3.8 → 0.4.7 见第 6 步「升级 DS-Bot」。2026-12-08 起安装器会核对版本：没验证过的版本不装（第 3 步）；装好之后又换了版本，第 5 步健康检查的第一行 `[0/5 版本]` 会提示不一致，以那以后的读数为准。
## 排障

| 现象 | 原因与处理 |
|---|---|
| 运行 `"$APPIMAGE"` 后没出窗口，终端打印 `dlopen(): error loading libfuse.so.2` 和 `AppImages require FUSE to run.`（双击是没反应） | 系统缺 FUSE：Ubuntu 23.04 起默认不装，干净的 24.04 第一次运行就会这样。两条路。① 装上它：Ubuntu 24.04 是 `sudo apt install libfuse2t64`，22.04 / 23.x 是 `sudo apt install libfuse2`，之后照旧。② 不装，解包一次再用：在**下载目录**里跑 `"$APPIMAGE" --appimage-extract > /dev/null`（它会打印每个文件名，所以把输出丢掉；别在仓库目录里跑，会多出 1.4 GB 的 `squashfs-root/`），之后用 `"$HOME/squashfs-root/AppRun"` 代替 `"$APPIMAGE"` 启动；安装器照旧带 `--appimage`，或改带 `--app-dir "$HOME/squashfs-root"` |
| 首屏没有模型按钮（只有 Sign in to DeepSeek 等），或「Hi, I'm Chief. **I don't have a model yet.**」 | DS-Bot 还不知道 key：第 2 步的两种给法都没做；或用环境变量时没传到 DS-Bot 进程（跑自检，输出 `0`） | 最省事：点首屏的 **Open settings to set up a custom model** 粘 key；用环境变量就重做第 2 步后完全退出再打开 |
| 用的是 0.4.9（或别的没验证过的版本），安装器停下 `FAIL: DS-Bot x.y.z 还没验证过` | 多半是被 DS-Bot 的自动更新换了版本（直接运行 AppImage 时会这样） | 按「自动更新」一节处理：关掉 Automatic updates，换回验证过的那份 AppImage 再重跑第 3 步；想试试新版加 `--allow-unverified` |
| 安装器结尾打印 `update:  **注意** DS-Bot 已下载 DS-Bot x.y.z` | DS-Bot 已经下载了新版本，下次退出会自动换上 | 想留在验证过的版本：退出 DS-Bot 前到 Settings → About DS Bot 关掉 **Automatic updates** |
| `FAIL: DS-Bot profile skeleton missing` | 还没用这个 home 启动过 DS-Bot——做第 1 步 |
| `FAIL: DS-Bot 正在这个 home 上运行` | DS-Bot 还在跑，多半是只关了窗口（它留在托盘里）。托盘图标 → **Quit DS Bot**；看不到托盘图标时见第 1 步。退干净后重跑 |
| `FAIL: DS-Bot x.y.z 还没验证过（验证过：0.3.8、0.4.7）——什么都没动。` | 你拿到的 DS-Bot 版本我们还没在上面验证过（比如刚发布的 0.4.8）。想稳妥：换用「准备」一节里的那个版本。想试试：加 `--allow-unverified` 重跑，装完跑第 5 步，读数不对就换回验证过的版本 |
| 健康检查打出 `[0/5 版本] **不一致**：装插件时 DS-Bot 0.4.7，现在运行的是 0.3.8` | 装好之后换过 DS-Bot 的版本。读数都正常可以先用；出问题先换回装的时候那个版本，或在现在的版本上重跑第 3 步 |
| `record:  WARN 没写成 …/.hivebot-install.json（不影响安装）` | 安装记录没写成（多半是 profile 目录没有写权限）。插件和配置都已经装好，只是健康检查里对不上「装的时候是哪个版本」 |
| `FAIL: 找不到可用的 node + pnpm` | 没带 `--appimage`，且 PATH 上没有合适的 node / pnpm |
| 卡在 `building superagent` 很久不动，最后报 `FAIL: superagent build (pnpm install --frozen-lockfile)` | 首次安装在下载开发依赖，需要能访问 npm registry；网络不通时 pnpm 会反复重试一阵才报错（实测断了约 12 分钟后失败）。报错尾部若是 `could not be checked against minimumReleaseAge … fetch failed`，同样是网络问题——pnpm 要联网核对每个依赖的发布时间，别为此关掉这项检查。等网络恢复重跑；中途 Ctrl-C 也行——构建没完成时原 patch 不会被改动，临时文件会清掉 |
| `FAIL: superagent install (原 patch 未动)`，pnpm 输出里有 `ERR_PNPM_UNEXPECTED_STORE` | home 目录被挪动过，或从备份恢复到了别的路径：profile 里已装的依赖还连着老路径下的 pnpm 缓存。删掉 `<home>/.ds-bot/profiles/ds-bot/` 下的 `node_modules` 和 `pnpm-lock.yaml`，重跑第 3 步（实测可恢复，原配置不动） |
| `FAIL: pnpm 主版本对不上` | 没带 `--appimage`，PATH 上的 pnpm 和 DS-Bot 自己装插件用的不是同一套——带 `--appimage` |
| `FAIL: superagent install (原 patch 未动)` | 插件依赖没装上（多半是网络或 registry；你按了 Ctrl-C 也是这句）——输出尾部有 pnpm 的报错；原 patch 没动，恢复后重跑 |
| `FAIL: 已装插件文件与源码不一致（原 patch 未动）` / `FAIL: 插件文件换入失败（原 patch 未动）` | 换入后核对摘要没过。原配置没动，旧包还在——重跑第 3 步；仍失败时把这行报错连同 `node_modules/dsh-superagent` 目录里有什么一起反馈给我们 |
| `FAIL: 合并 cordis.patch.yml 失败——原文件没动。`（后面提示加 `--appimage`） | 没带 `--appimage` / `--app-dir`，而 `cordis.patch.yml` 里已经有 DS-Bot 设置界面写入的条目——条目级合并要借 DS-Bot 自带的 yaml 库，带上再跑 |
| `FAIL: --appimage 文件不存在` / `…没有执行权限` | `--appimage` 的路径写错（相对路径按当前目录算）或忘了 `chmod +x`。如果后面还跟着「同一个目录里有一份 DS-Bot：DS-Bot-x.y.z-…AppImage」，是被 DS-Bot 的自动更新换了版本（直接运行 AppImage 时，第 1 步首启后退出就会发生）——按「自动更新」一节第 3 条处理 |
| `FAIL: 无法从 AppImage 里取出自带运行时` | 它不是 DS-Bot 的 AppImage（实证到 0.4.7），或没有执行权限；也可以解包后用 `--app-dir ./squashfs-root` |
| `FAIL: 没法只摘安装器写的条目——什么都没动，cordis.patch.yml 原样。`（后面提示加 `--appimage`） | 撤销时没带 `--appimage` / `--app-dir`，而 `cordis.patch.yml` 里有别的条目——撤销也要做条目级合并，带上再跑 |
| `nothing to undo: …/profiles/ds-bot not found` | 这个 home 还没用 DS-Bot 启动过（没有 profile 目录），没有可撤销的东西 |
| 撤销时打出 `patch:   注意——接入前的备份里还有东西不在当前文件里，没自动放回：…` | 这份 patch 被更早的安装器整份覆盖过：接入前的原件 `cordis.patch.yml.pre-hivebot` 还留着，里面有条目或键不在当前文件里。安装器分不清它们是被覆盖掉的还是你后来删的，所以不自动放回——要的话照提示手工并回 `cordis.patch.yml`；不要了就删掉那个备份 |
| 发消息后出现红点卡片「Could not reach the model service.」 | 网关没起来或地址不对——见第 8 步 |
| 发消息后出现红点卡片「…refused this request (400). No connected db.」 | key 不对（LiteLLM 没配数据库时对不认识的 key 就回这句）——见第 8 步 |
| 发了消息，头像一直转，几分钟没反应 | 请求没有回音：上游每等 5 分钟才判一次超时——见第 8 步 |
| `RESULT: SuperAgent 未就绪`（编排面回了 200） | 还没给 Chief 选模型——做第 4 步 |
| `RESULT: 路由 404 = 插件没激活` | `package.json` 的 `dsh.profile.bundles` 里没有 `dsh-superagent`——重跑第 3 步后重启 DS-Bot |

## 组件与参数

| 文件 | 作用 |
|---|---|
| `cordis.patch.template.yml` | 模型路由 + 默认模型 + SuperAgent 的 stateDir/dataDir。插件条目和 worker / router preset 只定义在插件包内的 bundle 层，这里不重复。 |
| `provision.sh` | 先核对 DS-Bot 的版本，再渲染并并入 patch、装插件、注册 bundle、写安装记录；patch 最后才替换，前面任何一步失败都不动原文件 |
| `uninstall.sh` | 撤销上面这几步：只摘安装器写进 patch 的那些键（接入前就有的值按备份放回），其余只动 provision 写过的东西（含安装记录） |
| `patch-merge.mjs` | 把安装器写的三项并入 / 摘出 `cordis.patch.yml`，其余条目原样保留；Windows 增强包用它注册 / 摘除 bundle（内部用，不单独执行） |
| `manifest-restore.mjs` | 撤销时让 profile 的 `package.json` 逐字节回到接入前：接入前的备份还在、且现在的文件去掉安装器加的两处后与它内容相同才放回；你接入后改过别的条目就保留现在的文件（内部用，不单独执行） |
| `runtime.sh` | 找 node + pnpm：`--appimage` / `--app-dir` → 正在运行的引擎的命令行 → `PATH`；读 DS-Bot 的版本、查验证过的版本清单 |
| `verified-versions.txt` | 验证过的 DS-Bot 版本清单，每行一个。不在这里面的版本安装器不装，除非加 `--allow-unverified`；Windows 增强包带的是同一份 |
| `install-record.mjs` | 读写安装记录 `<profile>/.hivebot-install.json`：装的时候 DS-Bot 是哪个版本、验证过没有、第一次装和最近一次装的时间、插件摘要（内部用，不单独执行） |
| `../../scripts/health-check.sh` | 健康检查（第 5 步）：引擎、web、编排面、Chief 会话的权限、运行中的版本和装的时候是否一致。只读 |
| `../../scripts/model-check.sh` | 模型链路自检（第 8 步）：网关连得上吗、认不认这个 key、有没有这个模型，最后真发一句话。只读；key 不打印 |

```
provision.sh <home> [--appimage FILE | --app-dir DIR] [--state-dir DIR] [--base-url URL] [--model ID] [--superagent-src DIR] [--allow-unverified]
uninstall.sh <home> [--appimage FILE | --app-dir DIR] [--purge-state]
```

默认：state-dir `<home>/.ds-bot/superagent-state`、base-url `http://127.0.0.1:4001/v1`、model `glm-5.3-flash`、superagent 源 `<仓库>/app/superagent`。

装完之后 profile 引用的是 `~/.ds-bot/superagent-src` 这份副本（约 1.3 MB），仓库目录挪走或删掉都不影响已装的 DS-Bot。

## 开发验收（空 home 全链）

`scripts/fresh-boot.sh` 在一个全新 home 上起 headless 引擎 → 预配置 → 等 Chief → 发首条委派 → 逐项断言，全过 exit 0（DS-Bot 0.4.7 上 1 到 2 分钟）。它只认当前基线版本：试验目录里的 DS-Bot 不是 `verified-versions.txt` 的最后一个版本就直接判失败，第一行（`base: DS-Bot x.y.z`）和最后一行（`RESULT: … on DS-Bot x.y.z`）都写明版本；确实要在别的版本上跑用 `DSBOT_EXPECT_BASE=<版本>`。引擎经 `scripts/engine-host.mjs` 起：按 DS-Bot 桌面壳的方式拉 `host.mjs`，带 token 的地址写进 `<试验目录>/engine.url`，不往日志里打；停的时候等同用户退出应用。前提：

```sh
mkdir -p /tmp/dsbot-trial && cd /tmp/dsbot-trial && "$APPIMAGE" --appimage-extract && cd -
scripts/fresh-boot.sh                 # 网关 key 取 app/ui/.env 的 LITELLM_MASTER_KEY，或先 export DSH_LITELLM_API_KEY
python3 -m pytest -q scripts/tests   # 判据脚本的回归
```

patch 合并（`patch-merge.mjs`）的夹具测试：105 项，主不变量是「你的原文件 → 并入 → 摘除」后与原文件逐字节相同。条目级合并要借 DS-Bot 自带的 yaml 库，所以把上面解包出来的 `resources/app` 给进去：

```sh
DSBOT_APP_DIR=/tmp/dsbot-trial/squashfs-root/resources/app bash scripts/dsbot-provision/tests/patch-merge-fixtures.sh
```

判据只有一份：`scripts/fresh_boot_evidence.py`（A3 开场人格、A4 编排因果绑定、A6 不回灌、A7 重启后 Chief 仍是原生的）。全流程还含 A2.5（Chief 出现后 10 秒内插件绑上；回归按「先装增强包、再第一次启动」的时序跑）、A5（Chief 会话权限等于 profile 默认、插件没装饰它）、A8（插件自己的两个预设不出现在预设选择器里）、A1.7（安装记录写了装的时候的 DS-Bot 版本）、A1.8（没验证过的版本被拦下、什么都不动；`--allow-unverified` 才照装并如实记成 unverified）和重启一轮，DS-Bot 0.4.7 实测 1.5 到 2 分钟。

## 已知限制（2026-11-24）

- **Chief 没有 SuperAgent 的编排工具。** Chief 是 DS-Bot 原生 Main Bot，多 bot 编排走原生 TEAM_TOOLS（`list_bots → create_bot → message_bot`），不调用 `orchestrator_*`。
- **你在 Chief 对话里发的消息不会再触发评估、不再回灌卡片（2026-12-08 已修）。** 旧版本把这些消息当成给 SuperAgent 下的指令：评估一判 accept 就往同一个 Chief 会话里投一张 candidate 卡，还提示用 `orchestrator_route` 处理——Chief 根本没有这个工具。现在每条消息在插件库里只留一条「只记账」（`ignore / watchOnly`）的判定，不开工单、不投卡片。`scripts/fresh-boot.sh` 的 A6 每次合并都会查。
- **Chief 会话的权限不再被插件放宽（2026-12-08 起）。** 旧版本把插件装饰过的每个会话都设成 `danger-full-access`；现在插件不碰会话权限（Chief 归 DS-Bot 和你管，worker 跟 profile 的默认），升级时会把旧版本留在会话上的全权收回。开发验收（带 token 的无界面引擎）跑 `scripts/health-check.sh` 时有 `[5/5 权限] … OK` 一行可以核对；桌面安装拿不到 token，这一行不出现（见第 5 步）。
- **重启 DS-Bot 之后，Chief 还是原来的 Chief（2026-12-08 已修）。** 旧版本在引擎重启后会把 Chief 接管成 SuperAgent 自己的 orchestrator：Chief 实际用的系统提示从 19.8K 字的原生内容（人设、「Bot team 怎么协作」）换成 41.9K 字的插件提示，`bash`、`write`、`edit`、`web_search`、`schedule_*` 等 16 个工具被收走，另挂上 14 个 `orchestrator_*` 工具——每重启一次，Chief 就换一个人。现在插件不装饰 Chief 会话：不换提示、不收工具、不改它的模型和预设。`fresh-boot.sh` 的 A7 会在重启后读 Chief 实际用的系统提示和工具清单来核对。
- **在 DS-Bot 里，SuperAgent 不会自己开工单、派 worker。** 开工单那套只在独立部署（钉了 `masterSessionId`、主会话就是 SuperAgent 自己的会话）时生效。在 DS-Bot 里派活，用 Chief 的原生团队工具就行。要不要给 Chief 一个「点名让 SuperAgent 兜底」的入口，还没有定。
- **插件自带的两个内部预设不再出现在预设选择器里（2026-12-08）。** 此前「dsh-superagent 执行器」「dsh-superagent 主 Session」出现在 Settings → Agent presets 和每个 Bot 的 Agent preset 下拉里，选了会让 Bot 失去 DS-Bot 的原生工具。DS-Bot 0.4.7 的预设登记处没有「内部、别列出」的标记，所以插件启动时把登记处的列表换成滤掉这两个的版本；会话照常按 id 领用预设。登记处换实现、不让改时，插件退回原样（界面照旧列出）并在引擎日志里告警；`scripts/fresh-boot.sh` 的 A8 会报出来。界面上的实测脚本在 `work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/`。
- **「源码比产物新就重建」按 mtime 判断。** 系统时钟回拨、或 `lib/index.js` 的 mtime 在未来时会漏重建；现成的 `lib/` 也会被无条件信任。要保险就删掉 `app/superagent/lib` 再跑安装器。

Windows 见 `scripts/win-package/README.md`（按 DS-Bot 0.4.7 制作：`setup.bat` 一键装官方安装器加增强包，`uninstall.ps1` 撤销，合并配置用的是同一个 `patch-merge.mjs`；Windows 真机实测还没做，目前只在 Linux 上等价验证）。

## 环境地雷（开发笔记）

- `ELECTRON_RUN_AS_NODE=1` 会把 Electron 降级成 Node CLI——从带这个变量的环境起 GUI 要先 `env -u ELECTRON_RUN_AS_NODE`。
- shell 里若继承了 DSH 桌面端的 `DSH_HOME`（指向真实数据目录 `~/.dsh`），裸起 `resources/app/src/host.mjs` 会让 DS-Bot 把那里当成自己的数据目录。只改 `HOME` 不够，必须显式设 `DSH_HOME=<试验 home>/.ds-bot`（`scripts/fresh-boot.sh` 是这么做的）。2026-12-08 出过一次，记录在 `work/p10-product-polish/evidence/incident-2026-12-08-dsh-home-leak.md`。
- DS-Bot 0.4.x 起也不要靠裸起 `host.mjs` 拿地址：它只在 IPC 里报，不往日志打印（`dsh web:` 行没有了），固定端口是桌面壳写进 `host-port.json` 的。无界面起引擎用 `node scripts/engine-host.mjs --app <resources/app> --home <试验 home> --url-file <路径>`：`DSH_HOME`、cwd、`HOME` 三样都由它定（`--home` 必填），不依赖调用方的环境。
- npm 直连不通：安装器的构建与安装两步默认都走 npmmirror 镜像；换源设环境变量 `NPM_CONFIG_REGISTRY`。
- 同一个 home 上起两个引擎会互抢锁：安装、撤销前先完全退出；判活用 `pgrep -f 'resources/app/src/host[.]mjs'`（进程名是 node，`pgrep -x node` 认不出路径）。
- 用图形界面做隔离试验，要用 `DS_BOT_HOME=<试验 home>/.ds-bot` 指定数据目录。DS-Bot 平时记的是 `~/.config/DS Bot/locations.json` 里的**绝对路径**（数据目录和团队工作区）：只改 `HOME` 的话，一个 `cp -a` 复制出来的 home 会照着这份记录写回**原来那个** home（2026-12-08 实测踩到，白跑一轮对照）。`DS_BOT_HOME` 是上游给开发和测试用的「一次性运行」开关：不问首启问题、不导入旧数据、按指定的目录放。备份还原同理，要还原到原路径。
