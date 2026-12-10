# Hivebot 新人安装与主路径测试报告

测试者设定：从没用过这个项目的普通 Linux 桌面用户，只照仓库自带文档走（根 `README.md` → `scripts/dsbot-provision/README.md`，下文简称「教程」）。机器：Ubuntu 24.04 x64，干净的 home（`/tmp/r34-newcomer/home`），没有 node / pnpm。每条命令都经 `dt` 执行，原始命令和时刻在 `/tmp/r34-newcomer/cmdlog.txt`。

## 1. 结论

- **装好了：是。** `provision.sh` 在 15:49:11 成功（退出码 0），装的是验证过的 DS-Bot 0.4.7。
- **健康检查：通过。** 15:55:16 末行 `RESULT: SuperAgent 就绪（绑定一致性未核对）`，退出码 0；`model-check.sh` 15:56:21 `RESULT: 模型链路通`。
- **主路径：拿到结果。** 16:05:50 在群里 @Chief 派活；16 秒内 `~/DS Bot/classroom-A.txt` 落盘（内容 `HIVEBOT-A-OK`）；Recorder-A 在群里回复文件名（4:06:06）；Chief 自己复核后收尾。
- **用时**：15:40:27 开始。装好并验证通过 **14 分 49 秒**（含 clone 64 秒、下载 AppImage 168 秒）；主路径拿到结果 **26 分 08 秒**（16:06:35）。30 分钟的目标达到了，全程没有卡死。
- **要说清楚的两点**：① 主路径的 26 分钟里约 8 分钟花在我这边操作工具的限制上（点不了没有文字的按钮、点不进输入框），不是文档的问题；② 根 README 说「最省事」的那条给 key 的路（在 DS-Bot 设置里粘）我**没能走通**，原因同样是工具限制，改用了教程给的另一种给法（环境变量，方法 B）。所以「● Key set / ✓ Saved」那两行文案我没验证到。
- **文档和实际对不对得上**：没有遇到命令跑不通、路径不存在。首屏文案、按钮文字、安装器和健康检查的输出，都和文档逐字对得上。别扭的地方有 12 条，见第 4 节；最值得改的是：根 README 没提缺 FUSE、两份文档编号对不上、第 8 步示例把 key 写进命令行、走完主路径后「SuperAgent 记账」该看到什么没说。
- 已于 16:08:25 按进程号退出 DS-Bot（`kill -TERM 3960774`），16:08:37 进程全部结束。

## 2. 时间线

| 步骤 | 开始 | 结束 | 耗时 | 备注 |
|---|---|---|---|---|
| 记录开始时刻 | 15:40:27 | 15:40:27 | 0s | |
| 克隆仓库 | 15:40:59 | 15:42:03 | 64s | 7781 个文件 |
| 读根 README、教程，看环境 | 15:42:03 | 15:43:36 | 93s | 教程 304 行全读过 |
| 第 ⓪ 步 关自动更新 | 15:43:58 | 15:43:58 | <1s | 下载期间先做（它不依赖 AppImage） |
| 下载 DS-Bot 0.4.7 AppImage | 15:43:49 | 15:46:37 | 168s | 424,589,857 字节，sha256 OK |
| chmod +x、核对 sha256 | 15:46:50 | 15:46:51 | 1s | |
| 第 ① 步 直接运行 AppImage | 15:46:58 | 15:47:06 | 8s | 失败：缺 FUSE（排障表第一行） |
| 解包 AppImage | 15:47:18 | 15:47:24 | 6s | 多出 1.4 GB 的 squashfs-root/ |
| 第 ① 步 首启（AppRun）、关隐私框 | 15:47:31 | 15:47:55 | 24s | |
| 完全退出、核对 profile 骨架 | 15:48:04 | 15:48:29 | 25s | 没有托盘，按文档 kill -TERM 主进程 |
| 第 ③ 步 安装 provision.sh | 15:48:39 | 15:49:11 | 32s | 退出码 0，含首次构建插件 |
| 第 ④ 步 启动 DS-Bot（装后） | 15:49:42 | 15:49:52 | 10s | 侧栏出现「SuperAgent 记账」 |
| 第 ② 步 在设置里粘 key（第一种给法） | 15:49:59 | 15:53:40 | 3m41s | **没做成**：我的工具点不进输入框 |
| 第 ② 步 改用方法 B：退出、带环境变量重启、自检 | 15:54:00 | 15:54:41 | 41s | 自检输出 1 |
| 第 ④ 步 给 Chief 选模型 | 15:54:53 | 15:55:07 | 14s | 出开场白 |
| 第 ⑤ 步 健康检查 | 15:55:16 | 15:55:16 | <1s | 通过。**到这里 14 分 49 秒** |
| 第 ⑥ 步 model-check | 15:56:21 | 15:56:23 | 2s | 通过 |
| 5b-0 找到并打开 ＋（New…） | 15:56:41 | 16:01:19 | 4m38s | **我的工具点不了没有文字的按钮**，最后用键盘 Tab×3 + Space |
| 5b-1 建成员 Recorder-A | 16:01:27 | 16:03:32 | 2m05s | 中间点错两次、按 Escape 丢过一次名字（我的操作问题） |
| 5b-2 建群 | 16:03:47 | 16:05:00 | 1m13s | 第一次点到隐藏元素没反应，重开面板后顺利 |
| Chief 在群里打招呼 | 16:05:00 | 16:05:12 | 约 4s | |
| 5b-3 派活（@Chief + 任务，发送） | 16:05:19 | 16:05:50 | 31s | |
| 5b-4 看结果（落盘、回群、Chief 收尾） | 16:05:50 | 16:06:35 | 45s | **到这里 26 分 08 秒** |
| 看「SuperAgent 记账」面板 | 16:07:38 | 16:07:40 | 2s | 0 条 |
| 退出 DS-Bot（kill -TERM 3960774） | 16:08:25 | 16:08:37 | 12s | 进程全部退出 |

