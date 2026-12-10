# Hivebot 新人上手测试报告（newcomer-1）

测试对象：https://github.com/CrepuscularIRIS/Hivebot（clone 时的提交 d8fb3a4）
环境：Ubuntu 24.04 x64、干净 HOME、PATH 里没有 node / pnpm、没有 FUSE、没有系统托盘、看不见的虚拟显示器（靠 `ui` 工具读窗口和点击）、自带 OpenAI 兼容网关（http://127.0.0.1:4001/v1，glm-5.3-flash）。

## 1. 结论

- **开始时刻**：13:34:58（2026-12-10）
- **装好了吗：装好了。** 安装器 `scripts/dsbot-provision/provision.sh` 一次成功（13:45:08 → 13:45:41，含首次构建插件），用时 10 分 43 秒（从开始算）。
- **健康检查过了吗：过了。** `DSBOT_HOME="$HOME" scripts/health-check.sh` 末行 `RESULT: SuperAgent 就绪（绑定一致性未核对）`，退出码 0（13:49:18，从开始算 14 分 20 秒）。`scripts/model-check.sh` 也通（`RESULT: 模型链路通`）。
- **主路径拿到结果了吗：拿到了。** 建成员 Recorder-A → 建群（Chief + Recorder-A）→ @Chief 派活 → `~/DS Bot/classroom-A.txt` 在发出任务后约 16 秒落盘，内容 `HIVEBOT-A-OK`；群里 Recorder-A 回复了文件名，Chief 核对后收尾。从开始算约 17 分 42 秒。
- **总共用时**：程序关掉是 13:56:26（21 分 28 秒）；写完这份报告约 25 分钟。30 分钟目标内完成。
- **总体评价**：照文档能走通，没有真正的「卡死」。安装这一段（准备 → ⓪ → ① → ② → ③ → ④ → ⑤ → ⑥）文档写得相当准，连首屏的英文原句、报错原文、文件字节数和 sha256 都对得上。别扭的地方集中在最后一段「主路径 5b」的界面描述和健康检查的输出说明上——文档写的界面文字/位置和 0.4.7 实际界面有几处对不上（详见第 4 节，共 10 条，其中 3 条值得改）。

## 2. 时间线

| 步骤 | 开始 | 结束 | 耗时 | 备注 |
|---|---|---|---|---|
| clone 仓库 | 13:36:02 | 13:37:04 | 62 s | 7737 个文件；文档说「一分钟上下」，吻合 |
| 读 README.md + scripts/dsbot-provision/README.md | 13:37:04 | 13:37:45 | 41 s | |
| 下载 DS-Bot 0.4.7 AppImage、核对 sha256、chmod +x | 13:37:47 | 13:41:03 | 196 s | 424,589,857 字节、sha256 OK；中途被我的工具超时打断一次，续传完成（见第 5 节） |
| ⓪ 关自动更新 `auto-update.sh off` | 13:40:12 | 13:40:12 | <1 s | 与下载并行 |
| ① 照字面直接运行 AppImage | 13:41:13 | 13:41:19 | 6 s | 报 `dlopen(): error loading libfuse.so.2`，文档已预告 |
| ① 排障：`--appimage-extract` 解包 | 13:41:26 | 13:42:57 | 91 s | 1.4G，和文档说的大小一致 |
| ① 首启（AppRun）→ 点 Continue → 完全退出 | 13:43:06 | 13:44:00 | 54 s | 按进程号发 SIGTERM，3 秒内退干净 |
| （我自己的引号写错，安装器没起来） | 13:44:52 | 13:45:08 | 16 s | 我的失误，不是文档问题 |
| ③ `provision.sh "$HOME" --appimage "$APPIMAGE"` | 13:45:08 | 13:45:41 | 33 s | 含 `building superagent` |
| ④ 启动 + ② 在设置里粘 key | 13:46:14 | 13:48:16 | 122 s | 其中约 50 秒耗在我的点击工具上（环境问题） |
| 关设置、点 glm-5.3-flash、出开场 | 13:48:30 | 13:48:47 | 17 s | 点完 8 秒出开场，文档说 7–11 秒 |
| ⑤ `health-check.sh` | 13:49:18 | 13:49:18 | <1 s | 通过 |
| ⑥ `model-check.sh` | 13:49:29 | 13:49:30 | 1 s | 通过 |
| 5b.1 找 New…、建成员 Recorder-A | 13:49:40 | 13:50:40 | 60 s | 其中约 30 秒花在找「New…」在哪（卡点 1） |
| 5b.2 建群 | 13:50:54 | 13:51:42 | 48 s | Chief 5 秒打完招呼 |
| 5b.3 @Chief 派活、发出 | 13:51:53 | 13:52:13 | 20 s | |
| 5b.4 看结果：落盘、Recorder-A 回复、Chief 收尾 | 13:52:13 | 约 13:52:40 | 约 27 s | 文件 13:52:29 出现 |
| 复查健康检查、读最终画面、截图 | 13:55:50 | 13:56:09 | 19 s | 仍然 `SuperAgent 就绪` |
| 按进程号关掉 DS-Bot | 13:56:23 | 13:56:26 | 3 s | 无残留进程、无 state.lock |

