# AC-1 安装段：照教程在「干净机器」上实走一遍（2026-12-09，第 18 轮）

## 结论

- **两次端到端都是 `RESULT: PASS on DS-Bot 0.4.7（repo 88e63db）`。** 一个脚本照 `scripts/dsbot-provision/README.md` 从 `git clone` 走到第 5 步（外加第 8 步的 `model-check.sh`），只跑教程里写的命令，界面上的点击由 CDP 代替人手。
- **用时。** 第二次（`runs/ac1-walk-run2.txt`）从 clone 到健康检查打出「SuperAgent 就绪」**142 秒**：clone 58 秒、缺 FUSE 后解包 7 秒、首次启动到出窗口 1 秒、首次安装（含构建插件）27 秒、点模型后 11 秒出开场。第一次（`runs/ac1-walk-run1.txt`）134 秒（clone 58、安装 27、开场 10 秒；那一遍脚本的计时函数有毛病，逐行没有 T+ 秒、合计是空的，见 H-27）。**不含下载 AppImage**（424 MB，由使用者自己从上游下载）。
- **下载 AppImage 另测了一次**（2026-12-09 04:57，本机网络）：从 GitHub 下载 0.4.7 的 AppImage，424,589,857 字节用了 178 秒（平均 2.4 MB/s），sha256 与教程一致。按这个网速，「下载 + 安装」一共约 5 分半。
- **这只是 AC-1 的安装段，不能当 AC-1 通过。** 主路径里 Chief 开场之后的几步（建 bot、群聊派活、拿到结果）没有照文档走；模拟有四条局限（见下面）。

## 判据（`scripts/ac1-walk.sh`，W 开头的行在输出里）

| 判据 | 内容 | 两次的结果 |
|---|---|---|
| W1a、W1b | `git clone` 成功；在下载目录里核对 sha256 为 `OK` | 都过（58 秒） |
| W2a | 直接运行 AppImage 能不能出窗口 | 不过：`dlopen(): error loading libfuse.so.2` + `AppImages require FUSE to run.`（记成 NOTE，按教程排障走） |
| W2b、W2c、W2d | 解包后 `squashfs-root/AppRun` 出窗口；更新框点 Not now；隐私框点 Turn all off 后自己关了；首屏是「还没有模型」的样子 | 都过（启动到窗口 1 秒） |
| （观察） | 关窗口算不算退出 | 不算：`window.close()` 之后应用 9 个进程、引擎 1 个都还在 |
| W2e、W2f、W2g | 退出后进程 0、引擎 0；第 1 步的 `ls` 三个文件都在；没有 `state.lock` | 都过 |
| W4 | `provision.sh "$HOME" --appimage "$APPIMAGE"` 退出 0，输出 `version: DS-Bot 0.4.7（验证过）` | 都过（27 秒 / 26.7 秒，含构建插件） |
| W5a、W5b | 带着同一个终端的 key 启动；教程第 2 步的自检对引擎输出 `1` | 都过 |
| W6a、W6b | 首屏有「LiteLLM (local)」分组和 `glm-5.3-flash` 按钮；点它之后出开场 | 都过（9.6 秒 / 11.3 秒） |
| W7 | `DSBOT_HOME="$HOME" scripts/health-check.sh`：`RESULT: SuperAgent 就绪` | 都过 |
| W8 | `scripts/model-check.sh`：`RESULT: 模型链路通` | 都过 |
| W9 | 收尾退出后进程 0、引擎 0 | 都过 |

## 这一路撞到的别扭（都已改进教程）

1. **干净机器上 AppImage 直接运行不了。** Ubuntu 23.04 起默认不带 FUSE；本机（Ubuntu 24.04.5，`ldconfig -p` 里没有 `libfuse.so.2`）和干净系统一样。教程原来只在排障表最后一行写了「双击/运行没反应（系统缺 FUSE）」。现在：准备一节提醒；排障表第一行写清两种办法——装 `libfuse2t64`（24.04 的包名不是 `libfuse2`，`apt-cache policy` 查过：`libfuse2` 没有候选版本）或在**下载目录**里解包一次。
2. **不知道怎么才算「完全退出」。** 教程写「窗口出来后完全退出」，没说怎么做。实测关窗口后应用和引擎都还在；上游源码里 Linux 上没有应用菜单（`resources/app/src/main.mjs`:2398）、没有退出快捷键，窗口关闭只是隐藏（`shell.mjs`:331–332「The app stays in the tray: a closed window is not a closed app」），退出只有托盘菜单的 Quit DS Bot（`tray.mjs`:220）。教程第 1 步现在写明；没有托盘图标的桌面给了结束进程的办法——探索跑里实测：给主进程发 SIGTERM，约 10 秒后引擎自己收干净、不留 `state.lock`。记 K-042（归 DS-Bot）。
3. **sha256 核对的命令没写在哪个目录执行。** 照着从上往下读，人还在仓库目录里，命令报 `No such file or directory`。改成「在下载目录里核对」（脚本也照改后的做）。
4. **隐私框的文字对不上。** 教程写「点 Turn all off，再点 Continue」；0.4.7 上点完 Turn all off 对话框就关了，找不到 Continue。
5. **更新框的版本号写死了。** 教程写「2026-12-08 起是 0.4.8」，今天弹的是 0.4.9。改成不写死。

