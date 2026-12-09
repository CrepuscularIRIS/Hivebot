# 自动更新这个坑：装了 FUSE 的机器照「一键开始」走，第 ③ 步会失败（2026-12-09，第 24 轮）

**结论**：照根 README 的一键开始走，第 ① 步首启后退出时，DS-Bot 0.4.7 的自动更新已经把 AppImage 换成 0.4.9、删掉 0.4.7，第 ③ 步的 `$APPIMAGE` 指向的文件不存在——安装器原来只说「文件不存在」。我们自己的实走没撞上，是因为开发机没有 FUSE（走解包路线，不自动换）、脚本又都设了 `DS_BOT_HOME`（不查更新）。这轮做了两件事：**一条命令在第一次启动之前关掉自动更新**；**撞上时安装器说清原因并给两条出路**。

## 坑是什么

- 改之前（main 4ed12485）：`runs/installer-before.txt`——目录里只剩 `DS-Bot-0.4.9-linux-x86_64.AppImage`，`--appimage` 指 0.4.7 的文件名，只有一行 `FAIL: --appimage 文件不存在: …`，没有任何解释。
- 机制见 `../m9-first-run-2026-12-09/`（T3：直接运行 AppImage → 约 15 秒后自动下载 → 退出时换上）。

## 改了什么（都是我们的：安装器、教程）

| 改动 | 在哪 |
|---|---|
| `scripts/dsbot-provision/auto-update.sh status|off|on [<home>]`：只写 `<home>/.config/DS Bot/update-prefs.json`，格式与 DS-Bot 自己写的相同；DS-Bot 正在这个 home 上运行时拒绝改；文件里有别的内容时不覆盖 | 单测 `scripts/tests/auto_update_tool_test.py`（8 条） |
| `--appimage` 的文件不存在、同一目录里又有别的 `DS-Bot-<版本>-linux-<架构>.AppImage` 时，安装器多打三行：多半是被自动更新换了版本；想留在验证过的版本怎么做；想试新版本怎么做 | `scripts/dsbot-provision/runtime.sh` |
| 教程第 1 步之前加这一条命令；6b「自动更新」第 1、3 条改写；排障表「文件不存在」一行改写；根 README 一键开始加第 ⓪ 行 | `scripts/dsbot-provision/README.md`、`README.md` |

## 真机验证 T6（DS-Bot 0.4.7；Xvfb :95；`APPIMAGE_EXTRACT_AND_RUN=1` 代替 FUSE 挂载）

驱动脚本 `scripts/t6.py`，完整时间线 `runs/t6.txt`（13:57:51–14:01:50），末行 `RESULT: PASS on T6（13/13）`。

| 项 | 读数 |
|---|---|
| C1 全新的 home | `status`：Automatic updates: on；没有偏好文件；已下载的更新：没有 |
| C2 `off` | 文件是三行的 JSON，`autoUpdate` 为 false，与 DS-Bot 自己写的逐字相同；`status` 报 off |
| C3–C5 关着，第一次启动 | 窗口 11 秒出来；180 秒里没有更新框，下载目录一直是 0（截图 1） |
| C4 运行中来改 | `on`、`off` 都被拒（退出码 1）：「DS-Bot 正在这个 home 上运行（引擎 pid: …）：它启动时就已经读了这个设置，现在改文件对这一次运行不起作用——先完全退出 DS-Bot 再跑。」文件原样 |
| C6 退出 | 退净；AppImage 还是 0.4.7（424589857 字节，sha256 前 16 位 9b6162a6e42b1505）；DS-Bot 日志里和更新有关的行 0 |
| C7 `on` | 文件里 autoUpdate 为 true；`status` 报 on |
| C8–C9 重新打开，第二次启动 | T+13 秒出现「DS Bot 0.4.9 has finished downloading. Restart now to update…」（截图 2），下载目录 425147536 字节 |
| C10 退出 | `DS-Bot-0.4.7-…AppImage` 没了，只剩 `DS-Bot-0.4.9-…AppImage`（425147356 字节，sha256 前 16 位 13f010e7f8bab6d3）——和 T3 一致 |
| C11 照旧文件名跑安装器 | `FAIL: --appimage 文件不存在`，后面是「同一个目录里有一份 DS-Bot：DS-Bot-0.4.9-linux-x86_64.AppImage」和两条出路，退出码 2 |
| C12 换成新文件名跑安装器 | 版本门槛照旧：`FAIL: DS-Bot 0.4.9 还没验证过…`，多一行指到「自动更新」，退出码 2 |
| 收尾 | 进程 app=0 engines=0 |

**顺带查实的一件事（C9 之后做的实验，不是通过条件）**：它运行着、已经下载好的时候，绕过脚本把偏好文件改成 off，然后退出——AppImage 照样被换成了 0.4.9。所以脚本在 DS-Bot 运行时拒绝改是对的：它启动时读一次这个设置，之后再改文件对这一次运行不起作用。

## 第一遍验证脚本的错（`runs/t6-run1-driver-bug.txt`）

第一遍 10/13：C2、C4、C7 报 FAIL，看输出像是脚本把文件写错了。实际脚本写的是对的；错在验证脚本——期望值里的换行被我写成了字面的反斜杠加 n（写脚本时多转义了一层）。改正期望值后整遍重跑 13/13。第一遍的日志留档，不当证据。记在 `docs/product/AI-HALLUCINATION-LOG.md` 的 H-54。

## 说明

- 这台机器没有 libfuse2，用的是 AppImage 运行时的 `APPIMAGE_EXTRACT_AND_RUN=1` 代替挂载：退出时最后一步「运行新的 AppImage」会报 `spawnSync … ENOBUFS`（这种模拟方式自己的副作用）；换文件这一步本身是实测到的，真 FUSE 下没有实测。
- 上游换了文件名或偏好文件的格式，`auto-update.sh` 的读数和安装器的提示就不准——以界面为准。
- **没有第二个人复核**（K-014）。「安装器默认替用户关掉自动更新」没有做，等用户拍板。
- 重放：`python3 scripts/t6.py`（路径写死 `/tmp/r24/t6`、`/tmp/bot-wt/r24`、`/tmp/bot-demo-047`；需要 Xvfb 和一份 0.4.7 AppImage；约 4 分钟）。

## 文件

| 文件 | 内容 |
|---|---|
| `runs/t6.txt` | 第二遍（采用）的完整时间线 |
| `runs/t6-run1-driver-bug.txt` | 第一遍（验证脚本写错了期望值）的时间线 |
| `runs/installer-before.txt` | 改之前安装器的报错 |
| `shots/t6-01-off-after-180s.png` | 关着自动更新，启动 180 秒后：只有首屏 |
| `shots/t6-02-downloaded-again.png` | 重新打开后：下载完成的对话框 |
| `scripts/t6.py` | 驱动脚本 |
| `SHA256SUMS` | 除它之外每个文件的 sha256（在本目录 `sha256sum -c`） |