## 3. 每一步的经过

入口：`README.md` 第 16–32 行「一键开始（Linux 桌面）」，第 32 行指向 `scripts/dsbot-provision/README.md`（303 行，下称「教程」）。我只读了这两份，加上教程里指到的排障表；没有读 work/、docs/product/，没有跑教程没提的脚本。

### 3.1 准备（教程第 14–32 行）
- 文档让做：clone；`APPIMAGE="$HOME/DS-Bot-0.4.7-linux-x86_64.AppImage"`；`chmod +x`；在下载目录核对 sha256。
- 实际敲的：
  - `git clone https://github.com/CrepuscularIRIS/Hivebot`（62 秒）
  - `curl -L --fail -o "$HOME/DS-Bot-0.4.7-linux-x86_64.AppImage" https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.7/DS-Bot-0.4.7-linux-x86_64.AppImage`
  - `echo "9b6162a6…cef0  DS-Bot-0.4.7-linux-x86_64.AppImage" | sha256sum -c`
- 看到：
```
-rw-rw-r-- 1 lingxufeng lingxufeng 424589857 Dec 10 13:41 DS-Bot-0.4.7-linux-x86_64.AppImage
DS-Bot-0.4.7-linux-x86_64.AppImage: OK
```
- 字节数、sha256 和教程第 19 行完全一致。

### 3.2 ⓪ 关自动更新（README 第 21 行；教程第 45–49 行、第 166 行）
- `cd Hivebot && bash scripts/dsbot-provision/auto-update.sh off`
- 看到：
```
已关掉 DS-Bot 的自动更新：/tmp/r33-newcomer/home/.config/DS Bot/update-prefs.json（内容 {"autoUpdate": false}）
  从下一次启动起不再下载新版本。重新打开：bash scripts/dsbot-provision/auto-update.sh on，或在 DS-Bot 的 Settings → About DS Bot 里打开。
```
- 顺利；路径和教程第 166 行说的一样。后面两次启动都没有出现更新框，退出后 AppImage 还是原来那份 0.4.7。

### 3.3 ① 首启一次，然后完全退出（教程第 36–57 行）
- 先照代码块（第 39 行）直接跑 `"$APPIMAGE"`，6 秒后日志：
```
dlopen(): error loading libfuse.so.2
AppImages require FUSE to run.
```
- 回到文档：排障表第一行（第 215 行）给了两条路。本机不许 sudo/apt，走 ②：在下载目录（就是 $HOME）跑 `"$APPIMAGE" --appimage-extract`，以后用 `"$HOME/squashfs-root/AppRun"` 代替。解包 91 秒，得到 1.4G 的 `squashfs-root/`（和文档说的一致）。
- 用 `"$HOME/squashfs-root/AppRun" > ~/app.log 2>&1 &` 启动，15 秒后窗口出现（标题 `Chief — DS Bot`）。窗口文字：
```
Hi, I'm Chief. I don't have a model yet. How do you want to set one up?
Sign in to DeepSeek
Open settings to set up a custom model
…
Help improve DS Bot
Anonymous usage statistics … Anonymous error reports …
Turn all off
Continue
```
  和教程第 53 行、README 第 22 行一致。照 README 点 **Continue**，对话框关闭。