## 没改进、要用户定的

- **仓库太大、Linux 没有发行包（K-043）。** clone 下来 0.5 GB 上下：`work/` 324 MB（p6 131、p5 100、p7 36、archive 34）、`app/` 90 MB、`.git` 135 MB；装进 DS-Bot 的插件只有 1.3 MB 左右。Windows 已经是「下载增强包 zip」。要不要给 Linux 也发一个，是范围问题。
- **根 README 的「一键开始」第 ① 步同样没写怎么退出。** 根 README 在 PR #29 里被重写，这个会话没动它；#29 定下来以后补一句。

## 模拟的局限（读结论时要一起读）

- **同一台开发机**，不是新装的系统：只隔离了 HOME（全新）、PATH（只有 `/usr/bin:/bin`，没有 node / pnpm）、DBus（指向不存在的路径）和显示（自己的 Xvfb）；内核、系统库、网络都还是开发机的。
- **走的人是作者本人**，知道每一步在哪、出问题去哪查。上面第 1、2 条，真新手要花的时间没有代表性——142 秒不是「新手 30 分钟」的证明。
- **没有窗口管理器，也没有托盘。** 退出用 CDP 的 `Browser.close` 代替托盘菜单的 Quit DS Bot（都是 `app.quit()`）；「关窗口」是用页面的 `window.close()` 触发的。带托盘的桌面上点 Quit DS Bot 这件事**没有实测**，教程里的说法来自上游源码。
- 模型 key 和网关是开发机的（`http://127.0.0.1:4001/v1`、`glm-5.3-flash`）。
- 没有独立复跑（AC-10，K-014）。

## 文件

| 文件 | 内容 |
|---|---|
| `scripts/ac1-walk.sh` | 判据脚本本体（用法见文件头） |
| `scripts/ac1-lib.sh` | 模拟环境、计时、以「用户终端」身份执行、测试员的手 |
| `scripts/cdp.mjs` | 测试员的手：看窗口里的文字、点按钮、退出 |
| `runs/ac1-walk-run2.txt` | 第二次端到端的输出（逐行带时刻和 T+ 秒；留证用这份） |
| `runs/ac1-download-timing.txt` | 下载 AppImage 的用时与 sha256（curl 的输出） |
| `runs/ac1-walk-run1.txt` | 第一次端到端的输出（通过；逐行没有 T+ 秒） |
| `runs/explore-walk.txt` | 最先分段摸索那一遍的计时（中间夹着调试 `cdp.mjs` 的时间，不能当用时读） |
| `steps/` | 第二次每一步命令的原样输出（clone、sha256、AppImage 直接运行的报错、解包、骨架 `ls`、安装、开场文字、健康检查、model-check） |
| `shots/01-first-screen.png` | 第一次启动、两个对话框关掉之后的首屏（没有模型按钮） |
| `shots/02-first-screen-with-key.png` | 带着启动的首屏：「Pick a model for me first」+ LiteLLM (local) 分组 |
| `shots/03-chief-opening.png` | 点了 `glm-5.3-flash` 之后的 Chief 开场 |

留证之后只给 `ac1-walk.sh` 加了一行自检（合计用时为空就判失败，H-27），判据本身没动；两次留证的输出是不带这一行的那一版跑出来的。

## 复现

```sh
# AppImage 由使用者自己从上游下载并核对 sha256；key 不落文件、不打印
DSH_LITELLM_API_KEY=<你自己的 key> bash work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh \
    /tmp/ac1-run /path/to/DS-Bot-0.4.7-linux-x86_64.AppImage
```

需要：`git`、`curl`、`Xvfb`、`xwd`、`ffmpeg`、Node 22 以上（给 `cdp.mjs` 用；可以用 `NODE=/路径/node` 指定）。脚本会用 `/tmp/ac1-run`（或你给的目录）下全新的 `home/`，结束时自己退出应用、清掉自己起的 Xvfb（`HIVEBOT_REPO` 指向开发机上的仓库时用 `scripts/bot-reap`）。

## 没做的

- 主路径段（建 bot、群聊派活、拿到结果）照文档走。
- 真新装的系统、带托盘和窗口管理器的真实桌面。
- 方法 A（`~/.config/environment.d`）要注销重登，不能在这台机器上做（会注销用户会话）。
- 下载 AppImage 的用时另测（见 `work/LOG.md` 第 18 轮条目里的记录，如果那一轮测到了）。
