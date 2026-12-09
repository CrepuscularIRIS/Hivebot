# 第一次上手实测（第 23 轮，2026-12-09）：不带环境变量、在 DS-Bot 设置里粘 key、自带网关；自动更新

一句话结论：**照教程不配任何环境变量也能从空 home 装到能用**——key 直接粘在 DS-Bot 自己的设置里，网关换成另起的一个，第 1 到 5 步和主路径都通过；另外查清了 DS-Bot 0.4.7 的自动更新会**在退出时把 AppImage 换成没验证过的版本**（直接运行 AppImage 时），关掉它的三种情况都实测了。走的人是作者本人（经调试接口点界面，不是人手），**没有独立复核**。

被测：DS-Bot 0.4.7 AppImage（sha256 前 16 位 9b6162a6e42b1505）；仓库 main 0f78106f（`git clone` 的公开仓库）加上本目录所属提交的脚本改动；系统是开发机的 Ubuntu 24.04.5（只隔离了 HOME、PATH、DBus、显示）。这一轮**没有 RESULT 行、没有判据脚本**：每一步是人（AI）照着教程点出来的，读数是步骤输出和截图。

## 1. 做了什么

| 步骤 | 怎么做的 | 读数 |
|---|---|---|
| 准备 | 全新的 HOME；`git clone https://github.com/CrepuscularIRIS/Hivebot`（59.00 秒，487 MB，HEAD 0f781066）；PATH 里没有 node / pnpm；不继承任何 DSH 变量；没有 DBus；自己的 Xvfb :96 | `e1/steps/` |
| 首启 | 机器没有 libfuse2，直接运行报 `dlopen(): error loading libfuse.so.2` → 照排障表第一行解包（7.1 秒）→ `squashfs-root/AppRun`；隐私框点 Turn all off / Continue | `shots/e1-01-first-launch.png` |
| 安装（第 3 步） | `provision.sh "$HOME" --appimage "$APPIMAGE" --base-url http://127.0.0.1:4002/v1 --model hb-review-model`，**终端里没有 key** | 退出码 0，27.95 秒，含首次构建；`version: DS-Bot 0.4.7（验证过）`；`steps/e1-03-provision.txt` |
| 给 key（第 2 步的另一种给法） | 首屏 **Open settings to set up a custom model** → Models → **LiteLLM (local)** → API key 里粘 key、回车 → **● Key set / ✓ Saved**；关掉设置，首屏立刻变成「Pick a model for me first」+ 分组 **LiteLLM (local)** + 按钮 **hb-review-model**，不用重启 | `shots/e1-06-litellm-provider-nokey.png`、`e1-07-litellm-provider-withkey.png`、`e1-08-first-screen-after-key.png` |
| 选模型 | 点 **hb-review-model** → 10.7 秒出开场 | `shots/e1-09-chief-opening.png` |
| 验证（第 5 步） | `DSBOT_HOME="$HOME" scripts/health-check.sh` | `RESULT: SuperAgent 就绪（绑定一致性未核对）`，退出码 0；`steps/e1-05-health-check.txt` |
| 主路径（第 5b 步） | New… → Create new Bot（Recorder-A）→ Create group chat（Chief + Recorder-A）→ 群里 @Chief 派活：让 Recorder-A 在团队工作区建 classroom-A.txt | 文件发出后 **30 秒**落盘、内容 HIVEBOT-A-OK；22 秒后群里出现 Recorder-A 的回复和 Chief 的核对；`shots/e1-10-group.png`、`e1-11-result.png` |
| 重开 | 完全退出（app=0 engines=0 lock=0）→ 不带任何变量再启动 | 更新框（Not now 关掉）；给 Chief 发一句只要求回复一串字符的话，**9 秒**回话——用的是 DS-Bot 存下来的 key（引擎进程的环境里 DSH_LITELLM_API_KEY 的个数 = 0） |
| 撤销（第 6 步） | `uninstall.sh "$HOME" --appimage "$APPIMAGE"` | 退出码 0；无依赖清理；patch 从接入前备份还原；state 保留；`steps/e1-06-uninstall.txt` |

自带网关：另起一个 LiteLLM（已装的 /home/lingxufeng/proxy/litellm/.venv，端口 4002，模型名 hb-review-model → openai/glm-5.3-flash，上游是开发机的网关），当「验收方自带的网关」。它的 master key 用完即弃：网关已停、key 文件已删、存进 DS-Bot 的凭据文件已删。**不是别家的网关产品**——只换了地址、模型名和 key，协议还是 OpenAI 兼容。