- **完全退出**：本机没有托盘（环境限制），按教程第 51 行「桌面上看不到托盘图标时，只能结束进程」处理。教程给的是 `pkill -TERM -f squashfs-root/dsbot`；按本次测试规矩改成 `pgrep -af "squashfs-root/dsbot"` 看清进程，确认主进程号 2486640 后 `kill 2486640`。
- 结果：3 秒内引擎进程（`host.mjs`）和窗口都没了，没有残留 `state.lock`（教程说约 10 秒）。
- 退出后照第 40 行核对：`ls "$HOME/.ds-bot/profiles/ds-bot"/{package.json,pnpm-workspace.yaml,cordis.patch.yml}`，三个文件都在。

### 3.4 ③ 安装（教程第 92–106 行）
- `cd Hivebot && scripts/dsbot-provision/provision.sh "$HOME" --appimage "$HOME/DS-Bot-0.4.7-linux-x86_64.AppImage"`（13:45:08 → 13:45:41，33 秒）
- 看到的关键几行：
```
  runtime: DS-Bot 自带 node v24.21.0 / pnpm 11.7.0
  version: DS-Bot 0.4.7（验证过）
building superagent (lib/ missing)
  deps:   pnpm install --frozen-lockfile
  bundle:  backed up the original package.json to package.json.pre-hivebot
  plugin:  installed dsh-superagent from …/Hivebot/app/superagent (source 2288e30a…)
  plugin:  source staged to /tmp/r33-newcomer/home/.ds-bot/superagent-src
  bundle:  registered dsh-superagent into dsh.profile.bundles
  patch:   backed up the original to cordis.patch.yml.pre-hivebot
  patch:   written …/profiles/ds-bot/cordis.patch.yml（原来是首启的空骨架）
  record:  wrote …/profiles/ds-bot/.hivebot-install.json
provisioned: /tmp/r33-newcomer/home
provision-exit=0
```
- 和教程第 98、102、106 行描述的「五件事」「首次多一步 building superagent」「version: DS-Bot 0.4.7（验证过）」逐条对得上。安装器结尾还主动提示了给 key 的两种办法和下一步，很省心。
- 副作用：安装器在仓库目录的 `app/superagent/` 下留了约 138 MB 的依赖和构建产物（被 .gitignore 忽略，`git status` 是干净的）。教程第 102 行只说「下载开发依赖、构建插件」，没说这些东西会留在仓库目录里。

### 3.5 ④ 启动 + ② 把 key 交给 DS-Bot（教程第 59–66 行、第 108–116 行；README 第 23 行）
- 启动 (`AppRun`, 13:46:14)，18 秒后窗口出来。首屏是 `Hi, I'm Chief. I don't have a model yet. How do you want to set one up?`，侧栏多了一项「SuperAgent 记账」——和教程第 116 行「没带 key 时」的描述一致。
- 照 README 第 23 行「最省事」的办法：点 **Open settings to set up a custom model** → 点 **LiteLLM (local)** 展开 → **API key** 框（占位符 `Paste the API key`）里粘 key、回车。
- 看到：面板上 `Needs an API key` 变成 **Key set**，输入框下面出现 **Saved**（教程第 63 行写的是「● Key set」「✓ Saved」，符号是图标，读文字时看不到）。
- 关掉设置（按 Escape）后首屏已经变成 `Hi, I'm Chief. Pick a model for me first. You can change it later in my details.`，下面 `LiteLLM (local)` 分组里有 **glm-5.3-flash**，输入框提示 `Pick a model and Chief can start.`——和第 116 行一字不差。
- 点 **glm-5.3-flash**（13:48:39），先显示 `Weighing the options…`，8 秒后出开场：
```
Hi! I'm Chief, your Chief of Staff — I'll run your Bot team: route work to the right specialists, create new ones when you need them, and report back.
```
  在教程说的 7–11 秒内。

### 3.6 ⑤ 健康检查（教程第 120–130 行）
- `cd Hivebot && DSBOT_HOME="$HOME" scripts/health-check.sh`（13:49:18，不到 1 秒）
- 看到：
```
[0/5 版本] 装插件时 DS-Bot 0.4.7，现在运行的也是 0.4.7
[更新] Automatic updates 已关
[1/4 引擎] processes=1
[2/4 web] port=37425 code=401
[3/4 面板] 跳过（桌面安装拿不到 token；Chief 在不在场看界面）
[4/4 SuperAgent] http=200 orchestrator=ready masterId=f667850c
RESULT: SuperAgent 就绪（绑定一致性未核对）
```
- 末行是 `RESULT: SuperAgent 就绪`，退出码 0 → 通过。但输出和教程第 126 行的描述对不上，见卡点 3。