## 3. 每一步的经过

### 3.0 读文档
- 根 `README.md`（61 行）→ 「一键开始（Linux 桌面）」→ 指向教程 `scripts/dsbot-provision/README.md`（304 行）。
- 根 README 的一键块把步骤编成 ⓪①②③④⑤⑥；教程是「准备 / 1 首启 / 2 交 key / 3 安装 / 4 选模型 / 5 验证 / 5b 主路径 / 6 以后 / 7 崩溃后 / 8 没回话」。
- 附带一件事：我读 README 时，运行环境自动把仓库根目录的 `CLAUDE.md` 当成给我的指令加载了（内容是给开发代理的：接手先读 `work/HANDOFF.md`、工单流程等）。它和「只照文档走」冲突，我没有照做，记在第 4 节第 11 条。

### 3.1 准备：下载 AppImage
- 文档：教程「准备」表（第 16-34 行）。给了下载链接、文件大小（424,589,857 字节）和 sha256 核对命令，没给下载命令。
- 实际（15:43:49）：`curl -L -sS -o DS-Bot-0.4.7-linux-x86_64.AppImage https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.7/DS-Bot-0.4.7-linux-x86_64.AppImage`
- 结果：15:46:37 下完，退出码 0，168 秒；大小 424,589,857 字节，和文档一致。

### 3.2 第 ⓪ 步：关掉 DS-Bot 的自动更新
- 文档：教程第 1 步第一行（第 41 行）`bash scripts/dsbot-provision/auto-update.sh off`。
- 实际（15:43:58）：`cd Hivebot && bash scripts/dsbot-provision/auto-update.sh off`，又跑了它自己提到的 `… auto-update.sh status`。
- 输出：`已关掉 DS-Bot 的自动更新：…/.config/DS Bot/update-prefs.json（内容 {"autoUpdate": false}）`；status：`Automatic updates: off`、`已下载的更新：没有`。顺利。

### 3.3 第 ① 步：直接运行 AppImage——没出窗口（缺 FUSE）
- 文档：教程第 1 步（第 40-44 行）`"$APPIMAGE"`；「准备」表第 20 行已提醒缺 FUSE；排障表第一行（第 216 行）给了两条路。
- 实际（15:46:50）：`chmod +x "$APPIMAGE"`；按文档核对 `echo "9b6162…  DS-Bot-0.4.7-linux-x86_64.AppImage" | sha256sum -c` → `DS-Bot-0.4.7-linux-x86_64.AppImage: OK`。15:46:58 运行 `"$APPIMAGE" --remote-debugging-port=9333 > ~/app.log 2>&1 &`。
- 输出：`dlopen(): error loading libfuse.so.2` / `AppImages require FUSE to run.`，没有窗口。
- 处理：排障表第一行两条路——① `sudo apt install libfuse2t64`（我不能用 sudo）；② 在下载目录里 `"$APPIMAGE" --appimage-extract`（15:47:18–15:47:24，6 秒，多出 1.4 GB 的 `squashfs-root/`；输出重定向到 `~/extract.log`），之后用 `"$HOME/squashfs-root/AppRun"` 代替 `"$APPIMAGE"`。
- 评价：文档提前打了招呼，报错和排障表第一行一字不差，没乱找。