## 2. 自动更新（T1、T3、T4、T5）

读上游代码（只读：src/main.mjs、src/updates.mjs、src/update-prefs.mjs、electron-updater 6.8.10 AppImageUpdater.js）得到的两条路，再各实测：

- `startUpdates()`：`!app.isPackaged`，或者 `Boolean(process.env.DS_BOT_HOME)` 且没给 `DS_BOT_UPDATE_URL` → 完全不查更新。**我们所有的图形界面判据都设了 DS_BOT_HOME，所以从来没走到更新器这条路。**
- 真正的 AppImage 启动（进程环境里 `APPIMAGE` 有值）→ electron-updater：自动检查、**自动下载**，退出时 `Auto install update on quit`（`unlinkSync(APPIMAGE)` 删掉现在的 AppImage → 挪新的到同一目录 → 运行新的）。
- 解包后的 `AppRun`（APPIMAGE 只是不导出的 shell 变量，子进程看不到）→ `watchReleases`：只弹「DS Bot x.y.z is out」；**Download** 只是打开发布页；每 4 小时再查。
- 偏好文件 `~/.config/DS Bot/update-prefs.json`：缺失或读不出来 = 开；`{"autoUpdate": false}` = 关。界面开关：Account → Settings → About DS Bot → Updates → **Automatic updates**（第一次进设置有新手引导，先 Skip）。

这台机器没有 libfuse2：T3、T4、T5 用 AppImage 运行时自带的 `APPIMAGE_EXTRACT_AND_RUN=1` 代替 FUSE 挂载（运行时照常设 APPIMAGE）。**真 FUSE 下「退出时换文件」这一步没有实测**——模拟方式下最后一步报 `spawnSync … ENOBUFS`（解包运行会把文件清单打进输出），但 AppImage 已经被换掉。

| 实验 | 做法 | 结果 |
|---|---|---|
| T1 解包启动 | `AppRun`，不设 DS_BOT_HOME，等 330 秒 | 启动后约 13 秒弹「DS Bot 0.4.9 is out. This version can't update itself…」[Download][Not now]；330 秒内**没有下载**（下载目录不存在）。`timelines/t1-extracted-appimage.txt`、`shots/t1-01-update-dialog.png` |
| T3 直接运行 AppImage | 同上，等下载完成 → Not now → 退出 | 16:55:02Z Checking for update → 16:55:17Z **Downloading update**（自动）→ T+70 秒下载到 425,147,536 字节 → 对话框「DS Bot 0.4.9 has finished downloading. Restart now to update; if you don't, it installs the next time you quit.」→ 点 Not now 文件留着 → 退出时日志 `Auto install update on quit` → **home 里只剩 DS-Bot-0.4.9-linux-x86_64.AppImage（425,147,356 字节，sha256 13f010e7f8bab6d3…），0.4.7 的 AppImage 没了**；按原文件名再启动：No such file or directory。`timelines/t3-run-appimage-directly.txt` |
| T4 第一次启动前就关 | 先写 `update-prefs.json` = `{"autoUpdate": false}`，再直接运行，等 180 秒 → 退出 | 没有更新框、没有下载目录、日志里和更新有关的行 0 行；退出后 AppImage 原样（0.4.7，424,589,857 字节，9b6162a6e42b1505）。`timelines/t4-auto-update-off-before-first-launch.txt` |
| T5 下载完才关 | 直接运行 → 等到「has finished downloading」→ Not now → Account → Settings → Skip → About DS Bot → 关 **Automatic updates**（开关变成 unchecked；文案从「0.4.9 is ready; it installs when you restart」变成「0.4.9 is ready」）→ 退出 | 偏好文件变成 `{"autoUpdate": false}`；退出后日志 `Update will not be installed on quit because autoInstallOnAppQuit is set to false.`；**AppImage 原样（0.4.7）**；已下载的那份还留在缓存里。`timelines/t5-auto-update-off-after-download.txt`、`shots/t5-01-downloaded.png`、`shots/t5-04-about-after-toggle.png` |