### 3.7 ⑥ 模型链路自检（README 第 27 行；教程第 189–197 行）
- `cd Hivebot && scripts/model-check.sh`（1 秒，没带参数，它自己去读 DS-Bot 设置里存的 key）
- 看到：
```
网关: http://127.0.0.1:4001/v1   模型: glm-5.3-flash
[1/3 网关] 能连上（…）
[2/3 key]   用的是DS-Bot 设置里存的那条（读自 …/.ds-bot/.credentials.yaml，不打印）
[2/3 key]   网关认这个 key
[3/3 模型] 列表里有「glm-5.3-flash」
[试发一句] 网关回了内容（http 200，1299 毫秒）
RESULT: 模型链路通（http://127.0.0.1:4001/v1，glm-5.3-flash）
```
- 通过，退出码 0。到这里安装全部完成：从开始 14 分 32 秒。

### 3.8 5b 主路径（教程第 132–145 行）
1. **建成员**（第 136 行）。文档说「侧栏底部 **New…** → **Create new Bot**」。我在侧栏底部（只有一个齿轮和一个图标）没找到 New…，截了一张图才看到侧栏顶部有一排图标，其中一个 `+` 的悬停提示是 `New…`（卡点 1）。点它 → 菜单里确实有 **Create new Bot / Create group chat / Add DSH Agent** → 点 **Create new Bot** → 表单里名字框显示浅色的 `New Bot`（是占位符，不是预填的值，卡点 5）→ 打成 `Recorder-A` → 点 **Create**。建好后直接进了它的设置页（Profile、Model glm-5.3-flash、Agent preset `DS Bot default (Standard)`、Working folder `Team workspace`、Privacy `Private`、Instructions 等），和文档说的一致。我没有填 Instructions（四步里没要求）。
   新成员自己先说了一句：「Hi! I'm Recorder-A, freshly set up and ready to go. 👋 What should I focus on — …?」
2. **建群**（第 137 行）。`New…` → **Create group chat** → `To:` 框（占位符 `Choose the group admin`）下面列出 `Chief（右边写着 Make admin）` 和 `Recorder-A` → 点 Chief、再点 Recorder-A，各成一个带 × 的小标签，同时出现 **Create group chat** 按钮 → 下面输入框留空 → 点 **Create group chat**。群 `You, Chief, Recorder-A` 建好，Chief 被标成 `Admin`，5 秒后打招呼：「Hi! This group is set up — it's just me and Recorder-A for now. What would you like us to work on together?」
3. **派活**（第 138 行）。在群输入框里打 `@`，弹出 `Chief / Recorder-A / Everyone` 列表 → 点 **Chief** → 接着打任务、回车（13:52:13）：
   > 请派 Recorder-A 在团队工作区创建 classroom-A.txt，文件只写一行 HIVEBOT-A-OK。完成后请 Recorder-A 在本群回复文件名。
4. **看结果**（第 139 行）。
   - 13:52:22 Chief（6 秒）：「收到，我这就把任务派给 Recorder-A：在团队工作区创建 classroom-A.txt 并写入 HIVEBOT-A-OK…」
   - 13:52:29 `~/DS Bot/classroom-A.txt` 出现（发出任务后 16 秒）：
```
-rw------- 1 lingxufeng lingxufeng 13 Dec 10 13:52 classroom-A.txt
HIVEBOT-A-OK
```
   - 13:52:3x Recorder-A（7 秒）：「收到任务，我现在在团队工作区创建 classroom-A.txt 并写入 HIVEBOT-A-OK。文件已创建并核对无误…文件名：classroom-A.txt … ✅」，下面挂着 `1 file changed +1 classroom-A.txt`
   - Chief（6 秒）：「任务完成 ✅ 文件已由 Recorder-A 创建，我也核对过内容：classroom-A.txt 里正是 HIVEBOT-A-OK 一行…」
   主路径四步全部拿到结果。最终画面截图：`~/shot3.png`。