### 3.4 第 ① 步：首启、关隐私框、完全退出
- 文档：教程第 1 步「完全退出」段（第 50 行）、隐私框说明（第 52 行）。
- 实际（15:47:31）：`"$HOME/squashfs-root/AppRun" --remote-debugging-port=9333 > ~/app.log 2>&1 &`；`ui pages` 看到窗口 `Chief — DS Bot`；`ui text` 读到首屏 `Hi, I'm Chief. I don't have a model yet. How do you want to set one up?` 和隐私框「Help improve DS Bot」（Anonymous usage statistics 开、Anonymous error reports 关，和文档一致）。
- 点 **Turn all off**（不想发匿名统计；文档说点它对话框就关）→ 对话框关了，首屏剩「Sign in to DeepSeek」「Open settings to set up a custom model」。
- 退出：这台机器没有托盘 → 按文档「看不到托盘图标时」的办法：`pgrep -af 'squashfs-root/dsbo[t]'` 列出 7 个进程，主进程是 3882094（不带 `--type=` 的那个），`kill -TERM 3882094`；12 秒后进程全没了；`ls "$HOME/.ds-bot/profiles/ds-bot"/{package.json,pnpm-workspace.yaml,cordis.patch.yml}` 三个文件都在。15:48:29。
- 评价：这段写得准。小别扭见第 4 节第 3 条。

### 3.5 第 ③ 步：安装
- 文档：教程第 3 步（第 91-105 行）。
- 实际（15:48:39）：`cd Hivebot && APPIMAGE="$HOME/DS-Bot-0.4.7-linux-x86_64.AppImage" && scripts/dsbot-provision/provision.sh "$HOME" --appimage "$APPIMAGE"`（输出存 `~/provision.log`）。
- 结果：退出码 0，32 秒。日志 23 行，关键几行：
  ```
  runtime: DS-Bot 自带 node v24.21.0 / pnpm 11.7.0
  version: DS-Bot 0.4.7（验证过）
  building superagent (lib/ missing)
    deps:   pnpm install --frozen-lockfile
    plugin:  installed dsh-superagent from …/Hivebot/app/superagent (source 2288e30a…)
    plugin:  source staged to …/.ds-bot/superagent-src
    bundle:  registered dsh-superagent into dsh.profile.bundles
    patch:   backed up the original to cordis.patch.yml.pre-hivebot
    patch:   written …/.ds-bot/profiles/ds-bot/cordis.patch.yml（原来是首启的空骨架）
    record:  wrote …/.ds-bot/profiles/ds-bot/.hivebot-install.json
  provisioned: /tmp/r34-newcomer/home
  ```
  末尾还打印了「提示：当前这个终端的环境里没有 DSH_LITELLM_API_KEY——不影响安装」和 `next: 1) … 2) … 3) …`。
- 评价：顺利。文档第 101、105 行预告的 `building superagent (lib/ missing)`、`version: DS-Bot 0.4.7（验证过）` 都对得上，输出是人话。