更正：T3 之前我在 e1 上看到过一次「什么都没点就自动下载」，当时以为是解包启动也会下载。查明是我的测量错误——那一次 `user.sh` 把 APPIMAGE 当**环境变量**导出了（教程里它只是 shell 变量），DS-Bot 主进程因此走了 electron-updater 那条路。user.sh 已改成不导出，T1 证实解包启动不下载。

## 3. 这一轮改了什么（在本目录所属的提交里）

- `scripts/lib/dsbot_update.sh`（新）：两个只读函数 `dsbot_update_auto <home>`（on / off）、`dsbot_update_pending <home>`（已下载的版本号或空）。
- `provision.sh`：版本门槛拦下时多指一条路；结尾多一行 `update:`（见 `steps/e1-10-update-note-pending.txt`）；结尾提示改成「key 的两种给法」。`scripts/health-check.sh`：多一行 `[更新]`。两处都只提醒、不改退出码；库文件不在就不出这一行。
- `scripts/model-check.sh`：环境里没有 key 时读 DS-Bot 存的那条（`refs` 里的 `DSH_LITELLM_API_KEY`，不打印；环境变量优先）；[1/3 网关] 对 401、500 多一句解释。读数对照：改之前同一个 home 报「环境变量是空的 → 没有 key」；改之后报「用的是 DS-Bot 设置里存的那条 → 模型链路通」。
- 测试：`scripts/tests/dsbot_update_test.py`（新，7 条，只用临时目录）、`model_check_test.sh`（10 → 15 条）。
- 文档：教程第 2 步改成「两种给法」、新增 6b「自动更新」、排障表三行；根 README 第 ② 步；KNOWN-ISSUES（K-016、K-017 转已修；新增 K-047、K-048、K-049）。

## 4. 没做的、要说明的

- 没有判据脚本，没有第二个人复跑（AC-10）；界面点击经调试接口发真实的鼠标键盘事件，不是人手，没有窗口管理器和托盘。
- 真 FUSE 下直接运行 AppImage 的整条路（含换文件后的第一次启动）没有实测；Windows 包不走 AppImage，这一轮没碰。
- 已下载的那份 0.4.9 留在缓存里（T5）之后再打开自动更新会怎样，没测。
- 读数只认 0.4.7 的文件布局（偏好文件名、下载目录名、AppImage 文件名）；上游 0.4.9 是 deb 风格安装时不在这些位置。
- 排障表里原来「首屏没有模型按钮 → 变量没传到」的说法只对用环境变量的那一种成立，已改。

## 5. 更正

- 入库前逐张打开截图时发现两张带明文 key（12:07 我误把替身 key 当消息发给了 Chief）：两张已销毁，会话存储目录已删，不入库。详见 `docs/product/AI-HALLUCINATION-LOG.md` H-46。

## 6. 文件表

目录 `steps/`（11 份，教程各步的终端输出）、`timelines/`（4 份）、`shots/`（10 张，每张都打开看过；13 号、12 号已销毁）、`scripts/`（通用手 gh.mjs、使用者的终端 user.sh、t4-auto-update-off.sh、t5-after-download.sh——路径写的是当时的 /tmp/k017，复跑要改）。校验和在 `SHA256SUMS`（仓库根 `sha256sum -c`）。

| 截图 | 画面 |
|---|---|
| e1-01-first-launch.png | 隐私框 |
| e1-06-litellm-provider-nokey.png | Settings → Models → LiteLLM (local)，Needs an API key |
| e1-07-litellm-provider-withkey.png | 同一页，Key set（界面上打码显示：露头 5 个、尾 4 个字符） |
| e1-08-first-screen-after-key.png | 首屏：Pick a model for me first + hb-review-model |
| e1-09-chief-opening.png | Chief 开场 |
| e1-10-group.png | 群 Chief + Recorder-A |
| e1-11-result.png | 群里的结果：Recorder-A 回复、Chief 核对 |
| t1-01-update-dialog.png | 解包启动的更新框 |
| t5-01-downloaded.png | 下载完成的对话框 |
| t5-04-about-after-toggle.png | About DS Bot，Automatic updates 关掉后 |

复跑：教程各步照 `scripts/dsbot-provision/README.md`；T4、T5 用 `scripts/` 里的两个脚本（参数：试验目录、显示号、CDP 端口；需要一份 0.4.7 AppImage，脚本里写的是 /tmp/bot-demo-047/）。