### 3.9 收尾
- 复查健康检查（13:56:09）：仍然 `RESULT: SuperAgent 就绪（绑定一致性未核对）`。
- 关程序：`ps -eo pid,ppid,args | grep -F squashfs-root` 确认主进程 2519681（我 13:46:14 启动的那个）→ `kill 2519681` → 3 秒内全部退出，无残留、无 state.lock，AppImage 仍是 0.4.7。

## 4. 卡点和别扭的地方

按影响从大到小。前 3 条值得改，其余是小事。

**卡点 1（真的找了一会儿，约 30 秒）：「New…」不在侧栏底部，也没有文字。**
- 文档位置：`scripts/dsbot-provision/README.md` 第 136、137 行（5b 第 1、2 步）「侧栏底部 **New…** → …」。
- 我想做什么：建一个成员。
- 哪里不对：0.4.7 在我这个窗口大小（1319×859）下，侧栏底部只有账户（齿轮）和另一个图标；`New…` 是**侧栏顶部**工具条上的一个 `+` 图标按钮，没有可见文字，只有悬停提示（title/aria-label 是 `New…`）。照文档在底部找，找不到。
- 怎么过去的：读窗口文字只有图标没有字，截了一张图（~/shot1.png）看到顶部有 `+`，再查它的提示文字确认是 `New…`。
- 建议：写成「侧栏**顶部**的 **＋** 图标（悬停提示 New…）」。

**卡点 2（没卡住，但照教程顺序走会踩坑）：教程把「关自动更新」放在首启命令之后。**
- 文档位置：README 第 21 行把 `auto-update.sh off` 当成第 ⓪ 步放在最前并写明后果；但教程第 1 步的代码块（第 39 行）先给 `"$APPIMAGE" # 首启`，到第 45 行才「建议先关掉」。
- 我想做什么：照教程一步步首启。
- 哪里不对：只看教程、从上往下做的人，会先执行第 39 行首启，再看到第 45 行——在有 FUSE 的机器上，这时 DS-Bot 已经开始自动下载新版本，退出时就把 AppImage 换掉，第 3 步的 `$APPIMAGE` 就没了（README 第 21 行自己写了这个后果）。教程里的「建议」比 README 的「⓪ 必做」语气弱。
- 我怎么避开的：我是先看 README 的一键块，照它先做了 ⓪。
- 建议：把 `bash scripts/dsbot-provision/auto-update.sh off` 挪进教程第 1 步的代码块、放在 `"$APPIMAGE"` 前面，并把「建议」改成「先做这一步」。

**卡点 3（没卡住，但会让人怀疑「到底过没过」）：健康检查的输出和文档描述不一样。**
- 文档位置：教程第 126 行「引擎在、web 在、编排面回 200、**插件认出了 Chief 会话**、Chief 会话的权限等于 profile 默认（**`[5/5 权限]` 一行**）」；第 144 行「插件做没做事，看第 5 步的健康检查里**「插件认出了 Chief 会话」那一行**」；第 288 行（已知限制）「`scripts/health-check.sh` 的 **`[5/5 权限]` 一行**可以核对」。
- 实际输出（桌面安装，见 3.6）：只有 `[0/5 版本]`、`[更新]`、`[1/4 引擎]`、`[2/4 web] … code=401`、`[3/4 面板] 跳过（桌面安装拿不到 token；Chief 在不在场看界面）`、`[4/4 SuperAgent] http=200 orchestrator=ready masterId=…`。**没有 `[5/5 权限]` 这一行，也没有哪一行写着「插件认出了 Chief 会话」**；末行多了一句「（绑定一致性未核对）」，文档没解释；序号一会儿 `0/5` 一会儿 `x/4`，看起来像坏了。
- 我想做什么：确认健康检查「期望的那几行」都在。
- 怎么过去的：看到 `RESULT: SuperAgent 就绪` 和退出码 0 就当作通过。
- 建议：第 126 行按桌面安装的实际输出重写（哪几行、哪一行代表「插件认到了 Chief」）；解释「绑定一致性未核对」是什么意思、要不要管；第 144、288 行里的 `[5/5 权限]` 要么删掉，要么说明只在哪种安装方式下出现；把 `0/5` 和 `x/4` 的编号统一。