### 3.6 第 ④ 步启动 + 第 ② 步在设置里粘 key（第一种给法，没做成）
- 文档：教程第 2 步第一种给法（第 62 行）：打开 DS-Bot → 首屏的 **Open settings to set up a custom model**（或侧栏底部的齿轮 → **Models**）→ **LiteLLM (local)** → **API key** 里粘进 key、回车，出现 **● Key set** 和 **✓ Saved** 即可。
- 实际：15:49:42 启动；侧栏多了「SuperAgent 记账」。首屏文字和文档第 113、115 行逐字一致。点「Open settings to set up a custom model」→ 设置窗口直接落在 **Models** 页：Providers 下有 DeepSeek、**LiteLLM (local)**（标「Needs an API key」）→ 点「LiteLLM (local)」→ Connection 表单：Name、API key（占位文字「Paste the API key」）、Endpoint（已是 `http://127.0.0.1:4001/v1`）、Protocol（OpenAI Chat Completions），Models 里已有 `glm-5.3-flash`。到这里和文档一致。
- 卡住：**我这边的工具放不进输入框**。`ui click "API key"` 点到的是标签文字；`ui type` 只往已聚焦的输入框打字，所以没打进去；`ui click-at 787 307`（按截图坐标）报「没有第 787 个窗口（一共 1 个）」。试了 4 次、截了 3 张图，页面上一直是「Needs an API key」（截图确认输入框是空的，key 没有落到任何地方）。15:49:59–15:53:40，共 3 分 41 秒。
- 小发现（文档）：点进去直接就是 Models 页，「侧栏底部的齿轮 → Models」那条路我没去验证。

### 3.7 改用第 ② 步的方法 B（环境变量）
- 文档：教程第 2 步方法 B（第 76-81 行）+ 自检命令（第 83-87 行）。
- 实际（15:54:00）：`pgrep -af 'squashfs-root/dsbo[t]'` 认出主进程 3907054 → `kill -TERM 3907054`，12 秒后退干净 → 把 key 从 key 文件读进环境变量再启动 `"$HOME/squashfs-root/AppRun" …`（key 不出现在命令行里）→ 跑文档的自检命令，输出 `1`（= 变量已传到引擎）。15:54:41。
- 首屏变成「Hi, I'm Chief. Pick a model for me first. You can change it later in my details.」，下面「LiteLLM (local)」分组里有 **glm-5.3-flash** 按钮——和文档第 115 行逐字一致。
- 说明：文档的方法 B 是 `read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY` 再启动；这台机器每条命令都是新终端，我改成从文件读进变量，效果一样。

### 3.8 第 ④ 步：给 Chief 选模型
- 文档：教程第 4 步（第 107-117 行）。
- 实际：`ui click "glm-5.3-flash"`（15:54:53）→ 14 秒后读到开场白：「Hi! I'm Chief — I'll run your Bot team: setting up specialists, routing work, and reporting back. Anything that needs a decision or a second opinion, just bring it to me. What would you like the team to help with first?」
- 文档说约 7 到 11 秒出开场；我 14 秒后才去读，没细掐。

### 3.9 第 ⑤ 步：健康检查
- 文档：教程第 5 步（第 119-131 行）；根 README 一键块里是 ⑤。
- 实际（15:55:16，不到 1 秒）：`cd Hivebot && DSBOT_HOME="$HOME" scripts/health-check.sh`
- 输出（全部 7 行）：
  ```
  [0/5 版本] 装插件时 DS-Bot 0.4.7，现在运行的也是 0.4.7
  [更新] Automatic updates 已关
  [1/4 引擎] processes=1
  [2/4 web] port=35191 code=401
  [3/4 面板] 跳过（桌面安装拿不到 token；Chief 在不在场看界面）
  [4/4 SuperAgent] http=200 orchestrator=ready masterId=b9c8b0eb
  RESULT: SuperAgent 就绪（绑定一致性未核对）
  ```
  退出码 0。
- 评价：和文档第 125 行预告的几行逐项对得上（连多出来的 `[更新]` 那行都预告了；端口和 masterId 如文档所说每台机器不一样）。`/5`、`/4` 混用文档自己也说了（K-061），不影响。

### 3.10 第 ⑥ 步：model-check
- 文档：根 README 一键块 ⑥（`README.md` 第 31 行）；教程第 8 步（第 190-198 行）。
- 实际（15:56:21）：key 从文件读进环境变量后 `cd Hivebot && scripts/model-check.sh`。
- 输出：
  ```
  网关: http://127.0.0.1:4001/v1   模型: glm-5.3-flash
  [1/3 网关] 能连上（没带 key 时网关回 http 500——LiteLLM 没配数据库时就这样；key 对不对看下一行）
  [2/3 key]   用的是环境变量 DSH_LITELLM_API_KEY
  [2/3 key]   网关认这个 key
  [3/3 模型] 列表里有「glm-5.3-flash」
  [试发一句] 网关回了内容（http 200，1247 毫秒）
  RESULT: 模型链路通（http://127.0.0.1:4001/v1，glm-5.3-flash）
  ```
  退出码 0，2 秒，没打印 key。顺利。

### 3.11 5b-0：打开 ＋（New…）——卡了很久（工具限制）
- 文档：教程 5b 第 1 步（第 137 行）：点侧栏顶部工具条上的 ＋ 圆形图标按钮（没有文字，悬停提示 New…）。
- 实际：截图确认 ＋ 就在文档说的位置（侧栏展开时在顶部工具条上，从右往左：收起侧栏、＋、收件箱、搜索）。但我的工具只能按文字点：`ui click "+"` → 「窗口里没找到写着「+」的东西」；`ui click "New…"` → 同样没找到；`ui click-at 217 25`（按截图坐标）→ 「没有第 217 个窗口（一共 1 个）」（这个命令把第一个数字当成窗口序号，和 `ui --help` 写的 `ui click-at <x> <y> [窗口]` 不一致）；一共试了 5 种写法。
- 怎么过去：用键盘——`ui key Tab` 三次让焦点落到 ＋ 上（截图里出现焦点圈），`ui key Enter` 没反应，`ui key Space` 打开了 New… 面板（16:01:19）。
- 花了 4 分 38 秒，全是我这边工具的限制。

### 3.12 5b-1：建成员 Recorder-A
- 文档：教程第 137 行。
- 实际：New… 面板里有 **Create new Bot** / Create group chat / Add DSH Agent / Chief 四项（文档只提前两项）。点 **Create new Bot** → 「Create Bot」表单：名字框空、占位文字「New Bot」（和文档一致），Model 已是 glm-5.3-flash · LiteLLM (local) · Default，Agent preset 是 DS Bot default (Standard)。打进 `Recorder-A`。
- 我走的弯路（工具造成，不是文档的错）：`ui click "Create"` 点到了标题「Create Bot」；名字框失去焦点后回车没反应；想按 Escape 重置焦点，结果把表单关了、名字丢了。重做一遍：打开表单时名字框是自动聚焦的，打名字、直接回车 → 建好（16:03:32）。
- 结果：直接打开它的设置页（Settings → Recorder-A：Profile / Name / Label / Engine / Model / Agent preset / Working folder / Privacy / Instructions / Capabilities…），和文档一致；它自己的对话里也出了一句开场「Hey! I'm Recorder-A, ready to help. 👋 What would you like me to focus on first?」（文档第 144 行预告过）。
- 小别扭：**Create** 按钮在我的窗口（859 像素高）里在首屏下面，要滚动才看得见，文档没提；在名字框里回车也能建，也没提。

### 3.13 5b-2：建群
- 文档：教程第 138 行。
- 实际：第一次 `ui click "Create group chat"` 点到了页面里一个藏着的同名元素，没反应；按 Escape、重新 Tab×3 + Space 打开面板后再点 → 顶上输入框提示 **Choose the group admin**，下面列出「Chief（右边 Make admin）」「Recorder-A」。我在输入框里打 Chief、回车选中（没点 Make admin），再点 **Add to group chat** 加 Recorder-A：两个都成了带 × 的小标签，**Create group chat** 按钮在选完第一个成员后才出现——和文档逐条一致。点它，16:05:00 群建好，名字是「You, Chief, Recorder-A」。
- Chief 标着 **Admin**，约 4 秒后打招呼：「Hi! Welcome to this new group — it's you, me (Chief), and Recorder-A. What would you like this group to work on?」

### 3.14 5b-3、5b-4：派活、看结果
- 文档：教程第 139-140 行。
- 实际（16:05:19 起）：在群输入框打 `@`，弹出成员列表：Chief / Recorder-A / Everyone（文档只说「点 Chief」）；回车选中 Chief，接着打文档里那句任务原文，16:05:50 回车发送。
- 群里的过程（`ui text` 读到的）：
  - Chief（Admin）：Got it — I'll hand this to Recorder-A now: create classroom-A.txt with the single line HIVEBOT-A-OK in the team workspace, then report the filename back here. → 给 Recorder-A 的委派 → Recorder-A is on it — I'll confirm back here once the file is created.
  - Recorder-A（4:06:06）：收到，我现在就在团队工作区创建 classroom-A.txt 并回读验证。… 完成 ✅ 文件名：classroom-A.txt（已创建在团队工作区 /tmp/r34-newcomer/home/DS Bot/）回读验证通过：文件只有一行，内容为 HIVEBOT-A-OK。
  - Chief（Admin）：Recorder-A reports the file is created and verified. Let me do a quick double-check myself before confirming. 已完成 ✅ 我也复核过了：classroom-A.txt 在团队工作区（/tmp/r34-newcomer/home/DS Bot/），文件只有一行 HIVEBOT-A-OK，内容无误。