**卡点 4（约 20 秒，靠截图弄清）：建群对话框和文档描述有出入。**
- 文档位置：第 137 行「在列表里点 **Chief** 和 Recorder-A（各成一个可以叉掉的小标签）→ **Create group chat**」。
- 实际：`To:` 框的占位符是 `Choose the group admin`；列表里 Chief 那一行右边有 `Make admin`；**Create group chat 按钮在选第一个成员之后才出现**；建好的群里 Chief 标着 `Admin`。文档没提「第一个选的是群管理员」「Make admin 是什么」，我犹豫了一下要不要点它。
- 建议：补一句「先点的那个会成为群管理员（Chief 那行右边的 Make admin 不用管）；选完成员才会出现 Create group chat 按钮」。

**卡点 5（小事）：「名字框预填 New Bot」其实是空的占位符。**
- 文档位置：第 136 行。实际：输入框是空的，灰色占位文字 `New Bot`。没验证留空行不行。建议改成「名字框里是灰色的 New Bot，改成你要的名字」。

**卡点 6（小事）：「侧栏标着 Waiting for your answer」没看到。**
- 文档位置：第 143 行。实际：Recorder-A 确实开场提了一个问题，但侧栏那一项只显示 `Hi! I'm Recorder-A, freshly set …`，窗口里任何地方都没有「Waiting for your answer」这几个字（标题、无障碍标签里也没有）。「不用回答，它照样接群里的活」这句是对的。

**卡点 7（文案小瑕疵）：`model-check.sh` 输出 `[2/3 key]   用的是DS-Bot 设置里存的那条`**，「用的是」和「DS-Bot」之间少了空格。

**卡点 8（和实际不一样，对我没影响）：教程第 55 行和第 162 行说解包启动时「每次启动几秒后弹 DS Bot x.y.z is out … 点 Not now」。** 我两次启动（各等了 20 秒上下）都没看到这个框——应该是因为先做了 ⓪ 关自动更新。文档第 166 行说了关掉后「不会下载」，但没说也不会弹框；照做的人会等一个不出现的对话框。（我只读了窗口文字，没有每次都截图，这一点是「没看到」，不是「确认没有」。）

**卡点 9（给新人的第一印象）：README 对新人不友好。**
- `README.md` 第 3–14 行一上来就是「DS-Bot AppImage + DSH SuperAgent 双插件产品形态。内部代号 pbots」「masterId 自动发现」「watch 记账」「TEAM_TOOLS」，没有一个 newcomer 能读懂的「这是什么、装完我能干什么」。
- 第 44、52、53 行的「文档」列表直接把新人指到 `work/…` 下的状态汇总和打磨计划（作者内部资料），和面向用户的教程混在一起。新人点进去很容易迷路。
- 建议：README 最上面加三五行大白话（它是什么、装好以后你能做什么、去哪看教程），把 work/ 的链接挪到单独的「给维护者」小节。

**卡点 10（预期管理）：教程第 8 行说「从 clone 到健康检查通过 142 秒」。** 那个数字不含下载 424 MB 的 AppImage（本机 196 秒），解包在本机也不是 7 秒而是 91 秒（机器在跑别的任务）。我实际用了 14 分 20 秒，其中大部分是读文档和 GUI 操作。数字本身没错，但新人容易以为几分钟就好。

**没有碰到的**：排障表里那些 `FAIL: …` 一条都没遇到；`provision.sh`、`auto-update.sh`、`health-check.sh`、`model-check.sh` 都一次跑通，输出和文档描述一致。

## 5. 做了、但文档没提的事