- 文件（16:06:15 查）：`ls -la "$HOME/DS Bot/"` → `classroom-A.txt`，13 字节，16:06 生成；`cat` → `HIVEBOT-A-OK`。
- 发出（16:05:50）到 Recorder-A 回复（4:06:06）16 秒（文档说 30 秒落盘）。四步全通。

### 3.15 看「SuperAgent 记账」面板
- 文档：教程第 145 行说插件做没做事，看健康检查的 `[4/4 SuperAgent]` 那行，以及「侧栏 SuperAgent 记账那一项点进去的读数」。
- 实际（16:07:38）：面板写着「它记下有人提了什么；不替 Chief 派活，也不往对话里插话。」「0 — 24 小时内记下的条数」「最近记下的：还没有记下任何对话。」
- 走完主路径后这里是 0 条。我不知道这算正常（我没在 Chief 自己的对话里发过消息）还是没生效——文档没说走完主路径后应该看到什么。

### 3.16 收尾
- 16:08:25 `kill -TERM 3960774`（主进程，7 个进程里不带 `--type=` 的那个），12 秒后进程全部退出，9333 端口上没有窗口了。
- 留下的文件：`~/Hivebot`（仓库，未改动）、`~/DS-Bot-0.4.7-…AppImage`、`~/squashfs-root/`（1.4 GB）、`~/.ds-bot/`、`~/DS Bot/classroom-A.txt`、日志 `~/app.log` `~/extract.log` `~/provision.log` `~/health.log` `~/modelcheck.log`、截图 `~/shot1.png`–`shot16.png`。

## 4. 卡点和别扭的地方

按对新人的影响从大到小。标【文档】的是文档能改的；标【工具】的是我这边的问题，列出来是为了说明时间花在哪。

1. 【文档·中，安全习惯】**第 8 步的示例把 key 写在命令行里。** 教程第 195 行：`DSH_LITELLM_API_KEY="<你的 key>" scripts/model-check.sh`——key 会进 shell 历史；而同一页第 79 行特意教人用 `read -rs`，说「不进 shell 历史」，前后矛盾。我想做：跑 model-check；怎么过去：照第 79 行的思路从文件读进变量再跑；没花额外时间。建议：示例改成 `read -rs DSH_LITELLM_API_KEY; export DSH_LITELLM_API_KEY; scripts/model-check.sh`。
2. 【文档·中】**走完主路径后「SuperAgent 记账」里该看到什么没说。** 教程第 145 行让我看这个面板的读数来判断插件做没做事；我看到 0 条、「还没有记下任何对话」，分不清是正常还是没生效。花了约 1 分钟看和想。建议：写明预期（如果群里派活本来就不产生条目，就直说）。
3. 【文档·小】**根 README 的「一键开始」没提缺 FUSE。** `README.md` 第 26 行直接写 `"$APPIMAGE"`，教程第 1 步的代码块（第 40-44 行）也没带；干净的 Ubuntu 24.04 上这一行必然失败（我 8 秒就撞上了），要自己看到「准备」表第 20 行的提醒，或拿报错去对排障表第一行（第 216 行）。约 20 秒（含翻到排障表）。建议：`"$APPIMAGE"` 那行加半句「没出窗口、终端报 libfuse.so.2 → 看排障表第一行」。
4. 【文档·小】**两份文档的步骤编号对不上。** 根 README 一键块（`README.md` 第 22-32 行）用 ⓪①②③④⑤⑥；教程用「准备 / 1 / 2 / 3 / 4 / 5 / 5b / 6 / 7 / 8」。根 README 的 ⑤⑥ 在教程里是「第 5 步」「第 8 步」；教程第 131 行在「5. 验证」里面写「再跑 scripts/model-check.sh（第 8 步）」，新人会往前找；根 README 完全没有 5b 主路径。来回对照多花约 1 分钟。建议：统一成一套编号，根 README 加一行主路径。
5. 【文档·小】**「完全退出」时怎么认主进程没说。** 教程第 50 行给了 `pgrep -af 'squashfs-root/dsbo[t]'`，说「先看清主进程是哪一个」，但实际列出 7 个进程，没教怎么认。我是看「不带 `--type=` 的那个」判断的。约 10 秒。建议补一句。
6. 【文档·小】**建成员那步的 Create 按钮在首屏下面。** 教程第 137 行说打名字 → **Create**；在我 859 像素高的窗口里 Create 要往下滚才看得到（没量过是否所有窗口都这样）；名字框里直接回车也能建。我因为点不到按钮绕了 2 分钟（其中也有工具的原因）。建议补半句。
7. 【文档·小】**菜单里多出来几项，文档没说是什么。** New… 面板实际有四项：Create new Bot / Create group chat / **Add DSH Agent** / **Chief**，教程第 137-138 行只提前两项；群里打 @ 的列表里还有 **Everyone**（第 139 行只说点 Chief）。不影响走通，但新人会愣一下、不敢乱点。
8. 【文档·小】**根 README 写的健康检查末行和实际差一个括号。** `README.md` 第 30 行写「期望末行 RESULT: SuperAgent 就绪」，实际末行是 `RESULT: SuperAgent 就绪（绑定一致性未核对）`（教程第 125 行是对的）。
9. 【文档·小】**「准备」只给了链接，没给下载命令；解包会刷屏。** 教程第 21 行；第 216 行的 `--appimage-extract` 会打印几千行文件名，没说要重定向（我重定向到了日志）。
10. 【文档·观感】**新人要读的东西和维护者的东西混在一起。** 教程开头第 6-14 行是三次实测的流水账（还引用了不让新人看的 `work/…` 路径），第 243-304 行「组件与参数 / 开发验收 / 环境地雷（开发笔记）」是给维护者的；根 README「结构速览」表（第 40-48 行）把 `fresh-boot.sh`、`work/` 也列在里面。读的时候要自己跳过将近一半。
11. 【仓库·观感】**仓库根目录的 `CLAUDE.md` 会被 AI 助手自动当成指令。** 我读 README 时，运行环境自动加载了它，内容是给开发代理的（接手先读 `work/HANDOFF.md`、工单流程、模型分工），和「新人只照文档走」相冲突；我没照做。用 AI 助手照文档装的新人会被带偏。
12. 【工具·不是文档的错，但确实卡了我】① 点不了没有文字的 ＋ 按钮（4 分 38 秒）；② 点不进输入框，所以「在设置里粘 key」没做成（3 分 41 秒）；③ 按文字点会点到同名或藏着的元素（Create → 「Create Bot」标题；点到过藏着的「Create group chat」）；④ 想重置焦点按了 Escape，把 Create Bot 表单关了、名字丢了（约 40 秒）。详见第 5 节。

## 5. 做了、但文档没提的事

### 环境造成的变通
- 家目录是 `/tmp/r34-newcomer/home`；每条命令经 `dt` 执行；没有托盘、屏幕看不见，用 `ui` 看和点。
- 启动 DS-Bot 时加了 `--remote-debugging-port=9333`（文档的启动命令没有这个参数，`ui` 靠它看窗口）。
- 退出 DS-Bot：没有托盘 → 用文档给的备选办法 `pgrep -af 'squashfs-root/dsbo[t]'` + `kill -TERM <主进程号>`，三次都是这样退的。
- 给 key：教程方法 B 是 `read -rs` 再 `export`；这台机器每条命令是新终端，我改成从 key 文件读进环境变量再启动（命令行里只有文件路径）。`ui type` 的输出直接丢弃；`ui text` 和截图都先确认输入框是空的才看。key 没有出现在任何输出、截图和这份报告里。
- `--appimage-extract` 的输出重定向到 `~/extract.log`。

### 我的工具造成的绕路（`ui`）
- `ui click "<文字>"` 只能按文字点，点不了没有文字的按钮（＋）。绕法：`ui key Tab`×3 + `ui key Space`。
- `ui click "<文字>"` 取的是页面里第一个包含这段文字的元素，还会点到藏起来的元素。绕法：在输入框里打名字 + 回车（建群对话框、@ 列表都支持）；名字框聚焦时回车提交表单。
- `ui click-at <x> <y>` 和 `ui --help` 写的不一致：第一个数字总被当成窗口序号（`ui click-at 217 25` → 「没有第 217 个窗口」），等于没法按坐标点——这也是「在设置里粘 key」没做成的原因。`ui type "1"` 这种纯数字文字同样被当成窗口序号。
- `ui text` 读不出输入框里的值，只能靠截图判断打没打进去。
- 共截了 16 张图；为这些绕路多花了约 8 分钟。