**环境造成的（和项目文档无关）：**
- **看窗口、点窗口靠 `ui` 工具，它一上来就用不了**：`dt` 的干净 PATH 里用桩挡掉了 node，`ui` 报 `node: command not found`。改成 `PATH=/tmp/r33-newcomer/bin:/usr/bin:/bin ui …` 调用（仍在 dt 里执行、记进 cmdlog）。
- **`ui click-at x y` 坏了**（它把第一个数字当成窗口序号），`ui click "API key"` 又点到了写着 `Needs an API key` 的那行字上，第一次把 key 打进了空处（确认过没有进任何输入框）。于是我在 `~/mytools/` 写了几个小脚本：读窗口文字并把 key 遮掉（`t`）、把 key 打进当前输入框（`k`）、按占位符把焦点放进输入框（`f`）、按文字/悬停提示精确点按钮（`c`）、点下拉选项（`o`）。这是在补「鼠标」，不是在读内部实现。
- **没有托盘**：退出 DS-Bot 走教程第 51 行「看不到托盘图标时只能结束进程」那条路；并把教程里的 `pkill` 按测试规矩换成 `pgrep -f` + `kill <进程号>`。
- 启动 DS-Bot 时加了 `--remote-debugging-port=9333`（环境要求）。
- 截了 3 张图（`~/shot1.png`、`~/shot2.png`、`~/shot3.png`）：两次是为了看只有图标的控件和建群对话框，一次是留证据。
- key 不是从密码管理器粘贴的，而是用 `tr -d '\n' < /tmp/r33-newcomer/key.txt` 读出来打进输入框（key 没有出现在命令行日志、任何输出和这份报告里，已逐个文件核对过）。
- 我自己工具的单条命令有 2 分钟上限：第一次下载到 300 MB 时被打断，改成后台下载并 `curl -C -` 续传；长命令（clone、解包、安装器）都改成后台跑。这是我这边的问题。
- 13:44:52 我把 dt 的引号写错了一次，安装器没起来（`No such file or directory`），没有产生任何副作用，16 秒后重来。
- 测试框架在我 clone 之后自动把仓库里 `CLAUDE.md` 的内容塞进了我的上下文（不是我主动读的）。那是给在仓库里干活的 agent 看的说明，要求「接手先读 work/HANDOFF.md」——我没有照它做，也没有读 work/、docs/product/，只用 `test -e` 核对了 README 列出的文档路径是否存在（都在）。

**文档造成的：** 无。没有一步需要脱离文档去改配置或翻内部数据。

## 6. 没做的和原因；对文档的修改建议

**没做的：**
- 没给 Recorder-A 填 **Profile → Instructions**：5b 的四步没要求，文档只是提到位置；不填主路径也通了。
- 没用环境变量的办法给 key（方法 A 要注销重新登录，本机不许；README 说最省事是在设置里粘）。
- 没验证「关窗口不算退出」「托盘图标 → Quit DS Bot」：本机没有托盘。
- 没在「直接运行 AppImage」的方式下走（缺 FUSE，不许 apt 装），所以教程里只对解包方式成立的说法我都无法对照。
- 没做第 6 步（更新 / 撤销 / 升级）、第 7 步（崩溃恢复）、第 8 步的故障注入表、Windows 文档、开发验收（`fresh-boot.sh` 等是作者的验收工具，规矩不让跑）。
- 隐私框照 README 点了 Continue（没有点 Turn all off），也就是发出了那一条匿名日活上报；这里如实说明。
- 没回答 Recorder-A 的开场提问（文档说不用）。

**修改建议（按卡点）：**
1. 第 136、137 行：「侧栏底部 New…」→「侧栏顶部的 ＋ 图标（悬停提示 New…）」。【卡点 1】
2. 第 1 步代码块里，把 `auto-update.sh off` 放到 `"$APPIMAGE"` 前面，并把「建议」改成「先做」。【卡点 2】
3. 第 126 行按桌面安装的实际输出重写；解释「（绑定一致性未核对）」；删掉或限定第 144、288 行的 `[5/5 权限]`；统一 `0/5` 与 `x/4` 的编号。【卡点 3】
4. 第 137 行补一句群管理员和 Create group chat 按钮何时出现。【卡点 4】
5. 第 136 行「预填」→「灰色占位文字 New Bot」。【卡点 5】
6. 第 143 行删掉「Waiting for your answer」或改成实际的样子。【卡点 6】
7. `model-check.sh` 的输出补一个空格。【卡点 7】
8. 第 55、162 行注明「先关了自动更新就不会弹这个框」。【卡点 8】
9. README 顶上加几行给新人的大白话，把 work/ 的链接和用户文档分开。【卡点 9】
10. 第 8 行的用时说明加上「不含下载 AppImage 的时间」。【卡点 10】
11. 第 102 行补一句：构建会在仓库目录 `app/superagent/` 下留下约 138 MB 的依赖和产物（已被 .gitignore 忽略），删掉仓库不影响已装的 DS-Bot。