### 文档没写、我自己决定的
- 用 `curl` 下载 AppImage、下到家目录（文档只给链接；路径用的是文档 `APPIMAGE="$HOME/…"` 的默认值）——这一条一半是文档造成的。
- 隐私框点 **Turn all off**（文档说点 Continue 会当即发一条匿名日活上报）。
- 安装器、健康检查、model-check 的输出存进了 `~/provision.log`、`~/health.log`、`~/modelcheck.log`（为了只看需要的部分）。
- 跑了 `auto-update.sh status`（文档顺口提到的）。
- 没有在「Profile → Instructions」里给 Recorder-A 填职责（文档说职责在那里填，主路径不需要）。

## 6. 没做的和原因；修改建议

### 没做的和原因
- **在 DS-Bot 设置里粘 key（第 2 步第一种给法，根 README 说的「最省事」）没走通。** 原因是我的工具点不进那个输入框，不是文档写错；所以「● Key set」「✓ Saved」两行文案和「不用重启」这一点我没验证到。改用方法 B 走通了。
- 没验证「侧栏底部的齿轮 → Models」这条路（首屏按钮直接进去了）；没点「Open settings file」。
- 没给 Recorder-A 填 Instructions；没回答它开场提的问题（文档说不用回答）。
- 没试：DS-Bot 0.3.8、Windows 增强包、`uninstall.sh` 撤销、升级 DS-Bot、崩溃恢复（第 7 步）、换网关或模型、`--allow-unverified`、缺 FUSE 的另一条路（装 libfuse2t64，我不许用 sudo）。
- 没直接运行成功过 AppImage（这台机器缺 FUSE），所以教程里「直接运行 AppImage 时自动更新会换版本」的情况我没遇到；我按文档先关了自动更新，用的是解包方式。
- 按任务规矩：没跑 `scripts/fresh-boot.sh` 等验收脚本，没读 `work/`、`docs/product/`，没改仓库文件。

### 修改建议（对应第 4 节的编号）
1. （第 3 条）`README.md` 一键块的 `"$APPIMAGE"` 行加半句：「没出窗口、终端报 libfuse.so.2 → 看教程排障表第一行」。
2. （第 4 条）根 README 一键块和教程统一成一套步骤编号；一键块里补一行「装完走一遍主路径（教程 5b）」；教程第 131 行的「第 8 步」改成直接写小节名，或把 model-check 挪到第 5 步里讲。
3. （第 5 条）教程第 50 行补：「列表里不带 `--type=` 的那个就是主进程」。
4. （第 1 条）教程第 195 行的示例改成不把 key 写进命令行的写法（`read -rs` 后 `export`，或从文件读）。
5. （第 2 条）教程第 145 行写明走完主路径后「SuperAgent 记账」里预期看到什么。
6. （第 6、7 条）教程第 137-139 行补：Create 按钮可能要往下滚、名字框里回车也能建；New… 菜单里 Add DSH Agent 和 Chief 是什么、这一步不用管；@ 列表里的 Everyone 是什么。
7. （第 8 条）`README.md` 第 30 行的末行写成和实际一致的 `RESULT: SuperAgent 就绪（绑定一致性未核对）`。
8. （第 9 条）教程「准备」给一条下载命令示例（`curl -L -o` 或 `wget`）；排障表第一行注明解包会打印每个文件名，可以 `> /dev/null`。
9. （第 10 条）把开头的实测流水账（第 6-14 行）挪到文末或 CHANGELOG；把「组件与参数 / 开发验收 / 环境地雷」标成「给维护者」或拆到另一份文件；根 README「结构速览」只留新人用得到的目录。
10. （第 11 条）`CLAUDE.md` 开头加一句「新人安装只看 README 和 scripts/dsbot-provision/README.md」，或者把它挪进 `work/`。

---
报告写完并核对（key 没出现在报告和 cmdlog 里、DS-Bot 已退出）的时刻：16:12。从 15:40:27 算起，连写报告一共约 32 分钟。